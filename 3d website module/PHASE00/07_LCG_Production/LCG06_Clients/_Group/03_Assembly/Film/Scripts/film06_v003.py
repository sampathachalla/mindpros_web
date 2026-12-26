"""LCG06 film, version 3: the MindPROS logo, the company figures, the delivery context, then the client spiral and the network map. The tiles leave the board, ride a rail of light around the logo, sector after sector,
and unwind back into the network map. Times come from ../story_v003.json: `climb` = how far the first client is on the rail (in clients), `land` = signal on the board.
blender -b --factory-startup --python-exit-code 3 -P film06_v003.py -- <out dir> all|1.2,4.4,.. W H SAMPLES     finished pictures are never drawn twice
blender -b --factory-startup --python-exit-code 3 -P film06_v003.py -- <file.json> map                        every readable tile in every picture, for React"""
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
STORY = json.loads((Path(__file__).resolve().parents[1] / "story_v003.json").read_text())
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
RISEN = STORY["climb"][0][0]                                           # the first tile leaves the board
BACK = 1250                                                           # row of the three stations of the delivery context, behind the clients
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
    stations(b)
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
    sign()
    figures()
    for p, c, w in (((-150, 150, 150), (.30, .62, 1), .22), ((150, 150, 150), (.30, .62, 1), .22)):
        spot(p, c, w, 30)
    X.dust((-1300, 1500, -500, 1500, 90, 700), 300)
    X.haze()
    views()
    return tiles, signs


def calm(t):
    """The stations step back when the clients come."""
    return 1 - .8 * ss(RISEN + 1.2, RISEN + 3.2, t)


def route(b, pts, c, t0, long, n=4, k=.55):
    """Copper on the board, then light that runs along it and stays."""
    b.bundle(pts, n, 6.4, 3.2, (False, False), True)
    for i in range(n):
        q = c[i % len(c)] if isinstance(c[0], tuple) else c
        w = wire("lit", [(*p, 1.1) for p in b.side(pts, (i - (n - 1) / 2) * 6.4)], .7, glow())
        MOVES.append(lambda t, w=w, q=q: K.run(w, (t - t0) / long, 0, k * calm(t), q))
    p = wire("pulse", [(*p, 1.8) for p in pts], 1.6, glow())
    q = c[1] if isinstance(c[0], tuple) else c
    MOVES.append(lambda t: K.run(p, (t - t0) / long * 1.2, (t - t0) / long * 1.2 - .2, 1.8, light(q, .45)))


def frame(x, y, w, d, c, t0, z=1.2):
    """Line of light around a part that wakes at t0."""
    ring = [(x + u, y + v) for u, v in K.rr(w, d, 12, k=6)]
    o = wire("frame", [(*p, z) for p in ring + ring[:1]], 1.2, glow())
    dots = X.beads("awake", [((x + math.cos(a) * w * .42, y + math.sin(a) * d * .42, 16 + 9 * h), 1.1 + .5 * (h % 2)) for h in range(7) for a in (h * 2.4,)], light(c, .3), 2)
    MOVES.append(lambda t: (K.show(o, mix(.05, 1.0, ss(t0, t0 + .35, t)) * calm(t) + 1.6 * ss(t0, t0 + .15, t) * (1 - ss(t0 + .15, t0 + .7, t)), c), K.show(dots, 2 * calm(t) * ss(t0, t0 + .4, t))))
    lamp = spot((x, y, 40), c, .1, 12)

    def pose(t):
        lamp.energy = .10 * calm(t) * ss(t0, t0 + .4, t)
    MOVES.append(pose)


