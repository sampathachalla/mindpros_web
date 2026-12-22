"""Phase 00 look match for the desk items around the PC: Codex Micro, DGX Spark, keyboard, router, webcam, monitor arm, mouse.

References: 00_master.webp and 02..08 in 02_Visual_References/02_Workstation/Phase00_References.
Hard shells come from Sculta GLB files (DEV-002 v009, AST-009 v007, AST-008 v004, DSP-003 v005); round forms, keycaps, mesh,
icons and materials are made here. The PC (AST-002, approved v034) is not touched. Roots, anchors, sockets, joints, pivots and
key, stem and switch objects keep their names. align() (v037) moves the Spark, turns the router and raises the keyboard, with their cables. No third-party brand marks: only the MindPROS name is used.

blender -b <v034.blend> --factory-startup --python-exit-code 3 -P phase00_items_detail.py -- --out <vNNN.blend> [--items codex,spark,...]
An existing --out file is never overwritten. All sizes below are millimetres in the asset's own space (x right, y to the wall, z up).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--items", default="codex,spark,keyboard,router,webcam,arm,mouse,setting,align,sign,desk_light,test_camera")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")

O, M = bpy.data.objects, bpy.data.materials
PRJ = Path(__file__).resolve().parents[3]
LIB = PRJ / "03_Asset_Library"
TAU = math.tau
MM = Matrix.Scale(0.001, 4)
RX90 = Matrix.Rotation(math.radians(90), 4, "X")          # drawn (x, y) -> (x, z), facing -Y


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.5, metal=0.0, spec=0.5, trans=0.0, emit=None, power=0.0, grain=0.0, scale=2500, coat=0.0, glow=False, ior=1.5):
    m = M.get(name) if M.get(name) and not M[name].library else M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, p = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    i = p.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value, i["IOR"].default_value = rough, metal, ior
    i["Specular IOR Level"].default_value, i["Transmission Weight"].default_value, i["Coat Weight"].default_value = spec, trans, coat
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (*emit, 1), power
    if glow:                                               # light inside the part, painted per vertex in the attribute "glow"
        at, mul = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath")
        at.attribute_name, mul.operation, mul.inputs[1].default_value = "glow", "MULTIPLY", power
        nt.links.new(at.outputs["Fac"], mul.inputs[0])
        nt.links.new(mul.outputs[0], i["Emission Strength"])
    if grain:                                              # fine surface texture at real scale
        tc, nz, bp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 2
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.0001
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


# ------------------------------------------------------------------ geometry (meshes in mm)
def smooth(me, deg=35):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def from_bm(bm, deg=35, fix=True):
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    return smooth(me, deg)


def ring(hw, hh, r, n=8, step=None):
    """Rounded rectangle, always the same number of points for the same n and step grid."""
    r = min(r, hw, hh)
    k = step or 1
    cs = [(hw - r, hh - r, 0), (-hw + r, hh - r, 90), (-hw + r, -hh + r, 180), (hw - r, -hh + r, 270)]
    pts = []
    for j, (cx, cy, a0) in enumerate(cs):
        arc = [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        pts += arc
        nx, ny, a1 = cs[(j + 1) % 4]
        q = (nx + r * math.cos(math.radians(a1)), ny + r * math.sin(math.radians(a1)))
        pts += [(arc[-1][0] + (q[0] - arc[-1][0]) * i / k, arc[-1][1] + (q[1] - arc[-1][1]) * i / k) for i in range(1, k)]
    return pts


def loft(rings, cap0=False, cap1=True, deg=35):
    """rings: [(points, z)] with equal point counts."""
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
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return from_bm(bm, deg)


def lathe(profile, n=128, axis="Y", deg=30, mod=None):
    """profile: [(radius, position along the axis)]; mod(i, radius, pos) -> (radius, pos) for teeth."""
    bm = bmesh.new()
    vs = []
    for r, t in profile:
        row = []
        for i in range(n):
            rr, tt = mod(i, r, t) if mod else (r, t)
            c, s = math.cos(TAU * i / n) * rr, math.sin(TAU * i / n) * rr
            row.append(bm.verts.new((c, tt, s) if axis == "Y" else (c, s, tt) if axis == "Z" else (tt, c, s)))
        vs.append(row)
    for A, B in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return from_bm(bm, deg)


def curve_mesh(cu):
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    return smooth(me)


def plate(outline, holes=(), t=2.0, bevel=0.3, res=2):
    """Flat part, front face on z = 0, body below it."""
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
    me = curve_mesh(cu)
    me.transform(Matrix.Translation((0, 0, -t / 2)))
    return me


def strokes(lines, w, flat=0.18):
    """Icon lines with round ends, lying on z = 0."""
    cu = bpy.data.curves.new("tmp", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", w / 2, 2, True
    for pts, closed in lines:
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = closed
    me = curve_mesh(cu)
    me.transform(Matrix.Diagonal((1, 1, flat, 1)))
    return me


def text(body, size, align="CENTER", depth=0.03):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = body, size, align, "CENTER", depth
    return curve_mesh(cu)


def circ(x, y, r, n=40, a0=0.0, a1=360.0):
    m = n if abs(a1 - a0) >= 360 else n + 1
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(m)]


def box(lo, hi, bevel=0.3, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(lo), Vector(hi)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.4 * min(hi - lo)), segments=seg, profile=0.5, affect="EDGES")
    return from_bm(bm)


def join(*parts):
    bm = bmesh.new()
    for me in parts:
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return from_bm(bm, fix=False)


def moved(me, *xf):
    m = Matrix()
    for x in xf:
        m = m @ (x if isinstance(x, Matrix) else Matrix.Translation(x))
    me.transform(m)
    return me


def rz(d):
    return Matrix.Rotation(math.radians(d), 4, "Z")


# ------------------------------------------------------------------ placing: keeps the object, its parent and its pivot
def put(root, name, me, material, group=None):
    """me is in mm in the root's space. An existing object keeps its transform; only the shape changes."""
    me.name = name.split("_", 2)[-1] + "_v2"
    me.materials.clear()
    for m in (material if isinstance(material, (list, tuple)) else [material]):
        me.materials.append(m)
    R = O[root].matrix_world
    ob = O.get(name)
    if ob is None:
        g = O[group]
        ob = O.new(name, me)
        for c in O[root].users_collection:
            c.objects.link(ob)
        ob.parent, ob.matrix_world = g, R
        bpy.context.view_layer.update()
    me.transform(ob.matrix_world.inverted() @ R @ MM)
    ob.data = me
    ob["mp_look"] = "phase00_items_detail.py"
    return ob


def sculta(path):
    """GLB parts as {name: (mesh, node matrix)}; the import objects are removed."""
    before = set(O)
    bpy.ops.import_scene.gltf(filepath=str(LIB / path))
    new = [o for o in O if o not in before]
    out = {o.name.split(".")[0]: (o.data, o.matrix_world.copy()) for o in new if o.type == "MESH"}
    for o in new:
        O.remove(o, do_unlink=True)
    for me, _ in out.values():
        smooth(me, 32)
    return out


