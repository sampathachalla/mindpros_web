"""LCG06 film, version 2: the client network and the spiral. The tiles leave the board, ride a rail of light around the M, sector after sector,
and unwind back into the network map. Times come from ../story_spiral.json: `climb` = how far the first client is on the rail (in clients), `land` = signal on the board.
blender -b --factory-startup --python-exit-code 3 -P film06_spiral.py -- <out dir> all|1.2,4.4,.. W H SAMPLES     finished pictures are never drawn twice
blender -b --factory-startup --python-exit-code 3 -P film06_spiral.py -- <file.json> map                        every readable tile in every picture, for React"""
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import set06 as X                                                     # noqa: E402
from set06 import AMBER, BLUE, K, TEAL, VIOLET, empty, glow, wire     # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
STORY = json.loads((Path(__file__).resolve().parents[1] / "story_spiral.json").read_text())
FPS, STOP, SIGNAL = STORY["fps"], STORY["stops"], STORY["signal"]
LAND = STORY["land"]
FIRST = {"Government": 0, "Healthcare": 12, "Financial Services": 16, "Enterprise": 19}      # place of the sector's first client on the spiral
STEP, RISE, REACH, LOW, FRONT, BIG = 40, 25.6, 330, 110, 4.5, .72                           # degrees and mm per client, radius, height of the start (behind the M), clients from there to the front, tile scale
COUNT = round(STORY["dur"] * FPS)
COOL, DEEP = (.62, .80, 1), (.16, .50, .95)
ss, mix = K.ss, K.mix
# name, first column, columns, rows (y), colour, clients
DISTRICTS = (("Government", -815, 4, (530, 310, 90), BLUE, 12), ("Healthcare", -815, 4, (-190,), TEAL, 4),
             ("Financial Services", -138, 3, (-190,), AMBER, 3), ("Enterprise", 365, 6, (530, 310, 90, -130), VIOLET, 24))
PW, PH, TILE, CORE, RUN = 244, 154, .56, (0, 210), 1.3                  # panel size, tile scale, processor, seconds a signal needs
T0 = time.time()
PATH = K.track([list(k) for k in STORY["climb"]])


def climb(t):
    k = STORY["climb"]
    v = PATH(min(k[-1][0], max(k[0][0], t)))
    return v[0] if hasattr(v, "__len__") else v


def rail(q):
    """Angle from the front, radius, height at q clients from the start of the rail."""
    return (FRONT - q) * STEP, REACH, LOW + RISE * q


def polar(x, y):
    return math.degrees(math.atan2(x - CORE[0], CORE[1] - y)), math.hypot(x - CORE[0], y - CORE[1])


def put(a, r, z):
    a = math.radians(a)
    return Vector((CORE[0] + r * math.sin(a), CORE[1] - r * math.cos(a), z))


def nearest(a, b):
    """Angle a, whole turns added, closest to b."""
    return a + 360 * round((b - a) / 360)


def ride(t, n, home, land):
    """Place, turn and size of client n: standing at home, flying to the rail, on it, flying home again."""
    q = climb(t) - n
    stand = Euler((math.radians(72), 0, 0)).to_quaternion()
    if q <= -4 or t >= land:
        return home, stand, TILE
    a, r, z = rail(q)
    ha, hr = polar(home.x, home.y)
    there = Euler((math.radians(85), 0, math.radians(a))).to_quaternion()
    if t <= land - 1.6:
        w, up = ss(-3.2, 1.5, q), ss(-4, -1.2, q)
        p = put(mix(nearest(ha, 200), a, w), mix(hr, r, w), mix(home.z, max(z, LOW) + 100 * math.sin(math.pi * w), up))
        return p, stand.slerp(there, w), mix(TILE, BIG, w)
    w, down = ss(land - 1.6, land - .35, t), ss(land - 1.5, land, t)
    p = put(mix(a, nearest(ha, a), w), mix(r, hr, w), mix(z, home.z, down))
    return p, there.slerp(stand, w), mix(BIG, TILE, w)
MOVES = []                                                            # functions of the time


def light(rgb, k=.5):
    return tuple(mix(v, 1, k) for v in rgb)


