"""Sharp close-up of one part of a camera view, for comparing with the same crop of the reference.

blender -b FILE.blend --factory-startup -P render_region.py -- --camera CAM --root ROOT_OBJECT --region 0.45,0.28,0.62,0.60 --out crop.png [--full 4096] [--samples 32]
Region: fractions of the picture, from the top left. Other objects are hidden from the camera and from reflections. The .blend is not saved.
"""
import argparse, sys
import bpy

ap = argparse.ArgumentParser()
for n in ("camera", "root", "region", "out"):
    ap.add_argument("--" + n, required=True)
ap.add_argument("--full", type=int, default=4096, help="longest side of the whole view in pixels; only the region is rendered")
ap.add_argument("--aspect", type=float, default=1.0, help="width / height of the reference")
ap.add_argument("--samples", type=int, default=32)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
O, s = bpy.data.objects, bpy.context.scene
for n in (a.camera, a.root):
    if n not in O:
        sys.exit(f"ERROR no object named {n}")
x0, y0, x1, y1 = (float(v) for v in a.region.split(","))
r = s.render
r.resolution_x, r.resolution_y = (a.full, round(a.full / a.aspect)) if a.aspect >= 1 else (round(a.full * a.aspect), a.full)
if (x1 - x0) * r.resolution_x > 1280 or (y1 - y0) * r.resolution_y > 1400:
    sys.exit("ERROR the crop is too large; lower --full or choose a smaller region")
r.resolution_percentage, r.use_border, r.use_crop_to_border = 100, True, True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for d in p.devices:
    d.use = d.type == "OPTIX"
r.engine = "CYCLES"
s.cycles.device = "GPU" if any(d.use for d in p.devices) else "CPU"
s.cycles.samples, s.cycles.use_denoising = a.samples, True
s.camera = O[a.camera]
tree = {O[a.root], *O[a.root].children_recursive}
for o in O:
    if o not in tree and o.type in ("MESH", "CURVE", "FONT"):
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
r.image_settings.file_format, r.filepath = "PNG", a.out
bpy.ops.render.render(write_still=True)
print("SAVED", a.out)
