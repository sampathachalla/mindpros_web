"""LCG06 film, version 4: one way down along the backbone of the network. The tie of the logo, the company figures, three delivery environments,
then the clients on large glass cards around the column; at the end they settle on the board as the network map. Look: LCG06.md section 12, 6c.
Times come from ../story_v004.json: `climb` = which client stands in front, `land` = signal on the board.
blender -b --factory-startup --python-exit-code 3 -P film07.py -- <out dir> all|1.2,4.4,.. W H SAMPLES     finished pictures are never drawn twice
blender -b --factory-startup --python-exit-code 3 -P film07.py -- <file.json> map                        every readable card in every picture, for React"""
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
STORY = json.loads((Path(__file__).resolve().parents[1] / "story_v004.json").read_text())
FPS, STOP, SIGNAL = STORY["fps"], STORY["stops"], STORY["signal"]
LAND = STORY["land"]
FIRST = {"Government": 0, "Healthcare": 12, "Financial Services": 16, "Enterprise": 19}      # place of the sector's first client on the spiral
STEP, DROP, REACH, BIG = 50, 105, 330, 1.12                             # degrees and mm from one client to the next, radius, card scale
TOP, FIG, SIGN = 5200, 7600, 8300                                      # heights: first client, company figures, tie symbol
PLACES = {"Public": 6920, "Regulated": 6340, "Scaled": 5790}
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


def polar(x, y):
    return math.degrees(math.atan2(x - CORE[0], CORE[1] - y)), math.hypot(x - CORE[0], y - CORE[1])


def put(a, r, z):
    a = math.radians(a)
    return Vector((CORE[0] + r * math.sin(a), CORE[1] - r * math.cos(a), z))


def nearest(a, b):
    """Angle a, whole turns added, closest to b."""
    return a + 360 * round((b - a) / 360)


def ride(t, n, home, land):
    """Place, turn, size of client n and how much it looks at the visitor: around the column, then flying to its place on the board."""
    a, z = (n - climb(t)) * STEP, TOP - DROP * n
    stand = Euler((math.radians(72), 0, 0)).to_quaternion()
    if t >= land:
        return home, stand, TILE, 1.
    there = Euler((math.radians(90), 0, math.radians(a))).to_quaternion()
    front = ss(.30, .92, math.cos(math.radians(a))) * (1 - ss(3, 4.5, abs(n - climb(t))))
    w = ss(land - 1.7, land - .3, t)
    if w <= 0:
        return put(a, REACH, z), there, BIG, front
    ha, hr = polar(home.x, home.y)
    p = put(mix(a, nearest(ha, a), w), mix(REACH, hr, w), mix(z, home.z, ss(land - 1.7, land, t)))
    return p, there.slerp(stand, w), mix(BIG, TILE, w), mix(front, 1, w)


MOVES = []                                                            # functions of the time


def light(rgb, k=.5):
    return tuple(mix(v, 1, k) for v in rgb)


def pane():
    """Tile glass: pale where the logo stands, sector glass below for the name. o.color = sector light, alpha = strength."""
    m = bpy.data.materials.new("N_pane")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, i = N["Principled BSDF"], N.new("ShaderNodeObjectInfo")
    for n, v in (("Transmission Weight", .92), ("Roughness", .19), ("IOR", 1.18), ("Coat Weight", .5), ("Coat Roughness", .04)):
        b.inputs[n].default_value = v
    c, d, r, e, on, x = (N.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "MapRange", "MapRange", "Math", "Mix"))
    r.interpolation_type, x.data_type, on.operation = "SMOOTHERSTEP", "RGBA", "MULTIPLY"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = -.72 * PH / 2 * X.MM, -.22 * PH / 2 * X.MM
    e.inputs["From Min"].default_value, e.inputs["From Max"].default_value = .05, .22
    x.inputs[7].default_value = (.74, .80, .94, 1)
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
            p, turn, size, k = ride(t, n, home, on)
            e.location, e.rotation_quaternion, e.scale = p * X.MM, turn, (size,) * 3
            f, g = ss(on, on + .18, t) * (1 - ss(on + .2, on + .9, t)), ss(on, on + .4, t)      # lit on the rail; flash on landing
            o.color = (*(v * mix(.42, .30, k) for v in c), mix(.035, mix(.17, .27, g), k) + .10 * f)
            rim.color = (*light(c, .25 * k), mix(.30, 1.1, k) + 1.6 * f)
            K.run(drop, (t - on + .12) / .12, 0, .8 + 1.5 * f, c)
            K.show(dots, 1.8 * g)
            if lamp:
                lamp.energy = .06 * g + .06 * f
        MOVES.append(pose)
        tiles.append({"sector": name, "i": i, "n": n, "e": e})
    own = {o for q in tiles for o in (q["e"], *q["e"].children_recursive)}
    away([o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "LIGHT") and o not in own], lambda t: t > 33.4)
    column()
    swarm()
    sign(SIGN, 1.3)
    sign(182, 1., True)
    if A[1] != "map":
        figures()
        stations()
    X.dust((-1300, 1500, -500, 1500, 90, 700), 300)
    views()
    return tiles, signs


