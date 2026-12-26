"""LCG06 look test: six stills (LCG06.md section 13, step 2).
blender -b --factory-startup --python-exit-code 3 -P stills06.py -- <shot> <out.png> <width> <height> <samples>
Shots: contacts m hundred shield acam discs. Never overwrites a picture. discs also writes <out>.json: where each disc stands."""
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import set06 as X                                                     # noqa: E402
from set06 import AMBER, BLUE, K, P, SECTORS, TEAL, VIOLET, card, empty, glow, tube, wire   # noqa: E402

COOL, DEEP, WARM = (.62, .80, 1), (.16, .50, .95), (1, .70, .36)
A = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = A[0], Path(A[1])
CHECK = A[1] == "check"                                               # no picture: report parts that cut into each other
W, H, N = (1280, 720, 1) if CHECK else map(int, A[2:5])
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")
T0 = time.time()
K.studio(floor=False, sky=.0025)
X.load()


def cam(pos, aim, angle, stop, focus=None, shift=-.15):
    K.camera([(0, pos, aim, angle, stop, focus or aim), (1, pos, aim, angle, stop, focus or aim)], shift)(0)


def spot(at, rgb, watts, size=30, mirror=True):
    """Coloured light that a glowing thing throws on its surroundings."""
    d = bpy.data.lights.new("spill", "POINT")
    d.energy, d.color, d.shadow_soft_size = watts, rgb, size * X.MM
    o = bpy.data.objects.new("spill", d)
    o.location = Vector(at) * X.MM
    o.visible_camera = o.visible_transmission = False
    o.visible_glossy = mirror                                         # False where clear tubes would show the lamp itself
    bpy.context.scene.collection.objects.link(o)


def studio(c, s, k=1.):
    """Three narrow cards: long rim from behind, cool side, weak front."""
    x, y, z = c
    a = (s / 400) ** 2 * k
    card((x + .2 * s, y + 1.5 * s, z + .9 * s), c, (1.9 * s, .16 * s), 7.5 * a, COOL)
    card((x + 1.4 * s, y + .1 * s, z + .7 * s), c, (.12 * s, 1.4 * s), 3.2 * a, COOL)
    card((x - 1.3 * s, y - .5 * s, z + 1.1 * s), c, (.2 * s, 1.3 * s), 2.4 * a, DEEP)


def contacts():
    X.group(("n1_contacts", "n1_comb", "n1_floor", "n1_shell"))
    P("n1_blades", None, (0, -58, 16))
    for n in X.K.S.objects:
        if n.type == "MESH" and n.name.startswith(("n1_contacts", "n1_blades")):
            q = n.modifiers.new("edge", "BEVEL")
            q.width, q.segments, q.limit_method, q.angle_limit = .0009, 3, "ANGLE", math.radians(50)
    for i, k in ((3, 1.), (1, .3), (5, .3)):
        x = -45 + 15 * i
        o = tube("pulse", [(x, -300, 2), (x, -120, 30), (x, 30, 52), (x, 220, 58)], .55 if i == 3 else .3, glow())
        o.color = (*BLUE, 1.3 * k)
    X.beads("sparks", [((R.uniform(-3, 3), R.uniform(-170, 130), R.uniform(20, 58)), R.choice((.3, .45, .7))) for R in [random.Random(4)] for _ in range(60)], (.2, .45, 1), 3)
    for y in (-110, -20, 80):
        spot((0, y, 26), BLUE, .006, 3)
    card((0, -330, 170), (0, 0, 40), (170, 40), .13, WARM)
    card((0, 280, 40), (0, 0, 40), (150, 90), .10, DEEP)
    card((-70, -240, 10), (0, -60, 40), (12, 90), .10, COOL)
    cam((-16, -345, 34), (0, 0, 36), 21, 13, (0, -90, 46), -.08)


