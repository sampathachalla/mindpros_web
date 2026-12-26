"""LCG08 film. Pictures are named by story frame (30 per second); finished pictures are never drawn twice.
blender -b --factory-startup --python-exit-code 3 -P film08.py -- SHOT OUT_DIR all|2.5,4,.. WIDTH HEIGHT SAMPLES [STEP]
blender -b --factory-startup --python-exit-code 3 -P film08.py -- SHOT check 0,1,..          framing and parts that cut into each other, no render
Shots: 00 = webcam entrance, 0 to 3 s; 01 = drawing desk, 3 to 10 s (the last second of S00 and all of S01); 02 = archive and overview, 10 to 19 s (S02, S03). Times are story seconds."""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import set08 as X                                                     # noqa: E402
from set08 import K, M, MM, P, card, empty, obj                      # noqa: E402

FPS = 30
SHOTS = {"00": (0, 3), "01": (3, 10), "02": (10, 19)}
COOL, BLUE, WARM = (.62, .80, 1), (.22, .45, 1), (1, .66, .30)
START = Path(__file__).resolve().parents[1] / "Blend/webcam_start_v001.blend"          # from build_start.py
ss, key = K.ss, K.key


RIM, RIM_WATTS = (0, -287, 310), 3.          # light on the ring at the join: place from the ring's middle in shot 01, mm


def dimmer(cards):
    base = [(c.data, c.data.energy) for c in cards]

    def level(k):
        for d, e in base:
            d.energy = e * k
    return level


def only(light, things):
    """This light reaches these things and nothing else."""
    c = bpy.data.collections.new("lit_only")
    for o in things:
        c.objects.link(o)
    light.light_linking.receiver_collection = c


def aim(o, pos, at):
    p, q = Vector(pos) * MM, Vector(at) * MM
    o.location, o.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- S00, 0 to 3 s: real size, in the webcam's own frame (front = -Y, lens axis z 43.9)