def shell(G, n):
    """One Sculta part in mm, asset space."""
    me, mw = G[n]
    me.transform(MM.inverted() @ mw)
    return me


def drop(*names):
    for n in names:
        if O.get(n):
            O.remove(O[n], do_unlink=True)


BLACK = mat("MP_Item_Black_Satin", (0.010, 0.010, 0.011), 0.42, spec=0.4, grain=0.25)
INK = mat("MP_Item_Ink", (0.018, 0.02, 0.024), 0.55)
GREY_INK = mat("MP_Item_Ink_Grey", (0.16, 0.165, 0.175), 0.5)


# ================================================================== Codex Micro
CODEX_UP = 3.0                                             # deck, keys and controls sit this much higher (thicker clear body)


def codex():
    R = "AST_003_Codex_Micro"
    rim = mat("MP_Codex_Rim_Frosted", (0.20, 0.30, 0.26), 0.30, trans=0.68, emit=(0.0, 0.62, 0.27), power=10.0, glow=True, spec=0.5, ior=1.45)
    deck = mat("MP_Codex_Deck", (0.27, 0.29, 0.30), 0.42, spec=0.45, grain=0.15, scale=1800)
    white = mat("MP_Codex_Cap_White", (0.56, 0.57, 0.58), 0.42, spec=0.4, grain=0.12, scale=1600)
    frost = mat("MP_Codex_Cap_Frosted", (0.70, 0.74, 0.77), 0.32, trans=0.72, spec=0.5, ior=1.4)
    lit = mat("MP_Codex_Cap_Lit", (0.45, 0.95, 0.72), 0.32, trans=0.5, emit=(0.0, 0.85, 0.50), power=1.5, ior=1.4)
    stem = mat("MP_Codex_Stem_Blue", (0.12, 0.14, 0.42), 0.45)
    amber = mat("MP_Codex_Smd_Amber", (0.45, 0.30, 0.08), 0.35)
    pad = mat("MP_Codex_Smd_Metal", (0.6, 0.6, 0.6), 0.3, metal=1.0)

    def E(inset, r, z):
        return ring(60.95 - inset, 60.95 - inset, r, 14, 24), z
    base = loft([E(4, 17, 1.5), E(1.4, 19, 2.2), E(0.3, 20, 4), E(0, 20, 5.2), E(0, 20, 6.4), E(0, 20, 8), E(0, 20, 10.6), E(0.45, 19.7, 10.8), E(0.45, 19.7, 11.2), E(0, 20, 11.4), E(0.1, 20, 13.4 + CODEX_UP),
                 E(0.8, 19.4, 15.2 + CODEX_UP), E(2.2, 18.2, 16.4 + CODEX_UP), E(4.2, 16.4, 17.0 + CODEX_UP), E(9.0, 8, 17.2 + CODEX_UP), E(9.4, 7.4, 16.6 + CODEX_UP), E(9.6, 7, 3.0)], cap0=True, cap1=True, deg=50)
    at = base.attributes.new("glow", "FLOAT", "POINT")
    for v, d in zip(base.vertices, at.data):                # lamps low in the front corners and the sides, soft elsewhere
        x, y, z = v.co
        low = math.exp(-((z - 6.0) / 2.9) ** 2)
        front = sum(math.exp(-((x - c) / 11) ** 4) for c in (-34, 34)) * math.exp(-((y + 61) / 5) ** 2)
        side = math.exp(-((abs(x) - 61) / 5) ** 2) * math.exp(-((y + 6) / 26) ** 2)
        rear = math.exp(-((y - 61) / 5) ** 2) * math.exp(-(x / 34) ** 2) * 0.5
        d.value = 0.012 + 0.03 * math.exp(-((max(abs(x), abs(y)) - 52) / 3) ** 2) + low * (1.0 * front + 0.75 * side + 0.6 * rear)
    put(R, "AST_003_codex_base", base, rim)
    put(R, "AST_003_codex_plate", moved(plate(ring(51, 51, 6.5, 10), [circ(-32.4, -27.7, 4.5)], 3, 0.5), (0, 0, 19)), deck)
    put(R, "AST_003_codex_plate_line", moved(plate(ring(48.4, 48.4, 5, 10), [ring(48.15, 48.15, 4.8, 10)], 0.06, 0.01), (0, 0, 19.03)), GREY_INK, "AST_003_plate")
    put(R, "AST_003_codex_well_ring", join(*[moved(plate(circ(0, 0, o, 64), [circ(0, 0, i, 64)], t, 0.12), (-32.4, -27.7, z)) for o, i, t, z in
                                            ((7.6, 7.2, 0.3, 19.2), (6.2, 4.5, 0.5, 19.25))]), deck)
    c48 = circ(0, 0, 1, 48)

    def hx(r):
        out = []
        for i in range(48):
            t = TAU * i / 48
            k = math.cos(math.pi / 6) / math.cos((t % (math.pi / 3)) - math.pi / 6)
            out.append((r * k * math.cos(t), r * k * math.sin(t)))
        return out

    def sc(r):
        return [(x * r, y * r) for x, y in c48]
    screws = [moved(loft([(sc(2.95), 19.0), (sc(2.95), 21.0), (sc(2.6), 21.4), (sc(2.0), 21.4), (hx(1.75), 21.3), (hx(1.6), 19.9)]), (x, y, 0))
              for x, y in ((-44.5, 45), (44.5, 45), (-44.5, -41), (44.5, -41))]
    put(R, "AST_003_codex_screws", join(*screws), BLACK)
    put(R, "AST_003_codex_leds", box((-45.1, -24.6, 19.0), (-42.6, -23.4, 19.7), 0.1), M["MP_Status_LED"])
    smd = [box((-44.6, y - 0.6, 19.0), (-43.2, y + 0.6, 19.65), 0.1) for y in (-27.6, -31.2)]
    put(R, "AST_003_codex_smd", join(*smd), amber, "AST_003_plate")
    put(R, "AST_003_codex_smd_ends", join(*[box((x - 0.35, y - 0.62, 19.0), (x + 0.35, y + 0.62, 19.7), 0.1) for y in (-24, -27.6, -31.2) for x in (-45.2, -42.6)]), pad, "AST_003_plate")
    # labels on the deck
    labels = [moved(text("MindPROS Micro", 2.9), (-46.4, -11, 19.03), rz(90)), moved(text("You can just build things", 2.9), (46.4, -7, 19.03), rz(-90)),
              moved(text("Let's build", 2.9), (0, -46, 19.03)), moved(strokes([([(0, -1.6), (0, 1.7)], False), ([(-1.8, 0), (0, 1.8), (1.8, 0)], False)], 0.3), (0, 47.0, 19.03))]
    put(R, "AST_003_codex_labels", join(*labels), INK, "AST_003_plate")
    # keycaps: circular dish in the white caps, shallow tray in the clear ones
    h = 10.4

    def cap(hw):
        x = hw - 10.1
        f = lambda i, r, z: (ring(hw - i, 10.1 - i, r, 10), z)
        g = lambda rad, z: (ring(x + rad, rad, rad, 10), z)
        return loft([f(0.5, 3.6, 0.2), f(0.1, 4.0, 0.8), f(0, 4.1, 2.5), f(0.75, 4.1, 5.5), f(1.35, 4.1, h - 1.4), f(1.8, 3.9, h - 0.45), f(2.4, 3.6, h), g(7.2, h), g(6.9, h - 0.12), g(6.2, h - 0.55),
                     g(4.8, h - 0.9), g(2.5, h - 1.05)], cap0=True, deg=40)

    def tray():
        f = lambda i, r, z: (ring(10.0 - i, 10.0 - i, r, 10), z)
        return loft([f(0.4, 3.6, 0.2), f(0, 4.0, 1.0), f(0.6, 4.0, 5.5), f(1.2, 3.8, 9.0), f(1.8, 3.5, 9.8), f(2.4, 3.2, 9.8), f(2.9, 2.9, 9.2), f(3.4, 2.6, 7.8)], cap0=True, deg=40)
    m1, m2, mt = cap(10.1), cap(20.9), tray()
    for n, me, mm in (("codex_cap_white_v2", m1, white), ("codex_cap_wide_v2", m2, white), ("codex_cap_clear_v2", mt, frost)):
        me.name = n
        me.materials.append(mm)
        me.transform(MM)
    arrow = lambda x, y, dx, dy: [([(x - dx * 2.0, y), (x, y), (x, y - dy * 2.0)], False)]
    icons = {"K_R3C1": [([(0.9, 2.9), (-2.2, -0.4), (-0.3, -0.4), (-0.9, -2.9), (2.2, 0.4), (0.3, 0.4)], True)],
             "K_R3C2": [(circ(0, 0, 2.6), True), ([(-1.1, 0), (-0.3, -0.9), (1.2, 0.9)], False)],
             "K_R3C3": [(circ(0, 0, 2.6), True), ([(-0.9, -0.9), (0.9, 0.9)], False), ([(-0.9, 0.9), (0.9, -0.9)], False)],
             "K_R3C4": [([(-2.6, 0), (-0.2, 0), (2.4, 2.4)], False), ([(-0.2, 0), (2.4, -2.4)], False)] + arrow(2.4, 2.4, 1, 1) + arrow(2.4, -2.4, 1, -1),
             "K_R4C23": [(ring(1.15, 2.0, 1.15, 8), True), (circ(0, 0.1, 2.2, 24, 180, 360), False), ([(0, -2.1), (0, -3.1)], False), ([(-0.9, -3.1), (0.9, -3.1)], False)],
             "K_R4C4": [(ring(2.7, 2.3, 0.9, 6), True), ([(-1.3, 0.8), (-0.5, 0.1), (-1.3, -0.6)], False), ([(0.1, -0.7), (1.3, -0.7)], False)]}
    for o in list(O[R].children_recursive):
        if o.name.startswith("AST_003_Keycap_"):
            k = o.name[15:]
            clear = k.startswith(("K_R1", "K_R2"))
            o.data = mt if clear else m2 if k == "K_R4C23" else m1
            o["mp_look"] = "phase00_items_detail.py"
            if k == "K_R1C2":                              # the one lit key in the reference
                o.data = mt.copy()
                o.data.materials[0] = lit
            if k in icons:
                me = moved(strokes(icons[k], 0.42), (0, 0, h - 0.98))
                me.materials.append(INK)
                me.transform(MM)
                ic = O.new(f"AST_003_Icon_{k}", me)
                for c in o.users_collection:
                    c.objects.link(ic)
                ic.parent = o
        elif o.name.startswith("AST_003_Stem_"):
            o.data.materials[0] = stem
    # dial: half of the top slopes down across the diagonal
    bm = bmesh.new()
    bm.from_mesh(lathe([(0, 0), (9.6, 0), (9.8, 0.3), (9.8, 11.4), (9.3, 12.0), (0, 12.0)], 96, "Z"))
    d = Vector((1, -1, 0)).normalized()
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 12.0), plane_no=(d * 0.80 + Vector((0, 0, 0.60))).normalized(), clear_outer=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    put(R, "AST_003_codex_knob", moved(from_bm(bm, 30), (-32.4, 35, 21.1)), white)
    put(R, "AST_003_codex_joystick_base", moved(plate(ring(9.6, 9.6, 2.4, 2), [], 1.2, 0.2), (32.4, 35, 20.6)), white)
    ticks = [box((32.4 + x - 0.8, 35 + s * 9.45 - 0.35, 19.1), (32.4 + x + 0.8, 35 + s * 9.45 + 0.35, 20.75), 0.05) for x in (-5.6, -2.8, 0, 2.8, 5.6) for s in (-1, 1)]
    ticks += [box((32.4 + s * 9.45 - 0.35, 35 + y - 0.8, 19.1), (32.4 + s * 9.45 + 0.35, 35 + y + 0.8, 20.75), 0.05) for y in (-5.6, -2.8, 0, 2.8, 5.6) for s in (-1, 1)]
    put(R, "AST_003_codex_joystick_ticks", join(*ticks), BLACK, "AST_003_controls")
    put(R, "AST_003_codex_joystick_cap", moved(lathe([(0, 0), (3.5, 0), (3.5, 2.2), (7.4, 2.6), (8.1, 3.6), (8.1, 5.6), (7.6, 6.6), (6.6, 7.1), (0, 6.8)], 72, "Z"), (32.4, 35, 20.6)), BLACK)
    marks = [([(3.0 * sx, 3.0 * sy), (4.9 * sx, 4.9 * sy)], False) for sx in (-1, 1) for sy in (-1, 1)]
    ob = put(R, "AST_003_codex_joystick_marks", moved(strokes(marks, 0.45), (32.4, 35, 27.65)), GREY_INK, "AST_003_controls")
    mw = ob.matrix_world.copy()
    ob.parent = O["AST_003_codex_joystick_cap"]
    ob.matrix_world = mw
    for g in ("plate", "controls", "keycaps", "switches"):  # the USB port, the feet and the anchors stay
        O["AST_003_" + g].location.z += CODEX_UP * 0.001


