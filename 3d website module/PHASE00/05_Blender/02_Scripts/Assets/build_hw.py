"""Builds one internal hardware asset as a standalone file, from hw_kit.py. The desk master is only read (sign shapes), never changed.

blender -b --factory-startup --python-exit-code 3 -P build_hw.py -- --asset HW-012 --out v001 [--glb-out]
Assets: HW-002 motherboard, HW-006 power supply, HW-009 heat sinks, HW-010 bare board, HW-011 circuit tracks, HW-012 capacitors,
HW-013 microchips, HW-014 processor socket, HW-015 internal cables.
Divided graphics card (hw_gpu.py): HW-003_parts.
Close-ups for LCG01 and LCG02 (hw_closeups.py): HW-004_closeup memory, HW-008_pump cooler pump, HW-015_in_pc cables at their places in the PC.
 Sizes mm. An existing .blend is never overwritten.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument("--asset", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
from hw_kit import *  # noqa: E402,F403  (after the empty file is loaded)
from hw_macro import *  # noqa: E402,F403

HOME = next(HW.glob(a.asset.split("_")[0] + "_*"))
OUT = HOME / "04_Blender" / f"{a.asset}_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")
S = bpy.context.scene
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
materials()
A = Asset(a.asset, HOME.name.split("_", 1)[1])
CPU = (-13.0, 62.5)                                   # socket centre on the board
HOLES = [(-113, -42.5), (116, 143.5), (116, -32.5), (52, 145.5), (-68, -46.5), (104, -67.5), (-113, -142.5), (116, -142.5)]
COOLER = [(CPU[0] + sx * 39.6, CPU[1] + sy * 39.6) for sx in (-1, 1) for sy in (-1, 1)]         # studs of the pump (HW-008)
BOARD = rrect(-122, -152.5, 122, 152.5, 3)
Z = (0, 0, 1)


# ------------------------------------------------------------------ board and tracks (used by HW-002, HW-010, HW-011)
def board_tracks():
    """Planned groups between the parts, then short groups in the free space. Returns (Tracks, {group: first and last line})."""
    t, groups = Tracks(-120.5, -151, 120.5, 151), {}
    for x, y in HOLES:
        t.block(x - 5.2, y - 5.2, x + 5.2, y + 5.2)

    def run(name, *paths):
        n0, ok = len(t.lines), 0
        for pts, n, w, gap in paths:
            ok += t.bundle(pts, n, w, gap)
        groups[name] = (n0, len(t.lines), ok, len(paths))

    mem = []
    for i in range(10):
        y, dy = 39.5 + i * 5.55, (i - 4.5) * 2.2
        mem.append(([(22, y), (27, y), (27 + abs(dy), y + dy), (41.5, y + dy)], 9, 0.13, 0.17))
    run("CPU_TO_MEMORY", *mem)
    run("CPU_TO_PCIE", *[([(-44 + i * 7.4, 26), (-44 + i * 7.4, 8), (-50 + i * 9.0, 8 - abs(-6 + i * 1.6) if abs(-6 + i * 1.6) > 0.05 else 7), (-50 + i * 9.0, -22)], 8, 0.16, 0.20) for i in range(7)])
    run("CPU_TO_CHIPSET", ([(24, 30), (30, 24), (30, -26), (40, -36), (40, -74)], 8, 0.16, 0.20), ([(28.5, 32), (35, 25.5), (35, -23), (45, -33), (45, -74)], 8, 0.16, 0.20))
    run("CHIPSET_TO_SLOTS", ([(24, -84), (4, -84), (0, -80), (-64, -80)], 10, 0.16, 0.20), ([(24, -92), (-30, -92), (-42, -104), (-62, -104)], 8, 0.16, 0.20), ([(24, -126), (-20, -126), (-26, -132), (-88, -132)], 8, 0.16, 0.20))
    run("CHIPSET_TO_EDGE", *[([(90, -84 - i * 11), (96, -84 - i * 11), (99, -87 - i * 11), (106, -87 - i * 11)], 7, 0.16, 0.20) for i in range(4)])
    run("POWER_IN", ([(110, 70), (100, 70), (94, 76), (82, 76)], 5, 0.7, 0.35), ([(110, 40), (82, 40)], 5, 0.7, 0.35), ([(-92, 138), (-92, 128)], 4, 0.7, 0.35))
    for x, y in COOLER:
        t.block(x - 3, y - 3, x + 3, y + 3)
    n0 = len(t.lines)
    t.fill(16000)
    groups["FILL"] = (n0, len(t.lines), 0, 0)
    return t, groups


def add_board():
    holes = [circle(x, y, 2.1, 32) for x, y in HOLES] + [circle(x, y, 1.9, 32) for x, y in COOLER]
    A.add("board", "HW_Core", plate(BOARD, -1.55, -0.05, holes))
    A.add("board", "HW_Mask", plate(BOARD, -0.06, 0.0, holes), plate(BOARD, -1.6, -1.54, holes))
    inner = rrect(-122.01, -152.51, 122.01, 152.51, 3)
    A.add("board", "HW_Copper", *[plate(inner, z, z + 0.035, holes) for z in (-0.45, -0.80, -1.15)])      # copper layers at the edge
    for x, y in HOLES:
        ring = circle(x, y, 4.6, 48)
        A.add("pads", "HW_Gold", plate(ring, 0.0, 0.05, [circle(x, y, 2.1, 32)]), plate(ring, -1.65, -1.6, [circle(x, y, 2.1, 32)]))
        A.add("pads", "HW_Gold", lathe([(2.1, -1.6), (2.1, 0.02)], 32, T(x, y)))
        A.add("pads", "HW_Tin", *[cyl(x + 3.4 * math.cos(k * TAU / 8), y + 3.4 * math.sin(k * TAU / 8), 0.38, 0.04, 0.09, 12, 0.04) for k in range(8)])


SILK = (("MINDPROS  M1", -16, 9.0, 4.2), ("DDR5", 80, -9, 3.0), ("A1  A2  B1  B2", 59, -17.5, 2.4), ("ATX_PWR1", 103, 52, 2.4), ("CPU_FAN1", 84, 141, 2.0), ("SYS_FAN1", 97, 141, 2.0),
        ("PCIE_1  x16", -76, -27, 2.2), ("PCIE_2  x16", -76, -70, 2.2), ("PCIE_3  x4", -72, -110, 2.2), ("JBAT1", -78, -62, 2.0), ("CPU_PWR1", -92, 138.8, 1.8), ("JAUD1", -88, -142, 1.8),
        ("JUSB1", -46, -142, 1.8), ("JUSB2", -20, -142, 1.8), ("JFP1", 98, -147, 1.8), ("REV 1.0", -100, -70, 2.0))


def add_silk():
    for body, x, y, s in SILK:
        A.add("silkscreen", "HW_Silk", text(body, s, x, y, 0.047, rot=90 if body == "ATX_PWR1" else 0, t=0.01))
    frame = lambda x0, y0, x1, y1: plate(rrect(x0, y0, x1, y1, 0.8), 0.047, 0.057, [rrect(x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, 0.6)])
    A.add("silkscreen", "HW_Silk", frame(-50.5, 24.0, 24.5, 101.0), frame(108.8, 25.0, 121.0, 79.0), frame(-60.5, -31.5, 41.5, -22.0), frame(-105.5, -67.0, -81.5, -43.0))


# ------------------------------------------------------------------ the assets
def lay(items, x, y, part, rot=0, z=0.0):
    A.at[part] = Vector((x, y, z))
    A.place(items, T(x, y, z) @ R(rot, "Z"), part)


def hw012():
    macro_materials()
    P = [(0, 0, 4.0, 8.0, ("270", "16V", "A612"), 0, "polymer_can_8mm", "C12"), (12.0, -0.6, 3.15, 5.8, ("100", "25V", "A609"), 0, "polymer_can_6mm", "C14"), (-13.0, 1.4, 5.0, 10.5, ("470", "16V", "A604"), 0, "polymer_can_10mm", "C10")]
    places = []
    for x, y, r, h, code, rot, part, ref in P:
        lay(can_m(r, h, code), x, y, part, rot)
        s = r + 0.28
        places.append((x, y, s + 1.25, s + 0.35, ref, [(k * (0.7 * r + 0.55), 0, 0.62 * r + 1.6, 0.62 * r + 0.4) for k in (-1, 1)]))
    small = [(-4.2, -10.6, tantal_m(), "tantalum_block", "C21", 7.3, 4.3), (5.6, -9.9, ceramic_m(3.2, 2.5, 2.0, 1), "ceramic_1210", "C22", 3.2, 2.5), (10.9, -9.6, ceramic_m(2.0, 1.25, 1.1, 2), "ceramic_0805", "C23", 2.0, 1.25),
             (14.6, -9.4, ceramic_m(1.0, 0.5, 0.5, 3), "ceramic_0402", "", 1.0, 0.5), (10.9, -12.9, ceramic_m(2.0, 1.25, 0.5, 4, True), "resistor_0805", "", 2.0, 1.25)]
    for x, y, items, part, ref, l, w in small:
        lay(items, x, y, part)
        e = 0.30 * l
        places.append((x, y, l / 2 + 0.75, w / 2 + 0.35, ref, [(k * (l / 2 - e / 2 + 0.25), 0, e + 0.5, w * 1.08) for k in (-1, 1)]))
    sample_board(A, -24.5, -17.5, 20.5, 11.6, places)
    A.anchor("CAP_MAIN", (0, 0, 8), (0, 0, -1), "top of the 8 mm can")
    return 36, {"hero": ((15, -40, 24), (-0.5, -3.2, 3.0), 62, 13), "top": ((0, -4, 74), (0, -4, 0), 60, 16), "macro": ((12.5, -24, 8), (6.6, -9.8, 0.9), 72, 20), "can": ((13, -25, 21), (0, -0.2, 5.0), 62, 16)}, \
        {"standard": "SMD sizes 1210, 0805, 0402 (3.2x2.5, 2.0x1.25, 1.0x0.5 mm); cans 6.3, 8 and 10 mm; tantalum 7.3x4.3 mm", "estimates": ["heights", "can groove", "base shape", "sample board", "print"]}


def hw013():
    macro_materials()
    P = [(-13, 6, chip_m(14, 14, (1, 1), 0.5, 1.5, ("MindPROS", "MP-1408 IO", "2612  A1"), 1.25, code=True), "qfp_controller", "U4", 8.2, 8.2), (14, 7, package(24, (10.4, 8.8)), "chipset", "U1", 12.4, 12.4),
         (-14, -13, bga_m(), "memory_bga", "U7", 7.3, 5.3), (0.6, -11.5, chip_m(5, 5, (1, 1), 0.5, 0.9, ("MP51", "612A"), 0.85), "power_controller", "U9", 3.8, 3.8),
         (10.2, -12, chip_m(3.9, 4.9, (1, 0), 1.27, 1.45, ("MP25Q", "BIOS"), 0.68), "bios_so8", "U12", 3.3, 2.8), (18.0, -12, chip_m(1.6, 2.9, (1, 0), 0.95, 1.1, ("M7",), 0.62), "regulator_sot", "Q3", 2.1, 1.8)]
    for x, y, items, part, *_ in P:
        lay(items, x, y, part)
    sample_board(A, -25.5, -21.5, 30.5, 22.8, [(x, y, w, h, ref, []) for x, y, _, _, ref, w, h in P] + [(25.5, -12.75, 2.5, 4.6, "", [])])
    small = ceramic_m(1.0, 0.5, 0.42, 6)
    spots = [T(24.0, -9 - k * 1.5, 0.03) for k in range(6)] + [T(27.0, -9 - k * 1.5, 0.03) for k in range(6)]
    for _, m, me in small:
        A.add("small_parts", m, repeat(me, spots))
    A.anchor("CHIP_MAIN", (14, 7, 2.15), (0, 0, -1), "bare die of the chipset")
    return 58, {"hero": ((18, -58, 44), (1.5, -0.5, 0), 58, 15), "top": ((2, 0, 122), (2, 0, 0), 58, 16), "legs": ((8, -15, 12), (-10.5, 1.5, 0.6), 62, 17), "die": ((28, -17, 17), (14, 6.6, 1.5), 58, 17), "memory": ((3, -37, 17), (-13, -13, 0.6), 62, 17)}, \
        {"standard": "leg pitches 0.5, 0.95 and 1.27 mm, ball pitch 0.8 mm; SO8 3.9x4.9 mm, QFP 14x14 mm", "estimates": ["chipset layout", "body heights", "print", "sample board"]}


def hw014():
    items, hinge = socket(True)
    A.place(items)
    A.at["load_plate"], A.at["lever"] = Vector(hinge["load_plate"]), Vector(hinge["lever"])
    A.anchor("CPU_SEAT", (0, 0, hinge["seat"]), (0, 0, -1), "underside of the processor, 40 x 40 mm (HW-001)")
    A.anchor("CPU_PLATE_HINGE", hinge["load_plate"], (1, 0, 0), "load plate turns about X: +112 deg closes it")
    A.anchor("CPU_LEVER_HINGE", hinge["lever"], (1, 0, 0), "lever turns about X: +100 deg closes it")
    return 95, {"hero": ((92, -120, 118), (0, 8, 14), 58, 13), "top": ((0, -4, 230), (0, -4, 0), 62, 16), "pins": ((13, -30, 16), (4, -9, 1.6), 75, 10), "side": ((150, -40, 50), (0, 8, 18), 62, 13)}, \
        {"standard": "contacts, keys and opening follow the processor of this project (HW-001 v004: 40 x 40 mm, 0.9 mm pitch)", "estimates": ["spring shape", "frame", "load plate", "lever", "screws"]}


def hw009():
    A.place(heatsinks())
    for n, at in (("HS_VRM_LEFT", (-97, 70, 18)), ("HS_VRM_TOP", (-16, 135, 18.5)), ("HS_CHIPSET", (57, -110, 9)), ("HS_PIPE", (-69, 112, 12))):
        A.anchor(n, at, (0, 0, -1), "surface middle")
    return 300, {"hero": ((150, -330, 330), (-12, 0, 5), 50, 16), "top": ((-14, 3, 760), (-14, 3, 0), 68, 16), "vrm": ((-12, 10, 105), (-72, 92, 10), 48, 13), "cover": ((105, -150, 62), (57, -100, 8), 50, 13)}, \
        {"standard": "none", "estimates": ["all sizes; outlines and heights are those of the approved PC board"]}


def hw010():
    add_board()
    t, g = board_tracks()
    A.place(t.items())
    add_silk()
    rnd, spots = random.Random(11), []
    for _ in range(2600):                                       # bare solder pads in pairs, for the parts of HW-002
        x, y = rnd.uniform(-116, 116), rnd.uniform(-146, 146)
        c = [int((v - o) / t.cell) for v, o in ((x - 1.2, -120.5), (x + 1.2, -120.5), (y - 1.2, -151), (y + 1.2, -151))]
        if not t.grid[c[2]:c[3] + 1, c[0]:c[1] + 1].any() and not (abs(x - CPU[0]) < 40 and abs(y - CPU[1]) < 40):       # clear of tracks and the socket field
            spots.append(T(x, y) @ R(rnd.choice((0, 90)), "Z"))
    A.add("pads", "HW_Tin", repeat(box(-0.95, -0.35, 0.04, -0.35, 0.35, 0.075, 0.02), spots), repeat(box(0.35, -0.35, 0.04, 0.95, 0.35, 0.075, 0.02), spots))
    grid = [T(CPU[0] + x, CPU[1] + y) for x, y in cpu_pads()]
    A.add("pads", "HW_Gold", repeat(cyl(0, 0, 0.27, 0.04, 0.075, 12), grid))
    A.anchor("PCB_CPU", (*CPU, 0), (0, 0, -1), "socket centre")
    A.anchor("PCB_CHIPSET", (57, -110, 0), (0, 0, -1), "chipset centre")
    return 305, {"hero": ((160, -330, 330), (0, 0, 0), 48, 16), "top": ((0, 0, 800), (0, 0, 0), 68, 16), "macro": ((44, 6, 24), (26, 40, 0), 60, 13), "edge": ((150, -190, 26), (104, -140, -0.5), 60, 13)}, \
        {"standard": "ATX board 305 x 244 mm, 1.6 mm thick", "estimates": ["hole places (as in the approved PC)", "track plan", "pads"], "track_groups": {k: v[2:] for k, v in g.items()}, "tracks": len(t.lines), "vias": len(t.vias)}


def hw011():
    t, g = board_tracks()
    for name, (n0, n1, _ok, _n) in g.items():
        for w in sorted({w for w, _ in t.lines[n0:n1]}):
            A.add("tracks_" + name.lower(), "HW_Copper", ribbons([q for ww, q in t.lines[n0:n1] if ww == w], w, 0.0, 0.07))
    ring = lathe([(0.14, 0.005), (0.15, 0.085), (0.27, 0.085), (0.29, 0)], 14)
    A.add("vias", "HW_Copper", repeat(ring, [T(x, y) for x, y in t.vias]))
    ends = {}
    for name, (n0, n1, _ok, _n) in g.items():
        if name != "FILL" and n1 > n0:
            p, q = max((l for _, l in t.lines[n0:n1]), key=len)[0], max((l for _, l in t.lines[n0:n1]), key=len)[-1]
            ends[name] = [[round(p.x, 2), round(p.y, 2)], [round(q.x, 2), round(q.y, 2)]]
            A.anchor("SIG_" + name + "_START", (p.x, p.y, 0.07), (0, 0, -1), "first point of a signal path")
            A.anchor("SIG_" + name + "_END", (q.x, q.y, 0.07), (0, 0, -1), "last point of a signal path")
    me = moved(plate(BOARD, -0.4, -0.002), MM)                      # preview only: dark board under the copper
    me.materials.append(M["HW_Mask"])
    A.preview = me
    return 305, {"hero": ((120, -300, 240), (0, 10, 0), 50, 16), "top": ((0, 0, 800), (0, 0, 0), 68, 16), "macro": ((44, 12, 20), (30, 44, 0), 60, 13), "vias": ((52, 30, 9), (39, 48, 0), 60, 13)}, \
        {"standard": "none", "estimates": ["track widths 0.13 to 0.7 mm", "track plan (same as HW-010 and HW-002)", "copper thickness enlarged to 0.07 mm so that it reads on camera"], "signal_paths": ends,
         "tracks": len(t.lines), "vias": len(t.vias)}


def hw015():
    def cable(part, centre, cols, rows, pitch, r, combs, sense=False):
        P = [Vector(p) for p in centre]
        h = lambda k: r + (2.9 if sense else 0.7) + k * pitch                # the sense row hangs under its plug
        d0 = (P[0] - P[1]).normalized()
        lines = {}
        for c in range(cols):
            o = offset_line(P, (c - (cols - 1) / 2) * pitch)
            for k in range(rows):
                lines[c, k] = [(p.x, p.y, h(k)) for p in o]
                A.add(part, "HW_Braid", sleeve(lines[c, k], r))
        # plug at the start: wells on the front face, latch on top
        w, th = cols * pitch + 1.2, rows * pitch + 1.2
        face = T(P[0].x, P[0].y, h((rows - 1) / 2)) @ Matrix(((-d0.y, 0, d0.x, 0), (d0.x, 0, d0.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # x across, y up, z out of the front
        wells = [(((c - (cols - 1) / 2) * pitch), ((k - (rows - 1) / 2) * pitch)) for c in range(cols) for k in range(rows)]
        q = pitch * 0.33
        body = [(f"{part}_plug", "HW_Plastic", plate(rrect(-w / 2, -th / 2, w / 2, th / 2, 0.6), 4.0, 14.0, [rrect(x - q, y - q, x + q, y + q, 0.3, 2) for x, y in wells], bevel=0.2)),
                (f"{part}_plug", "HW_Plastic", box(-w / 2, -th / 2, -3.0, w / 2, th / 2, 4.2, 0.4)),
                (f"{part}_plug", "HW_Gold", repeat(box(-q * 0.72, -q * 0.72, 4.1, q * 0.72, q * 0.72, 12.0, 0.15), [T(x, y) for x, y in wells])),
                (f"{part}_plug", "HW_Hole", repeat(box(-q * 0.40, -q * 0.40, 11.95, q * 0.40, q * 0.40, 12.04), [T(x, y) for x, y in wells]))]
        body += [(f"{part}_plug", "HW_Plastic", box(-2.6, th / 2 + 0.9, -2.0, 2.6, th / 2 + 1.9, 12.5, 0.3)), (f"{part}_plug", "HW_Plastic", box(-2.6, th / 2 - 0.3, 3.0, 2.6, th / 2 + 1.2, 5.6, 0.3)),
                 (f"{part}_plug", "HW_Plastic", box(-2.6, th / 2 + 0.2, 11.0, 2.6, th / 2 + 1.9, 13.4, 0.3))]
        if sense:
            body += [(f"{part}_plug", "HW_Plastic", plate(rrect(-w / 2 + 2, -th / 2 - 2.0, w / 2 - 2, -th / 2 + 0.2, 0.3), 2.0, 13.0, [rrect(x - 0.5, -th / 2 - 1.4, x + 0.5, -th / 2 - 0.5, 0.1, 2) for x in (-3, -1, 1, 3)], bevel=0.1))]
        A.place(body, face)
        for i in combs:                                      # comb across the cable at a path point
            p, d = P[i], (P[i + 1] - P[i - 1]).normalized()
            m = T(p.x, p.y, 0) @ Matrix(((-d.y, d.x, 0, 0), (d.x, d.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
            ww, low, top = cols * pitch + 1.6, 0.08, h(rows - 1) + r + 0.75
            bars = [box(-ww / 2, -1.6, low, ww / 2, 1.6, low + 0.55, 0.2), box(-ww / 2, -1.6, top - 0.75, ww / 2, 1.6, top, 0.25)]
            bars += [box((c - cols / 2) * pitch - 0.4, -1.6, low, (c - cols / 2) * pitch + 0.4, 1.6, top, 0.15) for c in range(cols + 1)]
            A.add(f"{part}_combs", "HW_Plastic_Grey", *[moved(me, m) for me in bars])
    cable("cable_24pin", [(-62, -30), (-40, -27), (-8, -14), (22, 8), (58, 22), (100, 24)], 12, 2, 4.2, 1.80, (1, 3))
    cable("cable_cpu_8pin", [(-66, 26), (-46, 28), (-18, 38), (10, 54), (44, 66), (100, 68)], 4, 2, 4.2, 1.80, (1, 3))
    cable("cable_gpu_16pin", [(-6, -56), (14, -50), (40, -34), (62, -22), (84, -14), (110, -12)], 6, 2, 3.0, 1.30, (1, 3), sense=True)
    A.anchor("CABLE_ATX24_PLUG", (-62, -30, 5), (1, 0, 0), "24-pin plug")
    A.anchor("CABLE_CPU_PLUG", (-66, 26, 5), (1, 0, 0), "8-pin processor plug")
    A.anchor("CABLE_GPU_PLUG", (-6, -56, 4), (1, 0, 0), "16-pin graphics card plug")
    return 190, {"hero": ((-185, -95, 135), (4, 2, 0), 46, 16), "top": ((14, 5, 420), (14, 5, 0), 58, 16), "plug": ((-122, -74, 38), (-56, -28, 5), 62, 13), "weave": ((26, -40, 40), (14, 2, 5), 60, 10)}, \
        {"standard": "power plugs at 4.2 mm pitch (24 and 8 pins), 16-pin plug at 3.0 mm pitch", "estimates": ["plug bodies", "sleeve thickness", "length (short display pieces)", "combs"]}


def hw006():
    W2, D2, H = 75.0, 70.0, 86.0
    P = "HW_Powder"
    # shell: top with the fan opening, front with openings for the sockets, back with the honeycomb
    A.add("case", P, plate(rrect(-W2, -D2, W2, D2, 1.2), H - 1.2, H, [circle(0, 0, 66.0, 128)], bevel=0.35, res=2))
    A.add("case", P, box(-W2, -D2, 0, W2, D2, 1.2, 0.35), box(-W2, -D2 + 0.05, 0.6, -W2 + 1.2, D2 - 0.05, H - 0.6, 0.3), box(W2 - 1.2, -D2 + 0.05, 0.6, W2, D2 - 0.05, H - 0.6, 0.3))
    A.add("case", "HW_Hole", box(-W2 + 3, -D2 + 13, 2, W2 - 3, D2 - 9, 50))
    front, back = T(0, -D2, 0) @ R(90, "X"), T(0, D2, 0) @ R(90, "X") @ R(180, "Y")
    # modular panel: (x, z, columns, rows, pins pitch, label)
    socks = [(-34.0, 62.0, 12, 2, "MAIN 24-PIN"), (12.0, 62.0, 4, 2, "CPU 1"), (34.0, 62.0, 4, 2, "CPU 2"), (56.0, 62.0, 4, 2, "PCIe 1"), (-55.0, 34.0, 4, 2, "PCIe 2"), (-32.0, 34.0, 4, 2, "PCIe 3"),
             (-5.0, 34.0, 6, 2, "12V-2x6"), (26.0, 34.0, 6, 1, "SATA 1"), (57.0, 34.0, 6, 1, "SATA 2")]
    holes = []
    for x, z, c, r, _n in socks:
        holes.append(rrect(x - c * 2.1 - 0.9, z - r * 2.1 - 0.9, x + c * 2.1 + 0.9, z + r * 2.1 + 2.5, 0.5))
    A.add("panel", P, plate(rrect(-W2, 0, W2, H, 1.0), -1.2, 0.0, holes, bevel=0.3, m=front))
    for x, z, c, r, label in socks:
        A.place(latch_plug(r, c, name="modular_sockets"), front @ T(x, z, -9.0))
        w, h0, h1 = c * 2.1 + 2.6, z - r * 2.1 - 2.6, z + r * 2.1 + 4.2
        A.add("panel_print", "HW_IC_Print", plate(rrect(x - w, h0, x + w, h1, 1.5), 0.0, 0.02, [rrect(x - w + 0.35, h0 + 0.35, x + w - 0.35, h1 - 0.35, 1.2)], m=front))
        A.add("panel_print", "HW_White", text(label, 2.6, x, h0 - 2.6, 0.0, m=front, t=0.02))
    A.add("panel_print", "HW_White", text("MindPROS", 6.0, -47, 11.5, 0.0, m=front, t=0.02))
    A.add("panel_print", "HW_IC_Print", text("MODULAR POWER  1000 W", 3.0, 30, 11.5, 0.0, m=front, t=0.02, font="segoeui.ttf"))
    # back: honeycomb air outlet, mains socket, rocker switch
    pitch, hexes = 6.6, []
    for j in range(-8, 9):
        for i in range(-14, 15):
            x, z = (i + (0.5 if j % 2 else 0)) * pitch, H / 2 + j * pitch * 0.866
            if abs(x) < W2 - 7 and 7 < z < H - 7 and not (x < -20 and 13 < z < 73 and x > -W2):
                hexes.append(circle(x, z, 3.35, 6, math.pi / 6))
    inlet, sw = rrect(-60.5, 28, -32.5, 48, 3), rrect(-58, 54, -35, 67, 0.8)
    A.add("back", P, plate(rrect(-W2, 0, W2, H, 1.0), -1.2, 0.0, [*hexes, inlet, sw], bevel=0.12, m=back))
    A.add("back", "HW_Plastic", plate(rrect(-64, 25, -29, 51, 4), 0.0, 1.8, [rrect(-58.5, 30.5, -34.5, 46, 3)], bevel=0.4, m=back), moved(box(-60, 28.5, -16, -33, 47.5, -14, 0.2), back))
    A.add("back", "HW_Plastic", plate(rrect(-60.2, 28.3, -32.8, 47.7, 3), -15, 0.1, [rrect(-58.5, 30.5, -34.5, 46, 3)], m=back))
    A.add("back", "HW_Tin", *[moved(box(x - 0.9, z - 2, -14.2, x + 0.9, z + 2, -2.0, 0.4), back) for x, z in ((-53, 36), (-40, 36), (-46.5, 41.5))])
    A.add("back", "HW_Plastic", plate(rrect(-59.5, 52.8, -33.5, 68.2, 1.2), 0.0, 1.0, [rrect(-57.3, 54.8, -35.7, 66.2, 0.6)], bevel=0.3, m=back))
    A.add("back", "HW_Hole", moved(box(-57.6, 54.5, -7, -35.4, 66.5, -5), back))
    A.add("switch", "HW_Plastic", moved(box(-10.4, -5.5, -5, 10.4, 5.5, 2.2, 0.8), back @ T(-46.5, 60.5, -0.4) @ R(9, "Y")))
    A.add("switch", "HW_White", *[moved(me, back @ T(-46.5, 60.5, -0.4) @ R(9, "Y")) for me in (box(-6.4, -2.2, 2.19, -5.8, 2.2, 2.22), plate(circle(6.0, 0, 2.1, 32), 2.19, 2.22, [circle(6.0, 0, 1.55, 32)]))])
    for x, z in ((-68, 6.0), (68, 6.0), (-68, 80), (68, 80)):
        A.place(screw(3.4, 1.6, "HW_Steel_Dark"), back @ T(x, z, 0), "screws")
    # fan and wire grille
    A.add("grille", "HW_Steel_Dark", *[tube([(r * math.cos(k * TAU / 96), r * math.sin(k * TAU / 96), H + 1.5) for k in range(97)], 0.85, 4, 1, bezier=False) for r in range(9, 67, 6)])
    A.add("grille", "HW_Steel_Dark", *[tube([(8 * math.cos(t), 8 * math.sin(t), H + 0.1), (69 * math.cos(t), 69 * math.sin(t), H + 0.1)], 1.0, 4, 1, bezier=False) for t in (math.pi / 4 + k * math.pi / 2 for k in range(4))])
    A.add("grille", "HW_Label", cyl(0, 0, 9.5, H + 1.6, H + 2.6, 64, 0.4))
    A.add("grille", "HW_White", text("MP", 6.0, 0, 0.3, H + 2.6, t=0.02))
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        A.place(screw(3.6, 1.8, "HW_Steel_Dark"), T(70.5 * math.cos(t), 70.5 * math.sin(t), H), "screws") if 70.5 * math.cos(t) < W2 else None
    A.add("fan_frame", "HW_Plastic", lathe([(66.5, H - 26), (66.5, H - 1.3), (68.5, H - 1.3), (68.5, H - 26), (66.5, H - 26)], 128), cyl(0, 0, 22, H - 27, H - 24, 96), *[moved(box(-2, 20, H - 27, 2, 67, H - 24, 0.4), R(45 + 90 * k, "Z")) for k in range(4)])
    src = max((HW / "HW-007_Cooling_Fans/04_Blender").glob("HW-007_v*.blend"))
    with bpy.data.libraries.load(str(src), link=False) as (s, d):
        d.objects = ["HW-007__rotor"]
    rotor = d.objects[0]                                       # the project's own fan blades, enlarged to 135 mm
    k = 64.8 / 57.05
    rotor.data.transform(Matrix.Diagonal((k, k, 1.0, 1)))
    rotor.name, rotor.parent, rotor.location = "HW-006__rotor", None, (0, 0, (H - 14.0) / 1000)
    A.col.objects.link(rotor)
    rotor.parent = A.root
    # side label
    for s in (-1, 1):
        side = T(s * W2, 0, H / 2) @ R(90 * s, "Z") @ R(90, "X")
        A.add("side_label", "HW_Label", plate(rrect(-52, -26, 52, 26, 3), 0.0, 0.10, m=side))
        A.add("side_label", "HW_White", text("MindPROS", 15.0, -6, 7.0, 0.10, m=side, t=0.02), text("1000 W   FULLY MODULAR", 5.0, -7.5, -8.0, 0.10, m=side, t=0.02, font="segoeui.ttf"))
        A.add("side_label", "HW_Slash", *[moved(me, side) for me in slashes(28, -23, 50, 23, 26, 0.10, random.Random(5))])
    A.anchor("PSU_FAN", (0, 0, H + 3), (0, 0, -1), "fan centre")
    A.anchor("PSU_PANEL", (0, -D2, 48), (0, 1, 0), "modular panel")
    A.anchor("PSU_MAINS", (46.5, D2, 38), (0, -1, 0), "mains socket")
    return 165, {"hero": ((150, -245, 215), (0, -4, 40), 50, 16), "back": ((-150, 260, 150), (0, 5, 42), 52, 16), "panel": ((10, -260, 70), (0, -70, 44), 60, 16), "fan": ((40, -90, 190), (0, 0, 80), 50, 13)}, \
        {"standard": "ATX power supply 150 x 86 mm, here 140 mm deep", "estimates": ["socket layout", "fan grille", "honeycomb", "labels; 1000 W is a placeholder"]}


def hw002():
    """v003: capacitors and chips are the approved close-up versions (HW-012, HW-013 v002, hw_macro.py) at the places of v002."""
    macro_materials()
    add_board()
    t, _g = board_tracks()
    A.place(t.items())
    add_silk()
    A.place(heatsinks())
    items, hinge = socket(False)
    A.place(items, T(*CPU))
    A.at["load_plate"], A.at["lever"] = (Vector((CPU[0] + hinge[k][0], CPU[1] + hinge[k][1], hinge[k][2])) for k in ("load_plate", "lever"))
    used = [(-122, -1, -57, 150), (-65, 119, 27, 152), (-50, 25, 25, 101), (42, -14, 76, 133), (108, 24, 122, 80), (-84, 118, -64, 152)]
    used += [(x0 - 1, y0 - 1, x1 + 1, y1 + 1) for x0, y0, x1, y1 in COVERS.values()] + [(x - 5.5, y - 5.5, x + 5.5, y + 5.5) for x, y in HOLES] + [(x - 4, y - 4, x + 4, y + 4) for x, y in COOLER]

    def put(items_, x, y, w, h, rot=0, part=None):
        A.place(items_, T(x, y) @ R(rot, "Z"), part)
        used.append((x - w / 2 - 0.6, y - h / 2 - 0.6, x + w / 2 + 0.6, y + h / 2 + 0.6))

    A.place(dimm_slots([T(x, 59.0) @ R(90, "Z") for x in (46.0, 54.5, 63.0, 71.5)]))
    # expansion slots
    put(pcie(89.0), -15, -26.8, 110, 8.5)
    put(pcie(89.0), -22, -70.0, 110, 8.5)
    put(pcie(39.0, False), -40, -110.0, 60, 8.5)
    # power plugs, turned so that the latch side faces the edge or the free side
    put(latch_plug(2, 12, name="power_24pin"), 115.4, 52, 11, 54, 90)
    for x in (-92.6, -74.0):
        put(latch_plug(2, 4, name="power_cpu"), x, 146.6, 19, 11, 180)
    # chokes, power stages and capacitors round the socket
    for k in range(9):
        put(choke(6.4, 8.0, 5.0), -60.7, 20.5 + k * 9.8, 7.6, 8.4)
        put(choke(6.2, 7.8, 5.0), -55 + k * 9.2, 113.9, 8.2, 7.4, 90)
        if k:                                            # the first place is taken by a stud of the cooler
            put(chip_m(5.0, 6.0, (0, 1), 1.0, 1.0, ("MP86",), 0.8, "power_stages"), -55 + k * 9.2, 105.6, 6, 8)
    for k in range(8):
        put(can_m(3.15, 7.5), 32.5, 29.5 + k * 9.5, 7.6, 7.6, 90, "capacitors")
        put(can_m(3.15, 7.5), -46 + k * 9.2, 14.8, 7.6, 7.6, 0, "capacitors")
    # battery
    A.place([("battery", "HW_Plastic", plate(circle(0, 0, 11.6, 64), 0, 5.0, [circle(0, 0, 10.3, 64)], bevel=0.4)), ("battery", "HW_Plastic", cyl(0, 0, 10.4, 0, 0.9, 64)),
             ("battery", "HW_Steel", lathe([(0, 1.0), (9.6, 1.0), (10.0, 1.5), (10.0, 3.3), (9.7, 3.9), (9.0, 4.15), (0, 4.15)], 72)), ("battery", "HW_IC", text("CR2032", 2.6, 0, 1.6, 4.15, t=0.012)), ("battery", "HW_IC", text("3V  +", 2.4, 0, -2.0, 4.15, t=0.012)),
             ("battery", "HW_Gold", box(6.4, -2.0, 4.1, 12.4, 2.0, 4.7, 0.2)), ("battery", "HW_Gold", box(11.7, -2.0, 0.1, 12.4, 2.0, 4.6, 0.2))], T(-93.5, -55))
    used.append((-107, -68, -80, -42))
    # rear connectors: metal shells showing past the armour
    for y, h, kind in ((4, 13, "lan"), (22, 15, "usb"), (39, 15, "usb"), (56, 7, "c"), (70, 15, "usb"), (87, 13, "hdmi"), (104, 13, "dp"), (125, 9, "audio")):
        w = {"lan": 16, "usb": 14.5, "c": 9.5, "hdmi": 15.5, "dp": 16.5, "audio": 24}[kind]
        A.add("rear_ports", "HW_Steel" if kind != "audio" else "HW_Plastic", box(-126.5, y - w / 2, 0.2, -120.6, y + w / 2, h + 1.5, 0.35))
        for z in ((h * 0.27 + 0.9, h * 0.73 + 0.9) if kind == "usb" else (h / 2 + 0.9,)):
            if kind == "audio":
                A.add("rear_ports", "HW_Gold", *[moved(lathe([(1.8, 0), (2.8, 0), (2.8, 0.4), (1.8, 0.4), (1.8, 0)], 32), T(-126.5, y + d, z) @ R(-90, "Y")) for d in (-7.5, 0, 7.5)])
                A.add("rear_ports", "HW_Hole", *[moved(cyl(0, 0, 1.8, 0, 0.06, 32), T(-126.5, y + d, z) @ R(-90, "Y")) for d in (-7.5, 0, 7.5)])
            else:
                hh = {"usb": 2.6, "c": 1.4, "lan": 5.0, "hdmi": 2.4, "dp": 2.4}[kind]
                A.add("rear_ports", "HW_Hole", box(-126.56, y - w / 2 + 0.9, z - hh, -126.4, y + w / 2 - 0.9, z + hh, 0.02))
                if kind in ("usb", "c"):
                    A.add("rear_ports", "HW_Slash" if kind == "usb" else "HW_Plastic_Grey", box(-126.62, y - w / 2 + 1.6, z - 0.1, -126.5, y + w / 2 - 1.6, z + (1.2 if kind == "usb" else 0.4), 0.02))
    # pin headers and edge connectors
    for args, x, y, rot in (((4,), 84, 146.8, 0), ((4,), 97, 146.8, 0), ((4,), 114.5, 118, 90), ((4,), 114.5, 105, 90), ((5, 2), -94, -147.2, 0), ((4,), -72, -147.6, 0), ((5, 2), -50, -147.2, 0), ((5, 2), -28, -147.2, 0),
                            ((4,), 4, -147.6, 0), ((5, 2), 84, -147.2, 0), ((3,), 114.5, 12, 90)):
        c, r = args[0], args[1] if len(args) > 1 else 1
        put(pin_header(*args), x, y, (c if not rot else r) * 2.54, (r if not rot else c) * 2.54, rot, "pin_headers")
    put(pin_header(10, 2, 2.0, shroud=True), 113.0, 92.0 - 3, 9, 26, 90, "pin_headers")
    A.add("edge_ports", "HW_Steel", box(107, -13, 0.1, 121.5, -3, 6.0, 0.4))
    A.add("edge_ports", "HW_Hole", box(121.4, -11.8, 2.0, 121.6, -4.2, 4.2))
    used.append((106, -14, 122, -2))
    for y in (-88, -108, -128):
        A.add("edge_ports", "HW_Plastic", box(105, y - 7.5, 0.1, 121.8, y + 7.5, 9.0, 0.5))
        for z in (2.8, 6.6):
            A.add("edge_ports", "HW_Hole", box(121.7, y - 6.2, z - 1.0, 121.86, y + 6.2, z + 1.0))
        used.append((104, y - 8.5, 122, y + 8.5))
    # sound corner, clock and controller chips, chipset under its cover
    put(chip_m(9, 9, (1, 1), 0.5, 1.2, ("MP-AUDIO",), 1.1, "chips"), -98, -96, 12, 12)
    for k in range(5):
        put(can_m(2.6, 6.0, ("100", "16V", "MP")), -110 + k * 8.0, -118 - (k % 2) * 7.5, 6.4, 6.4, 0, "capacitors")
    put(chip_m(10, 10, (1, 1), 0.5, 1.2, ("MindPROS", "MP-1008"), 1.0, "chips"), 96, 58, 13, 13)
    put(chip_m(7, 7, (1, 1), 0.5, 1.0, ("MP-CLK",), 0.9, "chips"), 96, 12, 10, 10)
    put(chip_m(3.9, 4.9, (1, 0), 1.27, 1.45, ("MP25Q",), 0.72, "chips"), 97, 36, 8, 6)
    A.place(package(24, (10.4, 8.8)), T(57, -110), "chips")
    # many small parts in the free space
    rnd = random.Random(7)
    free = lambda x, y, w, h: abs(x) + w < 120 and abs(y) + h < 150 and all(x + w < u[0] or x - w > u[2] or y + h < u[1] or y - h > u[3] for u in used)
    n = 0
    for _ in range(4000):
        if n >= 22:
            break
        w, h = rnd.choice(((5, 5), (4, 4), (3.9, 4.9), (6, 6)))
        x, y = rnd.uniform(-118, 118), rnd.uniform(-148, 148)
        if free(x, y, w / 2 + 2, h / 2 + 2):
            put(chip_m(w, h, (1, 1) if w != 3.9 else (1, 0), 0.5 if w != 3.9 else 1.27, 1.0, (f"MP{rnd.randint(20, 98)}",), 0.8, "chips"), x, y, w + 2.4, h + 2.4)
            n += 1
    small = {"ceramic_0402": ceramic(1.0, 0.5, 0.45), "resistor_0402": ceramic(1.0, 0.5, 0.32, "HW_Resistor"), "ceramic_0805": ceramic_m(2.0, 1.25, 1.0, 2)}
    spots = {k: [] for k in small}
    n = 0
    for _ in range(30000):
        if n >= 620:
            break
        x, y, k, side = rnd.uniform(-118, 118), rnd.uniform(-148, 148), rnd.choice((1, 2, 4, 4)), rnd.random() < 0.5
        kind = rnd.choice(("ceramic_0402", "ceramic_0402", "resistor_0402", "resistor_0402", "ceramic_0805"))
        step, length = (1.05, 1.6) if "0402" in kind else (1.9, 2.8)
        w, h = (k * step / 2, length / 2) if side else (length / 2, k * step / 2)
        if free(x, y, w, h):
            for j in range(k):
                o = (j - (k - 1) / 2) * step
                spots[kind].append(T(x + (o if side else 0), y + (0 if side else o), 0.03) @ R(90 if side else 0, "Z"))
            used.append((x - w - 0.35, y - h - 0.35, x + w + 0.35, y + h + 0.35))
            n += 1
    for k, items_ in small.items():
        for _, m, me in items_:
            A.add("small_parts", m, repeat(me, spots[k]))
    for name, at, fwd in (("MB_CPU", (*CPU, 5), (0, 0, -1)), ("MB_CPU_SEAT", (*CPU, 2.6), (0, 0, -1)), ("MB_RAM_A2", (54.5, 59, 0), (0, 0, -1)), ("MB_RAM_B2", (71.5, 59, 0), (0, 0, -1)), ("MB_MEMORY", (58.7, 59, 11), (0, 0, -1)), ("MB_PCIE_1", (-15, -26.8, 11), (0, 0, -1)), ("MB_CHIPSET", (57, -110, 9), (0, 0, -1)),
                          ("MB_ATX24", (115.4, 52, 11), (0, 0, -1)), ("MB_CPU_POWER", (-83, 146.6, 11), (0, 0, -1)), ("MB_REAR_PORTS", (-126.5, 62, 8), (1, 0, 0))):
        A.anchor(name, at, fwd, "centre of the part")
    return 305, {"hero": ((175, -350, 330), (0, -4, 4), 47, 18), "top": ((0, 0, 800), (0, 0, 0), 68, 18), "socket": ((78, -42, 118), (-18, 72, 6), 46, 13), "macro": ((108, -14, 36), (92, 36, 1.5), 50, 11), "rear": ((-260, 20, 110), (-90, 50, 6), 50, 14)}, \
        {"standard": "ATX board 305 x 244 mm; slot lengths 89 and 39 mm; plug pitch 4.2 mm; pin pitch 2.54 mm", "estimates": ["layout and heatsinks (as in the approved PC)", "chips", "ports", "small parts"], "small_groups": n}


A.preview = None
from hw_closeups import cables, pump, ram  # noqa: E402
from hw_gpu import card  # noqa: E402
size, views, dims = {"HW-003_parts": lambda: card(A), "HW-004_closeup": lambda: ram(A), "HW-008_pump": lambda: pump(A), "HW-015_in_pc": lambda: cables(A), "HW-012": hw012, "HW-013": hw013, "HW-014": hw014, "HW-009": hw009, "HW-010": hw010, "HW-011": hw011, "HW-015": hw015, "HW-006": hw006, "HW-002": hw002}[a.asset]()
A.write()
low = min((o.matrix_world @ v.co).z for o in A.col.objects if o.type == "MESH" for v in o.data.vertices) * 1000 if a.asset not in ("HW-003_parts", "HW-006", "HW-008_pump", "HW-015_in_pc") else 0.0
bpy.context.view_layer.update()
corners = [o.matrix_world @ Vector(c) for o in A.col.objects if o.type == "MESH" for c in o.bound_box]
studio(size, views, floor=min(low, 0.0) - 0.01, fit=corners, extra={"HW-003_parts": [("TOP", (90, -60, 420), 420, 260, 2.4, (1, 0.98, 0.96)), ("LOW", (-120, -200, -330), 320, 260, 3.4, (0.95, 0.97, 1)), ("LOW2", (-200, 260, -390), 340, 300, 0.40, (1, 0.97, 0.94)), ("SKY", (40, 380, 160), 420, 120, 2.6, (0.9, 0.95, 1))], "HW-011": [("SHEEN", (-130, 320, 270), 330, 200, 0.40, (1, 0.95, 0.90))], "HW-008_pump": [("UNDER", (-70, 140, -150), 260, 200, 0.16, (1, 0.96, 0.92))]}.get(a.asset, ()))
if A.preview:
    D.collections["PREVIEW_ONLY"].objects.link(O.new("PREVIEW_board", A.preview))

# ------------------------------------------------------------------ report
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in A.col.objects if o.type == "MESH" for v in o.data.vertices]
lo, hi = ([round(f(p[i] for p in pts) * 1000, 2) for i in range(3)] for f in (min, max))
names = [o for o in A.col.objects if o.type == "MESH"]
trees = {}
for o in names:
    me = o.data
    trees[o.name] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
touch = {f"{p.name.split('__')[1]} / {q.name.split('__')[1]}": len(n) for i, p in enumerate(names) for q in names[i + 1:] if (n := trees[p.name].overlap(trees[q.name]))}
rep = {"touching_parts": touch, "asset": a.asset, "version": a.out, "size_mm": [round(q - p, 2) for p, q in zip(lo, hi)], "min": lo, "max": hi, "parts": sorted(o.name for o in A.col.objects if o.type == "MESH"),
       "empty_parts": [o.name for o in A.col.objects if o.type == "MESH" and not len(o.data.polygons)], "triangles": sum(len(p.vertices) - 2 for o in A.col.objects if o.type == "MESH" for p in o.data.polygons),
       "anchors": A.anchors, "dimensions": dims}
bpy.ops.outliner.orphans_purge(do_recursive=True)
rep["materials"] = sorted(m.name for m in M if "Preview" not in m.name)
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
if a.glb_out:
    (HOME / "11_Exports/GLB").mkdir(parents=True, exist_ok=True)
    for o in O:
        o.select_set(o.name in A.col.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/{a.asset}_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build{a.asset[6:]}_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "materials", "parts")}))