def s00():
    K.studio(floor=False, sky=.003)
    X.load("WEB-01_v002")
    root = (-10.1, -167.8, -1340.6)                                   # the webcam's place in the master
    body = K.hardware(str(START), "AST_008_", root)
    K.hardware(str(START), "AST_005_", root)
    front = ("lip", "face", "barrel", "ring_", "glass", "coating", "aperture", "indicator", "mic")
    for n, (o, _) in body.items():
        o.hide_render = any(k in n for k in front)                    # replaced by the detailed front
    D = X.webcam(0., (0, -24.5, 43.9), (90, 0, 0))
    D["w1_shell"].hide_render = True                                  # the approved body stays
    look = {o.data.materials[0].name: o.data.materials[0] for o, _ in body.values() if o.data.materials}
    for n, m in (("w1_lip", "MP_Webcam_Edge"), ("w1_face", "MP_Webcam_Face")):
        D[n].material_slots[0].link, D[n].material_slots[0].material = "OBJECT", look[m]
    slat = mat = K.mat("F8_slat", (.011, .0115, .0135), .6, .2, .05, .05)
    me = K.box_me(22, 20, 1900, mat, 1)
    for i in range(70):
        obj("slat", me, slat, None, ((i - 35) * 34, 384, -900))
    c = (0, -110, 43.9)
    r = Matrix.Rotation(math.radians(80), 3, "Z")
    at = lambda *p: tuple(r @ Vector(p) + Vector(c))
    L = [card(at(-210, -150, 170), c, (34, 300), 1.9), card(at(40, 230, 150), c, (460, 22), 5.0, COOL), card(at(230, -40, 60), c, (24, 260), 2.2, COOL),
         card(at(0, -60, 270), c, (330, 30), 1.6, COOL), card(at(-20, -190, -120), c, (300, 16), .7, BLUE), card(at(-300, 235, 70), c, (90, 240), .9, COOL)]
    behind = card(at(190, 300, -70), c, (420, 300), 1.1, (.20, .34, 1))
    X.calm_glass(behind)
    X.feature([D["axis"]], .2)                                        # the approved dark body, the monitor and the wall stay dark
    level = dimmer([o for o in bpy.context.scene.objects if o.type == "LIGHT"])
    gold = card((-260, -330, 130), c, (12, 170), 1.7, WARM)
    # the ring that fills the last picture is lit exactly as the ten times larger one at the start of shot 01
    rim = card((0, -159.5 - RIM[2] / 10, 43.9 + RIM[1] / 10), (0, -159.5, 43.9), (30, 6), RIM_WATTS / 100, COOL)
    violet = card((-120, -330, 190), (0, -48, 43.9), (240, 200), 2.4, (.30, .20, 1))          # the coating's colour on the front glass
    gold.visible_transmission = rim.visible_transmission = violet.visible_transmission = False
    only(gold, [o for o in D["axis"].children_recursive if o.type == "MESH"])
    only(rim, [D["w1_spacer_a"]])
    only(violet, [D["lens_1"]])
    colour = dimmer([violet])
    shine, ringlight = dimmer([gold]), dimmer([rim])
    tree = bpy.data.objects["AST_005_Screen"].data.materials[0].node_tree          # the dashboard goes dark: a factor on its light
    screen = tree.nodes.new("ShaderNodeMath")
    screen.operation = "MULTIPLY"
    s = next(n.inputs[k] for n in tree.nodes for k in ("Emission Strength", "Strength") if k in n.inputs and n.type in ("BSDF_PRINCIPLED", "EMISSION"))
    if s.links:
        tree.links.new(s.links[0].from_socket, screen.inputs[0])
    else:
        screen.inputs[0].default_value = s.default_value
    tree.links.new(screen.outputs[0], s)
    cam = K.camera([(0, (-5.8, -342, 74.3), (.2, -43.2, 44.3), 26, 11, (0, -48, 44)),
                    (.9, (30, -318, 82), (0, -62, 44), 25, 11, (0, -62, 44)),
                    (1.9, (268, -385, 146), (0, -120, 40), 27, 14, (0, -150, 44)),
                    (2.45, (150, -235, 84), (0, -130, 44), 31, 16, (0, -150, 44)),
                    (2.8, (30, -200, 51), (0, -146, 44), 37, 20, (0, -152, 44)),
                    (3.0, (0, -186, 43.9), (0, -140, 43.9), 40, 22, (0, -159.5, 43.9)),
                    (3.2, (0, -174, 43.9), (0, -128, 43.9), 40, 22, (0, -147, 43.9))], 0)          # the last key only keeps the speed through the join
    group = ("w1_lip", "w1_face", "w1_step_ring", "w1_front_ring", "lens_1")

    def pose(t):
        for n, (shut, apart) in D["slide"].items():
            if n == "w1_shell":
                continue
            d = .55 * (1 - (apart + 64) / 168)                        # the front leaves first, so the gaps only grow
            s = ss(.85 + d, 1.85 + d, t)
            D[n].location.z = (shut + (apart + 95 - shut) * s + (55 * ss(1.75, 2.5, t) if n in group else 0)) * MM
        x = K.mix(-230, 200, ss(0, 1.1, t))
        y = K.mix(-360, -60, ss(1.1, 2.7, t))
        aim(gold, (x, y, 150), (0, y + 130 if t < 1.1 else y, 43.9))
        level(1 - ss(2.65, 2.97, t))
        shine((1 - .75 * ss(1., 1.5, t)) * (1 - ss(2.65, 2.97, t)))
        ringlight(ss(2.6, 2.95, t))
        colour(1 - ss(1.2, 1.9, t))
        screen.inputs[1].default_value = (.03 + .97 * (1 - ss(.1, 1.1, t))) * (1 - ss(2.65, 2.97, t))
        cam(t)
    return pose


# ---------------------------------------------------------------- S00 last second and S01: the drawing desk
def two_sided(m):
    """The print on the upper side, plain paper on the other."""
    m = m.copy()
    N, L = m.node_tree.nodes, m.node_tree.links
    t = next(n for n in N if n.type == "TEX_IMAGE")
    g, x = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMix")
    x.data_type = "RGBA"
    L.new(g.outputs["Backfacing"], x.inputs["Factor"])
    L.new(t.outputs["Color"], x.inputs["A"])
    x.inputs["B"].default_value = (.10, .16, .25, 1)
    L.new(x.outputs["Result"], N["Principled BSDF"].inputs["Base Color"])
    return m


