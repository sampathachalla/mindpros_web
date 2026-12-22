"""PER-002 mouse v007: sculpted right-hand mouse after 08_mouse.png (used by phase00_items_detail.py).

The outline is measured from the alpha channel of the reference (41 rows); length 124.9 mm is the product size. Heights are an
estimate from the shading (the reference is a top view only). The parts are written to PER-002_v007.glb and imported again through
phase00_signals.replace_asset, so the project's "rebuild from saved source" step works on this shape too.
Asset space in mm: x right, +y front, z up. No brand mark: the MindPROS name only.
"""
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

VERSION = "v007"
L = 124.9
# fraction of the length: left edge, right edge (from the image)
ROWS = [(.2814, .2952), (.2262, .4465), (.2095, .5352), (.2026, .5934), (.2006, .6171), (.1996, .6289), (.1991, .6343), (.1986, .6378), (.1981, .6402), (.1976, .6417), (.1976, .6437),
        (.1976, .6451), (.1937, .6461), (.1661, .6471), (.1607, .6481), (.1365, .6486), (.0823, .6486), (.0513, .6496), (.0365, .653), (.0301, .6565), (.0251, .6599), (.0207, .6624),
        (.0168, .6654), (.0128, .6678), (.0094, .6698), (.0059, .6713), (.0034, .6723), (.001, .6727), (0, .6723), (.001, .6713), (.0049, .6688), (.0148, .6654), (.0315, .6594),
        (.0577, .652), (.0897, .6422), (.1272, .6284), (.1666, .6111), (.206, .5885), (.2494, .5589), (.3011, .517), (.4105, .4155)]
KX = 42.1


def P(px, py):
    """Pixel of the 1500 px reference -> mm."""
    return ((px - 756.5) * L / 1487, (751.5 - py) * L / 1487)


def sst(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def itp(t, table):
    """Smooth (cubic) table lookup."""
    xs, ys = zip(*table)
    if t <= xs[0]:
        return ys[0]
    if t >= xs[-1]:
        return ys[-1]
    i = max(j for j in range(len(xs)) if xs[j] <= t)
    m = [0.0] * len(xs)
    for j in range(1, len(xs) - 1):
        d0, d1 = (ys[j] - ys[j - 1]) / (xs[j] - xs[j - 1]), (ys[j + 1] - ys[j]) / (xs[j + 1] - xs[j])
        m[j] = 0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
    m[0], m[-1] = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    h, u = xs[i + 1] - xs[i], (t - xs[i]) / (xs[i + 1] - xs[i])
    return (2 * u**3 - 3 * u**2 + 1) * ys[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (-2 * u**3 + 3 * u**2) * ys[i + 1] + (u**3 - u**2) * h * m[i + 1]


HEIGHT = [(0, 15), (.03, 20), (.1, 27), (.2, 35), (.3, 41.5), (.4, 46.5), (.5, 50), (.58, 51), (.68, 49.5), (.78, 44), (.87, 34), (.94, 22), (.98, 12), (1, 4)]
RIDGE = [(.3, -17.4), (.6, -17.2), (.68, -15.5), (.76, -11), (.86, -2), (.94, 5), (1, 9.5)]


def section(t):
    n = len(ROWS) - 1
    xl = itp(t, [(i / n, r[0]) for i, r in enumerate(ROWS)]) * L - KX
    xr = itp(t, [(i / n, r[1]) for i, r in enumerate(ROWS)]) * L - KX
    H = itp(t, HEIGHT)
    k, q = sst(.30, .385, t), sst(.52, .88, t)
    rx = xl if t < .3 else itp(t, RIDGE)
    rx = min(max(rx, xl), xr - 2)
    w = xr - rx
    zt = min(15 - 3 * sst(.6, 1, t), .5 * H)
    A = [(xl + min(1.6, w * .1), 1.5), (xl, .25 * H), (xl - .1, .45 * H), (xl, .62 * H), (xl + .02 * w, .78 * H), (xl + .06 * w, .92 * H)]
    d = rx - xl
    e, er = 3.6 * sst(.66, .78, t) * min(1, w / 30), 1.9 * sst(.72, .9, t) * min(1, w / 30)     # the foot rim stands out at the rear
    B = [(xl + 1.4 * (1 - e / 3.6), 1.5), (xl, .34 * zt), (xl + 1.8 + e, .80 * zt), (xl + .45 * d, lerp(zt + .8, zt + .42 * (H - zt), q)), (rx - lerp(2.6, .16 * d, q), lerp(zt + .34 * (H - zt), zt + .82 * (H - zt), q)),
         (rx + .3, lerp(.90, .955, q) * H)]
    left = [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(A, B)]
    right = [(rx + .20 * w, H), (rx + .42 * w, .985 * H), (rx + .64 * w, .915 * H), (rx + .83 * w, .78 * H), (rx + .955 * w - er, .57 * H), (xr - er, .33 * H), (xr - min(1.8, w * .1) * (1 - er / 1.9), 1.5)]
    return left + right


def spline(pts, m):
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    n = len(pts) - 1
    for i in range(m):
        u = n * i / (m - 1)
        j = min(int(u), n - 1)
        f = u - j
        a, b, c, d = p[j], p[j + 1], p[j + 2], p[j + 3]
        out.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f**3))
    return out


