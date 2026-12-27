"""LCG05: the eight section films as scenes of real things (owner, 2026-12-26: "real scenes, like the products").
P04-C03 (three categories) and P04-C05 (network, four capabilities). The devices are the showcase's own
(P04-C02: laptop, phone, kiosk, gates, rack, display, cart); their screens come from ui05.py. Parts alone on a
transparent background, as the page shows them (film05b.py BARE). Same names, sizes and lengths as film05b.py.
  blender -b --factory-startup --python-exit-code 3 -P film05c.py -- NAME[,NAME] OUT all|0,30,59 SAMPLES [scale]
Lengths in mm; devices at real size times `size`. Finished pictures are kept."""
import math
import os
import random
import sys
import time
from pathlib import Path

os.environ["LCG05_BARE"] = "1"
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts", str(HERE),
                r"F:\mindpros\07_LCG_Production\LCG05_Products\P04-C02_Five_Product_Showcase\07_Blender\Scripts"]
import film05 as F  # noqa: E402
import film05b as B  # noqa: E402
import kit as K  # noqa: E402
from kit import clamp, mix, ss  # noqa: E402

UI = HERE.parent / "Art" / "ui"
ACC, PALE, GOLD, GREEN, AMBER = B.ACC, B.PALE, B.GOLD, (.06, .75, .3), (1, .55, .12)
A = 1.6


# ---------------------------------------------------------------- devices
class Device:
    """A showcase device, only the parts whose names start with `keep`, standing with its bottom centre at `at`."""

    def __init__(self, file, keep, at=(0, 0, 0), yaw=0., size=1., drop=()):
        self.e = K.empty(file, None, at, (0, 0, yaw))
        self.inner = K.empty("inner", self.e)
        obs = F.bring(file, 0, self.inner)
        for n, o in list(obs.items()):
            if not n.startswith(keep) or n.startswith(drop):
                bpy.data.objects.remove(o)
                obs.pop(n)
        for o in obs.values():
            o.animation_data_clear()
        self.p = obs
        self.rest = {n: (o.location.copy(), o.rotation_euler.copy()) for n, o in obs.items()}
        bpy.context.view_layer.update()
        pts = [self.inner.matrix_world.inverted() @ o.matrix_world @ Vector(c) for o in obs.values() if o.type == "MESH" for c in o.bound_box]
        self.lo, self.hi = (Vector([f(v[i] for v in pts) for i in range(3)]) for f in (min, max))
        self.size = size
        self.inner.scale = (size,) * 3
        self.inner.location = (-(self.lo.x + self.hi.x) / 2 * size, -(self.lo.y + self.hi.y) / 2 * size, -self.lo.z * size)
        self.screens = []

    def front(self, dx=0.):
        """The middle of its front edge on the floor, in mm: where a light line meets it."""
        return (self.e.location.x / K.MM + dx, self.e.location.y / K.MM - (self.hi.y - self.lo.y) / 2 * self.size / K.MM - 6)

    def where(self, name):
        """Centre of a part, in mm, in the scene."""
        bpy.context.view_layer.update()
        o = self.p[name]
        c = sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        return tuple(c / K.MM)

    def screen(self, w, h, at, tilt, off, parent=None, image="off"):
        m = F.screen_mat(len(bpy.data.materials))
        m.node_tree.nodes["GLASS"].inputs[1].default_value = .12
        F.screen("screen", w, h, m, F.node(at, 0, tilt, parent or self.inner), off)
        self.screens.append(m)
        show(m, image)
        return m


def show(m, image, k=1.):
    N = m.node_tree.nodes
    N["PIC"].image = bpy.data.images.load(str(UI / f"{image}.png"), check_existing=True)
    N["LIGHT"].inputs["Strength"].default_value = k


CABLES = ("laptop_cable", "laptop_plug", "laptop_power", "phone_cable")     # they trail off to a desk that is not there