def rolling(o, w=150., h=105., r=5., n=300):
    """Sheet that lies flat up to u (mm from its left edge) and is a paper roll beyond it."""
    import bmesh
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    g = [[bm.verts.new((0, (j - .5) * h * MM, 0)) for j in (0, 1)] for _ in range(n + 1)]
    for i in range(n):
        f = bm.faces.new((g[i][0], g[i + 1][0], g[i + 1][1], g[i][1]))
        for l, q in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))):
            l[uv].uv = q
    m = o.data.materials[0]
    o.data = K.mesh(bm, two_sided(m))
    o.data.shade_smooth()

    def to(u):
        for i in range(n + 1):
            s = w * i / n
            x, z = s, 0.
            if s > u:
                a = (s - u) / r
                q = r - .11 * a / math.tau
                x, z = u + q * math.sin(a), r - q * math.cos(a)
            for j in (0, 1):
                v = o.data.vertices[2 * i + j]
                v.co.x, v.co.z = (x - w / 2) * MM, z * MM
        o.data.update()
    return to


def strokes():
    """What the pen draws, in sheet millimetres. Same numbers as app() and blueprint() in art.py."""
    u, x0, y0 = 1.75, -57.5, 41.5
    ring = lambda a, b, c, d, r: (lambda q: q + q[:1])([(x, y) for x, y in K.rr(c - a, b - d, r, (a + c) / 2, (b + d) / 2)])
    box = lambda a, b, c, d, r: ring(x0 + a * u, y0 - b * u, x0 + c * u, y0 - d * u, r * u)
    return [(ring(-60, 44, -20, -42, 5), .17, "ink"), (box(1.6, 7, 18.4, 16.5, 1.1), .13, "ink"),
            ([(x0 + a * u, y0 - b * u) for a, b in ((3, 14), (6, 12.2), (9, 13), (12, 10), (16.6, 8.8))], .2, "gold"), (box(1.6, 35, 18.4, 39, 1.9), .22, "gold")]


def along(pts):
    d = [0.]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(a, b))

    def at(k):
        s = K.clamp(k) * d[-1]
        for i in range(1, len(d)):
            if s <= d[i]:
                q = (s - d[i - 1]) / max(1e-9, d[i] - d[i - 1])
                return tuple(K.mix(a, b, q) for a, b in zip(pts[i - 1], pts[i]))
        return pts[-1]
    return at, d


TABS = ("Engineering", "Analytics", "Operations")                       # words of S05; they repeat every three slots, like the tab places


def tabs(folders):
    """White tabs with a word on both sides; o.color[3] makes one glow gold."""
    m = K.glow("F8_tab", .4)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Roughness"].default_value = .45
    N, L = m.node_tree.nodes, m.node_tree.links                       # the card itself turns gold too: gold light alone washes out on white
    info, mix = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value, mix.inputs[7].default_value = (.62, .63, .64, 1), (.72, .25, .012, 1)
    L.new(info.outputs["Alpha"], mix.inputs[0])
    L.new(mix.outputs[2], b["Base Color"])
    word = [K.text_me(w, 1.55, M("ink_dark"), thick=.02) for w in TABS]
    out = []
    for i, f in enumerate(folders):
        g = next(o for o in f.children if o.name.startswith("w4_tab"))
        g.material_slots[0].link, g.material_slots[0].material, g.color = "OBJECT", m, (*X.GOLD_LIGHT, 0)
        for s in (-1, 1):
            obj("txt_tab", word[i % 3], None, g, (0, s * .28, 0), (90, 0, 0 if s < 0 else 180))
        out.append(g)
    return out


PLACE = Matrix.Translation(Vector((-108, -176, 0)) * MM) @ Matrix.Rotation(math.radians(10), 4, "Z")          # the desk in the round room
W = {}                                                                # what shot 02 takes over from shot 01


