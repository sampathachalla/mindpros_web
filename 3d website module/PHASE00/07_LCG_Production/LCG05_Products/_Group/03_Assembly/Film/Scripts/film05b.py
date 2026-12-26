"""LCG05: eight short films that replace the drawn graphics of P04-C03 (three categories) and P04-C05 (network, four capabilities).
  blender -b --factory-startup --python-exit-code 3 -P film05b.py -- NAME[,NAME] OUT all|0,30,59 SAMPLES [scale]
NAME: sol01 sol02 sol03 net ai01 ai02 ai03 ai04. Writes OUT/NAME/f_00000.png. Finished pictures are kept.
Same stories, places and order as the drawings (site: art.js, animation.gsap.js). Lengths in mm; parts: make_parts.py; devices: P04-C02."""
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parents[1]
C02 = Path(r"F:\mindpros\07_LCG_Production\LCG05_Products\P04-C02_Five_Product_Showcase\07_Blender")
sys.path[:0] = [r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts", str(C02 / "Scripts")]
import film05 as F  # noqa: E402
import kit as K  # noqa: E402
from kit import clamp, mix, ss  # noqa: E402

K.ART = HERE / "Art"
ACC, PALE, GOLD, WARM = F.hexa("#429BFF"), F.hexa("#CFE4FF"), F.hexa("#FFD05B"), (1, .62, .28)
SIZE = {"sol": (960, 600), "net": (960, 624), "ai0": (640, 400)}
COUNT = {"sol": 90, "net": 120, "ai0": 60}
LIB = {}
# LCG05_BARE=1: the parts alone, for the page itself. Table and board stay as holdouts (what rises
# through them still comes out of nothing), no grooves or bolts, transparent background.
BARE = os.environ.get("LCG05_BARE") == "1"


# ---------------------------------------------------------------- materials and parts
def surface(name):
    if name in ("LIGHT", "CORE", "WARM", "BAR"):
        return K.glow("L5_" + name, {"LIGHT": 5, "CORE": 3.2, "WARM": 2.4, "BAR": 2.2}[name])
    T = {"ALU": ((.58, .6, .63), .3, 1, .05, .03), "STEEL": ((.5, .51, .53), .27, 1, 0, 0), "DARK": ((.045, .049, .057), .36, .8, .05, .03), "RUBBER": ((.014, .015, .017), .75, 0, .08, .4),
         "GLASS": ((.004, .005, .008), .16, 0, 0, 0), "STONE": ((.74, .73, .69), .55, 0, .08, .25), "PAPER": ((.82, .81, .77), .7, 0, .04, .15), "BLUE": ((.02, .09, .3), .42, 0, .08, .25, .1),
         "BRASS": ((.8, .56, .24), .26, 1, .1, .06), "GOLD": ((.95, .68, .28), .22, 1, .05, .02), "PCB": ((.004, .016, .03), .5, 0, .06, .06, .2), "LENS": ((.006, .012, .04), .03, 0, 0, 0, 1),
         "SLAB": ((.03, .033, .04), .42, .75, .05, .04), "GROOVE": ((.004, .004, .005), .6, 0, 0, 0), "TABLE": ((.004, .0062, .0115), .5, 0, 0, 0)}[name]
    m = K.mat("L5_" + name, *T)
    if name in ("GLASS", "TABLE"):       # quiet: what stands on it must stay readable
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .16 if name == "GLASS" else .3
    return m


def load():
    """Piece name -> mesh in metres."""
    LIB.clear()
    bpy.ops.import_scene.gltf(filepath=str(HERE / "Sculta" / "LCG05_parts_v001.glb"))
    bpy.context.view_layer.update()
    for o in [o for o in bpy.context.selected_objects]:
        if o.type == "MESH":
            me = o.data.copy()
            me.transform(o.matrix_world)
            names = [m.name.split(".")[0] for m in me.materials if m]
            me.materials.clear()
            for n in names:
                me.materials.append(surface(n))
            LIB[o.name.split(".")[0]] = me
    for o in list(bpy.context.selected_objects):
        bpy.data.objects.remove(o)


class Item:
    """One thing made of its pieces, hung on an empty."""

    def __init__(self, name, at=(0, 0, 0), turn=(0, 0, 0), scale=1., parent=None):
        self.e = K.empty(name, parent, at, turn)
        self.e.scale = (scale,) * 3
        self.p = {}
        for n, me in LIB.items():
            if n.startswith(name + "__"):
                o = self.p[n.split("__")[1]] = K.obj(n, me, None, self.e)
                K.tint(o, WARM if n.endswith("windows") else GOLD if n == "arm__bar" else ACC, 0)
        if not self.p:
            raise SystemExit("no such part: " + name)

    def light(self, k, rgb=None, only=None):
        for n, o in self.p.items():
            if not only or n in only:
                K.tint(o, rgb or tuple(o.color)[:3], k)

    def put(self, at=None, turn=None):
        K.put(self.e, at, turn)


class Line:
    """A light line let into the board: dark groove, and the light that runs in it."""

    def __init__(self, pts, z=0., r=1.1, rgb=ACC, groove=True):
        pts = [(x, y, z) for x, y in pts] if len(pts[0]) == 2 else pts
        if groove and not BARE:
            g = K.wire("groove", pts, r * 1.7, surface("GROOVE"))
            g.scale.z = .18
        self.o = K.tint(K.wire("light", pts, r, K.glow("L5_LINE", 5)), rgb, 0)
        self.d = K.tint(K.wire("pulse", pts, r * 1.6, K.glow("L5_LINE", 5)), PALE, 0)

    def set(self, head, k=.55, pulse=None, rgb=None):
        K.run(self.o, head, 0, k, rgb)
        if pulse is not None and 0 < pulse < 1.15:
            K.run(self.d, pulse, pulse - .16, 1.6)
        else:
            K.show(self.d, 0)


def board(w, d, h=14, r=10):
    b = K.obj("board", K.prism_me(K.rr(w, d, r), h, surface("SLAB"), 1.2, -h))
    if BARE:
        b.is_holdout = True
        return b
    for i in range(4):
        K.obj("bolt", K.cyl_me(3.2, 1.2, surface("STEEL"), 6, .3), None, None, ((i % 2 * 2 - 1) * (w / 2 - 11), (i // 2 * 2 - 1) * (d / 2 - 11), -.2))
    return b


def stage(size, k=1., low=-14, sides=True):
    """Dark studio, seen from the front and above: the table falls off into the page's own dark blue."""
    K.studio(floor=False, sky=.004)
    K.obj("table", K.box_me(6000, 6000, 20, surface("TABLE"), 0, z0=low - 20)).is_holdout = BARE
    K.three((0, 0, 20), size, k)[3].visible_glossy = False
    if sides:
        K.card((-1.3 * size, .5 * size, .5 * size), (0, 0, 10), (.12 * size, 1.3 * size), 1.6 * k * (size / 400) ** 2, (.45, .66, 1), "blue side")
    load()


def view(aspect, a, b, stop=9.):
    """Two camera places (azimuth, height angle, distance, target, view angle); the film goes from one to the other and never stands still."""
    def go(p):
        x = p * p * (3 - 2 * p) * .7 + p * .3
        az, el, far, fov = (mix(a[i], b[i], x) for i in (0, 1, 2, 4))
        q = Vector([mix(u, v, x) for u, v in zip(a[3], b[3])]) * K.MM
        az, el = math.radians(az), math.radians(el)
        c = K.S.camera
        c.location = q + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * far * K.MM
        c.rotation_euler = (q - c.location).to_track_quat("-Z", "Y").to_euler()
        c.data.sensor_width = 36
        c.data.angle = 2 * math.atan(math.tan(math.radians(fov) / 2) * aspect)
        c.data.dof.focus_distance, c.data.dof.aperture_fstop = far * K.MM, stop
    return go


P = lambda x, y: (x - 240, 150 - y)          # drawing (480 x 300) to board
A = 1.6


# ---------------------------------------------------------------- the three categories
def sol01():
    """A document is read, its content becomes a workflow, and an approval closes it."""
    stage(430)
    board(500, 270)
    x, y = P(84, 150)
    Item("tray", (x, y, 0))
    for i in range(4):
        K.obj("page", K.box_me(94, 127, .3, surface("PAPER"), 0), None, None, (x + .5 * (i % 2), y - .4 * (i % 3), 4.2 + .4 * i), (0, 0, (-.5, .4, -.2, .3)[i]))
    K.obj("top page", K.sheet_me(94, 127, K.picture("form_0")), None, None, (x, y, 6))
    Item("clip", (x, y + 58, 5.6))
    scan = Item("scan", (x, y + 58, 0))
    spot = K.card((x, y, 13), (x, y, 0), (92, 5), .0, PALE, "scan light")
    nodes = [Item("puck", (*P(*c), 0)) for c in ((205, 85), (205, 215), (300, 150))]
    seal = Item("seal", (*P(402, 150), 0))
    bend = lambda a, b, m: [a, (m, a[1]), (m, b[1]), b]
    n = [P(205, 85), P(205, 215), P(300, 150)]
    L = [Line(bend((-97, 24), (n[0][0] - 20, n[0][1]), -78)), Line(bend((-97, -24), (n[1][0] - 20, n[1][1]), -78)),
         Line(bend((n[0][0] + 20, n[0][1]), (n[2][0], 20), n[2][0])[:2] + [(n[2][0], n[0][1]), (n[2][0], 20)]), Line([(n[1][0] + 20, n[1][1]), (n[2][0], n[1][1]), (n[2][0], -20)]),
         Line([(n[2][0] + 20, 0), (P(402, 0)[0] - 40, 0)])]
    chips = [K.obj("read line", K.box_me(w, 2.6, 1.2, K.glow("L5_CORE", 3.2), .5), None, None, (x, y + 40 - 24 * i, 8)) for i, w in enumerate((64, 52, 60, 40))]
    cam = view(A, (-11, 41, 830, (-10, -2, 0), 21.5), (8, 46, 800, (4, -2, 0), 21.5))

    def pose(p):
        t = p * 3.7
        u = ss(.15, 1.25, t)
        sy = y + 58 - 112 * u
        scan.put((x, sy, 0))
        on = ss(.05, .25, t) * (1 - ss(1.2, 1.5, t))
        scan.light(.25 + 1.3 * on, PALE)
        spot.location = Vector((x, sy - 4, 13)) * K.MM
        spot.data.energy = .05 * on
        for i, c in enumerate(chips):
            a = ss(.45 + .2 * i, 1.35 + .2 * i, t)
            q = n[(0, 1, 2, 2)[i]]
            at = (mix(x, q[0], a), mix(y + 40 - 24 * i, q[1], a), 8 + 46 * math.sin(math.pi * a) + 2 * a)
            K.put(c, at)
            c.scale.x = mix(1, .16, a)
            K.show(c, 1.1 * ss(.35 + .2 * i, .5 + .2 * i, t) * (1 - ss(.94, 1, a)), PALE)
        for i, k in enumerate(nodes):
            k.light(.12 + .85 * ss(1.25 + .25 * i, 1.5 + .25 * i, t))
        for i, l in enumerate(L):
            s = (1.2, 1.3, 1.7, 1.8, 2.25)[i]
            l.set(ss(s, s + .55, t), .5, (t - s - .75) / .6)
        ok = ss(2.65, 2.95, t)
        seal.light(.12 + 1. * ok, ACC, ("ring",))
        seal.light(.05 + 1. * ok, PALE, ("check",))
        K.put(seal.p["check"], (0, 0, -3.6 * (1 - ok)))
        K.put(seal.p["teeth"], None, (0, 0, -60 * (1 - ss(2.3, 2.95, t))))
        K.put(seal.p["screws"], None, (0, 0, -60 * (1 - ss(2.3, 2.95, t))))
        cam(p)
    return pose


def sol02():
    """A plan becomes a public building, and the building is joined to departments, reporting and controls."""
    stage(440, 1.05)
    board(500, 300)
    grid = K.glow("L5_GRID", .5)
    for i in range(0 if BARE else 23):        # bare: no floor grid, it reads as a surface
        K.tint(K.obj("grid", K.box_me(.35, 270, .12, grid, 0), None, None, (-220 + 20 * i, 0, 0)), ACC, .16)
    for i in range(0 if BARE else 14):
        K.tint(K.obj("grid", K.box_me(460, .35, .12, grid, 0), None, None, (0, -130 + 20 * i, 0)), ACC, .16)
    s, by = .8, 18
    hall = Item("hall", (0, by, 0), (0, 0, 0), s)
    for i in range(6):
        Item("column", ((i - 2.5) * 30, -30, 18), parent=hall.e)
    for sx in (-1, 1):
        for j in range(2):
            Item("column", (sx * 75, 2 + 32 * j, 18), parent=hall.e)
    roof = Item("roof", (0, 0, 73), parent=hall.e)
    w, d = 102 * s + 5, 56 * s + 5
    plan = [Line([(-w, by - d), (w, by - d), (w, by + d), (-w, by + d), (-w, by - d)], r=.8, groove=False)]
    plan += [Line([(0, -140), (0, by - d)], r=.5, groove=False), Line([(-230, by), (-w, by)], r=.5, groove=False), Line([(w, by), (230, by)], r=.5, groove=False)]
    spots = [(-178, 76), (-178, -58), (178, 76), (178, -58)]
    tiles = [Item("tile", (*q, 0)) for q in spots]
    Item("binder", (-186, 76, 7.8), (0, 0, 8))
    Item("binder", (-172, 80, 18.6), (0, 0, -6), .92)
    for i in range(5):
        K.obj("page", K.box_me(34, 44, .4, surface("PAPER"), 0), None, None, (-178, -58, 7.8 + .5 * i), (0, 0, 90 + (-3, 2, -1, 4, 0)[i]))
    K.obj("top page", K.sheet_me(34, 44, K.picture("form_1")), None, None, (-178, -58, 10.6), (0, 0, 90))
    bars = [Item("bar", (156 + 14.5 * i, 78, 7.6), scale=.36) for i in range(4)]
    for i, b in enumerate(bars):
        b.p["blue"].hide_render, b.p["steel"].hide_render = i != 3, i == 3
    lock = Item("lock", (178, -58, 7.6), (0, 0, -12), 1.25)
    L = [Line([(-w, 46), (-112, 46), (-112, 76), (-138, 76)]), Line([(-w, -10), (-112, -10), (-112, -58), (-138, -58)]),
         Line([(w, 46), (112, 46), (112, 76), (138, 76)]), Line([(w, -10), (112, -10), (112, -58), (138, -58)])]
    cam = view(A, (12, 34, 900, (0, 0, 22), 22), (-10, 28, 860, (0, 0, 32), 22), 10)

    def pose(p):
        t = p * 3.6
        for i, l in enumerate(plan):
            l.set(ss(.0 + .1 * i, .75 + .1 * i, t), .45 - .2 * ss(2.2, 2.8, t))
        hall.put((0, by, mix(-108, 0, ss(.55, 1.95, t))))
        hall.light(.8 * ss(2.0, 2.5, t), WARM, ("windows",))
        roof.light(.15 + .9 * ss(1.9, 2.3, t), ACC, ("emblem",))
        for i, l in enumerate(L):
            a = 1.9 + .12 * i
            l.set(ss(a, a + .6, t), .5, (t - a - .65) / .6)
        for i, b in enumerate(bars):
            b.e.scale.z = .36 * mix(.06, (.5, .78, .36, 1)[i], ss(2.35 + .1 * i, 2.95 + .1 * i, t))
            b.light(.12 + .75 * ss(2.5, 2.9, t), ACC)
        K.put(lock.p["shackle"], (0, 0, mix(26, 19.5, ss(2.6, 2.9, t))))
        cam(p)
    return pose


def sol03():
    """Separate applications come together, joined by operational paths, permissions and support."""
    stage(440)
    board(500, 290)
    at = [P(88, 88), P(240, 72), P(392, 96), P(138, 228), P(328, 228)]
    off = [(-54, 34, -14), (10, 60, 10), (58, 26, 16), (-46, -50, 12), (38, -54, -10)]
    mods = []
    for i, q in enumerate(at):
        m = Item("mod", (*q, 0))
        mods.append((m, Item(f"ic{i}", (0, 0, 0), parent=m.e)))
    L = [Line([(at[0][0] + 30, at[0][1]), (-66, at[0][1]), (-66, at[1][1]), (at[1][0] - 30, at[1][1])]), Line([(30, at[1][1]), (88, at[1][1]), (88, at[2][1]), (at[2][0] - 30, at[2][1])]),
         Line([(at[0][0], at[0][1] - 30), (at[0][0], at[3][1]), (at[3][0] - 30, at[3][1])]), Line([(at[3][0] + 30, at[3][1]), (at[4][0] - 30, at[4][1])]),
         Line([(at[2][0], at[2][1] - 30), (at[2][0], at[4][1]), (at[4][0] + 30, at[4][1])]), Line([(0, at[1][1] - 30), (0, -8), (88, -8), (88, at[4][1] + 30)])]
    p1, p2 = Item("puck", (-7, at[3][1], 0), scale=.95), Item("puck", (44, -8, 0), scale=.95)
    lock, key = Item("lock", (-7, at[3][1] + 1, 10), (0, 0, -6), .82), Item("key", (44, -8, 10.4), (0, 0, 24), .95)
    mast = Item("mast", (212, 94, 0), scale=1.15)
    waves = []
    for r in (13, 21, 29):
        for s in (-1, 1):
            pts = [(212 + s * math.cos(math.radians(a)) * r, 94, 45 + math.sin(math.radians(a)) * r) for a in range(-42, 43, 6)]
            waves.append(K.tint(K.wire("wave", pts, .8, K.glow("L5_LINE", 5)), PALE, 0))
    cam = view(A, (10, 43, 880, (4, 4, 8), 22.5), (-9, 39, 830, (4, 4, 8), 22))

    def pose(p):
        t = p * 3.5
        for i, (m, ic) in enumerate(mods):
            a = ss(.05 + .12 * i, 1.15 + .12 * i, t)
            dx, dy, r = off[i]
            m.put((at[i][0] + dx * (1 - a), at[i][1] + dy * (1 - a), 52 * (1 - a) ** 1.4), (0, 0, r * (1 - a)))
            ic.light(.1 + .85 * ss(1.1 + .15 * i, 1.4 + .15 * i, t))
        for i, l in enumerate(L):
            s = 1.25 + .1 * i
            l.set(ss(s, s + .6, t), .5, (t - s - .8) / .7)
        for i, k in enumerate((p1, p2)):
            k.light(.1 + .8 * ss(2.1 + .2 * i, 2.4 + .2 * i, t))
        K.put(lock.p["shackle"], (0, 0, mix(26, 19.5, ss(2.2, 2.5, t))))
        key.put((44, -8, 10.4), (0, 0, mix(-50, 24, ss(2.2, 2.8, t))))
        mast.light(.1 + 1. * ss(2.4, 2.6, t))
        for i, w in enumerate(waves):
            j = i // 2
            K.show(w, .8 * ss(2.5 + .18 * j, 2.7 + .18 * j, t) * (.7 + .3 * math.sin(t * 7 - j * 1.4)))
        cam(p)
    return pose


# ---------------------------------------------------------------- the network of the five products
def net():
    stage(700, 1.1, 0)
    cpu = Item("cpu", (0, 0, 0))
    r = random.Random(505)
    pts = []
    for i in range(14):
        a = i / 14 * 2 * math.pi + r.uniform(-.08, .08)
        q = (96 if i % 2 else 148) + r.uniform(-8, 10)
        pts.append((math.cos(a) * q * 1.2, math.sin(a) * q * .88))
    studs = [Item("stud", (*q, 0)) for q in pts]
    edges = []
    up = lambda q, z=8.6: (*q, z)
    for i, q in enumerate(pts):
        edges.append(Line([up(q), up(pts[(i + 1) % 14])], r=.55, rgb=GOLD, groove=False))
        if i % 2 == 0:
            edges.append(Line([up(q), up(pts[(i + 2) % 14])], r=.45, rgb=GOLD, groove=False))
        else:
            m = max(abs(q[0]), abs(q[1]))
            edges.append(Line([up(q), up((q[0] / m * 40, q[1] / m * 40), 15)], r=.55, rgb=GOLD, groove=False))
    dash = [K.tint(K.obj("dash", K.box_me(7, 1.2, .5, K.glow("L5_LINE", 5), .2), None, None, (math.cos(a) * 214, math.sin(a) * 150, 0), (0, 0, math.degrees(math.atan2(150 * math.cos(a), -214 * math.sin(a))))), GOLD, 0)
            for a in (i / 60 * 2 * math.pi for i in range(60))]
    # the five devices of the showcase as models, each on its stand
    F.colours()
    slots = [(math.cos(math.radians(a)) * 300, math.sin(math.radians(a)) * 196) for a in (90, 18, -54, -126, -198)]
    stands, spokes = [], []
    light = C02 / "Film" / "v001"
    for k, q in enumerate(slots):
        rgb = F.hexa(F.PRODUCTS[k]["main"])
        st = Item("stand", (*q, 0), scale=1.12)
        st.light(.9, rgb)
        top = K.empty("model", st.e, (0, 0, 7.2))
        inner = K.empty("inner", top)
        obs = F.bring("display_ops_v002" if k == 0 else F.PRODUCTS[k]["device"], k, inner)
        for n, o in list(obs.items()):
            if n.startswith("gate"):
                bpy.data.objects.remove(o)
                obs.pop(n)
        m = F.screen_mat(k)
        pic = F.light_image(k, 150, light)
        if pic:
            m.node_tree.nodes["PIC"].image = bpy.data.images.load(str(pic), check_existing=True)
        m.node_tree.nodes["LIGHT"].inputs["Strength"].default_value = 1.5
        m.node_tree.nodes["GLASS"].inputs[1].default_value = .3
        if k == 0:
            F.screen("s", 2.4, 1.35, m, inner, (0, 0, .0166))
        elif k == 1:
            F.screen("s", .52, .3, m, F.node((0, 1.2, .04), 0, -18.3, inner), (0, 0, .0266))
        elif k == 2:
            F.screen("s", .476, .268, m, F.node((0, 1.3, -.0675), 0, -10, inner), (0, .008, .0313))
        elif k == 4:
            F.screen("s", .286, .179, m, F.node((0, 0, 0), 0, -20, obs["laptop_lid"]), (0, .112, .0014))
        K.S.frame_set(80)
        bpy.context.view_layer.update()
        base = inner.matrix_world.inverted()
        box = [base @ o.matrix_world @ Vector(c) for o in obs.values() if o.type == "MESH" for c in o.bound_box]
        lo, hi = ([f(v[i] for v in box) for i in range(3)] for f in (min, max))
        s = min(.088 / (hi[0] - lo[0]), .112 / (hi[2] - lo[2]), .098 / (hi[1] - lo[1]))
        print(f"DEVICE {k} size {[round(b - a, 2) for a, b in zip(lo, hi)]} scale {s:.4f}")
        inner.scale = (s,) * 3
        inner.location = (-(lo[0] + hi[0]) / 2 * s, -(lo[1] + hi[1]) / 2 * s, -lo[2] * s)
        top.rotation_euler.z = math.radians((0, -16, -10, 10, 16)[k])
        stands.append((st, rgb))
        n = math.hypot(*q)
        a, b = Vector(q) * (1 - 54 / n), Vector(q) / max(abs(q[0]), abs(q[1])) * 60
        side = Vector((-q[1], q[0])) * .1
        c = [a * (1 - v) ** 2 + ((a + b) / 2 + side) * 2 * v * (1 - v) + b * v * v for v in (i / 14 for i in range(15))]
        spokes.append(Line([(v.x, v.y) for v in c], r=1.1, rgb=GOLD))
    cam = view(960 / 624, (-10, 49, 1500, (0, -8, 14), 22.5), (3, 45, 1400, (0, -4, 18), 22.5), 11)

    def pose(p):
        t = p * 4.3
        c = ss(1.9, 2.9, t)
        rgb = tuple(mix(a, b, c) for a, b in zip(GOLD, ACC))
        cpu.light(.1 + .9 * ss(.1, .6, t), rgb, ("ring",))
        cpu.light(.1 + .9 * ss(.25, .7, t) + .7 * math.exp(-((t - 3.5) / .2) ** 2), PALE, ("core",))
        for i, e in enumerate(edges):
            a = .4 + .045 * i
            e.set(ss(a, a + .5, t), .32, None, rgb)
        for i, s in enumerate(studs):
            s.light(.08 + .8 * ss(.6 + .05 * i, .85 + .05 * i, t), rgb)
        for i, d in enumerate(dash):
            K.tint(d, rgb, .22 * ss(.4 + .02 * i, .7 + .02 * i, t))
        for i, ((s, own), q) in enumerate(zip(stands, slots)):
            a = ss(.5 + .13 * i, 1.75 + .13 * i, t)
            s.put((q[0] * mix(1.25, 1, a), q[1] * mix(1.25, 1, a), 0))
            s.light(.15 + .75 * ss(1.6 + .13 * i, 1.9 + .13 * i, t), own)
            b = 1.95 + .1 * i
            spokes[i].set(ss(b, b + .6, t), .45, (t - 2.8 - .1 * i) / .65, rgb)
        cam(p)
    return pose


# ---------------------------------------------------------------- the four capabilities
def ai01():
    """Approved information: only checked documents go into the archive."""
    stage(260, 1., 0)
    vx = 44
    vault = Item("vault", (vx, 26, 0))
    levels = [Item("level", (vx, 26 - 35.8, 26 + 16 * i)) for i in range(3)]
    seal = Item("seal", (-70, 40, 0), scale=.68)
    sheets = [K.obj("sheet", K.join("sheet", [(K.sheet_me(68, 70, K.picture(f"form_{i}")), (0, 0, .25)), (K.box_me(68, 70, .5, surface("PAPER"), 0, z0=-.3), (0, 0, 0))]).data) for i in range(3)]
    for o in [o for o in K.S.objects if o.name.startswith("sheet") and o not in sheets]:
        bpy.data.objects.remove(o)
    start = [(-78 + 9 * i, -46 - 3 * i, 1 + 1.2 * i, (9, -4, -13)[i]) for i in range(3)]
    cam = view(A, (-24, 27, 600, (-6, 0, 42), 20.5), (-10, 23, 570, (-2, 0, 46), 20.5))

    def pose(p):
        t = p * 2.5
        for i, s in enumerate(sheets):
            j = 2 - i           # the top sheet goes first
            a, b = ss(.15 + .42 * j, .65 + .42 * j, t), ss(.6 + .42 * j, .95 + .42 * j, t)
            x, y, z, r = start[i]
            K.put(s, (mix(x, vx, a), mix(mix(y, -58, a), 24, b), mix(z, 88, a) + 10 * math.sin(math.pi * a) * (1 - a)), (0, 0, r * (1 - a)))
            s.hide_render = b > .97
            levels[j].light(.06 + .8 * ss(.9 + .42 * j, 1.1 + .42 * j, t))
        ok = ss(2.0, 2.25, t)
        seal.light(.1 + ok, ACC, ("ring",)), seal.light(.05 + ok, PALE, ("check",))
        K.put(seal.p["teeth"], None, (0, 0, -60 * (1 - ss(1.7, 2.2, t))))
        cam(p)
    return pose


def ai02():
    """Defined workflows: the pieces come together and the work takes the agreed way."""
    stage(290)
    board(316, 176, r=8)
    a, g, u, d = Item("puck", (-118, 0, 0)), Item("gem", (-26, 0, 0), (0, 0, 45), 1.12), Item("tile", (102, 44, 0), scale=.9), Item("tile", (102, -44, 0), scale=.9)
    m1, m2 = Item("okay", (0, 0, 0), parent=u.e), Item("next", (0, 0, 0), parent=d.e)
    L = [Line([(-98, 0), (-61, 0)]), Line([(9, 0), (36, 0), (36, 44), (66, 44)]), Line([(36, 0), (36, -44), (66, -44)])]
    parts = [(a, (-118, 0), (-46, 0)), (g, (-26, 0), (0, 46)), (u, (102, 44), (48, 16)), (d, (102, -44), (48, -16))]
    cam = view(A, (-14, 40, 640, (-4, -2, 4), 21.5), (12, 45, 620, (0, -2, 4), 21.5))

    def pose(p):
        t = p * 2.6
        for i, (o, q, s) in enumerate(parts):
            k = ss(.05 + .12 * i, .8 + .12 * i, t)
            o.put((q[0] + s[0] * (1 - k), q[1] + s[1] * (1 - k), 34 * (1 - k)))
        for i, l in enumerate(L):
            s = .85 + .15 * i
            l.set(ss(s, s + .4, t), .5, (t - (1.35, 1.7, 2.0)[i]) / .42)
        a.light(.1 + .85 * ss(1.1, 1.35, t))
        g.light(.1 + .85 * ss(1.5, 1.75, t))
        m1.light(.08 + .95 * ss(2.0, 2.2, t), PALE)
        m2.light(.08 + .8 * ss(2.25, 2.45, t), ACC)
        cam(p)
    return pose


class ball:
    """A polished steel ball."""

    def __init__(self):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.0046)
        self.o = bpy.context.object
        self.o.data.materials.append(surface("STEEL"))
        self.o.data.shade_smooth()

    def put(self, at):
        K.put(self.o, at)


def ai03():
    """Measurable outcomes: scattered values settle into one chart."""
    stage(280, 1., 0)
    Item("chart", (0, 0, 0))
    H = (44, 68, 56, 88, 108)
    xs = [-96 + 48 * i for i in range(5)]
    bars = [Item("bar", (x, 4, 5)) for x in xs]
    for i, b in enumerate(bars):
        b.p["blue"].hide_render, b.p["steel"].hide_render = i != 4, i == 4
    r = random.Random(303)
    beads = [(ball(), (r.uniform(-120, 120), r.uniform(-70, -30), r.uniform(20, 130))) for _ in xs]
    top = [(x, 4, 5 + h + 14) for x, h in zip(xs, H)]
    trend = Line(top, r=1.3, rgb=PALE, groove=False)
    cam = view(A, (18, 20, 640, (0, 0, 60), 19.5), (-12, 16, 610, (0, 0, 64), 19.5))

    def pose(p):
        t = p * 2.3
        for i, b in enumerate(bars):
            b.e.scale.z = H[i] / 100 * mix(.08, 1, ss(.7 + .09 * i, 1.35 + .09 * i, t))
        bars[4].light(.08 + .26 * ss(1.4, 1.8, t), ACC)
        for i, (o, s) in enumerate(beads):
            k = ss(.05 + .07 * i, 1. + .09 * i, t)
            o.put(tuple(mix(u, v, k) for u, v in zip(s, top[i])))
        trend.set(ss(1.35, 2.0, t), .7, (t - 1.75) / .5)
        cam(p)
    return pose


def ai04():
    """Human oversight: the work waits at a gate, is looked at, approved, and goes on."""
    stage(290, 1., 0)
    Item("rail", (0, 0, 0))
    Item("gate", (6, 0, 0)).light(.35)
    arm = Item("arm", (6, 0, 20))
    lens = Item("lens", (-34, 0, 48))
    K.obj("post", K.cyl_me(4, 76, surface("STEEL"), 40, .6), None, None, (-34, 42, 0))
    K.obj("foot", K.cyl_me(12, 3, surface("DARK"), 56, .8), None, None, (-34, 42, 0))
    beam = K.card((-34, 0, 31), (-34, 0, 0), (14, 14), 0, PALE, "look")     # below the lens at its lowest, or the lens blocks it
    beam.visible_glossy = False
    seal = Item("seal", (58, -46, 0), scale=.72)
    tok = Item("token", (-126, 0, 9))
    cam = view(A, (-34, 27, 640, (-6, -4, 28), 18.5), (-20, 25, 610, (6, -4, 30), 19))

    def pose(p):
        t = p * 3.2
        x = mix(-126, -34, ss(.1, .8, t)) + 158 * ss(2.35, 3.1, t)
        tok.put((x, 0, 8.6))
        tok.light(.25 + .7 * ss(2., 2.3, t))
        look = ss(.8, 1., t) * (1 - ss(1.85, 2.1, t))
        lens.light(.15 + look, PALE)
        beam.data.energy = .4 * look
        lens.put((-34 + 5 * math.sin((t - .9) * 6) * look, 0, 48 - 7 * look))
        ok = ss(1.9, 2.15, t)
        seal.light(.1 + ok, ACC, ("ring",)), seal.light(.05 + ok, PALE, ("check",))
        K.put(seal.p["teeth"], None, (0, 0, -60 * (1 - ss(1.6, 2.1, t))))
        arm.put((6, 0, mix(20, 53, ss(2.05, 2.4, t))))
        arm.light(mix(.9, .15, ok), GOLD, ("bar",))
        cam(p)
    return pose


def main():
    names, out, times, samples, *more = sys.argv[sys.argv.index("--") + 1:]
    for name in names.split(","):
        folder = Path(out) / name
        folder.mkdir(parents=True, exist_ok=True)
        (w, h), n = SIZE[name[:3]], COUNT[name[:3]]
        want = [i for i in (range(n) if times == "all" else map(int, times.split(","))) if not (folder / f"f_{i:05}.png").exists()]
        if not want:
            continue
        a = time.time()
        pose = globals()[name]()
        q = float(more[0]) if more else 1
        K.setup(int(w * q), int(h * q), int(samples))
        K.S.render.film_transparent = BARE
        K.S.render.image_settings.color_mode = "RGBA" if BARE else "RGB"
        print(f"BUILT {name} in {time.time() - a:.0f} s, {len(want)} pictures", flush=True)
        for i in want:
            a = time.time()
            pose(i / (n - 1))
            tmp = folder / f"part_{i:05}.png"
            K.S.render.filepath = str(tmp)
            bpy.ops.render.render(write_still=True)
            tmp.replace(folder / f"f_{i:05}.png")
            print(f"PICTURE {name} {i} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":      # film05c.py uses its parts, lines and camera
    main()
