"""LCG02_P01-C02_S01 Connected delivery system, version 2 (story approved by the owner from the moving sketch, 2026-12-23).
The working computer is put together from its parts. The pump and the two memory sticks lift out. People: both sticks go into their slots.
Products: the graphics card goes into its slot. Platforms: the pump comes down onto the processor and is screwed tight. Programs: the power
plug goes into the board, and only then everything switches on together.
  blender -b --factory-startup -P delivery_s01_v002.py -- --check            clearance of every moving part
  blender -b --factory-startup -P delivery_s01_v002.py -- --points DIR [N]   point drawings (no rendering), N evenly spaced
  blender -b --factory-startup -P delivery_s01_v002.py -- --labels FILE      screen positions of the website labels
  blender -b --factory-startup -P delivery_s01_v002.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P delivery_s01_v002.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of Operating philosophy (philosophy_s01_v002.py at t = 1).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delivery_s01 as V1

B, K, H, ease, mix, core_points = V1.B, V1.K, V1.H, V1.ease, V1.mix, V1.core_points
COUNT = 240
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *B.KEYS[-1][1:]),
    (0.15, (34, -6, 14), 760, -14, 48, 72, -.13, (50, -6, 16), 14, .74),
    (0.31, (36, -6, 14), 720, -11, 51, 72, -.13, (60, -6, 20), 14, .74),      # People: the sticks
    (0.42, (30, -52, 24), 900, -7, 56, 72, -.13, (30, -90, 40), 16, .66),
    (0.51, (30, -52, 22), 880, -5, 59, 72, -.13, (30, -90, 40), 16, .66),     # Products: the card
    (0.60, (16, -22, 18), 760, -3, 63, 72, -.13, (0, -10, 34), 14, .72),
    (0.68, (16, -20, 18), 740, -1, 64, 72, -.13, (0, -10, 34), 14, .72),      # Platforms: the pump
    (0.78, (50, -26, 10), 860, 2, 63, 72, -.13, (110, -14, 16), 14, .66),     # Programs: the power plug
    (0.90, (28, -62, 0), 1230, 4, 68, 72, -.12, (20, -20, 14), 16, .88),      # the whole computer
    (1.00, (28, -62, 0), 1270, 5, 69, 72, -.12, (20, -20, 14), 16, .90),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
LINE = V1.LINE
LABELS = {"people": (84, -14, 40), "products": (52, -112, 122), "platforms": (0, -44, 34), "programs": (128, 22, 40), "centre": (3, 62, 42)}
IN = {"RAM1": .235, "RAM2": .305, "GPU": .475, "PUMP": .605, "SCREWS": .66, "PLUG": .785}      # the moment each part is home
WAKE = .80
CABLE = K.HW + r"\HW-015_Internal_Cables\04_Blender\HW-015_in_pc_v001.blend"
PLUG = ("plug_24pin", "cable_24pin", "cable_24pin_combs")
LATCH = 24                                  # degrees a slot clip stands open
SLOT_X = {"1": 59.0, "2": 76.0}


def pieces(o):
    """vertex index -> number of its loose piece"""
    par = list(range(len(o.data.vertices)))

    def top(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for e in o.data.edges:
        par[top(e.vertices[0])] = top(e.vertices[1])
    return [top(i) for i in range(len(par))]


def split(P, name, group):
    """Cuts loose pieces out of a part as own objects, in the same place. group(lo, hi) in mm gives the new name or None (stays)."""
    o, r = P[name]
    where, box = pieces(o), {}
    for v, g in zip(o.data.vertices, where):
        p = ((r @ v.co) - K.SEAT) * 1000
        lo, hi = box.setdefault(g, ([1e9] * 3, [-1e9] * 3))
        for i in range(3):
            lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    goes = {g: group(*b) or name for g, b in box.items()}
    old = o.data
    for new in sorted(set(goes.values())):
        q = o if new == name else o.copy()
        q.data = old.copy()
        bm = bmesh.new()
        bm.from_mesh(q.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if goes[where[v.index]] != new], context="VERTS")
        bm.to_mesh(q.data)
        bm.free()
        if q is not o:
            q.name = new
            bpy.context.scene.collection.objects.link(q)
            P[new] = (q, r.copy())


def screw(lo, hi):
    x, y = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    if hi[2] < 9 and lo[2] > 2:             # washer and spring stay with the bracket
        return None
    return f"HW-008_pump__screw_{1 + (x > 0) + 2 * (y > 0)}"


def latch(lo, hi):
    x, y = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    for n, sx in SLOT_X.items():
        if hi[2] > 9 and abs(x - sx) < 3:
            return f"HW-002__latch_{n}{'a' if y < 0 else 'b'}"


def plug(P):
    """The approved 24-pin plug with its cable, from the frame of the PC into the frame of the board (seated: mouth on the socket)."""
    with bpy.data.libraries.load(CABLE, link=True) as (_s, dst):
        dst.objects = ["HW-015_in_pc__" + n for n in PLUG]
    col = bpy.context.scene.collection
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()
    turn = Matrix(((0, -1, 0, 0), (0, 0, 1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))       # out of the board = -x of the PC, along the socket = z
    place = Matrix.Translation(K.SEAT + Vector((128.4, -10.5, 8.4)) / 1000) @ turn @ Matrix.Translation(-Vector((25.0, -33.4, 263.5)) / 1000)
    base = [(o, o.matrix_world.copy()) for o in dst.objects]
    for o, m in base:
        col.objects.unlink(o)
        c = o.copy()
        c.parent = None
        c.matrix_world = place @ m
        col.objects.link(c)
        P["PLUG__" + o.name[14:]] = (c, c.matrix_world.copy())


def parts():
    P = K.parts()
    B.memory(P)
    V1.card(P)
    split(P, "HW-008_pump__screws", screw)
    split(P, "HW-002__memory_slots", latch)
    plug(P)
    return P


# ---- where every moving part is, mm above or beside its place ----
# Parts start and end just outside the picture and take their time: no part may jump between two pictures.
def leave(t, a, b, far):
    return far * max(0, min(1, (t - a) / (b - a))) ** 1.5


def arrive(t, a, b, far, hover):
    return hover + (far - hover) * (1 - max(0, min(1, (t - a) / (b - a)))) ** 1.6


ENTER = {"RAM1": (.128, .21), "RAM2": (.208, .28), "GPU": (.316, .43), "PUMP": (.497, .58), "PLUG": (.67, .75)}


def stick_z(n, t):
    c = IN[n]
    if t < .12:
        return leave(t, .025, .112, 210)
    return arrive(t, *ENTER[n], 218, 26) - 26 * ease(c - .022, c, t)


def pump_z(t):
    if t < .15:
        return leave(t, .04, .126, 230)
    c = IN["PUMP"]
    return arrive(t, *ENTER["PUMP"], 240, 24) - 24 * ease(c - .025, c, t)


def screw_up(t):
    """0 tight .. 1 loose"""
    return ease(.002, .04, t) if t < .15 else 1 - ease(.607, IN["SCREWS"], t)


def latch_open(n, t):
    c = IN["RAM" + n]
    return ease(.004, .025, t) if t < .15 else 1 - ease(c - .008, c + .008, t)


def card_offset(t):
    return 0, -arrive(t, *ENTER["GPU"], 190, 0), 45 * (1 - ease(.436, IN["GPU"], t))


def plug_offset(t):
    return arrive(t, *ENTER["PLUG"], 62, 0), 0, 34 * (1 - ease(.753, IN["PLUG"], t))


def about(p, m):
    c = Matrix.Translation(K.SEAT + Vector(p) / 1000)
    return c @ m @ c.inverted()


def hinge(n, k):
    """A slot clip turned outwards round its lower outer edge; k = 1 open."""
    side = -1 if n.endswith("a") else 1
    return about((0, -3.5 + side * 77, -2.6), Matrix.Rotation(math.radians(-LATCH * side * k), 4, "X"))


def moved(n, t):
    """Movement of a part away from its place, as a matrix to put in front of its rest matrix; None = does not move."""
    up = lambda x, y, z: Matrix.Translation(Vector((x, y, z)) / 1000)
    if n.startswith("RAM"):
        return up(0, 0, stick_z(n[:4], t))
    if n.startswith("HW-002__latch"):
        return hinge(n, latch_open(n[14], t))
    if n.startswith("HW-008_pump__screw_"):
        i, s = int(n[-1]) - 1, screw_up(t)
        c = (39.6 * (1 if i % 2 else -1), 39.6 * (1 if i > 1 else -1), 0)
        return up(0, 0, pump_z(t) + 5 * s) @ about(c, Matrix.Rotation(s * math.radians(270), 4, "Z"))
    if n.startswith("HW-008_pump"):
        return up(0, 0, pump_z(t))
    if n.startswith("GPU"):
        return up(*card_offset(t))
    if n.startswith("PLUG"):
        return up(*plug_offset(t))
    return None


def away(n, t):
    """Not in the picture yet, or gone from it."""
    if n.startswith("RAM"):
        return .112 <= t < ENTER[n[:4]][0]
    if n.startswith("HW-008_pump"):
        return .126 <= t < ENTER["PUMP"][0]
    if n.startswith("GPU"):
        return t < ENTER["GPU"][0]
    return n.startswith("PLUG") and t < ENTER["PLUG"][0]


def flash(c, t):
    """The short light when a part clicks in."""
    return ease(c - .004, c + .006, t) * (1 - ease(c + .010, c + .045, t))


def wake(i, t):
    """Everything on together, a breath apart, then one shared beat."""
    beat = 1 if t < .88 else .8 + .2 * math.sin((t - .88) * 62 + math.pi / 2)
    return ease(WAKE + .008 * i, WAKE + .03 + .008 * i, t) * beat


def build(P):
    S = bpy.context.scene
    before, keyed = B.build(P)
    hero, rest, mem = (bpy.data.collections[n] for n in ("LL_Hero", "LL_Rest", "LL_Memory"))
    gpu, plugs = bpy.data.collections.new("LL_Card"), bpy.data.collections.new("LL_Plug")
    for n, (o, _r) in P.items():
        if n.startswith(("GPU", "PLUG")):
            hero.objects.unlink(o)
            (gpu if n.startswith("GPU") else plugs).objects.link(o)
        if n.startswith("HW-002__latch"):                     # lit with the slots they were cut from
            rest.objects.unlink(o)
            mem.objects.link(o)
    plugs.objects.link(P["HW-002__power_24pin"][0])
    sticks, screws, cooler = (bpy.data.collections.new(n) for n in ("LL_Sticks_In", "LL_Screws", "LL_Cooler"))
    for n, (o, _r) in P.items():
        if n.startswith("RAM"):
            sticks.objects.link(o)
        if n.startswith("HW-008_pump"):
            cooler.objects.link(o)
        if n.startswith(("HW-008_pump__screw", "HW-008_pump__bracket")):     # not the display: it would mirror the light
            screws.objects.link(o)
    bpy.data.objects["Cube"].visible_camera = False           # the 2 m room round the set; the camera leaves it at the end
    strong = bpy.data.materials["MP_Light_Line"]
    wide = lambda t: ease(.76, .88, t)
    cards = [(K.card("city", rest, (-60, 380, 420), (10, -60, 0), (420, 120), (.72, .85, 1)), 2.2, lambda t: ease(.03, .16, t) * mix(1, 1.8, wide(t))),
             (K.card("city_side", rest, (-420, -160, 200), (10, -60, 0), (60, 420), (.8, .9, 1)), 1.0, lambda t: ease(.03, .16, t)),
             (K.card("card_top", gpu, (40, 260, 420), (20, -100, 60), (380, 60), (.75, .87, 1)), 5.5, lambda t: ease(.27, .316, t)),
             (K.card("card_low", gpu, (-200, -420, 240), (20, -130, 60), (60, 300), (1, .97, .93)), 3.6, lambda t: ease(.27, .316, t)),
             (K.card("plug_top", plugs, (150, 240, 330), (130, -10, 20), (240, 60), (.75, .87, 1)), 6.5, lambda t: ease(.62, .67, t)),
             (K.card("plug_side", plugs, (380, -220, 200), (130, -10, 20), (60, 240), (1, .97, .93)), 5.0, lambda t: ease(.62, .67, t)),
             (K.card("stick_top", sticks, (190, 170, 330), (68, -4, 34), (60, 300), (.75, .87, 1)), 3.4, lambda t: ease(.10, .14, t) * (1 - .5 * ease(.78, .86, t))),
             (K.card("stick_front", sticks, (150, -330, 190), (68, -40, 30), (200, 50), (1, .97, .93)), 3.0, lambda t: ease(.10, .14, t) * (1 - .5 * ease(.78, .86, t))),
             (K.card("cooler_edge", cooler, (-260, 220, 200), (0, 0, 25), (50, 260), (.75, .87, 1)), 1.6, lambda t: ease(.45, .497, t) * (1 - .6 * ease(.78, .86, t))),
             (K.card("low_board", rest, (60, -520, 420), (10, -180, 0), (380, 90), (.75, .87, 1)), 3.0, wide)]
    # a short blue light at the place where a part clicks in
    clicks = [(K.card("click_" + n, c, p, a, s, B.BLUE), IN[k], w) for n, c, p, a, s, k, w in (
        ("stick_1", mem, (30, -4, 70), (59, -4, 5), (14, 130), "RAM1", .11), ("stick_2", mem, (110, -4, 70), (76, -4, 5), (14, 130), "RAM2", .11),
        ("card", rest, (0, -40, 60), (0, -88, 4), (110, 14), "GPU", .16), ("pump", screws, (0, -110, 70), (0, -20, 8), (80, 30), "PUMP", .16),
        ("screws", screws, (0, 0, 150), (0, 0, 15), (90, 90), "SCREWS", .20), ("plug", plugs, (90, -10, 50), (126, -10, 10), (12, 50), "PLUG", .16))]
    round_board = B.wire("round_board", [(*p, -3.2) for p in V1.EDGE], .6, strong)
    for n, (q, _r) in P.items():
        if n.endswith("__light_bar"):
            for sl in q.material_slots:
                if sl.material.name.startswith(("HW_RAM_LED", "HW_RAM_Edge")):
                    c = sl.material.copy()
                    V1.mask(c, V1.one_by_one)
                    sl.link, sl.material = "OBJECT", c
            q["mp_step"] = 8.0
        if n in ("HW-008_pump__light_ring", "HW-008_pump__light_side"):
            V1.local(q, "HW_Pump_Light", V1.turning)
            q["mp_arcs"], q["mp_spin"] = 0.0, 0.0
    cam = keyed["cam"]
    begin = {}

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def pose(t, kind="desktop"):
        if begin.get("kind") != kind:
            before(1.0, kind)                                 # the last picture of the scene before
            begin.update(kind=kind, lights={o.name: o.data.energy for o in keyed["lights"]}, lines={o.name: o.color[3] for o in keyed["wires"]})
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        dark = ease(.01, .055, t)                             # soon enough that the bare processor does not glare
        for o in keyed["lights"]:
            o.data.energy = begin["lights"][o.name] * mix(1, .45 if o.name.startswith(("rise", "mem")) or "rise" in o.name else 1, dark)
            o.hide_render = o.data.energy < .0005
        for o, w, f in cards:
            o.data.energy = w * f(t)
            o.hide_render = o.data.energy < .0005
        for o, c, w in clicks:
            o.data.energy = w * flash(c, t)
            o.hide_render = o.data.energy < .0005
        for o in keyed["wires"]:
            show(o, begin["lines"][o.name] * (1 - ease(.0, .06, t)))
        was = 1 - ease(0, .025, t)                            # a part goes dark as it is taken out
        for n, (o, r) in P.items():
            m = moved(n, t)
            if m is not None:
                if n.startswith("GPU__fan_") and n.endswith("rotor"):
                    o.matrix_world = m @ r @ Matrix.Rotation(-9 * max(0, t - WAKE) ** 1.5 * 10, 4, "Z")
                else:
                    o.matrix_world = m @ r
                o.hide_render = o.hide_viewport = away(n, t)
            if "mp_glow" not in o:
                continue
            if n.startswith("RAM"):
                bar = n.endswith("__light_bar")
                o["mp_glow"] = .8 * max(was, wake(1 + (n[3] == "2"), t), flash(IN[n[:4]], t) * .6 * bar)
            elif n.startswith("HW-008_pump"):
                o["mp_glow"] = max(was, wake(0, t), flash(IN["SCREWS"], t) * .4)
                if "mp_arcs" in o:
                    o["mp_arcs"], o["mp_spin"] = ease(WAKE, WAKE + .04, t), -110 * max(0, t - WAKE)
            o.update_tag()
        round_board.data.bevel_factor_end = max(.001, ease(.86, .93, t))
        show(round_board, LINE * ease(.86, .865, t) * wake(3, t))
    keyed.update(new_lights=[c[0] for c in cards + clicks], glow=[round_board], moving=[(n, o) for n, (o, _r) in P.items() if moved(n, 0) is not None])
    return pose, keyed


def check(P, place=moved, gone=away, count=COUNT):
    """Every moving part against everything else, picture by picture. Pairs that also touch when seated are listed once."""
    dg = bpy.context.evaluated_depsgraph_get()
    skip = ("vias", "silkscreen", "pads", "traces", "contacts", "small_parts", "fins", "heatpipes", "rotor", "fan_1_frame", "fan_2_frame", "fan_3_frame",
            "data_lines", "thermal_pads", "chips", "coils", "graphics_chip", "graphics_chip_die", "signal_in", "signal_out")
    T = {n: B.mesh_mm(o, Matrix(), dg) for n, (o, _r) in P.items() if o.type == "MESH" and (not n.endswith(skip) or n == "GPU__slot_contacts")}
    T = {n: ([Vector(p) / 1000 + K.SEAT for p in v], f) for n, (v, f) in T.items() if f}
    group = lambda n: n[:4] if n.startswith("RAM") else n.split("__")[0] if n.startswith(("GPU", "PLUG", "HW-008", "HW-001")) else n
    tree = lambda n, m: BVHTree.FromPolygons([((m @ p) - K.SEAT) * 1000 for p in T[n][0]], T[n][1])
    move = [n for n in T if place(n, 0) is not None]
    still = {n: tree(n, P[n][1]) for n in T if n not in move}
    seat = {n: tree(n, P[n][1]) for n in move}

    def hits(M):
        al = {**still, **M}
        return {f"{a}x{b}" for a in M for b in al if group(a) != group(b) and (b not in M or a < b) and M[a].overlap(al[b])}
    home = hits(seat)
    print("CHECK touching when seated:", sorted(home) or "nothing")
    last = None
    for f in range(count):
        t = f / (count - 1)
        h = hits({n: tree(n, place(n, t) @ P[n][1]) for n in move if not gone(n, t)})
        new = sorted(h - home)
        if new != last:
            print("CHECK", f, f"t {t:.3f}", new or "clear", "| seated pairs:", len(h & home))
            last = new


def points(P, pose, keyed, folder, count=0, times=(0, .03, .06, .10, .15, .19, .235, .29, .33, .39, .44, .50, .56, .60, .64, .68, .72, .765, .80, .84, .90, .97)):
    skip = ("small_parts", "vias", "pads", "chips", "silkscreen", "traces")
    obj = {n: o for n, (o, _r) in P.items() if o.type == "MESH" and not n.endswith(skip)}
    C = core_points.cloud(obj)
    grey = {"HW-002__board": 26, "GPU__cover": 120, "GPU__backplate": 90, "HW-008_pump__body": 70, "PLUG__plug_24pin": 170, "PLUG__cable_24pin": 110, "HW-001__lid": 170}
    for kind, (w, h) in (("desktop", (960, 540)), ("mobile", (360, 540))):
        for t in [i / (count - 1) for i in range(count)] or times:
            pose(t, kind)
            bpy.context.view_layer.update()
            layers = []
            for n, p in C.items():
                o = obj[n]
                if o.hide_render:
                    continue
                g = grey.get(n, 150 if "latch" in n or "__screw_" in n else 90 if n.startswith("RAM") else 55)
                on = "mp_glow" in o and o["mp_glow"] > .3
                layers.append((p, o.matrix_world, (90, 190, 255) if on else (g, g, g * 1.1)))
            for o in keyed["wires"] + keyed["glow"]:
                if not o.hide_render:
                    k = .4 + .6 * min(1, o.color[3])
                    layers.append((core_points.edge_points(o, 4 if o.type == "MESH" else 120), o.matrix_world, (90 * k, 190 * k, 255 * k)))
            core_points.draw(os.path.join(folder, f"{kind}_{int(t * 1000):04}.png"), keyed["cam"], w, h, layers)


def labels(pose, keyed, path):
    out = {"count": COUNT}
    for kind, (w, h) in H.SIZE.items():
        out[kind] = {n: [] for n in LABELS}
        for f in range(80):
            pose(f / 79, kind)
            bpy.context.view_layer.update()
            M = core_points.project(keyed["cam"], w, h)
            for n, p in LABELS.items():
                out[kind][n].append([round(float(x), 4) for x in core_points.screen(M, K.SEAT + Vector(p) / 1000)])
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print("LABELS", path)


def save(path, pose, k, P):
    S = bpy.context.scene
    glow = [o for _n, (o, _r) in P.items() if any(q in o for q in ("mp_glow", "mp_step", "mp_arcs", "mp_fade"))]
    for f in range(COUNT):
        pose(f / (COUNT - 1))
        for o in glow:
            for q in ("mp_glow", "mp_step", "mp_back", "mp_arcs", "mp_spin", "mp_fade"):
                if q in o:
                    o.keyframe_insert(f'["{q}"]', frame=f)
        for o in k["lights"] + k["new_lights"]:
            o.data.keyframe_insert("energy", frame=f)
            o.keyframe_insert("hide_render", frame=f)
        for o in k["wires"] + k["glow"]:
            for q in ("color", "location", "hide_render", "hide_viewport"):
                o.keyframe_insert(q, frame=f)
            if o.type == "CURVE":
                o.data.keyframe_insert("bevel_factor_end", frame=f)
        for _n, o in k["moving"]:
            for q in ("location", "rotation_euler", "hide_render", "hide_viewport"):
                o.keyframe_insert(q, frame=f)
        for q in ("location", "rotation_euler"):
            k["cam"].keyframe_insert(q, frame=f)
        for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
            k["cam"].data.keyframe_insert(q, frame=f)
    write(path)


def write(path):
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("SAVED", path)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = parts()
    if A[0] == "--check":
        return check(P)
    pose, keyed = build(P)
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    if A[0] == "--points":
        return points(P, pose, keyed, *A[1:2], *map(int, A[2:3]))
    if A[0] == "--labels":
        return labels(pose, keyed, A[1])
    kind, scale, samples = (A[1], int(A[2]), int(A[3])) if A[0] != "--save" else ("desktop", 100, 128)
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if A[0] == "--save":
        return save(A[1], pose, keyed, P)
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()