# ================================================================== DGX Spark
def spark():
    R = "AST_004_DGX_Spark"
    G = sculta("04_Computing_Devices/DEV-002_NVIDIA_DGX_Spark/02_Sculta/Exports/DEV-002_v009.glb")
    body = mat("MP_Spark_Shell", (0.33, 0.255, 0.155), 0.42, metal=0.88, grain=0.22, scale=3000)
    grille = mat("MP_Spark_Mesh", (0.46, 0.355, 0.22), 0.42, metal=0.8)
    shine = mat("MP_Spark_Plate", (0.27, 0.205, 0.12), 0.28, metal=0.9)
    dark = mat("MP_Spark_Dark", (0.012, 0.010, 0.008), 0.6)
    put(R, "AST_004_spark_chassis", shell(G, "spark_chassis"), body)
    put(R, "AST_004_spark_cover", shell(G, "spark_cover"), body)
    put(R, "AST_004_spark_side_screws", shell(G, "spark_side_screws"), dark, "AST_004_chassis")
    for s in ("left", "right"):
        put(R, f"AST_004_spark_plate_{s}", shell(G, f"spark_plate_{s}"), shine, "AST_004_front")
        put(R, f"AST_004_spark_recess_{s}", shell(G, f"spark_recess_{s}"), shine)
    # real hexagon mesh, 2.7 mm pitch
    p, r, holes = 2.7, 1.33, []
    dz = p * math.sqrt(3) / 2
    for j in range(-9, 10):
        for i in range(-28, 29):
            x, z = (i + 0.5 * (j % 2)) * p, 26.3 + j * dz
            edge = abs(x) > 69.4 or abs(z - 26.3) > 21.2
            under = abs(abs(x) - 54.2) < 13.4 and abs(z - 25.8) < 18.4       # behind a handle plate
            if not edge and not under:
                holes.append([(x + r * math.cos(math.radians(30 + 60 * k)), z + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)])
    slot = lambda s, hw, hh: [(x + s * 61, z + 25.8) for x, z in ring(hw, hh, hw, 8)]
    front = [(x, z + 26.3) for x, z in ring(70.9, 22.4, 0.8, 3)]
    me = plate(front, holes + [slot(s, 5.6, 15.9) for s in (-1, 1)], 1.4, 0.12, 1)
    put(R, "AST_004_spark_grille", moved(me, (0, -74.2, 0), RX90), grille)
    put(R, "AST_004_spark_grille_back", moved(plate(front, [slot(s, 6.7, 17.4) for s in (-1, 1)], 0.4, 0.05), (0, -71.2, 0), RX90), dark, "AST_004_front")
    t = moved(text("MindPROS", 5.2, depth=0.05), (-46.6, -74.83, 25.8), RX90, rz(-90))
    put(R, "AST_004_spark_mark", t, dark, "AST_004_front")
    print("SPARK mesh holes", len(holes))


