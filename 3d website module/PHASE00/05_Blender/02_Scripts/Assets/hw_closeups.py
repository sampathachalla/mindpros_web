"""Close-up versions for LCG01 and LCG02, built with hw_kit.py and called by build_hw.py. The approved PC is not changed.

pump   HW-008_pump     cooler pump; exact shapes and sizes of the approved pump (HW-008_v002.sculta) with more detail; lifts off the processor.
ram    HW-004_closeup  one memory module that opens: circuit board, 16 chips in 4 banks, signal tracks, two heat spreaders, light bar, slot.
cables HW-015_in_pc    the three cables at their places in the PC, seated on HW-002 and on the 16-pin socket of HW-003.

Frames (mm): pump and ram use the board frame (x right, y up the board, z out of the board); ram lies along x.
In the PC tower frame: tower = place @ asset, matrices in the root property mp_place_in_pc. cables is in the tower frame itself.
"""
import json
import math

import bpy
from mathutils import Matrix, Vector

from hw_kit import *  # noqa: F403

FRONT = R(90, "X")                                             # flat shapes in (x, z), thickness towards -y


def place_in_pc(A, *rows):
    A.root["mp_place_in_pc"] = json.dumps(rows)
    A.root["mp_frame_note"] = "tower frame of AST_002_PC_Tower (mm) = matrix @ asset frame (mm)"


