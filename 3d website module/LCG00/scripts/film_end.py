"""Where LCG02's film ends: its camera, one part of the computer, and its lights. Changes nothing.
blender -b ../LCG01/blend/LCG01_LCG02_one_film_v002.blend -P film_end.py -- OUT.json"""
import json
import sys

import bpy

s = bpy.context.scene
s.frame_set(1270)
dg = bpy.context.evaluated_depsgraph_get()
rows = lambda m: [list(r) for r in m]
part = next(rows(i.matrix_world) for i in dg.object_instances if i.is_instance and i.object.original.name == "AST_002_case_left_glass")
out = {"part": part, "camera": rows(s.camera.evaluated_get(dg).matrix_world), "lens": s.camera.data.lens, "lights": []}
for o in s.objects:
    if o.type == "LIGHT" and o.name.startswith("CIRCLE_"):
        e = o.evaluated_get(dg)
        if e.data.energy > 0:
            out["lights"].append({"data": o.data.name, "energy": e.data.energy, "color": list(e.data.color), "matrix": rows(e.matrix_world)})
# The lights inside the computer: they move with it.
out["inside"] = [{"data": i.object.original.data.name, "name": i.object.original.name, "energy": i.object.data.energy, "color": list(i.object.data.color), "matrix": rows(i.matrix_world)}
                 for i in dg.object_instances if i.is_instance and i.object.type == "LIGHT" and i.object.data.energy > 0]
print("INSIDE", [(x["name"], round(x["energy"], 2)) for x in out["inside"]])
json.dump(out, open(sys.argv[-1], "w"), indent=1)
print("SAVED", len(out["lights"]), "lights")
