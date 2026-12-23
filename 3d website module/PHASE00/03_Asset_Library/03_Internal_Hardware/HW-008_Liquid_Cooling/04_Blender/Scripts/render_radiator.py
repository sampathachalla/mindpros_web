"""Preview renders of the radiator file; nothing is saved. -- --out DIR --views hero,macro,tank,side,fans [--samples 64]"""
import argparse, sys
import bpy
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--views", default="hero,low,macro,tank,side,fans"); ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
for v in a.views.split(","):
    S.camera = O["CAM_" + v]
    S.render.filepath = f"{a.out}/{v}.png"
    bpy.ops.render.render(write_still=True)