def pump(A):
    closeup_materials()
    dark, n = "HW_Pump_Dark", 160
    place_in_pc(A, [0, 0, -1, 36.4], [-1, 0, 0, 95], [0, 1, 0, 274], [0, 0, 0, 1])
    # copper plate with countersunk screws
    seats = [(sx * 22.6, sy * 22.6) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 22.8, 0) for sx in (-1, 1)] + [(0, sy * 22.8) for sy in (-1, 1)]
    A.add("coldplate", "HW_Cold_Plate", plate(rrect(-26, -26, 26, 26, 3), 5.5, 8.5, [circle(x, y, 2.0, 32) for x, y in seats], bevel=0.5, res=3))
    A.add("coldplate", "HW_Hole", *[cyl(x, y, 2.1, 6.9, 8.4, 32) for x, y in seats])
    for x, y in seats:
        A.place(screw(1.75, 0.9, "HW_Steel"), T(x, y, 6.9) @ R(180, "X"), "coldplate")
    # body: base, pump housing with a groove, lit gap, head with a recess
    A.add("body", dark, lathe([(0, 8.5), (35.5, 8.5), (36.2, 8.8), (36.5, 9.5), (36.5, 14.4)], n))
    A.add("body", dark, lathe([(36.0, 14.4), (39.4, 14.4), (40.0, 14.65), (40.2, 15.2), (40.2, 17.7), (39.2, 17.8), (39.2, 19.0), (40.2, 19.1), (40.2, 30.6), (40.0, 31.1), (39.4, 31.35), (37.0, 31.4)], n))
    A.add("body", dark, lathe([(37.0, 33.0), (40.0, 33.0), (40.6, 33.3), (40.8, 33.8), (40.8, 40.2), (40.55, 40.8), (39.95, 41.0), (37.75, 41.0), (37.4, 40.7), (37.4, 38.0), (0, 38.0)], n))
    smooth_field = lambda d: any(a < d < b for a, b in ((-15, 15), (75, 105), (165, 195), (255, 285), (345, 375)))
    A.add("body", dark, *[moved(box(39.9, -0.45, 20.6, 40.55, 0.45, 29.6, 0.2), R(k * 3.0, "Z")) for k in range(120) if not smooth_field(k * 3.0)])      # fine ribs
    A.add("body", "HW_Pump_Metal_Dark", lathe([(40.15, 19.6), (40.6, 19.7), (40.6, 20.2), (40.15, 20.3)], n), lathe([(40.15, 29.9), (40.6, 30.0), (40.6, 30.5), (40.15, 30.6)], n))
    for deg in (0, 180):                                      # smooth field with the name on each side
        f = R(deg, "Z") @ T(40.2, 0, 25.1) @ R(90, "Z") @ R(90, "X")
        A.add("body", dark, moved(box(-9.2, -4.2, -1.6, 9.2, 4.2, 0.55, 0.3), f))
        A.add("body", "HW_IC_Print", text("MINDPROS", 2.9, 0, 0, 0.55, t=0.02, m=f))
    # power socket at the lower side
    s = T(0, -39.8, 25.1) @ FRONT
    A.add("body", "HW_Plastic", plate(rrect(-7.5, -3.6, 7.5, 3.6, 0.8), -2.0, 1.6, [rrect(-6.2, -2.3, 6.2, 2.3, 0.4)], bevel=0.25, m=s))
    A.add("body", "HW_Hole", moved(box(-6.3, -2.4, -0.2, 6.3, 2.4, 0.4), s))
    A.add("body", "HW_Gold", *[moved(box((k - 2) * 2.2 - 0.32, -0.32, 0.3, (k - 2) * 2.2 + 0.32, 0.32, 1.3, 0.1), s) for k in range(5)])
    # lights: separate objects, strength from mp_glow
    A.add("light_side", "HW_Pump_Light", lathe([(37.3, 31.3), (40.55, 31.35), (40.7, 31.6), (40.7, 32.8), (40.55, 33.05), (37.3, 33.1), (37.3, 31.3)], n))
    A.add("light_ring", "HW_Pump_Light", lathe([(37.4, 40.4), (40.0, 40.4), (40.0, 41.75), (39.8, 42.0), (37.6, 42.0), (37.4, 41.75), (37.4, 40.4)], n))
    # bezel, plates with ticks, metal edge, glass
    A.add("bezel", "HW_Pump_Gloss", lathe([(27.4, 38.0), (37.2, 38.0), (37.2, 41.0), (37.0, 41.4), (36.4, 41.6), (28.8, 39.6), (27.4, 39.2), (27.4, 38.0)], n))
    tilt = math.degrees(math.atan2(2.0, 7.6))
    for k in range(60):
        long = k % 5 == 0
        A.add("bezel", "HW_Pump_Metal" if long else "HW_Bezel_Plate", moved(box(-1.5 if long else -0.8, -0.16, -0.05, 1.5 if long else 0.8, 0.16, 0.10), R(k * 6, "Z") @ T(33.0, 0, 40.71) @ R(-tilt, "Y")))
    A.add("bezel", "HW_Pump_Metal", lathe([(27.3, 39.0), (28.2, 39.0), (28.2, 39.7), (28.05, 39.85), (27.45, 39.85), (27.3, 39.7), (27.3, 39.0)], n))
    A.add("display_glass", "HW_Pump_Glass", lathe([(0, 38.05), (27.3, 38.05), (27.3, 38.6), (27.1, 38.85), (26.8, 38.9), (0, 38.9)], n))
    z = 38.92
    A.add("display", "HW_Display_White", text("CPU", 6.8, -18.5, 14.9, z, align="LEFT"), text("38", 20.0, 0, 0, 0, align="LEFT", m=T(-20.5, 6.6, z) @ Matrix.Diagonal((1.35, 1, 1, 1))), text("\u00b0C", 7.5, -1.6, 10.6, z, align="LEFT"),
          text("LOAD 24 %", 3.6, 1.0, -9.2, z, align="LEFT"))
    wave = [Vector((-20.5 + i * 1.05, -6.6 + 5.2 * (i / 38) ** 1.3 + 0.8 * math.sin(i * 0.55))) for i in range(39)]
    A.add("display", "HW_Display_Line", ribbons([wave], 0.7, z, z + 0.02))
    A.add("display", "HW_Display_White", *[moved(me, T(0, -17.4, z) @ Matrix.Diagonal((9.0, 9.0, 1, 1))) for me in mark_meshes()])
    # bracket arms, eyes, spring screws with a stud through the board
    for k in range(4):
        m = R(45 + 90 * k, "Z")
        A.add("bracket", dark, plate(rrect(32, -7.5, 56, 7.5, 1.4), 9.0, 15.0, [rrect(38, -4.5, 47, 4.5, 1.0)], bevel=0.8, res=3, m=m), plate(rrect(35, -5.5, 48, 5.5, 1.0), 9.3, 12.6, m=m))
        A.add("bracket", dark, plate(circle(56, 0, 7.5, 64), 9.0, 15.0, bevel=0.5, res=2, m=m))
        c = m @ T(56)
        A.add("bracket", "HW_Pump_Metal_Dark", lathe([(3.8, 14.9), (4.9, 14.9), (4.9, 15.25), (3.8, 15.25)], 48, c))
        A.add("screws", "HW_Pump_Metal", lathe([(0, 15.4), (4.0, 15.4), (4.0, 21.6), (3.6, 22.0), (0, 22.0)], 48, c), *[moved(box(3.85, -0.18, 15.9, 4.25, 0.18, 21.2, 0.08, 1), c @ R(a * 12, "Z")) for a in range(30)])
        A.add("screws", "HW_Hole", moved(box(-2.9, -0.5, 21.98, 2.9, 0.5, 22.01), c), moved(box(-0.5, -2.9, 21.98, 0.5, 2.9, 22.01), c))
        A.add("screws", "HW_Pump_Metal", lathe([(0, -4.0), (1.2, -4.0), (1.5, -3.7), (1.5, 15.4)], 24, c), lathe([(1.5, 2.4), (3.0, 2.4), (3.0, 3.0), (1.5, 3.0)], 32, c))
        coil = [(2.15 * math.cos(q), 2.15 * math.sin(q), 3.3 + 5.4 * q / (6 * TAU)) for q in (i * TAU / 20 for i in range(121))]
        A.add("screws", "HW_Steel", moved(tube(coil, 0.28, 2, 1, bezier=False), c))
    # hose fittings with two grooves (the hoses and collars are HW-008_tubes)
    for x in (-17, 17):
        f = T(x, 35.5, 23.5) @ R(-90, "X")
        prof = [(0, 0), (7.2, 0), (7.4, 0.3)]
        for g in (4.6, 7.2):
            prof += [(7.4, g), (6.9, g + 0.1), (6.9, g + 0.9), (7.4, g + 1.0)]
        A.add("fittings", "HW_Pump_Metal_Dark", lathe([*prof, (7.4, 10.4), (7.0, 11.0), (4.2, 11.0), (4.2, 9.0), (0, 9.0)], 64, f))
    for p in ("light_side", "light_ring", "display"):
        A.props[p] = {"mp_glow": 1.0}
    A.root["mp_note"] = "lift: move the root along its +z (up to 36 mm) together with HW-008T__pump_lift; on the socket of HW-002 v002 the pump rests 2.35 mm higher than in the approved PC"
    A.anchor("PUMP_PLATE", (0, 0, 5.5), (0, 0, 1), "copper plate, looks up at it from the processor")
    A.anchor("PUMP_DISPLAY", (0, 0, 39), (0, 0, -1), "display middle")
    A.anchor("PUMP_EDGE", (40.7, 0, 32.2), (-1, 0, 0), "lit edge")
    A.anchor("PUMP_FITTING_IN", (17, 46.5, 23.5), (0, -1, 0), "inlet hose (HW-008T tube at tower y 78)")
    A.anchor("PUMP_FITTING_OUT", (-17, 46.5, 23.5), (0, -1, 0), "outlet hose (tower y 112)")
    bpy.context.scene["mp_preview_states"] = json.dumps({"under": {"PREVIEW_floor": {"hide": True}}})
    return 110, {"hero": ((70, -190, 150), (0, 0, 18), 58, 13), "top": ((0, -2, 330), (0, 0, 20), 65, 16), "edge": ((95, -95, 62), (24, -22, 34), 75, 11), "under": ((60, -120, -95), (0, 0, 8), 58, 13), "display": ((14, -70, 100), (0, 0, 39), 62, 13)}, \
        {"standard": "none", "estimates": ["all sizes: those of the approved pump (radius 41 mm, measured in the PC reference)", "studs, springs, power socket and ribs are added detail"]}


