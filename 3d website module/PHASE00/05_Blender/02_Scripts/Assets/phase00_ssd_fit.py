"""Phase 00: put the SSD (HW-005) in the PC's M.2_1 place, under its cover (owner request, v039).

The cover, its stripes, screws and screw recesses become their own objects under AST_002_m2_1_cover_lift, so a scene can lift the
cover with one empty; the outside of the cover keeps its shape. The back of the cover is hollowed for the drive. The socket, standoff
and drive screw come from Sculta (HW-016). Everything else in the master stays as it is.

blender -b <v038.blend> --factory-startup --python-exit-code 3 -P phase00_ssd_fit.py -- --out <v039.blend>
An existing --out file is never overwritten.
"""
import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--ssd", default="v001")
ap.add_argument("--conn", default="v001")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")
O, D, S = bpy.data.objects, bpy.data, bpy.context.scene
HW = Path(__file__).resolve().parents[3] / "03_Asset_Library/03_Internal_Hardware"
BOARD, XB = O["AST_002_motherboard"], 0.036
SRC = O["AST_002_mb_covers"]
COLS = list(SRC.users_collection)                          # includes the light-linking group for the inside of the PC
F = SRC.matrix_world @ Matrix(((0, 0, -1, XB), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # u = -y, v = z, out of the board
U0, V0, U1, V1 = -0.150, 0.2645, -0.046, 0.288             # M.2_1 cover, from phase00_tower_detail.py
VC, SEAT = (V0 + V1) / 2, 0.0035                           # drive centre line; board face to the middle of the drive's board
SSD = F @ Matrix.Translation((-0.138, VC, SEAT)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")


def adopt(ob, parent, world):
    for c in COLS:
        if ob.name not in c.objects:
            c.objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix()
    bpy.context.view_layer.update()
    ob.matrix_world = world


lift = O.new("AST_002_m2_1_cover_lift", None)
lift.empty_display_size = 0.01
adopt(lift, BOARD, F @ Matrix.Translation(((U0 + U1) / 2, VC, 0.009)))
bpy.context.view_layer.update()

# ------------------------------------------------------------------ split the M.2_1 cover from the joined meshes
new = {}
for n, part in (("mb_covers", "cover"), ("mb_slashes", "cover_stripes"), ("mb_screws", "cover_screws"), ("mb_screw_wells", "cover_screw_wells")):
    ob = O["AST_002_" + n]
    T = F.inverted() @ ob.matrix_world
    mine = lambda v: U0 - .001 < (T @ v.co).x < U1 + .001 and V0 - .001 < (T @ v.co).y < V1 + .001
    me2, count = ob.data.copy(), len(ob.data.vertices)
    for me, keep in ((ob.data, False), (me2, True)):
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if mine(v) != keep], context="VERTS")
        bm.to_mesh(me)
        bm.free()
    if not len(me2.vertices) or len(me2.vertices) + len(ob.data.vertices) != count:
        sys.exit(f"ERROR split of {n} failed")
    me2.name = f"m2_1_{part}"
    o2 = O.new(f"AST_002_m2_1_{part}", me2)
    adopt(o2, lift, ob.matrix_world)
    o2["mp_status"] = "BUILT_P00_SSD_FIT"
    new[part] = o2


def solid(name, lo, hi, material, parent):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    ob = O.new(name, me)
    adopt(ob, parent, F)
    return ob


# ------------------------------------------------------------------ room for the drive in the back of the cover, with a thermal pad
cover = new["cover"]
tool = solid("tmp_room", (-0.1437, VC - 0.0113, -0.001), (-0.0545, VC + 0.0113, 0.0059), cover.data.materials[0], lift)
bpy.context.view_layer.update()
md = cover.modifiers.new("Room", "BOOLEAN")
md.operation, md.solver, md.object = "DIFFERENCE", "EXACT", tool
me = D.meshes.new_from_object(cover.evaluated_get(bpy.context.evaluated_depsgraph_get()))
cover.modifiers.clear()
cover.data = me
me.name = "m2_1_cover"
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
out = (cover.matrix_world.inverted().to_3x3() @ F.to_3x3() @ Vector((0, 0, 1))).normalized()
bm = bmesh.new()                                           # the flat front keeps a hard edge to its bevel, as before the cut
bm.from_mesh(me)
for e in bm.edges:
    flat = any(abs(f.normal.dot(out)) > 0.9995 for f in e.link_faces)
    e.smooth = not flat and e.calc_face_angle(0) < math.radians(35)
bm.to_mesh(me)
bm.free()
O.remove(tool, do_unlink=True)


def mat(name, base, rough, metal=0.0):
    m = D.materials.new(name)
    m.use_nodes = True
    i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value, i["Roughness"].default_value, i["Metallic"].default_value = (*base, 1), rough, metal
    return m


solid("AST_002_m2_1_thermal_pad", (-0.1255, VC - 0.0100, 0.00518), (-0.0675, VC + 0.0100, 0.0059), mat("MP_Thermal_Pad", (0.13, 0.15, 0.18), 0.85), lift)["mp_status"] = "BUILT_P00_SSD_FIT"

# ------------------------------------------------------------------ the drive
with D.libraries.load(str(HW / f"HW-005_SSD/04_Blender/HW-005_{a.ssd}.blend"), link=False) as (src, dst):
    dst.collections = ["HW-005_SSD"]
col = dst.collections[0]
if col.asset_data:
    col.asset_clear()
drive = list(col.objects)
for ob in drive:
    for c in COLS:
        c.objects.link(ob)
D.collections.remove(col)
root = O["HW-005__root"]
root.parent, root.matrix_parent_inverse = BOARD, Matrix()
bpy.context.view_layer.update()
root.matrix_world = SSD

# ------------------------------------------------------------------ socket, standoff and drive screw
mats = {"m2_socket": mat("MP_M2_Socket", (0.012, 0.012, 0.013), 0.42), "m2_socket_feet": D.materials["MP_SSD_Solder"], "m2_standoff": mat("MP_M2_Brass", (0.72, 0.50, 0.24), 0.32, 1.0), "m2_screw": D.materials["MP_SSD_Can"]}
before, before_m = set(O), set(D.materials)
bpy.ops.import_scene.gltf(filepath=str(HW / f"HW-016_Internal_Connectors/02_Sculta/Exports/HW-016_{a.conn}.glb"))
for ob in [o for o in O if o not in before]:
    if ob.type == "MESH":
        k = ob.name.split(".")[0]
        me = ob.data.copy()
        me.transform(ob.matrix_world)
        me.materials.clear()
        me.materials.append(mats[k])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(32))
        o2 = O.new(f"AST_002_{k.replace('m2_', 'm2_1_')}", me)
        adopt(o2, BOARD, SSD)
        o2["mp_status"] = "BUILT_P00_SSD_FIT"
    O.remove(ob, do_unlink=True)
for m in set(D.materials) - before_m:
    D.materials.remove(m)

bpy.context.view_layer.update()
off = max((root.matrix_world.translation - SSD.translation).length, max(abs(x - y) for r, q in zip(root.matrix_world, SSD) for x, y in zip(r, q)))
print("FIT drive objects", len(drive), "placement error", f"{off:.2e}", "scale", [round(x, 5) for x in root.matrix_world.to_scale()], "cover verts", len(cover.data.vertices))
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)