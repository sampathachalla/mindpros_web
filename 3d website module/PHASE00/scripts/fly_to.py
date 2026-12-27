"""Phase 00: camera moves from CAM_MASTER to one desk item (click to zoom in).

Played forward to zoom in and backward to zoom out. The .blend is never saved.
Usage: blender -b <scene.blend> -P fly_to.py -- OUT_DIR WIDTH HEIGHT SAMPLES COUNT [items|all] [frame,frame,...] [cycles] [live] [corners]
corners (with live): only writes where the screens lie, no pictures.
Writes OUT_DIR/<item>/frame_0001.webp to frame_<COUNT>.webp, plus OUT_DIR/anchors.json:
each item's box on the CAM_MASTER picture (0 to 1, from the top left). Frame 0 would be
the CAM_MASTER view itself, which push_in.py already renders. Existing frames are kept.
"""
import json
import os
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_screens  # noqa: E402

# item: (object name prefix, label, direction from the item to the camera, lens mm, share of the frame it fills, f-stop,
#        exposure in stops reached at the end, like a camera adjusting to a dark object; EEVEE only)
ITEMS = {
    "pc": ("AST_002_", "PC", (-0.72, -0.68, 0.10), 40, 0.86, 8, 0),
    "monitor-left": ("AST_007_", "Left monitor", (0.34, -0.94, 0.0), 35, 0.90, 8, 0),
    "monitor-main": ("AST_005_", "Main monitor", (0.0, -1.0, 0.0), 35, 0.86, 8, 0),
    "keyboard": ("AST_006_", "Keyboard", (0.0, -0.72, 0.70), 45, 0.84, 16, 0.25),
    "codex": ("AST_003_", "Codex Micro", (0.18, -0.72, 0.68), 50, 0.62, 8, 0.15),
    "spark": ("AST_004_", "DGX Spark", (-0.28, -0.90, 0.38), 50, 0.60, 20, 0.9),
    "mouse": ("AST_010_", "Mouse", (-0.45, -0.70, 0.55), 50, 0.72, 8, 1.3),
    "router": ("AST_009_", "Router", (0.38, -0.90, 0.16), 45, 0.76, 8, 0),
    "webcam": ("AST_008_", "Webcam", (0.22, -0.95, 0.06), 50, 0.68, 8, 0.3),
}

a = sys.argv[sys.argv.index("--") + 1:]
cycles = "cycles" in a  # high quality; EEVEE (quick, darker) without it
live = "live" in a  # monitors dark for live website content, plus their corners per frame
only_corners = "corners" in a
a = [v for v in a if v not in ("cycles", "live", "corners")]
out, w, h, samples, count = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
names = list(ITEMS) if len(a) < 6 or a[5] == "all" else a[5].split(",")
frames = [int(v) for v in a[6].split(",")] if len(a) > 6 else range(1, count + 1)

s = bpy.context.scene
master = bpy.data.objects["CAM_MASTER"]
cam = bpy.data.objects.new("CAM_FLY_TO", master.data.copy())
s.collection.objects.link(cam)
s.camera = cam
s.render.engine = "BLENDER_EEVEE"
s.eevee.taa_render_samples = samples
s.eevee.use_raytracing = True
s.eevee.use_shadows = True
s.view_settings.view_transform = "AgX"
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
s.render.image_settings.file_format = "WEBP"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.quality = 88
cam.data.dof.use_dof = True
if cycles:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
    s.render.engine = "CYCLES"
    s.cycles.device = "GPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPTIX"
    s.render.use_persistent_data = True
lens0, shift0 = cam.data.lens, cam.data.shift_y
exposure0 = s.view_settings.exposure
start = master.matrix_world.translation.copy()
rot0 = master.matrix_world.to_quaternion()


def points(prefix):
    """World bounding points of the item, without its cables."""
    pts = []
    for o in bpy.data.objects:
        if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render and o.name.startswith(prefix) and "cable" not in o.name:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts


def box(camera, pts):
    q = [world_to_camera_view(s, camera, p) for p in pts]
    return min(v.x for v in q), 1 - max(v.y for v in q), max(v.x for v in q), 1 - min(v.y for v in q)


def pose(pos, rot, lens, shift):
    cam.location = pos
    cam.rotation_euler = rot.to_euler()
    cam.data.lens, cam.data.shift_y = lens, shift
    bpy.context.view_layer.update()


def goal(prefix, direction, lens, fill):
    """Camera distance at which the item fills the wanted share of the frame."""
    pts = points(prefix)
    centre = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    d = Vector(direction).normalized()
    rot = (-d).to_track_quat("-Z", "Y")
    lo, hi = 0.12, 3.0
    for _ in range(24):
        mid = (lo + hi) / 2
        pose(centre + d * mid, rot, lens, 0)
        x0, y0, x1, y1 = box(cam, pts)
        behind = min(world_to_camera_view(s, cam, p).z for p in pts) <= 0.02
        if behind or max(x1 - x0, y1 - y0) > fill:
            lo = mid
        else:
            hi = mid
    return centre + d * hi, rot, centre


pose(start, rot0, lens0, shift0)
anchors = []
for name, (prefix, label, *_rest) in ITEMS.items():
    x0, y0, x1, y1 = (round(min(1, max(0, v)), 4) for v in box(cam, points(prefix)))
    anchors.append({"id": name, "label": label, "x": round((x0 + x1) / 2, 4), "y": round((y0 + y1) / 2, 4), "box": [x0, y0, x1, y1]})
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "anchors.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump({"scene_id": "PHASE00", "camera": "CAM_MASTER", "anchors": anchors}, fh, indent=1)

if live:
    live_screens.turn_off()
t0, done = time.time(), 0
for name in names:
    prefix, _label, direction, lens, fill, fstop, stops = ITEMS[name]
    end, rot1, centre = goal(prefix, direction, lens, fill)
    quads = {}
    for f in frames:
        path = os.path.join(out, name, f"frame_{f:04d}.webp")
        t = f / count
        e = t * t * t * (t * (6 * t - 15) + 10)  # eased here, so the player runs at a constant rate
        pos = start.lerp(end, e)
        pose(pos, rot0.slerp(rot1, e), lens0 + (lens - lens0) * e, shift0 * (1 - e))
        quads[f] = live_screens.corners(s, cam) if live else None
        if only_corners or os.path.exists(path):
            continue
        cam.data.dof.focus_distance = max(0.05, (centre - pos).length)
        cam.data.dof.aperture_fstop = 22 * (fstop / 22) ** e
        s.view_settings.exposure = exposure0 + (0 if cycles else stops * e)
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
    if live:
        live_screens.save(os.path.join(out, name, "screens.json"), quads)
print(f"DONE {done} frames in {time.time() - t0:.1f} s")