def calm(t):
    """The stations step back when the clients come."""
    return 1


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


def shimmer():
    """Polished metal whose colour changes with the angle: teal, blue, violet, rose."""
    m = bpy.data.materials.new("N_shimmer")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, w, r, n, a, c = N["Principled BSDF"], N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMath"), N.new("ShaderNodeTexCoord")
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1, .17
    w.inputs["Blend"].default_value, n.inputs["Scale"].default_value = .45, 9
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value = .75
    ramp = r.color_ramp
    ramp.elements[0].position, ramp.elements[0].color = .1, (.30, .95, .90, 1)
    ramp.elements[1].position, ramp.elements[1].color = 1., (.95, .80, .62, 1)
    for p, q in ((.32, (.22, .45, 1, 1)), (.52, (.62, .36, 1, 1)), (.72, (1, .50, .78, 1))):
        ramp.elements.new(p).color = q
    L.new(c.outputs["Object"], n.inputs["Vector"])
    L.new(w.outputs["Facing"], a.inputs[0])
    L.new(n.outputs[0], a.inputs[2])
    s = N.new("ShaderNodeMath")
    s.operation, s.inputs[1].default_value = "SUBTRACT", .22
    L.new(a.outputs[0], s.inputs[0])
    L.new(s.outputs[0], r.inputs[0])
    L.new(r.outputs[0], b.inputs["Base Color"])
    return m


def column():
    """The backbone: precision rings around the four sector fibers, from the tie symbol down to the processor. At the end it rises out of the picture."""
    root, m, R = empty("column", None, (*CORE, 0)), shimmer(), random.Random(3)
    bend = lambda z: (16 * math.sin(z / 310) + 7 * math.sin(z / 97), 16 * math.cos(z / 270))
    meshes = []
    for n in ("n6_ring_a", "n6_ring_b", "n6_ring_teeth"):
        me = X.LIBR[n].copy()
        me.materials.clear()
        me.materials.append(m)
        meshes.append(me)
    z, i = 5640, 0
    while z > 210:
        k = (1.32, 1.02, 1.16)[i % 3]
        o = K.obj("ring", meshes[(0, 1, 0)[i % 3]], None, root, (*bend(z), z), (R.uniform(-9, 9), 90 + R.uniform(-9, 9), 0))
        o.scale = (k * 1.5, k, k)
        if i % 3 == 0:
            q = K.obj("teeth", meshes[2], None, root, (*bend(z), z), (0, 90, 0))
            q.scale = (2.2, k * 1.75, k * 1.75)
        z -= 37
        i += 1
    cores = []
    for j, c in enumerate((TEAL, BLUE, VIOLET, AMBER)):
        path = []
        for q in range(900):
            z = mix(SIGN - 165, 26, q / 899)
            a = j * math.pi / 2 + z * .012
            w = 20 * ss(SIGN - 165, SIGN - 520, z)
            path.append(Vector((bend(z)[0] * ss(5900, 5600, z) + w * math.cos(a), bend(z)[1] * ss(5900, 5600, z) + w * math.sin(a), z)))
        before = set(bpy.data.objects)
        X.fiber(path, c, 9, 9, 30, 41 + j, .8 if c is AMBER else 1.1, 420)
        cores.extend((o, o.color[3]) for o in set(bpy.data.objects) - before)
        loose = [wire("loose", [(bend(q)[0] + (96 + 26 * math.sin(q / 210 + p)) * math.cos(q * .0068 + p + j), bend(q)[1] + (96 + 26 * math.sin(q / 210 + p)) * math.sin(q * .0068 + p + j), q) for q in range(260, 5700, 22)], .55, glow()) for p in (0., 2.2)]
        for o in set(bpy.data.objects) - before:
            o.parent = root
        for o in loose:
            o.color = (*light(c, .2), .55)

    def pose(t):
        s = climb(t)
        dim = 1 - .99 * ss(2.4, 3.2, t) * (1 - ss(9.0, 9.9, t))           # quiet behind the figures
        for o, k in cores:
            o.color[3] = k * dim
            if o.hide_render != (dim < .03):
                o.hide_render = dim < .03
        root.rotation_euler.z = math.radians(-26 * s - 5 * t)
        root.location.z = 4200 * ss(35.2, 37.6, t) ** 2 * X.MM
    MOVES.append(pose)