def body_mesh(NS=270, NC=310):
    G = np.zeros((NS, NC, 3))
    for i in range(NS):
        t = .004 + .992 * (.5 - .5 * math.cos(math.pi * i / (NS - 1))) * .55 + .992 * (i / (NS - 1)) * .45
        for j, v in enumerate(spline(section(t), NC)):
            G[i, j] = v.x, L / 2 - t * L, max(1.5, v.y)
    for _ in range(3):                                     # even out the stations, ends and base stay
        G[2:-2, 1:-1] = .5 * G[2:-2, 1:-1] + .25 * (G[1:-3, 1:-1] + G[3:-1, 1:-1])
    # shallow curved steps on the thumb side and the rear, as in the reference
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = np.cross(dv, du)
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    if N[NS // 2, NC // 2, 2] < 0:
        N = -N
    for i in range(NS):
        for j in range(NC):
            x, y, z = G[i, j]
            px, py = x * 1487 / L + 756.5, 751.5 - y * 1487 / L
            ph = (px - 430) / (py - 150) * 13
            t = .5 - y / L
            mask = sst(.38, .47, t) * (1 - sst(.93, .985, t)) * sst(8, 15, z) * (1 - sst(5.0, 7.5, ph)) * (1 - sst(-19, -15, x) * (1 - sst(.68, .78, t)))
            f = ph % 1
            G[i, j] += N[i, j] * mask * .46 * (f if f < .80 else .80 * (1 - f) / .20)
    bm = bmesh.new()
    vs = [[bm.verts.new(G[i, j]) for j in range(NC)] for i in range(NS)]
    for i in range(NS - 1):
        for j in range(NC - 1):
            f = bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
            f.material_index = 1 if (j < NC * .095 or j > NC * .955) and i > NS * .66 else 0
        bm.faces.new((vs[i][NC - 1], vs[i][0], vs[i + 1][0], vs[i + 1][NC - 1]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("mouse_body")
    for k in "GR":                                         # slots, so the boolean cuts keep the rim faces
        me.materials.append(bpy.data.materials.get("tmp_" + k) or bpy.data.materials.new("tmp_" + k))
    bm.to_mesh(me)
    bm.free()
    return me


def fillet(pts, r, n=6):
    out = []
    for i, p in enumerate(pts):
        p, a, b = Vector(p), Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)])
        da, db = (a - p), (b - p)
        q = min(r, da.length * .45, db.length * .45)
        s, e = p + da.normalized() * q, p + db.normalized() * q
        out += [tuple((1 - u) ** 2 * s + 2 * u * (1 - u) * p + u * u * e) for u in (k / n for k in range(n + 1))]
    return out


def grow(pts, d):
    """Offset a closed polygon outward by d."""
    area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    s = 1 if area > 0 else -1
    out = []
    for i, p in enumerate(pts):
        a, p, b = Vector(pts[i - 1]), Vector(p), Vector(pts[(i + 1) % len(pts)])
        d0, d1 = (p - a).normalized(), (b - p).normalized()
        n = (Vector((d0.y, -d0.x)) + Vector((d1.y, -d1.x))).normalized()
        c = max(.5, n.dot(Vector((d0.y, -d0.x))))
        out.append(tuple(p + n * d * s / c))
    return out


def prism(pts, z0, z1):
    bm = bmesh.new()
    a, b = [bm.verts.new((*p, z0)) for p in pts], [bm.verts.new((*p, z1)) for p in pts]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("cut")
    bm.to_mesh(me)
    bm.free()
    return me


