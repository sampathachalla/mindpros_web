"""LCG08 look test: five stills (LCG08.md section 11, step 2).
blender -b --factory-startup --python-exit-code 3 -P stills08.py -- <shot> check
blender -b --factory-startup --python-exit-code 3 -P stills08.py -- <shot> <out.png> <width> <height> <samples> [CPU]
Shots: lens owner overview respect vault. "check" renders nothing: it reports the framing and parts that cut into each other."""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import set08 as X                                                     # noqa: E402
from set08 import K, card, empty                                      # noqa: E402

COOL, BLUE, WARM = (.62, .80, 1), (.22, .45, 1), (1, .66, .30)
A = sys.argv[sys.argv.index("--") + 1:]
SHOT = A[0]
T0 = time.time()


def light(k):
    """One control for the whole light level of a shot."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            o.data.energy *= k


def focus_light(deg):
    """Narrow beams: the subject is lit, its neighbours fall into the dark."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            o.data.spread = math.radians(deg)


def studio():
    K.studio(floor=False, sky=.002)
    K.obj("floor", K.box_me(9000, 9000, 20, X.FLOOR(), 0, z0=-20))


def cam(pos, aim, angle, stop, focus=None, shift=-.15):
    K.camera([(0, pos, aim, angle, stop, focus or aim), (1, pos, aim, angle, stop, focus or aim)], shift)(0)


def lens():
    K.studio(floor=False, sky=.003)
    X.load("WEB-01_v001")
    X.webcam(1., (0, 0, 0), (90, 0, -80))
    c = (0, 0, 0)
    card((-210, -150, 170), c, (34, 300), 1.5)                        # neutral, front left
    card((40, 230, 150), c, (460, 22), 5.0, COOL)                     # long rim from behind
    card((230, -40, 60), c, (24, 260), 2.2, COOL)
    card((0, -60, 270), c, (330, 30), 1.6, COOL)
    card((-20, -190, -120), c, (300, 16), .7, BLUE)
    card((-230, -200, 60), (-90, -20, 0), (7, 160), .55, WARM)       # the one gold reflection
    card((-300, 235, 70), (-40, 0, 0), (90, 240), .9, COOL)          # mirrored in the glass and on the ribbed face
    X.calm_glass(card((190, 300, -70), (0, 0, 0), (420, 300), 1.1, (.20, .34, 1)))        # the one thing seen through the glass
    cam((-205, -330, 100), (-3, 0, -11), 21, 14, (-52, -18, 0), 0)
    return ["w1_lip", "w1_shell", "lens_1", "w1_board"]


def lensclose():
    r = lens()
    cam((-205, -330, 100), (-38, -7, 0), 8, 14, (-50, -9, 0), 0)
    return r


def owner():
    studio()
    X.load("WEB-03_v001")
    X.desk()
    c = (30, -15, 10)
    card((-230, -190, 270), c, (90, 330), 5.2)
    card((60, 320, 210), c, (460, 40), 6, COOL)
    card((330, -30, 130), c, (36, 330), 4.6, COOL)
    card((20, 30, 420), c, (300, 160), 2.6, BLUE)
    card((150, -120, 70), (45, -30, 20), (14, 60), .55, WARM)
    light(.40)
    cam((-30, -188, 206), (22, 3, 17), 33, 14, (44, -30, 14), -.10)
    return ["w3_stamp_head", "blueprint", "badge", "w3_arm_base"]


def overview():
    K.studio(floor=False, sky=.004)
    X.load("WEB-03_v001", "WEB-05_v001")
    X.observatory()
    c = (0, 0, 20)
    card((-520, -420, 640), c, (180, 700), 20)
    card((0, 330, 520), c, (900, 70), 26, COOL)
    card((560, -160, 330), c, (60, 700), 13, COOL)
    card((0, 0, 900), c, (700, 500), 9, BLUE)
    card((0, 250, 150), (0, 430, 150), (700, 60), 3.5, BLUE)          # wall behind
    card((-60, -260, 120), (0, 30, 40), (20, 120), 1.1, WARM)
    light(.42)
    cam((0, -800, 600), (0, -8, 18), 23, 13, (0, -40, 25), 0)
    return ["values", "areas", "archive", "feeder", "desk", "w3_badge_card", "w5c_head"]


