"""LCG05: machined parts for the films that replace the drawn graphics (P04-C03 and P04-C05).
python make_parts.py   -> Sculta/LCG05_parts_v001.sculta and .glb
Every part stands on z = 0 at its own origin (mm, front = -y); film05b.py places and moves them. Name = item__piece."""
import math
import subprocess
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "Sculta"
EXE = r"F:\3d-stack\sculta\target\release\sculta.exe"
f = lambda pts: "[" + ",".join(f"({x:.3f},{y:.3f})" for x, y in pts) + "]"


def gear(r0, r1, n):
    pts = []
    for i in range(n):
        for a, r in ((-.30, r0), (-.17, r1), (.17, r1), (.30, r0)):
            t = (i + a) / n * 2 * math.pi
            pts.append((math.cos(t) * r, math.sin(t) * r))
    return f(pts)


def check(s, w):
    """A check mark as an outline, s: size, w: stroke width."""
    a, b, c = (-.62 * s, .02 * s), (-.18 * s, -.42 * s), (.68 * s, .52 * s)
    k = w / math.sqrt(2)
    return f([(a[0], a[1] - 0), (a[0] + k, a[1] + k), (b[0], b[1] + 2 * k), (c[0] - k, c[1] + k), (c[0], c[1]), (b[0], b[1])])


