"""HW-003_parts: the whole graphics card divided into its real parts, one object each, for exploded and single-part views (LCG02 P06-C05).

Frame of the card (mm): x along the card (bracket at the left), y across (power socket at the top), z towards the fans; component side of the board z = 0.
Card to PC tower frame (approved PC): x_t = -31.5 - Z, y_t = 67.5 - X, z_t = Y + 126.4.
Cover, backplate and the four cover screws are the approved shapes (Sculta HW-003_v002); fan size, blade count, print lines and the places of board parts follow
the approved PC and HW-003 internals v003; board look: REF-HW-003-01. Fans turn about their own z. Each object has mp_explode_mm: its move in the exploded view.
"""
import json

from hw_kit import *  # noqa: F401,F403
from hw_macro import *  # noqa: F401,F403

F = Matrix(((0, -1, 0, 67.5), (0, 0, 1, -126.4), (-1, 0, 0, -31.5), (0, 0, 0, 1)))
FANS = [(-100.0, -2.2), (-2.0, -2.2), (96.0, -2.2)]
GPU = (-2.0, 0.0)
MEM = [(GPU[0] + dx, sy * 40.0, 0) for sy in (1, -1) for dx in (-20, 0, 20)] + [(-44.0, 0.0, 90), (40.0, 0.0, 90)]
ROWS = [-39.0 + 13 * i for i in range(7)]
CHOKES = [(x, y) for x in (-82.5, -95.5) for y in ROWS]
MOS = [(x, y) for x in (-71.5, -106.5) for y in ROWS]
CANS = [(-118.8, -36.0 + 9.0 * i, 3.15, 6.4) for i in range(9) if i not in (4,)] + [(-59.5, -31.0 + 12.4 * i, 2.6, 5.2) for i in range(6)]
HOLES = [(GPU[0] + sx * 34, sy * 34) for sx in (-1, 1) for sy in (-1, 1)] + [(x, sy * 42) for x in (-132.5, 137.5, 57.5) for sy in (-1, 1)] + [(-62.5, -44.5), (-62.5, 44.5)]


def sculta_shapes(bevel=0.5):
    """Approved cover shapes, cleaned, in the frame of the card; not bevelled yet."""
    before, out = set(O), {}
    bpy.ops.import_scene.gltf(filepath=str(HW / "HW-003_GPU/02_Sculta/Exports/HW-003_v002.glb"))
    new = [o for o in O if o not in before]
    for o in new:
        n = o.name.split(".")[0]
        if o.type == "MESH" and n in ("gpu_shroud", "gpu_backplate", "gpu_screws"):
            me = o.data.copy()
            me.transform(F @ MM.inverted() @ o.matrix_world)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-3)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
            out[n] = finish(bm)
            out[n].materials.clear()
    for o in new:
        O.remove(o)
    return out


def cut(me, *cutters):
    ob = O.new("tmp", me)
    bpy.context.scene.collection.objects.link(ob)
    tmp = []
    for c in cutters:
        q = O.new("tmp_c", c)
        bpy.context.scene.collection.objects.link(q)
        b = ob.modifiers.new("c", "BOOLEAN")
        b.operation, b.object, b.solver = "DIFFERENCE", q, "EXACT"
        tmp.append(q)
    bpy.context.view_layer.update()
    out = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in (ob, *tmp):
        O.remove(q)
    out.materials.clear()
    return out


def soften(me, w, seg=3):
    bm = bmesh.new()
    bm.from_mesh(me)
    D.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-3)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30)], offset=w, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    me = finish(bm, 32)
    bm = bmesh.new()                                             # large plane faces keep their own normal, or the light streaks across them
    bm.from_mesh(me)
    wide = {f for f in bm.faces if f.calc_area() / max(1e-6, *(e.calc_length() for e in f.edges)) > 0.9}
    for f in wide:
        if not any(g is not f and g in wide and 4 * g.calc_area() > f.calc_area() and math.radians(0.5) < f.normal.angle(g.normal, 0) < math.radians(12) for e in f.edges for g in e.link_faces):
            f.smooth = False
    bm.to_mesh(me)
    bm.free()
    return me


def blades(Rr, hub, depth, count, z, sweep=0.85, nr=22, nc=12, th=0.95):
    """Fan blades of the approved card (same curve), finer and with rounded tips."""
    bm = bmesh.new()
    for b in range(count):
        base, grid = TAU * b / count, [[], []]
        for i in range(nr + 1):
            f = i / nr
            r, span, pitch, lead = hub * 0.96 + (Rr - hub * 0.96) * f, TAU / count * (1.02 - 0.12 * f), depth * (0.95 - 0.35 * f), sweep * f ** 1.4
            for side in (0, 1):
                row = []
                for j in range(nc + 1):
                    s = j / nc
                    ang, rr = base + lead + (s - 0.5) * span, r * (1 - 0.05 * f ** 6 * (2 * s - 1) ** 2)
                    edge = th * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0, s))) ** 0.5)
                    row.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z - depth / 2 + pitch * (0.5 - s) + 0.10 * depth * math.sin(math.pi * s) - (edge if side else 0))))
                grid[side].append(row)
        for g in grid:
            for i in range(nr):
                for j in range(nc):
                    bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        rim = [(i, 0) for i in range(nr + 1)] + [(nr, j) for j in range(1, nc + 1)] + [(i, nc) for i in range(nr - 1, -1, -1)] + [(0, j) for j in range(nc - 1, -1, -1)]
        for (i, j), (k, m) in zip(rim, rim[1:]):
            bm.faces.new((grid[0][i][j], grid[0][k][m], grid[1][k][m], grid[1][i][j]))
    return finish(bm, 40)