def core(board, routes=True):
    board.block(0, 0, 262, 262, 14)
    if routes:
        for s, cs in ((-1, (TEAL, BLUE)), (1, (VIOLET, AMBER))):
            for j, c in enumerate(cs):
                y = -52 + 84 * j
                board.shine([(s * 126, y), (s * (190 + 40 * j), y), (s * (300 + 40 * j), y - 110), (s * 620, y - 110), (s * 760, y - 250), (s * 1300, y - 250)], c, 6)
            board.shine([(s * 40, -126), (s * 40, -210), (s * 150, -320), (s * 150, -900)], cs[0], 5, k=.8)
        board.shine([(-20, 126), (-20, 220), (-160, 360), (-160, 900)], BLUE, 5, k=.6)
    X.processor()


def m():
    b = X.Board()
    core(b)
    b.scatter(360, 1000)
    b.done()
    X.weave((0, 20, 26))
    X.dust((-900, 900, -350, 900, 40, 800), 460)
    for p, c, w in (((-250, 0, 260), TEAL, .55), ((0, -20, 170), BLUE, .5), ((250, 0, 260), VIOLET, .8), ((0, 60, 120), AMBER, .12)):
        spot(p, c, w, mirror=False)
    studio((0, 0, 60), 700, .30)
    cam((-150, -1330, 330), (0, 0, 212), 31, 4.0, (0, -30, 120), -.16)


def hundred():
    b = X.Board(seed=9)
    b.block(0, 0, 200, 200)
    R = random.Random(8)
    for a in range(12):
        t = 2 * math.pi * a / 12 + .13
        i = round(t / (math.pi / 4))
        d = Vector((math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)))
        s = Vector((math.cos(t), math.sin(t))) * 128
        b.shine([tuple(s), tuple(s + d * 120), tuple(s + d * 120 + Vector((d.x - d.y, d.x + d.y)) * 60 * (-1) ** a)], (TEAL, BLUE, VIOLET)[a % 3], 3, k=.8)
    X.group(("n2_chip", "n2_chip_leads"), (0, 0, 0))
    for r, k in ((104, .9), (150, .45), (205, .25)):                                # rings of the radio stage
        o = wire("ring", [(r * math.cos(q * math.pi / 90), r * math.sin(q * math.pi / 90), 2) for q in range(181)], .9, glow())
        o.color = (*TEAL, k)
    b.scatter(330, 900)
    b.done()
    pts = X.words("100+", 230, 5200)
    half = max(abs(p[0]) for p in pts)
    sets = {}
    for x, z, edge in pts:
        u = (x / half + 1) / 2
        c = (0 if u < .36 else 1 if u < .62 else 2) if R.random() > .12 else R.randrange(3)
        sets.setdefault((c, edge), []).append(((x, R.gauss(0, 9 if edge else 16), 270 + z), R.choice((1.2, 1.5, 1.9)) if edge else R.choice((.9, 1.2, 1.6, 2.6))))
    for (c, edge), v in sets.items():
        X.beads("number", v, ((.03, .85, .66), (.06, .30, 1), (.42, .14, 1))[c], 1.0 if edge else .5)
    near = [(p[0], p[1]) for p in pts if p[1] < 14] + [(p[0], p[1]) for p in pts if p[1] < 60]
    for c, col in enumerate((TEAL, BLUE, VIOLET)):                                 # thin connections down to the electronics
        lines = []
        for _ in range(34):
            x, z = R.choice([p for p in near if (0 if p[0] < -half * .28 else 1 if p[0] < half * .24 else 2) == c])
            f = Vector((R.gauss(0, 20) if R.random() < .7 else x * R.uniform(1, 2.2), R.uniform(-30, 30) if R.random() < .7 else R.uniform(-160, 200), 14))
            lines.append(X.smooth([f, f.lerp(Vector((x, 0, 270 + z)), .35) + Vector((-x * .10, 0, 30)), Vector((x, 0, 270 + z))], 40))
        X.threads("link", lines, .36, X.strand(), col, .9)
        X.beads("rise", [(ln[R.randrange(40)], R.choice((1.0, 1.5, 2.1))) for ln in lines for _ in range(3)], tuple(.8 * v + .2 for v in col), 1.6)
    X.dust((-900, 900, -300, 900, 40, 800), 380)
    for p, c, w in (((-190, -20, 330), TEAL, .6), ((0, -20, 330), BLUE, .5), ((190, -20, 330), VIOLET, .8), ((0, 0, 70), TEAL, .15)):
        spot(p, c, w)
    studio((0, 0, 60), 700, .30)
    cam((-90, -1240, 350), (0, 0, 250), 30, 4.0, (0, 0, 370), -.16)