def laptop(at, yaw=0., size=1.):
    d = Device("desk_v002", "laptop_", at, yaw, size, CABLES)
    d.shown = d.screen(.286, .179, (0, 0, 0), -20, (0, .112, .0012), d.p["laptop_lid"])
    d.lid = lambda u: setattr(d.p["laptop_lid"].rotation_euler, "x", mix(1.92, 0, u))
    d.lid(1)
    return d


def phone(at, yaw=0., size=1.):
    d = Device("desk_v002", "phone_", at, yaw, size, CABLES)
    d.shown = d.screen(.066, .141, (.19, .825, .05), -25, (0, 0, .0049))
    return d


def kiosk(at, yaw=0., size=1.):
    d = Device("kiosk_v003", "kiosk_", at, yaw, size)
    d.shown = d.screen(.52, .3, (0, 1.2, .04), -18.3, (0, 0, .0263))
    d.tap = lambda u: setattr(d.p["kiosk_badge"], "location", (0, -.06 * u, 0))      # the badge goes to the reader
    d.tap(0)
    return d


def gates(at, yaw=0., size=1.):
    d = Device("kiosk_v003", "gate_", at, yaw, size)
    d.open = lambda u: [setattr(d.p[n].rotation_euler, "z", s * 1.5708 * u) for n, s in (("gate_wing_a", 1), ("gate_wing_b", -1))]
    return d


def rack(at, yaw=0., size=1.):
    d = Device("rack_v002", "rack_", at, yaw, size)
    d.pull = lambda u: setattr(d.p["rack_pull_chassis"], "location", (0, -.45 * u, 0))
    return d


def display(at, yaw=0., size=1.):
    d = Device("display_std_v002", "disp_", at, yaw, size)
    d.shown = d.screen(2., 1.125, (0, 0, 0), 0, (0, 0, .0156))
    return d


def leds(k):
    """The status lights of every device in the film."""
    F.strength("MP_LED_Status", 0, 4 * k)
    F.strength("MP_LED_Accent", 0, 5 * k)


def step(t, keys):
    """The last of (time, value) whose time has come."""
    v = keys[0][1]
    for a, x in keys:
        if t >= a:
            v = x
    return v


def line(pts, z=0., r=1.1, rgb=ACC):
    return B.Line(pts, z, r, rgb, groove=False)


class link(B.Line):
    """A light line on the floor from the front of one thing to the front of the next, by a lane in front of both.
    Brighter than the board's lines: here it stands alone on the page."""

    def __init__(self, a, b, lane, r=1.5, rgb=ACC):
        super().__init__([a, (a[0], lane), (b[0], lane), b], 0., r, rgb, groove=False)

    def set(self, head, k=.55, pulse=None, rgb=None):
        super().set(head, k * 1.7, pulse, rgb)


def wake(m, t, at, image, off="off"):
    """A screen that wakes up at `at`."""
    u = ss(at - .15, at + .1, t)
    show(m, image if u > .5 else off, .15 + .85 * u)


CAM = {}       # each film: the camera's two places (azimuth, height angle), view angle, f-stop; the distance is fitted


