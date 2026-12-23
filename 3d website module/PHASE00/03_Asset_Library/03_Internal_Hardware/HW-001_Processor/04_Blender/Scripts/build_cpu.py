"""HW-001 processor (v005: dark laser print and calmer light on the lid, same shape as v004): close-up, standalone version for LCG01 scenes 03-05 (pump lift, layer separation, socket). The approved PC keeps v001.
Hard shapes come from 02_Sculta/Exports/HW-001_vNNN.glb; contact pads, capacitors, test pads, marks, engraving, materials, anchors and the preview
light are made here. The desk master is not opened. An existing .blend is never overwritten.

blender -b --factory-startup --python-exit-code 3 -P build_cpu.py -- --glb v002 --out v002 [--glb-out]
Sizes in mm. z = 0 at the contact plane (underside of the substrate), +z away from the board, origin at the package centre.
Placing it in the PC frame of v001 (origin on the board at the socket centre, -X out of the board): PC = Rot_Y(-90 deg) applied to this frame, so z -> -x.
Layers are separate objects so a shot can lift them apart: lid, tim, die (with underfill), substrate. The die has six light zones driven by its
custom properties glow_1..glow_6 (0 = off), in 3 columns x 2 rows, zone 1 at -x/-y.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--glb", default="v002")
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
OUT = HOME / "04_Blender" / f"HW-001_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)
T = Matrix.Translation

# ------------------------------------------------------------------ tunable values (mm)
P = dict(sub=40.0, sub_t=1.2, flange=36.0, notch=5.0, lid_top=5.2, die=(18.0, 16.0), die_z=(1.27, 2.02), pad_pitch=0.9, pad_r=0.31, pad_n=41,
         zones=(3, 2), explode={"lid": 22.0, "tim": 14.0, "die": 7.0}, glow_colour=(0.02, 0.42, 1.0), glow_strength=1.4)


# ------------------------------------------------------------------ materials
def principled(name):
    m = M.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=0.0, scale=9000):
    m, nt, p = principled(name)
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


def brushed(name, base, rough):
    """Nickel lid: fine straight brushing along x."""
    m, nt, p = principled(name)
    i = p.inputs
    i["Base Color"].default_value, i["Metallic"].default_value, i["Roughness"].default_value = (*base, 1), 1.0, rough
    n = nt.nodes
    tc, mp, nz, rr, bp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeBump")
    mp.inputs["Scale"].default_value = (60.0, 9000.0, 60.0)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, 6
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough - 0.05, rough + 0.05
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.05, 0.00001
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs[0], nz.inputs["Vector"]); L(nz.outputs[0], rr.inputs["Value"])
    L(rr.outputs[0], i["Roughness"]); L(nz.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], i["Normal"])
    return m


def die_material():
    """Silicon with a thin-film sheen and a block pattern; zone k glows by the object's custom property glow_k."""
    m, nt, p = principled("MP_CPU_Die")
    i, n, L = p.inputs, nt.nodes, nt.links.new
    i["Base Color"].default_value, i["Metallic"].default_value, i["Roughness"].default_value = (0.020, 0.016, 0.040, 1), 0.35, 0.2
    if "Thin Film Thickness" in i:
        i["Thin Film Thickness"].default_value, i["Thin Film IOR"].default_value = 300.0, 1.46
    tc, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    brick = n.new("ShaderNodeTexBrick")                     # circuit blocks
    brick.offset, brick.squash_frequency = 0.0, 1
    brick.inputs["Scale"].default_value, brick.inputs["Mortar Size"].default_value = 1400.0, 0.06
    brick.inputs["Brick Width"].default_value, brick.inputs["Row Height"].default_value = 0.55, 0.32
    brick.inputs["Color1"].default_value, brick.inputs["Color2"].default_value = (0.05, 0.04, 0.10, 1), (0.03, 0.035, 0.08, 1)
    brick.inputs["Mortar"].default_value = (0.01, 0.01, 0.015, 1)
    L(tc.outputs["Object"], brick.inputs["Vector"])
    big = n.new("ShaderNodeTexBrick")                       # functional blocks of different sizes
    big.offset, big.squash, big.squash_frequency = 0.35, 0.6, 2
    big.inputs["Scale"].default_value, big.inputs["Mortar Size"].default_value = 110.0, 0.035
    big.inputs["Brick Width"].default_value, big.inputs["Row Height"].default_value = 0.62, 0.41
    big.inputs["Color1"].default_value, big.inputs["Color2"].default_value = (1, 1, 1, 1), (0.55, 0.6, 1.0, 1)
    big.inputs["Mortar"].default_value = (0.15, 0.15, 0.2, 1)
    L(tc.outputs["Object"], big.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    L(brick.outputs["Color"], mix.inputs["A"]); L(big.outputs["Color"], mix.inputs["B"])
    L(mix.outputs["Result"], i["Base Color"])
    cols, rows = P["zones"]
    w, h = P["die"]

    def math_node(op, a_, b_):
        mn = n.new("ShaderNodeMath")
        mn.operation = op
        for k, v in enumerate((a_, b_)):
            if isinstance(v, (int, float)):
                mn.inputs[k].default_value = v
            else:
                L(v, mn.inputs[k])
        return mn.outputs[0]

    col = math_node("FLOOR", math_node("DIVIDE", math_node("ADD", sep.outputs[0], w / 2000), w / 1000 / cols), 0)
    row = math_node("FLOOR", math_node("DIVIDE", math_node("ADD", sep.outputs[1], h / 2000), h / 1000 / rows), 0)
    zone = math_node("ADD", math_node("MULTIPLY", math_node("MINIMUM", math_node("MAXIMUM", row, 0), rows - 1), cols),
                     math_node("MINIMUM", math_node("MAXIMUM", col, 0), cols - 1))
    total = None
    for k in range(cols * rows):
        at = n.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "OBJECT", f"glow_{k + 1}"
        eq = n.new("ShaderNodeMath")
        eq.operation = "COMPARE"
        L(zone, eq.inputs[0])
        eq.inputs[1].default_value, eq.inputs[2].default_value = k, 0.5
        term = math_node("MULTIPLY", eq.outputs[0], at.outputs["Fac"])
        total = term if total is None else math_node("ADD", total, term)
    block = math_node("SUBTRACT", 1.0, brick.outputs["Fac"])   # 1 on blocks, 0 in the mortar
    L(math_node("MULTIPLY", math_node("MULTIPLY", total, block), P["glow_strength"]), i["Emission Strength"])
    i["Emission Color"].default_value = (*P["glow_colour"], 1)
    return m


MASK = mat("MP_CPU_Solder_Mask", (0.010, 0.032, 0.024), 0.30, spec=0.5, coat=0.2, grain=0.10, scale=5000)
FR4 = mat("MP_CPU_Board_Edge", (0.16, 0.13, 0.07), 0.6)
GOLD = mat("MP_CPU_Gold", (0.85, 0.56, 0.22), 0.22, metal=1.0, grain=0.05, scale=12000)
NICKEL = brushed("MP_CPU_Lid_Nickel", (0.46, 0.45, 0.43), 0.33)
ETCH = mat("MP_CPU_Lid_Etch", (0.022, 0.021, 0.020), 0.70, spec=0.25)              # laser-blackened: readable in any light
DIE = die_material()
UNDERFILL = mat("MP_CPU_Underfill", (0.012, 0.012, 0.013), 0.45)
TIM = mat("MP_CPU_TIM", (0.36, 0.36, 0.37), 0.65, metal=0.3, grain=0.6, scale=1800)
CERAMIC = mat("MP_CPU_Ceramic", (0.30, 0.19, 0.10), 0.42)
ENDCAP = mat("MP_CPU_End_Cap", (0.70, 0.69, 0.67), 0.33, metal=1.0)
SOLDER = mat("MP_CPU_Solder", (0.66, 0.67, 0.69), 0.28, metal=1.0)
TRACE = mat("MP_CPU_Trace", (0.016, 0.045, 0.032), 0.28, spec=0.5)


# ------------------------------------------------------------------ geometry helpers (mm)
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


def box(cx, cy, z0, w, d, h, bevel=0.02):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * w, cy + v.co.y * d, z0 + (v.co.z + 0.5) * h))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.3 * min(w, d, h)), segments=2, profile=0.5, affect="EDGES")
    return done(bm)


