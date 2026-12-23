"""LCG02_P01-C02_S01 Connected delivery system (story approved by the owner from the moving sketch, 2026-12-23).
From the one centre the light reaches four places. People: the memory lights come on one by one. Products: a line draws the place and the
graphics card plugs into it. Platforms: the pump ring starts to turn. Programs: the power socket, then one line round the whole board.
  blender -b --factory-startup -P delivery_s01.py -- --check            clearance of the graphics card
  blender -b --factory-startup -P delivery_s01.py -- --points DIR [N]   point drawings (no rendering), N evenly spaced
  blender -b --factory-startup -P delivery_s01.py -- --labels FILE      screen positions of the website labels
  blender -b --factory-startup -P delivery_s01.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P delivery_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of Operating philosophy (philosophy_s01_v002.py at t = 1).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [L + r"\_Group\03_Assembly\Scripts", L + r"\P02-C02_Operating_Philosophy\05_Scenes\S01_Operating_Philosophy\03_Blender\Scripts"]
import core_points
import philosophy_s01_v002 as B

K, H, ease, mix = B.K, B.H, B.ease, B.mix
COUNT = 240
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *B.KEYS[-1][1:]),
    (0.15, (20, -14, 0), 640, -11, 62, 72, -.13, (0, -10, 20), 14, .8),
    (0.31, (30, -8, 6), 590, -8, 63, 72, -.13, (40, -10, 20), 14, .8),       # People
    (0.44, (24, -44, 0), 700, -4, 71, 72, -.13, (10, -70, 8), 14, .72),
    (0.51, (26, -46, 10), 720, -2, 72, 72, -.13, (10, -80, 40), 16, .72),    # Products
    (0.62, (14, -26, 16), 640, 0, 73, 72, -.13, (0, -10, 38), 14, .78),      # Platforms
    (0.84, (16, -66, 0), 1215, 3, 74, 72, -.12, (0, -20, 10), 16, .66),      # Programs: the whole board
    (1.00, (16, -66, 0), 1260, 5, 73, 72, -.12, (0, -20, 10), 16, .66),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
LINE = .3                                   # brightness of the lines; brighter than this they turn white
VIEWS = (.16, .34, .52, .70, .88)           # where People, Products, Platforms, Programs and the ending begin
GPU_FILE = K.HW + r"\HW-003_GPU\04_Blender\HW-003_parts_v001.blend"
EDGE = [(137.5, 12), (137.5, 92.5), (-116.5, 92.5), (-116.5, -217.5), (137.5, -217.5), (137.5, 12)]
LABELS = {"people": (106, 22, 20), "products": (24, -112, 118), "platforms": (0, -50, 30), "programs": (60, -168, 0), "centre": (3, 62, 42)}


def stay(i, t):
    """A finished route stays on, dimly; at the end all four beat together."""
    beat = 0 if t < .89 else .55 + .45 * abs(math.sin((t - .89) * 62)) ** 2
    off = (.34, .52, .70, 9)[i]
    return max(mix(1, .35, ease(off - .02, off, t)), beat * ease(.89, .90, t))


def card(P):
    """The approved graphics card, standing in the first long slot: its gold edge goes into the slot, its fans face away from the processor."""
    slot = P["HW-002__pcie"]
    me, m = slot[0].data, slot[1]
    gold = [i for i, x in enumerate(me.materials) if x.name == "HW_Gold"]
    v = [((m @ me.vertices[i].co) - K.SEAT) * 1000 for p in me.polygons if p.material_index in gold for i in p.vertices]
    y0 = max(p.y for p in v)
    v = [p for p in v if p.y > y0 - 6]
    lo = [min(p[i] for p in v) for i in range(3)]
    hi = [max(p[i] for p in v) for i in range(3)]
    with bpy.data.libraries.load(GPU_FILE, link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("HW-003_parts__") and not n.endswith("__root")]
    col = bpy.context.scene.collection
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()
    base = {o.name: (o, o.matrix_world.copy()) for o in dst.objects}
    for o, _m in base.values():
        col.objects.unlink(o)

    def box(name):
        o, w = base[name]
        q = [w @ Vector(c) * 1000 for c in o.bound_box]
        return [min(p[i] for p in q) for i in range(3)], [max(p[i] for p in q) for i in range(3)]
    (cx0, cy0, cz0), (cx1, _cy, cz1) = box("HW-003_parts__slot_contacts")
    turn = Matrix.Rotation(math.pi / 2, 4, "X")                       # +90: the gold edge (-Y) points at the board, the fans (+Z) at -Y
    a = turn @ Vector(((cx0 + cx1) / 2, cy0, (cz0 + cz1) / 2))
    goal = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + .4))
    place = Matrix.Translation(K.SEAT + (goal - a) / 1000) @ turn
    for n, (o, w) in base.items():
        c = o.copy()
        c.parent = None
        c.matrix_world = place @ w
        col.objects.link(c)
        P["GPU" + n[12:]] = (c, c.matrix_world.copy())
    print("SLOT gold", [round(x, 1) for x in lo], [round(x, 1) for x in hi], "card gold", round(cx1 - cx0, 1), "wide")
    return lo, hi


def card_offset(t):
    """mm: in from below the picture, over the slot, straight down."""
    return 0, -330 * (1 - ease(.405, .465, t)), 45 * (1 - ease(.468, .498, t))


def mask(mat, build):
    """Multiplies the emission strength of a local material by build(nodes, links), a value socket."""
    N, k = mat.node_tree.nodes, mat.node_tree.links
    e = next(n for n in N if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    old, x = e.links[0].from_socket, N.new("ShaderNodeMath")
    x.operation = "MULTIPLY"
    k.new(old, x.inputs[0])
    k.new(build(N, k), x.inputs[1])
    k.new(x.outputs[0], e)


def math_node(N, k, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            k.new(v, n.inputs[i])
    return n.outputs[0]


def prop(N, name):
    a = N.new("ShaderNodeAttribute")
    a.attribute_type, a.attribute_name = "OBJECT", name
    return a.outputs["Fac"]


def place_xyz(N, k):
    """position from the seat in mm"""
    g, s, m, x = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeSeparateXYZ")
    s.operation, m.operation = "SUBTRACT", "SCALE"
    s.inputs[1].default_value, m.inputs["Scale"].default_value = K.SEAT, 1000
    k.new(g.outputs["Position"], s.inputs[0])
    k.new(s.outputs[0], m.inputs[0])
    k.new(m.outputs[0], x.inputs[0])
    return x.outputs


def one_by_one(N, k):
    """Eight blocks along the memory light bar; mp_step 0 to 8 switches them on in turn."""
    y = place_xyz(N, k)["Y"]
    block = math_node(N, k, "FLOOR", math_node(N, k, "DIVIDE", math_node(N, k, "ADD", y, 67.2), 15.9))
    return math_node(N, k, "SUBTRACT", prop(N, "mp_step"), block, True)


def turning(N, k):
    """Three soft arcs that travel round the pump ring; mp_arcs 0 is the plain ring, mp_spin the angle."""
    p = place_xyz(N, k)
    a = math_node(N, k, "ARCTAN2", p["Y"], p["X"])
    w = math_node(N, k, "COSINE", math_node(N, k, "ADD", math_node(N, k, "MULTIPLY", a, 3), prop(N, "mp_spin")))
    w = math_node(N, k, "POWER", math_node(N, k, "ADD", math_node(N, k, "MULTIPLY", w, .5), .5), 3)
    arcs = prop(N, "mp_arcs")
    bright = math_node(N, k, "ADD", .25, math_node(N, k, "MULTIPLY", w, 1.5))
    return math_node(N, k, "ADD", math_node(N, k, "MULTIPLY", bright, arcs), math_node(N, k, "SUBTRACT", 1, arcs))


def local(o, name, build):
    for sl in o.material_slots:
        if sl.material and sl.material.name.startswith(name):
            m = sl.material.copy()
            mask(m, build)
            sl.link, sl.material = "OBJECT", m


def line_mask(axis, start, end):
    """Light that has travelled mp_run (0 to 1) of the way along one axis."""
    def f(N, k):
        v = place_xyz(N, k)[axis]
        d = math_node(N, k, "DIVIDE", math_node(N, k, "SUBTRACT", v, start), end - start)
        return math_node(N, k, "MULTIPLY", math_node(N, k, "SUBTRACT", math_node(N, k, "MULTIPLY", prop(N, "mp_run"), 1.06), d), 18, True)
    return f


def along(pts, f):
    n = [(Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:])]
    r = f * sum(n)
    for i, d in enumerate(n):
        if r <= d or i == len(n) - 1:
            return Vector(pts[i]).lerp(Vector(pts[i + 1]), min(1, r / d))
        r -= d


def build(P):
    S = bpy.context.scene
    lo, hi = card(P)
    before, keyed = B.build(P)
    hero = bpy.data.collections["LL_Hero"]
    rest = bpy.data.collections["LL_Rest"]
    gpu = bpy.data.collections.new("LL_Card")
    for n in P:
        if n.startswith("GPU"):
            hero.objects.unlink(P[n][0])
            gpu.objects.link(P[n][0])
    bpy.data.objects["Cube"].visible_camera = False      # the 2 m room round the set; the camera leaves it at the end
    strong = bpy.data.materials["MP_Light_Line"]
    cards = [(K.card("city", rest, (-60, 380, 420), (10, -60, 0), (420, 120), (.72, .85, 1)), 2.2, lambda t: ease(.03, .16, t) * mix(1, 1.8, ease(.70, .84, t))),
             (K.card("city_side", rest, (-420, -160, 200), (10, -60, 0), (60, 420), (.8, .9, 1)), 1.0, lambda t: ease(.03, .16, t)),
             (K.card("card_top", gpu, (40, 260, 420), (20, -100, 60), (380, 60), (.75, .87, 1)), 5.5, lambda t: ease(.40, .44, t)),
             (K.card("card_low", gpu, (-200, -420, 240), (20, -130, 60), (60, 300), (1, .97, .93)), 3.6, lambda t: ease(.40, .44, t)),
             (K.card("low_board", rest, (60, -520, 420), (10, -180, 0), (380, 90), (.75, .87, 1)), 3.0, lambda t: ease(.70, .84, t))]
    # 02: the tracks to the card slot, their light and the drawn place
    with bpy.data.libraries.load(K.HW + r"\HW-011_Circuit_Traces\04_Blender\HW-011_v002.blend", link=True) as (_s, dst):
        dst.objects = ["HW-011__tracks_cpu_to_pcie"]
    o = dst.objects[0]
    S.collection.objects.link(o)
    bpy.context.view_layer.update()
    pcie = o.copy()
    pcie.parent = None
    pcie.matrix_world = Matrix.Translation((0, 0, .00008)) @ o.matrix_world
    S.collection.objects.unlink(o)
    S.collection.objects.link(pcie)
    m = strong.copy()
    m.name = "MP_Light_Run"
    mask(m, line_mask("Y", -35, -87))
    for sl in pcie.material_slots:
        sl.link, sl.material = "OBJECT", m
    pcie["mp_run"] = 0.0
    x0, x1, y0, y1, z = lo[0] - 3, hi[0] + 3, lo[1] - 4.2, hi[1] + 4.2, 9.6
    spot = B.wire("card_place", [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z), (x0, y1, z)], .22, strong)
    # 04: power lines behind the memory, then one line round the board
    power = []
    for i in range(4):
        d = i * .9
        power.append([(33.8, 30.5 + d, -2.4), (40 + d, 30.5 + d, -2.4), (40 + d, 78.5 + d, -2.4), (92.5 + d, 78.5 + d, -2.4), (92.5 + d, 9 - d, -2.4), (121.5, 9 - d, -2.4)])
    power_w = [B.wire(f"power_{i + 1}", p, .13, strong) for i, p in enumerate(power)]
    round_board = B.wire("round_board", [(*p, -3.2) for p in EDGE], .6, strong)
    # light that keeps moving at the end
    routes = [B.tracks()[i][0] for i in (4, 10, 16)] + [power[0], power[3]]
    ball = keyed["dots"][0]
    runners = []
    for i in range(len(routes)):
        r = ball.copy()
        r.name = f"runner_{i + 1}"
        r.animation_data_clear()
        r.scale = (1.7,) * 3
        S.collection.objects.link(r)
        runners.append(r)
    tip = K.card("socket_glow", rest, (112, -10, 40), (126, -10, 0), (12, 50), B.BLUE)
    for n, (q, _r) in P.items():
        if n.endswith("__light_bar"):
            local(q, "HW_RAM", one_by_one) if False else None
            for sl in q.material_slots:
                if sl.material.name.startswith(("HW_RAM_LED", "HW_RAM_Edge")):
                    c = sl.material.copy()
                    mask(c, one_by_one)
                    sl.link, sl.material = "OBJECT", c
            q["mp_step"] = 8.0
        if n in ("HW-008_pump__light_ring", "HW-008_pump__light_side"):
            local(q, "HW_Pump_Light", turning)
            q["mp_arcs"], q["mp_spin"] = 0.0, 0.0
    cam = keyed["cam"]
    begin = {}

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def pose(t, kind="desktop"):
        if begin.get("kind") != kind:
            before(1.0, kind)                       # the last picture of the scene before
            begin.update(kind=kind, lights={o.name: o.data.energy for o in keyed["lights"]}, lines={o.name: o.color[3] for o in keyed["wires"]})
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        dark = ease(.01, .12, t)
        for o in keyed["lights"]:
            o.data.energy = begin["lights"][o.name] * mix(1, .45 if o.name.startswith(("rise", "mem")) or "rise" in o.name else 1, dark)
            o.hide_render = o.data.energy < .0005
        for o, w, f in cards:
            o.data.energy = w * f(t)
            o.hide_render = o.data.energy < .0005
        # 01 People
        run = ease(.17, .23, t)
        for i, o in enumerate(keyed["wires"][1:]):
            was = begin["lines"][o.name]
            o.data.bevel_factor_end = 1 if t < .14 else max(.001, min(1, run * 1.2 - .02 * (i % 3)))
            show(o, was * (1 - ease(.02, .11, t)) if t < .14 else LINE * ease(.17, .175, t) * stay(0, t))
        for n, (o, _r) in P.items():
            if n.startswith("RAM") and "mp_glow" in o:
                bar = n.endswith("__light_bar")
                late = .045 * (n[3] == "2")
                o["mp_glow"] = .8 * (1 - ease(.02, .11, t)) if t < .14 else .8 * stay(0, t) * (1 if bar else ease(.225 + late, .26 + late, t))
                if bar:
                    o["mp_step"] = 8.0 if t < .14 else 8 * max(0, min(1, (t - .225 - late) / .05))
                o.update_tag()
            if n.startswith("HW-008_pump") and "mp_glow" in o:          # 03 Platforms
                on = ease(.575, .61, t)
                o["mp_glow"] = mix(mix(1, .22, dark), 1, on) * mix(1, stay(2, t), on)
                if "mp_arcs" in o:
                    o["mp_arcs"], o["mp_spin"] = on, -110 * max(0, t - .575)
                o.update_tag()
            if n.startswith("GPU"):                                     # 02 Products
                q = card_offset(t)
                o.matrix_world = Matrix.Translation(Vector(q) / 1000) @ _r
                o.hide_render = o.hide_viewport = t < .40
        pcie["mp_run"] = ease(.35, .41, t)
        show(pcie, LINE * ease(.35, .355, t) * stay(1, t))
        spot.data.bevel_factor_end = max(.001, ease(.40, .435, t))
        show(spot, LINE * ease(.40, .405, t) * stay(1, t))
        # 04 Programs
        for i, o in enumerate(power_w):
            o.data.bevel_factor_end = max(.001, ease(.705 + i * .003, .765 + i * .003, t))
            show(o, LINE * ease(.705, .71, t) * stay(3, t))
        tip.data.energy = .14 * ease(.755, .785, t) * stay(3, t)
        tip.hide_render = tip.data.energy < .0005
        round_board.data.bevel_factor_end = max(.001, ease(.78, .865, t))
        show(round_board, LINE * ease(.78, .785, t) * stay(3, t))
        for i, (o, p) in enumerate(zip(runners, routes)):
            f = ((t - .89) * 62 / math.pi + i * .13) % 1
            o.location = K.SEAT + (along(p, f) + Vector((0, 0, .5))) / 1000
            show(o, 2 * LINE * ease(.89, .905, t) * math.sin(math.pi * f))
    keyed.update(new_lights=[c[0] for c in cards] + [tip], glow=[o for o in [pcie, spot, round_board, *power_w, *runners]], pcie=pcie, runners=runners)
    return pose, keyed


def check(P):
    card(P)
    dg = bpy.context.evaluated_depsgraph_get()
    skip = ("vias", "silkscreen", "pads", "traces", "contacts")
    T = {}
    for n, (o, r) in P.items():
        if o.type == "MESH" and not n.endswith(skip) and not (n.startswith("GPU") and n.endswith(("fan_1_rotor", "fan_2_rotor", "fan_3_rotor", "small_parts", "fins", "heatpipes"))):
            v, f = B.mesh_mm(o, r, dg)
            if f:
                T[n] = (v, f)
    still = {n: BVHTree.FromPolygons(*T[n]) for n in T if not n.startswith("GPU")}
    last = None
    for q in [(0, -330, 45), (0, -200, 45), (0, -100, 45), (0, -40, 45), (0, 0, 45), (0, 0, 30), (0, 0, 20), (0, 0, 12), (0, 0, 8), (0, 0, 4), (0, 0, 2), (0, 0, 0)]:
        hits = sorted({f"{n[5:]}x{m}" for n in T if n.startswith("GPU") for m, b in still.items() if BVHTree.FromPolygons([p + Vector(q) for p in T[n][0]], T[n][1]).overlap(b)})
        print("CHECK card at", q, hits or "clear")
    for n in ("GPU__cover", "GPU__board", "GPU__slot_bracket"):
        v = T[n][0]
        print("BOX", n, [f"{min(p[i] for p in v):.0f}..{max(p[i] for p in v):.0f}" for i in range(3)])
    o = P["HW-002__board"]
    with bpy.data.libraries.load(K.HW + r"\HW-011_Circuit_Traces\04_Blender\HW-011_v002.blend", link=True) as (_s, dst):
        dst.objects = ["HW-011__tracks_cpu_to_pcie"]
    bpy.context.scene.collection.objects.link(dst.objects[0])
    bpy.context.view_layer.update()
    print("TRACK height", round(max(((dst.objects[0].matrix_world @ v.co) - K.SEAT).z for v in dst.objects[0].data.vertices) * 1000, 3))


def points(P, pose, keyed, folder, count=0):
    skip = ("small_parts", "vias", "pads", "chips", "silkscreen", "traces")
    obj = {n: o for n, (o, _r) in P.items() if o.type == "MESH" and not n.endswith(skip)}
    C = core_points.cloud(obj)
    grey = {"HW-002__board": 26, "GPU__cover": 120, "GPU__backplate": 90, "HW-008_pump__body": 70}
    for kind, (w, h) in (("desktop", (960, 540)), ("mobile", (360, 540))):
        for t in [i / (count - 1) for i in range(count)] or (0, .08, .15, .20, .26, .33, .39, .43, .455, .51, .60, .67, .75, .82, .88, .96):
            pose(t, kind)
            bpy.context.view_layer.update()
            layers = []
            for n, p in C.items():
                o = obj[n]
                if o.hide_render:
                    continue
                g = grey.get(n, 55)
                on = "mp_glow" in o and o["mp_glow"] > .3 and o.get("mp_step", 8) > 7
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
    glow = [o for _n, (o, _r) in P.items() if any(q in o for q in ("mp_glow", "mp_step", "mp_arcs"))]
    cards = [o for n, (o, _r) in P.items() if n.startswith("GPU")]
    for f in range(COUNT):
        pose(f / (COUNT - 1))
        for o in glow:
            for q in ("mp_glow", "mp_step", "mp_arcs", "mp_spin"):
                if q in o:
                    o.keyframe_insert(f'["{q}"]', frame=f)
        k["pcie"].keyframe_insert('["mp_run"]', frame=f)
        for o in k["lights"] + k["new_lights"]:
            o.data.keyframe_insert("energy", frame=f)
            o.keyframe_insert("hide_render", frame=f)
        for o in k["wires"][1:] + k["glow"]:
            o.keyframe_insert("color", frame=f)
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)
            if o.type == "CURVE":
                o.data.keyframe_insert("bevel_factor_end", frame=f)
        for o in cards + k["runners"] + [k["cam"]]:
            o.keyframe_insert("location", frame=f)
        for o in cards:
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)
        k["cam"].keyframe_insert("rotation_euler", frame=f)
        for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
            k["cam"].data.keyframe_insert(q, frame=f)
    S.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("SAVED", path)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = K.parts()
    B.memory(P)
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
