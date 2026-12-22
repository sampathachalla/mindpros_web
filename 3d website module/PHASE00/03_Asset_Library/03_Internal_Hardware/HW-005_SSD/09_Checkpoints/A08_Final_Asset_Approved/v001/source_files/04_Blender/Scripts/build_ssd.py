"""HW-005 SSD: M.2 2280 drive as a standalone, reusable asset. Hard shapes come from 02_Sculta/Exports/HW-005_vNNN.glb; solder balls,
small parts, traces, print, label, materials, anchors and the preview light are made here. The desk master is not opened.

blender -b --factory-startup --python-exit-code 3 -P build_ssd.py -- --glb v001 --out v001 [--glb-out]
All sizes below are mm: x across the board, y = 0 at the connector edge to 80 at the screw end, z = 0 at the board middle, parts on +z.
Every chip, the label and the small parts are separate objects, so a scene can lift them apart. An existing .blend is never overwritten.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--glb", default="v001")
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
OUT = HOME / "04_Blender" / f"HW-005_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)
TOP = 0.37                                                 # board surface
T = Matrix.Translation


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=0.0, scale=9000):
    m = M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    i = p.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Specular IOR Level"].default_value, i["Coat Weight"].default_value, i["Coat Roughness"].default_value = spec, coat, 0.15
    if grain:
        tc, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 3
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.00002
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


MASK = mat("MP_SSD_Solder_Mask", (0.006, 0.008, 0.010), 0.34, spec=0.45, grain=0.12, scale=5000)
TRACE = mat("MP_SSD_Trace", (0.013, 0.019, 0.024), 0.30, spec=0.5)
FR4 = mat("MP_SSD_Board_Edge", (0.085, 0.066, 0.030), 0.6)
GOLD = mat("MP_SSD_Gold", (0.83, 0.53, 0.19), 0.24, metal=1.0, grain=0.05, scale=12000)
SUB = mat("MP_SSD_Substrate", (0.012, 0.022, 0.016), 0.4)
MOLD = mat("MP_SSD_Mold", (0.014, 0.014, 0.015), 0.52, spec=0.4, grain=0.35, scale=16000)
LASER = mat("MP_SSD_Laser_Print", (0.17, 0.17, 0.175), 0.6)
SILK = mat("MP_SSD_Silkscreen", (0.62, 0.63, 0.64), 0.55)
SOLDER = mat("MP_SSD_Solder", (0.66, 0.67, 0.69), 0.28, metal=1.0)
CERAMIC = mat("MP_SSD_Ceramic", (0.30, 0.19, 0.10), 0.42)
RESIST = mat("MP_SSD_Resistor", (0.012, 0.012, 0.013), 0.3)
ENDCAP = mat("MP_SSD_End_Cap", (0.70, 0.69, 0.67), 0.33, metal=1.0)
FERRITE = mat("MP_SSD_Ferrite", (0.020, 0.020, 0.022), 0.6, grain=0.4, scale=14000)
STEEL = mat("MP_SSD_Can", (0.62, 0.62, 0.60), 0.3, metal=1.0)
LABEL = mat("MP_SSD_Label", (0.010, 0.011, 0.013), 0.38, spec=0.45, coat=0.15)
WHITE = mat("MP_SSD_Label_White", (0.74, 0.75, 0.76), 0.45)
BLUE = mat("MP_SSD_Label_Blue", (0.0, 0.055, 0.50), 0.4)
HOLE = mat("MP_SSD_Hole", (0.002, 0.002, 0.002), 0.6)


# ------------------------------------------------------------------ geometry (mm)
def done(bm, deg=35, fix=True):
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    if len(me.polygons):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def box(cx, cy, z0, w, d, h, bevel=0.03):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * w, cy + v.co.y * d, z0 + (v.co.z + 0.5) * h))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.3 * min(w, d, h)), segments=2, profile=0.5, affect="EDGES")
    return done(bm)


def discs(pts, r, z, h, n=20):
    bm = bmesh.new()
    for x, y in pts:
        lo = [bm.verts.new((x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z)) for i in range(n)]
        hi = [bm.verts.new((v.co.x, v.co.y, z + h)) for v in lo]
        bm.faces.new(hi)
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    return done(bm, fix=False)


def balls(pts, r, z):
    bm = bmesh.new()
    for x, y in pts:
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r, matrix=T((x, y, z)) @ Matrix.Diagonal((1, 1, 0.55, 1)))
    return done(bm, 60)


def lines(paths, w, z, h=0.012):
    """Flat copper traces under the solder mask, with proper corner joints."""
    bm = bmesh.new()
    for pts in paths:
        p = [Vector(q) for i, q in enumerate(pts) if i == 0 or (Vector(q) - Vector(pts[i - 1])).length > 1e-4]
        side = []
        for i in range(len(p)):
            d0 = (p[i] - p[i - 1]).normalized() if i else (p[1] - p[0]).normalized()
            d1 = (p[i + 1] - p[i]).normalized() if i < len(p) - 1 else d0
            n = Vector((-(d0 + d1).y, (d0 + d1).x)).normalized()
            k = w / 2 / max(0.5, n.dot(Vector((-d0.y, d0.x))))
            side.append([bm.verts.new((*(p[i] + n * s * k), zz)) for s, zz in ((1, z), (1, z + h), (-1, z + h), (-1, z))])
        for A, B in zip(side, side[1:]):
            for j in range(3):
                bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    return done(bm, fix=False)


FONT = {k: bpy.data.fonts.load(f"C:/Windows/Fonts/{f}") for k, f in (("b", "arialbd.ttf"), ("r", "arial.ttf"))}


def text(body, size, x, y, z, rot=0, f="r", align="CENTER", flip=False, h=0.012):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.font, cu.resolution_u = body, size, align, "CENTER", h / 2, FONT[f], 4
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(T((x, y, z)) @ (Matrix.Rotation(math.pi, 4, "Y") if flip else Matrix()) @ Matrix.Rotation(math.radians(rot), 4, "Z"))
    return me


def joined(pairs, name):
    """[(mesh, material)] -> one mesh with one slot per material."""
    bm, mats = bmesh.new(), []
    for me, m in pairs:
        if m not in mats:
            mats.append(m)
        n = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f.material_index = mats.index(m)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


# ------------------------------------------------------------------ asset structure
COL = bpy.data.collections.new("HW-005_SSD")
S.collection.children.link(COL)
ROOT = O.new("HW-005__root", None)
ROOT.empty_display_size = 0.005
COL.objects.link(ROOT)


def part(name, me, at=(0, 0, 0), bevel=0.0):
    """Mesh drawn in board space; the object's pivot is put at `at`."""
    if me.name != name:
        me.name = name
    me.transform(MM @ T(-Vector(at)))
    ob = O.new(f"HW-005__{name}", me)
    COL.objects.link(ob)
    ob.parent, ob.location = ROOT, Vector(at) * 0.001
    if bevel:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap = bevel * 0.001, 2, "ANGLE", math.radians(40), True
        b.harden_normals = True
        w = ob.modifiers.new("Normals", "WEIGHTED_NORMAL")
        w.keep_sharp, w.weight = True, 100
    return ob


