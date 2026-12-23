"""Preview renders of the fan file; nothing is saved. -- --out DIR --views hero,front,back,hub,apart [--samples 64]"""
import argparse, sys
import bpy
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--views", default="hero,front,back,hub,apart"); ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
rotor = O["HW-007__rotor"]
for v in a.views.split(","):
    S.camera = O["CAM_" + {"apart": "hero"}.get(v, v)]
    if v == "apart":                                       # rotor lifted out of the frame along its axis
        rotor.location.z += 0.045
    S.render.filepath = f"{a.out}/{v}.png"
    bpy.ops.render.render(write_still=True)
    rotor.location.z = 0
