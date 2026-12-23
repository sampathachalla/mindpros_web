"""Phase 00 look match, steps 2 and 3: detailed PC tower (AST-002) after 01_pc.png and 00_master.webp.

Hard shapes of the pump (HW-008) and graphics card (HW-003) come from Sculta GLB files; the rest is built here.

Keeps the tower root, its position and envelope, the corner screen, the processor/cooler asset (AST-001) and every anchor.
Replaces the visible low-detail parts. No third-party brand marks: only the MindPROS mark is used.

blender -b <v023.blend> --factory-startup --python phase00_tower_detail.py -- --previews <dir> [--views close,ref,master]
        [--samples 32] [--out <vNNN.blend>]            (an existing --out file is never overwritten)
Tower space: x -0.16 (left glass) .. 0.16, y -0.235 (front) .. 0.235, z 0 .. 0.47, metres.
"""
import argparse
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--previews", required=True)
ap.add_argument("--views", default="close,master")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--out")
ap.add_argument("--scale", type=int, default=100, help="render size in percent")
ap.add_argument("--board-drop", type=float, default=71.0, help="moves the board, CPU, cooler, memory and the four signal anchors down (mm), as measured in 01_pc.png; owner approved in pass 02")
ap.add_argument("--crop", action="store_true", help="master view: only the PC area")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if a.out and Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")

scene, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
HW = Path(__file__).resolve().parents[3] / "03_Asset_Library/03_Internal_Hardware"
ROOT = O["AST_002_PC_Tower"]
RW = ROOT.matrix_world.copy()
rnd = random.Random(7)
TAU = math.tau
BD = a.board_drop / 1000

# ------------------------------------------------------------------ frames (right, up -> outward normal)


def frame(x, y, o):
    x, y = Vector(x).normalized(), Vector(y).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


def LEFT(x):            # seen from the left glass: u = -y, v = z
    return frame((0, -1, 0), (0, 0, 1), (x, 0, 0))


def FRONT(y):           # seen from the front: u = x, v = z
    return frame((1, 0, 0), (0, 0, 1), (0, y, 0))


def TOP(z):
    return Matrix.Translation((0, 0, z))


CH_A, CH_B = Vector((-0.16, -0.144, 0)), Vector((-0.0715, -0.235, 0))      # 45.8 deg, 127 mm: solved from 01_pc.png, confirmed by 00_master.webp


def CHAMFER(out=0.0):   # the angled corner: u from its centre, v = z
    d = (CH_B - CH_A).normalized()
    m = frame(d, (0, 0, 1), (CH_A + CH_B) / 2)
    m.translation += m.to_3x3().col[2] * out
    return m


# ------------------------------------------------------------------ geometry helpers (all return meshes in tower space)
def smooth(me, deg=32):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def curve_mesh(cu, mat):
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)       # plain curve: no scene evaluation needed
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(mat)
    return smooth(me)