# ================================================================== keyboard
SYMBOL = {"K_BACKSPACE": "\u2190 backspace", "K_TAB": "tab \u21e5", "K_ENTER": "\u21b5 enter", "K_LSHIFT": "\u21e7 shift", "K_RSHIFT": "\u21e7 shift", "K_LCMD": "\u2318", "K_RCMD": "\u2318",
          "K_M1": "\u25cb", "K_M2": "\u25b3", "K_M3": "\u25a1", "K_M4": "\u2715", "K_UP": "\u2303", "K_LEFT": "\u2039", "K_RIGHT": "\u203a", "K_DOWN": "\u2304", "K_MINUS": "\u2013\n-",
          "K_F1": "\U0001F505\nF1", "K_F2": "\U0001F506\nF2", "K_F3": "\u29c9\nF3", "K_F4": "\u229e\nF4", "K_F5": "\U0001F505\nF5", "K_F6": "\U0001F506\nF6",
          "K_F7": "\u25c1\u25c1\nF7", "K_F8": "\u25b7||\nF8", "K_F9": "\u25b7\u25b7\nF9", "K_F10": "\u25c1\nF10", "K_F11": "\u25c1)\nF11", "K_F12": "\u25c1))\nF12",
          "K_SNAP": "\u2702", "K_MIC": "\U0001F3A4", "K_LIGHT": "\U0001F4A1"}