before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HOME / f"02_Sculta/Exports/HW-005_{a.glb}.glb"))
G = {}
for o in [o for o in O if o not in before]:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(MM.inverted() @ o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts[:], edges=bm.edges[:])
        G[o.name.split(".")[0]] = done(bm, 32)
for o in [o for o in O if o not in before]:
    O.remove(o, do_unlink=True)
for m in [m for m in M if not m.name.startswith("MP_SSD")]:
    M.remove(m)


def shell(n, dx=0, dy=0, dz=0):
    me = G[n].copy()
    me.transform(T((dx, dy, dz)))
    return me


# ------------------------------------------------------------------ board and contacts
pcb = shell("ssd_pcb")
pcb.materials.clear()
pcb.materials.append(MASK)
pcb.materials.append(FR4)
for f in pcb.polygons:
    f.material_index = 0 if abs(f.normal.z) > 0.97 else 1
part("board", pcb)
for n, src in (("contacts_top", "ssd_contacts_top"), ("contacts_bottom", "ssd_contacts_bottom"), ("screw_pad_top", "ssd_pad_top"), ("screw_pad_bottom", "ssd_pad_bottom")):
    part(n, joined([(shell(src), GOLD)], n))


# ------------------------------------------------------------------ chips
def ring_balls(cx, cy, w, d, pitch, rows=2):
    nx, ny = int((w - 0.8) / pitch), int((d - 0.8) / pitch)
    return [(cx + (i - nx / 2) * pitch, cy + (j - ny / 2) * pitch) for i in range(nx + 1) for j in range(ny + 1)
            if min(i, nx - i) < rows or min(j, ny - j) < rows]