def boolean(me, cuts, op):
    O, sc = bpy.data.objects, bpy.context.scene.collection
    base = O.new("tmp_base", me)
    sc.objects.link(base)
    tools = []
    for c in cuts:
        t = O.new("tmp_cut", c)
        sc.objects.link(t)
        tools.append(t)
        m = base.modifiers.new("b", "BOOLEAN")
        m.operation, m.solver, m.object = op, "EXACT", t
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(base.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for o in (base, *tools):
        O.remove(o)
    return out


def soft(me, deg=38):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def gear(r, width, teeth, axis, depth=.45, step=6):
    """Ribbed wheel half with rounded edges, centred on the origin."""
    n = teeth * step
    bm = bmesh.new()
    rows = []
    for rr, t in ((r * .55, -width / 2), (r - 1.0, -width / 2), (r, -width / 2 + .5), (r, width / 2 - .5), (r - 1.0, width / 2), (r * .55, width / 2)):
        row = []
        for i in range(n):
            q = rr - (depth * (1 - math.cos(math.tau * i / step)) / 2 if rr > r - 1.1 else 0)
            c, s = q * math.cos(math.tau * i / n), q * math.sin(math.tau * i / n)
            row.append(bm.verts.new((t, c, s) if axis == "X" else (c, t, s)))
        rows.append(row)
    rows.append(rows[0])
    for A, B in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("gear")
    bm.to_mesh(me)
    bm.free()
    return me


def merge(*items):
    bm = bmesh.new()
    for me, off in items:
        me.transform(Matrix.Translation(off))
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new("merged")
    bm.to_mesh(out)
    bm.free()
    return out


def rbox(sx, sy, sz, r=.5):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, .45 * min(sx, sy, sz)), segments=3, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new("rbox")
    bm.to_mesh(me)
    bm.free()
    return me