def discs(pts, r, z, h, n=16):
    bm = bmesh.new()
    for x, y in pts:
        lo = [bm.verts.new((x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z)) for i in range(n)]
        hi = [bm.verts.new((v.co.x, v.co.y, z + h)) for v in lo]
        bm.faces.new(hi)
        bm.faces.new(lo[::-1])
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    return done(bm, 60, fix=False)


def prism(pts, z, h):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z)) for x, y in pts]
    hi = [bm.verts.new((x, y, z + h)) for x, y in pts]
    bm.faces.new(hi)
    bm.faces.new(lo[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    return done(bm, 30)


def lines(paths, w, z, h=0.012):
    bm = bmesh.new()
    for p in paths:
        p = [Vector(q) for q in p]
        d = (p[1] - p[0]).normalized()
        nrm = Vector((-d.y, d.x)) * w / 2
        q = [p[0] + nrm, p[1] + nrm, p[1] - nrm, p[0] - nrm]
        lo = [bm.verts.new((v.x, v.y, z)) for v in q]
        hi = [bm.verts.new((v.x, v.y, z + h)) for v in q]
        bm.faces.new(hi)
        for i in range(4):
            bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    return done(bm, fix=False)


FONT = {k: bpy.data.fonts.load(f"C:/Windows/Fonts/{f}") for k, f in (("b", "arialbd.ttf"), ("r", "arial.ttf"))}


def text(body, size, x, y, z, f="r", h=0.006, align="CENTER"):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.font, cu.resolution_u = body, size, align, "CENTER", h / 2, FONT[f], 4
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(T((x, y, z + h / 2)))
    return me


def joined(pairs, name):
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


def two_ended(L_, W, H):
    e = L_ * 0.22
    return joined([(box(0, 0, 0.02, L_ - e, W * 0.94, H * 0.94, 0.02), CERAMIC)] + [(box(s * (L_ - e) / 2, 0, 0.015, e, W, H, 0.04), ENDCAP) for s in (-1, 1)] +
                  [(box(s * (L_ - e * 0.7) / 2, 0, 0, e * 1.5, W * 1.15, 0.03, 0.01), SOLDER) for s in (-1, 1)], "cap")


# ------------------------------------------------------------------ asset structure
COL = bpy.data.collections.new("HW-001_Processor_v2")
S.collection.children.link(COL)
ROOT = O.new("HW-001__root", None)
ROOT.empty_display_size = 0.01
COL.objects.link(ROOT)
ROOT["mp_explode_mm"] = json.dumps(P["explode"])
ROOT["mp_pc_frame"] = "PC v001 frame = Rot_Y(-90 deg) of this frame (z -> -x); origins coincide (contact plane on the board surface)"


def part(name, me, at=(0, 0, 0), bevel=0.0):
    if me.name != name:
        me.name = name
    me.transform(MM @ T(-Vector(at)))
    ob = O.new(f"HW-001__{name}", me)
    COL.objects.link(ob)
    ob.parent, ob.location = ROOT, Vector(at) * 0.001
    if bevel:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap, b.harden_normals = bevel * 0.001, 2, "ANGLE", math.radians(40), True, True
        ob.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HOME / f"02_Sculta/Exports/HW-001_{a.glb}.glb"))