def away(things, seen):
    """Things out of the picture are switched off: every picture is drawn faster. Runs around all other moves, so their own hiding still counts."""
    last = [None]                                                     # touched only when it changes, so the renderer keeps everything else

    def show(t):
        if seen(t) and last[0] is False:
            for o in things:
                o.hide_render = False

    def hide(t):
        if not seen(t) and last[0] is not False:
            for o in things:
                o.hide_render = True
        last[0] = seen(t)
    MOVES.insert(0, show)
    MOVES.append(hide)


def swarm():
    """Clouds of coloured particles that turn around the way down, each at its own pace."""
    R = random.Random(77)
    tones = ((.03, .70, .62), (.06, .26, 1), (.36, .10, 1), (.95, .16, .62), (.20, .85, .30), (1, .42, .10))
    for j, c in enumerate(tones):
        hearts = [(R.uniform(150, 8500), R.random() * 360, R.uniform(120, 400), R.uniform(22, 95)) for _ in range(60)]
        pts = []
        for _ in range(5200 if j < 4 else 2600):
            if R.random() < .9:
                z, a, r, s = R.choice(hearts)
                z, a, r = R.gauss(z, s * 1.3), a + R.gauss(0, s * .22), abs(R.gauss(r, s * .5)) + 88
            else:
                z, a, r = R.uniform(100, 8600), R.random() * 360, R.uniform(95, 620)
            if z > 40:
                p = put(a, r, z)
                pts.append((p - Vector((*CORE, 0)), R.choice((.6, .8, 1., 1.3, 1.7, 2.6))))
        o = X.beads("swarm", pts, c, .55, 1)
        o.location = Vector((*CORE, 0)) * X.MM
        turn, k = R.uniform(.35, .8), R.uniform(4, 9)

        def pose(t, o=o, turn=turn, k=k, j=j):
            o.rotation_euler.z = math.radians(-turn * STEP * climb(t) - k * t)
            o.location.z = (14 * math.sin(t * .8 + j) + 1500 * ss(35.0, 37.8, t) ** 2) * X.MM
        MOVES.append(pose)


def plate(name, build_it, z, tilt=52, turn=0):
    """One delivery environment on its own floating piece of board."""
    before = set(bpy.data.objects)
    b = X.Board(640, 470, 7 + int(z), (0, 0))
    build_it(b, STOP[name])
    for x, y, w, d in ((0, 285, 1100, 60), (0, -285, 1100, 60), (375, 0, 60, 600), (-375, 0, 60, 600)):      # nothing grows past the edge
        b.block(x, y, w, d, 0)
    b.scatter(26, 40)
    b.done()
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.split(".")[0] == "board":
            o.scale = (680 / 3040, 510 / 2870, 1)
    edge = K.rr(680, 510, 10, k=6)
    rim = K.tube("rim", [(*q, -3) for q in edge] + [(*edge[0], -3)], 1.1, glow())
    rim.color = (.25, .5, 1, .9)
    new.append(rim)
    root = empty("place", None, (0, 0, 0))
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location = Vector((CORE[0], CORE[1] - 190, z)) * X.MM

    def pose(t):
        d = t - STOP[name]
        root.rotation_euler = (math.radians(tilt + 5 * d), 0, math.radians(turn - 7 * d))
        for o in new:                                                 # off the picture it costs no time
            if o.type != "LIGHT" and abs(d) > 2.6:
                o.hide_render = True
        root["on"] = abs(d) <= 2.6
    return pose, new