def shield():
    b = X.Board(seed=12)
    b.block(0, 0, 470, 270, 10)
    b.shine([(-1500, 0), (-226, 0)], TEAL, 5, k=1)
    b.shine([(226, 0), (1500, 0)], TEAL, 5, k=1)
    b.scatter(330, 900)
    b.done()
    for n in ("n6_wall", "n6_lid", "n6_collar", "n6_bed"):
        P(n)
    P("n6_cover", None, (0, -132, 156), (-24, 0, 0))                                # the front half, sliding away
    for x, n in ((-108, "n6_ring_a"), (0, "n6_ring_b"), (108, "n6_ring_a")):
        P("n6_post", None, (x, 0, 0))
        P(n, None, (x, 0, 75))
        P("n6_ring_teeth", None, (x, 0, 75))
    o = tube("signal", [(-420, 0, 75), (420, 0, 75)], 1.3, glow())
    o.color = (*TEAL, 1.6)
    X.threads("signal_threads", [[Vector((-420 + 8.4 * i, 9 * math.cos(a + i * .09), 75 + 9 * math.sin(a + i * .09))) for i in range(101)] for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)], .4, X.strand(), TEAL, 1.2)
    for r, k in ((31, .8), (22, .35)):                                              # the scanning wave between the second and third ring
        w = wire("wave", [(54, r * math.cos(q * math.pi / 60), 75 + r * math.sin(q * math.pi / 60)) for q in range(121)], .8, glow())
        w.color = (*TEAL, k)
    R = random.Random(2)
    X.beads("signal_light", [((R.uniform(-330, 330), R.gauss(0, 8), 75 + R.gauss(0, 8)), R.choice((.6, .9, 1.4))) for _ in range(110)], (.2, 1, .75), 1.8)
    X.dust((-700, 700, -260, 700, 40, 500), 260)
    for x in (-160, -54, 54, 160):
        spot((x, -6, 75), TEAL, .055, 8)
    card((40, -120, 128), (0, 30, 60), (330, 14), .5, COOL)                        # small strip inside the shield
    studio((0, 0, 70), 520, .42)
    card((-260, -620, 330), (0, 0, 80), (90, 360), 2.0, COOL)
    cam((-430, -690, 290), (4, 0, 74), 27, 5.6, (-20, -40, 80), -.13)


def antenna(x, y, rgb, turn=0, k=1.):
    e = empty("antenna", None, (x, y, 0), (0, 0, turn))
    for n in ("n7_base", "n7_pins", "n7_board", "n7_trace"):
        P(n, e)
    for pts in ([(8.5, 22), (8.5, 61), (-34.5, 61), (-34.5, 238), (41, 238)], [(0, 238), (0, 130)]):
        o = wire("conductor", [(a, -8.4, z) for a, z in pts], 1.5, glow(), e)
        o.color = (*rgb, 1.0 * k)
    for s in (-1, 1):
        o = wire("edge", [(s * 55.5, 0, 24), (s * 55.5, 0, 272)], .7, glow(), e)
        o.color = (*rgb, .5 * k)
    return e


ANT = ((-360, 40, -10), (-120, -40, -4), (120, -40, 4), (360, 40, 10))