def stations(b):
    """Delivery context: a switch with three routes, the shield with three rings, an array of nine modules. All behind the clients."""
    sx, hx, mx, s = -700, 0, 700, STOP
    # public sector: one signal in, three routes out (federal, state, local)
    t0 = s["Public"] - 1.9
    b.block(sx, BACK, 262, 262, 8)
    X.group(("n3_base", "n3_lid", "n3_leads"), (sx, BACK, 0))
    route(b, [(sx - 420, BACK + 60), (sx - 132, BACK + 60)], BLUE, t0, .5, 5)
    frame(sx, BACK, 262, 262, BLUE, t0 + .4)
    for q, (dx, dy, gate) in enumerate(((-165, -235, -60), (0, -265, 0), (165, -235, 60))):
        x, y = sx + dx, BACK + dy
        b.block(x, y - 20, 150, 160, 4)
        X.group(("n2_chip", "n2_chip_leads"), (x, y, 0))
        a = t0 + .6 + .3 * q
        path = [(sx, BACK - 132), (sx, y + 52)] if not dx else [(sx + gate, BACK - 132), (sx + gate, BACK - 160), (x, BACK - 160 - abs(x - sx - gate) * .12), (x, y + 52)]
        route(b, path, BLUE, a, .45, 3, .8)
        frame(x, y, 116, 116, light(BLUE, .15), a + .4)
    # regulated operations: the shield
    t0 = s["Regulated"] - 1.7
    b.block(hx, BACK, 470, 270, 10)
    route(b, [(hx - 520, BACK), (hx - 226, BACK)], TEAL, t0, .5, 5)
    route(b, [(hx + 226, BACK), (hx + 520, BACK)], TEAL, t0 + 1.5, .5, 5)
    e = empty("shield", None, (hx, BACK, 0))
    for n in ("n6_wall", "n6_lid", "n6_collar", "n6_bed"):
        X.P(n, e)
    cover, rings = X.P("n6_cover", e, (0, -69, 136)), []
    for x, n, off in ((-108, "n6_ring_a", 75), (0, "n6_ring_b", -110), (108, "n6_ring_a", 140)):
        X.P("n6_post", e, (x, 0, 0))
        g = empty("ring", e, (x, 0, 75))
        X.P(n, g)
        X.P("n6_ring_teeth", g)
        rings.append((g, off))
    shield = [o for o in e.children_recursive if o.type == "MESH"]
    beam = K.tube("signal", [(hx - 420, BACK, 75), (hx + 420, BACK, 75)], 1.5, glow())
    strands = [wire("strand", [(hx - 420 + 8.4 * i, BACK + 9 * math.cos(a + i * .09), 75 + 9 * math.sin(a + i * .09)) for i in range(101)], .5, glow()) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
    wave = wire("wave", [(0, 32 * math.cos(q * math.pi / 60), 32 * math.sin(q * math.pi / 60)) for q in range(121)], .9, glow())
    inner = [spot((hx + x, BACK - 6, 75), TEAL, .055, 8) for x in (-160, -54, 54, 160)]
    strip = K.card((hx + 40, BACK - 120, 128), (hx, BACK + 30, 60), (330, 14), .5, COOL)

    def pose(t, t0=t0):
        o = ss(t0 - .2, t0 + .5, t) * (1 - ss(s["Regulated"] + .5, s["Regulated"] + 1.1, t))      # the front half slides away and closes again
        cover.location = Vector((0, mix(-69, -132, o), mix(136, 156, o))) * X.MM
        cover.rotation_euler.x = math.radians(-24 * o)
        turn = 1 - K.key(t, (t0 + .3, 0.), (t0 + 1.0, 1.))                       # the rings line up, only then the signal passes
        for g, off in rings:
            g.rotation_euler = (math.radians(off * turn), 0, math.radians(off * .5 * turn))
        h = (t - t0) / 1.9
        h = min(h, .30) if t < t0 + 1.05 else mix(.30, 1.02, ss(t0 + 1.05, t0 + 1.6, t))
        K.run(beam, h, 0, 1.5 * calm(t), TEAL)
        for q in strands:
            K.run(q, h, 0, 1.0 * calm(t), TEAL)
        w = ss(t0 + .5, t0 + 1.1, t)
        wave.location = Vector((hx + mix(-170, 170, w), BACK, 75)) * X.MM
        K.show(wave, 1.3 * math.sin(math.pi * w), TEAL)
        for i, d in enumerate(inner):
            d.energy = .055 * calm(t) * ss(.18 + .16 * i, .3 + .16 * i, h)
        strip.data.energy = .5 * ss(t0 - .6, t0, t)
        for q in shield:                                              # not behind the logo in the introduction
            q.hide_render = t < STOP["Figures"] + .2
    MOVES.append(pose)
    # scaled teams: one module, its neighbours, the whole array
    t0 = s["Scaled"] - 1.5
    for i in range(-1, 2):
        for j in range(-1, 2):
            x, y, a = mx + 150 * i, BACK + 140 * j, t0 + .38 * (abs(i) + abs(j)) + .08 * (i + 1)
            b.block(x, y, 100, 100, 2)
            X.group(("n2_chip", "n2_chip_leads"), (x, y, 0))
            frame(x, y, 114, 114, (VIOLET, BLUE, TEAL)[(i + j) % 3], a)
            if i < 1:
                route(b, [(x + 50, y), (x + 100, y)], VIOLET, a + .2, .3, 5, .8)
            if j < 1:
                route(b, [(x, y + 50), (x, y + 90)], BLUE, a + .2, .3, 5, .8)
    # all three streams meet and run to the processor, in the four sector colours
    route(b, [(mx, BACK - 210), (mx - 60, BACK - 270), (60, BACK - 270), (0, BACK - 330), (0, CORE[1] + 134)], (BLUE, TEAL, AMBER, VIOLET), s["Scaled"] + .3, 1.6, 4, .8)


def only_tie(me):
    """Leaves the two blue wings and the tie; the letters go. Sizes in metres, sign 12 m wide, then centred on the tie."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    todo, drop = set(bm.verts), []
    while todo:
        part, edge = set(), [todo.pop()]
        while edge:
            v = edge.pop()
            part.add(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in todo:
                    todo.discard(w)
                    edge.append(w)
        x0, x1, y0, y1 = (f(v.co[i] for v in part) for i in (0, 1) for f in (min, max))
        wing, tie = y0 > .3 and x0 > -5 and x1 < -2, x0 > -4.4 and x1 < -2.6 and y1 - y0 > 2.5
        if not (wing or tie):
            drop += part
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    if bm.verts:
        print("SIGN", me.name, [round(f(v.co[i] for v in bm.verts), 2) for i in (0, 1) for f in (min, max)])
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(3.49, -.03, 0))
    bm.to_mesh(me)
    bm.free()


def sign():
    """The tie of the approved MindPROS wall sign (AST-014, from LCG07 build_logo.py), without the letters (owner, 2026-12-26), over the processor. In the spiral it rises between the rows of clients."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[1] / "Art/mindpros_sign.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = empty("mindpros", None, (*CORE, 0))
    looks = {"logo_white": K.mat("S_white", (.86, .89, .93), .35, 0, .05, .04, coat=.4, emit=.42), "logo_blue": K.mat("S_blue", (.0, .33, .84), .32, 0, .05, .04, coat=.5, emit=.75),
             "logo_silver": K.mat("S_silver", (.62, .67, .74), .28, 0, .05, .04, coat=.4, emit=.30), "logo_glow": glow()}
    for o in new:
        n = o.name.split(".")[0]
        if o.type == "MESH" and n in looks:
            me = o.data.copy()
            me.transform(o.matrix_world)
            only_tie(me)
            if not me.vertices:
                continue
            me.materials.clear()
            me.materials.append(looks[n])
            p = bpy.data.objects.new("sign", me)
            bpy.context.scene.collection.objects.link(p)
            p.parent, p.rotation_euler, p.scale = root, (math.pi / 2, 0, 0), (270 / 4463,) * 3
            if n == "logo_glow":
                p.color = (.04, .36, 1, 1.5)
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    R = random.Random(8)
    links = [wire("feed", X.smooth([(x, CORE[1] - 4, 26), (x * .5, CORE[1] + R.uniform(-14, 14), 36), (x * .05, CORE[1], 50)], 14), .5, glow()) for x in (R.uniform(-75, 75) for _ in range(36))]
    last = STORY["climb"][-1][0]

    def pose(t):
        up = ss(RISEN + .2, RISEN + 2.4, t) * (1 - ss(last + .3, last + 2.4, t))
        root.location = Vector((*CORE, mix(182, 290, up))) * X.MM
        root.scale = (mix(1, .56, up),) * 3
        for i, w in enumerate(links):
            K.show(w, .5 * (1 - ss(0, .15, up)) * (.7 + .3 * math.sin(t * 2.2 + i)), (TEAL, BLUE, VIOLET, AMBER)[i % 4])
    MOVES.append(pose)


FIGURES = {"Years": ("14+", -405), "Enterprises": ("100+", -45), "Organizations": ("100+", 365)}


def figures():
    """Company statistics: one set of particles that rises from the logo and forms 14+, 100+, 100+ and all three."""
    import numpy as np
    R, N, base = random.Random(12), 1250, 330
    y = CORE[1]

    def word(text, height, x0=0., z0=base, deep=9., seed=5):
        pts = X.words(text, height, 9000, seed)
        half = max(abs(p[0]) for p in pts)
        sets = [[], [], []]
        for x, z, _ in pts:
            u = (x / half + 1) / 2
            sets[(0 if u < .36 else 1 if u < .62 else 2) if R.random() > .12 else R.randrange(3)].append((x0 + x, y + R.gauss(0, deep), z0 + z))
        return sets, pts
    pick = lambda s: [s[R.randrange(len(s))] for _ in range(N)]
    a, b, c = word("14+", 215), word("100+", 200, seed=6), word("100+", 235, deep=14, seed=7)
    three = [[p for s in word(w, 120, x, 355, 7, 8 + i)[0] for p in s] for i, (w, x) in enumerate(FIGURES.values())]
    shapes = {"logo": [[(R.uniform(-60, 60), y - 12, R.uniform(70, 300)) for _ in range(N)] for _ in range(3)], "a": [pick(s) for s in a[0]], "b": [pick(s) for s in b[0]], "c": [pick(s) for s in c[0]], "d": [pick(s) for s in three],
              "cloud": [[(R.gauss(0, 210), y + R.gauss(0, 90), 420 + R.gauss(0, 75)) for _ in range(N)] for _ in range(3)], "way": []}
    for j in range(3):                                                # three streams that flow on to the first station
        path = X.smooth([(FIGURES[list(FIGURES)[j]][1], y, 410), (-200 + 60 * j, y + 260, 520), (-480 + 40 * j, y + 640, 330), (-700, BACK, 40)], 200)
        shapes["way"].append([tuple(path[int(199 * (.12 + .88 * R.random()))] + Vector((R.gauss(0, 9), R.gauss(0, 9), R.gauss(0, 9)))) for _ in range(N)])
    objs = []
    for j, col in enumerate(((.03, .85, .66), (.06, .30, 1), (.42, .14, 1))):
        o = X.beads("figure", [(p, R.choice((1.0, 1.3, 1.6, 1.9))) for p in shapes["logo"][j]], col, 1, 1)
        me = o.data
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(N, -1, 3)
        o.shape_key_add(name="Basis")
        for name in ("a", "b", "c", "d", "cloud", "way"):
            key = o.shape_key_add(name=name, from_mix=False)
            step = (np.array(shapes[name][j]) - np.array(shapes["logo"][j])) * X.MM
            key.data.foreach_set("co", (v + step[:, None, :]).ravel())
        objs.append(o)
    beat = [("a", 2.3, 3.5), ("b", 4.2, 5.3), ("c", 6.0, 7.1), ("d", 7.8, 8.9), ("way", 9.7, 11.3)]

    def pose(t):
        w = dict.fromkeys("abcd", 0.) | {"way": 0., "cloud": 0.}
        now = None
        for name, t0, t1 in beat:
            p = K.key(t, (t0, 0.), (t1, 1.))
            if p <= 0:
                break
            if now:
                w[now] = 1 - p
            w[name], now = p, name
            w["cloud"] = (.55 if name != "way" else .1) * math.sin(math.pi * p)
        for n in w:
            if n != "cloud":
                w[n] *= 1 - w["cloud"]
        k = ss(2.0, 2.7, t) * (1 - ss(10.7, 11.7, t))
        for o in objs:
            for n, q in w.items():
                o.data.shape_keys.key_blocks[n].value = q
            K.show(o, .85 * k)
    MOVES.append(pose)
    # fine links: from the logo up to the figure, and from places all over the board
    for (_, pts), t0, t1, z, far in ((a, 3.2, 4.3, base, 0), (b, 5.0, 6.1, base, 26), (c, 6.8, 7.9, base, 60)):
        low = [(p[0], p[1]) for p in pts if p[1] < 12]
        for j, col in enumerate((TEAL, BLUE, VIOLET)):
            lines = []
            for _ in range(20):
                x, h = R.choice(low)
                lines.append(X.smooth([(x * .16, y, 292), (x * .6, y - 6, 306), (x, y, z + h)], 16))
            ends = []
            for _ in range(far // 3):
                x, h = R.choice(low)
                q = (R.uniform(-1000, 1000), R.uniform(-900, -300) if R.random() < .6 else R.uniform(640, 980))
                ends.append((*q, 6))
                lines.append(X.smooth([(*q, 6), (mix(q[0], x, .5), mix(q[1], y, .5), 190), (x, y, z + h)], 40))
            th = X.threads("link", lines, .34, X.strand(), col, .3)
            MOVES.append(lambda t, th=th, col=col, t0=t0, t1=t1: K.show(th, .32 * ss(t0, t0 + .4, t) * (1 - ss(t1 - .3, t1, t)), col))
            if ends:
                dots = X.beads("node", [(p, 4.5) for p in ends], light(col, .3), 2)
                MOVES.append(lambda t, dots=dots, t0=t0, t1=t1: K.show(dots, 2.4 * ss(t0 - .5, t0 + .1, t) * (1 - ss(t1 - .2, t1 + .2, t))))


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
        MOVES.append(lambda t, o=o, j=j: (K.show(o, 1.4 * ss(RISEN + .4, RISEN + 1.9, t) * (1 - ss(last, last + 2, t))), setattr(o, "location", Vector((0, 0, 26 * climb(t) * (.3 + .1 * j) - 200)) * X.MM)))


def views():
    """One camera move with a rest at every stop. The text stands left; for the three figures and the whole network the picture is central."""
    c, last = CORE, STORY["climb"][-1][0]
    V = [("Intro", (60, -760, 420), (0, 215, 140), 30, 7, (0, 200, 150), -.15, (0, 200, 0)),
         ("Years", (-60, -1230, 470), (0, 210, 295), 27, 7, (0, 210, 420), -.15, (0, 210, 120)),
         ("Enterprises", (50, -1260, 480), (0, 210, 295), 27, 7, (0, 210, 420), -.15, (0, 210, 120)),
         ("Organizations", (0, -1640, 640), (0, 210, 270), 27, 9, (0, 210, 420), -.15, (0, 210, 120)),
         ("Figures", (0, -1620, 520), (0, 210, 320), 27, 9, (0, 210, 420), 0, (0, 210, 120)),
         ("Public", (-800, BACK - 990, 520), (-690, BACK - 95, 10), 27, 7, (-700, BACK - 120, 15), -.15, (-700, BACK, 0)),
         ("Regulated", (-430, BACK - 700, 300), (4, BACK, 74), 28, 6.5, (-20, BACK - 40, 80), -.13, (0, BACK, 0)),
         ("Scaled", (560, BACK - 820, 500), (700, BACK, 0), 27, 8, (700, BACK - 40, 12), -.15, (700, BACK, 0))]
    for name, x, z, up in (("Government", 70, 470, 285), ("Healthcare", -40, 440, 275), ("Financial Services", -90, 450, 280), ("Enterprise", 60, 520, 310)):
        V.append((name, (x, -1300, z), (0, 210, up), 26.5, 9, (0, -100, 240), -.15, (0, 210, 240)))
    V.append(("All", (150, -2560, 1430), (150, 205, 30), 25, 16, (150, 100, 50), 0, (150, 200, 0)))
    keys, shift, place = [(0, (110, -860, 480), *V[0][2:6])], [], []
    for name, *v, sh, at in V:
        for d in (-.12, .12):
            keys.append((STOP[name] + d, *v))
        shift.append((STOP[name], sh))
        place.append((STOP[name], at))
    keys += [(10.7, (-430, -560, 660), (-480, 620, 150), 27, 10, (-500, 800, 60)),                      # over the clients to the stations
             (RISEN + .4, (720, -160, 700), (420, 700, 60), 27, 12, (300, 700, 40)), (RISEN + 1.8, (420, -980, 620), (60, 260, 200), 26.5, 11, (0, 0, 200)),      # and back
             (last, (260, -3150, 1080), (60, 210, 655), 26.5, 16, (0, 0, 640))]                          # the whole spiral
    keys.sort(key=lambda k: k[0])
    shift.append((STORY["signal"]["All"] - .6, -.15))
    place.append((last, (0, 210, 300)))
    shift.sort()
    place.sort()
    go = K.camera(keys, 0)
    root = empty("light_place")
    near, wide = cards((0, 0, 40), 700, .30, root), cards((100, 200, 40), 1100, .34)

    def pose(t):
        go(t)
        bpy.context.scene.camera.data.shift_x = K.key(t, *shift)
        root.location = Vector(K.key(t, *place)) * X.MM
        g = ss(last + .9, STOP["All"] - 1.1, t)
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
        names.append({k: [round(v, 4) for v in seen(Vector(p) * X.MM)[:2]] for k, p in signs.items()} if t > STOP["All"] - .8 else
                     {k: [round(v, 4) for v in seen(Vector((x, CORE[1], 335)) * X.MM)[:2]] for k, (_, x) in FIGURES.items()} if abs(t - STOP["Figures"]) < 1.2 else None)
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