def pane():
    """Tile glass: pale where the logo stands, sector glass below for the name. o.color = sector light, alpha = strength."""
    m = bpy.data.materials.new("N_pane")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, i = N["Principled BSDF"], N.new("ShaderNodeObjectInfo")
    for n, v in (("Transmission Weight", .92), ("Roughness", .20), ("IOR", 1.25), ("Coat Weight", .5), ("Coat Roughness", .04)):
        b.inputs[n].default_value = v
    c, d, r, e, on, x = (N.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "MapRange", "MapRange", "Math", "Mix"))
    r.interpolation_type, x.data_type, on.operation = "SMOOTHERSTEP", "RGBA", "MULTIPLY"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = -.52 * PH / 2 * X.MM, -.44 * PH / 2 * X.MM
    e.inputs["From Min"].default_value, e.inputs["From Max"].default_value = .05, .22
    x.inputs[7].default_value = (.80, .88, 1, 1)
    L.new(c.outputs["Object"], d.inputs[0])
    L.new(d.outputs["Y"], r.inputs["Value"])
    L.new(i.outputs["Alpha"], e.inputs["Value"])
    L.new(r.outputs[0], on.inputs[0])
    L.new(e.outputs[0], on.inputs[1])
    L.new(on.outputs[0], x.inputs[0])
    L.new(i.outputs["Color"], x.inputs[6])
    for n in ("Emission Color", "Base Color"):
        L.new(x.outputs[2], b.inputs[n])
    L.new(i.outputs["Alpha"], b.inputs["Emission Strength"])
    return m


def spot(at, rgb, watts, size):
    d = bpy.data.lights.new("spill", "POINT")
    d.energy, d.color, d.shadow_soft_size = watts, rgb, size * X.MM
    o = bpy.data.objects.new("spill", d)
    o.location = Vector(at) * X.MM
    o.visible_camera = o.visible_transmission = o.visible_glossy = False
    bpy.context.scene.collection.objects.link(o)
    return d


def cards(c, s, k, parent=None):
    x, y, z = c
    a = (s / 400) ** 2 * k
    L = [K.card((x + .2 * s, y + 1.5 * s, z + .9 * s), c, (1.9 * s, .16 * s), 7.5 * a, COOL), K.card((x + 1.4 * s, y + .1 * s, z + .7 * s), c, (.12 * s, 1.4 * s), 3.2 * a, COOL),
         K.card((x - 1.3 * s, y - .5 * s, z + 1.1 * s), c, (.2 * s, 1.3 * s), 2.4 * a, DEEP)]
    base = [(o.data, o.data.energy) for o in L]
    for o in L:
        o.parent = parent

    def level(v):
        for d, e in base:
            d.energy = e * v
    return level


def signal(b, pts, c, t0, long, n=4):
    """A route from the processor: copper first, then light that runs along it and stays; at the end one more pulse to everybody. Returns point -> time the light is there."""
    b.bundle(pts, n, 6.4, 3.2, (False, False), True)
    for i in range(n):
        w = wire("lit", [(*p, 1.1) for p in b.side(pts, (i - (n - 1) / 2) * 6.4)], .65, glow())
        k = .50 * (1 if i % 2 == 0 else .3)
        MOVES.append(lambda t, w=w, k=k: K.run(w, (t - t0) / long, 0, k, c))
    p1, p2 = (wire("pulse", [(*p, 1.8) for p in pts], 1.5, glow()) for _ in range(2))

    def pulses(t):
        for w, a, d in ((p1, t0, long), (p2, STOP["All"] - .9, RUN)):
            h = (t - a) / d * 1.16
            K.run(w, h, h - .16, 1.7, light(c, .45))
    MOVES.append(pulses)
    d = [0.]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))

    def when(x):
        """Time at which the light passes x on the last straight piece."""
        return t0 + long * (d[-2] + abs(x - pts[-2][0])) / d[-1]
    return when


