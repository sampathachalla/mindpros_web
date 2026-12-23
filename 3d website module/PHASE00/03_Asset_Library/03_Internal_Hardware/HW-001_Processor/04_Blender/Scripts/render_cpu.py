"""Preview renders of the processor file; nothing is saved. -- --out DIR --views hero,layers,lid,die,under [--samples 64]
layers and die lift the layers by the root's mp_explode_mm; die also lights zones 1 and 4 to test the glow."""
import argparse, json, sys
import bpy
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--views", default="hero,layers,lid,die,under"); ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
ex = json.loads(O["HW-001__root"]["mp_explode_mm"])
base = {k: O[f"HW-001__{k}"].location.z for k in ex}
die = O["HW-001__die"]
for v in a.views.split(","):
    S.camera = O["CAM_" + v]
    if v in ("layers", "die"):
        for k, dz in ex.items():
            O[f"HW-001__{k}"].location.z = base[k] + dz / 1000
    if v == "die":
        O["HW-001__lid"].hide_render = O["HW-001__tim"].hide_render = True
        die["glow_1"], die["glow_4"] = 1.0, 0.45
    O["PREVIEW_floor"].hide_render = v == "under"
    O["LGT_UNDER"].hide_render = v != "under"
    S.render.filepath = f"{a.out}/{v}.png"
    bpy.ops.render.render(write_still=True)
    for k in ex:
        O[f"HW-001__{k}"].location.z = base[k]
    O["HW-001__lid"].hide_render = O["HW-001__tim"].hide_render = False
    die["glow_1"] = die["glow_4"] = 0.0