# ---------------------------------------------------------------- the three categories
def sol01():
    """AI-enabled workflows: a document is read, the assistant answers from its sources, a person approves on the phone."""
    B.stage(800)
    tx, ty = -440, 0
    g = K.empty("tray group", None, (tx, ty, 0))
    g.scale = (1.5,) * 3
    B.Item("tray", (0, 0, 0), parent=g)
    for i in range(4):
        K.obj("page", K.box_me(94, 127, .3, B.surface("PAPER"), 0), None, g, (.5 * (i % 2), -.4 * (i % 3), 4.2 + .4 * i), (0, 0, (-.5, .4, -.2, .3)[i]))
    K.obj("top page", K.sheet_me(94, 127, K.picture("form_0")), None, g, (0, 0, 6))
    B.Item("clip", (0, 58, 5.6), parent=g)
    scan = B.Item("scan", (0, 58, 0), parent=g)
    spot = K.card((tx, ty, 20), (tx, ty, 0), (140, 6), 0, PALE, "scan light")
    lap = laptop((0, 60, 0))
    ph = phone((300, 10, 0), -18)
    lane = -130
    L = [link((tx + 40, ty - 112), lap.front(-60), lane), link(lap.front(60), ph.front(), lane)]
    CAM["sol01"] = ((-12, 30), (8, 34), 22, 9)

    def pose(p):
        t = p * 3.7
        lap.lid(ss(0, .6, t))
        u = ss(.25, 1.2, t)
        scan.put((0, 58 - 112 * u, 0))
        on = ss(.2, .35, t) * (1 - ss(1.15, 1.4, t))
        scan.light(.25 + 1.3 * on, PALE)
        spot.location = Vector((tx, ty + 1.5 * (58 - 112 * u), 20)) * K.MM
        spot.data.energy = .08 * on
        L[0].set(ss(.95, 1.35, t), .55, (t - 1.2) / .5)
        img = step(t, [(0, "asst_s0_a0_none"), (1.2, "asst_s1_a0_none"), (1.35, "asst_s2_a0_none"), (1.5, "asst_s3_a0_none")]
                   + [(1.65 + .13 * i, f"asst_s3_a{i + 1}_none") for i in range(5)] + [(2.35, "asst_s3_a5_review"), (3.05, "asst_s3_a5_ok")])
        wake(lap.shown, t, .55, img)
        L[1].set(ss(2.35, 2.6, t), .55, (t - 2.5) / .4)
        wake(ph.shown, t, 2.6, step(t, [(0, "phone_review_1"), (2.9, "phone_review_2")]))
        leds(ss(.4, .7, t))
    return pose


def sol02():
    """Government digital services: a citizen's request at a public kiosk reaches the office, joined to its systems
    (with their controls) and to its reporting."""
    B.stage(900, 1.05)
    by = 60
    hall = B.Item("hall", (0, by, 0), (0, 0, 0), .8)
    for i in range(6):
        B.Item("column", ((i - 2.5) * 30, -30, 18), parent=hall.e)
    for sx in (-1, 1):
        for j in range(2):
            B.Item("column", (sx * 75, 2 + 32 * j, 18), parent=hall.e)
    roof = B.Item("roof", (0, 0, 73), parent=hall.e)
    ki = kiosk((-330, 0, 0), 18, .15)
    ra = rack((250, 90, 0), -14, .11)
    di = display((470, -40, 0), -16, .1)
    hf = by - 60
    lock = B.Item("lock", (150, -110, 0), (0, 0, -8), 1.15)
    L = [link(ki.front(), (-40, hf), -100), link((10, hf), ra.front(), -110), link((50, hf), di.front(), -150)]
    CAM["sol02"] = ((10, 30), (-9, 26), 22, 10)

    def pose(p):
        t = p * 3.6
        wake(ki.shown, t, .15, step(t, [(0, "form_welcome"), (.45, "form_0"), (.65, "form_1"), (.85, "form_2"), (1.05, "form_3"), (1.25, "form_sent")]))
        L[0].set(ss(1.3, 1.7, t), .5, (t - 1.55) / .5)
        hall.put((0, by, mix(-108, 0, ss(.4, 1.8, t))))
        hall.light(.8 * ss(1.75, 2.2, t), B.WARM, ("windows",))
        roof.light(.15 + .9 * ss(1.7, 2.1, t), ACC, ("emblem",))
        L[1].set(ss(2.0, 2.4, t), .5, (t - 2.25) / .5)
        K.put(lock.p["shackle"], (0, 0, mix(26, 19.5, ss(2.3, 2.55, t))))
        leds(ss(2.4, 2.7, t))
        L[2].set(ss(2.3, 2.7, t), .5, (t - 2.55) / .5)
        wake(di.shown, t, 2.6, f"dash_{int(round(8 * ss(2.65, 3.35, t)))}", "dash_0")
    return pose