def keyboard():
    R = "AST_006_Keyboard"
    keys = {k["id"]: k for k in json.loads((PRJ / "06_Master_Workstation/01_Layout/input_params.json").read_text(encoding="utf-8"))["keyboard"]["keys"]}
    col = {"white": mat("MP_Key_White", (0.48, 0.485, 0.49), 0.48, spec=0.35, grain=0.3, scale=2200),
           "dark": mat("MP_Key_Navy", (0.024, 0.031, 0.050), 0.5, spec=0.35, grain=0.3, scale=2200),
           "teal": mat("MP_Key_Teal", (0.035, 0.42, 0.46), 0.48, spec=0.35, grain=0.3, scale=2200)}
    case = mat("MP_Keyboard_Case_Metal", (0.0022, 0.0023, 0.0026), 0.42, metal=0.0, spec=0.22, grain=0.3)
    knob = mat("MP_Keyboard_Knob", (0.045, 0.047, 0.05), 0.35, metal=0.9)
    done, dish = {}, 0.55
    caps = [o for o in O[R].children_recursive if o.name.startswith("AST_006_Keycap_")]
    foot = {}
    for o in caps:
        k = keys["K_" + o.name[15:]]
        old = o.data
        c = [Vector(b) * 1000 for b in o.bound_box]
        hw, hh, h = max(v.x for v in c), max(v.y for v in c), max(v.z for v in c)
        foot[k["id"]] = (o.matrix_local.translation.x * 1000, o.matrix_local.translation.y * 1000, hw, hh)
        if old.name not in done:
            f = lambda i, r, z: (ring(hw - i, hh - i, r, 6), z)
            top = h + 0.35
            rows = [f(0.05, 1.0, 0.2), f(0, 1.0, 1.2), f(0.8, 1.3, h * 0.4), f(1.85, 1.8, h * 0.72), f(2.5, 2.2, h - 0.9), f(2.9, 2.5, h - 0.25), f(3.3, 2.6, top - 0.08), f(3.7, 2.4, top)]
            flat = k["id"] == "K_SPACE"
            rows += [f(5.0, 1.8, top + 0.05)] if flat else [f(4.15, 2.2, top - 0.12), f(4.8, 1.9, top - 0.38), f(5.6, 1.6, top - dish)]
            me = loft(rows, deg=42)
            me.name = old.name + "_v2"
            me.materials.append(col[k["colour"]])
            me.transform(MM)
            done[old.name] = me
        o.data = done[old.name]
        o["mp_look"] = "phase00_items_detail.py"
        lg = O.get("AST_006_Legend_" + o.name[15:])
        if lg:
            cu, kid = lg.data, k["id"]
            cu.body = SYMBOL.get(kid, k["legend"])
            one = cu.body.replace("\n", "")
            lines = cu.body.split("\n")
            if len(lines) == 2:
                cu.size, cu.space_line = (0.0036, 1.12) if kid != "K_NUMCLEAR" else (0.0032, 1.0)
            elif len(one) == 1:
                cu.size = 0.0052
            else:
                cu.size = 0.0038 if k["w_u"] > 1.2 else 0.0034
            cu.offset = 0.00013 if k["colour"] != "dark" else 0.00002   # a little bolder, readable from the main camera
            lg.location.z = (h + 0.35 - dish + 0.10) * 0.001
            lg.data.materials[0] = lg.data.materials[0] if k["colour"] == "dark" else INK
    # the metal top between the key blocks, on the rim plane (tilted 2 degrees)
    m = 0.75

    def rect(ids):
        q = [foot[i] for i in ids]
        x0, x1 = min(c[0] - c[2] for c in q) - m, max(c[0] + c[2] for c in q) + m
        y0, y1 = min(c[1] - c[3] for c in q) - m, max(c[1] + c[3] for c in q) + m
        return x0, y0, x1, y1

    def hole(b):
        x0, y0, x1, y1 = b
        return [(x + (x0 + x1) / 2, y + (y0 + y1) / 2) for x, y in ring((x1 - x0) / 2, (y1 - y0) / 2, 1.0, 3)]
    blocks = [["K_ESC"], ["K_F1", "K_F4"], ["K_F5", "K_F8"], ["K_F9", "K_F12"], ["K_SNAP", "K_LIGHT"], ["K_M1", "K_M4"], ["K_GRAVE", "K_BACKSPACE", "K_LCTRL", "K_RCTRL"],
              ["K_INS", "K_PGUP", "K_DEL", "K_PGDN"], ["K_NUMCLEAR", "K_NUMMINUS", "K_NUM0", "K_NUMENTER"]]
    holes = [hole(rect(b)) for b in blocks]
    u, l = rect(["K_UP"]), rect(["K_LEFT", "K_RIGHT"])
    holes.append([(l[0], l[1]), (l[2], l[1]), (l[2], l[3]), (u[2], l[3]), (u[2], u[3]), (u[0], u[3]), (u[0], l[3]), (l[0], l[3])])
    kx, ky = 61.91, 49.11
    holes.append(hole((kx - 9.6, ky - 9.6, kx + 9.6, ky + 9.6)))
    tilt = Matrix.Translation((0, 0, 22.75)) @ Matrix.Rotation(math.radians(2), 4, "X")
    put(R, "AST_006_kb_deck", moved(plate(ring(222.6, 68.1, 3, 6), holes, 2.2, 0.5), tilt), case, "AST_006_case")
    O["AST_006_kb_case"].data.materials.clear()
    O["AST_006_kb_case"].data.materials.append(case)
    kn = lathe([(0, -5.7), (8.3, -5.7), (8.3, 3.6), (7.7, 4.6), (6.9, 4.6), (6.6, 4.3), (0, 4.3)], 180, "Z", 25, lambda i, r, t: (r - (0.22 if i % 3 == 0 and r > 8 else 0), t))
    put(R, "AST_006_kb_knob", moved(kn, (kx, ky, 27.6), Matrix.Rotation(math.radians(2), 4, "X")), knob)
    print("KEYCAP shapes", len(done), "caps", len(caps))


# ================================================================== router
def router():
    R = "AST_009_Router"
    G = sculta("06_Peripherals/_Proposed/AST-009_Router/02_Sculta/Exports/AST-009_v007.glb")
    shellm = mat("MP_Router_Shell", (0.38, 0.395, 0.43), 0.42, spec=0.35, grain=0.1)
    face = mat("MP_Router_Front", (0.27, 0.285, 0.33), 0.32, spec=0.4)
    line = mat("MP_Router_Line", (0.045, 0.046, 0.05), 0.4)
    soft = mat("MP_Router_Line_Soft", (0.12, 0.123, 0.13), 0.4)
    for n in ("router_body", "router_stand"):
        put(R, f"AST_009_{n}", shell(G, n), shellm)
    put(R, "AST_009_router_face", shell(G, "router_face"), face)
    put(R, "AST_009_router_kickstand", moved(shell(G, "router_kickstand"), (0, -5.6, 0)), shellm)
    F = Matrix.Translation((0, -22.6, 5.0)) @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Translation((0, 1.02, 0)) @ RX90   # draw (x, height) on the recessed face
    c = 128.0

    def hoop(y, r):
        return moved(plate(circ(0, y, r + 0.17, 128), [circ(0, y, r - 0.17, 128)], 0.05, 0.01), F)
    put(R, "AST_009_router_mark_outer", hoop(c, 40), soft)
    put(R, "AST_009_router_mark_ring", hoop(c - 6, 34), soft)
    put(R, "AST_009_router_mark_inner", hoop(c + 1, 27), soft)
    put(R, "AST_009_router_mark_dot", moved(plate(circ(0, c, 3.0), [], 0.06, 0.01), F), line)
    put(R, "AST_009_router_mark_nodes", join(moved(plate(circ(0.8, c + 28, 1.7), [], 0.08, 0.01), F), moved(plate(circ(-1.5, c - 40, 1.4), [], 0.08, 0.01), F)), line, "AST_009_face_marks")
    put(R, "AST_009_router_led", moved(plate(circ(0, 13, 1.1), [], 0.1, 0.02), F), M["MP_Indicator_White"])
    put(R, "AST_009_router_mark_name", moved(text("MindPROS", 6.0), F, (0, 25, 0)), line, "AST_009_face_marks")


