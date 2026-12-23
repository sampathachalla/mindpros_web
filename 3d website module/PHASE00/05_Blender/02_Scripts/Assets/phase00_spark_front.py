"""Phase 00: DGX Spark front rebuilt after reference 03_spark.webp (owner request, v040).

The body, rear ports, feet, inside parts, anchors, sockets and cables stay as they are; the body is only cut at the join line.
New: a separate front section with thick side ends, a fine wire mesh that wraps over the top and bottom edges, handle plates with
deep scoops and dark fins, an engraved MindPROS name, a pin hole on each side and a small white light on the left.
Sizes read from the photo are estimates scaled to the real 150 x 150 x 50.5 mm body. No third-party brand marks.

blender -b <v039.blend> --factory-startup --python-exit-code 3 -P phase00_spark_front.py -- --out <v040.blend>
An existing --out file is never overwritten. Millimetres in the asset's own space (x right, y to the wall, z up).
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
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")

O, D = bpy.data.objects, bpy.data
ROOT = O["AST_004_DGX_Spark"]
MM = Matrix.Scale(0.001, 4)
RX90 = Matrix.Rotation(math.pi / 2, 4, "X")                # drawn (x, y) -> (x, z), facing the front

# ---- values to tune
JOIN = -64.0                                               # join line between the front section and the body
GAP = 0.22
OPEN_X, OPEN_Y = 70.2, -67.6                               # half width of the mesh opening; where the mesh starts on the top
MESH_FRONT, MESH_TOP, MESH_BOTTOM, MESH_R = -74.75, 50.3, 2.2, 3.4
PITCH, HOLE = 2.35, 0.87                                   # mesh cell size and hole radius
PLATE = (-66.0, -37.0, 7.4, 45.1)                          # left handle plate x0, x1, z0, z1; the right one is mirrored
SLOT_X, SLOT_HW, SLOT_HH = -59.0, 5.7, 17.4
MID = 26.25
SHEEN = (("LGT_Spark_Top", (0.26, 0.30, 0.24), (0.03, -0.02, 0.05), (0.22, 0.30), 0.65),        # metres from the asset: name, place, aim, size, watts
         ("LGT_Spark_Front", (0.30, -0.42, 0.05), (0.0, -0.075, 0.026), (0.10, 0.30), 0.16))


# ------------------------------------------------------------------ helpers
def finish(bm, deg=35, normals=True):
    if normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def ring(hw, hh, r, n=8, cx=0.0, cy=0.0):
    """Rounded rectangle; r is one radius, or four from the top right corner on, counter-clockwise."""
    rs = r if isinstance(r, (tuple, list)) else (r,) * 4
    out = []
    for (sx, sy, a0), q in zip(((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)), rs):
        q = min(q, hw, hh)
        for i in range(n + 1):
            t = math.radians(a0 + 90 * i / n)
            out.append((cx + sx * (hw - q) + q * math.cos(t), cy + sy * (hh - q) + q * math.sin(t)))
    return out


def loft(rings, cap0=True, cap1=True, deg=35):
    bm = bmesh.new()
    vs = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in rings]
    for A, B in zip(vs, vs[1:]):
        for i in range(len(A)):
            j = (i + 1) % len(A)
            bm.faces.new((A[i], A[j], B[j], B[i]))
    if cap0:
        bm.faces.new(vs[0][::-1])
    if cap1:
        bm.faces.new(vs[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    return finish(bm, deg)


def moved(me, *xf):
    for m in reversed(xf):
        me.transform(m if isinstance(m, Matrix) else Matrix.Translation(m))
    return me


def box(lo, hi):
    return loft([(ring((hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, 0.001, 1, (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2), z) for z in (lo[2], hi[2])])


def join(*parts):
    bm = bmesh.new()
    for me in parts:
        bm.from_mesh(me)
        D.meshes.remove(me)
    return finish(bm, normals=False)


def cut(me, *tools, bevel=0.0, deg=35):
    ob = O.new("tmp", me)
    bpy.context.scene.collection.objects.link(ob)
    temp = [ob]
    for t in tools:
        o = O.new("tmp_tool", t)
        bpy.context.scene.collection.objects.link(o)
        temp.append(o)
        md = ob.modifiers.new("Cut", "BOOLEAN")
        md.operation, md.solver, md.object = "DIFFERENCE", "EXACT", o
    if bevel:
        md = ob.modifiers.new("Edge", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = bevel, 2, "ANGLE", math.radians(60)
    bpy.context.view_layer.update()
    out = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for o in temp:
        O.remove(o, do_unlink=True)
    if not len(out.polygons):
        sys.exit("ERROR a cut removed everything")
    out.materials.clear()
    out.polygons.foreach_set("use_smooth", [True] * len(out.polygons))
    out.set_sharp_from_angle(angle=math.radians(deg))
    return out


def text(body, size, depth):
    cu = D.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.space_character = body, size, "CENTER", "CENTER", depth / 2, 1.04
    ob = O.new("tmp", cu)
    me = D.meshes.new_from_object(ob)
    O.remove(ob)
    D.curves.remove(cu)
    me.materials.clear()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    return finish(bm)


def mat(name, base, rough, metal=0.0, spec=0.5, grain=0.0, scale=3000, emit=0.0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, p = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    i = p.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value, i["Specular IOR Level"].default_value = rough, metal, spec
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (1, 0.98, 0.94, 1), emit
    if grain:                                              # bead-blasted aluminium
        tc, nz, bp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 2
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.0001
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


def put(name, me, material, group="AST_004_front"):
    """An existing object keeps its name, parent and transform; only the shape changes."""
    me.name = name[8:] + "_v3"
    idx = [p.material_index for p in me.polygons]
    me.materials.clear()
    me.materials.append(material)
    me.polygons.foreach_set("material_index", idx if name.endswith("grille") else [0] * len(idx))
    ob = O.get(name)
    if ob is None:
        ob = O.new(name, me)
        for c in O["AST_004_spark_grille"].users_collection:
            c.objects.link(ob)
        ob.parent, ob.matrix_parent_inverse = O[group], Matrix()
        bpy.context.view_layer.update()
        ob.matrix_world = ROOT.matrix_world
        bpy.context.view_layer.update()
    me.transform(ob.matrix_world.inverted() @ ROOT.matrix_world @ MM)
    ob.data = me
    ob["mp_look"] = "phase00_spark_front.py"
    return ob


ALU = (0.52, 0.415, 0.265)
body = mat("MP_Spark_Shell", ALU, 0.40, 0.96, grain=0.16, scale=4200)
wire = mat("MP_Spark_Mesh", (0.235, 0.182, 0.112), 0.44, 0.94)
shine = mat("MP_Spark_Plate", (0.50, 0.40, 0.255), 0.35, 0.90)
scoop = mat("MP_Spark_Scoop", (0.19, 0.148, 0.092), 0.50, 0.95)
dark = mat("MP_Spark_Dark", (0.010, 0.008, 0.006), 0.6, spec=0.3)
fin = mat("MP_Spark_Fin", (0.022, 0.018, 0.013), 0.5, spec=0.3)
etch = mat("MP_Spark_Engraving", (0.055, 0.042, 0.025), 0.5, 0.7)
led = mat("MP_Spark_LED", (0.8, 0.8, 0.78), 0.4, emit=9.0)

# ------------------------------------------------------------------ body: cut at the join line, everything behind it unchanged
for n in ("chassis", "cover"):
    ob = O["AST_004_spark_" + n]
    T = MM.inverted() @ ROOT.matrix_world.inverted() @ ob.matrix_world
    me = ob.data.copy()
    me.transform(T)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, JOIN + GAP, 0), plane_no=(0, -1, 0), clear_outer=True)
    me2 = finish(bm, 32, normals=False)
    D.meshes.remove(me)
    put("AST_004_spark_" + n, me2, body)

# ------------------------------------------------------------------ front section
sec = lambda i, y: (ring(75 - i, 24.25 - i, 2.5 - i), -y)
F = [sec(0.15, JOIN), sec(0, JOIN - 0.15)]
F += [sec(1.8 * (1 - math.cos(t)), -75 + 1.8 * (1 - math.sin(t))) for t in [math.radians(90 * k / 6) for k in range(7)]]
front = moved(loft(F), (0, 0, MID), RX90)
opening = loft([(ring(OPEN_X, 11, 2.2, 6, 0, OPEN_Y - 11), z) for z in (-5, 60)])
window = box((-68, -80, 5.5), (68, -60, 47))
pins = [moved(loft([(ring(1.0, 1.0, 1.0, 6), z) for z in (-2.2, 2)]), (s * 75, -69.6, z), Matrix.Rotation(s * math.pi / 2, 4, "Y")) for s, z in ((-1, 40), (1, 40), (-1, 8))]
put("AST_004_spark_front_frame", cut(front, opening, window, *pins, bevel=0.22), body)

# ------------------------------------------------------------------ wire mesh: every cell is a ring of rounded wire, then bent over the edges
FLAT_Y = -OPEN_Y + MESH_FRONT + MESH_R                     # length of the flat part on the top and the bottom (negative y direction)
TOP_LEN = OPEN_Y - (MESH_FRONT + MESH_R)
FACE_LEN = MESH_TOP - MESH_BOTTOM - 2 * MESH_R
ARC = MESH_R * math.pi / 2
S1 = FACE_LEN / 2 + ARC + TOP_LEN                          # s runs from the bottom opening to the top one, 0 in the middle of the face


def bend(x, s, d):
    """Point on the sheet at arc length s, d below its outer face."""
    g, u = (1 if s >= 0 else -1), abs(s)
    zc, yc, half = (MESH_TOP + MESH_BOTTOM) / 2, MESH_FRONT + MESH_R, FACE_LEN / 2
    if u <= half:
        return x, MESH_FRONT + d, zc + s
    if u <= half + ARC:
        t = (u - half) / MESH_R
        return x, yc - (MESH_R - d) * math.cos(t), zc + g * (half + (MESH_R - d) * math.sin(t))
    return x, yc + (u - half - ARC), zc + g * (half + MESH_R - d)


def in_plate(x, z, inset):
    x = -abs(x)
    x0, x1, z0, z1 = PLATE
    return x0 + inset < x < x1 - inset and z0 + inset < z < z1 - inset


def clear_of_slot(x, s):
    """Mesh ends under the rim of the handle plate, never inside the scoop."""
    if abs(s) > FACE_LEN / 2:
        return x, s
    cx, h = math.copysign(SLOT_X, x), SLOT_HH - SLOT_HW
    v = Vector((x - cx, s - max(-h, min(h, s))))
    q = SLOT_HW + 0.55
    if 1e-6 < v.length < q:
        w = v.normalized() * q
        return cx + w.x, s - v.y + w.y
    return x, s


bm, cells, DS = bmesh.new(), 0, PITCH * math.sqrt(3) / 2
corner = PITCH / math.sqrt(3)
LEVELS = ((None, 0.0), (0.55, 0.03), (0.18, 0.14), (0.0, 0.36), (0.0, 1.2))      # share of the way from the hole to the cell edge, depth
X1 = OPEN_X - 0.12
for j in range(-40, 41):
    s0 = j * DS
    if abs(s0) > S1 + DS:
        continue
    for i in range(-31, 32):
        x0 = (i + 0.5 * (j % 2)) * PITCH
        if abs(x0) > X1 + 0.5 * PITCH or (abs(s0) < FACE_LEN / 2 and in_plate(x0, MID + s0, 1.9)):
            continue
        rows = []
        for share, d in LEVELS:
            row = []
            for k in range(12):                            # 0, 2, 4 ... are the cell corners
                t = math.radians(30 + 30 * k)
                edge = corner if k % 2 == 0 else PITCH / 2
                hole = HOLE * (1.03 if k % 2 == 0 else 1.0)
                r = edge if share is None else hole + share * (edge - hole)
                x, s = x0 + r * math.cos(t), s0 + r * math.sin(t)
                x, s = clear_of_slot(x, s)
                row.append(bm.verts.new(bend(min(X1, max(-X1, x)), min(S1, max(-S1, s)), d)))
            rows.append(row)
        for A, B in zip(rows, rows[1:]):
            for k in range(12):
                bm.faces.new((A[k], A[(k + 1) % 12], B[(k + 1) % 12], B[k])).material_index = int(A is rows[-2])
        cells += 1
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-3)
bmesh.ops.dissolve_degenerate(bm, dist=1e-3, edges=bm.edges[:])
put("AST_004_spark_grille", finish(bm, 70), wire).data.materials.append(dark)

# dark layer behind the mesh, open where the handle scoops go through
bm, n, m = bmesh.new(), 71, 60
grid = [[bm.verts.new(bend(-X1 + 2 * X1 * i / n, -S1 + 2 * S1 * j / m, 2.6)) for i in range(n + 1)] for j in range(m + 1)]
for j in range(m):
    for i in range(n):
        q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
        c = sum((v.co for v in q), Vector()) / 4
        if c.y < MESH_FRONT + 2.7 and abs(abs(c.x) + SLOT_X) < SLOT_HW + 0.9 and abs(c.z - MID) < SLOT_HH + 0.9:
            continue
        bm.faces.new(q)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
put("AST_004_spark_grille_back", finish(bm, 60), dark)

# ------------------------------------------------------------------ handle plates, scoops, fins, engraved name
x0, x1, z0, z1 = PLATE
P_FRONT = -75.0
marks = None
for side, s in (("left", 1), ("right", -1)):
    cx, hw, hh = s * (x0 + x1) / 2, (x1 - x0) / 2, (z1 - z0) / 2
    outer, inner = 6.9, 5.2                                # rounder on the handle side
    rr = (inner, outer, outer, inner) if s > 0 else (outer, inner, inner, outer)
    L = lambda i, d: (ring(hw - i, hh - i, [q - i for q in rr], 10), -d)
    pl = loft([L(0.0, 1.7), L(0.0, 0.32), L(0.09, 0.10), L(0.32, 0.0)])
    pl.transform(Matrix.Translation((cx, MID, 0)))
    sx = s * SLOT_X
    hole = loft([(ring(SLOT_HW + g, SLOT_HH + g, SLOT_HW + g, 12, sx, MID), -d) for g, d in ((0.0, 3), (0.0, 0.45), (0.13, 0.13), (0.45, 0.0), (0.45, -1))])
    tools = [hole]
    if side == "left":
        name = lambda depth, z: moved(text("MindPROS", 5.6, depth), (-45.0, MID, z), Matrix.Rotation(-math.pi / 2, 4, "Z"))
        tools.append(name(0.7, 0.05))
        marks = moved(name(0.02, -0.28), (0, 0, 0))
    pl = cut(pl, *tools, deg=30)
    bm = bmesh.new()                                       # the flat face keeps clean edges, so it shades evenly
    bm.from_mesh(pl)
    for e in bm.edges:
        if any(q.normal.z > 0.9995 for q in e.link_faces) and not all(q.normal.z > 0.9995 for q in e.link_faces):
            e.smooth = False
    bm.to_mesh(pl)
    bm.free()
    put(f"AST_004_spark_plate_{side}", moved(pl, (0, P_FRONT, 0), RX90), shine)
    R = [(0.0, 0.0, 0.6), (0.0, 0.0, 3.0), (0.25, 0.7, 5.0), (0.8, 2.0, 6.8), (1.7, 3.9, 8.2), (2.9, 6.2, 9.1), (4.2, 9.0, 9.5)]
    sc = loft([(ring(SLOT_HW + 0.02 - i, SLOT_HH + 0.02 - k, SLOT_HW + 0.02 - i, 12, sx, MID), -d) for i, k, d in R], cap0=False, deg=60)
    put(f"AST_004_spark_recess_{side}", moved(sc, (0, P_FRONT, 0), RX90), scoop)
    wall = lambda off: sorted((s * (SLOT_X + SLOT_HW - off), s * (SLOT_X + SLOT_HW + 0.3)))
    a0, a1 = wall(0.35)
    put(f"AST_004_spark_vent_{side}", box((a0, P_FRONT + 1.6, MID - 12.5), (a1, P_FRONT + 7.0, MID + 12.5)), dark)
    b0, b1 = wall(0.45)
    put(f"AST_004_spark_fins_{side}", join(*[box((b0, P_FRONT + 2.1, MID - 11.6 + 2.1 * k), (b1, P_FRONT + 6.8, MID - 11.35 + 2.1 * k)) for k in range(12)]), fin)
put("AST_004_spark_mark", moved(marks, (0, P_FRONT, 0), RX90), etch)

# ------------------------------------------------------------------ side: rear screws stay, pin screws and the light in the front section
scr = O["AST_004_spark_side_screws"]
T = MM.inverted() @ ROOT.matrix_world.inverted() @ scr.matrix_world
me = scr.data.copy()
me.transform(T)
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0], context="VERTS")
rear = finish(bm)
D.meshes.remove(me)
disc = lambda s, r, y, z, inn: moved(loft([(ring(r, r, r, 6), 0.0), (ring(r, r, r, 6), 0.5), (ring(r - 0.15, r - 0.15, r - 0.15, 6), 0.62)]), (s * (75 - inn), y, z), Matrix.Rotation(s * math.pi / 2, 4, "Y"))
put("AST_004_spark_side_screws", join(rear, disc(-1, 0.97, -69.6, 40, 2.1), disc(1, 0.97, -69.6, 40, 2.1)), dark)
put("AST_004_spark_led", disc(-1, 0.80, -69.6, 8, 1.0), led)

# ------------------------------------------------------------------ soft light for the metal only: gives the change from dark to light
only = D.collections.new("LINK_Spark_Only")
for o in ROOT.children_recursive:
    if o.type == "MESH":
        only.objects.link(o)
for n, off, aim, size, power in SHEEN:
    li = D.lights.new(n, "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", size[0], size[1], power, (1.0, 0.96, 0.90)
    ob = O.new(n, li)
    for c in O["LGT_Key_Soft"].users_collection:
        c.objects.link(ob)
    ob.location = ROOT.matrix_world.translation + Vector(off)
    ob.rotation_euler = (Vector(off) - Vector(aim)).to_track_quat("Z", "Y").to_euler()
    ob.visible_camera = False
    ob.light_linking.receiver_collection = only
    ob.light_linking.blocker_collection = only

bpy.context.view_layer.update()
inv = ROOT.matrix_world.inverted()
pts = [inv @ o.matrix_world @ v.co * 1000 for o in ROOT.children_recursive if o.type == "MESH" for v in o.data.vertices]
print("SPARK cells", cells, "size", [round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3)],
      "faces", sum(len(o.data.polygons) for o in ROOT.children_recursive if o.type == "MESH"))
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)