def build():
    K.studio(floor=False, sky=.0025)
    X.load()
    b = X.Board(3700, 3400, 51, (100, 300))
    b.block(*CORE, 262, 262, 14)
    edge, m = K.rr(PW, PH, 13, k=8), pane()
    me, foot = K.prism_me(edge, 4, m, .5), K.box_me(96, 20, 13, X.M_gold(), 1.5)
    th, R, spots, signs = PH * TILE, random.Random(23), [], {}
    for name, x0, cols, rows, c, count in DISTRICTS:
        step, side, t0 = 138 if count == 3 else 150, -1 if x0 < -200 else 1 if x0 > 0 else 0, LAND[name]
        for r, y in enumerate(rows):
            line, far = y - 66, x0 + (0 if side < 0 else cols - 1) * step
            if side:
                gate = CORE[1] + 75 - 50 * r if len(rows) > 1 else CORE[1] - 100
                bend = 160 + 14 * r
                when = signal(b, [(side * 128, gate), (side * bend, gate), (side * (bend + min(60, abs(line - gate))), line), (far + side * 24, line)], c, t0 + .12 * r, RUN)
            else:
                signal(b, [(0, CORE[1] - 130), (0, line + 40), (0, line)], c, t0, .7, 6)
                two = [signal(b, [(0, line), (s * 90, line), (s * 178, line)], c, t0 + .65, .7) for s in (-1, 1)]
                when = lambda x, two=two, t0=t0: t0 + .65 + .7 * abs(x) / 178
            for q in range(cols):
                x = x0 + q * step
                b.block(x, y - 22, 146, 104, 0)
                spots.append((name, r * cols + q, x, y, c, when(x) + .08))
        lo, hi = Vector((x0 - 84, rows[-1] - 92)), Vector((x0 + (cols - 1) * step + 84, rows[0] + 62))
        ring = [(u + (lo.x + hi.x) / 2, v + (lo.y + hi.y) / 2) for u, v in K.rr(*(hi - lo), 26, k=8)]
        w = wire("border", [(*p, 1.) for p in ring + ring[:1]], 1.4, glow())
        dots = X.beads("border_light", [((*R.choice(ring), 4), R.choice((1.2, 1.8))) for _ in range(14)], light(c, .3), 1.6)
        MOVES.append(lambda t, w=w, dots=dots, c=c, t0=t0: (K.show(w, mix(.12, .85, ss(t0 + .3, t0 + 1.3, t)), c), K.show(dots, 1.6 * ss(t0 + .5, t0 + 1.4, t))))
        signs[name] = [round(x0 - PW * TILE / 2), rows[0] + 34, round(th + 34)]
    X.group(("n3_base", "n3_lid", "n3_leads"), (*CORE, 0))
    b.scatter(420, 1000)
    b.done()
    tiles = []
    for name, i, x, y, c, on in spots:
        K.obj("foot", foot, None, None, (x, y, 0))
        n, home = FIRST[name] + i, Vector((x, y + 12, 15 + th / 2))
        e = empty("client", None, tuple(home))
        e.rotation_mode = "QUATERNION"
        o = K.obj("tile", me, None, e)
        rim = K.tube("rim", [(*q, 2) for q in edge] + [(*edge[0], 2)], .9, glow(), e)
        drop = wire("drop", [(x, y - 66, 1.2), (x, y - 11, 1.2)], 1.3, glow())
        dots = X.beads("arrive", [((x + R.gauss(0, 26), y - R.uniform(16, 70), abs(R.gauss(4, 9)) + 2), R.choice((.6, .9, 1.3))) for _ in range(7)], light(c, .25), 1.8)
        lamp = spot((x, y - 40, 24), c, .06, 10) if i % 2 == 0 else None

        def pose(t, e=e, o=o, rim=rim, drop=drop, dots=dots, lamp=lamp, c=c, on=on, n=n, home=home):
            p, turn, size = ride(t, n, home, on)
            e.location, e.rotation_quaternion, e.scale = p * X.MM, turn, (size,) * 3
            k, f, g = ss(.2, 1.6, climb(t) - n), ss(on, on + .18, t) * (1 - ss(on + .2, on + .9, t)), ss(on, on + .4, t)      # lit on the rail; flash on landing
            o.color = (*(v * .30 for v in c), mix(.03, .27, k) + .10 * f)
            rim.color = (*c, mix(.24, 1.5, k) + 1.6 * f)
            K.run(drop, (t - on + .12) / .12, 0, .8 + 1.5 * f, c)
            K.show(dots, 1.8 * g)
            if lamp:
                lamp.energy = .06 * g + .06 * f
        MOVES.append(pose)
        tiles.append({"sector": name, "i": i, "n": n, "e": e})
    spiral_rail()
    X.weave((CORE[0], CORE[1] + 20, 24), .55, True)
    for p, c, w in (((-110, 180, 150), TEAL, .25), ((110, 180, 150), VIOLET, .35)):
        spot(p, c, w, 30)
    X.dust((-1300, 1500, -500, 1500, 90, 700), 300)
    X.haze()
    views()
    return tiles, signs