def chaikin(pts, n=4):
    P = [Vector(p) for p in pts]
    for _ in range(n):
        P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in (a.lerp(b, 0.25), a.lerp(b, 0.75))][1:-1] + [P[-1]]
    return P


def gpu_materials():
    macro_materials()
    rich("HG_Shroud", (0.0135, 0.0135, 0.0155), 0.40, 0.35, layers=((9000, 0.35, 6e-6),), smudge=(60, 0.05))
    rich("HG_Backplate", (0.0125, 0.0128, 0.0145), 0.38, 0.6, layers=((9000, 0.30, 6e-6),), smudge=(50, 0.05))
    rich("HG_Blade", (0.0115, 0.0115, 0.0130), 0.43, spec=0.4, layers=((7000, 0.22, 6e-6),), smudge=(120, 0.06))
    rich("HG_Frame", (0.0090, 0.0090, 0.0100), 0.50, spec=0.35, layers=((6000, 0.25, 8e-6),))
    rich("HG_Hub", (0.36, 0.36, 0.37), 0.36, 1.0, layers=((2500, 0.25, 6e-6),), smudge=(300, 0.06), stretch=(1, 25, 1))
    mat("HG_Hub_Edge", (0.50, 0.48, 0.46), 0.20, 1.0)
    mat("HG_Gloss", (0.004, 0.004, 0.005), 0.10, coat=0.6)
    mat("HG_Print", (0.55, 0.56, 0.58), 0.55)
    rich("HG_Fin", (0.50, 0.50, 0.505), 0.30, 1.0, layers=((1500, 0.12, 8e-6),), smudge=(200, 0.07))
    rich("HG_Pipe", (0.62, 0.595, 0.565), 0.20, 1.0, layers=((1800, 0.12, 8e-6),), smudge=(300, 0.07))
    rich("HG_Base", (0.045, 0.046, 0.050), 0.42, 0.8, layers=((4000, 0.25, 8e-6),), smudge=(150, 0.06))
    rich("HG_Copper", (0.78, 0.40, 0.24), 0.18, 1.0, layers=((2600, 0.16, 5e-6),), smudge=(200, 0.05), stretch=(1, 30, 1))
    rich("HG_Wire", (0.62, 0.235, 0.085), 0.24, 1.0, smudge=(3000, 0.06))
    rich("HG_Lamination", (0.10, 0.105, 0.115), 0.45, 0.8, layers=((16000, 0.6, 1e-5),), stretch=(0.02, 0.02, 1))
    rich("HG_Magnet", (0.035, 0.034, 0.034), 0.62, 0.2)
    rich("HG_Pad", (0.215, 0.235, 0.275), 0.80, spec=0.3, layers=((3000, 0.5, 3e-5),), tint=(900, 0.08))
    rich("HG_Steel", (0.042, 0.043, 0.047), 0.36, 0.9, layers=((5000, 0.25, 6e-6),), smudge=(150, 0.06))
    rich("HG_Shell", (0.58, 0.58, 0.57), 0.27, 1.0, layers=((3000, 0.15, 6e-6),), smudge=(500, 0.07))
    rich("HG_Contact", (0.80, 0.55, 0.20), 0.22, 1.0, smudge=(1200, 0.07))
    mat("HG_Cable", (0.010, 0.010, 0.011), 0.45)
    glow("HG_Data", (0.0, 0.26, 1.0), 1.5, (0.0090, 0.0155, 0.0240), 0.30)


