"""Preview renders of the SSD file; nothing is saved. -- --out DIR --views hero,top,connector,chips,under,apart [--samples 64]"""
import argparse, math, sys
import bpy
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--views", default="hero,top,connector,chips,under,apart"); ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
root = O["HW-005__root"]
for v in a.views.split(","):
    cam = {"under": "hero", "apart": "hero"}.get(v, v)
    S.camera = O["CAM_" + cam]
    if v == "under":                                       # turned over, lying on its chips
        root.rotation_euler.y, root.location.z = math.pi, 0.00125
    if v == "apart":
        for n, z in (("label", 15), ("nand_1", 6), ("nand_2", 6), ("controller", 6), ("dram", 6), ("small_parts", 2.5)):
            O["HW-005__" + n].location.z += z / 1000
        S.camera.data.lens, S.camera.data.shift_y = 52, 0.03
    S.render.filepath = f"{a.out}/{v}.png"
    bpy.ops.render.render(write_still=True)
    root.rotation_euler.y = root.location.z = 0