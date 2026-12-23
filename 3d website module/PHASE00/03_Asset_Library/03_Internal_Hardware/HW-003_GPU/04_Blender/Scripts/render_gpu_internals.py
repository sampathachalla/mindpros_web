"""Preview renders of the GPU internals file; nothing is saved.
  blender -b HW-003_internals_vNNN.blend --python render_gpu_internals.py -- --out DIR [--shots hero_closed,R1,R2,R3,hero_open,plug] [--samples 64]
Each shot: (camera, regions opened, glow)."""
import argparse, sys
import bpy
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--shots", default="hero_closed,R1,R2,R3,hero_open,plug"); ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
S.cycles.device, S.cycles.samples = "GPU", a.samples
SHOTS = {"hero_closed": ("CAM_hero", (), 0.0), "R1": ("CAM_R1", (1,), 0.0), "R2": ("CAM_R2", (2,), 0.6), "R3": ("CAM_R3", (3,), 1.5),
         "hero_open": ("CAM_hero", (1, 2, 3), 0.6), "plug": ("CAM_plug", (), 0.0)}
park = {k: O[f"HW-003I__cut_R{k}"].location.x for k in (1, 2, 3)}
for name in a.shots.split(","):
    cam, opened, glow = SHOTS[name]
    for k in (1, 2, 3):
        O[f"HW-003I__cut_R{k}"].location.x = 0.0 if k in opened else park[k]
    O["HW-003I__traces"]["mp_glow"] = glow
    O["HW-003I__gpu_die"]["mp_glow"] = glow * 0.5
    S.camera = O[cam]
    S.render.filepath = f"{a.out}/{name}.png"
    bpy.ops.render.render(write_still=True)