def spiral_rail():
    """The rail: a fine line of copper light, and on it the signal of every sector that carries its clients up."""
    long, start = 49, -1
    path = [put(rail(q)[0], REACH, LOW + RISE * q - 72) for q in (start + i / 8 for i in range((long - start) * 8 + 1))]
    path = [(*p[:2], max(3, p[2])) for p in path]
    base = wire("rail", path, .8, glow())
    last = STORY["climb"][-1][0]

    def dim(t):
        out = 1 - ss(last + .1, last + 1.3, t)
        K.run(base, (climb(t) + 2 - start) / (long - start), 0, .30 * out, (.45, .62, 1))
        return out
    MOVES.append(dim)
    for name, _, _, _, c, count in DISTRICTS:
        w, top = wire("rail_light", path, 1.7, glow()), wire("rail_head", path, 2.4, glow())

        def pose(t, w=w, top=top, c=c, a=FIRST[name], count=count):
            s, out = climb(t), 1 - ss(last + .1, last + 1.3, t)
            f = lambda q: (q - start) / (long - start)
            K.run(w, f(s - a + .5), f(s - a - count + .5), 1.15 * out, c)
            K.run(top, f(s - a + .7), f(s - a - .4), 2.4 * out, light(c, .5))
        MOVES.append(pose)
    R = random.Random(5)                                                  # particles that rise inside the spiral
    for j, (_, _, _, _, c, _) in enumerate(DISTRICTS):
        o = X.beads("rise", [(put(R.random() * 360, R.uniform(60, 270), R.uniform(60, 1500)), R.choice((.7, 1., 1.6, 2.2))) for _ in range(90)], light(c, .2), 1.4)
        MOVES.append(lambda t, o=o, j=j: (K.show(o, 1.4 * ss(2, 3.5, t) * (1 - ss(last, last + 2, t))), setattr(o, "location", Vector((0, 0, 26 * climb(t) * (.3 + .1 * j) - 200)) * X.MM)))


def views():
    """One camera move with a rest at every stop. The text stands left; right for Financial Services and Enterprise, where the left is full."""
    V = [("Intro", (60, -650, 450), (0, 215, 96), 30, 5.6, (0, 150, 90), -.15, (0, 200))]
    for name, x, z, up in (("Government", 70, 470, 285), ("Healthcare", -40, 440, 275), ("Financial Services", -90, 450, 280), ("Enterprise", 60, 520, 310)):
        V.append((name, (x, -1300, z), (0, 210, up), 26.5, 9, (0, -100, 240), -.15, (0, 210)))
    V.append(("All", (150, -2560, 1430), (150, 205, 30), 25, 16, (150, 100, 50), 0, (150, 200)))
    keys, shift, place = [], [], []
    for name, *v, sh, at in V:
        for d in (-.12, .12):
            keys.append((STOP[name] + d, *v))
        shift.append((STOP[name], sh))
        place.append((STOP[name], at))
    keys.insert(-2, (STORY["climb"][-1][0], (260, -3150, 1080), (60, 210, 655), 26.5, 16, (0, 0, 640)))      # the whole spiral
    shift.insert(-1, (STORY["signal"]["All"] - .6, -.15))
    first = V[0]
    keys.insert(0, (0, (120, -720, 520), *first[2:6]))
    go = K.camera(keys, 0)
    root = empty("light_place")
    near, wide = cards((0, 0, 40), 700, .30, root), cards((100, 200, 40), 1100, .34)

    def pose(t):
        go(t)
        bpy.context.scene.camera.data.shift_x = K.key(t, *shift)
        root.location = Vector((*K.key(t, *place), K.key(t, (STOP["Intro"], 0), (STOP["Government"], 240), (STORY["climb"][-1][0], 300), (STOP["All"], 0)))) * X.MM
        g = ss(STORY["climb"][-1][0] + .9, STOP["All"] - 1.1, t)
        near((1 - g) * (1 - .85 * ss(STOP["Enterprise"] - 3, STOP["Enterprise"] + 2, t)))
        wide(g)
    MOVES.append(pose)