def acam():
    b = X.Board(seed=21)
    b.block(0, 560, 262, 262, 14)
    for x, y, _t in ANT:
        b.block(x, y, 170, 100, 10)
    for (x, y, _t), c, px in zip(ANT, SECTORS, (-75, -25, 25, 75)):                 # four routes from the processor
        d = abs(x - px)
        b.shine([(px, 434), (px, 400 - abs(px) * .5), (x, 400 - abs(px) * .5 - min(d, 240)), (x, y + 48)] if d <= 240 else
                [(px, 434), (px, 420), (px + math.copysign(60, x), 360), (x - math.copysign(110, x), 360), (x, 250), (x, y + 48)], c, 6, k=1.5)
        b.shine([(x, y - 48), (x, y - 150), (x + math.copysign(90, x), y - 240), (x + math.copysign(90, x), y - 900)], c, 4, k=.8)
    X.group(("n3_base", "n3_lid", "n3_leads"), (0, 560, 0))
    b.scatter(360, 1000)
    b.done()
    R = random.Random(5)
    for (x, y, t), c in zip(ANT, SECTORS):
        antenna(x, y, c, t)
        spot((x, y - 60, 130), c, .40)
        spot((x, y + 70, 60), c, .25)
        X.beads("rise", [((x + R.gauss(0, 46), y - 10 + R.gauss(0, 26), R.uniform(30, 400)), R.choice((.7, 1, 1.5))) for _ in range(46)], tuple(.8 * v + .2 for v in c), 1.6)
    X.dust((-1000, 1000, -300, 1200, 60, 800), 380)
    studio((0, 120, 80), 900, .30)
    cam((-70, -1240, 520), (22, 60, 136), 28.5, 5.6, (0, -40, 140), -.15)


