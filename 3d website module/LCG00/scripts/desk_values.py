"""Writes the approved desk's positions, light strengths and glow values to JSON. Only reads the file.
blender -b MASTER.blend --factory-startup -P desk_values.py -- OUT.json"""
import json, sys, bpy
s = bpy.context.scene
glow = {}
for m in bpy.data.materials:
    if m.node_tree and not m.library:
        for n in m.node_tree.nodes:
            for i, k in enumerate(n.inputs):
                if hasattr(k, "default_value"):
                    v = k.default_value
                    if isinstance(v, (int, float)):
                        glow[f"{m.name}|{n.name}|{i}"] = v
                    elif not isinstance(v, str) and hasattr(v, "__len__"):
                        glow[f"{m.name}|{n.name}|{i}"] = list(v)
            if n.type == "VALUE":
                glow[f"{m.name}|{n.name}|out"] = n.outputs[0].default_value
json.dump({
    "world": {o.name: [list(r) for r in o.matrix_world] for o in s.objects},
    "hidden": [o.name for o in s.objects if o.hide_render],
    "energy": {o.name: o.data.energy for o in s.objects if o.type == "LIGHT"},
    "nodes": glow}, open(sys.argv[-1], "w"))
print("OBJECTS", len(s.objects))