def sol03():
    """Enterprise applications: access, operations, dashboards and support joined in one scope."""
    B.stage(900)
    ki = kiosk((-380, 20, 0), 16, .2)          # reception: a staff badge is read, access is given
    ra = rack((-130, 80, 0), -6, .11)
    lap = laptop((140, 40, 0), -8, .62)
    ph = phone((370, 0, 0), -22, .8)
    lane = -110
    L = [link(ki.front(), ra.front(), lane), link(ra.front(20), lap.front(-30), lane - 15), link(lap.front(40), ph.front(), lane)]
    CAM["sol03"] = ((10, 31), (-9, 27), 22, 9)

    def pose(p):
        t = p * 3.5
        ki.tap(ss(.2, .7, t))
        wake(ki.shown, t, .1, step(t, [(0, "access_0"), (.85, "access_1")]))
        F.strength("MP_LED_Status", 0, 4 * ss(.8, .95, t))
        L[0].set(ss(1.2, 1.6, t), .5, (t - 1.45) / .5)
        ra.pull(ss(1.55, 2.0, t))
        F.strength("MP_LED_Accent", 0, 5 * ss(1.6, 1.9, t))
        L[1].set(ss(1.85, 2.25, t), .5, (t - 2.1) / .5)
        wake(lap.shown, t, 2.1, f"dash_{int(round(8 * ss(2.15, 2.85, t)))}", "dash_0")
        L[2].set(ss(2.55, 2.85, t), .5, (t - 2.75) / .4)
        wake(ph.shown, t, 2.8, f"phone_chat_{int(round(4 * ss(2.85, 3.4, t)))}", "phone_chat_0")
    return pose


# ---------------------------------------------------------------- the network of the five products
def net():
    """The five products of the showcase, each as its real device, all joined to one platform."""
    B.stage(1000, 1.1, 0)
    cpu = B.Item("cpu", (0, 0, 0), scale=1.35)
    F.colours()
    slots = [(math.cos(math.radians(a)) * 360, math.sin(math.radians(a)) * 235) for a in (90, 18, -54, -126, -198)]
    light = Path(r"F:\mindpros\07_LCG_Production\LCG05_Products\P04-C02_Five_Product_Showcase\07_Blender\Film\v001")
    devices, spokes = [], []
    for k, q in enumerate(slots):
        top = K.empty("model", None, (*q, 0))
        inner = K.empty("inner", top)
        obs = F.bring("display_ops_v002" if k == 0 else F.PRODUCTS[k]["device"], k, inner)
        for n, o in list(obs.items()):
            if n.startswith(("gate", "desk_")):
                bpy.data.objects.remove(o)
                obs.pop(n)
        for o in obs.values():
            o.animation_data_clear()
        m = F.screen_mat(k)
        pic = F.light_image(k, 150, light)
        if pic:
            m.node_tree.nodes["PIC"].image = bpy.data.images.load(str(pic), check_existing=True)
        m.node_tree.nodes["GLASS"].inputs[1].default_value = .2
        if k == 0:
            F.screen("s", 2.4, 1.35, m, inner, (0, 0, .0166))
        elif k == 1:
            F.screen("s", .52, .3, m, F.node((0, 1.2, .04), 0, -18.3, inner), (0, 0, .0266))
        elif k == 2:
            F.screen("s", .476, .268, m, F.node((0, 1.3, -.0675), 0, -10, inner), (0, .008, .0313))
        elif k == 4:
            F.screen("s", .286, .179, m, F.node((0, 0, 0), 0, -20, obs["laptop_lid"]), (0, .112, .0014))
        bpy.context.view_layer.update()
        base = inner.matrix_world.inverted()
        box = [base @ o.matrix_world @ Vector(c) for o in obs.values() if o.type == "MESH" for c in o.bound_box]
        lo, hi = ([f(v[i] for v in box) for i in range(3)] for f in (min, max))
        s = min(.19 / (hi[0] - lo[0]), .21 / (hi[2] - lo[2]), .19 / (hi[1] - lo[1]))
        inner.scale = (s,) * 3
        inner.location = (-(lo[0] + hi[0]) / 2 * s, -(lo[1] + hi[1]) / 2 * s, -lo[2] * s)
        top.rotation_euler.z = math.radians((0, -16, -10, 10, 16)[k])
        devices.append((top, m))
        n = math.hypot(*q)
        a, b = Vector(q) * (1 - 115 / n), Vector(q) / max(abs(q[0]), abs(q[1])) * 85
        side = Vector((-q[1], q[0])) * .08
        c = [a * (1 - v) ** 2 + ((a + b) / 2 + side) * 2 * v * (1 - v) + b * v * v for v in (i / 14 for i in range(15))]
        spokes.append(line([(v.x, v.y) for v in c], r=1.5, rgb=GOLD))
    CAM["net"] = ((-10, 44), (3, 40), 22.5, 11)

    def pose(p):
        t = p * 4.3
        c = ss(1.9, 2.9, t)
        rgb = tuple(mix(a, b, c) for a, b in zip(GOLD, ACC))
        cpu.light(.1 + .9 * ss(.1, .6, t), rgb, ("ring",))
        cpu.light(.1 + .9 * ss(.25, .7, t) + .7 * math.exp(-((t - 3.5) / .2) ** 2), PALE, ("core",))
        for i, ((top, m), q) in enumerate(zip(devices, slots)):
            a = ss(.3 + .15 * i, 1.4 + .15 * i, t)
            top.location = Vector((q[0] * mix(1.2, 1, a), q[1] * mix(1.2, 1, a), 0)) * K.MM
            m.node_tree.nodes["LIGHT"].inputs["Strength"].default_value = .2 + 1.3 * ss(1.2 + .15 * i, 1.6 + .15 * i, t)
            b = 1.8 + .12 * i
            spokes[i].set(ss(b, b + .6, t), .5, (t - 2.6 - .1 * i) / .65, rgb)
        leds(ss(1.5, 2, t))
    return pose