def chip(name, base, top, cx, cy, w, d, zt, prints, shift=0, pitch=0.8):
    me = [(shell(base, 0, shift), SUB), (shell(top, 0, shift), MOLD), (balls(ring_balls(cx, cy, w, d, pitch), 0.21, 0.45), SOLDER)]
    me += [(text(b, s, cx + x, cy + y, zt + 0.002, f=f, h=0.006), LASER) for b, s, x, y, f in prints]
    return part(name, joined(me, name), (cx, cy, TOP), 0.05)


NAND2 = 21.5                                               # second memory chip, further along the board
chip("controller", "ssd_controller_base", "ssd_controller_top", -4.2, 22.4, 12, 12, 1.49,
     [("MindPROS", 1.75, 0, 2.0, "b"), ("NVMe CONTROLLER", 0.85, 0, 0.1, "r"), ("HW-005 U1", 0.85, 0, -1.4, "r")])
chip("dram", "ssd_dram_base", "ssd_dram_top", 6.55, 22.5, 7.5, 11, 1.34, [("MindPROS", 1.15, 0, 1.4, "b"), ("DRAM", 0.8, 0, 0, "r"), ("HW-005 U2", 0.7, 0, -1.2, "r")])
for k, dy in ((1, 0), (2, NAND2)):
    chip(f"nand_{k}", "ssd_nand_base", "ssd_nand_top", 0, 40 + dy, 12, 18, 1.55,
         [("MindPROS", 1.75, 0, 2.2, "b"), ("3D NAND FLASH", 0.9, 0, 0.2, "r"), (f"HW-005 U{k + 2}", 0.85, 0, -1.4, "r")], dy)


# ------------------------------------------------------------------ small parts: one mesh each, placed as linked copies
def two_ended(name, L, W, H, body):
    e = L * 0.22
    return joined([(box(0, 0, 0.02, L - e, W * 0.94, H * 0.94, 0.02), body)] + [(box(s * (L - e) / 2, 0, 0.015, e, W, H, 0.04), ENDCAP) for s in (-1, 1)] +
                  [(box(s * (L - e * 0.7) / 2, 0, 0, e * 1.5, W * 1.15, 0.03, 0.01), SOLDER) for s in (-1, 1)], name)


def leadless(name, w, d, h, n, m=MOLD):
    p = 0.5
    me = [(box(0, 0, 0.03, w, d, h - 0.03, 0.04), m)]
    for i in range(n):
        u = (i - (n - 1) / 2) * p
        me += [(box(x, y, 0, sx, sy, 0.12, 0.02), SOLDER) for x, y, sx, sy in ((u, d / 2, 0.24, 0.26), (u, -d / 2, 0.24, 0.26), (w / 2, u, 0.26, 0.24), (-w / 2, u, 0.26, 0.24))]
    return joined(me + [(discs([(-w / 2 + 0.55, -d / 2 + 0.55)], 0.16, h - 0.004, 0.008), LASER)], name)


coil = shell("ssd_coil", dz=0.53)
LIBR = {                                                   # name: (mesh, footprint x, footprint y, height)
    "cap_0201": (two_ended("cap_0201", 0.6, 0.3, 0.3, CERAMIC), 0.6, 0.35, 0.32), "cap_0402": (two_ended("cap_0402", 1.0, 0.5, 0.5, CERAMIC), 1.0, 0.58, 0.52),
    "cap_0603": (two_ended("cap_0603", 1.6, 0.8, 0.8, CERAMIC), 1.6, 0.92, 0.82), "res_0402": (two_ended("res_0402", 1.0, 0.5, 0.35, RESIST), 1.0, 0.58, 0.37),
    "bulk_cap": (joined([(box(0, 0, 0.05, 3.5, 2.8, 1.1, 0.12), RESIST), (box(-1.35, 0, 1.146, 0.45, 2.5, 0.008, 0), LASER)] +
                        [(box(s * 1.7, 0, 0, 0.35, 2.2, 0.5, 0.05), SOLDER) for s in (-1, 1)], "bulk_cap"), 3.75, 2.8, 1.16),
    "coil": (joined([(coil, FERRITE)] + [(box(s * 1.08, 0, 0, 0.42, 1.9, 0.16, 0.03), SOLDER) for s in (-1, 1)], "coil"), 2.6, 2.0, 1.04),
    "power_ic": (leadless("power_ic", 4, 4, 0.8, 7), 4.26, 4.26, 0.8), "small_ic": (leadless("small_ic", 2, 2, 0.6, 3), 2.26, 2.26, 0.6),
    "crystal": (joined([(box(0, 0, 0, 2.0, 1.6, 0.2, 0.03), CERAMIC), (box(0, 0, 0.2, 1.75, 1.35, 0.3, 0.08), STEEL)], "crystal"), 2.0, 1.6, 0.5)}