# ------------------------------------------------------------------ memory
BAR = [(-3.3, -54), (3.4, -54), (3.4, 6.5), (1.3, 9.5), (1.3, 33.5), (2.1, 36.5), (2.1, 51.5), (-3.1, 51.5), (-3.1, 36), (-3.6, 33.5), (-3.6, 30), (-3.3, 27)]
BLOCKS = ([(-3.1, 55.5), (2.1, 55.5), (2.1, 63.5), (-3.1, 63.5)], [(-3.0, -63.5), (3.2, -63.5), (3.2, -58), (-3.0, -58)])
CHIPS = [s * x for s in (-1, 1) for x in (16.5, 30.0, 43.5, 57.0)]


def ram(A):
    closeup_materials()
    place_in_pc(A, [0, 0, -1, 36.0], [0, 1, 0, 27.5], [1, 0, 0, 270.5], [0, 0, 0, 1])
    A.root["mp_slots"] = "tower y 27.5 (A2) and 10.5 (B2); on HW-002: anchors MB_RAM_A2 and MB_RAM_B2, turned 90 deg about z"
    faces = (T(0, -0.6, 0) @ FRONT, R(180, "Z") @ T(0, -0.6, 0) @ FRONT)                 # front and back of the circuit board, flat frame (x, z)
    pcb = [(-65, 2.9), (2.7, 2.9), (2.7, 6.2), (5.3, 6.2), (5.3, 2.9), (65, 2.9), (65, 37.4), (-65, 37.4)]
    A.add("pcb", "HW_Mask", plate(pcb, -0.6, 0.6, [circle(x, 34.6, 0.9, 24) for x in (-62.6, 62.6)], bevel=0.05, m=FRONT))
    rename = lambda m: "HW_RAM_Trace" if m == "HW_Trace" else m
    for side, f in enumerate(faces):
        key = 4.0 if side == 0 else -4.0
        A.add("pcb", "HW_Gold", moved(repeat(box(-0.30, 3.1, 0.0, 0.30, 6.9, 0.03), [T(x, 0, 0) for x in [(i - 69.5) * 0.92 for i in range(140)] if abs(x - key) > 1.9]), f))
        t = Tracks(-64, 7.2, 64, 36.6, seed=11 + side)
        for x in CHIPS:                                                        # from the contacts to each chip
            x0 = x * 0.94
            t.bundle([(x0, 8.4), (x0, 9.8), (x, 9.8 + abs(x - x0)), (x, 15.4)], 12, 0.14, 0.18)
        A.place([("signal_in", rename(m), moved(me, f)) for _, m, me in t.items()])
        o = Tracks(-64, 7.2, 64, 36.6, seed=21)
        for s in (-1, 1):                                                      # shared line along the banks and back down to the contacts
            o.bundle([(s * 62.5, 30.8), (s * 10.3, 30.8), (s * 8.1, 28.6), (s * 8.1, 8.4)], 6, 0.14, 0.18)
        A.place([("signal_out", rename(m), moved(me, f)) for _, m, me in o.items()])
        for k, x in enumerate(sorted(CHIPS)):                                  # banks from left to right as seen from the front
            bank = f"bank_{(k if side == 0 else 7 - k) // 2 + 1}"
            A.place(bga(10.0, 11.0, 1.1, ("MP-DDR5", "16Gb 6400")), f @ T(x, 22, 0), bank)
            A.add(bank, "HW_RAM_Bank", plate(rrect(x - 5.75, 16.25, x + 5.75, 27.75, 0.5), 0.0, 0.05, [rrect(x - 5.25, 16.75, x + 5.25, 27.25, 0.3)], m=f))
            for j in range(4):
                A.place(ceramic(1.0, 0.5, 0.45), f @ T(x + (j - 1.5) * 2.4, 28.9, 0), "small_parts")
            for j in range(3):
                A.place(ceramic(1.0, 0.5, 0.32, "HW_Resistor"), f @ T(x - math.copysign(6.75, -x), 18.6 + j * 3.2, 0) @ R(90, "Z"), "small_parts")
        if side == 0:                                                         # power and control chips in the middle
            A.place(chip(5, 5, (1, 1), 0.5, 0.95, ("MP51", "PMIC"), 0.9), f @ T(0, 25.5, 0), "small_parts")
            for y in (19.4, 32.4):
                A.place(choke(3.0, 3.0, 1.15, "R47"), f @ T(0, y, 0), "small_parts")
            A.place(chip(2.0, 3.0, (1, 0), 0.5, 0.75, ("SPD",), 0.5), f @ T(0, 14.2, 0), "small_parts")
            for x in (-3.6, 3.6):
                for y in (12, 16.5, 20.5, 30.2, 34.4):
                    A.place(ceramic(1.0, 0.5, 0.45), f @ T(x, y, 0) @ R(90, "Z"), "small_parts")
        else:
            A.add("small_parts", "HW_IC_Print", text("MINDPROS", 1.5, 0, 26, 0.0, m=f), text("DDR5  32 GB", 1.0, 0, 23.6, 0.0, m=f))
    # heat spreaders: two shells that open towards -y and +y; outline, slots and panels of the approved module
    slits = [rrect(-57 + 6 * i - 1.5, 10.0, -57 + 6 * i + 1.5, 31.0, 0.6) for i in (0, 1, 17, 18, 19)]
    rec = rrect(9.5, 32.6, 33.5, 37.4, 0.6)
    panel = [(-44, 31), (-44, 10), (40, 10), (40, 24), (30, 31)]
    for part, f in (("spreader_front", FRONT), ("spreader_back", R(180, "Z") @ FRONT)):
        A.add(part, "HW_RAM_Body", plate(crect(-66.5, 7.8, 66.5, 40.0, 0.8), 1.98, 3.5, [*slits, rec], bevel=0.3, res=2, m=f), plate(rrect(9.0, 32.2, 34, 37.8, 0.6), 1.98, 2.9, m=f),
              moved(box(-66.5, 38.0, 0.06, 66.5, 40.0, 2.1, 0.2), f))
        A.add(part, "HW_RAM_Panel", plate(panel, 3.45, 4.1, bevel=0.2, res=2, m=f))
        A.add(part, "HW_Plastic_Grey", *[moved(box(x - 4.6, 17.2, 1.75, x + 4.6, 26.8, 2.0, 0.1), f) for x in CHIPS])
        A.add(part, "HW_Silk", text("MINDPROS", 6.4, -14, 22.4, 4.1, m=f), text("DDR5  6400  32 GB", 3.0, -14, 15.6, 4.1, m=f, font="segoeui.ttf"))
    # light bar on top
    P = lambda pts, k=1.0: [(v, -u * k) for u, v in pts]
    A.add("light_bar", "HW_RAM_LED", *[plate(P(q), 40.35, 42.2, bevel=0.4, res=3) for q in (BAR, *BLOCKS)])
    A.add("light_bar", "HW_RAM_Edge", *[plate(P(q, 1.28), 40.0, 40.7) for q in (BAR, *BLOCKS)])
    A.add("light_bar", "HW_RAM_Print", text("MINDPROS", 3.6, 21.5, 1.15, 42.2, t=0.03))
    A.place([("slot", m, me) for _, m, me in dimm_slots([Matrix()])])
    A.props.update({"light_bar": {"mp_glow": 1.0}, "signal_in": {"mp_glow": 0.0}, "signal_out": {"mp_glow": 0.0}, **{f"bank_{k}": {"mp_glow": 0.0} for k in (1, 2, 3, 4)}})
    A.root["mp_note"] = "open: move spreader_front along -y (40 mm). Signal: mp_glow (0..2) of signal_in, bank_1 to bank_4, signal_out. slot is only for close-ups without HW-002"
    A.anchor("RAM_INPUT", (0, -4, 7), (0, 1, 0), "contacts: the signal arrives (P03-C03-S01)")
    for k, x in enumerate((-50.25, -23.25, 23.25, 50.25), 1):
        A.anchor(f"RAM_BANK_{k}", (x, -4, 22), (0, 1, 0), "two chips on each side (P03-C03-S02)")
    A.anchor("RAM_OUTPUT", (8, -4, 9), (0, 1, 0), "outgoing pulse (P03-C03-S03)")
    A.anchor("RAM_LIGHT_BAR", (0, 0, 42.2), (0, 0, -1), "light bar")
    n = lambda p: f"HW-004_closeup__{p}"
    gone = {n("spreader_front"): {"hide": True}}
    bpy.context.scene["mp_preview_states"] = json.dumps({"open": {n("spreader_front"): {"move": [0, -34, 0]}}, "chips": gone, "signal": {**gone, "PREVIEW_floor": {"hide": True}, n("signal_in"): {"glow": 1.0}, n("bank_2"): {"glow": 1.0}, n("bank_3"): {"glow": 1.0}},
                                                         "pulse": {**gone, n("signal_out"): {"glow": 1.2}, **{n(f"bank_{k}"): {"glow": 1.0} for k in (1, 2, 3, 4)}}})
    return 145, {"hero": ((170, -215, 115), (0, 0, 22), 55, 16), "open": ((165, -200, 165), (0, -14, 18), 52, 16), "chips": ((-52, -92, 44), (-26, 0, 20), 58, 11), "signal": ((0, -210, 40), (0, 0, 21), 50, 16), "pulse": ((58, -80, 40), (26, 0, 18), 55, 13)}, \
        {"standard": "DDR5 module board 1.2 mm thick", "estimates": ["module 133 x 7 mm and slot as in the approved PC", "chips 10 x 11 mm, contact pitch, tracks and spreaders", "32 GB and 6400 are placeholders"]}


