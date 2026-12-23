"""PER-002 mouse v009: body rebuilt after REF-P00-01 (angled) and REF-P00-02 (side); the top outline stays from 08_mouse.png (v008).

New: heights and undercut read from the side picture, buttons as thin plates over a satin side panel, recessed satin pocket with the
thumb wheel, one clean concave thumb rest, wide satin strip along the lifted rear edge, softer grooves, graphite rubber.
The satin areas are stored in the UV map "Zones" (u: rear strip, v: side panel; above 0.5 = inside), so the edges stay sharp in any export.

v010 (desk v043): darker rubber and satin, deeper grooves, lower scroll wheel, shorter sole. v009 was desk v042.

blender -b <in.blend> --factory-startup --python-exit-code 3 -P phase00_mouse_v009.py -- --out <out.blend>
Existing files are never overwritten. Asset space in mm: x right, +y front, z up.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase00_mouse_form as mf  # noqa: E402
from phase00_mouse_form import L, KX, ROWS, P, boolean, fillet, gear, grow, itp, merge, prism, rbox, soft, spline, sst  # noqa: E402

VERSION = "v010"
PRJ = Path(__file__).resolve().parents[3]
PX = 940 / L                                               # pixels per mm in the 1152 px side picture


def S(px, py):
    """Pixel of the side picture -> (y, z) in mm, on the plane of the thumb wheel."""
    return L / 2 - (px - 105) / PX, (618 - py) / PX


# ---- side view, t = 0 front ... 1 rear
HEIGHT = [(0, 15.6), (.025, 19), (.10, 28.7), (.21, 37.0), (.31, 42.0), (.41, 46.6), (.5, 49.8), (.6, 51.1), (.68, 50.0), (.75, 46.9), (.8, 43.2), (.85, 38.4), (.9, 32.8), (.95, 26.8), (.98, 22.6), (1, 19.6)]
LIFT = [(0, 13.0), (.03, 10.5), (.07, 6.0), (.12, 1.8), (.16, 1.0), (.74, 1.0), (.79, 1.8), (.85, 4.6), (.92, 9.2), (.97, 13.2), (1, 16.6)]      # underside
RIM = [(.735, .9), (.78, 4.2), (.82, 7.4), (.86, 10.4), (.91, 14.2), (.96, 18.6), (1, 19.3)]                                                     # upper edge of the lip at the rear
STRIP = [(.735, .9), (.78, 4.8), (.82, 8.4), (.86, 12.0), (.91, 16.4), (.95, 20.4), (.975, 23.0), (1, 25.0)]                                             # upper edge of the satin strip
RIDGE = [(.3, -17.0), (.6, -17.0), (.68, -15.6), (.76, -11.5), (.86, -3), (.94, 4.5), (1, 9.5)]
CURVE = [(.3, 4.2), (.46, 3.7), (.58, 2.9), (.68, 2.3), (.78, 1.8), (.88, 1.4), (1, 1.15)]                                                      # how hollow the thumb side is
SPLIT = [S(104, 519), S(300, 446), S(420, 392), S(500, 342)]                                                                                     # lower edge of the left button
INSET = [(0, 4.6), (.12, 3.4), (.25, 2.5), (.36, 2.0), (.47, 1.6), (.58, 1.1), (.68, .6), (.78, .3), (.88, 1.0), (.95, 2.6), (1, 5.4)]
F = (0, .05, .13, .26, .46, .72, .93)


def split_z(y):
    pts = sorted(SPLIT)
    if y <= pts[0][0]:
        return pts[0][1]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if y <= b:
            return za + (zb - za) * (y - a) / (b - a)
    return pts[-1][1]


def rim_z(t):
    return itp(t, RIM) if t > .735 else -5.0


def section(t):
    n = len(ROWS) - 1
    xl = itp(t, [(i / n, r[0]) for i, r in enumerate(ROWS)]) * L - KX
    xr = itp(t, [(i / n, r[1]) for i, r in enumerate(ROWS)]) * L - KX
    H, zb = itp(t, HEIGHT), itp(t, LIFT)
    w = xr - xl
    rx = min(max(itp(t, RIDGE) if t > .3 else xl + .07 * w, xl + .03 * w), xr - .25 * w)
    k = sst(.315, .372, t)
    ze = max(4.6, rim_z(t) + .4)
    ze = min(ze, H - .8)
    d, p, top = rx - xl, itp(t, CURVE), zb + (H - zb) * (.915 + .05 * sst(.6, .9, t))
    s = min(1, w / 40)
    body = [(xl + 4.4 * s, zb), (xl + 1.5 * s, zb + .30 * (ze - zb)), (xl + .15 * s, zb + .72 * (ze - zb))]
    body += [(rx - d * f, ze + (top - ze) * (1 - f) ** p) for f in F[::-1]]
    front = []
    for u in (0, .12, .25, .36, .47, .57, .67, .77, .87, .95):
        front.append(((max(xl, -17.2) if t > .28 else xl) + itp(u, INSET) * s, zb + u * (H - zb)))
    left = [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for a, b in zip(front, body)]
    q = xr - rx
    g = lambda u: zb + u * (H - zb)
    right = [(rx + .10 * q, g(.985)), (rx + .26 * q, H), (rx + .46 * q, g(.985)), (rx + .66 * q, g(.915)), (rx + .84 * q, g(.77)), (rx + .955 * q, g(.55)), (xr, g(.31)), (xr - .9 * s, g(.12)), (xr - 4.0 * s, zb)]
    return left + right


def inside(poly):
    """Signed distance to a closed polygon in mm, positive inside."""
    A = np.array(poly)
    B = np.roll(A, -1, axis=0)

    def f(x, y):
        pa, ba = np.array((x, y)) - A, B - A
        h = np.clip((pa * ba).sum(1) / (ba * ba).sum(1), 0, 1)
        dist = np.sqrt(((pa - ba * h[:, None]) ** 2).sum(1)).min()
        c = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < (B[:, 0] - A[:, 0]) * (y - A[:, 1]) / (B[:, 1] - A[:, 1] + 1e-12) + A[:, 0])
        return dist if c.sum() % 2 else -dist
    return f


POCKET = fillet([S(486, 352), S(640, 296), S(722, 288), S(746, 322), S(722, 352), S(640, 378), S(505, 412)], 5.0, 8)
PANEL = fillet([S(60, 480), S(486, 330), S(560, 330), S(560, 396), S(505, 412), S(440, 430), S(402, 452), S(393, 480), S(402, 520), S(440, 590), S(452, 640), S(60, 640)], 3.5, 8)
in_pocket, in_panel = inside(POCKET), inside(PANEL)


def body_mesh(NS=300, NC=330):
    G = np.zeros((NS, NC, 3))
    T = np.zeros(NS)
    for i in range(NS):
        t = .003 + .994 * ((.5 - .5 * math.cos(math.pi * i / (NS - 1))) * .55 + (i / (NS - 1)) * .45)
        T[i] = t
        pts = spline(section(t), 900)                      # even spacing along the outline, so every row runs smoothly
        c = np.array([(v.x, v.y) for v in pts])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        u = np.linspace(0, run[-1], NC)
        G[i, :, 0], G[i, :, 1], G[i, :, 2] = np.interp(u, run, c[:, 0]), L / 2 - t * L, np.interp(u, run, c[:, 1])
    for _ in range(6):
        G[2:-2, 1:-1] = .5 * G[2:-2, 1:-1] + .25 * (G[1:-3, 1:-1] + G[3:-1, 1:-1])
        G[2:-2, 1:-1] = .5 * G[2:-2, 1:-1] + .25 * (G[2:-2, :-2] + G[2:-2, 2:])
    a = int(np.searchsorted(T, .80))
    for _ in range(40):                                    # calm the lifted rear end
        G[a:-2, 1:-1] = .5 * G[a:-2, 1:-1] + .25 * (G[a - 1:-3, 1:-1] + G[a + 1:-1, 1:-1])
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = np.cross(dv, du)
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    if N[NS // 2, NC // 2, 2] < 0:
        N = -N
    Z = np.zeros((NS, NC, 2))
    G0 = G.copy()
    for i in range(NS):
        t = T[i]
        rim = itp(t, STRIP) if t > .735 else -5.0
        for j in range(NC):
            x, y, z = G0[i, j]
            left = x < itp(max(t, .3), RIDGE) + 3.0 and N[i, j, 0] < .35
            pk = in_pocket(y, z) if left and .38 < t < .72 else -9
            pn = in_panel(y, z) if t < .44 and (left or x < -4) else -9
            Z[i, j] = z and (rim - z) * .85, max(pn, pk)
            # shallow steps on the thumb side and the rear, fading towards the top
            px, py = x * 1487 / L + 756.5, 751.5 - y * 1487 / L
            ph = (px - 430) / (py - 150) * 13
            m = sst(.40, .50, t) * sst(.3, 2.5, z - max(rim, 2)) * (1 - sst(8.0, 11.5, ph)) * (1 - sst(.50, .90, (z - 5) / max(8, itp(t, HEIGHT) - 5)) * (1 - .35 * sst(.75, .9, t)))
            m *= 1 - sst(-7, -1.5, max(pn, in_pocket(y, z) if left and .3 < t < .8 else -9))
            f = ph % 1
            step = f / .80 if f < .80 else 1 - sst(.80, 1, f)
            G[i, j] = G0[i, j] + N[i, j] * (m * .62 * step - 1.2 * sst(-.7, 1.0, pk) - .12 * sst(.6, .25, abs(rim - z)) * (t > .75))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("Zones")
    vs = [[bm.verts.new(G[i, j]) for j in range(NC)] for i in range(NS)]
    zone = {}
    for i in range(NS):
        for j in range(NC):
            zone[vs[i][j]] = (.5 + max(-20, min(20, Z[i, j, 0])) / 40, .5 + max(-20, min(20, Z[i, j, 1])) / 40)
    faces = []
    for i in range(NS - 1):
        for j in range(NC - 1):
            faces.append(bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j])))
        faces.append(bm.faces.new((vs[i][NC - 1], vs[i][0], vs[i + 1][0], vs[i + 1][NC - 1])))
    faces += [bm.faces.new(vs[0][::-1]), bm.faces.new(vs[-1])]
    for q in faces:
        for lp in q.loops:
            lp[uvl].uv = zone[lp.vert]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("mouse_body")
    me.materials.append(bpy.data.materials.get("tmp_G") or bpy.data.materials.new("tmp_G"))
    bm.to_mesh(me)
    bm.free()
    return me


def slanted(pts, dz):
    """Cutter for a button: the plan outline, with a floor that follows the lower edge of the button."""
    dense = []
    for i, p in enumerate(pts):                            # extra points, so the floor can follow the curve
        q = pts[(i + 1) % len(pts)]
        n = max(1, int(math.dist(p, q) / 2.5))
        dense += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    me = prism(dense, 0, 80)
    for v in me.vertices:
        if v.co.z < 1:
            v.co.z = split_z(v.co.y) + dz
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    return me


def build():
    body = body_mesh()
    bm = bmesh.new()
    bm.from_mesh(body)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    top = lambda x, y: (lambda h: h.z if h else 0)(tree.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))[0])
    side = lambda y, z: tree.ray_cast(Vector((-80, y, z)), Vector((1, 0, 0)))
    lp = fillet([P(420, -60), P(868, -60), P(868, 166), P(791, 166), P(791, 540), P(420, 640)], 1.1)
    rp = fillet([P(874, -60), P(1300, -60), P(1161, 120), P(1174, 640), P(952, 570), P(952, 166), P(874, 166)], 1.1)
    gap = .24
    cx, cy = P(872, 318)
    wz = top(cx - 5.5, cy) + 1.0 - 12
    slot = fillet([P(822, 200), P(921, 200), P(921, 428), P(822, 428)], 1.2)
    mode = fillet([P(838, 541), P(905, 541), P(905, 643), P(838, 643)], 1.0)
    # thumb wheel: its axis rises to the rear, like the pocket
    (y0, z0), tilt = S(572, 355), math.radians(-14.5)
    hl, r = 8.7, 5.9
    tc = Vector((side(y0, z0)[0].x + r - 4.7, y0, z0))
    frame = Matrix.Translation(tc) @ Matrix.Rotation(tilt, 4, "X")
    well = bpy.data.meshes.new("well")
    b2 = bmesh.new()
    bmesh.ops.create_cone(b2, cap_ends=True, segments=64, radius1=r + .55, radius2=r + .55, depth=2 * hl + 1.0)
    b2.to_mesh(well)
    b2.free()
    well.transform(frame @ Matrix.Rotation(math.pi / 2, 4, "X"))
    # side buttons: two long pads in one dark slot
    pads, slots = [], []
    for a, b in (((506, 458), (582, 430)), ((605, 424), (684, 400))):
        (ya, za), (yb, zb) = S(*a), S(*b)
        ym, zm, ln, an = (ya + yb) / 2, (za + zb) / 2, math.dist((ya, za), (yb, zb)), math.atan2(zb - za, yb - ya)
        hit, nrm, *_ = side(ym, zm)
        nx = nrm if nrm.x < 0 else -nrm
        X = Vector((0, math.cos(an), math.sin(an)))
        X = (X - nx * X.dot(nx)).normalized()
        fr = Matrix((X, nx, X.cross(nx))).transposed().to_4x4()
        for lst, grow_, dep, off in ((pads, 0, 3.0, .1), (slots, .42, 6.0, 0)):
            m = rbox(ln + 3.4 + 2 * grow_, dep, 3.7 + 2 * grow_, 1.5)
            m.transform(Matrix.Translation(hit + nx * off) @ fr)
            lst.append(m)
    LO = -.45
    shell = boolean(body.copy(), [slanted(grow(lp, gap), LO), slanted(grow(rp, gap), LO), prism(slot, wz - 13.2, 80), prism(grow(mode, gap), 30, 80), well, *slots], "DIFFERENCE")
    slot2 = lambda: prism(slot, wz - 13.2, 80)
    left = boolean(boolean(body.copy(), [slanted(grow(lp, -gap), .35)], "INTERSECT"), [slot2(), well.copy()], "DIFFERENCE")
    right = boolean(boolean(body.copy(), [slanted(grow(rp, -gap), .35)], "INTERSECT"), [slot2()], "DIFFERENCE")
    knob = boolean(body.copy(), [prism(grow(mode, -gap), 30.5, 80)], "INTERSECT")
    for v in knob.vertices:
        v.co.z += .55 if v.co.z > 32 else 0
    wheel = merge((gear(12, 3.3, 52, "X", .42), (-2.15, 0, 0)), (gear(12, 3.3, 52, "X", .42), (2.15, 0, 0)), (gear(11.0, 1.2, 40, "X", 0), (0, 0, 0)))
    wheel.transform(Matrix.Translation((cx, cy, wz)))
    thumb = merge((gear(r, hl - .75, 34, "Y", .5), (0, hl / 2 + .4, 0)), (gear(r, hl - .75, 34, "Y", .5), (0, -hl / 2 - .4, 0)), (gear(r - .5, 1.8, 34, "Y", 0), (0, 0, 0)))
    thumb.transform(frame)
    n = len(ROWS) - 1
    lx = [(r_[0] * L - KX, L / 2 - i / n * L) for i, r_ in enumerate(ROWS)][5:33]
    rx = [(r_[1] * L - KX, L / 2 - i / n * L) for i, r_ in enumerate(ROWS)][5:33]
    sole = prism(grow(rx[:-5] + lx[:-5][::-1], -6.5), 0, 1.6)
    # small raised bar on the thumb rest, status slot in the pocket
    gx, gy = P(335, 885)
    hit, nrm, *_ = tree.ray_cast(Vector((gx, gy, 90)), Vector((0, 0, -1)))
    bar = rbox(1.2, 5.4, .8, .38)
    bar.transform(Matrix.Translation(hit) @ (lambda y: Matrix((y.cross(nrm), y, nrm)).transposed().to_4x4())((Vector((0, 1, 0)) - nrm * nrm.y).normalized()))
    ya, za = S(686, 325)
    hit, nrm, *_ = side(ya, za)
    nrm = nrm if nrm.x < 0 else -nrm
    led = rbox(3.4, .5, 1.3, .24)
    led.transform(Matrix.Translation(hit) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.extrude = "MindPROS", 2.6, "LEFT", .02
    ob = bpy.data.objects.new("tmp", cu)
    mark = bpy.data.meshes.new_from_object(ob)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    mark.transform(Matrix.Translation((*P(582, 545), 0)) @ Matrix.Rotation(math.radians(8), 4, "Z"))
    for v in mark.vertices:
        v.co.z += top(v.co.x, v.co.y) + .04
    bpy.data.meshes.remove(body)
    return {"shell": {"mouse_shell": (shell, "G"), "mouse_sole": (sole, "S"), "mouse_thumb_bar": (bar, "B"), "mouse_led": (led, "S")},
            "buttons": {"mouse_button_left": (left, "R"), "mouse_button_right": (right, "R"), "mouse_side_buttons": (merge(*[(m, (0, 0, 0)) for m in pads]), "B"), "mouse_mode_button": (knob, "B"), "mouse_mark": (mark, "I")},
            "wheels": {"mouse_wheel": (wheel, "W"), "mouse_thumb_wheel": (thumb, "W")}}


def plain(name, base, rough, metal=0.0, spec=0.5, grain=0.0, scale=2600):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, p = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    i = p.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value, i["Specular IOR Level"].default_value = rough, metal, spec
    if grain:
        tc, nz, bp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 2
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.0001
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


RUBBER, SATIN = ((0.0095, 0.0103, 0.0115), 0.58, 0.0, 0.24), ((0.060, 0.061, 0.068), 0.44, 0.80, 0.4)      # v010: darker, judged under the desk lights


def zoned(name):
    """Soft rubber, with satin where the Zones map is above 0.5."""
    m = plain(name, *RUBBER[:3], spec=RUBBER[3], grain=0.22, scale=4200)
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv, xyz, mx, st = (nt.nodes.new(t) for t in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMapRange"))
    uv.uv_map, mx.operation = "Zones", "MAXIMUM"
    nt.links.new(uv.outputs[0], xyz.inputs[0])
    nt.links.new(xyz.outputs["X"], mx.inputs[0])
    nt.links.new(xyz.outputs["Y"], mx.inputs[1])
    nt.links.new(mx.outputs[0], st.inputs["Value"])
    st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.4995, 0.5015
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[6].default_value, col.inputs[7].default_value = (*RUBBER[0], 1), (*SATIN[0], 1)
    nt.links.new(st.outputs[0], col.inputs[0])
    nt.links.new(col.outputs[2], p.inputs["Base Color"])
    for key, a, b in (("Roughness", RUBBER[1], SATIN[1]), ("Metallic", RUBBER[2], SATIN[2])):
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = a, b
        nt.links.new(st.outputs[0], r.inputs["Value"])
        nt.links.new(r.outputs[0], p.inputs[key])
    return m


def install():
    import phase00_devices as dev
    import phase00_signals as sig
    path = PRJ / f"03_Asset_Library/06_Peripherals/PER-002_Mouse/02_Sculta/Exports/PER-002_{VERSION}.glb"
    O, sc = bpy.data.objects, bpy.context.scene.collection
    mats = {"G": zoned("MP_Mouse_Shell"), "R": plain("MP_Mouse_Buttons", *RUBBER[:3], spec=RUBBER[3], grain=0.22, scale=4200), "B": plain("MP_Mouse_Pads", (0.0075, 0.008, 0.009), 0.42, spec=0.3, grain=0.2), "S": plain("MP_Mouse_Base", (0.010, 0.010, 0.011), 0.55),
            "W": plain("MP_Mouse_Wheel_Metal", (0.62, 0.63, 0.65), 0.24, metal=1.0), "I": plain("MP_Mouse_Print", (0.20, 0.205, 0.215), 0.5)}
    made = []
    for grp, parts in build().items():
        e = O.new(grp, None)
        sc.objects.link(e)
        made.append(e)
        for n, (me, k) in parts.items():
            me.materials.clear()
            me.materials.append(mats[k])
            me.polygons.foreach_set("material_index", [0] * len(me.polygons))
            me.transform(Matrix.Scale(.001, 4))
            soft(me, 40)
            ob = O.new(n, me)
            sc.objects.link(ob)
            ob.parent = e
            made.append(ob)
            print("MOUSE", n, len(me.polygons), [round(v * 1000, 1) for v in ob.dimensions])
    bpy.data.materials.remove(bpy.data.materials["tmp_G"])
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=False, export_animations=False)
    for o in made:
        O.remove(o, do_unlink=True)
    parts, n = sig.replace_asset("AST_010_Mouse", "PER-002", VERSION, "AST_010")
    dev.finish_mouse(parts)
    for ob in parts.values():                              # GLB import renames the map; the shader needs the original name
        ob.data.materials[0] = bpy.data.materials[ob.data.materials[0].name.split(".")[0]]
        if ob.data.uv_layers:
            ob.data.uv_layers[0].name = "Zones"
    print("MOUSE replaced", n, "parts by", len(parts))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out = Path(a[a.index("--out") + 1])
    if out.exists():
        sys.exit(f"ERROR refusing to overwrite {out}")
    if "--version" in a:
        VERSION = a[a.index("--version") + 1]
    install()
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)