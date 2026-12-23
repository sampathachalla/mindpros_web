"""Preview renders of the tubes file at several lift amounts; nothing is saved.
  blender -b HW-008_tubes_vNNN.blend --python render_tubes.py -- --out DIR [--views hero,pump,side] [--lifts 0,18,36] [--samples 64]"""
import argparse, sys
import bpy
from mathutils import Vector
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--views", default="hero,pump,side"); ap.add_argument("--lifts", default="0,18,36")
ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
lift, root = O["HW-008T__pump_lift"], O["HW-008T__root"]
rest, axis = lift.location.copy(), Vector(root["mp_lift_axis"])
for mm in [float(x) for x in a.lifts.split(",")]:
    lift.location = rest + axis * mm * 0.001
    for v in a.views.split(","):
        S.camera = O["CAM_" + v]
        S.render.filepath = f"{a.out}/{v}_lift{int(mm):02d}.png"
        bpy.ops.render.render(write_still=True)