# ------------------------------------------------------------------ cables in the PC (tower frame: x to the back, y to the rear, z up)
def axes(at, x, y):
    x, y, at = Vector(x), Vector(y), Vector(at)
    z = x.cross(y)
    return Matrix(((x.x, y.x, z.x, at.x), (x.y, y.y, z.y, at.y), (x.z, y.z, z.z, at.z), (0, 0, 0, 1)))


def cables(A):
    plastic = "HW_Plastic"

    def plug(part, m, cols, rows, px, py, depth, over=None):
        """Mouth of the socket at z = 0, wires leave towards +z, latch on +y. over: size of a socket that the plug slides over."""
        w, d = cols * px + 1.2, rows * py + 1.2
        cx = lambda c: (c - (cols - 1) / 2) * px
        A.add(part, plastic, moved(box(-w / 2, -d / 2, 0.05, w / 2, d / 2, depth, 0.45, 3), m))
        A.add(part, plastic, *[moved(box(cx(c) + px * 0.5 - 0.12, s * d / 2 - 0.12, 2.0, cx(c) + px * 0.5 + 0.12, s * d / 2 + 0.12, depth - 1.5, 0.05, 1), m) for c in range(cols - 1) for s in (-1, 1)])
        if over:
            ow, od = over[0] / 2, over[1] / 2
            A.add(part, plastic, plate(rrect(-ow - 0.9, -od - 0.9, ow + 0.9, od + 0.9, 0.6), -4.0, 0.3, [rrect(-ow - 0.12, -od - 0.12, ow + 0.12, od + 0.12, 0.3)], bevel=0.2, m=m))
        else:
            q = px * 0.36
            A.add(part, plastic, moved(repeat(box(-q, -q, -6.0, q, q, 0.2, 0.2), [T(cx(c), (k - (rows - 1) / 2) * py) for c in range(cols) for k in range(rows)]), m))
        y = max(d, over[1] + 1.8 if over else 0) / 2
        A.add(part, plastic, moved(box(-2.6, y + 1.8, -3.0 if over else -5.5, 2.6, y + 2.8, depth - 1.0, 0.3), m), moved(box(-2.6, d / 2 - 0.4, 3.0, 2.6, y + 2.2, 5.2, 0.3), m),
              *[moved(box(-2.2, y + 2.6, depth - 2.0 - k * 1.1, 2.2, y + 3.05, depth - 1.5 - k * 1.1, 0.12), m) for k in range(4)])

    def bundle(part, centre, across, cols, rows, px, py, r, combs):
        wires, F = loom(centre, across, cols, rows, px, py, r)
        A.add(part, "HW_Braid", *wires)
        w, h, g = cols * px / 2 + 0.7, (rows - 1) * py / 2 + r + 0.9, min(0.5, (px - 2 * r) * 0.85) / 2
        for q in combs:
            f = F[int(q * (len(F) - 1))]
            bars = [box(-w, -1.7, -h, w, 1.7, -h + 0.7, 0.2), box(-w, -1.7, h - 0.7, w, 1.7, h, 0.2)] + [box((c - cols / 2) * px - g, -1.7, -h, (c - cols / 2) * px + g, 1.7, h, 0.1) for c in range(1, cols)]
            bars += [box(s * w - 0.35, -1.7, -h, s * w + 0.35, 1.7, h, 0.15) for s in (-1, 1)]
            A.add(part + "_combs", "HW_Plastic_Grey", *[moved(me, f) for me in bars])
        return sum((b.translation - c.translation).length for c, b in zip(F, F[1:]))

    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    ln = {}
    # board power, 24 pins: header of HW-002 (tower y -33.4, z 263.5, mouth at x 25)
    plug("plug_24pin", axes((25.0, -33.4, 263.5), Z, Y), 12, 2, 4.2, 4.2, 14.0)
    ln["24pin"] = bundle("cable_24pin", [(13, -33.4, 263.5), (6, -33.6, 263.5), (-6, -38.5, 263.5), (-11.5, -49, 263.5), (-7, -60, 263), (8, -65.0, 262), (26, -63.5, 260), (46, -61, 259)], [Z] * 8, 12, 2, 4.2, 4.2, 1.80, (0.30, 0.55))
    # processor power, two plugs of 8 pins at the top edge
    for k, y in enumerate((174.6, 156.0), 1):
        plug(f"plug_cpu_{k}", axes((25.0, y, 358.1), Y, -Z), 4, 2, 4.2, 4.2, 14.0)
        ln[f"cpu_{k}"] = bundle(f"cable_cpu_{k}", [(13, y, 358.1), (7, y, 359), (1, y, 366), (3.5, y, 377), (13, y, 384), (28, y, 383), (46, y, 381.5)], [Y] * 7, 4, 2, 4.2, 4.2, 1.70, (0.42,))
    # graphics card, 12 power pins: socket of the close-up card HW-003 (anchor GPU_POWER_SOCKET)
    plug("plug_gpu", axes((-57.0, 20.0, 187.4), Y, -X), 6, 2, 3.0, 3.2, 9.0, over=(21.0, 10.0))
    ln["gpu"] = bundle("cable_gpu", [(-57, 20, 195), (-57, 20, 199.5), (-52, 17.5, 205.5), (-40, 9, 206), (-26, -5, 201.5), (-12, -22, 195.5), (3, -41, 189.5), (17, -55, 184), (31, -61, 180), (46, -61.5, 178)],
                       [Y, Y, (0.1, 1, 0), (0.45, 0.9, 0), (0.75, 0.65, 0.2), (0.55, 0.45, 0.7), (0.2, 0.15, 0.97), Z, Z, Z], 6, 2, 3.0, 3.2, 1.30, (0.30, 0.56))
    A.anchor("CABLE_ATX24_PLUG", (18, -33.4, 263.5), (1, 0, 0), "24-pin plug on the board")
    A.anchor("CABLE_CPU_PLUG", (18, 165.3, 358.1), (1, 0, 0), "processor power plugs")
    A.anchor("CABLE_GPU_PLUG", (-57, 20, 192), (0, 0, -1), "graphics card plug, seated (P06-C06-S01)")
    A.anchor("CABLE_ENTRY", (40, -61, 220), (-1, 0, 0), "cable entry in the board tray, start of the supply path (P06-C06-S03)")
    A.root["mp_frame_note"] = "local frame of AST_002_PC_Tower (mm); replaces AST_002_cable_atx24, cable_combs, cable_eps and cable_gpu of the approved PC in shot files"
    bpy.context.scene["mp_preview_states"] = json.dumps({v: {"PREVIEW_floor": {"hide": True}} for v in ("gpu", "atx", "eps")})
    return 330, {"gpu": ((-190, -70, 262), (-40, 6, 197), 58, 11), "atx": ((-150, -190, 330), (6, -45, 264), 55, 13), "eps": ((-130, 60, 430), (12, 165, 370), 55, 13)}, \
        {"standard": "plug pitch 4.2 mm; graphics card plug 3.0 x 3.2 mm as the socket of HW-003", "estimates": ["route: that of the approved PC", "plugs, combs, sleeves"], "length_mm": {k: round(v, 1) for k, v in ln.items()}}