# ------------------------------------------------------------------ parts
def cover(A):
    S_ = sculta_shapes()
    me = cut(S_["gpu_shroud"], box(-153, -40, -3, -146, 40, 7.2), box(-99, -60, -3, -10, -49, 1.0), box(33.0, 44, 15.5, 62.0, 60, 36))        # openings for ports, slot contacts, power socket
    A.add("cover", "HG_Shroud", soften(me, 0.5))
    lines = []
    arc = [(-72.5 + 8 - 8 * math.cos(i * math.pi / 16), -48.2 + 8 * math.sin(i * math.pi / 16)) for i in range(9)]
    for w, pts in ((1.1, [(-150, 37.6), (150, 37.6)]), (2.6, [(-51, 37.6), (-51, 17.1)]), (1.1, [(-51, 17.1), (-51, -40.2)]), (1.1, [(47, 37.6), (47, -52)]), (1.1, [(-72.5, -52)] + arc + [(150, -40.2)])):
        dense = [Vector(p).lerp(Vector(q), i / 80) for p, q in zip(pts, pts[1:]) for i in range(80)] + [Vector(pts[-1])]
        run = []
        for p in dense + [None]:
            if p is not None and all((p - Vector(c)).length > 48.4 for c in FANS):
                run.append(p)
            else:
                if len(run) > 6:
                    keep = [run[0]] + [b for a_, b, c_ in zip(run, run[1:], run[2:]) if abs((b - a_).normalized().cross((c_ - b).normalized())) > 1e-3] + [run[-1]]
                    lines.append((w, keep))
                run = []
    for w, keep in lines:
        A.add("cover", "HG_Print", ribbons([keep], w, 46.99, 47.06))
    A.add("cover", "HG_Gloss", text("MindPROS", 3.5, -69.0, -47.6, 47.0, t=0.10, align="LEFT"))
    slope = Matrix(((1, 0, 0, 0), (0, 0.8756, 0.483, 46.75), (0, -0.483, 0.8756, 43.0), (0, 0, 0, 1)))
    A.add("cover", "HG_Print", text("MINDPROS COMPUTE", 7.2, -100, 3.0, 0.0, t=0.10, m=slope))
    A.add("cover", "HG_Gloss", text("M I N D P R O S", 8.6, 0, 3.0, 0.0, t=0.30, m=slope))
    A.add("cover_screws", "HG_Steel", S_["gpu_screws"])
    A.add("backplate", "HG_Backplate", soften(S_["gpu_backplate"], 0.35))
    back = T(0, 0, -3.9) @ R(180, "Y")
    A.add("backplate", "HG_Print", text("MINDPROS COMPUTE", 10.0, 70, 26, 0, t=0.05, m=back), text("MP-G3   16-PIN 12V", 4.0, 70, 16, 0, t=0.05, m=back))
    cross = []                                                                 # spring plate behind the graphics chip
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        cross += [(u * 20 - v * 11), (u * 45 - v * 5), (u * 51.5 - v * 3), (u * 51.5 + v * 3), (u * 45 + v * 5), (u * 20 + v * 11)]
    A.add("spring_plate", "MC_Nickel", moved(plate([(p.x, p.y) for p in cross], -5.4, -3.95, [circle(0, 0, 12, 48)], bevel=0.3, res=3), T(*GPU)))
    for _, m, me in screw(3.0, 1.7, "HG_Steel"):
        A.add("spring_plate", m, repeat(me, [T(GPU[0] + sx * 34, sy * 34, -5.4) @ R(180, "X") for sx in (-1, 1) for sy in (-1, 1)]))