# ---------------------------------------------------------------- the four capabilities
def stamp():
    """A rubber stamp: dark handle, aluminium body, rubber face."""
    e = K.empty("stamp")
    K.obj("handle", K.cyl_me(9, 34, B.surface("DARK"), 40, 3), None, e, (0, 0, 22))
    K.obj("knob", K.cyl_me(13, 10, B.surface("DARK"), 40, 4), None, e, (0, 0, 52))
    K.obj("neck", K.cyl_me(5, 8, B.surface("STEEL"), 30, .5), None, e, (0, 0, 14))
    K.obj("body", K.box_me(46, 30, 12, B.surface("ALU"), 1.5), None, e, (0, 0, 2))
    K.obj("face", K.box_me(42, 26, 2, B.surface("RUBBER"), .4), None, e, (0, 0, 0))
    return e


def ai01():
    """Approved information: the documents are checked and stamped, then only they go into the archive the assistant uses."""
    B.stage(480, 1., 0)
    ra = rack((120, 40, 0), -14, .14)
    sheets = []
    for i in range(3):
        s = K.join("sheet", [(K.sheet_me(70, 92, K.picture(f"form_{i}")), (0, 0, .25)), (K.box_me(70, 92, .5, B.surface("PAPER"), 0, z0=-.3), (0, 0, 0))])
        mark = K.tint(K.obj("mark", K.cyl_me(9, .3, K.glow("L5_MARK", 3), 32, 0), None, s, (18, -28, .6)), GREEN, 0)
        sheets.append((s, mark))
    st = stamp()
    sx, sy = -120, -20
    start = [(sx + 3 * i, sy - 2 * i, 1 + 1.2 * i, (6, -3, -9)[i]) for i in range(3)]
    rest = (-30, -110, 0)
    bay = ra.where("rack_storage")
    CAM["ai01"] = ((-20, 24), (-8, 21), 21, 9)

    def pose(p):
        t = p * 2.5
        over = (sx + 18, sy - 28 + 4)
        a, b = ss(0, .25, t), ss(.55, .8, t)
        press = ss(.25, .35, t) * (1 - ss(.42, .55, t))
        x, y = mix(mix(rest[0], over[0], a), rest[0], b), mix(mix(rest[1], over[1], a), rest[1], b)
        z = 40 * a * (1 - b) - 35.5 * press          # pressed, its face rests on the top sheet
        st.location = Vector((x, y, max(0, z))) * K.MM
        st.rotation_euler = (0, 0, math.radians(8))
        for i, (s, mark) in enumerate(sheets):
            j = 2 - i
            K.show(mark, 1.4 * ss(.34, .38, t) if j == 0 else 1.4 * ss(.6 + .42 * j, .65 + .42 * j, t), GREEN)
            a2 = ss(.75 + .42 * j, 1.25 + .42 * j, t)
            x0, y0, z0, r = start[i]
            K.put(s, (mix(x0, bay[0], a2), mix(y0, bay[1] - 40, a2), mix(z0, bay[2], a2) + 60 * math.sin(math.pi * a2)), (mix(0, 80, a2), 0, r * (1 - a2)))
            s.hide_render = a2 > .97
        F.strength("MP_LED_Status", 0, 4 * ss(1.1, 1.3, t))
        F.strength("MP_LED_Accent", 0, 5 * ss(2.0, 2.2, t))
    return pose


