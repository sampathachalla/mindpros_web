"""List parts of one asset whose surfaces cut into each other, the triangle count and image links that are not relative.

blender -b FILE.blend --factory-startup -P overlap_check.py -- --root ROOT_OBJECT [--only 'part,other']     (reads only, saves nothing)
Same-parent pairs are included. Expect intended contacts such as a plug in its socket. A part fully inside another is not found.
"""
import argparse, sys
import bmesh, bpy
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True)
ap.add_argument("--only", default="", help="comma-separated name parts; at least one of a pair must match")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
root = bpy.data.objects.get(a.root)
if root is None:
    sys.exit(f"ERROR no object named {a.root}")
inv, parts, tris = root.matrix_world.inverted(), [], 0
for o in [root, *root.children_recursive]:
    if o.type == "MESH" and not o.hide_render and o.data.polygons:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(inv @ o.matrix_world)
        co = [v.co for v in bm.verts]
        parts.append((o.name, BVHTree.FromBMesh(bm), [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]))
        tris += sum(len(f.verts) - 2 for f in bm.faces)
        bm.free()
keys = [k for k in a.only.split(",") if k]
for i, (n, t, lo, hi) in enumerate(parts):
    for m, u, l2, h2 in parts[i + 1:]:
        if keys and not any(k in n or k in m for k in keys):
            continue
        if all(lo[k] <= h2[k] and l2[k] <= hi[k] for k in range(3)):
            c = len(t.overlap(u))
            if c:
                print("HIT", n, m, c)
print("PARTS", len(parts), "TRIS", tris)
print("NOT RELATIVE", [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not i.filepath.startswith("//")])