def fans(A):
    coil = []
    for k in range(10):                                                         # copper turns round one motor pole
        r = 4.9 + k * 0.66
        w, h = 1.35 + min(0.25, 0.05 * k), 2.45
        coil.append(tube([(r, y, 38.5 + z) for y, z in rrect(-w, -h, w, h, 0.5, 3)] + [(r, w, 38.5 + h - 0.5)], 0.32, 2, 1, False))
    bm = bmesh.new()
    for c in coil:
        bm.from_mesh(c)
        D.meshes.remove(c)
    coil = finish(bm, 60, False)
    for k, (cx, cy) in enumerate(FANS):
        c, n = T(cx, cy), k + 1
        rot, frm = f"fan_{n}_rotor", f"fan_{n}_frame"
        A.at[rot] = Vector((cx, cy, 40.0))
        A.at[frm] = Vector((cx, cy, 30.0))
        cap = c @ R((-28, -12, -6)[k], "Z")
        dome = [(17.6 - 2.2 + 2.2 * math.cos(t), 44.3 + 2.2 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)]
        A.add(rot, "HG_Blade", moved(blades(44.9, 17.2, 11.8, 11, 46.0), c), lathe([(0, 44.9), (15.9, 44.9), (15.9, 34.7), (17.4, 34.7), (17.6, 34.95), *dome, (15.0, 46.5), (0, 46.5)], 96, c))
        A.add(rot, "HG_Hub", moved(plate(circle(0, 0, 14.4, 96), 46.45, 47.0, bevel=0.2, res=3), cap))
        A.add(rot, "HG_Hub_Edge", moved(plate(circle(0, 0, 15.2, 96), 46.45, 46.85, [circle(0, 0, 14.65, 96)], bevel=0.12), c))
        A.add(rot, "HG_Gloss", text("MindPROS", 4.4, 0, 0, 47.0, t=0.03, m=cap), moved(plate(circle(0, 0, 13.1, 96), 46.99, 47.02, [circle(0, 0, 12.85, 96)]), c))
        A.add(rot, "HG_Magnet", lathe([(14.35, 35.4), (15.88, 35.4), (15.88, 44.0), (14.35, 44.0), (14.35, 35.4)], 96, c))
        A.add(rot, "HG_Hub_Edge", lathe([(0, 34.2), (0.9, 34.2), (1.1, 34.5), (1.1, 45.0)], 32, c))
        # frame: ring, arms, motor
        A.add(frm, "HG_Frame", lathe([(45.75, 30.0), (47.0, 30.0), (47.05, 30.2), (47.05, 45.6), (46.8, 45.9), (46.0, 45.9), (45.75, 45.6), (45.75, 30.0)], 160, c), lathe([(0, 30.0), (17.0, 30.0), (17.3, 30.3), (17.3, 33.0), (16.9, 33.0), (16.9, 32.0), (0, 32.0)], 96, c))
        for a in (20, 110, 200, 290):
            arm = [(16.8, -2.6), (46.2, -1.7), (46.2, 1.7), (16.8, 2.6)]
            A.add(frm, "HG_Frame", moved(plate(arm, 30.0, 31.6, bevel=0.35, res=2), c @ R(a, "Z")), moved(box(16.8, -0.45, 31.4, 46.2, 0.45, 32.5, 0.2), c @ R(a, "Z")))
        A.add(frm, "MC_Substrate", lathe([(3.0, 32.0), (16.6, 32.0), (16.6, 32.8), (3.0, 32.8)], 96, c))
        spots = [c @ R(a, "Z") @ T(13.6 if a % 40 else 11.8, 0, 32.8) for a in range(10, 360, 20)]
        for _, m, me in ceramic(1.6, 0.8, 0.6):
            A.add(frm, m, repeat(me, spots))
        A.add(frm, "HW_Gold", lathe([(1.2, 32.0), (3.1, 32.0), (3.1, 43.2), (2.8, 43.6), (1.2, 43.6), (1.2, 32.0)], 48, c))
        poles = [c @ R(40 * i, "Z") for i in range(9)]
        A.add(frm, "HG_Lamination", lathe([(3.1, 36.4), (4.6, 36.4), (4.6, 40.6), (3.1, 40.6)], 48, c), repeat(box(4.2, -1.0, 36.4, 12.4, 1.0, 40.6), poles),
              repeat(plate([(rr * math.cos(t), rr * math.sin(t)) for rr, ts in ((13.6, np.linspace(-0.29, 0.29, 9)), (12.2, np.linspace(0.29, -0.29, 9))) for t in ts], 36.4, 40.6), poles))
        A.add(frm, "HG_Wire", repeat(coil.copy(), poles))
        for i in range(4):                                                      # leads along one arm
            y = (i - 1.5) * 0.95
            A.add(frm, "HG_Cable", moved(tube([(12.5, y, 33.0), (17.8, y, 33.5), (22, y, 33.0), (45.4, y * 0.8, 33.0)], 0.42, 2, 6), c @ R(20, "Z")))


def cooler(A):
    x = -134.0
    zones = {"power": [], "middle": [], "end": []}
    while x < 134.5:
        zones["middle" if abs(x - GPU[0]) < 33 else "power" if x < -52 else "end"].append(T(x, 0, 0))
        x += 1.8
    for zone, z0 in (("power", 8.4), ("middle", 14.2), ("end", 6.0)):
        fin = [box(0, -48.8, z0, 0.32, 47.0, 29.0)] + [box(0.1, y0, 28.7, 1.74, y1, 29.0) for y0, y1 in ((-48.8, -45.6), (-19.0, -16.4), (14.8, 17.4), (43.8, 47.0))] + [box(0.1, -48.8, z0, 1.74, -45.6, z0 + 0.3), box(0.1, 43.8, z0, 1.74, 47.0, z0 + 0.3)]
        for f in fin:
            A.add("fins", "HG_Fin", repeat(f, zones[zone]))
    for k, yk in enumerate((-34.4, -20.4, -6.4, 7.6, 21.6, 35.6)):
        zr, end, xs = (10.0 if k % 2 == 0 else 18.0), (138.0 if k < 3 else -138.0), GPU[0] + 18 - 7.2 * k
        side = 1 if end > 0 else -1
        path = chaikin([(xs - side * 22, yk * 0.62, 5.95), (xs + side * 8, yk * 0.62, 5.95), (xs + (end - xs) * 0.18, yk * 0.9, 8.6), (xs + (end - xs) * 0.32, yk, zr), (end, yk, zr)], 5)
        A.add("heatpipes", "HG_Pipe", tube(path, 3.0, 6, 1, False))
        tip = [(3.0, 0), (2.9, 0.9), (2.3, 2.0), (1.4, 2.7), (1.0, 3.4), (0.8, 4.4), (0, 4.6)]
        A.add("heatpipes", "HG_Pipe", lathe(tip, 40, T(end, yk, zr) @ R(90 * side, "Y")))
    c = T(*GPU)
    A.add("cold_plate", "MC_Nickel", moved(plate(crect(-30.5, -30.5, 30.5, 30.5, 2.5), 2.75, 6.0, [circle(sx * 26.5, sy * 26.5, 1.6, 24) for sx in (-1, 1) for sy in (-1, 1)], bevel=0.4, res=3), c))
    A.add("cold_plate", "HG_Copper", moved(plate(crect(-17, -15, 17, 15, 1.0), 2.17, 2.9, bevel=0.12), c))
    w = lambda x0, y0, x1, y1, r=1.5: rrect(x0, y0, x1, y1, r, 4)
    windows = [w(GPU[0] - 31.6, -31.6, GPU[0] + 31.6, 31.6, 2.5), w(-101, -44, -77, 44), w(-123.6, -41.5, -114, 41.5), w(-64.8, -36, -54.2, 36), w(62, -14, 90, 14, 2.5), w(98, 28, 131, 45), w(98, -45, 131, -28), w(34, 30, 53, 45), w(34, -45, 53, -30)]
    A.add("base_plate", "HG_Base", plate(crect(-135.2, -47.2, 133.5, 47.2, 3), 3.4, 5.2, windows + [circle(x_, y_, 1.6, 24) for x_, y_ in HOLES if abs(abs(y_) - 34) > 1 and abs(y_) < 44], bevel=0.35, res=2))
    A.add("base_plate", "HG_Base", *[box(-134, y - 0.5, 5.1, -126, y + 0.5, 5.8, 0.2) for y in range(-36, 37, 8)], *[box(92, y - 0.5, 5.1, 132, y + 0.5, 5.8, 0.2) for y in range(-24, 25, 8)])
    for x_, y_, r in MEM:
        a, b = (6.4, 5.4) if not r else (5.4, 6.4)
        A.add("thermal_pads", "HG_Pad", box(x_ - a, y_ - b, 1.2, x_ + a, y_ + b, 3.4, 0.18))
    A.add("thermal_pads", "HG_Pad", *[box(x_ - 2.5, -43, 0.95, x_ + 2.5, 43, 3.4, 0.18) for x_ in (-71.5, -106.5)])