def ai02():
    """Defined workflows: a request comes in on the phone, the assistant takes the agreed steps in order, the result is saved."""
    B.stage(640)
    ph = phone((-310, 0, 0), 14, 1.)
    lap = laptop((0, 40, 0), -4, .85)
    ra = rack((300, 60, 0), -16, .12)
    lane = -110
    L = [link(ph.front(), lap.front(-50), lane), link(lap.front(50), ra.front(), lane)]
    CAM["ai02"] = ((-12, 26), (9, 29), 21.5, 9)

    def pose(p):
        t = p * 2.6
        wake(ph.shown, t, .1, step(t, [(0, "phone_request_0"), (.35, "phone_request_1"), (2.35, "phone_request_2")]))
        L[0].set(ss(.4, .7, t), .55, (t - .6) / .4)
        wake(lap.shown, t, .7, step(t, [(0, "steps_0")] + [(1.0 + .3 * i, f"steps_{i + 1}") for i in range(4)]))
        L[1].set(ss(1.95, 2.25, t), .55, (t - 2.15) / .4)
        leds(ss(2.2, 2.4, t))
    return pose


def ai03():
    """Measurable outcomes: the results come in and the dashboard shows the business outcome rising."""
    B.stage(560, 1., 0)
    di = display((-40, 30, 0), 4, .2)
    ph = phone((300, -50, 0), -20, 1.25)
    L = [link(ph.front(), di.front(60), -120)]
    CAM["ai03"] = ((16, 14), (-10, 11), 20.5, 9)

    def pose(p):
        t = p * 2.3
        wake(di.shown, t, .1, f"dash_{int(round(8 * ss(.35, 1.9, t)))}", "dash_0")
        L[0].set(ss(1.0, 1.3, t), .55, (t - 1.2) / .4)
        wake(ph.shown, t, 1.3, f"phone_kpi_{int(round(4 * ss(1.35, 2.0, t)))}", "phone_kpi_0")
        leds(ss(.2, .5, t))
    return pose


