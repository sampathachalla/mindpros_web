"""Preview pictures of a hardware asset file; nothing is saved to it.
blender -b <HW-0xx_vNNN.blend> --factory-startup -P render_hw.py -- --out DIR [--views hero,top] [--samples 128] [--scale 100] [--cpu]"""
import argparse
import json
import sys

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--views", default="all")
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--cpu", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
S, O = bpy.context.scene, bpy.data.objects
if not a.cpu:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
    S.cycles.device = "GPU"
S.cycles.samples, S.render.resolution_percentage = a.samples, a.scale
SIZE = [S.render.resolution_x, S.render.resolution_y]
for v in ([o.name[4:] for o in O if o.name.startswith("CAM_") and o.type == "CAMERA"] if a.views == "all" else a.views.split(",")):
    S.camera = O["CAM_" + v]
    state = json.loads(S.get("mp_preview_states", "{}")).get(v, {})      # {object: {move (mm), glow, hide}} for this view only
    old = {n: (O[n].location.copy(), O[n].get("mp_glow"), O[n].hide_render) for n in state}
    for n, s in state.items():
        O[n].location += Vector(s.get("move", (0, 0, 0))) * 0.001
        O[n].hide_render = s.get("hide", False)
        if "glow" in s:
            O[n]["mp_glow"] = s["glow"]
        O[n].update_tag()
    S.render.resolution_x, S.render.resolution_y = json.loads(S.get("mp_view_size", "{}")).get(v, SIZE)
    S.render.filepath = f"{a.out}/{v}.png"
    bpy.ops.render.render(write_still=True)
    for n, (at, g, h) in old.items():
        O[n].location, O[n].hide_render = at, h
        if g is not None:
            O[n]["mp_glow"] = g
            O[n].update_tag()