for me, *_ in LIBR.values():
    me.transform(MM)
AC = [7.6, 6.9, 5.6, 4.9, 3.6, 2.9, 1.6, 0.9, -0.4, -1.1, -2.4, -3.1]   # pairs in the high-speed lines
P = [("cap_0201", x, 5.4, 90) for x in AC]
P += [("bulk_cap", -8.6, 10.4, 90), ("bulk_cap", 8.6, 10.4, 90), ("power_ic", 0.4, 10.6, 0)]
P += [("coil", x, y, 0) for x in (-4.7, 5.3) for y in (9.2, 12.4)]
P += [("cap_0402", x, y, 90) for x in (-2.65, 3.4) for y in (8.9, 10.5, 12.1)]
P += [("cap_0603", -8.6, 13.4, 0), ("cap_0603", 8.6, 13.4, 0)]
P += [("res_0402" if i in (3, 4, 7) else "cap_0402", -9 + 1.8 * i, 14.8, 0) for i in range(11)]
P += [("cap_0402", x, 29.7, 90) for x in (-9.4, -8.2)] + [("res_0402", x, 29.7, 90) for x in (4.6, 5.8)] + [("crystal", 8.5, 29.6, 0)]
P += [("cap_0402", s * x, 33 + 2.8 * i + dy, 90) for dy in (0, NAND2) for s in (-1, 1) for x in (7.5, 9.2) for i in range(6)]
P += [("res_0402", -9.4 + 1.5 * i, 72.6, 90) for i in range(4)] + [("small_ic", -7.4, 75.8, 0), ("small_ic", 7.4, 75.8, 0)]
P += [("cap_0603", 5.2, 72.6, 0), ("cap_0603", 8.0, 72.6, 0), ("cap_0402", -4.6, 75.4, 90), ("cap_0402", 4.6, 75.4, 90)]
rects = [("controller", -4.2, 22.4, 12, 12), ("dram", 6.55, 22.5, 7.5, 11), ("nand_1", 0, 40, 12, 18), ("nand_2", 0, 40 + NAND2, 12, 18), ("screw_pad", 0, 78.6, 5.5, 2.8)]
SMALL = O.new("HW-005__small_parts", None)
SMALL.empty_display_size, SMALL.parent = 0.003, ROOT
COL.objects.link(SMALL)
for i, (n, x, y, r) in enumerate(P, 1):
    me, w, d, _ = LIBR[n]
    rects.append((f"{n}#{i}", x, y, *((d, w) if r else (w, d))))
    ob = O.new(f"HW-005__{n}_{i:03d}", me)
    COL.objects.link(ob)
    ob.parent, ob.location, ob.rotation_euler.z = SMALL, Vector((x, y, TOP)) * 0.001, math.radians(r)

