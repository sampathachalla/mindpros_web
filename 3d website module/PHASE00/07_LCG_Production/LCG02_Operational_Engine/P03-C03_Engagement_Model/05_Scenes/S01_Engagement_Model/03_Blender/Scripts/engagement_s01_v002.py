"""LCG02_P03-C03_S01 Engagement model, version 2 (story approved by the owner from the moving sketch, 2026-12-23).
Two memory sticks tell it. Constraint: the first stick comes down the wrong way round, its notch misses the key in the slot and it stops.
Match: it turns round, notch and key line up and it goes in. Carry through: the second stick goes in beside it, the light runs along the
first, is handed to the second and goes on over the board.
  blender -b --factory-startup -P engagement_s01_v002.py -- --check            clearance of every moving part
  blender -b --factory-startup -P engagement_s01_v002.py -- --points DIR [N]   point drawings (no rendering), N evenly spaced
  blender -b --factory-startup -P engagement_s01_v002.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P engagement_s01_v002.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of Connected delivery system (delivery_s01_v002.py at t = 1).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                r"F:\mindpros\07_LCG_Production\LCG02_Operational_Engine\P01-C02_Connected_Delivery_System\05_Scenes\S01_Connected_Delivery_System\03_Blender\Scripts"]
import delivery_s01_v002 as D
import engagement_s01 as E1

V1, K, H, B, ease, mix, core_points = D.V1, D.K, D.H, D.B, D.ease, D.mix, D.core_points
COUNT = 240
XA, XB, MID = 76.0, 59.0, -3.6              # the first stick (RAM2), the second (RAM1), middle of a stick
KEY = .4                                    # the key in the slot; the notch of a stick sits over it when it is the right way round
STOP = 3.45                                 # the wrong way round the stick rests on the key (its top is 3.4 mm above the seated edge)
HOLD = 50                                   # high enough to turn clear of the pump
IN_A, IN_B = .633, .768                     # the clicks
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *D.KEYS[-1][1:]),
    (0.14, (72, -4, 34), 640, 62, 22, 72, -.14, (XA, 0, 54), 13, .74),
    (0.21, (74, -4, 32), 620, 64, 20, 72, -.14, (XA, 0, 44), 13, .74),
    (0.29, (XA, -5, 14), 462, 67, 17, 72, -.165, (XA + 3, -4, 6), 14, .74),     # Constraint: it stops on the key
    (0.41, (XA, -5, 14), 452, 69, 17, 72, -.165, (XA + 3, -4, 6), 14, .74),
    (0.50, (XA, -4, 34), 610, 71, 19, 72, -.14, (XA, 0, 50), 14, .74),         # Match: it turns round
    (0.57, (XA, -4, 28), 590, 72, 18, 72, -.14, (XA + 3, -4, 24), 14, .74),
    (0.64, (XA, -4, 18), 525, 73, 20, 72, -.16, (XA + 3, -4, 10), 14, .74),
    (0.72, (68, -4, 24), 600, 74, 29, 72, -.14, (68, 0, 24), 15, .74),         # Carry through: the second stick
    (0.80, (68, -4, 20), 600, 75, 31, 72, -.14, (68, 0, 30), 15, .74),
    (0.93, (78, 0, 14), 680, 78, 33, 72, -.14, (70, 0, 24), 15, .74),
    (1.00, (78, 0, 14), 700, 80, 33, 72, -.14, (70, 0, 24), 15, .74),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
VIEWS = (.20, .44, .68, .94)                # where the three steps and the ending begin
AMBER = (1, .30, .03)


def a_z(t):
    if t < .2:
        return HOLD * ease(.02, .075, t)
    if t < .5:
        return mix(HOLD, STOP, ease(.215, .285, t) * (1 - ease(.42, .455, t)))
    return mix(HOLD, 9, ease(.575, .612, t)) - 9 * ease(.615, IN_A, t)


def a_turn(t):
    return 180 * (ease(.072, .17, t) if t < .3 else 1 - ease(.45, .555, t))


def b_z(t):
    if t < .15:
        return D.leave(t, .025, .125, 160)
    return D.arrive(t, .652, .74, 130, 26) - 26 * ease(.742, IN_B, t)


def latch_open(n, t):
    c = IN_A if n == "2" else IN_B
    return ease(.003, .02, t) if t < .15 else 1 - ease(c - .008, c + .008, t)


def moved(n, t):
    up = lambda x, y, z: Matrix.Translation(Vector((x, y, z)) / 1000)
    if n.startswith("RAM2"):
        return up(0, 0, a_z(t)) @ D.about((XA, MID, 0), Matrix.Rotation(math.radians(a_turn(t)), 4, "Z"))
    if n.startswith("RAM1"):
        return up(0, 0, b_z(t))
    if n.startswith("HW-002__latch"):
        return D.hinge(n, latch_open(n[14], t))
    if n.startswith("GPU"):
        return up(0, -D.leave(t, .02, .15, 215), 45 * ease(0, .045, t))
    if n.startswith("PLUG"):                # straight up out of the socket
        return up(0, 0, D.leave(t, .012, .125, 220))
    return None


def away(n, t):
    if n.startswith("RAM1"):
        return .125 <= t < .652
    return t >= .15 and n.startswith("GPU") or t >= .125 and n.startswith("PLUG")


def from_the_end(N, k):
    """The eight blocks of a light bar in the other order; mp_back 0 to 8."""
    f = V1.math_node
    block = f(N, k, "FLOOR", f(N, k, "DIVIDE", f(N, k, "ADD", V1.place_xyz(N, k)["Y"], 67.2), 15.9))
    return f(N, k, "SUBTRACT", V1.prop(N, "mp_back"), f(N, k, "SUBTRACT", 7, block), True)


def build(P):
    S = bpy.context.scene
    before, keyed = D.build(P)
    strong = bpy.data.materials["MP_Light_Line"]
    amber = strong.copy()
    amber.name = "MP_Light_Miss"
    next(n for n in amber.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (*AMBER, 1)
    sticks = bpy.data.collections.new("LL_Stick")
    for n, (o, _r) in P.items():
        if n.startswith("RAM"):
            sticks.objects.link(o)
    slots, rest = bpy.data.collections["LL_Memory"], bpy.data.collections["LL_Rest"]
    cards = [(K.card(n, c, p, a, s, col), w) for n, c, p, a, s, w, col in (
        ("stick_key", sticks, (340, -190, 170), (XA, 0, 26), (36, 240), 2.2, (1, .97, .93)),
        ("stick_rim", sticks, (-150, 40, 260), (XA, 0, 40), (300, 36), 3.6, (.75, .87, 1)),
        ("stick_side", sticks, (230, 330, 130), (XA, 10, 26), (36, 220), 2.0, (.8, .9, 1)),
        ("slot_low", slots, (300, -120, 160), (80, 0, 0), (30, 240), 2.8, (.8, .9, 1)),
        ("board_low", rest, (260, 120, 260), (100, 0, 0), (60, 360), 1.9, (.75, .87, 1)))]
    clicks = [(K.card("click_in_" + n, slots, (x + 54, -4, 60), (x, -4, 5), (14, 130), B.BLUE), c) for n, x, c in (("a", XA, IN_A), ("b", XB, IN_B))]
    P["RAM1__light_bar"][0]["mp_back"] = 8.0
    for sl in P["RAM1__light_bar"][0].material_slots:
        if sl.material.name.startswith(("HW_RAM_LED", "HW_RAM_Edge")):
            V1.mask(sl.material, from_the_end)             # already a local copy of this one bar
    # two short rods: one lying on the slots in front of the key, one on the stick above its notch
    rods = {}
    for tone, m in (("miss", amber), ("fit", strong)):
        for part, h in (("key", 7.0), ("notch", 11.0)):
            o = E1.bar(f"{tone}_{part}", "z", .55, m)
            o.data.transform(Matrix.Diagonal((1, 1, h, 1)))
            if part == "key":
                o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
            rods[tone, part] = o
    out = [B.wire(f"out_{i + 1}", p, .075, strong) for i, p in enumerate(E1.lines()[1])]
    hand = keyed["dots"][0].copy()
    hand.name = "hand_over"
    hand.animation_data_clear()
    hand.scale = (4.5,) * 3
    S.collection.objects.link(hand)
    cam = keyed["cam"]
    old_lights, old_lines = keyed["lights"] + keyed["new_lights"], keyed["wires"] + keyed["glow"]
    begin = {}

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def pose(t, kind="desktop"):
        if begin.get("kind") != kind:
            before(1.0, kind)
            begin.update(kind=kind, lights=[o.data.energy for o in old_lights], lines=[o.color[3] for o in old_lines],
                         glow={n: o["mp_glow"] for n, (o, _r) in P.items() if "mp_glow" in o},
                         turned={n: o.matrix_world.copy() for n, (o, _r) in P.items() if n.endswith("rotor")})
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        gone = ease(.01, .115, t)                          # the finished computer goes dark
        for o, e in zip(old_lights, begin["lights"]):
            o.data.energy = e * mix(1, .02, gone)
            o.hide_render = o.data.energy < .0005
        for o, e in zip(old_lines, begin["lines"]):
            show(o, e * (1 - ease(.0, .08, t)))
        for o, w in cards:
            o.data.energy = w * ease(.03, .12, t)
            o.hide_render = o.data.energy < .0005
        for o, c in clicks:
            o.data.energy = .22 * D.flash(c, t)
            o.hide_render = o.data.energy < .0005
        beat = 1 if t < .94 else .86 + .14 * math.sin((t - .94) * 80 + math.pi / 2)
        was = 1 - ease(0, .025, t)
        for n, (o, r) in P.items():
            m = moved(n, t)
            if m is not None:
                o.matrix_world = m @ begin["turned"].get(n, r)
                o.hide_render = o.hide_viewport = away(n, t)
            if "mp_glow" not in o:
                continue
            first = n.startswith("RAM2")
            run = ease(.80, .86, t) if first else ease(.865, .915, t)
            click = D.flash(IN_A if first else IN_B, t)
            if n.endswith("__light_bar"):
                on = t > .795 if first else t > .862
                o["mp_step" if first else "mp_back"] = 8 * run if on else 8.0
                o["mp_glow"] = max(begin["glow"][n] * was, .8 * beat if on else .45 * click)
            elif n.startswith("RAM"):
                o["mp_glow"] = max(begin["glow"][n] * was, .7 * run * beat)
            else:
                o["mp_glow"] = begin["glow"][n] * (1 - ease(.01, .10, t))
            o.update_tag()
        # the notch and the key: apart while it does not fit, one line when it does
        a = math.radians(a_turn(t))
        notch = MID + (KEY - MID) * math.cos(a)
        see = {"miss": ease(.29, .305, t) * (1 - ease(.42, .435, t)), "fit": ease(.55, .565, t) * (1 - ease(.625, .645, t))}
        for (tone, part), o in rods.items():
            y, z = (KEY, 5.5) if part == "key" else (notch, a_z(t) + 11.2)
            o.location = K.SEAT + Vector((XA + (8.4 if part == "key" else 4.6), y, z)) / 1000
            show(o, D.LINE * (.8 if tone == "fit" else .3) * see[tone])
        # the light is handed over, then leaves over the board
        h = ease(.848, .872, t)
        hand.location = K.SEAT + Vector((mix(XA, XB, h), 60, 41 + 7 * math.sin(math.pi * h))) / 1000
        show(hand, .4 * ease(.845, .85, t) * (1 - ease(.868, .876, t)))
        for i, o in enumerate(out):
            o.data.bevel_factor_end = max(.001, ease(.895 + .003 * i, .93 + .003 * i, t))
            show(o, .9 * D.LINE * ease(.895, .90, t) * beat)
    keyed.update(new_lights=keyed["new_lights"] + [c[0] for c in cards + clicks], glow=keyed["glow"] + list(rods.values()) + out + [hand])
    return pose, keyed


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = D.parts()
    if A[0] == "--check":
        return D.check(P, moved, away, COUNT)
    pose, keyed = build(P)
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    if A[0] == "--points":
        return D.points(P, pose, keyed, *A[1:2], *map(int, A[2:3]),
                        times=(0, .02, .04, .05, .06, .07, .08, .09, .10, .11, .12, .13, .14, .148, .20, .25, .285, .36, .43, .46, .50, .55, .60, .635, .70, .74, .77, .83, .86, .89, .92, .97))
    kind, scale, samples = (A[1], int(A[2]), int(A[3])) if A[0] != "--save" else ("desktop", 100, 128)
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if A[0] == "--save":
        return D.save(A[1], pose, keyed, P)
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()