def s01(more=False):
    K.studio(floor=False, sky=.004)
    X.load("WEB-03_v002", "WEB-01_v002", *(["WEB-05_v002"] if more else []))
    D = X.desk()
    e, O = D["desk"], bpy.data.objects
    # the round room of the webcam around the desk, as in the overview
    old = set(bpy.context.scene.objects)
    X.room()
    W["archive"] = X.archive(at=(0, 30, 0))
    W["tabs"] = tabs(W["archive"]["folders"])
    W["scan"] = next(o for o in W["archive"]["root"].children if o.name.startswith("scan"))
    X.paths()
    for n in ("left", "right", "slot"):
        O[f"path_{n}_pulse"].hide_render = True
    if more:
        W["around"] = X.stations()
    room = empty("room_place")
    for o in bpy.context.scene.objects:
        if o not in old and o is not room and o.parent is None:
            o.parent = room
    room.matrix_world = PLACE.inverted()
    W.update(desk=D, room=room)
    # sheet, pen lines, stamps
    top = 10.
    O["blueprint_edge"].hide_render = True
    O["blueprint"].data = K.sheet_me(150, 105, K.picture("blueprint_open", rough=.62))
    unroll = rolling(O["blueprint"])
    S = []
    t = 4.4
    for (pts, r, m), long in zip(strokes(), (.80, .34, .18, .30)):
        at, d = along(pts)
        S.append((K.wire("line", [(x + X.SHEET_X, y - 2, top + .2) for x, y in pts], r, M(m), e), at, d, t, t + long, pts))
        t += long + .09
    clips = [(o, o.location.z) for o in bpy.context.scene.objects if o.name.startswith("w3_clip") and o.location.x > .05]
    prints = [O["stamp_REQUIREMENTS"], O["stamp_DELIVERABLES"]]
    rows = [12.1, -8.9, -35.]
    for o, y in zip(prints, rows):
        o.location.x, o.location.y, o.rotation_euler.z = 44 * MM, y * MM, 0
    ride = [D["carriage"], O["stamp_arm"], O["stamp_sleeve"], D["stamp"]]
    lift = D["arm"].parent
    lift0 = lift.location.z
    # glass ring the camera falls through: the same picture as the end of shot 00
    ring = P("w1_spacer_a", at=(-48, -43, 330))
    ring.scale = (10, 10, 10)
    c = (30, -15, 10)
    L = [card((-230, -190, 270), c, (90, 330), 5.2 * .4), card((60, 320, 210), c, (460, 40), 6 * .4, COOL), card((330, -30, 130), c, (36, 330), 4.6 * .4, COOL), card((20, 30, 420), c, (300, 160), 2.6 * .4, BLUE)]
    gold = card((150, -120, 70), (45, -30, 20), (14, 60), .55 * .4, WARM)
    rim = card((-48 + RIM[0], -43 + RIM[1], 330 + RIM[2]), (-48, -43, 330), (300, 60), RIM_WATTS, COOL)
    base = set(bpy.context.scene.objects)
    X.feature([e, ring], .16)                                         # the floor and the room stay dark behind the text
    twins = [o for o in bpy.context.scene.objects if o not in base]
    level, ringlight = dimmer([*L, gold, *[o for o in twins if o.data.color[2] >= .5]]), dimmer([rim])
    for o in twins:
        o.hide_render = o.data.color[2] < .5                          # the gold light belongs to the desk only
    only(rim, [ring])
    W["level"] = level
    cam = K.camera([(2.8, (-48, -43.7, 735), (-48, -43, 275), 40, 22, (-48, -43, 470)),
                    (3.0, (-48, -43.6, 595), (-48, -43, 135), 40, 22, (-48, -43, 330)),
                    (3.45, (-54, -78, 330), (-50, -20, 10), 39, 16, (-52, -10, 12)),
                    (4.1, (-128, -158, 116), (-46, -4, 13), 32, 13, (-50, -4, 12)),
                    (5.2, (-84, -172, 122), (-26, -2, 13), 30, 13, (-34, 0, 12)),
                    (6.3, (-34, -186, 188), (18, 2, 16), 34.5, 14, (44, 8, 14)),
                    (7.8, (-26, -186, 198), (22, 0, 17), 34, 14, (44, -30, 14)),
                    (9.3, (4, -150, 106), (48, 52, 33), 25, 11, (50, 72, 40)),
                    (10., (6, -148, 104), (49, 53, 33), 25, 11, (50, 72, 40))], 0)

    def pen(t):
        """Pen place on the sheet and its height above the paper."""
        first, last = S[0], S[-1]
        if t < first[3]:
            return (*first[5][0], 12 * (1 - ss(4.1, 4.4, t)))
        for a, b in zip(S, S[1:] + [None]):
            if t <= a[4]:
                k = (t - a[3]) / (a[4] - a[3])
                return (*a[1](.35 * k * k * (3 - 2 * k) + .65 * k), 0)
            if b and t < b[3]:
                k = ss(a[4], b[3], t)
                p, q = a[1](1), b[1](0)
                return (*(K.mix(m, n, k) for m, n in zip(p, q)), 1.4 * math.sin(math.pi * k))
        k = ss(last[4], last[4] + .7, t)
        return (*(K.mix(m, n, k) for m, n in zip(last[1](1), (-66, 8))), 7 * k)

    def pose(t):
        unroll(key(t, (3.2, 14.), (5.15, 150.)))
        x, y, z = pen(t)
        u, f = X.arm_pose(x + X.SHEET_X + 72, y - 2 - 78)
        D["arm"].rotation_euler.z, D["fore"].rotation_euler.z, lift.location.z = math.radians(u), math.radians(f), lift0 + z * MM
        for o, at, d, a, b, pts in S:
            k = K.clamp((t - a) / (b - a))
            K.run(o, .35 * k * k * (3 - 2 * k) + .65 * k)
        for o, z0 in clips:
            q = ss(5.1, 5.5, t)
            o.location.z = z0 + 26 * MM * (1 - q)
            K.hide(o, q <= 0)
        y = key(t, (6.42, rows[0]), (6.72, rows[1]), (7.2, rows[1]), (7.62, rows[2]))
        for o in ride:
            o.location.y = y * MM
        D["stamp"].location.z = (top + .2 + key(t, (5.95, 12.), (6.15, 0.), (6.2, 0.), (6.42, 12.), (6.72, 12.), (6.92, 0.), (6.97, 0.), (7.2, 12.), (7.55, 12.), (7.95, 5.))) * MM
        for o, at in zip(prints, (6.15, 6.92)):
            o.hide_render = t < at
        ring.hide_render = t > 4.2
        level(ss(3.0, 3.8, t))
        ringlight(1 - ss(3.2, 3.5, t))
        g = ss(7.9, 9.2, t)
        aim(gold, [K.mix(a, b, g) for a, b in zip((150, -120, 70), (150, -20, 95))], [K.mix(a, b, g) for a, b in zip((45, -30, 20), (50, 74, 36))])
        cam(t)
        bpy.context.scene.camera.data.shift_x = -.17 * ss(3.6, 5.2, t)
    return pose


