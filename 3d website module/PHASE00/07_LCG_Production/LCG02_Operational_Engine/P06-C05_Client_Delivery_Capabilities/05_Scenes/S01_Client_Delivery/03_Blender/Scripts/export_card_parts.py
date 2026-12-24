"""Light copies of the approved graphics card parts for the live 3D draft. The approved file is only read.
  blender -b --factory-startup -P export_card_parts.py -- OUT_DIR     one OBJ for every part and material, metres, z up
"""
import os, sys
import bpy
import numpy as np
SRC = r"F:\mindpros\03_Asset_Library\03_Internal_Hardware\HW-003_GPU\04_Blender\HW-003_parts_v001.blend"
OUT = sys.argv[sys.argv.index("--") + 1]
HIDDEN = ("MC_Solder", "MC_Underfill", "HW_Solder", "MC_Term")   # under the parts, never seen
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
dg = bpy.context.evaluated_depsgraph_get()
mats = {}


def boxes(v, tri):
    """One box for every loose piece: enough for hundreds of tiny parts seen from a distance."""
    par = np.arange(len(v))
    e = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]]])
    while True:                                               # spread the lowest number through each piece
        low = np.minimum(par[e[:, 0]], par[e[:, 1]])
        new = par.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        new = new[new]
        if (new == par).all():
            break
        par = new
    used = np.unique(tri)
    V, F = [], []
    lo, hi = np.full((len(v), 3), 1e9), np.full((len(v), 3), -1e9)
    np.minimum.at(lo, par[used], v[used])
    np.maximum.at(hi, par[used], v[used])
    for g in np.unique(par[used]):
        a, b, n = lo[g], hi[g], len(V)
        if (b - a)[:2].max() < .0007:
            continue
        V += [(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]
        F += [[n + i for i in q] for q in ((4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))]
    return np.array(V), np.array(F)


for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if not o.name.startswith("HW-003_parts__") or o.type != "MESH":
        continue
    me = o.evaluated_get(dg).to_mesh()
    me.transform(o.matrix_world)
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    tri, mi = np.empty(len(me.loop_triangles) * 3, int), np.empty(len(me.loop_triangles), int)
    me.loop_triangles.foreach_get("vertices", tri)
    me.loop_triangles.foreach_get("material_index", mi)
    tri = tri.reshape(-1, 3)
    part = o.name[14:]
    for i, s in enumerate(o.material_slots):
        m = s.material
        t = tri[mi == i]
        if not len(t) or m.name in HIDDEN:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b:
            mats[m.name] = [*(round(x, 4) for x in b.inputs["Base Color"].default_value[:3]), round(b.inputs["Metallic"].default_value, 3), round(b.inputs["Roughness"].default_value, 3)]
        vv, tt = boxes(v, t) if part == "small_parts" else (v, t)
        if not len(tt):
            continue
        used, tt = np.unique(tt, return_inverse=True)
        tt = tt.reshape(-1, 3) + 1
        with open(os.path.join(OUT, f"{part}@{m.name}.obj"), "w") as f:
            f.write("".join("v %.6f %.6f %.6f\n" % tuple(p) for p in vv[used]))
            f.write("".join("f %d %d %d\n" % tuple(p) for p in tt))
        print("PART", part, m.name, len(tt))
    o.evaluated_get(dg).to_mesh_clear()
import json
json.dump(mats, open(os.path.join(OUT, "materials.json"), "w"), indent=1)