# ------------------------------------------------------------------ traces, vias, print
Z = TOP - 0.002
top_pins = [9.25 - 0.5 * (i + 4 * (i // 29)) for i in range(34)]
paths, used = [], set()
for k, x in enumerate(AC):                                 # connector -> coupling capacitor -> controller
    pin = min((p for p in top_pins if p not in used), key=lambda p: abs(p - x))
    used.add(pin)
    tx = 0.9 - 0.85 * k
    d = abs(x - tx)
    paths += [[(pin, 1.9), (pin, 3.0), (x, 3.0 + abs(pin - x)), (x, 5.2)], [(x, 5.6), (x, 6.6), (tx, 6.6 + d), (tx, 16.8)]]
stubs = [(p, 2.9 + 0.45 * (i % 2)) for i, p in enumerate(top_pins) if p not in used]
paths += [[(x, 1.9), (x, y)] for x, y in stubs]
paths += [[(1.6, 17.7 + 0.4 * i), (3.0, 17.7 + 0.4 * i)] for i in range(25)]
paths += [[(-6.4 + 0.4 * i, 28.2), (-6.4 + 0.4 * i, 29.0), (-5.2 + 0.4 * i, 30.2), (-5.2 + 0.4 * i, 31.2)] for i in range(20)]
paths += [[(-5.0 + 0.4 * i, 48.8), (-5.0 + 0.4 * i, 52.7)] for i in range(26)]
edge = [(s * 10.55, 5.6 + 2.4 * i) for s in (-1, 1) for i in range(31)]
free = [(x, y) for x, y in edge if not any(abs(x - r[1]) < r[3] / 2 + 0.3 and abs(y - r[2]) < r[4] / 2 + 0.3 for r in rects)]
bot_pins = [9.0 - 0.5 * (i + 4 * (i // 29)) for i in range(33)]
ends = [(p, 3.3 + 0.5 * (i % 2)) for i, p in enumerate(bot_pins)]
low = [[(x, 2.4), (x, y)] for x, y in ends]
low += [[(-3.0 + 0.45 * i, 6.0), (-3.0 + 0.45 * i, 9.0), (-8.6 + 0.45 * i, 14.6), (-8.6 + 0.45 * i, 27.0)] for i in range(14)]
tips = [q for p in low[len(ends):] for q in (p[0], p[-1])]
VIA = 0.17
part("traces_top", joined([(lines(paths, 0.13, Z), TRACE), (discs(stubs + free, VIA, Z, 0.013), TRACE), (discs(stubs + free, 0.075, Z, 0.0145), HOLE)], "traces_top"))
bot = joined([(lines(low, 0.13, Z), TRACE), (discs(ends + tips + edge, VIA, Z, 0.013), TRACE), (discs(ends + tips + edge, 0.075, Z, 0.0145), HOLE),
              (discs([(4.0 + 1.6 * i, 32 + 1.6 * j) for i in range(4) for j in range(3)], 0.42, Z, 0.016, 32), GOLD)], "traces_bottom")
bot.transform(Matrix.Diagonal((1, 1, -1, 1)))
bot.flip_normals()
part("traces_bottom", bot)
sy = TOP + 0.004
tags = [("M", 1.2, -4.75, 3.35, 0), ("U1", 0.8, -10.0, 15.75, 0), ("U2", 0.8, 9.9, 28.65, 0), ("C1", 0.75, -8.6, 7.7, 0), ("C2", 0.75, 8.6, 7.7, 0), ("U5", 0.7, 0.4, 7.75, 0),
        ("Y1", 0.7, 10.2, 30.6, 0), ("MindPROS", 1.15, -7.4, 78.3, 0), ("HW-005", 0.95, 7.2, 78.3, 0)]
part("print_top", joined([(text(b, s, x, y, sy, r, "b"), SILK) for b, s, x, y, r in tags], "print_top"))
part("print_bottom", joined([(text(b, s, x, y, -sy, r, f, flip=True), SILK) for b, s, x, y, r, f in
                             (("MindPROS", 3.6, 0, 67.5, 0, "b"), ("SSD  M.2 2280  HW-005 REV 001", 1.15, 0, 64.0, 0, "r"), ("KEY M", 1.1, -7.6, 5.6, 0, "b"))], "print_bottom"))

# ------------------------------------------------------------------ label on the two memory chips
LZ, LY = 1.552, 50.75
bm = bmesh.new()
hw, hh, r = 10.3, 20.1, 0.9
ol = [(sx * (hw - r) + r * math.cos(math.radians(q + 10 * i)), LY + sy_ * (hh - r) + r * math.sin(math.radians(q + 10 * i)))
      for sx, sy_, q in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(10)]
lo, hi = ([bm.verts.new((x, y, z)) for x, y in ol] for z in (LZ, LZ + 0.08))
bm.faces.new(hi)
bm.faces.new(lo[::-1])
for i in range(len(ol)):
    j = (i + 1) % len(ol)
    bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
zt = LZ + 0.08 + 0.003


def lt(b, s, u, v, m, f="r", align="LEFT"):               # u along the drive from the left end of the label, v up
    return text(b, s, -v, LY - hh + u, zt, 90, f, align, h=0.008), m


part("label", joined([(done(bm), LABEL), (box(-8.1 + 7.4, LY - hh + 1.6, zt - 0.004, 14.8, 0.7, 0.008, 0), BLUE),
                      lt("MindPROS", 6.2, 3.4, 2.9, WHITE, "b"), lt("NVMe SOLID STATE DRIVE", 1.75, 3.7, -2.0, WHITE), lt("M.2 2280   |   KEY M   |   PCIe x4", 1.35, 3.7, -5.0, LASER),
                      lt("HW-005", 1.6, 38.4, 6.0, WHITE, "b", "RIGHT"), lt("REV 001", 1.2, 38.4, 4.0, LASER, "r", "RIGHT")], "label"), (0, LY, LZ))

# ------------------------------------------------------------------ anchors: forward = local -Z, up = local +Y (project rule)
ANCH = []
for n, at, fwd, use in (("SSD_CONNECTOR", (0, 0, 0), (0, -1, 0), "signal and power entry, slot side"), ("SSD_SCREW", (0, 80, 0), (0, 0, -1), "mounting screw centre"),
                        ("SSD_OVERVIEW", (0, 40, 60), (0, 0, -1), "whole drive"), ("SSD_CONTROLLER", (-4.2, 22.4, 1.49), (0, 0, -1), "controller top"),
                        ("SSD_DRAM", (6.55, 22.5, 1.34), (0, 0, -1), "memory cache top"), ("SSD_NAND_1", (0, 40, 1.55), (0, 0, -1), "storage chip 1 top"),
                        ("SSD_NAND_2", (0, 40 + NAND2, 1.55), (0, 0, -1), "storage chip 2 top"), ("SSD_POWER", (0.4, 10.6, 1.17), (0, 0, -1), "power chip top")):
    e = O.new(n, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.004, ROOT, Vector(at) * 0.001
    e.rotation_mode, e.rotation_euler = "XYZ", Vector(fwd).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": n, "position_mm": list(at), "forward": list(fwd), "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview light and cameras (not part of the asset)
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
fl = O.new("PREVIEW_floor", box(0, 40, -1.41, 1600, 1600, 1.0, 0))
fl.data.transform(MM)
fl.data.materials.append(mat("MP_SSD_Preview_Floor", (0.010, 0.011, 0.013), 0.42, spec=0.4))
PV.objects.link(fl)
for n, at, to, sx, sy_, w, c in (("KEY", (90, 190, 170), (0, 45, 0), 160, 90, 1.5, (1, 0.97, 0.93)), ("RIM", (-170, 60, 60), (0, 40, 0), 30, 200, 0.26, (0.2, 0.46, 1)),
                                 ("FILL", (60, -150, 150), (0, 30, 0), 140, 140, 0.45, (0.85, 0.92, 1))):
    li = bpy.data.lights.new(f"LGT_{n}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx / 1000, sy_ / 1000, w, c
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
for n, at, to, lens, f in (("CAM_hero", (84, -52, 84), (0, 37, 0), 62, 90), ("CAM_top", (0, 40, 240), (0, 40, 0), 85, 200), ("CAM_connector", (17, -26, 20), (-1, 8.5, 0.3), 56, 90),
                           ("CAM_chips", (24, 1, 21), (0, 21, 0.6), 60, 90)):
    cd = bpy.data.cameras.new(n)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.001, 10
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
    ob = O.new(n, cd)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler() if n != "CAM_top" else (0, 0, math.radians(90))
S.camera = O["CAM_hero"]
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.024, 0.03, 1)
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.render.engine, S.render.resolution_x, S.render.resolution_y = "CYCLES", 1600, 900
S.cycles.samples, S.cycles.use_denoising = 96, True

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
pts = [(o.name, o.matrix_world @ v.co) for o in COL.objects if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices]
lo, hi = ([round(f(p[i] for _, p in pts) * 1000, 3) for i in range(3)] for f in (min, max))
clash = [(p[0], q[0]) for i, p in enumerate(rects) for q in rects[i + 1:] if abs(p[1] - q[1]) < (p[3] + q[3]) / 2 - 1e-6 and abs(p[2] - q[2]) < (p[4] + q[4]) / 2 - 1e-6]
off = [r[0] for r in rects if abs(r[1]) + r[3] / 2 > 11 or r[2] - r[4] / 2 < 4 or r[2] + r[4] / 2 > 80.01]
under = [n for n, x, y, r in P if 30.65 < y < 70.85 and TOP + LIBR[n][3] > LZ]
rep = {"size_mm": [round(h - l, 3) for l, h in zip(lo, hi)], "min": lo, "max": hi, "height_above_board": round(hi[2] - TOP, 3), "height_limit_S3": 1.5, "part_overlaps": clash,
       "outside_component_area": off, "touching_label": under, "small_parts": len(P), "objects": len(COL.objects), "triangles": sum(len(o.evaluated_get(dg).data.loop_triangles) or
       sum(len(f.vertices) - 2 for f in o.evaluated_get(dg).data.polygons) for o in COL.objects if o.type == "MESH"), "anchors": ANCH, "materials": sorted(m.name for m in M if "Preview" not in m.name)}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-005_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "materials")}))