# ---------------------------------------------------------------- S02 and S03: archive and overview. Places are those of the round room.
O_CAM = ((0, -800, 600), (0, -8, 18), 23, 13, (0, -40, 25))           # the one overview; it never changes


def s02():
    base = s01(more=True)
    S, A, R = bpy.context.scene, W["archive"], W["around"]
    back = PLACE.inverted()
    at = lambda p: tuple(v / MM for v in back @ (Vector(p) * MM))
    view = lambda t, p, q, a, f, g: (t, at(p), at(q), a, f, at(g))
    old = {o for o in S.objects if o.type == "LIGHT"}
    lamp = lambda p, q, *k: card(at(p), at(q), *k)
    # archive light: full on the archive, little on the rest
    c = (0, 0, 32)
    near = [lamp((-150, -230, 210), c, (60, 260), 1.9), lamp((10, 330, 250), c, (420, 40), 3.0, COOL), lamp((270, -70, 150), c, (36, 300), 1.6, COOL), lamp((0, 0, 380), c, (240, 160), .9, BLUE)]
    warm = lamp((-60, -190, 70), (0, -80, 30), (10, 70), .16, WARM)
    was = {o for o in S.objects if o.type == "LIGHT"}
    X.feature([A["root"]], .16, [*near, warm])
    near += [o for o in S.objects if o.type == "LIGHT" and o not in was]
    # overview light, as in the approved-look still
    c = (0, 0, 20)
    wide = [lamp((-520, -420, 640), c, (180, 700), 8.4), lamp((0, 330, 520), c, (900, 70), 10.9, COOL), lamp((560, -160, 330), c, (60, 700), 5.5, COOL), lamp((0, 0, 900), c, (700, 500), 3.8, BLUE),
            lamp((0, 250, 150), (0, 430, 150), (700, 60), 1.5, BLUE), lamp((-60, -260, 120), (0, 30, 40), (20, 120), .46, WARM)]
    first, archive, over = W["level"], dimmer([*near, warm]), dimmer(wide)
    # the second plate and the running light
    p1 = A["plate"]
    p2 = P("w4_plate", A["root"])
    obj("plate_print_b", K.sheet_me(19.4, 19.4, K.picture("plate_b")), None, p2, (0, -3, 1.5))
    pulses = {n: bpy.data.objects[f"path_{n}_pulse"] for n in ("left", "right", "slot")}
    glowbar = next(o for o in W["scan"].children if o.name.startswith("w4_scan_light"))
    end = K.camera([(9.3, (4, -150, 106), (48, 52, 33), 25, 11, (50, 72, 40)),
                    (10., (6, -148, 104), (49, 53, 33), 25, 11, (50, 72, 40)),
                    view(11.1, (22, -222, 98), (0, -72, 31), 23, 11, (0, -95, 28)),
                    view(12.3, (92, -150, 86), (22, 2, 38), 26, 12, (18, -22, 44)),
                    view(13.6, (132, -74, 96), (22, 26, 42), 27, 12, (48, 28, 46)),
                    view(14.6, (70, -214, 130), (2, -46, 32), 27, 12, (0, -92, 28)),
                    view(15.4, (38, -330, 240), (0, -12, 30), 26, 12, (0, -20, 40)),
                    view(16.9, *O_CAM), view(17.5, *O_CAM)], 0)

    turn = lambda t: 72 * ss(10.9, 12.3, t) + 36 * ss(14.4, 15.2, t)
    sweep = lambda t: -62 + 106 * ss(12.25, 13.7, t) - 106 * ss(15.1, 16.2, t)

    def passed(kind, a, b):
        """Folder -> moment the scanner stands over it, for the folders with this word."""
        out = {}
        for i in range(kind, 30, 3):
            for k in range(200):
                t = a + (b - a) * k / 199
                d = lambda s: (12 * i + turn(s) - sweep(s) + 180) % 360 - 180
                if abs(d(t)) < 30 and abs(d(t + .008)) < 30 and d(t) * d(t + .008) <= 0:
                    out[i] = t
                    break
        return out
    hits = [passed(0, 12.25, 13.7), passed(1, 15.1, 16.2)]
    print("LIT first", hits[0], "second", hits[1])

    def slide(p, y, k):
        """Plate in front of the reader (y before its rest place), at rest (k 0) or fully in (k 1)."""
        p.location = Vector((0, -113 + 20.2 * k - y, 28.1)) * MM

    def pose(t):
        base(t)
        first(1 - ss(10.2, 11.2, t))
        archive(ss(10.1, 11.1, t) * (1 - ss(15.0, 16.4, t)))
        over(ss(14.7, 16.5, t))
        away = t >= SWAP                                              # these change place while they are out of the picture
        K.hide(R["values"], not away)
        K.hide(R["badge"], not away)
        K.hide(W["desk"]["badge"], away)
        slide(p1, 0, ss(10.4, 11.5, t))
        K.hide(p1, t > 14.1)
        slide(p2, 52 * (1 - ss(13.9, 14.8, t)), 0)
        K.hide(p2, t < 13.5)
        A["turn"].rotation_euler.z = math.radians(turn(t))
        W["scan"].rotation_euler.z = math.radians(sweep(t))
        K.show(glowbar, .35 + 1.3 * (ss(12.1, 12.3, t) * (1 - ss(13.6, 13.9, t)) + ss(14.9, 15.2, t) * (1 - ss(16.1, 16.5, t))), X.BLUE_LIGHT)
        for i, g in enumerate(W["tabs"]):
            k = ss(hits[0][i], hits[0][i] + .22, t) * (1 - ss(14.1, 14.5, t)) if i in hits[0] else 0
            if i in hits[1]:
                k = ss(hits[1][i], hits[1][i] + .22, t)
            g.color = (*X.GOLD_LIGHT, .9 * k)
        for n in ("left", "right"):
            K.run(pulses[n], K.key(t, (17., 0.), (18.1, 1.)), 0, .7 + .9 * ss(17., 17.2, t) * (1 - ss(18.1, 18.7, t)), X.GOLD_LIGHT)
        pulses["slot"].hide_render = True
        end(t)
        cam = S.camera
        cam.data.shift_x = -.17 + .17 * ss(10.2, 11.4, t)
        q = ss(16., 17., t)                                           # at rest the overview stands perfectly still
        p, a = Vector(at(O_CAM[0])) * MM, Vector(at(O_CAM[1])) * MM
        cam.location = cam.location.lerp(p, q)
        cam.rotation_euler = cam.rotation_euler.to_quaternion().slerp((a - p).to_track_quat("-Z", "Y"), q).to_euler()
    return pose


