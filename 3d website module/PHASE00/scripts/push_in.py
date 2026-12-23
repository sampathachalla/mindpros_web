"""Phase 00 test: slow push-in from CAM_MASTER to the main monitor.

The .blend is opened read-only in practice: this script never saves it.
Usage: blender -b <scene.blend> -P push_in.py -- OUT_DIR WIDTH HEIGHT SAMPLES COUNT [frame,frame,...] [cycles] [live]
Existing frames are kept, so an interrupted run can continue.
Frame 0 is exactly the approved CAM_MASTER view.
"""
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_screens  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
cycles = "cycles" in a  # high quality; EEVEE (quick, darker) without it
live = "live" in a  # monitors dark for live website content, plus their corners per frame
a = [v for v in a if v not in ("cycles", "live")]
out, w, h, samples, count = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
frames = [int(v) for v in a[5].split(",")] if len(a) > 5 else range(count)

s = bpy.context.scene
master = bpy.data.objects["CAM_MASTER"]
screen = bpy.data.objects["AST_005_Screen"]
pts = [screen.matrix_world @ Vector(c) for c in screen.bound_box]
centre = sum(pts, Vector()) / 8

cam = bpy.data.objects.new("CAM_PUSH_IN_TEST", master.data.copy())
s.collection.objects.link(cam)
start = master.matrix_world.translation.copy()
end = Vector((centre.x, centre.y - 0.62, centre.z))
aim0 = Vector((start.x, centre.y, start.z))
lens0, shift0 = cam.data.lens, cam.data.shift_y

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
os.makedirs(out, exist_ok=True)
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

if live:
    live_screens.turn_off()
quads = {}
t0 = time.time()
for f in frames:
    t = f / (count - 1)
    e = t * t * (3 - 2 * t)
    pos = start.lerp(end, e)
    pos.x -= 0.16 * math.sin(math.pi * e)  # gentle sideways arc, for parallax
    aim = aim0.lerp(centre, e)
    cam.location = pos
    cam.rotation_euler = (aim - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens0 + (26 - lens0) * e
    cam.data.shift_y = shift0 * (1 - e)
    cam.data.dof.focus_distance = (aim - pos).length
    cam.data.dof.aperture_fstop = 22 * (1.8 / 22) ** e  # sharp at the start, shallow at the end
    if live:
        bpy.context.view_layer.update()
        quads[f] = live_screens.corners(s, cam)
    if os.path.exists(os.path.join(out, f"frame_{f:04d}.webp")):
        continue
    s.render.filepath = os.path.join(out, f"frame_{f:04d}.webp")
    bpy.ops.render.render(write_still=True)
if live:
    live_screens.save(os.path.join(out, "screens.json"), quads)
print(f"DONE {len(list(frames))} frames in {time.time() - t0:.1f} s")