def board(A):
    edge = [(-147, -50.6), (-97.5, -50.6), (-97.5, -63.0), (-96.5, -64), (-87.0, -64), (-86, -63.0), (-86, -52), (-84.1, -52), (-84.1, -63.0), (-83.1, -64), (-12.5, -64), (-11.5, -63.0), (-11.5, -50.6), (135.5, -50.6), (135.5, -38.4), (147, -38.4), (147, 50.6), (-147, 50.6)]
    holes = [circle(x, y, 1.7, 40) for x, y in HOLES]
    A.add("board", "HW_Core", plate(edge, -1.55, -0.05, holes))
    A.add("board", "MC_Mask", plate(edge, -0.06, 0.0, holes), plate(edge, -1.6, -1.54, holes))
    grown = [(p.x, p.y) for p in offset_line(edge + [edge[0]], -0.012)[:-1]]
    A.add("board", "HW_Copper", *[plate(grown, z, z + 0.035, holes) for z in (-0.45, -0.80, -1.15)])
    for x, y in HOLES:
        A.add("board", "HW_Copper", plate(circle(x, y, 3.0, 48), 0, 0.045, [circle(x, y, 1.7, 40)]), plate(circle(x, y, 3.0, 48), -1.645, -1.6, [circle(x, y, 1.7, 40)]), lathe([(1.7, -1.6), (1.7, 0.02)], 40, T(x, y)))
    fing = [T(x, 0, 0) for x in [-96.6 + i for i in range(11)] + [-83.2 + i for i in range(72)]]
    A.add("slot_contacts", "HG_Contact", repeat(box(-0.35, -63.3, -0.01, 0.35, -57.6, 0.045, 0.015), fing), repeat(box(-0.35, -63.3, -1.645, 0.35, -57.6, -1.59, 0.015), fing))

    used = [(x - 3.6, y - 3.6, x + 3.6, y + 3.6) for x, y in HOLES] + [(-147, -40, -134.6, 40), (-98.5, -64, -10.5, -49.5), (33, 44, 62, 51), (135, -52, 147, -37)]

    def put(items, x, y, w, h, part, rot=0, z=0.0):
        A.place(items, T(x, y, z) @ R(rot, "Z"), part)
        used.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))

    for p, m, me in package(42, (24, 20.5), 0.40, 0.72, 0.98, None, ("MindPROS", "MP-G3   A1"), 8, "graphics_chip", ((0.335, 13), (0.40, 15)), 1.0):
        A.add(p, m, moved(me, T(*GPU)))
    A.add("graphics_chip_frame", "MC_Nickel", moved(plate(crect(-26.5, -26.5, 26.5, 26.5, 1.6), 0.02, 1.55, [rrect(-21.4, -21.4, 21.4, 21.4, 1.0, 6)], bevel=0.14, res=3), T(*GPU)))
    used.append((GPU[0] - 27.2, -27.2, GPU[0] + 27.2, 27.2))
    for x, y, r in MEM:
        put(bga_m(14, 12, 1.2, ("MindPROS", "MP-GM7", "16Gb  28G")), x, y, *((14.8, 12.8) if not r else (12.8, 14.8)), "memory_chips", r)
    for x, y in CHOKES:
        put([("c", m if m != "HW_Solder" else "MC_Solder", me) for _, m, me in choke(7.6, 9.4, 5.0, "R15")], x, y, 9.2, 10.4, "coils")
    for x, y in MOS:
        put(chip_m(5.0, 6.0, (1, 0), 0.8, 0.95, ("MP87", "612"), 0.95, pads=True), x, y, 6.2, 7.0, "power_chips")
    for i, (x, y, r, h) in enumerate(CANS):
        put(can_m(r, h, ("270", "16V", "MP") if r > 3 else ("330", "6.3V", "MP"), 72), x, y, 2 * r + 2.3, 2 * r + 0.9, "capacitors", 90 if r > 3 else 0)
    put(chip_m(7, 7, (1, 1), 0.5, 0.95, ("MP2988", "612A"), 0.95), 70, 6, 10, 10, "control_chips")
    put(chip_m(3.9, 4.9, (1, 0), 1.27, 1.45, ("MP25Q", "BIOS"), 0.68), 82, 6, 7, 6, "control_chips")
    put(chip_m(5, 5, (1, 1), 0.5, 0.9, ("MP51",), 0.9), 70, -7, 8, 8, "control_chips")
    put(chip_m(4, 4, (1, 1), 0.5, 0.9, ("CLK",), 0.8), 82, -7, 7, 7, "control_chips")
    for i, y in enumerate((36.5, -36.5)):
        for j in range(3):
            put([("c", m if m != "HW_Solder" else "MC_Solder", me) for _, m, me in choke(6.6, 6.6, 3.0 + 1.2, "1R0")], 104 + 9.2 * j, y, 8.2, 7.6, "coils")
    for x, y in ((43.5, 37.5), (43.5, -37.5)):                                      # fan plugs
        put([("h", "MC_White", plate(rrect(-6, -2.9, 6, 2.9, 0.4), 0.0, 4.6, [rrect(-5.2, -2.1, 5.2, 2.1, 0.3)], bevel=0.12)), ("h", "HW_Tin", repeat(box(-0.25, -0.25, 0.4, 0.25, 0.25, 3.8, 0.08), [T(-3 + 2 * q, 0, 0) for q in range(4)])),
             ("h", "MC_White", box(-5.6, -2.5, 0.0, 5.6, 2.5, 0.8))], x, y, 13, 7, "fan_plugs")

    t = Tracks(-145.5, -49.2, 145.5, 49.2, 9)
    for s in (1, -1):                                                              # data lines of the graphics chip
        t.bundle([(27.4, 13.5 * s), (52, 13.5 * s), (61.5, 23 * s), (128, 23 * s)], 9, 0.16, 0.52)
        for dx in (-20, 0, 20):
            t.bundle([(GPU[0] + dx * 0.9, 27.6 * s), (GPU[0] + dx * 0.9, 33.2 * s)], 14, 0.18, 0.24, False, 0.05)
    t.bundle([(25.4, 0), (33.4, 0)], 14, 0.18, 0.24, False, 0.05)
    t.bundle([(-29.4, 0), (-37.4, 0)], 14, 0.18, 0.24, False, 0.05)
    signal, sv = t.lines, t.vias
    A.place(t.items("HG_Data", 0.0, 0.05), part="data_lines")
    A.props["data_lines"] = {"mp_glow": 0.0}
    t.lines, t.vias = [], []
    for u in used:
        t.block(*u)
    t.fill(9000, (2, 8), (4, 26))
    A.place(t.items("MC_Trace", 0.0, 0.045), part="board")

    rnd = random.Random(12)
    for w, q in signal:
        for a, b in zip(q, q[1:]):
            for k in range(max(1, int((b - a).length / 3))):
                p = a.lerp(b, k / max(1, int((b - a).length / 3)))
                used.append((p.x - 0.2, p.y - 0.2, p.x + 0.2, p.y + 0.2)) if rnd.random() < 0.35 else None
    kinds = {"c": ceramic_m(1.0, 0.5, 0.42, 5), "r": ceramic(1.0, 0.5, 0.32, "HW_Resistor"), "C": ceramic_m(2.0, 1.25, 1.0, 6)}
    spots, n, big = {k: [] for k in kinds}, 0, np.array(used)
    for _ in range(26000):
        if n >= 430:
            break
        x, y, k, side, kind = rnd.uniform(-133, 144), rnd.uniform(-48, 48), rnd.choice((1, 2, 4, 5)), rnd.random() < 0.5, rnd.choice("ccrrC")
        step, ln = (1.05, 1.9) if kind != "C" else (1.9, 3.3)
        w, h = (k * step / 2, ln / 2) if side else (ln / 2, k * step / 2)
        if y - h < -49 or y + h > 49 or ((x + w > big[:, 0]) & (x - w < big[:, 2]) & (y + h > big[:, 1]) & (y - h < big[:, 3])).any():
            continue
        for j in range(k):
            o = (j - (k - 1) / 2) * step
            spots[kind].append(T(x + (o if side else 0), y + (0 if side else o), 0.03) @ R(90 if side else 0, "Z"))
        big = np.vstack([big, (x - w - 0.35, y - h - 0.35, x + w + 0.35, y + h + 0.35)])
        n += 1
    for k, items in kinds.items():
        for _, m, me in items:
            A.add("small_parts", m, repeat(me, spots[k]))
    for body, s, x, y in (("MindPROS", 4.0, 108, 4.5), ("MP-G3  REV 1.0", 1.8, 108, 0.5), ("HW-003", 1.6, 108, -2.5), ("PWR", 1.6, 66, 45.5), ("FAN1", 1.4, 54, 41), ("FAN2", 1.4, 54, -41)):
        A.add("board", "MC_Silk", text(body, s, x, y, 0.047, t=0.012, font="arialbd.ttf"))


