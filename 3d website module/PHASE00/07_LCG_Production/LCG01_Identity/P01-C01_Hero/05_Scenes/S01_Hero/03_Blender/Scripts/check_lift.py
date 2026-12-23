"""Clearance of the pump lift: which pump parts intersect the board or processor at each height. blender -b --factory-startup -P check_lift.py"""
import sys
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG01_Identity\_Group\03_Assembly\Scripts")
import core_set as K
P = K.parts()
dg = bpy.context.evaluated_depsgraph_get()


def tree(o, m):
    me = o.evaluated_get(dg).to_mesh()
    return BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]) if me.polygons else None


fixed = {n: tree(o, r) for n, (o, r) in P.items() if not n.startswith("HW-008_pump") and o.type == "MESH"}
for lift in (0, 1, 3, 10, 25, 44, 66, 88):
    hits = []
    for n, (o, r) in P.items():
        if n.startswith("HW-008_pump") and o.type == "MESH":
            t = tree(o, Matrix.Translation((0, 0, lift / 1000)) @ r)
            hits += [f"{n[13:]}x{m}" for m, f in fixed.items() if t and f and t.overlap(f)]
    print("LIFT", lift, "mm:", hits or "clear")