def pose(t):
    for f in MOVES:
        f(t)


tiles, signs = build()
S = bpy.context.scene


def inside(p, quad):
    s = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(quad, quad[1:] + quad[:1])]
    return min(s) > 0 or max(s) < 0


if A[1] == "map":
    shots, names = [], []
    for n in range(COUNT):
        t = n / FPS
        pose(t)
        bpy.context.view_layer.update()
        c = S.camera
        m = c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1280, y=720) @ c.matrix_world.inverted()

        def seen(v):
            x, y, w = (m[r].xyz.dot(v) + m[r].w for r in (0, 1, 3))
            return (x / w + 1) / 2, (1 - y / w) / 2, w
        quads = []
        for q in tiles:
            M = q["e"].matrix_world
            quads.append([seen(M @ (Vector((u * PW / 2, w * PH / 2, 4)) * X.MM)) for u, w in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
        out = []
        for i, (q, z) in enumerate(zip(tiles, quads)):
            M, k = q["e"].matrix_world, ss(.4, 1.6, climb(t) - q["n"])
            face = M.to_3x3().col[2].normalized().dot((c.matrix_world.translation - M.translation).normalized())
            k *= ss(.22, .5, face)
            if k < .01 or min(p[2] for p in z) <= 0 or max(p[0] for p in z) < 0 or min(p[0] for p in z) > 1 or max(p[1] for p in z) < 0 or min(p[1] for p in z) > 1:
                continue
            mid = sum(p[2] for p in z) / 4
            front = [o for j, o in enumerate(quads) if j != i and sum(p[2] for p in o) / 4 < mid and min(p[2] for p in o) > 0]

            def free(u0, u1, v0, v1):
                """Share of a part of the tile that no nearer tile covers."""
                P = [seen(M @ (Vector(((u0 + (u1 - u0) * a / 6 - .5) * PW, (.5 - v0 - (v1 - v0) * b / 3) * PH, 4)) * X.MM)) for a in range(7) for b in range(4)]
                return sum(not any(inside(p, o) for o in front) for p in P) / len(P)
            logo, name = k * ss(.80, .97, free(.12, .88, .12, .62)), k * ss(.80, .97, free(.08, .92, .78, .95))
            if max(logo, name) < .01:
                continue
            a, b, _, d = z                                            # upper edge and left edge of the face, homogeneous, upper left corner = 1
            row = [a[0], a[1]]
            for e in (b, d):
                w = e[2] / a[2]
                row += [e[0] * w, e[1] * w, w]
            out.append([i, round(logo * 100), round(name * 100), *(round(v * 1e4) for v in row)])
        shots.append(out)
        names.append({k: [round(v, 4) for v in seen(Vector(p) * X.MM)[:2]] for k, p in signs.items()} if t > STOP["All"] - .8 else None)
    Path(A[0]).write_text(json.dumps({"tiles": [{"sector": q["sector"], "i": q["i"]} for q in tiles], "signs": names, "shots": shots}, separators=(",", ":")))
    print("DONE map", len(tiles), "tiles", len(shots), "pictures", "most at once", max(map(len, shots)))
    sys.exit(0)
K.setup(*map(int, A[2:5]))
X.bloom()
S.cycles.transparent_max_bounces = 24
OUT = Path(A[0])
OUT.mkdir(parents=True, exist_ok=True)
for n in range(COUNT) if A[1] == "all" else [round(float(v) * FPS) for v in A[1].split(",")]:
    p = OUT / f"f_{n:05}.png"
    if p.exists():
        continue
    t = time.time()
    pose(n / FPS)
    S.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {n} {time.time() - t:.1f}s", flush=True)
print("DONE film", round(time.time() - T0), "s")