def ai04():
    """Human oversight: the assistant's draft waits for review, a person approves it on the phone, and only then it goes out."""
    B.stage(700, 1., 0)
    lap = laptop((-260, 40, 0), 8, .85)
    ph = phone((40, -20, 0), -10, 1.)
    ki = kiosk((310, 50, 0), -20, .2)
    lane = -110
    L = [link(lap.front(60), ph.front(), lane), link(ph.front(15), ki.front(), lane - 15)]
    CAM["ai04"] = ((-24, 22), (-8, 22), 19.5, 9)

    def pose(p):
        t = p * 3.2
        wake(lap.shown, t, .1, step(t, [(0, "draft_a0_none")] + [(.25 + .14 * i, f"draft_a{i + 1}_none") for i in range(5)] + [(1.0, "draft_a5_review"), (2.05, "draft_a5_ok")]))
        L[0].set(ss(1.0, 1.3, t), .55, (t - 1.2) / .4)
        wake(ph.shown, t, 1.3, step(t, [(0, "phone_review_1"), (1.85, "phone_review_2")]))
        L[1].set(ss(2.2, 2.6, t), .55, (t - 2.45) / .45)
        wake(ki.shown, t, 2.6, "form_sent", "form_welcome")
        leds(ss(.2, .5, t))
    return pose


# ---------------------------------------------------------------- the camera, fitted to what the film shows
def seen_points(pose):
    """Corners of everything that shows, at the film's start, middle and end."""
    pts = []
    for p in (0, .5, 1):
        pose(p)
        bpy.context.view_layer.update()
        for o in K.S.objects:
            if o.type in ("MESH", "CURVE") and not o.hide_render and not o.is_holdout and o.name != "table":
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts


def fitted(name, pose, aspect):
    """The two camera places of B.view, at the distance where everything stands inside the picture with a margin."""
    from bpy_extras.object_utils import world_to_camera_view
    (az0, el0), (az1, el1), fov, stop = CAM[name]
    pts = seen_points(pose)
    lo, hi = (Vector([f(v[i] for v in pts) for i in range(3)]) for f in (min, max))
    q = (lo + hi) / 2
    c = K.S.camera
    c.data.sensor_width = 36
    c.data.angle = 2 * math.atan(math.tan(math.radians(fov) / 2) * aspect)
    c.data.shift_x = c.data.shift_y = 0

    def fits(az, el, far):
        az, el = math.radians(az), math.radians(el)
        c.location = q + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * far
        c.rotation_euler = (q - c.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        return all(.05 < v.x < .95 and .07 < v.y < .93 and v.z > 0 for v in (world_to_camera_view(K.S, c, p) for p in pts))

    def far(az, el):
        a, b = .1, 20.
        for _ in range(30):
            m = (a + b) / 2
            a, b = (a, m) if fits(az, el, m) else (m, b)
        return b / K.MM
    target = tuple(q / K.MM)
    d0, d1 = far(az0, el0), far(az1, el1)
    print(f"CAMERA {name} target {[round(v) for v in target]} distance {d0:.0f} {d1:.0f}", flush=True)
    return B.view(aspect, (az0, el0, d0, target, fov), (az1, el1, d1, target, fov), stop)


def main():
    names, out, times, samples, *more = sys.argv[sys.argv.index("--") + 1:]
    for name in names.split(","):
        folder = Path(out) / name
        folder.mkdir(parents=True, exist_ok=True)
        (w, h), n = B.SIZE[name[:3]], B.COUNT[name[:3]]
        want = [i for i in (range(n) if times == "all" else map(int, times.split(","))) if not (folder / f"f_{i:05}.png").exists()]
        if not want:
            continue
        a = time.time()
        pose = globals()[name]()
        q = float(more[0]) if more else 1
        K.setup(int(w * q), int(h * q), int(samples))
        K.S.render.film_transparent = True
        K.S.render.image_settings.color_mode = "RGBA"
        cam = fitted(name, pose, w / h)
        print(f"BUILT {name} in {time.time() - a:.0f} s, {len(want)} pictures", flush=True)
        for i in want:
            a = time.time()
            pose(i / (n - 1))
            cam(i / (n - 1))
            tmp = folder / f"part_{i:05}.png"
            K.S.render.filepath = str(tmp)
            bpy.ops.render.render(write_still=True)
            tmp.replace(folder / f"f_{i:05}.png")
            print(f"PICTURE {name} {i} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