SWAP = 12.4


def check(times, pose):
    from bpy_extras.object_utils import world_to_camera_view as view
    S = bpy.context.scene
    S.render.resolution_x, S.render.resolution_y = 1280, 720
    seen = {}
    for t in times:
        pose(t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        G = []
        for o in S.objects:
            if o.type not in ("MESH", "CURVE") or o.hide_render or o.name.startswith(("floor", "wall", "path", "txt", "slat", *(() if SHOT == "02" else ("w4_", "plate")), "line", "blueprint", "stamp_REQ", "stamp_DEL", "AST_005")):
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            if not me or not me.polygons:
                continue
            v = [o.matrix_world @ p.co for p in me.vertices]
            f = [tuple(p.vertices) for p in me.polygons]
            G.append((o.name, BVHTree.FromPolygons(v, f), Vector(map(min, *v)), Vector(map(max, *v))))
            ev.to_mesh_clear()
        if SHOT == "02":
            G = [g for g in G if g[0].startswith(("w4_", "w3_badge", "w7_", "w6_h", "w5_p"))]
        near = [g[0] for g in G if (g[1].find_nearest(S.camera.location)[3] or 9) < .006]
        for i, a in enumerate(G):
            for b in G[i + 1:]:
                if all(a[2][k] < b[3][k] and b[2][k] < a[3][k] for k in range(3)):
                    n = len(a[1].overlap(b[1]))
                    if n and (SHOT != "02" or any(w in a[0] + b[0] for w in ("plate", "scan"))):
                        seen.setdefault(" x ".join(sorted((a[0], b[0]))), []).append(f"{t}:{n}")
        mark = {"00": ("w1_face", "lens_2", "w1_board"), "01": ("w3_pen", "w3_stamp_head", "w3_badge_card"), "02": ("w5_plate", "w6_housing", "w3_badge_card", "w3_badge_card.001", "w4_reader", "w4_hub")}[SHOT]
        at = {m: [round(q, 2) for q in (lambda c: (c.x, 1 - c.y))(view(S, S.camera, bpy.data.objects[m].matrix_world.translation))] for m in mark}
        print("AT", t, at, "camera touches", near, flush=True)
    for k, v in sorted(seen.items()):
        print("CUT", k, v)


A = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = A[:2]
T0 = time.time()
pose = {"00": s00, "01": s01, "02": s02}[SHOT]()
if OUT == "check":
    check([float(v) for v in A[2].split(",")], pose)
    print("DONE", SHOT, round(time.time() - T0, 1), "s")
    sys.exit()
K.setup(int(A[3]), int(A[4]), int(A[5]))
a, b = (round(v * FPS) for v in SHOTS[SHOT])
step = int(A[6]) if len(A) > 6 else 1
frames = range(a, b, step) if A[2] == "all" else [round(float(v) * FPS) for v in A[2].split(",")]
Path(OUT).mkdir(parents=True, exist_ok=True)
for f in frames:
    p = Path(OUT) / f"f_{f:05}.png"
    if p.exists():
        continue
    t0 = time.time()
    pose(f / FPS)
    bpy.context.scene.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", SHOT, round(time.time() - T0, 1), "s")
