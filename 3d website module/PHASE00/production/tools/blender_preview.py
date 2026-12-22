"""Headless Blender preview/import tool. Run with:
  blender -b --factory-startup --python blender_preview.py -- --glb IN.glb --out DIR [options]

Imports a GLB into an empty scene, reports hierarchy/dimensions/materials/animations as JSON,
optionally adds an orbit camera animation, renders frames with the chosen engine and saves a .blend.
Options:
  --engine workbench|eevee|cycles   (default workbench)
  --res 1280x720  --samples 32  --frames 1,45,90  --step N (render every Nth frame of range)
  --orbit-seconds 3 --fps 30 --orbit-deg 60  (adds/keys camera; 0 seconds = static camera)
  --gpu optix|cuda|none (cycles device, default optix)  --save scene.blend  --tag NAME
Writes <out>/<tag>_report.json; prints one summary line.
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

ENGINES = {"workbench": "BLENDER_WORKBENCH", "eevee": "BLENDER_EEVEE", "cycles": "CYCLES"}


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--engine", default="workbench", choices=ENGINES)
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--frames", default="")
    ap.add_argument("--step", type=int, default=0)
    ap.add_argument("--orbit-seconds", type=float, default=3.0)
    ap.add_argument("--orbit-deg", type=float, default=60.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--gpu", default="optix", choices=["optix", "cuda", "none"])
    ap.add_argument("--save", default="")
    ap.add_argument("--tag", default="")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return ap.parse_args(argv)


def setup_cycles_device(kind):
    if kind == "none":
        return "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = kind.upper()
    prefs.get_devices()
    used = []
    for d in prefs.devices:
        d.use = d.type == kind.upper()
        if d.use:
            used.append(d.name)
    bpy.context.scene.cycles.device = "GPU" if used else "CPU"
    return f"{kind.upper()}: {', '.join(used)}" if used else "CPU (no GPU device found)"


def main():
    a = args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = a.tag or f"{Path(a.glb).stem}_{a.engine}"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = a.fps  # must precede import: glTF seconds are mapped to frames at the current fps
    t0 = time.perf_counter()
    bpy.ops.import_scene.gltf(filepath=str(Path(a.glb).resolve()))
    import_s = time.perf_counter() - t0

    meshes = [o for o in scene.objects if o.type == "MESH"]
    lo = Vector((math.inf,) * 3)
    hi = Vector((-math.inf,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    center, size = (lo + hi) / 2, hi - lo
    report = {
        "glb": a.glb, "import_s": round(import_s, 3),
        "objects": [{"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                     "materials": [s.material.name for s in o.material_slots if s.material] if o.type == "MESH" else [],
                     "uv_layers": len(o.data.uv_layers) if o.type == "MESH" else None}
                    for o in scene.objects],
        "world_bounds_m": {"min": [round(v, 5) for v in lo], "max": [round(v, 5) for v in hi],
                           "size": [round(v, 5) for v in size]},
        "actions": [{"name": act.name, "frame_range": list(act.frame_range)} for act in bpy.data.actions],
    }

    # Camera rig: empty at subject centre, camera parented, empty keyed for an orbit.
    fps = a.fps
    end = max(1, round(a.orbit_seconds * fps))
    scene.frame_start, scene.frame_end = 1, end
    rig = bpy.data.objects.new("CAM_rig", None)
    scene.collection.objects.link(rig)
    rig.location = center
    cam_data = bpy.data.cameras.new("CAM_preview")
    cam_data.lens = 50
    cam = bpy.data.objects.new("CAM_preview", cam_data)
    scene.collection.objects.link(cam)
    cam.parent = rig
    dist = max(size) * 2.6
    cam.location = (0, -dist, dist * 0.55)
    track = cam.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = rig, "TRACK_NEGATIVE_Z", "UP_Y"
    scene.camera = cam
    rig.rotation_euler = (0, 0, math.radians(-a.orbit_deg / 2))
    rig.keyframe_insert("rotation_euler", frame=1)
    if a.orbit_seconds > 0:
        rig.rotation_euler = (0, 0, math.radians(a.orbit_deg / 2))
        rig.keyframe_insert("rotation_euler", frame=end)

    # Simple, comparable lighting: sun + world grey.
    sun = bpy.data.objects.new("LGT_key", bpy.data.lights.new("LGT_key", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("WORLD_preview")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.055, 0.065, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    scene.world = world

    w, h = map(int, a.res.lower().split("x"))
    r = scene.render
    r.engine = ENGINES[a.engine]
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format = "PNG"
    r.use_motion_blur = False
    scene.view_settings.view_transform = "AgX"
    device = "GPU (viewport)"
    if a.engine == "cycles":
        device = setup_cycles_device(a.gpu)
        scene.cycles.samples = a.samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True
    elif a.engine == "eevee":
        scene.eevee.taa_render_samples = a.samples
    elif a.engine == "workbench":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"

    if a.frames:
        frames = [int(f) for f in a.frames.split(",")]
    elif a.step:
        frames = list(range(1, end + 1, a.step))
    else:
        frames = [1]
    rendered, times = [], []
    for f in frames:
        scene.frame_set(f)
        r.filepath = str(out / f"{tag}_f{f:04d}.png")
        t = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        times.append(round(time.perf_counter() - t, 3))
        rendered.append(r.filepath)
    report.update({"engine": a.engine, "device": device, "res": a.res, "samples": a.samples,
                   "frames": frames, "render_s": times, "outputs": rendered})
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.save).resolve()))
        report["saved"] = a.save
    (out / f"{tag}_report.json").write_text(json.dumps(report, indent=1))
    print(f"BLENDER_PREVIEW {tag} engine={a.engine} device={device} frames={len(frames)} "
          f"render_s={times} import_s={report['import_s']}")


main()