G = {}
for o in [o for o in O if o not in before]:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(MM.inverted() @ o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        G[o.name.split(".")[0]] = done(bm, 20)
for o in [o for o in O if o not in before]:
    O.remove(o, do_unlink=True)
for m in [m for m in M if not m.name.startswith("MP_CPU")]:
    M.remove(m)

# ------------------------------------------------------------------ substrate: board, contact pads, capacitors in the lid notches, test pads, marks
s2, t = P["sub"] / 2, P["sub_t"]
sub = G["cpu_substrate"]
sub.materials.clear()
sub.materials.append(MASK)
sub.materials.append(FR4)
for f in sub.polygons:
    f.material_index = 0 if abs(f.normal.z) > 0.97 else 1
n, pitch = P["pad_n"], P["pad_pitch"]
half = (n - 1) / 2
pads = [((i - half) * pitch, (j - half) * pitch) for i in range(n) for j in range(n)
        if not (abs(i - half) < 1.5 and abs(j - half) < 6) and not (i + j < 3)]          # centre keep-out strip and pin-1 corner (estimate)
pad_me = discs(pads, P["pad_r"], -0.02, 0.02)
caps, cap_rects = [], []
cap = two_ended(1.0, 0.5, 0.5)
for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):                                     # 2 x 4 capacitors in each lid notch
    for k in range(8):
        x, y = sx * (14.4 + (k % 2) * 1.9 + 0.5), sy * (13.9 + (k // 2) * 1.35 + 0.4)
        c = cap.copy()
        c.transform(T((x, y, t)))
        caps.append(c)
        cap_rects.append((x, y, 1.15, 0.58))
bpy.data.meshes.remove(cap)
edge_pts = [(c, s * 19.2) for s in (-1, 1) for c in [(-17.1 + 0.9 * i) for i in range(39)] if abs(c) < 12.6] + \
           [(s * 19.2, c) for s in (-1, 1) for c in [(-17.1 + 0.9 * i) for i in range(39)] if abs(c) < 12.6]
test = discs(edge_pts, 0.22, t, 0.015)
stubs = lines([[(x, y), (x * 0.955, y * 0.955) if abs(x) > abs(y) else (x, y * 0.955)] for x, y in edge_pts], 0.12, t - 0.006)
tri_top = prism([(-19.4, -19.4), (-17.6, -19.4), (-19.4, -17.6)], t, 0.012)
tri_bot = prism([(-19.4, -19.4), (-17.6, -19.4), (-19.4, -17.6)], -0.012, 0.012)
part("substrate", joined([(sub, MASK), (pad_me, GOLD), (test, GOLD), (stubs, TRACE), (tri_top, GOLD), (tri_bot, GOLD)] + [(c, CERAMIC) for c in caps], "substrate"), bevel=0.05)

# ------------------------------------------------------------------ die (with underfill), sheet, lid
dz0, dz1 = P["die_z"]
die = part("die", joined([(G["cpu_die"], DIE), (G["cpu_underfill"], UNDERFILL)], "die"), (0, 0, dz1))
for k in range(P["zones"][0] * P["zones"][1]):
    die[f"glow_{k + 1}"] = 0.0
die["mp_zones"] = "3 columns x 2 rows over the die top; zone 1 at -x/-y, zones run along +x then +y; glow_k 0..1"
part("tim", joined([(G["cpu_tim"], TIM)], "tim"), (0, 0, 2.095))
lz = P["lid_top"]
etch = [(text("MindPROS", 4.6, 0, 5.4, lz, "b"), ETCH), (text("PROCESSOR  ·  HW-001", 1.35, 0, 2.0, lz), ETCH),
        (text("MP-4040   REV 002", 1.15, 0, -0.4, lz), ETCH), (text("DESIGNED BY MINDPROS INC.", 0.95, 0, -9.6, lz), ETCH)]
dm = [((i - 4.5) * 0.36 - 6.0, (j - 4.5) * 0.36 - 5.2) for i in range(10) for j in range(10) if (i * 7 + j * 3 + i * j) % 3 != 0 or i in (0, 9) or j in (0, 9)]
etch.append((joined([(box(x, y, lz, 0.33, 0.33, 0.006, 0), ETCH) for x, y in dm], "code"), ETCH))
lid = part("lid", joined([(G["cpu_lid"], NICKEL)] + etch, "lid"), (0, 0, lz), bevel=0.12)

# ------------------------------------------------------------------ anchors: forward = local -Z, up = local +Y (project rule)
ANCH = []
for nme, at, fwd, use in (("CPU_LID_TOP", (0, 0, lz), (0, 0, -1), "lid surface centre; the cooler cold plate sits here"),
                          ("CPU_LID_ENGRAVING", (0, 5.4, lz), (0, 0, -1), "MindPROS engraving"),
                          ("CPU_DIE", (0, 0, (dz0 + dz1) / 2), (0, 0, -1), "die centre (same name as the v001 handoff)"),
                          ("CPU_DIE_TOP", (0, 0, dz1), (0, 0, -1), "die surface; six light zones"),
                          ("CPU_CONTACTS", (0, 0, 0), (0, 0, 1), "contact plane, looks up at the pads from below"),
                          ("CPU_SEAT", (0, 0, 0), (0, 0, -1), "seat on the socket contacts (HW-014 CPU_SEAT)")):
    e = O.new(nme, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.004, ROOT, Vector(at) * 0.001
    e.rotation_mode, e.rotation_euler = "XYZ", Vector(fwd).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": nme, "position_mm": [round(c, 3) for c in at], "forward": list(fwd), "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview light and cameras (not part of the asset)
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
fl = O.new("PREVIEW_floor", box(0, 0, -1.2, 900, 900, 1.0, 0))
fl.data.transform(MM)
fl.data.materials.append(mat("MP_CPU_Preview_Floor", (0.003, 0.0035, 0.0045), 0.6, spec=0.25))
PV.objects.link(fl)
for nme, at, to, sx, sy_, w, c in (("KEY", (-150, -40, 120), (0, 0, 2), 90, 70, 0.55, (1, 0.97, 0.93)), ("SHEEN", (-160, 150, 145), (0, 0, 2), 180, 160, 0.115, (1, 0.98, 0.95)), ("RIM", (70, 110, 25), (0, 0, 3), 14, 120, 0.05, (0.2, 0.46, 1)),
                                   ("FILL", (90, -70, 80), (0, 0, 2), 90, 90, 0.08, (0.85, 0.92, 1)), ("UNDER", (40, -60, -70), (0, 0, 0), 90, 90, 0.35, (0.9, 0.93, 1))):
    li = bpy.data.lights.new(f"LGT_{nme}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx / 1000, sy_ / 1000, w, c
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
for nme, at, to, lens, f in (("CAM_hero", (95, -118, 105), (0, 0, 2.5), 90, 32), ("CAM_layers", (120, -150, 115), (0, 0, 12), 70, 40),
                             ("CAM_lid", (26, -54, 66), (0, 1, 5.2), 95, 64), ("CAM_die", (38, -56, 62), (0, 0, 9.0), 100, 25),
                             ("CAM_under", (70, -95, -68), (0, 0, 0), 90, 32)):
    cd = bpy.data.cameras.new(nme)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.001, 5
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
    ob = O.new(nme, cd)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
O["LGT_UNDER"].hide_render = True                           # render_cpu.py turns it on for the underside view
S.camera = O["CAM_hero"]
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.018, 0.024, 1)
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.render.engine, S.render.resolution_x, S.render.resolution_y = "CYCLES", 1600, 900
S.cycles.samples, S.cycles.use_denoising = 96, True

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def tree(ob):
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    t_ = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me.vertices], [p.vertices for p in me.polygons])
    e.to_mesh_clear()
    return t_


parts = {k: O[f"HW-001__{k}"] for k in ("lid", "tim", "die", "substrate")}
trees = {k: tree(o) for k, o in parts.items()}
touch = {f"{a_} / {b_}": len(trees[a_].overlap(trees[b_])) for i, a_ in enumerate(trees) for b_ in list(trees)[i + 1:] if trees[a_].overlap(trees[b_])}
fl_half, notch = P["flange"] / 2, P["notch"]
under_lid = [r for r in cap_rects if not (abs(r[0]) - r[2] / 2 > fl_half - notch + 0.2 and abs(r[1]) - r[3] / 2 > fl_half - notch + 0.2)]
off_board = [r for r in cap_rects if abs(r[0]) + r[2] / 2 > s2 - 0.2 or abs(r[1]) + r[3] / 2 > s2 - 0.2]
pts = [(o.matrix_world @ v.co) for o in COL.objects if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices]
lo, hi = ([round(f(p[i] for p in pts) * 1000, 3) for i in range(3)] for f in (min, max))
rep = {"asset": "HW-001", "version": a.out, "size_mm": [round(h - l, 3) for l, h in zip(lo, hi)], "min": lo, "max": hi, "contact_pads": len(pads),
       "capacitors": len(cap_rects), "capacitors_under_lid": under_lid, "capacitors_off_board": off_board,
       "touching_parts": touch, "touching_note": "lid flange on substrate, sheet on die and in the lid cavity, underfill on substrate: bonded layers (intended)",
       "objects": len(COL.objects), "triangles": sum(len(o.evaluated_get(dg).data.loop_triangles) for o in COL.objects if o.type == "MESH"),
       "anchors": ANCH, "parameters": {k: v for k, v in P.items()}, "materials": sorted(m.name for m in M if "Preview" not in m.name)}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-001_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "materials", "parameters")}))
