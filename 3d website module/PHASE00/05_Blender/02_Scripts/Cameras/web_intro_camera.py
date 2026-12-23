"""Scroll intro camera for a web scene: an eased push-in that ends exactly on
an approved camera (CAM_MASTER), rendered as a numbered PNG frame sequence for
cinematic_sync (frames/ in the web export folder).

The source .blend is opened read-only. The animated camera is added in memory;
--save writes it to a NEW .blend (save-as copy), so the source stays untouched.

Usage:
  blender -b <file.blend> --python web_intro_camera.py -- --out <export>/desktop/frames
      [--end-camera CAM_MASTER] [--frames 120] [--res 1280x720] [--samples 16]
      [--pull 0.6] [--rise 0.18] [--side -0.18] [--target-distance 1.4]
      [--only 1,120]  (render just these frames, for a framing check)
      [--save <new.blend>] [--lock <export>/RENDERING.lock]
Prints  INTRO_JSON={...}  when done.
"""
import argparse
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--end-camera", default="CAM_MASTER")
    p.add_argument("--frames", type=int, default=120)
    p.add_argument("--res", default="1280x720")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--pull", type=float, default=0.6, help="metres back along the view axis at the start")
    p.add_argument("--rise", type=float, default=0.18, help="metres higher at the start")
    p.add_argument("--side", type=float, default=-0.18, help="metres sideways (camera right +) at the start")
    p.add_argument("--target-distance", type=float, default=1.4, help="aim point on the end camera's axis")
    p.add_argument("--only", default="", help="comma list of frames to render instead of the whole range")
    p.add_argument("--save", default=None)
    p.add_argument("--lock", default=None)
    return p.parse_args(argv)


def build_camera(scene, end_cam, a):
    end_mw = end_cam.matrix_world.copy()
    end_loc = end_mw.to_translation()
    forward = (end_mw.to_quaternion() @ Vector((0, 0, -1))).normalized()
    right = (end_mw.to_quaternion() @ Vector((1, 0, 0))).normalized()
    target = end_loc + forward * a.target_distance
    start_loc = end_loc - forward * a.pull + Vector((0, 0, a.rise)) + right * a.side

    cam_data = end_cam.data.copy()
    cam_data.name = "CAM_WEB_INTRO"
    cam = bpy.data.objects.new("CAM_WEB_INTRO", cam_data)
    end_cam.users_collection[0].objects.link(cam)
    cam.rotation_mode = end_cam.rotation_mode

    end_rot = end_cam.rotation_euler.copy()
    start_rot = (target - start_loc).to_track_quat("-Z", "Y").to_euler(end_cam.rotation_mode, end_rot)

    f0, f1 = 1, a.frames
    for frame, loc, rot in ((f0, start_loc, start_rot), (f1, end_loc, end_rot)):
        cam.location, cam.rotation_euler = loc, rot
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
    # Ease out: fast at the top of the page, settling softly on the approved framing.
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.easing = "AUTO"
    _ease_layered(cam)
    return cam, start_loc, end_loc, target


def _ease_layered(cam):
    """Blender 4.4+ stores keys in layered actions (channelbags); set easing there too."""
    action = cam.animation_data.action
    layers = getattr(action, "layers", None)
    if not layers:
        return
    for layer in layers:
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "BEZIER"
                        kp.easing = "AUTO"


def configure(scene, cam, a):
    w, h = (int(v) for v in a.res.lower().split("x"))
    r = scene.render
    scene.camera = cam
    scene.frame_start, scene.frame_end = 1, a.frames
    r.fps, r.fps_base = 30, 1
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    for attr, val in (("taa_render_samples", a.samples), ("use_raytracing", True), ("use_shadows", True)):
        try:
            setattr(scene.eevee, attr, val)
        except AttributeError:
            pass
    scene.view_settings.view_transform = "AgX"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.use_file_extension = True


def main():
    a = parse_args()
    scene = bpy.context.scene
    end_cam = bpy.data.objects.get(a.end_camera)
    if end_cam is None or end_cam.type != "CAMERA":
        raise SystemExit(f"camera not found: {a.end_camera}")
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)

    cam, start_loc, end_loc, target = build_camera(scene, end_cam, a)
    configure(scene, cam, a)
    if a.save:
        os.makedirs(os.path.dirname(os.path.abspath(a.save)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save), copy=True, relative_remap=True)

    if a.lock:
        open(a.lock, "w").close()
    t0 = time.time()
    try:
        frames = [int(f) for f in a.only.split(",") if f] or list(range(1, a.frames + 1))
        for f in frames:
            scene.frame_set(f)
            scene.render.filepath = os.path.join(out, f"intro_{f:04d}")
            bpy.ops.render.render(write_still=True)
    finally:
        if a.lock and os.path.exists(a.lock):
            os.remove(a.lock)

    print("INTRO_JSON=" + json.dumps({
        "out": out, "frames": frames[0] if len(frames) == 1 else [frames[0], frames[-1], len(frames)],
        "seconds": round(time.time() - t0, 1), "res": a.res, "samples": a.samples,
        "start": [round(v, 4) for v in start_loc], "end": [round(v, 4) for v in end_loc],
        "target": [round(v, 4) for v in target], "end_camera": a.end_camera, "saved": a.save,
    }))


main()