def discs():
    b = X.Board(seed=33)
    seat = [(-190 + 190 * i, 230, 292) for i in range(3)] + [(-190 + 190 * i, 0, 128) for i in range(3)]
    for x, y, _z in seat:
        b.block(x, y, 110, 110, 6)
    for i, (x, y, _z) in enumerate(seat):
        if y:
            b.shine([(x, y + 50), (x, y + 260), (x + (i - 1) * 120, y + 380 if i != 1 else y + 420), (x + (i - 1) * 120, 1200)], BLUE, 5, k=1.1)
        else:
            j = i - 4
            b.shine([(x, y - 50), (x, y - 160), (x + j * 80 or x + 1e-3, y - 240), (x + j * 80 or x + 1e-3, -900)], BLUE, 5, k=1.1)
    b.scatter(330, 900)
    b.done()
    R = random.Random(7)
    face = []
    for x, y, z in seat:
        P("n8_socket", None, (x, y, 0))
        P("n8_socket_well", None, (x, y, 0))
        for n in ("n8_rim", "n8_band", "n8_centre"):
            P(n, None, (x, y, z), rgb=(.05, .22, 1), k=.16)
        for r, k in ((61, .9), (56.6, .35)):                                       # light inside the clear ring
            w = wire("ring_light", [(x + r * math.cos(q * math.pi / 90), y - (0 if r > 60 else 2.6), z + r * math.sin(q * math.pi / 90)) for q in range(181)], .8 if r > 60 else .35, glow())
            w.color = (*BLUE, k)
        low = z - 66
        X.threads("stem", [[Vector((x + 20 * math.cos(a) * (1 - .55 * q), y + 20 * math.sin(a) * (1 - .55 * q), 8 + (low - 8) * q)) for q in (i / 12 for i in range(13))] for a in (j * .449 for j in range(14))], .55, X.strand(), (.05, .28, 1), 1.0)
        X.beads("stem_light", [((x + R.gauss(0, 9), y + R.gauss(0, 9), R.uniform(10, low)), R.choice((.8, 1.2, 1.8))) for _ in range(16)], (.2, .45, 1), 1.8)
        spot((x, y, 20), BLUE, .10, 10)
        spot((x, y - 40, max(30, low - 30)), BLUE, .09)
        face.append([[x + sx * 57.5, y - 2.4, z + sz * 57.5] for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    X.dust((-230, 900, -200, 1000, 40, 700), 200)                       # none where the text stands
    studio((0, 100, 120), 700, .30)
    card((-120, -900, 520), (0, 100, 190), (260, 420), 5.5, (.86, .92, 1))
    cam((-20, -1180, 300), (0, 60, 184), 22.5, 8, (0, 60, 190), -.17)
    if CHECK:
        return
    OUT.with_suffix(".json").write_text(json.dumps([K.seen([Vector(p) * X.MM for p in q]) for q in face]))


def pane(low=-.62, high=-.30):
    """Frosted glass panel; o.color = its own light, alpha = how strongly it is lit."""
    m = K.bpy.data.materials.new("N_pane")
    m.use_nodes = True
    b, i = m.node_tree.nodes["Principled BSDF"], m.node_tree.nodes.new("ShaderNodeObjectInfo")
    for n, v in (("Base Color", (.86, .92, 1, 1)), ("Transmission Weight", .92), ("Roughness", .20), ("IOR", 1.25), ("Coat Weight", .5), ("Coat Roughness", .04)):
        b.inputs[n].default_value = v
    N, L = m.node_tree.nodes, m.node_tree.links                                # pale light behind the logo, deep sector glass below it for the name; panels turned away are all sector glass
    c, s, d, r, x = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"), N.new("ShaderNodeMix")
    s.inputs["Scale"].default_value = (2 / (PW * X.MM), 2 / (PH * X.MM), 0)
    x.data_type, r.interpolation_type = "RGBA", "SMOOTHERSTEP"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = low, high
    x.inputs[7].default_value = (.80, .88, 1, 1)
    on = N.new("ShaderNodeMath")
    on.operation, on.use_clamp = "MULTIPLY", True
    e = N.new("ShaderNodeMapRange")
    e.inputs["From Min"].default_value, e.inputs["From Max"].default_value = .06, .22
    L.new(c.outputs["Object"], s.inputs["Vector"])
    L.new(s.outputs[0], d.inputs[0])
    L.new(d.outputs["Y"], r.inputs["Value"])
    L.new(i.outputs["Alpha"], e.inputs["Value"])
    L.new(r.outputs[0], on.inputs[0])
    L.new(e.outputs[0], on.inputs[1])
    L.new(on.outputs[0], x.inputs[0])
    L.new(i.outputs["Color"], x.inputs[6])
    L.new(x.outputs[2], b.inputs["Emission Color"])
    L.new(x.outputs[2], b.inputs["Base Color"])
    L.new(i.outputs["Alpha"], b.inputs["Emission Strength"])
    return m


STEP, RISE, REACH, PW, PH = 50, 64, 290, 244, 154                             # degrees and mm from one client to the next, radius, panel size


def spiral(turn=0.):
    """Clients on glass panels that climb around the four fibers. turn: how many clients have already passed the front."""
    zc = 400
    b = X.Board(seed=41)
    core(b)
    b.scatter(330, 900)
    b.done()
    R = random.Random(17)
    for j, c in enumerate((TEAL, BLUE, VIOLET, AMBER)):
        a0 = j * math.pi / 2
        path = [Vector((30 * math.cos(a0 + q * .0105), 30 * math.sin(a0 + q * .0105), 22 + q * 1.6)) for q in range(700)]
        X.fiber(path, c, 21, 18, 5, 31 + j, .75 if c is AMBER else 1., 60)
        X.beads("cloud", [((math.cos(a) * r, math.sin(a) * r, R.uniform(40, 1000)), R.choice((.6, 1., 1.5, 2.4))) for a, r in ((R.random() * 6.283, abs(R.gauss(62, 34)) + 40) for _ in range(170))], c, .8)
    m, out, me = pane(), [], None
    edge = K.rr(PW, PH, 13, k=8)
    me = K.prism_me(edge, 4, m, .5)
    for i in range(-5, 7):
        a = math.radians((i - turn) * STEP)
        near = max(0., math.cos(a))
        e = empty("client", None, (REACH * math.sin(a), -REACH * math.cos(a), zc - RISE * (i - turn)), (90, 0, math.degrees(a)))
        o = K.obj("panel", me, None, e)
        o.color = (.012, .055, .24, .05 + .50 * near ** 3)
        w = K.tube("rim", [(*q, 2) for q in edge] + [(*edge[0], 2)], .75, glow(), e)
        w.color = (*BLUE, .25 + 1.0 * near ** 2)
        bpy.context.view_layer.update()
        if near > .2:
            out.append((i, near, [e.matrix_world @ (Vector((x * PW / 2, y * PH / 2, 4)) * X.MM) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]))
    X.dust((-260, 900, -200, 900, 60, 900), 200)
    for z in (180, 400, 620):
        spot((0, -70, z), (BLUE, TEAL, VIOLET)[z // 220], .25, mirror=False)
    studio((0, 0, zc), 700, .30)
    cam((0, -1190, zc + 50), (0, 0, zc - 12), 26.5, 5.6, (0, -REACH, zc), -.15)
    if not CHECK:
        OUT.with_suffix(".json").write_text(json.dumps([{"i": i, "near": k, "at": K.seen(q)} for i, k, q in out]))


# The network map: four districts around the processor. first column, side, columns, rows (y), colour, number of clients
DISTRICTS = (("Government", -815, 4, (530, 310, 90), BLUE, 12), ("Healthcare", -815, 4, (-190,), TEAL, 4),
             ("Financial Services", -138, 3, (-190,), AMBER, 3), ("Enterprise", 365, 6, (530, 310, 90, -130), VIOLET, 24))
TILE, CORE = .56, (0, 210)                                                    # tile size against the glass panel, place of the processor


def network(view):
    """All 43 clients as glass tiles on the board, one district per sector, wired to the processor. view: a district name or "all"."""
    b = X.Board(3700, 3400, 51, (100, 300))
    b.block(*CORE, 262, 262, 14)
    m, edge, out, signs = pane(-.52, -.44), K.rr(PW, PH, 13, k=8), [], []
    me, foot = K.prism_me(edge, 4, m, .5), K.box_me(96, 20, 13, X.M_gold(), 1.5)
    tw, th = PW * TILE, PH * TILE
    order = [d[0] for d in DISTRICTS]
    reached = order if view == "all" else order[:order.index(view) + 1]           # the signal has not come further yet; the rest sleeps
    spots, R0 = [], random.Random(4)
    for name, x0, cols, rows, c, count in DISTRICTS:
        on = 1 if name in reached else .16
        step = 138 if count == 3 else 150
        side = -1 if x0 < -200 else 1 if x0 > 0 else 0
        for r, y in enumerate(rows):
            for q in range(cols):
                x = x0 + q * step
                b.block(x, y - 22, 146, 104, 0)
                spots.append((name, r * cols + q, x, y, c))
            line, far = y - 66, x0 + (0 if side < 0 else cols - 1) * step       # the signal of this row, in front of its tiles
            if side:
                gate = CORE[1] + 75 - 50 * r if len(rows) > 1 else CORE[1] - 100
                bend = 160 + 14 * r
                b.shine([(side * 128, gate), (side * bend, gate), (side * (bend + min(60, abs(line - gate))), line), (far + side * 24, line)], c, 4, k=1.2 * on)
            else:
                b.shine([(0, CORE[1] - 130), (0, line + 40), (0, line)], c, 6, k=1.2 * on)
                b.shine([(x0 - 40, line), (x0 + (cols - 1) * step + 40, line)], c, 4, k=1.2 * on)
        lo, hi = Vector((x0 - 84, rows[-1] - 92)), Vector((x0 + (cols - 1) * step + 84, rows[0] + 62))     # the border of the district
        ring = [(u + (lo.x + hi.x) / 2, v + (lo.y + hi.y) / 2) for u, v in K.rr(*(hi - lo), 26, k=8)]
        w = wire("border", [(*p, 1.0) for p in ring + ring[:1]], 1.4, glow())
        w.color = (*c, .85 * on)
        if on == 1:
            X.beads("border_light", [((*R0.choice(ring), 4), R0.choice((1.2, 1.8))) for _ in range(14)], tuple(.7 * v + .3 for v in c), 1.6)
        signs.append((name, [Vector((x0 - tw / 2, rows[0] + 34, th + 34)) * X.MM]))
    X.group(("n3_base", "n3_lid", "n3_leads"), (*CORE, 0))
    b.scatter(420, 1000)
    b.done()
    R = random.Random(23)
    for name, i, x, y, c in spots:
        on = 1 if name in reached else .16
        K.obj("foot", foot, None, None, (x, y, 0))
        e = empty("client", None, (x, y + 12, 15 + th / 2), (72, 0, 0))             # leans back a little, towards the visitor
        e.scale = (TILE,) * 3
        o = K.obj("tile", me, None, e)
        o.color = (*(v * .30 for v in c), .27 if on == 1 else .03)
        w = K.tube("rim", [(*q, 2) for q in edge] + [(*edge[0], 2)], .9, glow(), e)
        w.color = (*c, 1.5 * on)
        w = wire("drop", [(x, y - 66, 1.2), (x, y - 11, 1.2)], 1.3, glow())
        w.color = (*c, .8 * on)
        if on == 1:
            X.beads("arrive", [((x + R.gauss(0, 26), y - R.uniform(16, 70), abs(R.gauss(4, 9)) + 2), R.choice((.6, .9, 1.3))) for _ in range(7)], tuple(.75 * v + .25 for v in c), 1.8)
        if i % 2 == 0 and on == 1:
            spot((x, y - 40, 24), c, .06, 10, mirror=False)
        bpy.context.view_layer.update()
        out.append((name, i, y, [e.matrix_world @ (Vector((u * PW / 2, v * PH / 2, 4)) * X.MM) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]))
    X.weave((CORE[0], CORE[1] + 20, 24), .55, True)
    for p, c, w in (((-110, 180, 150), TEAL, .25), ((110, 180, 150), VIOLET, .35)):
        spot(p, c, w, mirror=False)
    X.dust((-1300, 1500, -500, 1500, 90, 700), 300)
    if view == "all":
        studio((100, 200, 40), 1100, .34)
        cam((150, -2560, 1430), (150, 205, 30), 25, 16, (150, 100, 50), 0)
    else:
        n, x0, cols, rows, c, _ = next(d for d in DISTRICTS if d[0] == view)
        cx, cy = x0 + (cols - 1) * 75, (rows[0] + rows[-1]) / 2
        studio((cx, cy, 40), 700, .30)
        far = max(1, .26 * cols)                                             # wide sectors need more distance
        s = 1 if x0 > 0 else -1                                             # text on the empty side: right of Enterprise, left of the others
        cam((cx - s * 60, cy - 1190 * far, 640 * far), (cx, cy + 6, 38), 26, 8 * far, (cx, cy - 60, 40), s * .15)
    if not CHECK:
        OUT.with_suffix(".json").write_text(json.dumps({"tiles": [{"sector": n, "lit": n in reached, "i": i, "y": y, "at": K.seen(q)} for n, i, y, q in out], "signs": {n: K.seen(q)[0] for n, q in signs}}))


{"network": lambda: network("all"), "government": lambda: network("Government"), "enterprise": lambda: network("Enterprise"), "spiral": spiral, "spiral_mid": lambda: spiral(.5), "contacts": contacts, "m": m, "hundred": hundred, "shield": shield, "acam": acam, "discs": discs}[SHOT]()
if CHECK:
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg, G = bpy.context.evaluated_depsgraph_get(), []
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith(("n1_", "n3_", "n6_", "n7_", "n8_")):
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            vs = [e.matrix_world @ v.co for v in me.vertices]
            G.append((o.name, BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]), [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]))
            e.to_mesh_clear()
    cuts = {}
    for i, a in enumerate(G):
        for b in G[i + 1:]:
            if all(a[2][k] < b[3][k] and b[2][k] < a[3][k] for k in range(3)) and a[1].overlap(b[1]):
                cuts[tuple(sorted((a[0].split(".")[0], b[0].split(".")[0])))] = 1
    print("DONE check", SHOT, len(G), "parts, touching or cutting:", sorted(cuts))
    sys.exit(0)
if SHOT != "contacts":
    X.haze()
K.setup(W, H, N)
X.bloom()
S = bpy.context.scene
S.cycles.transparent_max_bounces = 24
S.render.use_persistent_data = False
S.render.filepath = str(OUT)
T1 = time.time()
bpy.ops.render.render(write_still=True)
print("DONE", SHOT, f"build {T1 - T0:.0f} s, render {time.time() - T1:.0f} s, objects {len(S.objects)}")