def plate(outline, holes=(), t=0.002, bevel=0.0003, fr=Matrix(), res=1):
    """Flat part with holes and bevelled edges. The front face lies on the frame plane, the body goes behind it."""
    cu = bpy.data.curves.new("tmp", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    bevel = min(bevel, t * 0.45)
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = t / 2 - bevel, bevel, res, -bevel
    for pts in (outline, *holes):
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    return curve_mesh(cu, fr @ Matrix.Translation((0, 0, -t / 2)))


def tube(pts, r, res=3, seg=8):
    cu = bpy.data.curves.new("tmp", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", r, res, seg, True
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for p, q in zip(s.bezier_points, pts):
        p.co, p.handle_left_type, p.handle_right_type = q, "AUTO", "AUTO"
    return curve_mesh(cu, Matrix())


def box(lo, hi, bevel=0.0004, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(lo), Vector(hi)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.4 * min(hi - lo)), segments=seg, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    return smooth(me)


def taper(lower, z0, upper, z1):
    """Sloped side wall between two outlines with the same number of points."""
    bm = bmesh.new()
    a_, b_ = [bm.verts.new((*q, z0)) for q in lower], [bm.verts.new((*q, z1)) for q in upper]
    for i in range(len(a_)):
        j = (i + 1) % len(a_)
        bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    return me


def rrect(x0, y0, x1, y1, r=0.003, n=5):
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def crect(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def circle(cx, cy, r, n=72):
    return [(cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n)) for i in range(n)]


def ribbon(pts, w):
    """Mitred outline around an open polyline."""
    P = [Vector(p) for p in pts]
    left, right = [], []
    for i, p in enumerate(P):
        d0 = (p - P[i - 1]).normalized() if i else (P[1] - p).normalized()
        d1 = (P[i + 1] - p).normalized() if i < len(P) - 1 else d0
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
        n = (n0 + n1).normalized()
        k = w / 2 / max(n.dot(n0), 0.3)
        left.append(tuple(p + n * k))
        right.append(tuple(p - n * k))
    return left + right[::-1]


def text(body, size, fr, t=0.0002, align="LEFT", font="segoeuib.ttf"):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x = body, size, t / 2, align
    p = Path(r"C:\Windows\Fonts") / font
    if p.exists():
        cu.font = bpy.data.fonts.load(str(p), check_existing=True)
    return curve_mesh(cu, fr @ Matrix.Translation((0, 0, t / 2)))


def sculta(rel, offset=(0, 0, 0), bevel=0.0):
    """Shapes made in Sculta (GLB): {part name: mesh in tower space}; optional small edge bevel."""
    before = set(O)
    bpy.ops.import_scene.gltf(filepath=str(HW / rel))
    new, out = [o for o in O if o not in before], {}
    for ob in new:
        if ob.type != "MESH":
            continue
        me = ob.data.copy()
        me.transform(Matrix.Translation(offset) @ ob.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        if bevel:
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
            sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30)]
            bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        for at in list(me.color_attributes):
            me.color_attributes.remove(at)
        out[ob.name.split(".")[0]] = smooth(me)
    for ob in new:
        O.remove(ob)
    return out


def rotor(R, hub, depth, blades, fr, sweep=0.75, sign=1, nr=12, nc=8):
    """Curved, twisted, slightly cambered fan blades with real thickness. The front of the blades lies on the frame plane."""
    bm = bmesh.new()
    th = 0.0009
    for b in range(blades):
        base = TAU * b / blades
        grid = [[], []]
        for i in range(nr + 1):
            f = i / nr
            r = hub * 0.96 + (R - hub * 0.96) * f
            span = TAU / blades * (1.02 - 0.12 * f)
            pitch = depth * (0.95 - 0.35 * f)
            lead = sweep * f ** 1.4
            for side in (0, 1):
                row = []
                for j in range(nc + 1):
                    s = j / nc
                    round_tip = 0.05 * f ** 6 * (2 * s - 1) ** 2      # softened tip corners
                    ang = sign * (base + lead + (s - 0.5) * span)
                    z = -depth / 2 + pitch * (0.5 - s) + 0.10 * depth * math.sin(math.pi * s) - side * th
                    rr = r * (1 - round_tip)
                    row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z)))
                grid[side].append(row)
        for side in (0, 1):
            g = grid[side]
            for i in range(nr):
                for j in range(nc):
                    bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        f0, b0 = grid
        rim = [(i, 0) for i in range(nr + 1)] + [(nr, j) for j in range(1, nc + 1)] + [(i, nc) for i in range(nr - 1, -1, -1)]
        for (i, j), (k, m) in zip(rim, rim[1:]):
            bm.faces.new((f0[i][j], f0[k][m], b0[k][m], b0[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    me.transform(fr)
    return smooth(me, 40)


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.5, metal=0.0, emit=None, strength=0.0, grain=None, coat=0.0, trans=0.0, aniso=0.0):
    m = M.get(name) or M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    i = b.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Coat Weight"].default_value, i["Transmission Weight"].default_value, i["Anisotropic"].default_value = coat, trans, aniso
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (*emit, 1), strength
    if grain:                                   # fine surface texture: scale (1/m), bump, roughness variation
        tc, n, bp, mr = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump", "ShaderNodeMapRange"))
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = grain[0], 3
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain[1], 0.0002
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough - grain[2], rough + grain[2]
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(n.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], i["Roughness"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


def radial(name, axis, base, rough):        # lathe-turned metal: the highlight fans out from the centre
    m = mat(name, base, rough, 1.0, aniso=0.85)
    nt = m.node_tree
    tg = nt.nodes.new("ShaderNodeTangent")
    tg.direction_type, tg.axis = "RADIAL", axis
    nt.links.new(tg.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Tangent"])


def braid(name, base, around=14, along=70):  # woven sleeve: two crossing diagonal strands from the tube's own UVs
    m = mat(name, base, 0.42, coat=0.15)
    nt = m.node_tree
    N = lambda op, x, y: _math(nt, op, x, y)
    uv, sep = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sep.inputs[0])
    u, v = N("MULTIPLY", sep.outputs[0], along * TAU), N("MULTIPLY", sep.outputs[1], around * TAU)
    h = N("MULTIPLY", N("SINE", N("ADD", u, v), 0), N("SINE", N("SUBTRACT", u, v), 0))
    bp, ramp = nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeMapRange")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.0006
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(h, ramp.inputs["Value"])
    ramp.inputs["From Min"].default_value, ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = -1.0, 0.65, 0.30
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(ramp.outputs[0], b.inputs["Roughness"])


def _math(nt, op, x, y):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, q in enumerate((x, y)):
        if isinstance(q, (int, float)):
            n.inputs[i].default_value = q
        else:
            nt.links.new(q, n.inputs[i])
    return n.outputs[0]


mat("MP2_Case_Powder", (0.0085, 0.0085, 0.0095), 0.44, 0.0, grain=(2600, 0.25, 0.08))
mat("MP2_Case_Inner", (0.0035, 0.0035, 0.004), 0.5, 0.2)
mat("MP2_Rubber", (0.006, 0.006, 0.006), 0.8)
mat("MP2_Plastic_Matte", (0.009, 0.009, 0.010), 0.5)
mat("MP2_Blade", (0.012, 0.012, 0.014), 0.42)
mat("MP2_GPU_Shroud", (0.014, 0.014, 0.016), 0.38, 0.35, grain=(3200, 0.12, 0.05))
mat("MP2_Fins", (0.30, 0.31, 0.33), 0.32, 1.0)
mat("MP2_Silver", (0.62, 0.63, 0.66), 0.28, 1.0)
for _ax in "XYZ":
    radial(f"MP2_Hub_Brushed_{_ax}", _ax, (0.26, 0.24, 0.23), 0.30)
mat("MP2_Hub_Edge", (0.50, 0.48, 0.46), 0.22, 1.0)
mat("MP2_Rear_Mesh", (0.035, 0.045, 0.05), 0.7)
mat("MP2_Print", (0.55, 0.56, 0.58), 0.55)
mat("MP2_Silk", (0.24, 0.27, 0.30), 0.6)
mat("MP2_Pump_Dark", (0.012, 0.012, 0.014), 0.36, 0.2, grain=(3000, 0.10, 0.05))
mat("MP2_Pump_Gloss", (0.004, 0.004, 0.005), 0.10, coat=0.6)
mat("MP2_Pump_Glass", (0.002, 0.002, 0.003), 0.03, coat=1.0)
mat("MP2_Pump_Metal", (0.45, 0.46, 0.48), 0.24, 1.0)
mat("MP2_Pump_Metal_Dark", (0.13, 0.13, 0.145), 0.28, 1.0)
mat("MP2_Pipe", (0.70, 0.62, 0.55), 0.22, 1.0)
mat("MP2_Steel_Dark", (0.045, 0.046, 0.05), 0.36, 0.9)
mat("MP2_Inset", (0.010, 0.013, 0.020), 0.22, 0.3)
mat("MP2_Strip_Housing", (0.004, 0.004, 0.005), 0.16)
mat("MP2_LED_Core", (0, 0, 0), 0.3, emit=(0.0, 0.50, 1.0), strength=1.35)
mat("MP2_Screw", (0.10, 0.10, 0.11), 0.3, 1.0)
mat("MP2_Screw_Dark", (0.02, 0.02, 0.022), 0.3, 1.0)
mat("MP2_Gold", (0.75, 0.50, 0.18), 0.3, 1.0)
mat("MP2_Heatsink", (0.007, 0.0075, 0.009), 0.36, 0.8, grain=(1800, 0.1, 0.06))
mat("MP2_Slash", (0.10, 0.42, 0.62), 0.4)
mat("MP2_Mark", (0.03, 0.16, 0.26), 0.4)
mat("MP2_IC", (0.010, 0.010, 0.011), 0.35)
mat("MP2_SMD", (0.05, 0.045, 0.04), 0.4, 0.3)
mat("MP2_Cap", (0.42, 0.43, 0.45), 0.3, 1.0)
mat("MP2_Choke", (0.05, 0.05, 0.055), 0.45, 0.4)
mat("MP2_Wire", (0.010, 0.010, 0.013), 0.24, coat=0.4)
braid("MP2_Braid", (0.004, 0.004, 0.005))
mat("MP2_LED", (0, 0, 0), 0.4, emit=(0.0, 0.27, 1.0), strength=0.85)
mat("MP2_LED_Soft", (0, 0, 0), 0.4, emit=(0.0, 0.35, 1.0), strength=0.35)
mat("MP2_RAM_LED", (0, 0, 0), 0.4, emit=(0.62, 0.84, 1.0), strength=1.7)
mat("MP2_Power_LED", (0, 0, 0), 0.4, emit=(0.10, 0.75, 1.0), strength=1.3)


def pane(name, tint, ior, coating):
    """Thin clear pane: straight-through light with a slight tint plus mirror reflections by angle (IOR), reduced by the anti-reflective coating.
    The refraction shift of 4 mm glass is invisible here, and lamps and highlights behind it stay correct in Cycles and EEVEE."""
    m = M.get(name) or M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, clear, mirror, fres = (nt.nodes.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "BsdfAnisotropic", "Fresnel"))
    clear.inputs["Color"].default_value, mirror.inputs["Color"].default_value = (*tint, 1), (1, 1, 1, 1)
    mirror.inputs["Roughness"].default_value, fres.inputs["IOR"].default_value = 0.0, ior
    nt.links.new(_math(nt, "MULTIPLY", fres.outputs[0], coating), mix.inputs[0])
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(mirror.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])


pane("MP2_Glass", (0.955, 0.97, 0.98), 1.5, 0.35)
# old case steel of the tray and side panel: deep black (own copy, other devices may use the original)
_st = M["MP_Case_Steel_Black"].copy()
_st.name = "MP2_Case_Steel"
for _k, _v in (("Metallic", 0.0), ("Roughness", 0.6)):
    next(n for n in _st.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[_k].default_value = _v
next(n for n in _st.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.0025, 0.0025, 0.003, 1)
for ob in ROOT.children_recursive:
    if ob.type == "MESH":
        for sl_ in ob.material_slots:
            if sl_.material and sl_.material.name == "MP_Case_Steel_Black":
                sl_.material = _st
SPEC = {"MP2_Plastic_Matte": 0.30, "MP2_Rubber": 0.20, "MP2_Case_Inner": 0.30, "MP2_Case_Steel": 0.05, "MP2_Case_Powder": 0.28, "MP_Tower_Corner_Screen": 0.12}     # matt blacks
for _n, _v in SPEC.items():
    next(n for n in M[_n].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = _v
for _n in ("AST_002_radiator_core", "AST_002_radiator_tank"):      # into the roof space: room for the raised fans
    O[_n].matrix_world = RW @ Matrix.Translation((0.025, 0, 0.0315)) @ RW.inverted() @ O[_n].matrix_world

# ------------------------------------------------------------------ remove what is replaced, then collect new parts
KEEP = {"Corner_Screen", "psu_body", "radiator_core", "radiator_tank", "case_rear_io", "case_rear_slots",
        "case_bottom_filter", "mb_pcb", "mb_pcie_x16", "mb_pcie_x4"}
for ob in list(ROOT.children_recursive):
    if ob.type in ("MESH", "CURVE", "FONT") and (
            (ob.name.startswith("AST_002_") and ob.name[8:] not in KEEP) or ob.name.startswith("AST_001_cooler_")):
        for ch in ob.children:
            raise SystemExit(f"ERROR {ob.name} has child {ch.name}")
        O.remove(ob)

parts = {}
spins = {}                                    # rotor name -> (group, hub centre, [(material, mesh)]): each fan can turn on its own


def spin(group, name, fr, *mats_meshes):
    spins[name] = (group, fr.to_translation(), mats_meshes)


def add(group, name, material, *meshes):
    key = (group, name, material)
    bm = parts.setdefault(key, bmesh.new())
    for me in meshes:
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ case shell
FP = [(-0.16, 0.235), tuple(CH_A.xy), tuple(CH_B.xy), (0.150, -0.235), (0.16, -0.225), (0.16, 0.235)]


def inset(d):
    c = Vector((sum(p[0] for p in FP) / 6, sum(p[1] for p in FP) / 6))
    out = []
    n = len(FP)
    for i, p in enumerate(FP):
        e0 = (Vector(p) - Vector(FP[i - 1])).normalized()
        e1 = (Vector(FP[(i + 1) % n]) - Vector(p)).normalized()
        n0, n1 = Vector((-e0.y, e0.x)), Vector((-e1.y, e1.x))
        if n0.dot(c - Vector(p)) < 0:
            n0, n1 = -n0, -n1
        m = (n0 + n1).normalized()
        out.append(tuple(Vector(p) + m * d / max(m.dot(n0), 0.3)))
    return out


P = "MP2_Case_Powder"
RH = [(-0.138, 0.221), (-0.138, -0.1465), (-0.086, -0.200), (0.138, -0.200), (0.138, 0.221)]        # opening of the roof frame: the radiator sits in it
add("chassis", "case_plinth", P, plate(inset(0), t=0.0260, bevel=0.0012, fr=TOP(0.0450), res=3))
add("chassis", "case_skirt", P, taper(inset(0.0110), 0.0085, inset(0.0008), 0.0192), plate(inset(0.0110), [rrect(-0.126, -0.141, 0.126, 0.141, 0.002)], t=0.0012, bevel=0.0002, fr=TOP(0.0097)))
add("chassis", "case_plinth_step", "MP2_Case_Inner", plate(inset(0.004), t=0.0024, bevel=0.0004, fr=TOP(0.0472)))
add("chassis", "case_plinth_lip", P, plate(inset(0.0012), t=0.0014, bevel=0.0004, fr=TOP(0.0463)))
slots = [rrect(-0.146 + i * 0.0075, y0, -0.1425 + i * 0.0075, y0 + 0.112, 0.0016, 3) for i in range(23) for y0 in (-0.135, -0.012, 0.111)]
add("chassis", "case_floor", "MP2_Case_Inner", plate([(-0.153, 0.23), (-0.153, -0.143), (-0.081, -0.217), (0.036, -0.217), (0.036, 0.23)], slots, t=0.0014, bevel=0.0003, fr=TOP(0.0486)))
add("chassis", "case_floor_rail", "MP2_Case_Inner", box((-0.1545, -0.140, 0.0474), (-0.1495, 0.219, 0.0530), 0.0012))
add("chassis", "case_roof", P, plate(inset(0), [RH], t=0.0235, bevel=0.0012, fr=TOP(0.4635), res=3))
add("chassis", "case_roof_gap", "MP2_Case_Inner", plate(inset(0.003), [RH], t=0.003, bevel=0.0002, fr=TOP(0.4655)))
add("chassis", "case_roof_lid", P, plate(inset(0.0006), [RH], t=0.0022, bevel=0.0005, fr=TOP(0.4672)), taper(inset(0.0006), 0.4668, inset(0.014), 0.4700))
vents = [rrect(-0.135 + i * 0.008, y0, -0.1305 + i * 0.008, y0 + 0.088, 0.002, 3) for i in range(1, 26) for y0 in (-0.150, -0.052, 0.046, 0.128) if y0 > -0.1 or i > 6]
add("chassis", "case_roof_vents", P, plate(inset(0.0138), vents, t=0.0025, bevel=0.0003, fr=TOP(0.4700), res=2))
add("chassis", "case_roof_underlip", "MP2_Case_Inner", plate(inset(0.005), [RH], t=0.004, bevel=0.0004, fr=TOP(0.4405)))
add("covers", "case_right_panel", P, box((0.156, -0.222, 0.0450), (0.1598, 0.2345, 0.4396), 0.0008))
add("chassis", "case_rear_panel", P, box((-0.156, 0.225, 0.0450), (0.156, 0.2348, 0.4400), 0.0008))
# feet: one along the angled corner, three straight ones
_t, _n = (CH_B - CH_A).normalized(), Vector((0.717, 0.697, 0))
foot = [tuple((CH_A + _t * u_ + _n * v_).xy) for u_, v_ in ((0.012, 0.014), (0.108, 0.014), (0.097, 0.044), (0.023, 0.044))]
add("chassis", "case_feet", "MP2_Case_Inner", plate(foot, t=0.0075, bevel=0.0015, fr=TOP(0.0090)))
add("chassis", "case_feet_pads", "MP2_Rubber", plate([tuple(Vector(q) * 0.94 + Vector(CH_A.xy + CH_B.xy) * 0.03 + Vector((0.0013, 0.0013))) for q in foot], t=0.0022, fr=TOP(0.0022)))
for y0, y1, x0, x1 in ((-0.205, -0.135, 0.095, 0.140), (0.14, 0.215, -0.140, -0.095), (0.14, 0.215, 0.095, 0.140)):
    add("chassis", "case_feet", "MP2_Case_Inner", plate(crect(x0, y0, x1, y1, 0.008), t=0.0075, bevel=0.0015, fr=TOP(0.0090)))
    add("chassis", "case_feet_pads", "MP2_Rubber", plate(crect(x0 + 0.004, y0 + 0.004, x1 - 0.004, y1 - 0.004, 0.006), t=0.0022, fr=TOP(0.0022)))
# rear post, inner rear grille
add("chassis", "case_rear_post", P, box((-0.1598, 0.2205, 0.0464), (-0.146, 0.2345, 0.440), 0.0012))
holes = [rrect(-0.1405 + i * 0.0115, z0, -0.1335 + i * 0.0115, z0 + 0.0212, 0.0012, 2) for i in range(15) for z0 in np.arange(0.2290, 0.41, 0.0262)]
holes += [ribbon([(cx - 0.005, z0), (cx + 0.005, z0 + 0.0125)], 0.0042) for cx in (-0.130, -0.112, -0.094) for z0 in np.arange(0.066, 0.172, 0.0105)]
add("chassis", "case_rear_grille", "MP2_Case_Inner", plate(rrect(-0.146, 0.0486, 0.034, 0.439, 0.001), holes, t=0.0016, bevel=0.0003, fr=FRONT(0.2215)))
add("chassis", "case_rear_frame", P, plate(rrect(-0.1455, 0.2245, 0.0335, 0.4185, 0.003), [rrect(-0.1430, 0.2270, 0.0310, 0.4160, 0.002)], t=0.0016, bevel=0.0005, fr=FRONT(0.2203)))
add("chassis", "case_rear_blanking", P, plate(crect(-0.1455, 0.1880, -0.0480, 0.2215, 0.003), t=0.006, bevel=0.001, fr=FRONT(0.2150)))
for x0, z0 in ((-0.1415, 0.1925), (-0.0520, 0.1925), (-0.1415, 0.2170), (-0.0520, 0.2170), (-0.1438, 0.4205), (0.0320, 0.4205)):
    add("chassis", "case_screws", "MP2_Screw", plate(circle(x0, z0, 0.0026, 20), t=0.0022, bevel=0.0006, fr=FRONT(0.2135 if z0 < 0.3 else 0.2195)))
add("chassis", "case_rear_mesh", "MP2_Rear_Mesh", plate(rrect(-0.145, 0.060, 0.033, 0.437, 0.001), t=0.0004, bevel=0, fr=FRONT(0.2244)))      # fine mesh behind the slots
# motherboard tray with the cable openings seen in the reference
tray_holes = [crect(-0.2055, 0.3700, -0.1090, 0.3940, 0.003), crect(-0.0880, 0.3700, 0.0160, 0.3990, 0.003), rrect(0.0450, 0.2180, 0.0745, 0.3420, 0.002), rrect(0.0450, 0.0900, 0.0780, 0.1980, 0.002)]
add("power_compartment", "mb_tray", "MP2_Case_Steel", plate(rrect(-0.2215, 0.0492, 0.1900, 0.4362, 0.002), tray_holes, t=0.0040, bevel=0.0006, fr=LEFT(0.038)))
for a_, b_, c_, d_ in ((-0.0880, 0.3910, 0.0160, 0.3720),):
    add("power_compartment", "mb_tray_ribs", "MP2_Case_Steel", plate(ribbon([(a_, b_), (c_, d_)], 0.0045), t=0.002, bevel=0.0004, fr=LEFT(0.0395)))
# clamps on the top rail (paired pins in the reference)
for y0 in (-0.074, -0.061, 0.162, 0.175):
    add("chassis", "case_pins", "MP2_Screw", plate(circle(-y0, 0.4345, 0.0034, 24), t=0.004, bevel=0.0008, fr=LEFT(-0.1552)))
add("chassis", "case_top_rail", "MP2_Case_Inner", box((-0.1540, -0.138, 0.4285), (-0.1400, 0.2205, 0.440), 0.0012))

# glass, corner frame
G = "MP2_Glass"
add("covers", "case_left_glass", G, plate(rrect(-0.2185, 0.0476, 0.1425, 0.4395, 0.0012, 3), t=0.004, bevel=0.0005, fr=LEFT(-0.1594), res=2))
add("covers", "case_front_glass", G, plate(rrect(-0.0700, 0.0476, 0.1495, 0.4395, 0.0012, 3), t=0.004, bevel=0.0005, fr=FRONT(-0.2344), res=2))
L2 = (CH_B - CH_A).length / 2
add("covers", "case_corner_glass", G, plate(rrect(-L2 + 0.0008, 0.0476, L2 - 0.0008, 0.4395, 0.0012, 3), t=0.004, bevel=0.0005, fr=CHAMFER(-0.0002), res=2))
# black print behind the corner glass with a clear window beside the screen, the screen enclosure, and the screen at its real size (14.9 inch, 682 x 2560)
add("corner_screen", "corner_print", "MP2_Case_Inner", plate(rrect(0.0376, 0.0480, L2 - 0.0048, 0.4390, 0.001, 3), [crect(0.0418, 0.0600, L2 - 0.0066, 0.4180, 0.0035)], t=0.0006, bevel=0, fr=CHAMFER(-0.0044)))
add("corner_screen", "case_screen_housing", "MP2_Case_Inner", plate(rrect(-0.0612, 0.0484, 0.0388, 0.4362, 0.0015, 3), t=0.0080, bevel=0.0008, fr=CHAMFER(-0.0056), res=2))
_cs = O["AST_002_Corner_Screen"]
_to = _cs.matrix_world.inverted() @ RW @ CHAMFER(-0.0053)
for v_, q_ in zip(_cs.data.vertices, ((-0.0600, 0.0592), (0.0374, 0.0592), (0.0374, 0.4249), (-0.0600, 0.4249))):
    v_.co = _to @ Vector((*q_, 0))
_cs.data.update()
_art = sorted((HW.parent / "02_PC_Cabinet/CAB-001_HYTE_Y70_Touch_Infinite/06_Textures").glob("AST002_corner_screen_full_682x2560_v*.png"))[-1]      # from phase00_corner_screen_art.py
_im = bpy.data.images.load(str(_art), check_existing=True)
_im.filepath = bpy.path.relpath(str(_art))      # the project links files relative to the .blend
next(n for n in M["MP_Tower_Corner_Screen"].node_tree.nodes if n.type == "TEX_IMAGE").image = _im
add("chassis", "case_front_post", P, box((0.1500, -0.2335, 0.0464), (0.1592, -0.218, 0.440), 0.0012))

# front I/O on the angled corner of the plinth
IO, Z = CHAMFER(0.0003), 0.0325
add("io", "io_jack_ring", "MP2_Silver", plate(circle(-0.036, Z, 0.0030, 28), [circle(-0.036, Z, 0.0019, 24)], t=0.0012, fr=IO))
add("io", "io_dark", "MP2_IC", plate(circle(-0.036, Z, 0.0019, 24), t=0.0011, fr=IO))
for u in (-0.0185, 0.0275):
    add("io", "io_metal", "MP2_Silver", plate(rrect(u - 0.0030, Z - 0.0072, u + 0.0030, Z + 0.0072, 0.0009), [rrect(u - 0.0024, Z - 0.0066, u + 0.0024, Z + 0.0066, 0.0006)], t=0.0012, fr=IO))
    add("io", "io_dark", "MP2_IC", plate(rrect(u - 0.0024, Z - 0.0066, u + 0.0024, Z + 0.0066, 0.0006), t=0.0010, fr=IO))
    add("io", "io_tongue", "MP2_LED_Soft", plate(rrect(u - 0.0014, Z - 0.0055, u - 0.0002, Z + 0.0055, 0.0003), t=0.0012, fr=IO))
add("io", "io_metal", "MP2_Silver", plate(rrect(0.0420, Z - 0.0047, 0.0450, Z + 0.0047, 0.00145), [rrect(0.0425, Z - 0.0042, 0.0445, Z + 0.0042, 0.00095)], t=0.0012, fr=IO))
add("io", "io_dark", "MP2_IC", plate(rrect(0.0425, Z - 0.0042, 0.0445, Z + 0.0042, 0.00095), t=0.0010, fr=IO))
add("io", "io_power_glow", "MP2_Power_LED", plate(rrect(-0.0027, Z - 0.0072, 0.0117, Z + 0.0072, 0.0012), [rrect(-0.0013, Z - 0.0058, 0.0103, Z + 0.0058, 0.0008)], t=0.0014, fr=IO))
add("io", "io_power", "MP2_Case_Inner", plate(rrect(-0.0011, Z - 0.0056, 0.0101, Z + 0.0056, 0.0008), t=0.0016, bevel=0.0005, fr=IO))


# ------------------------------------------------------------------ fans (120 mm, 25 mm deep)
def fan(group, name, fr, axis, blades=9, sign=1):
    s = 0.0598
    screws = [circle(x * 0.0525, y * 0.0525, 0.0022, 16) for x in (-1, 1) for y in (-1, 1)]
    ring = circle(0, 0, 0.0570, 96)
    back = fr @ Matrix.Translation((0, 0, -0.0215))
    add(group, "fan_frames", "MP2_Plastic_Matte", plate(rrect(-s, -s, s, s, 0.006), [ring, *screws], t=0.0035, bevel=0.0006, fr=fr),
        plate(rrect(-s, -s, s, s, 0.006), [ring, *screws], t=0.0035, bevel=0.0006, fr=back),
        plate(circle(0, 0, 0.0588, 96), [ring], t=0.024, bevel=0.0002, fr=fr @ Matrix.Translation((0, 0, -0.0005))))
    for k in range(4):
        d = Vector((math.cos(TAU * k / 4 + 0.5), math.sin(TAU * k / 4 + 0.5)))
        add(group, "fan_frames", "MP2_Plastic_Matte", plate(ribbon([d * 0.017, d * 0.058], 0.004), t=0.003, fr=back))
    for x in (-1, 1):
        for y in (-1, 1):
            q = [(x * 0.0592, y * 0.0592), (x * 0.0592, y * 0.042), (x * 0.042, y * 0.0592)]
            add(group, "fan_pads", "MP2_Rubber", plate(q if x * y < 0 else q[::-1], [circle(x * 0.0525, y * 0.0525, 0.0026, 16)], t=0.0012, fr=fr @ Matrix.Translation((0, 0, 0.0008))))
            add(group, "fan_screws", "MP2_Screw", plate(circle(x * 0.0525, y * 0.0525, 0.0024, 16), t=0.002, bevel=0.0005, fr=fr))
    front = fr @ Matrix.Translation((0, 0, -0.0035))
    spin(group, name, front, ("MP2_Blade", rotor(0.0555, 0.0205, 0.0165, blades, front, sign=sign)),
         ("MP2_Blade", plate(circle(0, 0, 0.0208, 64), t=0.017, bevel=0.0025, fr=front, res=3)),
         ("MP2_Hub_Brushed_" + axis, plate(circle(0, 0, 0.0135, 64), t=0.001, bevel=0.0003, fr=fr @ Matrix.Translation((0, 0, -0.0030)))),
         ("MP2_Hub_Edge", plate(circle(0, 0, 0.0142, 64), [circle(0, 0, 0.0136, 64)], t=0.001, bevel=0.0002, fr=fr @ Matrix.Translation((0, 0, -0.0029)))))
    add(group, "fan_cap_rings", "MP2_LED_Soft", plate(circle(0, 0, 0.0158, 64), [circle(0, 0, 0.0150, 64)], t=0.0008, fr=fr @ Matrix.Translation((0, 0, -0.0031))))


def strip(name, line, w, fr, edge=0.0, inner=None):
    """Light strip in three layers: black housing channel, diffuser, and the bright line of the light source inside it."""
    up = lambda d: fr @ Matrix.Translation((0, 0, d))
    add("lighting", name + "_housing", "MP2_Strip_Housing", plate(ribbon(line, w + 0.0026), t=0.0018, bevel=0.0004, fr=fr))
    add("lighting", name, "MP2_LED", plate(ribbon(line, w), t=0.0010, bevel=0.0003, fr=up(0.0006)))
    if inner:                                    # thin second line beside the main one
        add("lighting", name + "_inner", "MP2_LED", plate(ribbon([(q[0] + inner[0], q[1] + inner[1]) for q in line], 0.0009), t=0.0008, bevel=0.0002, fr=up(0.0004)))
    P2 = [Vector(q) for q in line]
    add("lighting", name + "_core", "MP2_LED_Core", plate(ribbon([(q.x, q.y + edge) for q in P2], w * 0.24), t=0.0004, bevel=0.0001, fr=up(0.0008)))


Y_F, FX = -0.2265, 0.022
for k, cz in enumerate((0.122, 0.2445, 0.367)):
    fan("fans_front", f"fan_front_rotor_{k}", FRONT(Y_F) @ Matrix.Translation((FX, cz, 0)), "Y")
    # angular light strips: an open hexagon that runs on from fan to fan, plus the double bar with a raised middle
    lf = FRONT(Y_F - 0.0022)
    for sx in (-1, 1):
        strip("front_strips", [(FX + sx * 0.034, cz - 0.0608), (FX + sx * 0.0565, cz - 0.034), (FX + sx * 0.0565, cz + 0.034), (FX + sx * 0.034, cz + 0.0608)], 0.0017, lf)
    x0 = FX + 0.0665
    bar = [(x0, -0.059), (x0, -0.030), (x0 - 0.004, -0.024), (x0 - 0.004, 0.024), (x0, 0.030), (x0, 0.059)]
    strip("front_strips", [(x, cz + z) for x, z in bar], 0.0024, lf)
    strip("front_strips", [(2 * x0 + 0.0135 - x, cz + z) for x, z in bar], 0.0024, lf)
    add("fans_front", "front_bracket", "MP2_Case_Inner", plate(rrect(FX - 0.0605, cz - 0.0610, 0.1485, cz + 0.0610, 0.001), [circle(FX, cz, 0.0572, 96)], t=0.0014, fr=FRONT(Y_F - 0.0004)))
    # the same side housing as the roof fans, seen through the window beside the screen
    fs = LEFT(FX - 0.0640)
    add("fans_front", "front_fan_sides", "MP2_Strip_Housing", plate(crect(-Y_F - 0.0250, cz - 0.0605, -Y_F, cz + 0.0605, 0.002), t=0.0030, bevel=0.0006, fr=fs))
    for ub, su in ((-Y_F - 0.0060, 1), (-Y_F - 0.0185, -1)):
        strip("front_side_strips", [(ub, cz - 0.0585), (ub, cz - 0.036), (ub + 0.0035 * su, cz - 0.030), (ub + 0.0035 * su, cz + 0.030), (ub, cz + 0.036), (ub, cz + 0.0585)], 0.0030, LEFT(FX - 0.0650), inner=(-0.0032 * su, 0))

for k, cy in enumerate((-0.0935, 0.0285, 0.1505)):
    down = frame((0, 1, 0), (1, 0, 0), (-0.048, cy, 0.4035))
    fan("fans_roof", f"fan_roof_rotor_{k}", down, "Z")
    u, zl, zh = -cy, 0.4105, 0.4280
    hole = [(u - 0.0550, zl + 0.0045), (u - 0.0375, zl + 0.0045), (u - 0.0315, zl + 0.0005), (u + 0.0315, zl + 0.0005), (u + 0.0375, zl + 0.0045), (u + 0.0550, zl + 0.0045),
            (u + 0.0550, zh - 0.0045), (u + 0.0375, zh - 0.0045), (u + 0.0315, zh - 0.0005), (u - 0.0315, zh - 0.0005), (u - 0.0375, zh - 0.0045), (u - 0.0550, zh - 0.0045)]
    add("fans_roof", "roof_fan_sides", "MP2_Strip_Housing", plate(crect(u - 0.0605, 0.4035, u + 0.0605, 0.4350, 0.002), [hole], t=0.0032, bevel=0.0006, fr=LEFT(-0.1126)))
    add("fans_roof", "roof_fan_insets", "MP2_Inset", plate(crect(u - 0.0590, 0.4050, u + 0.0590, 0.4335, 0.002), t=0.0010, bevel=0.0002, fr=LEFT(-0.1092)))
    for base, up in ((zl, -1), (zh, 1)):
        strip("roof_strips", [(u - 0.0590, base), (u - 0.036, base), (u - 0.030, base + 0.0042 * up), (u + 0.030, base + 0.0042 * up), (u + 0.036, base), (u + 0.0590, base)],
              0.0032, LEFT(-0.1136), 0.0006 * up, (0, -0.0033 * up))

# ------------------------------------------------------------------ graphics card (vertical mount, fans towards the glass)
# shapes from Sculta: HW-003_v002 (shroud, backplate, heat pipes, screws, bracket, riser, support)
XG, Y0, Y1, Z0, Z1 = -0.0785, -0.2185, 0.0835, 0.0724, 0.1804        # u range (u = -y), z range
FC = [(-0.1675, 0.1242), (-0.0695, 0.1242), (0.0285, 0.1242)]
g = "gpu"
GM = {"gpu_shroud": "MP2_GPU_Shroud", "gpu_backplate": "MP2_GPU_Shroud", "gpu_screws": "MP2_Screw_Dark", "gpu_pipes": "MP2_Pipe",
      "gpu_bracket": "MP2_Steel_Dark", "gpu_support": "MP2_Steel_Dark", "gpu_riser": "MP2_Plastic_Matte", "gpu_edge": "MP2_IC"}
for n_, me in sculta("HW-003_GPU/02_Sculta/Exports/HW-003_v002.glb", bevel=0.0005).items():
    add(g, n_, GM[n_], me)
for k, (u, v) in enumerate(reversed(FC)):
    c = LEFT(XG) @ Matrix.Translation((u, v, 0))
    add(g, "gpu_fan_rims", "MP2_Plastic_Matte", plate(circle(0, 0, 0.0471, 96), [circle(0, 0, 0.0459, 96)], t=0.013, bevel=0.0004, fr=c @ Matrix.Translation((0, 0, 0.0007))))
    hubt = c @ Matrix.Translation((0, 0, 0.0006)) @ Matrix.Rotation(math.radians((62, 78, 84)[k]), 4, "Z")
    spin(g, f"gpu_rotor_{k}", c, ("MP2_Blade", rotor(0.0450, 0.0165, 0.0120, 11, c @ Matrix.Translation((0, 0, -0.0010)), sweep=0.85, nr=16)),
         ("MP2_Blade", plate(circle(0, 0, 0.0176, 64), t=0.012, bevel=0.002, fr=c @ Matrix.Translation((0, 0, -0.0005)), res=3)),
         ("MP2_Hub_Brushed_X", plate(circle(0, 0, 0.0146, 64), t=0.0012, bevel=0.0004, fr=c @ Matrix.Translation((0, 0, 0.0004)))),
         ("MP2_Hub_Edge", plate(circle(0, 0, 0.0154, 64), [circle(0, 0, 0.0148, 64)], t=0.0010, bevel=0.0002, fr=c @ Matrix.Translation((0, 0, 0.0004)))),
         ("MP2_Pump_Metal_Dark", plate(circle(0, 0, 0.0130, 64), [circle(0, 0, 0.0127, 64)], t=0.0002, bevel=0, fr=hubt)),
         ("MP2_Pump_Metal_Dark", text("MindPROS", 0.0044, hubt @ Matrix.Translation((0, -0.0015, 0)), align="CENTER")))
for i in range(100):
    u = Y0 + 0.006 + i * 0.00278
    add(g, "gpu_fins", "MP2_Fins", box((-0.0625, -u - 0.0002, Z0 + 0.006), (-0.0335, -u + 0.0002, Z1 - 0.006), 0))
sl = LEFT(XG - 0.0002)


def outside(pts, r=0.0479, n=80):
    """Pieces of a polyline that run outside the fan openings."""
    dense = [Vector(p).lerp(Vector(q), i / n) for p, q in zip(pts, pts[1:]) for i in range(n)] + [Vector(pts[-1])]
    runs, cur = [], []
    for p in dense:
        if all((p - Vector(c)).length > r for c in FC):
            cur.append(p)
        elif cur:
            runs.append(cur)
            cur = []
    keep = [q for q in runs + [cur] if len(q) > 4]
    return [[q[0]] + [b for a_, b, c_ in zip(q, q[1:], q[2:]) if abs((b - a_).normalized().cross((c_ - b).normalized())) > 1e-3] + [q[-1]] for q in keep]


V1, V2, ZT, ZL = -0.1185, -0.0205, 0.1640, 0.0862
arc = [(-0.1400 + 0.008 - 0.008 * math.cos(i * math.pi / 16), ZL - 0.008 + 0.008 * math.sin(i * math.pi / 16)) for i in range(9)]
for w, pts in ((0.0011, [(Y0 + 0.001, ZT), (Y1 - 0.001, ZT)]), (0.0026, [(V1, ZT), (V1, 0.1435)]), (0.0011, [(V1, 0.1435), (V1, ZL)]),
               (0.0011, [(V2, ZT), (V2, Z0 + 0.002)]), (0.0011, [(-0.1400, Z0 + 0.002)] + arc + [(Y1 - 0.001, ZL)])):
    for run in outside(pts):
        run = [q for i, q in enumerate(run) if i == 0 or i % 6 == 0 or i == len(run) - 1]      # near-duplicate points make mitre spikes
        add(g, "gpu_lines", "MP2_Print", plate(ribbon(run, w), t=0.0003, bevel=0.0001, fr=sl))
add(g, "gpu_text", "MP2_Pump_Gloss", text("MindPROS", 0.0070, sl @ Matrix.Translation((-0.129, 0.0757, 0))))
slope = frame((0, -1, 0), (0.483, 0, 0.8756), (-0.0747, 0, 0.17335))
add(g, "gpu_text", "MP2_Print", text("MINDPROS COMPUTE", 0.0118, slope @ Matrix.Translation((-0.198, -0.0035, 0))))
add(g, "gpu_text_large", "MP2_Pump_Gloss", text("MINDPROS", 0.0190, slope @ Matrix.Translation((-0.080, -0.0062, 0)) @ Matrix.Diagonal((2.1, 1, 1, 1)), t=0.0005))
add(g, "gpu_power_port", "MP2_IC", box((-0.064, 0.007, Z1 - 0.002), (-0.050, 0.033, Z1 + 0.007), 0.0008))
add(g, "gpu_contacts", "MP2_Gold", *[box((-0.0551, 0.0815 + i * 0.0021, 0.0640), (-0.0547, 0.0827 + i * 0.0021, 0.0700), 0) for i in range(39)])

# ------------------------------------------------------------------ motherboard
XB = 0.036
mbf = LEFT(XB)
g = "motherboard"


def on(u, v, w, h, t, bevel=0.0004):       # block standing on the board
    return box((XB - t, -u - w / 2, v - h / 2), (XB, -u + w / 2, v + h / 2), bevel, 1)


used = []


def claim(u0, v0, u1, v1):
    used.append((u0, v0, u1, v1))


def slashes(u0, v0, u1, v1, n, fr, material="MP2_Slash"):
    for _ in range(n):
        ln = rnd.choice((0.004, 0.008, 0.012, 0.020))
        cu, cv = rnd.uniform(u0, u1), rnd.uniform(v0, v1)
        d = Vector((0.80, -0.60)) * ln / 2
        p, q = (cu - d.x, cv - d.y), (cu + d.x, cv + d.y)
        if all(u0 < e[0] < u1 and v0 < e[1] < v1 for e in (p, q)):
            add(g, "mb_slashes", material, plate(ribbon([p, q], rnd.choice((0.0004, 0.0006, 0.0012))), t=0.0003, bevel=0.0001, fr=fr))


# rear I/O armour with the MindPROS mark
arm = [(-0.203, 0.282), (-0.180, 0.282), (-0.1545, 0.302), (-0.1545, 0.386), (-0.1920, 0.4315), (-0.203, 0.4315)]
AF = LEFT(XB - 0.018)
add(g, "mb_armour", "MP2_Heatsink", plate(arm, t=0.0178, bevel=0.0015, fr=AF, res=3))
for k in range(9):
    add(g, "mb_armour_fins", "MP2_Heatsink", box((XB - 0.0165, 0.1475, 0.292 + k * 0.0085), (XB - 0.002, 0.1565, 0.2965 + k * 0.0085), 0.0006))
slashes(-0.201, 0.284, -0.160, 0.322, 30, LEFT(XB - 0.0181))
slashes(-0.201, 0.386, -0.170, 0.428, 30, LEFT(XB - 0.0181))
claim(-0.206, 0.245, -0.145, 0.436)
mark = [O[n] for n in ("AST_014_Sign_Horn_L", "AST_014_Sign_Horn_R", "AST_014_Sign_Tie")]
dg = bpy.context.evaluated_depsgraph_get()
flat = []
for ob in mark:
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    flat.append(me)
pts = [v.co for me in flat for v in me.vertices]
lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
s = 0.050 / (hi[2] - lo[2])
to_uv = Matrix(((s, 0, 0, -s * (lo[0] + hi[0]) / 2), (0, 0, s, -s * (lo[2] + hi[2]) / 2), (0, -s * 0.2, 0, s * 0.2 * hi[1]), (0, 0, 0, 1)))
for me in flat:
    me.materials.clear()
    me.transform(LEFT(XB - 0.0180) @ Matrix.Translation((-0.1785, 0.353, 0)) @ to_uv)
    add(g, "mb_mark", "MP2_Mark", me)
# top VRM heatsink with fins
for k in range(12):
    add(g, "mb_vrm_fins", "MP2_Heatsink", box((XB - 0.0145, 0.056, 0.4035 + k * 0.0024), (XB - 0.002, 0.1465, 0.4048 + k * 0.0024), 0.0002, 1))
add(g, "mb_vrm_cap", "MP2_Heatsink", plate(crect(-0.146, 0.4035, -0.058, 0.4325, 0.004), t=0.004, bevel=0.0008, fr=LEFT(XB - 0.0185)))
slashes(-0.145, 0.405, -0.118, 0.431, 16, LEFT(XB - 0.0186))
slashes(-0.080, 0.405, -0.059, 0.431, 12, LEFT(XB - 0.0186))
add(g, "mb_cover_text", "MP2_Slash", text("MINDPROS", 0.0062, LEFT(XB - 0.0186) @ Matrix.Translation((-0.1155, 0.4155, 0))))
claim(-0.155, 0.398, -0.050, 0.436)
# M.2 covers and chipset plate
for u0, v0, u1, v1 in ((-0.150, 0.2645, -0.046, 0.2880), (-0.130, 0.2225, 0.010, 0.2470), (-0.060, 0.140, 0.010, 0.205)):
    add(g, "mb_covers", "MP2_Heatsink", plate(crect(u0, v0, u1, v1, 0.004), t=0.0085, bevel=0.0009, fr=LEFT(XB - 0.0090), res=2))
    slashes(u0 + 0.004, v0 + 0.002, u1 - 0.004, v1 - 0.002, 26, LEFT(XB - 0.0091))
    for us in (u0 + 0.006, u1 - 0.006):
        add(g, "mb_screws", "MP2_Silver", plate(circle(us, (v0 + v1) / 2, 0.0024, 28), [circle(us, (v0 + v1) / 2, 0.0011, 6)], t=0.0012, bevel=0.0003, fr=LEFT(XB - 0.0099)))
        add(g, "mb_screw_wells", "MP2_IC", plate(circle(us, (v0 + v1) / 2, 0.0034, 28), t=0.0003, bevel=0, fr=LEFT(XB - 0.0092)))
    claim(u0 - 0.002, v0 - 0.002, u1 + 0.002, v1 + 0.002)
claim(-0.142, 0.298, -0.048, 0.396)        # socket and cooler
# chokes and capacitors round the socket
for k in range(9):
    add(g, "mb_chokes", "MP2_Choke", on(-0.143, 0.303 + k * 0.0098, 0.0072, 0.0084, 0.0052, 0.0009))
    add(g, "mb_chokes", "MP2_Choke", on(-0.137 + k * 0.0092, 0.3965, 0.0080, 0.0064, 0.0052, 0.0009))


def cap(u, v, r=0.0027, h=0.0075):
    add(g, "mb_caps", "MP2_Cap", plate(circle(u, v, r, 24), t=h, bevel=0.0005, fr=LEFT(XB - h), res=2))
    add(g, "mb_cap_marks", "MP2_IC", plate([(u + r * 0.8 * math.cos(t), v + r * 0.8 * math.sin(t)) for t in np.linspace(0.3, 2.4, 10)], t=0.0002, bevel=0, fr=LEFT(XB - h - 0.0001)))


for k in range(8):
    cap(-0.0495, 0.306 + k * 0.0112)
    cap(-0.128 + k * 0.0092, 0.2945)
claim(-0.053, 0.298, -0.044, 0.396)
# memory: four open slots with latches, two lit modules; shapes from Sculta (HW-004_v001), light outline measured in 01_pc.png
RZ = 0.3415
mat("MP2_RAM_Body", (0.006, 0.007, 0.010), 0.34, coat=0.2)
mat("MP2_RAM_Panel", (0.012, 0.014, 0.019), 0.26, 0.4)
mat("MP2_Latch", (0.018, 0.021, 0.027), 0.40)
mat("MP2_RAM_Edge", (0, 0, 0), 0.4, emit=(0.0, 0.20, 1.0), strength=1.1)
mat("MP2_RAM_Print", (0.0, 0.02, 0.10), 0.5)
RM = {"ram_module": ("ram", "ram_heatsinks", "MP2_RAM_Body"), "ram_panel": ("ram", "ram_panels", "MP2_RAM_Panel"), "ram_pcb": ("ram", "ram_pcb", "MP2_IC"), "dimm_slot": (g, "mb_dimm_slots", "MP2_IC"),
      "dimm_key": (g, "mb_dimm_slots", "MP2_IC"), "dimm_latches": (g, "mb_dimm_clips", "MP2_Latch")}
RAM_BAR = [(-3.3, -54), (3.4, -54), (3.4, 6.5), (1.3, 9.5), (1.3, 33.5), (2.1, 36.5), (2.1, 51.5), (-3.1, 51.5), (-3.1, 36), (-3.6, 33.5), (-3.6, 30), (-3.3, 27)]
RAM_BLOCKS = ([(-3.1, 55.5), (2.1, 55.5), (2.1, 63.5), (-3.1, 63.5)], [(-3.0, -63.5), (3.2, -63.5), (3.2, -58), (-3.0, -58)])
for i, y in enumerate((0.036, 0.0275, 0.019, 0.0105)):
    lit = i in (1, 3)                              # the usual pair: second and fourth slot, as in the reference
    for n_, me in sculta("HW-004_RAM/02_Sculta/Exports/HW-004_v001.glb", (0, y, RZ), bevel=0.0003).items():
        if lit or n_.startswith("dimm"):
            add(*RM[n_], me)
    if lit:
        at_ = lambda pts, k=1.0, e=0.0: [(-y + u * k / 1000, RZ + (v + (e if v > 0 else -e)) / 1000) for u, v in pts]
        add("ram", "ram_light", "MP2_RAM_LED", plate(at_(RAM_BAR), t=0.0018, bevel=0.0004, fr=LEFT(-0.0062)), *[plate(at_(b_), t=0.0018, bevel=0.0004, fr=LEFT(-0.0062)) for b_ in RAM_BLOCKS])
        add("ram", "ram_light_edge", "MP2_RAM_Edge", plate(at_(RAM_BAR, 1.28), t=0.0008, bevel=0, fr=LEFT(-0.0047)), *[plate(at_(b_, 1.28), t=0.0008, bevel=0, fr=LEFT(-0.0047)) for b_ in RAM_BLOCKS],
            *[plate(rrect(-y - 0.0004, RZ + a_, -y + 0.0003, RZ + b_, 0.0001, 2), t=0.0008, bevel=0, fr=LEFT(-0.0047)) for a_, b_ in ((0.0510, 0.0560), (-0.0585, -0.0535))],
            plate(rrect(-y + 0.0022, RZ + 0.0115, -y + 0.0028, RZ + 0.0320, 0.0002, 2), t=0.0008, bevel=0, fr=LEFT(-0.0050)))
        add("ram", "ram_print", "MP2_RAM_Print", text("MINDPROS", 0.0044, LEFT(-0.0064) @ Matrix.Translation((-y - 0.0028, RZ + 0.0215, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), align="CENTER"))
        add("ram", "ram_side_print", "MP2_Silk", text("MINDPROS  DDR5", 0.0046, FRONT(y - 0.00435) @ Matrix.Translation((0.0120, RZ - 0.0070, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), align="CENTER"))
claim(-0.042, 0.259, -0.005, 0.424)
# power stages (MOSFETs) beside the chokes, CMOS battery in its holder, printed markings
for k in range(9):
    add(g, "mb_mosfets", "MP2_IC", on(-0.1512, 0.303 + k * 0.0098, 0.0052, 0.0060, 0.0010, 0.0002), on(-0.137 + k * 0.0092, 0.3885, 0.0060, 0.0052, 0.0010, 0.0002))
    for j in range(4):
        add(g, "mb_pins", "MP2_Silver", on(-0.1512, 0.303 + k * 0.0098 - 0.0021 + j * 0.0014, 0.0064, 0.0005, 0.0003, 0), on(-0.137 + k * 0.0092 - 0.0021 + j * 0.0014, 0.3885, 0.0005, 0.0064, 0.0003, 0))
BU, BV = -0.1755, 0.2275
add(g, "mb_battery_holder", "MP2_IC", plate(circle(BU, BV, 0.0114, 48), [circle(BU, BV, 0.0102, 48)], t=0.0050, bevel=0.0004, fr=LEFT(XB - 0.0050)))
add(g, "mb_battery", "MP2_Cap", plate(circle(BU, BV, 0.0100, 48), t=0.0042, bevel=0.0007, fr=LEFT(XB - 0.0046), res=3))
add(g, "mb_battery_clip", "MP2_Gold", box((XB - 0.0053, -BU - 0.0118, BV - 0.0020), (XB - 0.0046, -BU - 0.0060, BV + 0.0020), 0.0002, 1))
claim(BU - 0.012, BV - 0.012, BU + 0.012, BV + 0.012)
silk = LEFT(XB - 0.0002)
for body, u, v, sz in (("CR2032 3V", BU - 0.006, BV - 0.0010, 0.0024), ("MINDPROS  M1", -0.098, 0.2535, 0.0052), ("M.2_1  PCIe 5.0", -0.050, 0.2535, 0.0030), ("DDR5", 0.0005, 0.2560, 0.0034),
                       ("A1   A2   B1   B2", -0.0375, 0.2560, 0.0024), ("ATX_PWR1", 0.0135, 0.2935, 0.0026), ("CPU_FAN1", -0.004, 0.4275, 0.0024), ("EZ_DEBUG", 0.0085, 0.3885, 0.0024),
                       ("JBAT1", -0.160, 0.2160, 0.0024), ("M.2_2", 0.0125, 0.2330, 0.0026), ("USB_C1", 0.0140, 0.2620, 0.0024)):
    onb = body == "CR2032 3V"
    add(g, "mb_battery_text" if onb else "mb_silk", "MP2_IC" if onb else "MP2_Silk", text(body, sz, (LEFT(XB - 0.0089) if onb else silk) @ Matrix.Translation((u, v, 0)), t=0.0001))
    if not onb:
        claim(u - 0.001, v - 0.001, u + len(body) * sz * 0.62, v + sz)
for u0, v0, u1, v1 in ((0.0268, 0.3020, 0.0398, 0.3590),):
    add(g, "mb_silk", "MP2_Silk", plate(rrect(u0, v0, u1, v1, 0.001, 3), [rrect(u0 + 0.0004, v0 + 0.0004, u1 - 0.0004, v1 - 0.0004, 0.0007, 3)], t=0.0001, bevel=0, fr=silk))
# edge connectors
add(g, "mb_atx24", "MP2_IC", *[on(0.0335 + (c - 0.5) * 0.0045, 0.306 + k * 0.0043, 0.0041, 0.0039, 0.011, 0.0003) for k in range(12) for c in (0, 1)])
add(g, "mb_eps", "MP2_IC", *[on(-0.182 + k * 0.0043, 0.4265 + c * 0.0043, 0.0039, 0.0039, 0.011, 0.0003) for k in range(8) for c in (0, 1)])
claim(0.028, 0.300, 0.041, 0.360)
for v in (0.268, 0.281, 0.373, 0.386, 0.399):
    add(g, "mb_headers", "MP2_IC", on(0.0335, v, 0.0085, 0.0095, 0.0075, 0.0006))
    claim(0.028, v - 0.006, 0.041, v + 0.006)
for u, v in ((-0.195, 0.240), (0.034, 0.426), (0.034, 0.250), (-0.030, 0.428), (-0.150, 0.236), (0.022, 0.215), (-0.195, 0.140), (0.034, 0.140)):
    add(g, "mb_pads", "MP2_Gold", plate(circle(u, v, 0.0046, 28), t=0.0004, fr=LEFT(XB - 0.0004)))
    add(g, "mb_screws", "MP2_Silver", plate(circle(u, v, 0.0034, 28), [circle(u, v, 0.0011, 6)], t=0.0020, bevel=0.0006, fr=LEFT(XB - 0.0022)))
    claim(u - 0.005, v - 0.005, u + 0.005, v + 0.005)


def free(u, v, w, h):
    return all(u + w < c[0] or u - w > c[2] or v + h < c[1] or v - h > c[3] for c in used) and -0.202 < u - w and u + w < 0.038 and 0.133 < v - h and v + h < 0.432


n = 0
for _ in range(900):                         # chips, then hundreds of tiny surface parts
    if n >= 26:
        break
    w, h = rnd.choice(((0.007, 0.007), (0.0045, 0.006), (0.010, 0.010), (0.004, 0.004)))
    u, v = rnd.uniform(-0.2, 0.036), rnd.uniform(0.21, 0.43)
    if free(u, v, w / 2 + 0.001, h / 2 + 0.001):
        add(g, "mb_ics", "MP2_IC", on(u, v, w, h, 0.0013, 0.0002))
        for k in range(int(h / 0.001)):
            add(g, "mb_pins", "MP2_Silver", box((XB - 0.0004, -u - w / 2 - 0.0008, v - h / 2 + (k + 0.3) * 0.001), (XB, -u + w / 2 + 0.0008, v - h / 2 + (k + 0.7) * 0.001), 0))
        claim(u - w / 2 - 0.001, v - h / 2 - 0.001, u + w / 2 + 0.001, v + h / 2 + 0.001)
        n += 1
n = 0
for _ in range(9000):
    if n >= 520:
        break
    u, v = rnd.uniform(-0.2, 0.036), rnd.uniform(0.21, 0.43)
    k, vertical = rnd.choice((1, 2, 4)), rnd.random() < 0.5
    if free(u, v, 0.003, 0.003):
        for j in range(k):
            du, dv = ((j - k / 2) * 0.0013, 0) if vertical else (0, (j - k / 2) * 0.0013)
            w, h = (0.0007, 0.0014) if vertical else (0.0014, 0.0007)
            add(g, "mb_smd", rnd.choice(("MP2_SMD", "MP2_IC", "MP2_SMD")), box((XB - 0.0007, -(u + du) - w / 2, v + dv - h / 2), (XB, -(u + du) + w / 2, v + dv + h / 2), 0))
        n += 1

# board: rounded plate with drawn copper traces
W, H = 2048, 2560
tr = np.zeros((H, W), np.float32)
nrng = np.random.default_rng(5)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
for _ in range(420):
    x, y, d, k = nrng.integers(0, W), nrng.integers(0, H), int(nrng.choice([0, 2, 4, 6])), int(nrng.integers(2, 9))
    for _seg in range(int(nrng.integers(3, 7))):
        ln = int(nrng.integers(30, 260))
        dx, dy = DIRS[d]
        t = np.arange(ln)
        for j in range(k):
            ox, oy = (j * 7 * (-dy), j * 7 * dx)
            xs, ys = x + ox + t * dx, y + oy + t * dy
            ok = (xs >= 0) & (xs < W - 2) & (ys >= 0) & (ys < H - 2)
            tr[ys[ok], xs[ok]] = tr[ys[ok] + 1, xs[ok]] = tr[ys[ok], xs[ok] + 1] = 1
        x, y, d = x + ln * dx, y + ln * dy, (d + int(nrng.choice([-1, 1]))) % 8
yy, xx = np.mgrid[-5:6, -5:6]
disk = ((xx ** 2 + yy ** 2) <= 22) & ((xx ** 2 + yy ** 2) >= 5)
via = np.zeros_like(tr)
for vx, vy in zip(nrng.integers(6, W - 6, 2600), nrng.integers(6, H - 6, 2600)):
    via[vy - 5:vy + 6, vx - 5:vx + 6][disk] = 1
px = np.ones((H, W, 4), np.float32)
for c, (bg, line, gold) in enumerate(((0.030, 0.072, 0.42), (0.036, 0.092, 0.33), (0.046, 0.115, 0.17))):
    px[..., c] = np.where(via > 0, gold, np.where(tr > 0, line, bg)) * 0.6
img = bpy.data.images.new("MP2_PCB_Traces", W, H)
img.pixels.foreach_set(px.ravel())
img.pack()
pcbm = mat("MP2_PCB", (0.01, 0.01, 0.012), 0.52)
next(n for n in pcbm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0.10
tx = pcbm.node_tree.nodes.new("ShaderNodeTexImage")
tx.image = img
gm = pcbm.node_tree.nodes.new("ShaderNodeGamma")          # near-black board, traces stay readable
gm.inputs["Gamma"].default_value = 1.7
pcbm.node_tree.links.new(tx.outputs[0], gm.inputs["Color"])
pcbm.node_tree.links.new(gm.outputs[0], next(n for n in pcbm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
pcb = O["AST_002_mb_pcb"]
me = plate(rrect(-0.204, 0.13, 0.040, 0.435, 0.003), t=0.0018, bevel=0.0002, fr=mbf)
uv = me.uv_layers.new(name="UVMap")
for lp in me.loops:
    co = me.vertices[lp.vertex_index].co
    uv.data[lp.index].uv = ((-co.y + 0.204) / 0.244, (co.z - 0.13) / 0.305)
me.transform(pcb.matrix_world.inverted() @ RW)
me.materials.append(pcbm)
pcb.data = me

# ------------------------------------------------------------------ cables, tubes, grommets
for k in range(12):
    for c in (0, 1):
        z, u = 0.306 + k * 0.0043, 0.0335 + (c - 0.5) * 0.0045
        b = rnd.uniform(-0.0006, 0.0006)
        add("cables", "cable_atx24", "MP2_Wire", tube([(0.026, -u, z), (0.006, -u - 0.001, z + 0.002 + b), (-0.014 + c * 0.0042, -0.0500, z + 0.006), (-0.012 + c * 0.0042, -0.0610, z + 0.005 + b), (0.012, -0.0715 + c * 0.003, z - 0.004), (0.042, -0.0640 + c * 0.003, z - 0.012)], 0.00185, 2, 8))
for y, x in ((-0.0500, -0.0119),):
    add("cables", "cable_combs", "MP2_Plastic_Matte", box((x - 0.0050, y - 0.0012, 0.3085), (x + 0.0050, y + 0.0012, 0.3630), 0.0006))
for k in range(8):
    for c in (0, 1):
        x, y = -0.0595 + c * 0.005, 0.0098 + k * 0.0029
        add("cables_fixed", "cable_gpu", "MP2_Wire", tube([(x, y, Z1 + 0.006), (x + 0.002, y, Z1 + 0.0125), (-0.038 + c * 0.003, y * 0.85 - 0.003, 0.1975 + c * 0.003), (-0.014, y * 0.6 - 0.020, 0.1960), (0.012, -0.0500 + k * 0.0006, 0.1850 - k * 0.0014), (0.042, -0.0610 + k * 0.0006, 0.1760 - k * 0.0014)], 0.00130, 2, 8))
        yy0 = 0.182 - k * 0.0043
        add("cables", "cable_eps", "MP2_Wire", tube([(0.026, yy0, 0.4265 + c * 0.0043), (0.010, yy0, 0.431 + c * 0.004), (0.003 + c * 0.003, yy0 + 0.001, 0.446 + c * 0.003), (0.018, yy0 + 0.002, 0.4570 + c * 0.003), (0.041, yy0 + 0.002, 0.4520 + c * 0.003)], 0.0017, 2, 8))
for y, zt in ((0.078, 0.4470), (0.112, 0.4335)):      # from the pump's top fittings, leaning forward as in the reference, behind the fans, back to the radiator tank
    add("cooling", "cooler_tubes", "MP2_Braid", tube([(0.0129, y, 0.3890 - BD), (0.0108, y - 0.0005, 0.3990 - BD), (0.0074, y - 0.0060, 0.3480), (0.0100, y - 0.0140, 0.3760), (0.0185, y - 0.0200, 0.4030),
                                                     (0.0200, y - 0.0190, zt - 0.0100), (0.0200, y - 0.0060, zt), (0.0200, y + 0.0300, zt), (0.0200, 0.182, zt), (0.0180, 0.199, zt), (0.0137, 0.205, zt)], 0.0056, 6, 16))
    add("cooling", "cooler_collars", "MP2_Pump_Metal_Dark", plate(circle(0.205, zt, 0.0066, 40), [circle(0.205, zt, 0.0050, 40)], t=0.0050, bevel=0.0008, fr=frame((0, 1, 0), (0, 0, 1), (0.0185, 0, 0))),
        plate(circle(0.0129, y, 0.0068, 40), t=0.004, bevel=0.0008, fr=TOP(0.3945 - BD)))
CC = Vector((0.0364, 0.095, 0.345))
CM = {"cooler_coldplate": "MP_Cold_Plate_Copper", "cooler_side_light": "MP2_LED", "cooler_ring": "MP2_Pump_Light", "cooler_bezel": "MP2_Pump_Gloss", "cooler_edge": "MP2_Pump_Metal",
      "cooler_cap": "MP2_Pump_Glass", "cooler_screws": "MP2_Pump_Metal", "cooler_fittings": "MP2_Pump_Metal_Dark"}
mat("MP2_Pump_Light", (0, 0, 0), 0.3, emit=(0.0, 0.29, 1.0), strength=1.05)
for n_, me in sculta("HW-008_Liquid_Cooling/02_Sculta/Exports/HW-008_v002.glb", CC).items():
    me.name = f"AST_001_{n_}"
    me.materials.append(M[CM.get(n_, "MP2_Pump_Dark")])
    ob = O.new(me.name, me)
    O["AST_001_Cooler"].users_collection[0].objects.link(ob)
    ob.parent, ob.matrix_parent_inverse = O["AST_001_Cooler"], Matrix()
    bpy.context.view_layer.update()
    ob.matrix_world = RW
    ob["mp_status"] = "BUILT_P00_LOOK_STEP3"
def on_cooler(name, material, *meshes):              # small parts that belong to the cooler, so hiding it hides them too
    bm = bmesh.new()
    for m_ in meshes:
        bm.from_mesh(m_)
    me = bpy.data.meshes.new(f"AST_001_{name}")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M[material])
    ob = O.new(me.name, me)
    O["AST_001_Cooler"].users_collection[0].objects.link(ob)
    ob.parent, ob.matrix_parent_inverse = O["AST_001_Cooler"], Matrix()
    bpy.context.view_layer.update()
    ob.matrix_world = RW


mat("MP2_Bezel_Plate", (0.055, 0.058, 0.065), 0.38)
mat("MP2_Display_White", (0, 0, 0), 0.4, emit=(0.80, 0.92, 1.0), strength=1.1)
mat("MP2_Display_Line", (0, 0, 0), 0.4, emit=(0.0, 0.75, 0.85), strength=1.2)
DF = LEFT(-0.0029) @ Matrix.Translation((-CC.y, CC.z, 0))
at = lambda x, y: DF @ Matrix.Translation((x, y, 0))
on_cooler("cooler_display_text", "MP2_Display_White", text("CPU", 0.0068, at(-0.0185, 0.0125)), text("38", 0.0200, at(-0.0205, -0.0010) @ Matrix.Diagonal((1.35, 1, 1, 1))), text("\u00b0C", 0.0085, at(0.0060, 0.0085)),
          text("LOAD 24 %", 0.0046, at(0.0010, -0.0105), align="LEFT"))
wave = [(-0.0205 + i * 0.0021, -0.0070 + 0.0065 * (i / 20) ** 1.3 + 0.0014 * math.sin(i * 0.55)) for i in range(21)]
on_cooler("cooler_display_line", "MP2_Display_Line", plate(ribbon(wave, 0.0009), t=0.0002, bevel=0, fr=DF))
sector = lambda a0, r0, r1: [(r1 * math.cos(a0 + i * 0.05), r1 * math.sin(a0 + i * 0.05)) for i in range(-5, 6)] + [(r0 * math.cos(a0 - i * 0.05), r0 * math.sin(a0 - i * 0.05)) for i in range(-5, 6)]
on_cooler("cooler_bezel_plates", "MP2_Bezel_Plate", *[plate(sector(math.pi / 4 + k * math.pi / 2, 0.0290, 0.0362), t=0.0016, bevel=0.0003, fr=LEFT(-0.0050) @ Matrix.Translation((-CC.y, CC.z, 0))) for k in range(4)])
bpy.context.view_layer.update()
logos = [o for o in O["AST_001_Cooler"].children_recursive if "Logo" in o.name]
_lx = min((RW.inverted() @ (o.matrix_world @ Vector(q))).x for o in logos for q in o.bound_box)
for o in logos:                                # logo on the small round display
    o.matrix_world = RW @ Matrix.Translation((-0.0029, CC.y + 0.0005, CC.z - 0.0180)) @ Matrix.Scale(0.40, 4) @ Matrix.Translation((-_lx - 0.0002, -CC.y, -CC.z)) @ RW.inverted() @ o.matrix_world

# ------------------------------------------------------------------ write the parts to the scene
faces = 0
for (group, name, material), bm in parts.items():
    me = bpy.data.meshes.new(f"AST_002_{name}")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M[material])
    ob = O.new(f"AST_002_{name}" if f"AST_002_{name}" not in O else f"AST_002_{name}_{material[4:]}", me)
    ROOT.users_collection[0].objects.link(ob)
    parent = O[f"AST_002_{group.replace('_fixed', '')}"]
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix()
    bpy.context.view_layer.update()
    ob.matrix_world = RW @ Matrix.Translation((0, 0, -BD if group in ("motherboard", "ram", "cables") else 0))
    ob["mp_status"] = "BUILT_P00_LOOK_STEP3"
    faces += len(me.polygons)

for name, (group, hub, items) in spins.items():      # origin on the hub, so a plain rotation spins the fan
    bm, names = bmesh.new(), []
    for material, me in items:
        if material not in names:
            names.append(material)
        first = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for fc in bm.faces[first:]:
            fc.material_index = names.index(material)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(f"AST_002_{name}")
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Translation(-hub))
    for material in names:
        me.materials.append(M[material])
    ob = O.new(me.name, me)
    ROOT.users_collection[0].objects.link(ob)
    ob.parent = O[f"AST_002_{group}"]
    ob.matrix_parent_inverse = Matrix()
    bpy.context.view_layer.update()
    ob.matrix_world = RW @ Matrix.Translation(hub)
    ob["mp_status"] = "BUILT_P00_LOOK_STEP3"
    faces += len(me.polygons)
if BD:
    for n_ in ("AST_002_mb_pcb", "AST_002_mb_pcie_x16", "AST_002_mb_pcie_x4", "AST_002_case_rear_io", "CASE_EXIT"):
        O[n_].matrix_world = Matrix.Translation((0, 0, -BD)) @ O[n_].matrix_world
    bpy.context.view_layer.update()
    print("P board group and the four signal anchors lowered", a.board_drop, "mm")
O["AST_002_mb_pcie_x16"].data = O["AST_002_mb_pcie_x16"].data.copy()
O["AST_002_mb_pcie_x16"].data.materials[0] = M["MP2_Steel_Dark"]
for ft in [x for x in bpy.data.fonts if x.filepath != "<builtin>"]:      # the text is outlines now: no font file dependency
    if not any(ft in (c.font, c.font_bold, c.font_italic, c.font_bold_italic) for c in bpy.data.curves if isinstance(c, bpy.types.TextCurve)):
        bpy.data.fonts.remove(ft, do_unlink=True)
print("P rotors", len(spins), "fonts left", [x.filepath for x in bpy.data.fonts])

# ------------------------------------------------------------------ light inside the case
acc = bpy.data.collections["LIGHTS_ACCENT"]


def lamp(name, loc, tgt, w, sx, sy, col, role):
    L = bpy.data.lights.new(name, "AREA")
    L.shape, L.size, L.size_y, L.energy, L.color = "RECTANGLE", sx, sy, w, col
    ob = O.new(name, L)
    acc.objects.link(ob)
    ob.matrix_world = RW @ Matrix.Translation(loc) @ (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    ob["mp_role"] = role


lamp("LGT_PC_Roof_Fans", (-0.085, 0.005, 0.392), (-0.02, 0.030, 0.20), 3.6, 0.08, 0.34, (0.0, 0.30, 1.0), "blue light of the roof fans on the parts below")
lamp("LGT_PC_Front_Fans", (0.03, -0.180, 0.25), (-0.02, 0.10, 0.25), 0.8, 0.16, 0.34, (0.0, 0.29, 1.0), "blue light of the front fans into the case")
lamp("LGT_PC_Glass_Fill", (-0.150, -0.060, 0.330), (0.0, 0.03, 0.22), 0.55, 0.05, 0.25, (0.80, 0.90, 1.0), "faint neutral fill so the parts stay readable")
lamp("LGT_PC_Front_Face", (0.047, -0.2285, 0.25), (0.047, -0.10, 0.25), 0.2, 0.10, 0.34, (0.08, 0.42, 1.0), "blue light of the strips on the front fan blades")
lamp("LGT_PC_GPU_Face", (-0.42, -0.03, 0.34), (-0.078, -0.01, 0.14), 0.25, 0.34, 0.03, (1.0, 0.93, 0.88), "neutral light on the graphics card only")
_ll = bpy.data.collections.new("LL_PC_GPU")
for ob in O["AST_002_gpu"].children_recursive:
    _ll.objects.link(ob)
O["LGT_PC_GPU_Face"].light_linking.receiver_collection = _ll
_in = bpy.data.collections.new("LL_PC_Inside")      # inside lamps light the PC only: not its glass (mirror images), not the desk
for ob in ROOT.children_recursive:
    if ob.type in ("MESH", "CURVE") and not any(k in ob.name for k in ("glass", "right_panel", "case_floor", "grommet")):      # the shell behind the parts stays black
        _in.objects.link(ob)
for _n in ("LGT_PC_Roof_Fans", "LGT_PC_Front_Fans", "LGT_PC_Glass_Fill", "LGT_PC_Front_Face"):
    O[_n].light_linking.receiver_collection = _in
for ob in O:
    if ob.type == "LIGHT":
        ob.visible_camera = ob.visible_transmission = False      # lamps must not show directly or through glass
        if ob.name in ("LGT_PC_Glass_Fill", "LGT_PC_Front_Face") or ob.name == "LGT_Fill_Right" or ob.name.startswith("LGT_Screen_Spill"):
            ob.visible_glossy = False
O["LGT_Wall_Glow_Blue"].visible_glossy = False      # no mirror image of the light in the case glass
O["LGT_Rim_Blue_PC"].hide_render = True             # the case now lights itself
O["LGT_Key_Soft"].data.energy, O["LGT_Wall_Soft"].data.energy = 34.0, 15.0     # Cycles reads brighter than EEVEE
print("P new parts", len(parts), "new faces", faces)

# ------------------------------------------------------------------ checks: envelope and anchors
bpy.context.view_layer.update()
inv = RW.inverted()
pts = [inv @ (o.matrix_world @ Vector(c)) for o in ROOT.children_recursive if o.type == "MESH" for c in o.bound_box]
print("P logo", [(o.name, [round(min((inv @ (o.matrix_world @ Vector(q)))[i] for q in o.bound_box), 4) for i in range(3)], o.hide_render) for o in logos], [(n_, [round(f((inv @ (O[n_].matrix_world @ Vector(q))).x for q in O[n_].bound_box), 4) for f in (min, max)]) for n_ in ("AST_001_cooler_cap", "AST_001_cooler_bezel")])
print("P envelope", [round(min(p[i] for p in pts), 4) for i in range(3)], [round(max(p[i] for p in pts), 4) for i in range(3)])
print("P anchors", {n: n in O for n in ("CPU_DIE", "CPU_ENTRY", "PCB_EXIT", "CASE_EXIT", "AST_001_Processor", "AST_002_Corner_Screen")})

# ------------------------------------------------------------------ previews (low-sample Cycles stills: glass and reflections)
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
saved_engine = scene.render.engine
scene.render.engine = "CYCLES"
scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "GPU", a.samples, True
scene.cycles.transparent_max_bounces, scene.cycles.transmission_bounces, scene.cycles.max_bounces = 16, 12, 12
scene.render.image_settings.file_format = "PNG"
cu = bpy.data.cameras.new("CAM_INSPECT_PC_Closeup")
cam = O.new(cu.name, cu)
O["CAM_MASTER"].users_collection[0].objects.link(cam)
cu.lens, cu.clip_start = 62, 0.01
loc, tgt = Vector((-1.10, -0.40, 0.255)), Vector((-0.02, -0.022, 0.236))
cam.matrix_world = RW @ Matrix.Translation(loc) @ (tgt - loc).to_track_quat("-Z", "Y").to_matrix().to_4x4()
cu = bpy.data.cameras.new("CAM_INSPECT_PC_RefView")       # viewpoint of 01_pc.png: low and almost square to the glass
rcam = O.new(cu.name, cu)
O["CAM_MASTER"].users_collection[0].objects.link(rcam)
cu.lens, cu.clip_start = 69.719, 0.01          # solved from 16 case corners in 01_pc.png
rcam.matrix_world = RW @ Matrix.Translation((-1.17806, -0.28727, 0.21886)) @ Euler((1.589100, 0.006377, -1.314787)).to_matrix().to_4x4()
VIEWS = {"close": (cam, 960, 960), "ref": (rcam, 960, 960), "master": (O["CAM_MASTER"], 1280, 720)}
tree = {ROOT, *ROOT.children_recursive}
for v in a.views.split(","):
    scene.camera, scene.render.resolution_x, scene.render.resolution_y = VIEWS[v]
    scene.render.resolution_percentage = a.scale
    r = scene.render
    r.use_border = r.use_crop_to_border = a.crop and v == "master"
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.66, 1.0, 0.12, 0.64
    scene.render.filepath = str(Path(a.previews) / f"step3_{v}.png")
    t0 = time.time()
    others = [o for o in O if o not in tree and o.type in ("MESH", "CURVE", "FONT") and (o.visible_camera or o.visible_glossy)] if v == "ref" else []
    was = [(o, o.visible_camera, o.visible_glossy, o.visible_transmission) for o in others]
    for o in others:                                # product view: the desk still lights the PC but is not shown
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
    bpy.ops.render.render(write_still=True)
    for o, c_, g_, t_ in was:
        o.visible_camera, o.visible_glossy, o.visible_transmission = c_, g_, t_
    print("P still", scene.render.filepath, round(time.time() - t0, 1), "s")
scene.camera, scene.render.engine, scene.render.use_border = O["CAM_MASTER"], saved_engine, False
if a.out:
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    print("P saved", a.out)