bubble = f([(-15, -7), (-7, -7), (-7, -14), (1, -7), (15, -7), (15, 11), (-15, 11)])
arrow = f([(-10, -2), (2, -2), (2, -7), (11, 0), (2, 7), (2, 2), (-10, 2)])
flute = 14
SRC = f'''units("mm")
# LCG05 parts for the category and AI capability films, v001. Written by make_parts.py.
def plate(w, d, h, r) = box(w, d, h) | bevel(vertical, r, segs=6) | bevel(top_rim, 1.6, segs=2) | align_z0(0)
def scr4(x, y, z, r) = [cyl(r, 1.6, segs=20) | cut(box(r * 1.3, r * 0.3, 2), at=(0, 0, 1)) | align_z0(z) | move((i % 2 * 2 - 1) * x, (i // 2 * 2 - 1) * y, 0) for i in range(4)]

# --- a node: turned puck with glass top and light ring
puck__body = cyl(20, 9, segs=72) | bevel(all, 1.4, segs=2) | align_z0(1) | cut(cyl(15.6, 6, segs=64), at=(0, 0, 9)) | mat("ALU")
puck__knurl = [box(1.6, 1.1, 5) | align_z0(3) | move(20.1, 0, 0) | rot(0, 0, 10 * i) for i in range(36)] | mat("DARK")
puck__foot = cyl(17, 1.4, segs=48) | align_z0(0) | mat("RUBBER")
puck__glass = cyl(15.2, 2.2, segs=64) | align_z0(6.4) | mat("GLASS")
puck__ring = cyl(11, 0.7, segs=64) | cut(cyl(9.4, 4, segs=64), at=(0, 0, 0)) | align_z0(8.5) | mat("LIGHT")
puck__core = cyl(4.2, 1.6, segs=40) | bevel(top_rim, 0.7, segs=2) | align_z0(8.4) | mat("CORE")

# --- approval seal
seal__base = cyl(40, 7, segs=96) | bevel(all, 1.6, segs=2) | align_z0(0) | mat("DARK")
seal__teeth = extrude2d({gear(33.4, 37, 48)}, 7, 12) | cut(cyl(27, 20, segs=72), at=(0, 0, 10)) | mat("ALU")
seal__dish = cyl(27, 3, segs=72) | align_z0(6) | mat("GLASS")
seal__ring = cyl(25.4, 0.8, segs=72) | cut(cyl(23.6, 4, segs=72), at=(0, 0, 0)) | align_z0(8.9) | mat("LIGHT")
seal__check = extrude2d({check(18, 5)}, 8.8, 13) | bevel(top_rim, 0.8, segs=2) | mat("CORE")
seal__screws = [cyl(1.7, 1.4, segs=20) | align_z0(11.8) | move(30.2, 0, 0) | rot(0, 0, 45 + 90 * i) for i in range(4)] | mat("DARK")

# --- document tray with a scan bar
tray__frame = box(116, 150, 9) | bevel(vertical, 6, segs=5) | bevel(top_rim, 1.4, segs=2) | align_z0(0) | cut(box(101, 134, 9), at=(0, 0, 7.5)) | cut(cyl(11, 30, segs=48), at=(0, -75, 0)) | mat("ALU")
tray__bed = box(100.6, 133.6, 1) | align_z0(3) | cut(cyl(11.4, 30, segs=48), at=(0, -75, 0)) | mat("RUBBER")
tray__screws = scr4(54, 71, 8.2, 1.9) | mat("DARK")
tray__rails = [box(3, 128, 3) | bevel(all, 0.8, segs=1) | align_z0(9) | move(s * 54.2, 0, 0) for s in [-1, 1]] | mat("DARK")
scan__bar = box(118, 13, 9) | bevel(all, 2.4, segs=3) | align_z0(13) | mat("ALU")
scan__feet = [box(8, 12, 5) | align_z0(9) | move(s * 54.2, 0, 0) for s in [-1, 1]] | mat("DARK")
scan__light = box(96, 2, 1.2) | align_z0(12.2) | move(0, -4.6, 0) | mat("LIGHT")
scan__cap = box(60, 2, 0.6) | align_z0(21.8) | mat("LIGHT")
clip__body = box(34, 9, 5) | bevel(all, 1.4, segs=2) | align_z0(1.2) | mat("DARK")
clip__lever = tube([(-10, 2, 5), (-10, 14, 9), (-5, 20, 10), (5, 20, 10), (10, 14, 9), (10, 2, 5)], r=0.9) | mat("STEEL")

# --- civic building, an architect's model
hall__steps0 = box(204, 112, 6) | bevel(all, 0.7, segs=1) | align_z0(0) | mat("STONE")
hall__steps1 = box(192, 100, 6) | bevel(all, 0.7, segs=1) | align_z0(6) | mat("STONE")
hall__steps2 = box(180, 88, 6) | bevel(all, 0.7, segs=1) | align_z0(12) | mat("STONE")
hall__cella = box(140, 52, 56) | align_z0(18) | move(0, 12, 0) | cut(box(17, 8, 36), at=(0, -14, 36)) | cut(box(11, 6, 24), at=[(-46, -14, 46), (-24, -14, 46), (24, -14, 46), (46, -14, 46)]) | mat("STONE")
hall__door = [box(8, 1.4, 34) | align_z0(18.4) | move(s * 4.2, -11, 0) for s in [-1, 1]] | mat("DARK")
hall__windows = [box(10.6, 1, 23.6) | move(x, -11.4, 46) for x in [-46, -24, 24, 46]] | mat("WARM")
_shaft = cyl(5, 46, segs={flute * 2}) | align_z0(0) | cut(cyl(0.75, 60, segs=10), at=[({", ".join("")}5.1 * cosd(i * {360 / flute:.4f}), 5.1 * sind(i * {360 / flute:.4f}), 23) for i in range({flute})])
column__shaft = _shaft | move(0, 0, 4) | mat("STONE")
column__ends = [box(14, 14, 2.4) | bevel(all, 0.4, segs=1) | align_z0(0), cyl(6.4, 2, segs=40) | bevel(all, 0.7, segs=2) | align_z0(2.4), cyl(6.2, 2.4, segs=40) | bevel(all, 0.8, segs=2) | align_z0(49.6), box(14.4, 14.4, 3) | bevel(all, 0.4, segs=1) | align_z0(52)] | mat("STONE")
roof__beam = [box(178, 86, 7) | bevel(all, 0.5, segs=1) | align_z0(0), box(182, 90, 3) | bevel(all, 0.5, segs=1) | align_z0(7)] | mat("STONE")
roof__dentils = [box(3, 2.4, 3) | align_z0(3.6) | move(-85 + 5.8621 * i, -44, 0) for i in range(30)] | mat("STONE")
roof__gable = extrude2d([(-91, 0), (91, 0), (0, 34)], -45, 45) | rot(90, 0, 0) | cut(extrude2d([(-70, 4.4), (70, 4.4), (0, 29)], -4, 4) | rot(90, 0, 0), at=(0, -45, 0)) | move(0, 0, 10) | mat("STONE")
roof__ridge = [box(4, 92, 3) | align_z0(43), box(5, 5, 8) | align_z0(44) | move(0, -42, 0)] | mat("STONE")
roof__emblem = cyl(7, 2.4, segs=48, axis=y) | move(0, -42.4, 22) | mat("LIGHT")
roof__emblem_rim = cyl(8.6, 1.8, segs=48, axis=y) | cut(cyl(7, 8, segs=48, axis=y), at=(0, 0, 0)) | move(0, -42.4, 22) | mat("ALU")

# --- small stations
tile__body = plate(80, 56, 8, 5) | cut(box(70, 46, 4) | bevel(vertical, 2.5, segs=3), at=(0, 0, 8)) | mat("ALU")
tile__glass = box(69.6, 45.6, 1.6) | bevel(vertical, 2.4, segs=3) | align_z0(6) | mat("GLASS")
tile__feet = scr4(32, 20, -1.2, 4) | mat("RUBBER")
binder__cover = [box(40, 30, 1.4) | align_z0(0), box(40, 30, 1.4) | align_z0(9), box(40, 1.6, 10.4) | align_z0(0) | move(0, 14.4, 0)] | mat("BLUE")
binder__pages = box(38, 27.6, 7.4) | align_z0(1.5) | move(0, -0.4, 0) | mat("PAPER")
binder__label = box(18, 9, 0.3) | align_z0(10.4) | mat("PAPER")
lock__body = box(27, 11, 21) | bevel(all, 2.6, segs=4) | align_z0(0) | mat("BRASS")
lock__plate = [cyl(4.4, 0.9, segs=40, axis=y) | move(0, -5.5, 10.6)] | mat("STEEL")
lock__hole = [cyl(1.5, 0.6, segs=24, axis=y) | move(0, -6.1, 11.5), box(1.4, 0.6, 4.4) | move(0, -6.1, 9)] | mat("DARK")
lock__shackle = tube([(-8, 0, 0), (-8, 0, 7), (-7.4, 0, 10.6), (-5, 0, 13.6), (0, 0, 15), (5, 0, 13.6), (7.4, 0, 10.6), (8, 0, 7), (8, 0, 0)], r=1.9) | mat("STEEL")
key__body = [cyl(6.4, 2, segs=48) | cut(cyl(3.4, 8, segs=40), at=(0, 0, 0)) | align_z0(0) | move(-10, 0, 0), box(24, 2.4, 2) | bevel(all, 0.4, segs=1) | align_z0(0) | move(7.6, 0, 0), box(2, 5, 2) | align_z0(0) | move(17.6, -3, 0), box(2, 3.8, 2) | align_z0(0) | move(13.6, -2.4, 0)] | mat("BRASS")

# --- application modules
mod__body = box(60, 60, 16) | bevel(vertical, 7, segs=6) | bevel(top_rim, 1.6, segs=2) | align_z0(2) | cut(box(50, 50, 5) | bevel(vertical, 4, segs=5), at=(0, 0, 18)) | cut(box(80, 1, 1.4), at=[(0, -30.2, 7), (0, 30.2, 7)]) | cut(box(1, 80, 1.4), at=[(-30.2, 0, 7), (30.2, 0, 7)]) | mat("ALU")
mod__glass = box(49.6, 49.6, 1.6) | bevel(vertical, 3.8, segs=5) | align_z0(15) | mat("GLASS")
mod__feet = scr4(21, 21, 0.4, 4.6) | mat("RUBBER")
mod__ports = [box(9, 1.6, 4) | bevel(all, 0.5, segs=1) | align_z0(8.6) | move(0, -30, 0) | rot(0, 0, 90 * i) for i in range(4)] | mat("DARK")
ic0__plain = [box(6, 5, 11) | align_z0(16.5) | move(-11, 0, 0), box(6, 5, 18) | align_z0(16.5) | move(0, 0, 0)] | bevel(all, 0.6, segs=1) | mat("STEEL")
ic0__lit = box(6, 5, 26) | bevel(all, 0.6, segs=1) | align_z0(16.5) | move(11, 0, 0) | mat("CORE")
ic1__plain = [box(12, 12, 5) | bevel(all, 1, segs=2) | align_z0(16.5) | move(x, y, 0) for x, y in [(8, 8), (-8, -8), (8, -8)]] | mat("STEEL")
ic1__lit = box(12, 12, 5) | bevel(all, 1, segs=2) | align_z0(16.5) | move(-8, 8, 0) | mat("CORE")
ic2__plain = [box(20, 3.6, 3) | bevel(all, 0.6, segs=1) | align_z0(16.5) | move(4, 10 - 10 * i, 0) for i in range(3)] | mat("STEEL")
ic2__lit = [cyl(2.4, 3, segs=28) | align_z0(16.5) | move(-12, 10 - 10 * i, 0) for i in range(3)] | mat("CORE")
ic3__plain = extrude2d({gear(11.5, 15.5, 12)}, 16.5, 22) | cut(cyl(6, 30, segs=48), at=(0, 0, 18)) | mat("STEEL")
ic3__lit = cyl(4, 5, segs=40) | bevel(top_rim, 0.8, segs=2) | align_z0(16.5) | mat("CORE")
ic4__plain = extrude2d({bubble}, 16.5, 21) | cut(cyl(1.7, 30, segs=24), at=[(-7, 2, 18), (0, 2, 18), (7, 2, 18)]) | mat("STEEL")
ic4__lit = [cyl(1.6, 3.6, segs=24) | align_z0(16.5) | move(-7 + 7 * i, 2, 0) for i in range(3)] | mat("CORE")
mast__body = [cyl(9, 4, segs=48) | bevel(top_rim, 1, segs=2) | align_z0(0), cyl(1.3, 34, segs=24) | align_z0(4), cyl(2.6, 5, segs=24) | bevel(all, 0.8, segs=1) | align_z0(4)] | mat("STEEL")
mast__tip = cyl(2.6, 5, segs=32) | bevel(all, 1.8, segs=4) | align_z0(37) | mat("CORE")

# --- the processor in the middle of the network
cpu__board = box(118, 118, 4) | bevel(vertical, 3, segs=2) | align_z0(0) | mat("PCB")
cpu__pads = [box(1.8, 5, 0.3) | align_z0(3.9) | move(-50 + 4 * (i % 26), 55.4, 0) | rot(0, 0, 90 * (i // 26)) for i in range(104)] | mat("GOLD")
cpu__caps = [box(3.4, 1.8, 1.6) | align_z0(4) | move(-42 + 6 * (i % 15), 48.6, 0) | rot(0, 0, 90 * (i // 15)) for i in range(60)] | mat("BRASS")
cpu__spreader = [box(84, 84, 5) | bevel(vertical, 6, segs=5) | bevel(top_rim, 1.4, segs=2) | align_z0(4), box(70, 70, 5) | bevel(vertical, 7, segs=5) | bevel(top_rim, 1.6, segs=2) | align_z0(9) | cut(cyl(25, 6, segs=72), at=(0, 0, 14))] | mat("ALU")
cpu__glass = cyl(24.6, 2, segs=72) | align_z0(11.2) | mat("GLASS")
cpu__ring = cyl(21, 0.8, segs=72) | cut(cyl(18.6, 6, segs=72), at=(0, 0, 0)) | align_z0(13.1) | mat("LIGHT")
cpu__core = box(18, 18, 2) | bevel(vertical, 3, segs=3) | bevel(top_rim, 0.6, segs=1) | align_z0(13) | mat("CORE")
cpu__marks = [box(9, 0.8, 0.3) | align_z0(13.9) | move(0, 30.2, 0) | rot(0, 0, 90 * i) for i in range(4)] | mat("DARK")
stud__body = [cyl(5, 2.4, segs=6) | align_z0(0), cyl(2.9, 5, segs=32) | align_z0(2.4)] | mat("STEEL")
stud__cap = cyl(3.4, 3, segs=32) | bevel(all, 1.2, segs=3) | align_z0(7.4) | mat("CORE")
stand__body = cyl(46, 7, segs=96) | bevel(all, 1.4, segs=2) | align_z0(1) | cut(cyl(40, 4, segs=80), at=(0, 0, 8)) | mat("ALU")
stand__top = cyl(39.6, 1.8, segs=80) | align_z0(5.4) | mat("RUBBER")
stand__ring = cyl(43.8, 0.7, segs=96) | cut(cyl(42.2, 4, segs=96), at=(0, 0, 0)) | align_z0(7.8) | mat("LIGHT")

# --- approved information: an archive with a document slot
vault__body = box(118, 74, 104) | bevel(all, 5, segs=4) | align_z0(3) | cut(box(74, 60, 6), at=(0, -12, 88)) | cut(box(92, 6, 54), at=(0, -36, 42)) | mat("ALU")
vault__feet = scr4(46, 26, 0, 6) | mat("RUBBER")
vault__glass = box(91, 1.6, 53) | move(0, -34.4, 42) | mat("GLASS")
vault__lip = [box(80, 3, 2) | bevel(all, 0.8, segs=1) | move(0, -37.6, 92.4), box(80, 3, 2) | bevel(all, 0.8, segs=1) | move(0, -37.6, 83.6)] | mat("DARK")
vault__screws = [cyl(2, 1.6, segs=20, axis=y) | move((i % 2 * 2 - 1) * 52, -37.2, 12 + 62 * (i // 2)) for i in range(4)] | mat("DARK")
vault__side = [box(1.4, 40, 2) | move(s * 59.2, 6, 30 + 7 * i) for s, i in [(1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5)]] | mat("DARK")
level__bar = box(78, 1.6, 9) | bevel(all, 0.7, segs=2) | mat("CORE")

# --- defined workflows
gem__body = box(44, 44, 14) | bevel(vertical, 4, segs=4) | bevel(top_rim, 2, segs=3) | align_z0(1) | cut(box(32, 32, 4) | bevel(vertical, 3, segs=3), at=(0, 0, 15)) | mat("ALU")
gem__glass = box(31.6, 31.6, 1.6) | bevel(vertical, 2.8, segs=3) | align_z0(12.6) | mat("GLASS")
gem__ring = box(25, 25, 0.7) | bevel(vertical, 2, segs=3) | cut(box(22.4, 22.4, 4) | bevel(vertical, 1.4, segs=2), at=(0, 0, 0)) | align_z0(14.1) | mat("LIGHT")
gem__core = cyl(4.4, 2, segs=40) | bevel(top_rim, 0.8, segs=2) | align_z0(14) | mat("CORE")
okay__mark = extrude2d({check(13, 4)}, 7.4, 11) | bevel(top_rim, 0.7, segs=2) | mat("CORE")
next__mark = extrude2d({arrow}, 7.4, 11) | bevel(top_rim, 0.7, segs=2) | mat("CORE")

# --- measurable outcomes
chart__base = box(264, 70, 10) | bevel(vertical, 5, segs=4) | bevel(top_rim, 1.6, segs=2) | align_z0(0) | cut(box(30, 34, 6) | bevel(vertical, 2, segs=2), at=[(-96 + 48 * i, 4, 10) for i in range(5)]) | mat("ALU")
chart__ticks = [box(1.2, 5, 0.5) | align_z0(9.8) | move(-120 + 12 * i, -29, 0) for i in range(21)] | mat("DARK")
chart__feet = scr4(116, 24, -1.2, 6) | mat("RUBBER")
chart__post = [box(3, 3, 140) | bevel(all, 0.6, segs=1) | align_z0(8) | move(-124, 26, 0)] | mat("STEEL")
chart__scale = [box(8 - 3 * (i % 2), 1, 0.9) | move(-120, 24.6, 24 + 12 * i) for i in range(10)] | mat("STEEL")
bar__steel = box(26, 30, 100) | bevel(all, 1.2, segs=2) | align_z0(0) | mat("STEEL")
bar__blue = box(26, 30, 100) | bevel(all, 1.2, segs=2) | align_z0(0) | mat("CORE")
bead__ball = cyl(4.4, 8.8, segs=40) | bevel(all, 4.2, segs=8) | move(0, 0, 0) | mat("STEEL")

# --- human oversight
rail__body = box(292, 26, 9) | bevel(vertical, 4, segs=3) | bevel(top_rim, 1.4, segs=2) | align_z0(0) | cut(box(284, 9, 5), at=(0, 0, 9)) | mat("ALU")
rail__bed = box(283.6, 8.6, 1) | align_z0(6) | mat("RUBBER")
rail__ends = [box(5, 27, 13) | bevel(all, 1.2, segs=1) | align_z0(0) | move(s * 146, 0, 0) for s in [-1, 1]] | mat("DARK")
gate__posts = [box(20, 13, 66) | bevel(all, 2.4, segs=3) | align_z0(0) | move(0, s * 27, 0) for s in [-1, 1]] | mat("DARK")
gate__beam = box(24, 72, 11) | bevel(all, 2.6, segs=3) | align_z0(65) | mat("ALU")
gate__light = [box(1, 30, 2.4) | move(-12.3, 0, 70.6), box(5, 0.8, 30) | move(0, -33.8, 40)] | mat("LIGHT")
arm__bar = box(3.4, 42, 6) | bevel(all, 1, segs=2) | mat("BAR")
arm__marks = [box(3.8, 5, 6.4) | bevel(all, 1, segs=2) | move(0, -14 + 14 * i, 0) for i in range(3)] | mat("STEEL")
lens__tube = [cyl(13, 18, segs=64) | cut(cyl(10.4, 40, segs=64), at=(0, 0, 0)) | align_z0(0), cyl(14.6, 4, segs=64) | cut(cyl(10.4, 40, segs=64), at=(0, 0, 0)) | align_z0(1)] | mat("DARK")
lens__glass = cyl(10.3, 3, segs=64) | bevel(all, 1.3, segs=4) | align_z0(3) | mat("LENS")
lens__iris = cyl(8.6, 0.6, segs=64) | cut(cyl(6.6, 4, segs=64), at=(0, 0, 0)) | align_z0(2.4) | mat("LIGHT")
lens__arm = [box(10, 46, 6) | bevel(all, 1.6, segs=2) | align_z0(16) | move(0, 22, 0), cyl(4.4, 10, segs=32) | align_z0(12) | move(0, 42, 0)] | mat("ALU")
token__body = cyl(9, 5, segs=56) | bevel(all, 1, segs=2) | align_z0(0) | mat("STEEL")
token__core = cyl(5.4, 1, segs=48) | align_z0(4.8) | mat("CORE")
'''
if __name__ == "__main__":
    # Sculta has no guaranteed trigonometry by degree here: write the flute positions out.
    import re
    pts = ", ".join(f"({5.1 * math.cos(i / flute * 2 * math.pi):.4f}, {5.1 * math.sin(i / flute * 2 * math.pi):.4f}, 23)" for i in range(flute))
    SRC = re.sub(r"cut\(cyl\(0\.75, 60, segs=10\), at=\[.*?\]\)", lambda _: f"cut(cyl(0.75, 60, segs=10), at=[{pts}])", SRC)
    out = DIR / "LCG05_parts_v001"
    out.with_suffix(".sculta").write_text(SRC, encoding="utf-8")
    p = subprocess.run([EXE, "eval", "--scene", "--unit", "mm", "--smooth", "32", "-o", str(out) + ".glb", str(out) + ".sculta"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = (p.stdout + p.stderr).splitlines()
    bad = [v for v in lines if "WT=" in v and "WT=ok" not in v]
    print("exit", p.returncode, "parts", sum("WT=" in v for v in lines), "not watertight", len(bad))
    print("\n".join(v[:200] for v in bad[:12]))
    if p.returncode:
        print("\n".join(lines[-14:])[:1800])