def ends(A):
    """Power socket on its small upright board, display sockets, slot bracket."""
    A.add("power_socket", "MC_Mask", box(33.6, 48.6, 0.0, 61.4, 50.2, 33.4, 0.15))
    m = T(47.5, 50.2, 25.5) @ R(-90, "X")
    wells = [rrect(cx * 3.0 - 1.12, cy * 3.2 - 1.2, cx * 3.0 + 1.12, cy * 3.2 + 1.2, 0.35, 3) for cx in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5) for cy in (-0.5, 0.5)]
    sense = [rrect(cx * 2.0 - 0.7, 4.3, cx * 2.0 + 0.7, 5.5, 0.15, 2) for cx in (-1.5, -0.5, 0.5, 1.5)]
    A.add("power_socket", "HW_Plastic", moved(plate(rrect(-10.6, -4.6, 10.6, 6.6, 0.8), 0.4, 10.8, wells + sense, bevel=0.2, res=2), m), moved(box(-10.4, -4.4, 0, 10.4, 6.4, 0.6), m), moved(box(-3.2, -6.1, 1.5, 3.2, -4.5, 8.6, 0.3), m))
    A.add("power_socket", "HG_Contact", *[moved(repeat(cyl(0, 0, 0.62, 0.5, 9.0, 20, 0.3), [T(cx * 3.0, cy * 3.2) for cx in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5) for cy in (-0.5, 0.5)]), m)], moved(repeat(box(-0.22, 4.7, 0.5, 0.22, 5.1, 9.0, 0.08), [T(cx * 2.0) for cx in (-1.5, -0.5, 0.5, 1.5)]), m))
    side = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))            # drawing in (y, z), thickness along x
    ports, ph = [(-30, "dp"), (-10, "dp"), (10, "dp"), (30, "hdmi")], 5.8
    shape = {"dp": lambda c, g: [(c - 8.1 + g, 0.25 + g), (c + 8.1 - g, 0.25 + g), (c + 8.1 - g, ph - g), (c - 6.2 + g, ph - g), (c - 8.1 + g, ph - 1.9 - g)],
             "hdmi": lambda c, g: [(c - 5.4 + g, 0.25 + g), (c + 5.4 - g, 0.25 + g), (c + 7.6 - g, 2.0 + g), (c + 7.6 - g, ph - g), (c - 7.6 + g, ph - g), (c - 7.6 + g, 2.0 + g)]}
    for c, kind in ports:
        A.add("display_sockets", "HG_Shell", plate(shape[kind](c, 0), -151.0, -136.2, [shape[kind](c, 0.4)], bevel=0.12, m=side), plate(shape[kind](c, 0.1), -136.6, -136.0, bevel=0.1, m=side))
        A.add("display_sockets", "HW_Hole", plate(shape[kind](c, 0.38), -138.2, -136.5, m=side))
        A.add("display_sockets", "HW_Plastic", box(-149.6, c - 5.0, 2.5, -137, c + 5.0, 3.6, 0.15))
        A.add("display_sockets", "HG_Contact", repeat(box(-149.0, -0.16, 3.58, -139, 0.16, 3.66), [T(0, c + (i - 4.5) * 0.95, 0) for i in range(10)]))
        A.add("display_sockets", "HG_Shell", *[box(-146, c + s * 8.1 - 0.7, -0.02, -143, c + s * 8.1 + 0.7, 0.35, 0.1) for s in (-1, 1)])
    vents = [rrect(y - 7.2, z, y + 7.2, z + 3.2, 0.8, 4) for y in (-34.4, -17.2, 0, 17.2, 34.4) for z in (13, 19, 25, 31, 37, 43)]
    A.add("slot_bracket", "HG_Steel", plate(rrect(-53, -1.5, 53, 52.5, 1.2, 4), -152.4, -151.4, vents + [[(p[0] , p[1]) for p in offset_shape(shape[k], c)] for c, k in ports], bevel=0.18, res=2, m=side))
    A.add("slot_bracket", "HG_Steel", box(-163.5, 52.0, 3, -151.5, 53.0, 22, 0.3), box(-163.5, 52.0, 30, -151.5, 53.0, 49, 0.3), *[plate(rrect(y - 4, -13, y + 4, -1.2, 1.0, 3), -152.4, -151.4, bevel=0.18, m=side) for y in (-46,)])