def respect():
    studio()
    X.load("WEB-05_v001")
    p = X.P("w5_plate", at=(26, 0, 0))
    p.parent = None
    X.clarity(None, (-52, 0, 1.6))
    r = X.respect(None, (0, 0, 1.6))
    X.growth(None, (52, 0, 1.6))
    c = (0, 0, 20)
    card((-120, -110, 130), c, (34, 170), 1.5)
    card((20, 150, 105), c, (260, 20), 2.3, COOL)
    card((150, -30, 60), c, (16, 170), 1.1, COOL)
    card((0, 0, 200), c, (160, 80), .7, BLUE)
    card((-60, -120, 34), (0, 0, 24), (6, 50), .22, WARM)
    light(.085)
    X.feature([r["root"]], .16)
    K.MATS["F_lightbox"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .06
    focus_light(42)
    cam((-36, -150, 62), (0, 0, 21), 21, 16, (0, 0, 22), -.14)
    return ["w5b_panel", "w5b_tab", "lock_light"]


def vault():
    studio()
    X.load("WEB-05_v001")
    X.P("w6_housing", at=(-86, 0, 0))
    X.delivery(None, (-43, 0, 1.6))
    X.security(None, (0, 0, 1.6))
    c = (0, 0, 22)
    card((-120, -120, 120), c, (34, 170), 1.5)
    card((20, 150, 105), c, (260, 20), 2.3, COOL)
    card((150, -40, 60), c, (16, 170), 1.2, COOL)
    card((0, 0, 200), c, (160, 80), .7, BLUE)
    light(.10)
    focus_light(42)
    cam((-40, -150, 58), (0, 0, 23), 21, 16, (0, -8, 22), -.14)
    return ["w6e_body", "w6e_door", "w6e_card", "w6e_reader"]


marks = {"lens": lens, "lensclose": lensclose, "owner": owner, "overview": overview, "respect": respect, "vault": vault}[SHOT]()
bpy.context.view_layer.update()
S = bpy.context.scene

if A[1] == "check":
    dg = bpy.context.evaluated_depsgraph_get()
    frame = {}
    G = []
    for o in S.objects:
        if o.type not in ("MESH", "CURVE") or o.name.startswith(("floor", "wall", "path", "txt")):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        vs = [e.matrix_world @ v.co for v in me.vertices]
        if vs:
            lo, hi = [Vector([f(v[i] for v in vs) for i in range(3)]) for f in (min, max)]
            G.append((o.name, vs, [tuple(p.vertices) for p in me.polygons], lo, hi))
        e.to_mesh_clear()
    for n in marks:
        os_ = [o for o in S.objects if o.name == n]
        for o in os_:
            names = {o.name} | {c.name for c in o.children_recursive}
            pts = [v for g in G if g[0] in names for v in (Vector((x, y, z)) for x in (g[3].x, g[4].x) for y in (g[3].y, g[4].y) for z in (g[3].z, g[4].z))]
            q = K.seen(pts)
            frame[n] = [round(f(p[i] for p in q), 2) for f in (min, max) for i in (0, 1)]
    trees, cuts = {}, []

    def tree(i):
        if i not in trees:
            trees[i] = BVHTree.FromPolygons(G[i][1], G[i][2])
        return trees[i]

    def deep(i, j):
        """Greatest depth in mm of corners of i inside j."""
        _, vs, _, _, _ = G[i]
        lo, hi, t, best = G[j][3], G[j][4], tree(j), 0
        d = Vector((.0131, .0171, 1)).normalized()
        for v in vs[::max(1, len(vs) // 1200)]:
            if all(lo[k] < v[k] < hi[k] for k in range(3)):
                n = t.find_nearest(v)
                if n[3] and n[3] * 1000 > max(best, .12):
                    k, p = 0, v.copy()
                    while k < 80:
                        h = t.ray_cast(p, d)
                        if h[0] is None:
                            break
                        k, p = k + 1, h[0] + d * 1e-7
                    if k % 2:
                        best = n[3] * 1000
        return best
    seen = set()
    for i in range(len(G)):
        for j in range(i + 1, len(G)):
            a, b = G[i], G[j]
            if any(a[3][k] > b[4][k] or b[3][k] > a[4][k] for k in range(3)):
                continue
            pair = tuple(sorted((a[0].split(".")[0], b[0].split(".")[0])))
            if pair in seen or not tree(i).overlap(tree(j)):
                continue
            d = max(deep(i, j), deep(j, i))
            if d > .12:
                seen.add(pair)
                cuts.append((*pair, round(d, 2)))
    print("CHECK", SHOT, json.dumps({"objects": len(G), "faces": sum(len(g[2]) for g in G), "frame_x0_y0_x1_y1": frame, "seconds": round(time.time() - T0, 1)}))
    for c in sorted(cuts, key=lambda c: -c[2]):
        print("CUT", SHOT, *c)
else:
    out, w, h, n = A[1], int(A[2]), int(A[3]), int(A[4])
    if Path(out).exists():
        sys.exit(f"ERROR refusing to overwrite {out}")
    K.setup(w, h, n)
    if "CPU" in A:
        S.cycles.device, S.cycles.denoiser = "CPU", "OPENIMAGEDENOISE"
    S.render.use_persistent_data = False
    S.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("DONE", SHOT, f"{time.time() - T0:.0f} s")
