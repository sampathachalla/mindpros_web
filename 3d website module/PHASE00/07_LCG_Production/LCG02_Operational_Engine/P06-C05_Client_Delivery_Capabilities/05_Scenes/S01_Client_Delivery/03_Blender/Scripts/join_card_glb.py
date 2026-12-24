"""Joins the lightened parts into one GLB for the website draft: one object for every part, named as in HW-003_parts.
  blender -b --factory-startup -P join_card_glb.py -- LIGHT_DIR MATERIALS.json OUT.glb
Fans 2 and 3 use the meshes of fan 1. Metres, y up in the file (glTF)."""
import json, math, os, sys
import bpy
import numpy as np
IN, MATS, OUT = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
spec, mats, parts = json.load(open(MATS)), {}, {}


def material(n):
    if n not in mats:
        r, g, b, metal, rough = spec.get(n, (.05, .05, .05, 0, .5))
        m = mats[n] = bpy.data.materials.new(n)
        m.use_nodes = True
        i = m.node_tree.nodes["Principled BSDF"].inputs
        i["Base Color"].default_value, i["Metallic"].default_value, i["Roughness"].default_value = (r, g, b, 1), metal, rough
    return mats[n]


for f in sorted(os.listdir(IN)):
    if f.endswith(".obj"):
        part, mat = f[:-4].split("@")
        V, F = [], []
        for l in open(os.path.join(IN, f)):
            if l.startswith("v "):
                V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith("f "):
                F.append([int(x.split("/")[0]) - 1 for x in l.split()[1:4]])
        parts.setdefault(part, []).append((mat, V, F))
total = 0
for part, groups in parts.items():
    V, F, M = [], [], []
    for i, (mat, v, f) in enumerate(groups):
        F += [[len(V) + a for a in t] for t in f]
        V += v
        M += [i] * len(f)
    V = np.array(V)
    mid = np.zeros(3)
    if part.endswith("rotor"):                                # turns about its own middle
        mid = np.array(((-.0998 - .1008) / 2, -.00225, 0))
    me = bpy.data.meshes.new(part)
    me.from_pydata((V - mid).tolist(), [], F)
    for mat, _v, _f in groups:
        me.materials.append(material(mat))
    me.polygons.foreach_set("material_index", M)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.validate()
    me.set_sharp_from_angle(angle=math.radians(35))
    total += len(me.polygons)
    for k in range(3 if part.startswith("fan_1") else 1):
        o = bpy.data.objects.new(part.replace("fan_1", f"fan_{k + 1}"), me)
        o.location = mid + np.array((.098 * k, 0, 0))
        bpy.context.scene.collection.objects.link(o)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_yup=True, export_animations=False, export_apply=False)
print("GLB", total, "triangles", len(bpy.data.objects), "objects", os.path.getsize(OUT))
for o in bpy.data.objects:
    if "fan" in o.name or o.name in ("cover", "board", "power_socket"):
        print("AT", o.name, [round(x * 1000, 1) for x in o.location], [round(x * 1000, 1) for x in o.dimensions])