def build():
    body = body_mesh()
    bm = bmesh.new()
    bm.from_mesh(body)
    tree = BVHTree.FromBMesh(bm)
    bm.free()

    def top(x, y):
        h = tree.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))[0]
        return h.z if h else 0

    def side(y, z):
        return tree.ray_cast(Vector((-80, y, z)), Vector((1, 0, 0)))[0].x
    lp = fillet([P(470, -60), P(868, -60), P(868, 166), P(791, 166), P(791, 540), P(470, 618)], 1.1)
    rp = fillet([P(874, -60), P(1300, -60), P(1161, 120), P(1174, 640), P(952, 570), P(952, 166), P(874, 166)], 1.1)
    gap = .28
    cx, cy = P(872, 318)
    wz = top(cx - 5.5, cy) + 2.6 - 12
    slot = fillet([P(822, 200), P(921, 200), P(921, 428), P(822, 428)], 1.2)
    mode = fillet([P(838, 541), P(905, 541), P(905, 643), P(838, 643)], 1.0)
    ty0, ty1 = P(0, 832)[1], P(0, 620)[1]
    tc = Vector((-18.3, (ty0 + ty1) / 2, 35.0))
    n = 48
    pocket = bpy.data.meshes.new("pocket")
    b2 = bmesh.new()
    bmesh.ops.create_cone(b2, cap_ends=True, segments=n, radius1=6.7, radius2=6.7, depth=ty1 - ty0 + 1.6)
    b2.to_mesh(pocket)
    b2.free()
    pocket.transform(Matrix.Translation(tc) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    LOW = 13.0
    copy = lambda: body.copy()
    shell = boolean(copy(), [prism(grow(lp, gap), LOW, 80), prism(grow(rp, gap), LOW, 80), prism(slot, wz - 13.2, 80), prism(grow(mode, gap), 30, 80), pocket], "DIFFERENCE")
    slot2 = lambda: prism(slot, wz - 13.2, 80)
    left = boolean(boolean(copy(), [prism(grow(lp, -gap), LOW + .5, 80)], "INTERSECT"), [slot2(), pocket.copy()], "DIFFERENCE")
    right = boolean(boolean(copy(), [prism(grow(rp, -gap), LOW + .5, 80)], "INTERSECT"), [slot2()], "DIFFERENCE")
    knob = boolean(copy(), [prism(grow(mode, -gap), 30.5, 80)], "INTERSECT")
    wheel = merge((gear(12, 3.3, 52, "X"), (-2.15, 0, 0)), (gear(12, 3.3, 52, "X"), (2.15, 0, 0)), (gear(11.2, 1.2, 40, "X", 0), (0, 0, 0)))
    wheel.transform(Matrix.Translation((cx, cy, wz)))
    hl = (ty1 - ty0) / 2
    thumb = merge((gear(5.7, hl - .7, 30, "Y", .4), (0, hl / 2 + .35, 0)), (gear(5.7, hl - .7, 30, "Y", .4), (0, -hl / 2 - .35, 0)), (gear(5.3, 1.6, 30, "Y", 0), (0, 0, 0)))
    thumb.transform(Matrix.Translation(tc))
    sb = []
    for y in (P(0, 690)[1], P(0, 840)[1]):
        z = 23.5
        sb.append((rbox(2.2, 11.0, 4.2, .9), (side(y, z) + .35, y, z)))
    sides = merge(*sb)
    n = len(ROWS) - 1
    lx = [(r[0] * L - KX, L / 2 - i / n * L) for i, r in enumerate(ROWS)]
    rx = [(r[1] * L - KX, L / 2 - i / n * L) for i, r in enumerate(ROWS)]
    sole = prism(grow((rx[1:-1] + lx[1:-1][::-1])[::1], -2.6), 0, 1.9)
    gx, gy = P(335, 885)
    bar = merge((rbox(1.3, 5.6, .9, .4), (gx, gy, top(gx, gy) + .05)))
    led = merge((rbox(.5, 3.0, .5, .1), (P(557, 0)[0], P(0, 900)[1], top(*P(557, 900)) + .02)))
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.extrude = "MindPROS", 2.6, "LEFT", .02
    ob = bpy.data.objects.new("tmp", cu)
    mark = bpy.data.meshes.new_from_object(ob)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    mark.transform(Matrix.Translation((*P(582, 545), 0)) @ Matrix.Rotation(math.radians(8), 4, "Z"))
    for v in mark.vertices:
        v.co.z += top(v.co.x, v.co.y) + .05
    for me in (body,):
        bpy.data.meshes.remove(me)
    return {"shell": {"mouse_shell": (shell, "GR"), "mouse_sole": (sole, "S"), "mouse_thumb_bar": (bar, "G"), "mouse_led": (led, "E")},
            "buttons": {"mouse_button_left": (left, "G"), "mouse_button_right": (right, "G"), "mouse_side_buttons": (sides, "S"), "mouse_mode_button": (knob, "G"), "mouse_mark": (mark, "I")},
            "wheels": {"mouse_wheel": (wheel, "W"), "mouse_thumb_wheel": (thumb, "W")}}


def install(PRJ, mat):
    import phase00_devices as dev
    import phase00_signals as sig
    mats = {"G": mat("MP_Mouse_Shell", (0.0095, 0.0100, 0.0114), 0.54, spec=0.24, grain=0.3, scale=2600), "R": mat("MP_Mouse_Rim", (0.060, 0.062, 0.067), 0.36, metal=0.8),
            "S": mat("MP_Mouse_Base", (0.012, 0.012, 0.013), 0.6), "W": mat("MP_Mouse_Wheel_Metal", (0.80, 0.81, 0.83), 0.28, metal=1.0),
            "I": mat("MP_Mouse_Print", (0.20, 0.205, 0.215), 0.5), "E": mat("MP_Mouse_Led", (0.02, 0.35, 0.05), 0.4, emit=(0.02, 0.8, 0.08), power=0.6)}
    path = Path(PRJ) / f"03_Asset_Library/06_Peripherals/PER-002_Mouse/02_Sculta/Exports/PER-002_{VERSION}.glb"
    O, sc = bpy.data.objects, bpy.context.scene.collection
    made = []
    for grp, parts in build().items():
        e = O.new(grp, None)
        sc.objects.link(e)
        made.append(e)
        for n, (me, keys) in parts.items():
            idx = [min(p.material_index, len(keys) - 1) for p in me.polygons]
            me.materials.clear()
            for k in keys:
                me.materials.append(mats[k])
            me.polygons.foreach_set("material_index", idx)
            me.transform(Matrix.Scale(.001, 4))
            soft(me)
            ob = O.new(n, me)
            sc.objects.link(ob)
            ob.parent = e
            made.append(ob)
            print("MOUSE", n, len(me.polygons), [round(v * 1000, 1) for v in ob.dimensions])
    for k in "GR":
        bpy.data.materials.remove(bpy.data.materials["tmp_" + k])
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=False, export_animations=False)
    for o in made:
        O.remove(o, do_unlink=True)
    parts, n = sig.replace_asset("AST_010_Mouse", "PER-002", VERSION, "AST_010")
    dev.finish_mouse(parts)
    print("MOUSE replaced", n, "parts by", len(parts))