# ================================================================== webcam
def webcam():
    R = "AST_008_Webcam"
    G = sculta("06_Peripherals/_Proposed/AST-008_Webcam/02_Sculta/Exports/AST-008_v004.glb")
    metal = mat("MP_Webcam_Body", (0.040, 0.041, 0.044), 0.36, metal=0.9, grain=0.2, scale=3000)
    edge = mat("MP_Webcam_Edge", (0.16, 0.165, 0.175), 0.28, metal=1.0)
    gloss = mat("MP_Webcam_Face", (0.010, 0.010, 0.012), 0.16, spec=0.5)
    ringm = mat("MP_Webcam_Ring", (0.020, 0.020, 0.023), 0.34, spec=0.5)
    clip = mat("MP_Webcam_Clip", (0.016, 0.016, 0.018), 0.45, spec=0.45, grain=0.15)
    up = Vector((0, 0, 43.9))
    ribs = []
    for i in range(22):                                    # fine ribbed band
        y = -31.0 + i * 1.45
        ribs += [(31.8, y), (31.8, y + 0.75), (31.15, y + 0.95), (31.15, y + 1.3)]
    prof = [(30.3, -46.4), (30.3, -47.9), (30.7, -48.3), (31.3, -48.3), (31.8, -47.8), (31.8, -31.6)] + ribs + [(31.8, 1.2), (31.8, 47.5), (31.4, 49.6), (30.0, 51.4), (27.0, 52.0), (0, 52.2)]
    body = lathe(prof, 160)
    put(R, "AST_008_cam_shell", moved(body, up), metal)
    put(R, "AST_008_cam_lip", moved(lathe([(30.35, -47.95), (30.7, -48.38), (31.3, -48.38), (31.84, -47.8), (31.84, -47.2)], 160), up), edge, "AST_008_body")
    put(R, "AST_008_cam_face", moved(lathe([(30.3, -46.6), (19.6, -46.6)], 128), up), gloss)

    def teeth(i, r, t):                                    # scalloped ring around the lens
        return r, t + (0.75 if (i // 2) % 2 and 15.2 < r < 19.4 else 0)
    put(R, "AST_008_cam_ring_outer", moved(lathe([(19.6, -46.6), (19.2, -46.4), (15.4, -44.2), (15.0, -44.2)], 192, "Y", 20, teeth), up), ringm)
    steps = [(15.0, -44.2)]
    for i in range(5):
        r = 15.0 - i * 0.85
        steps += [(r - 0.25, -44.2 + i * 0.35), (r - 0.55, -43.8 + i * 0.35), (r - 0.85, -43.85 + i * 0.35)]
    put(R, "AST_008_cam_ring_inner", moved(lathe(steps, 128, "Y", 20), up), ringm)
    put(R, "AST_008_cam_barrel", moved(lathe([(11.0, -41.0), (10.9, -46.6), (10.5, -47.0), (9.9, -47.0), (9.5, -46.6), (9.3, -42.0)], 128), up), ringm)
    # coloured coating seen behind a clear dome
    coat = mat("MP_Webcam_Coating", (0.02, 0.02, 0.05), 0.12, coat=1.0)
    nt = coat.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc, sx, cr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.15, (0.10, 0.05, 0.22, 1), 0.9, (0.01, 0.10, 0.11, 1)
    e.new(0.5).color = (0.02, 0.05, 0.16, 1)
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["X"], cr.inputs[0])
    nt.links.new(cr.outputs[0], p.inputs["Base Color"])
    nt.links.new(cr.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.25
    dome = [(9.3 * math.sin(math.radians(t)), -42.4 - 4.0 * math.cos(math.radians(t))) for t in range(90, -1, -10)]
    put(R, "AST_008_cam_coating", moved(lathe([(r * 0.98, y + 0.5) for r, y in dome], 96), up), coat, "AST_008_optics")
    put(R, "AST_008_cam_lens_glass", moved(lathe(dome, 96), up), M["MPL_Optical_Glass"])
    put(R, "AST_008_cam_aperture", moved(lathe([(0, -46.2), (2.6, -46.05), (3.4, -45.9)], 64), up), M["MP_Aperture_Black"])
    put(R, "AST_008_cam_indicator", moved(plate(circ(-24.5, 43.9, 0.85), [], 0.2, 0.05), (0, -46.75, 0), RX90), M["MP_Indicator_White"])
    put(R, "AST_008_cam_mic", join(moved(plate(circ(0, 43.9 + 24.5, 0.6), [], 0.1, 0.02), (0, -46.68, 0), RX90),
                                   moved(plate([(x, z + 43.9 - 25.0) for x, z in ring(7.5, 1.3, 1.3, 6)], [], 0.1, 0.02), (0, -46.66, 0), RX90)), ringm, "AST_008_optics")
    vents = []
    for row in (0, 1):
        for i in range(-3, 4):                             # rear top vents follow the round body
            an = i * 6.2
            vents.append(moved(box((-0.9, 20 + row * 9.5, -0.6), (0.9, 28 + row * 9.5, 0.06), 0.2), up, Matrix.Rotation(math.radians(an), 4, "Y"), (0, 0, 31.8)))
    put(R, "AST_008_cam_vents", join(*vents), M["MP_Aperture_Black"], "AST_008_body")
    put(R, "AST_008_cam_slider", moved(box((-7, 7, -0.8), (7, 11, 0.5), 0.6, 3), up, (0, 0, 31.8)), ringm, "AST_008_body")
    for n in ("clip_top", "clip_leg", "cam_neck"):
        put(R, f"AST_008_{n}", shell(G, n), clip)
    put(R, "AST_008_clip_hinge_caps", shell(G, "clip_hinge_caps"), edge, "AST_008_clip")
    put(R, "AST_008_clip_leg_pad", shell(G, "clip_leg_pad"), M["MP_Rubber_Pad"], "AST_008_clip")


# ================================================================== monitor arm (swap the shape inside each joint; joints stay)
def arm():
    G = sculta("05_Displays/DSP-003_Monitor_Arms/02_Sculta/Exports/DSP-003_v005.glb")
    m = mat("MP_Arm_Satin_Black", (0.0030, 0.0030, 0.0036), 0.44, spec=0.22, grain=0.25, scale=1800)
    for n, (me, _) in G.items():
        ob = O["AST_011_" + n]
        me.materials.clear()
        me.materials.append(m)
        ob.data = me
        ob["mp_look"] = "phase00_items_detail.py"
    drop("AST_011_arm_government_lug", "AST_011_arm_products_lug")   # the column now carries the hinge
    put("AST_011_Monitor_Arm", "AST_011_arm_mark", moved(text("MindPROS", 11, depth=0.15), (0, -59.0, 13), RX90), GREY_INK, "AST_011_Monitor_Arm")
    # joints: two shoulders side by side, angles from display_params.json (build_displays.py); the screens do not move
    import phase00_signals as sg
    dsp = sg.dsp
    lay = dsp.DP["layouts"]["reference_layout"]["arm"]
    S = {"joints": {}}
    for side, (_, ast, _c) in dsp.DISPLAYS.items():
        S["joints"][side] = {j: O[f"AST_011_{side.capitalize()}_{j}"] for j in dsp.JOINTS}
        S[side] = {"socket_conn": O[ast.replace("-", "_") + "_SOCKET_Connectors"]}
        S["joints"][side]["J1_Swivel"].location = lay[side]["S_local"]
        for j, ob in S["joints"][side].items():
            ob.rotation_euler[dsp.JOINT_AXIS[j]] = lay[side]["joints"][j]
    bpy.context.view_layer.update()
    dsp.cable_guides(S)
    # monitor cables follow the new arms; both ends, plugs and the run behind the desk stay
    root = O["AST_011_Monitor_Arm"].matrix_world.translation
    back = (O["AST_007_Panel"].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    up = lambda z: Vector((0, 0, z))
    for cid, side, d, first in (("C04", "Products", -0.007, False), ("C08", "Products", 0.007, True), ("C05", "Government", 0.008, False), ("C09", "Government", -0.008, True)):
        ob, gd = O[f"CABLE_{cid}"], O[f"GUIDE_CableRoute_{side}"]
        g = [gd.matrix_world @ Vector(p.co[:3]) for p in gd.data.splines[0].points]
        pts = [ob.matrix_world @ Vector(p.co[:3]) for p in ob.data.splines[0].points]
        if first:
            pts.reverse()                                  # now: tray -> desk edge -> arm -> monitor
        k = max(i for i, p in enumerate(pts) if p.y - root.y > 0.056 and -0.002 < p.z - root.z < 0.008)
        end, n = pts[-1], (pts[-2] - pts[-1]).normalized()
        desk = Vector((pts[k].x, 0.425, pts[k].z))
        if side == "Products":
            out = end + n * 0.035
            way = [desk, g[3] + Vector((d, 0, -0.03)), Vector((out.x - 0.004, g[2].y, g[2].z - 0.03)), out + Vector((0, 0.05, 0)), out + Vector((0, 0.025, -0.006)), out, end]
        else:
            out = end + n * 0.02
            way = [desk, g[3] + up(d - 0.03), g[2] + up(d - 0.03), out + n * 0.02 + back * 0.07, out + n * 0.015 + back * 0.03, out, end]
        raw = [pts[k]]
        for p, q in zip([pts[k]] + way, way):
            if (q - p).length > 0.20:
                raw += sg.sag(p, q)
            raw.append(q)
        pts = pts[:k] + sg.fillet(raw, 0.025)
        if first:
            pts.reverse()
        inv, cu = ob.matrix_world.inverted(), ob.data
        cu.splines.clear()
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*(inv @ q), 1)
        print("CABLE", cid, len(pts), "min bend mm", round(sg.min_bend_radius(pts) * 1000, 1))


def mouse():
    import phase00_mouse_form as mf
    mf.install(PRJ, mat)


# ================================================================== desk mat, screen edges, cable colours and the wall light
MAT_BACK = 95.0


def setting():
    # same weave as the library mat, but black: less sheen from the room lights
    src = O["AST_013_Desk_Mat"]
    body = next(o for o in src.children_recursive if o.name == "mat_body")
    m = body.data.materials[0].copy()
    m.name = "MP_Mat_Black_Weave"
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value, p.inputs["Specular IOR Level"].default_value, p.inputs["Roughness"].default_value = (0.0014, 0.0014, 0.0016, 1), 0.02, 0.95
    p.inputs["Sheen Weight"].default_value = 0.022
    body.data.materials[0] = m
    # deeper mat (322 -> 417 mm) with rounder corners: the front edge stays where it is
    f = lambda i, z: ([(x, y + MAT_BACK / 2) for x, y in ring(429.6 - i, 160.8 + MAT_BACK / 2 - i, 34 - i, 12)], z)
    put("AST_013_Desk_Mat", "mat_body", loft([f(0.5, 0), f(0, 0.5), f(0, 2.4), f(0.6, 3.0)], cap0=True), m)
    c = lambda i, z: ([(x, y + MAT_BACK / 2) for x, y in ring(427.4 - i, 158.6 + MAT_BACK / 2 - i, 31.8 - i, 12)], z)
    st = next(o for o in src.children_recursive if o.name == "mat_stitch")
    put("AST_013_Desk_Mat", "mat_stitch", loft([c(-1.0, 2.6), c(-0.6, 3.3), c(0, 3.6), c(0.6, 3.3), c(1.0, 2.6)], cap1=False), st.data.materials[0])
    top = O["desk_top"]
    m = top.data.materials[0].copy()
    m.name = "MP_Desk_Graphite_Deep"
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0.33
    top.data.materials[0] = m
    O["LGT_Wall_Glow_Blue"].data.energy = 27
    # thin bright line around both screens
    O["AST_005_dsp_housing_edge"].data.materials[0] = mat("MP_Display_Edge_Light", (0.58, 0.59, 0.61), 0.34, metal=0.35, spec=0.6)
    # Codex cable is black in the reference
    O["CABLE_C01"].data.materials[0] = O["CABLE_C04"].data.materials[0]
    for e in "AB":
        O[f"CABLE_C01_{e}_Plug"].data.materials[0] = O[f"CABLE_C04_{e}_Plug"].data.materials[0]
    # the lamp hidden behind the desk lights the wall, not the arm and cables standing right in front of it
    c = bpy.data.collections.new("LINK_Wall_Glow_Excludes_Arm")
    for o in [*O["AST_011_Monitor_Arm"].children_recursive, *O["AST_016_Cables"].children_recursive]:
        if o.type in ("MESH", "CURVE"):
            c.objects.link(o)
    for x in c.collection_objects:
        x.light_linking.link_state = "EXCLUDE"
    O["LGT_Wall_Glow_Blue"].light_linking.receiver_collection = c


# ================================================================== positions after the master reference (v037)
def follow(cid, end, T, near=0.03, far=0.22):
    """Plug, port marker and cable end move with their device; the run behind the desk stays."""
    ob = O[f"CABLE_{cid}"]
    for n in (f"CABLE_{cid}_{end}", f"CABLE_{cid}_{end}_Plug"):
        O[n].matrix_world = T @ O[n].matrix_world
    pts = list(ob.data.splines[0].points)
    if end == "B":
        pts.reverse()
    mw, inv = ob.matrix_world.copy(), ob.matrix_world.inverted()
    P = [mw @ Vector(p.co[:3]) for p in pts]
    d = 0.0
    for k, p in enumerate(P):
        d += (p - P[k - 1]).length if k else 0.0
        w = 1 - min(1, max(0, (d - near) / (far - near)))
        w = w * w * (3 - 2 * w)
        if w:
            pts[k].co = (*(inv @ p.lerp(T @ p, w)), 1)


def align():
    def move(root, T, ends):
        R = O[root]
        R.matrix_world = T @ R.matrix_world
        bpy.context.view_layer.update()
        for cid, e in ends:
            follow(cid, e, T)
    # Spark: real size kept, 60 mm nearer to the camera on the same line of sight
    move("AST_004_DGX_Spark", Matrix.Translation((-0.015, -0.060, 0)), (("C01", "B"), ("C02", "A"), ("C07", "A")))
    # router: turned towards the camera, as in the reference
    c = O["AST_009_Router"].matrix_world.translation.copy()
    move("AST_009_Router", Matrix.Translation(c) @ rz(18) @ Matrix.Translation(-c), (("C02", "B"), ("C03", "B")))
    # keyboard: typing angle 2 -> 5 degrees, turned about the front bottom edge; feet and case bottom stay on the mat
    R = O["AST_006_Keyboard"].matrix_world.copy()
    edge = R @ Vector((0, -0.0685, 0.0012))
    T = Matrix.Translation(edge) @ Matrix.Rotation(math.radians(3), 4, "X") @ Matrix.Translation(-edge)
    case = O["AST_006_kb_case"]
    loc = case.matrix_world.inverted() @ T @ case.matrix_world
    for v in case.data.vertices:
        if (R.inverted() @ case.matrix_world @ v.co).z > 0.002:
            v.co = loc @ v.co
    for g in O["AST_006_Keyboard"].children:
        for o in g.children if g.name.startswith("AST_006_") else ():
            if o.name not in ("AST_006_kb_case", "AST_006_kb_feet"):
                o.matrix_world = T @ o.matrix_world
    # the Codex cable lies on top of the deeper mat
    ob = O["CABLE_C01"]
    edge_y = -0.4243 + 0.3216 + MAT_BACK * 0.001
    for p in ob.data.splines[0].points:
        q = ob.matrix_world @ Vector(p.co[:3])
        k = min(1, max(0, (edge_y + 0.045 - q.y) / 0.04))
        if q.y < edge_y + 0.045 and q.z < 0.7562:
            q.z += (0.7562 - q.z) * k * k * (3 - 2 * k)
            p.co = (*(ob.matrix_world.inverted() @ q), 1)


# ================================================================== wall sign colours and the light on the front of the desk
def sign():
    def tune(name, **kw):
        i = next(n for n in M[name].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
        for k, v in kw.items():
            i[k.replace("_", " ")].default_value = v
    tune("MP_Sign_Blue", Base_Color=(0.0, 0.10, 0.34, 1), Emission_Color=(0.0, 0.24, 0.70, 1), Emission_Strength=0.68, Specular_IOR_Level=0.2)
    tune("MP_Sign_Edge_Glow", Emission_Color=(0.45, 0.75, 1.0, 1), Emission_Strength=2.1)
    tune("MP_Sign_White_Acrylic", Emission_Strength=2.2)
    tune("MP_Sign_Silver", Emission_Strength=0.42)
    # the light strip sits behind the letters (7 mm, was 21 mm): a thin line instead of a wide white band; outlines unchanged
    back = lambda o: max((o.matrix_world @ Vector(c)).y for c in o.bound_box)
    for o in O["AST_014_Wall_Sign"].children_recursive:
        if o.name.endswith("_EdgeGlow"):
            y = back(o)
            o.data.extrude = 0.0035 - o.data.bevel_depth
            bpy.context.view_layer.update()
            mw = o.matrix_world.copy()
            mw.translation.y += y - back(o)
            o.matrix_world = mw


def desk_light():
    i = next(n for n in O["desk_top"].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    i["Base Color"].default_value, i["Specular IOR Level"].default_value = (0.0032, 0.0032, 0.0037, 1), 0.27
    # the front edge of the top is a separate, matt black edge band
    top = O["desk_top"]
    top.data.materials.append(mat("MP_Desk_Edge_Black", (0.0020, 0.0020, 0.0022), 0.6, spec=0.10))
    for p in top.data.polygons:
        if p.normal.y < -0.8:
            p.material_index = 1
    O["LGT_Slat_Graze_L"].data.energy = 18
    L = bpy.data.lights.new("LGT_Desk_Front_Strip", "AREA")
    L.shape, L.size, L.size_y, L.energy, L.color, L.specular_factor = "RECTANGLE", 1.4, 0.10, 8.5, (1.0, 0.985, 0.97), 0.4
    ob = O.new(L.name, L)
    O["LGT_Fill_Right"].users_collection[0].objects.link(ob)
    ob.location, ob.visible_camera = (-0.42, -0.44, 1.0), False
    c = bpy.data.collections.new("LINK_Desk_Top_Only")
    c.objects.link(O["desk_top"])
    ob.light_linking.receiver_collection = c


def test_camera():
    """Extra view 50 mm higher, fitted to 16 measured points of the master reference. CAM_MASTER stays the scene camera."""
    src = O["CAM_MASTER"]
    ob = O.new("CAM_PHASE00_REFERENCE_TEST", src.data.copy())
    ob.data.name = ob.name
    src.users_collection[0].objects.link(ob)
    ob.location, ob.rotation_euler = (0.00125, -1.24446, 1.0843), (math.radians(90.9455), 0, 0)
    ob.data.lens, ob.data.shift_x, ob.data.shift_y = 20.1409, 0.0, 0.00857


DESK_KEY = (31.0, 84)                                      # power W, spread deg


def deep_tone():
    """v038, run on v037 with --items deep_tone (not in the default list): darker desk near the PC with soft blue pools, cooler wall."""
    top = O["desk_top"]
    c = bpy.data.collections.new("LINK_Fill_Right_Excludes_Desk")
    c.objects.link(top)
    for x in c.collection_objects:
        x.light_linking.link_state = "EXCLUDE"
    O["LGT_Fill_Right"].light_linking.receiver_collection = c
    mat("MP_Desk_Edge_Black", (0.010, 0.010, 0.010), 0.55, spec=0.25)
    # the desk gets its own key light, aimed at its left side; every other object keeps LGT_Key_Soft
    key = O["LGT_Key_Soft"]
    kc = key.light_linking.receiver_collection
    kc.objects.link(top)
    next(x for x, o in zip(kc.collection_objects, kc.objects) if o == top).light_linking.link_state = "EXCLUDE"
    dk = O.new("LGT_Desk_Key_Left", key.data.copy())
    dk.data.name, dk.data.energy, dk.data.spread = dk.name, DESK_KEY[0], math.radians(DESK_KEY[1])
    key.users_collection[0].objects.link(dk)
    dk.location = (-1.0, -1.35, 2.15)
    dk.rotation_euler = (Vector((-0.75, -0.15, 0.75)) - dk.location).to_track_quat("-Z", "Y").to_euler()
    dk.visible_camera = False
    dk.light_linking.receiver_collection = bpy.data.collections["LINK_Desk_Top_Only"]
    O["LGT_Slat_Graze_L"].data.energy = 13
    O["LGT_Wall_Soft"].data.color = (0.93, 0.945, 1.0)
    O["LGT_Desk_Front_Strip"].data.energy = 7.2
    for n, x, y, power in (("LGT_Desk_PC_Pool_L", 0.545, -0.235, 0.034), ("LGT_Desk_PC_Pool_R", 0.655, -0.275, 0.052)):   # light of the PC on the desk
        L = bpy.data.lights.new(n, "AREA")
        L.shape, L.size, L.size_y, L.energy, L.color = "ELLIPSE", 0.09, 0.05, power, (0.10, 0.36, 1.0)
        ob = O.new(n, L)
        O["LGT_Fill_Right"].users_collection[0].objects.link(ob)
        ob.location, ob.visible_camera = (x, y, 0.835), False
        ob.light_linking.receiver_collection = bpy.data.collections["LINK_Desk_Top_Only"]


for it in a.items.split(","):
    globals()[it]()
    bpy.context.view_layer.update()
    print("BUILT", it)
for me in [m for m in bpy.data.meshes if m.users == 0]:
    bpy.data.meshes.remove(me)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.out).resolve()), relative_remap=True)
print("SAVED", a.out)