def offset_shape(fn, c):
    return fn(c, -0.35)


EXPLODE = {"cover_screws": (0, 0, 380), "cover": (0, 0, 346), "rotor": (0, 0, 232), "frame": (0, 0, 186), "fins": (0, 0, 128), "heatpipes": (0, 0, 98), "cold_plate": (0, 0, 72), "base_plate": (0, 0, 46), "thermal_pads": (0, 0, 24),
           "backplate": (0, 0, -40), "spring_plate": (0, 0, -66), "slot_bracket": (-45, 0, 0), "display_sockets": (-14, 0, 0)}
CHIP = ("graphics_chip", "graphics_chip_die", "graphics_chip_frame")
ON_BOARD = ("board", "slot_contacts", *CHIP, "memory_chips", "coils", "power_chips", "capacitors", "control_chips", "fan_plugs", "data_lines", "small_parts", "power_socket", "display_sockets")


def card(A):
    gpu_materials()
    cover(A)
    fans(A)
    cooler(A)
    board(A)
    ends(A)
    names = list(A.parts)
    move = {p: next((v for k, v in EXPLODE.items() if p == k or (p.startswith("fan_") and p.endswith("_" + k))), (0, 0, 0)) for p in names}
    for p in names:
        A.props.setdefault(p, {})["mp_explode_mm"] = list(move[p])
    for k in range(3):
        A.props[f"fan_{k + 1}_rotor"]["mp_note"] = "turn about local z"
    n = lambda p: f"{A.code}__{p}"

    def only(*keep, moves=None, glow=None, floor=False):
        s = {n(p): {"hide": True} for p in names if p not in keep}
        for p, v in (moves or {}).items():
            s[n(p)] = {"move": list(v)}
        for p, v in (glow or {}).items():
            s.setdefault(n(p), {})["glow"] = v
        return s if floor else {**s, "PREVIEW_floor": {"hide": True}}

    cool = ("fins", "heatpipes", "cold_plate", "base_plate", "thermal_pads")
    bpy.context.scene["mp_preview_states"] = json.dumps({
        "hero": {"PREVIEW_floor": {"hide": True}}, "back": {"PREVIEW_floor": {"hide": True}}, "ports": {"PREVIEW_floor": {"hide": True}},
        "exploded": {**{n(p): {"move": list(v)} for p, v in move.items()}, "PREVIEW_floor": {"hide": True}},
        "board": only(*ON_BOARD), "chip": only(*ON_BOARD), "power": only(*ON_BOARD), "data": only(*ON_BOARD, glow={"data_lines": 1.0}),
        "cooler": only(*cool), "cooler_under": only(*cool), "cover_alone": only("cover", "cover_screws"),
        "fan": only("fan_2_rotor", "fan_2_frame"), "fan_open": only("fan_2_rotor", "fan_2_frame", moves={"fan_2_rotor": (0, 0, 34)})})
    bpy.context.scene["mp_view_size"] = json.dumps({"exploded": [1500, 1700]})
    for name, at, use in (("CARD_CENTRE", (0, 0, 20), "middle of the card"), ("CARD_CHIP", (*GPU, 2.1), "die of the graphics chip"), ("CARD_POWER_SOCKET", (47.5, 61.0, 25.5), "opening of the 16-pin socket"), *[(f"CARD_FAN_{k + 1}", (*f, 47), "fan hub") for k, f in enumerate(FANS)]):
        A.anchor(name, at, (0, -1, 0) if "SOCKET" in name else (0, 0, -1), use)
    fx = FANS[1]
    return 300, {"hero": ((260, 170, 520), (0, 0, 20), 55, 18, (0, 1, 0)), "back": ((-240, 170, -480), (0, 0, 10), 55, 18, (0, 1, 0)), "exploded": ((420, -1000, 640), (-4, 0, 166), 70, 24), "board": ((-90, -270, 260), (-14, -4, 0), 42, 18), "chip": ((38, -78, 72), (-2, 0, 1), 50, 15),
                 "power": ((-40, -92, 62), (-90, -4, 2), 50, 15), "data": ((150, -110, 90), (72, 2, 0), 48, 15), "cooler": ((250, -330, 250), (0, 0, 12), 48, 18), "cooler_under": ((200, -260, -390), (0, 0, 6), 44, 18), "cover_alone": ((230, 160, 470), (0, 0, 20), 44, 18, (0, 1, 0)),
                 "fan": ((fx[0] + 70, fx[1] - 110, 165), (*fx, 40), 48, 16), "fan_open": ((fx[0] + 95, fx[1] - 150, 135), (*fx, 52), 46, 16), "ports": ((-265, -95, 70), (-151, 0, 22), 48, 16)}, \
        {"standard": "12V-2x6 socket pitch 3.0 x 3.2 mm; slot contacts pitch 1.0 mm; 0.5, 0.8 and 1.27 mm chip pitches", "estimates": ["size, cover, fan places and blade count: approved PC", "motor, frame, fins, pipes, plates", "board layout, following the reference picture", "slot contacts on the board (in the approved PC they sit 22.5 mm further forward, in the riser)"]}