def stations():
    s = STOP

    def public(b, stop):
        t0 = stop - 1.5
        b.block(0, 60, 262, 262, 4)
        X.group(("n3_base", "n3_lid", "n3_leads"), (0, 60, 0))
        route(b, [(-335, 120), (-132, 120)], BLUE, t0, .4, 5)
        frame(0, 60, 262, 262, BLUE, t0 + .3)
        for q, (x, gate) in enumerate(((-205, -60), (0, 0), (205, 60))):
            y, a = -165, t0 + .45 + .25 * q
            b.block(x, y, 130, 120, 2)
            X.group(("n2_chip", "n2_chip_leads"), (x, y, 0))
            path = [(0, -72), (0, y + 52)] if not x else [(gate, -72), (gate, -88), (x, -100), (x, y + 52)]
            route(b, path, BLUE, a, .35, 3, .8)
            frame(x, y, 116, 116, light(BLUE, .15), a + .3)

    def regulated(b, stop):
        t0 = stop - 1.6
        b.block(0, 0, 470, 270, 4)
        route(b, [(-335, 0), (-226, 0)], TEAL, t0, .4, 5)
        route(b, [(226, 0), (335, 0)], TEAL, t0 + 1.4, .4, 5)
        e = empty("shield", None, (0, 0, 0))
        for n in ("n6_wall", "n6_lid", "n6_collar", "n6_bed"):
            X.P(n, e)
        cover, rings = X.P("n6_cover", e, (0, -69, 136)), []
        for x, n, off in ((-108, "n6_ring_a", 75), (0, "n6_ring_b", -110), (108, "n6_ring_a", 140)):
            X.P("n6_post", e, (x, 0, 0))
            g = empty("ring", e, (x, 0, 75))
            X.P(n, g)
            X.P("n6_ring_teeth", g)
            rings.append((g, off))
        beam = K.tube("signal", [(-420, 0, 75), (420, 0, 75)], 1.5, glow())
        strands = [wire("strand", [(-420 + 8.4 * i, 9 * math.cos(a + i * .09), 75 + 9 * math.sin(a + i * .09)) for i in range(101)], .5, glow()) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
        inner = [spot((x, -6, 75), TEAL, .07, 8) for x in (-160, -54, 54, 160)]
        strip = K.card((40, -120, 128), (0, 30, 60), (330, 14), .6, COOL)

        def pose(t):
            o = ss(t0 - .2, t0 + .5, t)
            cover.location = Vector((0, mix(-69, -132, o), mix(136, 156, o))) * X.MM
            cover.rotation_euler.x = math.radians(-24 * o)
            turn = 1 - K.key(t, (t0 + .3, 0.), (t0 + .95, 1.))
            for g, off in rings:
                g.rotation_euler = (math.radians(off * turn), 0, math.radians(off * .5 * turn))
            h = min((t - t0) / 1.9, .30) if t < t0 + 1 else mix(.30, 1.02, ss(t0 + 1, t0 + 1.5, t))
            K.run(beam, h, 0, 1.5, TEAL)
            for q in strands:
                K.run(q, h, 0, 1.0, TEAL)
            for i, d in enumerate(inner):
                d.energy = .07 * ss(.18 + .16 * i, .3 + .16 * i, h)
            strip.data.energy = .6 * ss(t0 - .6, t0, t)
        MOVES.append(pose)

    def scaled(b, stop):
        t0 = stop - 1.4
        for i in range(-1, 2):
            for j in range(-1, 2):
                x, y, a = 175 * i, 142 * j, t0 + .34 * (abs(i) + abs(j)) + .08 * (i + 1)
                b.block(x, y, 100, 100, 2)
                X.group(("n2_chip", "n2_chip_leads"), (x, y, 0))
                frame(x, y, 114, 114, (VIOLET, BLUE, TEAL)[(i + j) % 3], a)
                if i < 1:
                    route(b, [(x + 50, y), (x + 125, y)], VIOLET, a + .2, .3, 5, .8)
                if j < 1:
                    route(b, [(x, y + 50), (x, y + 92)], BLUE, a + .2, .3, 5, .8)
    late = [plate("Public", public, PLACES["Public"], 50, 9), plate("Regulated", regulated, PLACES["Regulated"], 14, -16), plate("Scaled", scaled, PLACES["Scaled"], 52, 12)]
    for pose, new in late:
        def show(t, pose=pose, new=new):
            for o in new:                                             # parts without their own light; the lit ones set themselves
                if o.type == "MESH":
                    o.hide_render = False
            pose(t)
        MOVES.append(show)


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


def sign(z, size, last=False):
    """The tie of the approved MindPROS wall sign (AST-014), without the letters. Once at the top of the way, once on the processor at the end."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[1] / "Art/mindpros_sign.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = empty("mindpros", None, (*CORE, 0))
    looks = {"logo_white": K.mat("S_white", (.86, .89, .93), .16, .25, .05, .04, coat=1, emit=.13), "logo_blue": K.mat("S_blue", (.0, .33, .84), .16, .35, .05, .04, coat=1, emit=.30),
             "logo_silver": K.mat("S_silver", (.62, .67, .74), .14, .7, .05, .04, coat=1, emit=.10), "logo_glow": glow()}
    for m in list(looks.values())[:3]:                                    # a thin film: the edges turn teal and violet as it moves
        q = m.node_tree.nodes["Principled BSDF"].inputs
        q["Thin Film Thickness"].default_value, q["Thin Film IOR"].default_value = 420, 1.6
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
    lamps = [spot((CORE[0] + x, CORE[1] - 130, z + 60), c, 0, 40) for x, c in ((-170, (.45, .30, 1)), (170, (.15, .85, .85)))]
    if not last:                                                      # polished ribbons that swing around the tie and dive into the column
        m = shimmer()
        for h in range(2):
            pts = []
            for i in range(150):
                q = i / 149
                w, a = 24 + 150 * math.sin(math.pi * q ** .8) ** 1.4, h * math.pi + 5.6 * q
                pts.append((w * math.cos(a), 30 + abs(w * .6 * math.sin(a)), 215 - 520 * q))
            K.tube("ribbon", pts, 2.6, m).parent = root
    parts = [o for o in bpy.data.objects if o.parent is root]

    def pose(t):
        k = ss(36.0, 37.4, t) if last else 1 - ss(5, 6, t)
        root.location = Vector((*CORE, z + (4 * math.sin(t * 1.1) if not last else 0))) * X.MM
        root.rotation_euler.z = 0 if last else math.radians(16 * math.sin((t - STOP["Intro"]) * .9))
        root.scale = (size * max(.01, k if last else 1),) * 3
        for o in parts:
            o.hide_render = k < .01
        for d in lamps:
            d.energy = (.25 if last else .8) * k
    MOVES.append(pose)


FIGURES = {"Years": ("14+", -405), "Enterprises": ("100+", -45), "Organizations": ("100+", 365)}


def figures():
    """Company statistics: one set of particles that rises from the logo and forms 14+, 100+, 100+ and all three."""
    import numpy as np
    R, N, base = random.Random(12), 2300, FIG - 100
    y = CORE[1] - 150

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
    three = [[p for s in word(w, 120, x, FIG - 60, 7, 8 + i)[0] for p in s] for i, (w, x) in enumerate(FIGURES.values())]
    shapes = {"logo": [[(R.gauss(0, 40), y + R.gauss(0, 40), SIGN - 170 - abs(R.gauss(0, 260))) for _ in range(N)] for _ in range(3)], "a": [pick(s) for s in a[0]], "b": [pick(s) for s in b[0]], "c": [pick(s) for s in c[0]], "d": [pick(s) for s in three],
              "cloud": [[(R.gauss(0, 260), y + R.gauss(0, 120), FIG + R.gauss(0, 95)) for _ in range(N)] for _ in range(3)], "way": []}
    for j in range(3):                                                # three streams that flow on to the first station
        path = X.smooth([(FIGURES[list(FIGURES)[j]][1], y, FIG), (120 - 110 * j, y - 120, FIG - 260), (-150 + 120 * j, y + 60, PLACES["Public"] + 120), (60 * j - 60, y + 190, PLACES["Scaled"])], 200)
        shapes["way"].append([tuple(path[int(199 * (.12 + .88 * R.random()))] + Vector((R.gauss(0, 34), R.gauss(0, 34), R.gauss(0, 34)))) for _ in range(N)])
    objs = []
    for j, col in enumerate(((.03, .85, .66), (.06, .30, 1), (.42, .14, 1))):
        o = X.beads("figure", [(p, R.choice((.9, 1.1, 1.4, 1.8, 2.4))) for p in shapes["logo"][j]], col, 1, 1)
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
    beat = [("a", 2.0, 3.3), ("b", 3.95, 4.95), ("c", 5.55, 6.55), ("d", 7.15, 8.15), ("way", 8.75, 10.4)]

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
        k = ss(.2, 1.0, t) * (1 - ss(13.2, 14.6, t))
        for o in objs:
            for n, q in w.items():
                o.data.shape_keys.key_blocks[n].value = q
            K.show(o, .85 * k)
    MOVES.append(pose)

def aura():
    """Two very large, soft clouds of light far behind; they travel with the camera and take the colour of the sector."""
    m = bpy.data.materials.new("N_aura")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    c, p, g, q, e, i, tr, add = (N.new("ShaderNode" + n) for n in ("TexCoord", "Mapping", "TexGradient", "Math", "Emission", "ObjectInfo", "BsdfTransparent", "AddShader"))
    p.inputs["Location"].default_value, p.inputs["Scale"].default_value = (-1, -1, 0), (2, 2, 1)
    g.gradient_type, q.operation = "SPHERICAL", "MULTIPLY"
    f = N.new("ShaderNodeMath")
    f.operation, f.inputs[1].default_value = "POWER", 1.6
    L.new(c.outputs["Generated"], p.inputs["Vector"])
    L.new(p.outputs[0], g.inputs["Vector"])
    L.new(g.outputs["Fac"], f.inputs[0])
    L.new(f.outputs[0], q.inputs[0])
    L.new(i.outputs["Alpha"], q.inputs[1])
    L.new(i.outputs["Color"], e.inputs["Color"])
    L.new(q.outputs[0], e.inputs["Strength"])
    L.new(e.outputs[0], add.inputs[0])
    L.new(tr.outputs[0], add.inputs[1])
    L.new(add.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    out = []
    for at, size in (((1050, 1500, 420), 2700), ((-1050, 1450, -620), 2300)):
        o = K.obj("aura", K.sheet_me(size, size, m), None, None, at, (90, 0, 0))
        o.visible_diffuse = o.visible_shadow = False
        out.append(o)
    return out


def views():
    """One way down. Every stop has a rest; along the clients the camera sinks evenly with them. Text stands left."""
    c, all_, last = CORE, STOP["All"], STORY["climb"][-1][0]
    P = PLACES
    V = [("Intro", (0, -1080, SIGN + 20), (0, 210, SIGN - 25), 27, 5.6, (0, 200, SIGN), -.15),
         ("Years", (-40, -1010, FIG + 60), (0, 210, FIG), 27, 6, (0, 60, FIG), -.15),
         ("Enterprises", (50, -1030, FIG - 20), (0, 210, FIG), 27, 6, (0, 60, FIG), -.15),
         ("Organizations", (-20, -1140, FIG + 40), (0, 210, FIG), 27, 6, (0, 60, FIG), -.15),
         ("Figures", (0, -1560, FIG + 20), (0, 210, FIG - 30), 27, 8, (0, 60, FIG), 0),
         ("Public", (0, -1130, P["Public"] + 90), (0, 20, P["Public"] - 5), 27, 7, (0, -10, P["Public"]), -.15),
         ("Regulated", (-40, -1120, P["Regulated"] + 190), (0, 20, P["Regulated"] + 40), 27, 7, (0, -40, P["Regulated"] + 60), -.15),
         ("Scaled", (30, -1130, P["Scaled"] + 90), (0, 20, P["Scaled"] - 5), 27, 7, (0, -10, P["Scaled"]), -.15)]
    keys, shift = [(0, (0, -930, SIGN + 60), *V[0][2:6])], []
    for name, *v, sh in V:
        for d in (-.12, .12):
            keys.append((STOP[name] + d, *v))
        shift.append((STOP[name], sh))
    q = STOP["Government"] - .5
    while q < 34.2:
        z = TOP - DROP * climb(q)
        keys.append((q, (0, -905, z + 34), (0, 210, z - 14), 27, 6.3, (0, -118, z), ))
        q += .3
    for d in (-.12, .12):
        keys.append((all_ + d, (150, -2560, 1430), (150, 205, 30), 25, 16, (150, 100, 50)))
    shift += [(STOP["Government"], -.13), (34.4, -.13), (all_, 0)]
    go = K.camera(keys, 0)
    rig, back = empty("rig"), aura()
    for o in back:
        o.parent = rig
    x, y = CORE
    strips = [K.card((x + 620, y + 520, 260), (x, y, 0), (90, 1100), 9, (.35, .95, 1)), K.card((x - 640, y + 480, -60), (x, y, 0), (90, 1100), 9, (.55, .32, 1)),
              K.card((x - 520, y - 620, 380), (x, y, 0), (110, 700), 3.2, (.75, .85, 1)), K.card((x + 480, y - 700, -120), (x, y, 0), (70, 600), 1.8, (1, .55, .80)),
              K.card((x, y - 150, 900), (x, y, 0), (500, 120), 4, COOL)]
    base = [(o.data, o.data.energy) for o in strips]
    for o in strips:
        o.parent = rig
    wide = cards((100, 200, 40), 1100, .34)
    tint = [(0, (.04, .42, .46)), (STOP["Figures"], (.05, .30, .60)), (STOP["Regulated"], (.02, .46, .40)), (STOP["Scaled"], (.10, .22, .70)), (STOP["Government"] + .5, (.03, .36, .52)), (STOP["Healthcare"], (.02, .50, .38)),
            (STOP["Financial Services"], (.50, .24, .07)), (STOP["Enterprise"] + .6, (.06, .34, .50)), (all_, (.03, .30, .36))]

    def pose(t):
        go(t)
        cam = bpy.context.scene.camera
        cam.data.shift_x = K.key(t, *shift)
        g = ss(34.6, all_ - .8, t)
        rig.location.z = mix(cam.location.z, .55, g)
        for d, e in base:
            d.energy = e * (1 - g)
        wide(g)
        back[0].color = (*K.key(t, *tint), .85 * (1 - .55 * g))
        back[1].color = (.13, .045, .42, .5 * (1 - .55 * g))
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
            M, k = q["e"].matrix_world, 1.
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
                     {k: [round(v, 4) for v in seen(Vector((x, CORE[1], FIG - 82)) * X.MM)[:2]] for k, (_, x) in FIGURES.items()} if abs(t - STOP["Figures"]) < 1.2 else None)
    Path(A[0]).write_text(json.dumps({"tiles": [{"sector": q["sector"], "i": q["i"]} for q in tiles], "signs": names, "shots": shots}, separators=(",", ":")))
    print("DONE map", len(tiles), "tiles", len(shots), "pictures", "most at once", max(map(len, shots)))
    sys.exit(0)
K.setup(*map(int, A[2:5]))
X.bloom()
S.cycles.transparent_max_bounces = 24
S.render.use_persistent_data = True
for o in list(bpy.data.objects):                                      # a mesh with two users stays an instance: moving it costs no new geometry
    if o.type in ("MESH", "CURVE") and o.data.users == 1 and not o.modifiers and not getattr(o.data, "shape_keys", None):
        q = bpy.data.objects.new("twin", o.data)
        q.location, q.scale = (0, 0, -90), (1e-4,) * 3
        S.collection.objects.link(q)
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
