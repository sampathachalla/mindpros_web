"""blender -b --factory-startup --python-exit-code 3 -P build_more_parts.py
Puts the Sculta pieces ELEC-01, OFFICE-01 and WORK-01 together with print, board tracks and small parts.
Saves one library of finished meshes, which more.py uses in the shots. Millimetres, fronts face -y."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_kit import *

OUT = HERE / "Parts" / "LCG0304_more_parts_v001.blend"
P = load("ELEC-01", "OFFICE-01", "WORK-01", "SRV-01")
dark = M("ink_dark")


def of(prefix, *but):
    return [me for n, me in P.items() if n.startswith(prefix) and n not in but]


screw = keep("HW_screw", of("hw_"))


def screws(spots, z, k=1.):
    return [(sized(screw, k), (x, y, z)) for x, y in spots]


four = lambda x, y, cx=0, cy=0: [(cx + a * x, cy + b * y) for a in (-1, 1) for b in (-1, 1)]

# ---------------------------------------------------------------- laptop: keys with their letters
rows = [[(c, 1) for c in "`1234567890-="] + [("back", 1.5)], [("tab", 1.5)] + [(c, 1) for c in "QWERTYUIOP[]\\"], [("caps", 1.75)] + [(c, 1) for c in "ASDFGHJKL;'"] + [("enter", 1.75)],
        [("shift", 2.25)] + [(c, 1) for c in "ZXCVBNM,./"] + [("shift", 2.25)], [("ctrl", 1.25), ("fn", 1.25), ("alt", 1.25), ("", 6), ("alt", 1.25), ("ctrl", 1.25), ("<", .75), ("^", .75), (">", .75)]]
s = of("lp_")
for j, row in enumerate(rows):
    x = -14.5 * 18.6 / 2
    for c, w in row:
        w *= 18.6
        at = (x + w / 2, 69.6 - j * 17.4)
        s.append((box_me(w - 2.4, 15, 1.7, MAT["BLACK"], .5, 2), (*at, 8.45)))
        if c:
            s.append(flat(c, 5 if len(c) == 1 else 3.1, (*at, 10.17), bold=False))
        x += w
s += [flat("MINDPROS", 4.4, (0, 93, 10.02))]
keep("LP_base", s)

# ---------------------------------------------------------------- product board 250 x 150, top at 1.8
chips = [(0, 8, 52), (-78, 20, 34), (78, 20, 34), (-62, -42, 28), (62, -42, 28)]
paths = [((-26, 14), (-44, 14), (-44, 20), (-61, 20)), ((26, 14), (44, 14), (44, 20), (61, 20)), ((-12, -18), (-12, -42), (-48, -42)), ((12, -18), (12, -42), (48, -42)), ((-78, 3), (-78, -20), (-62, -28)), ((78, 3), (78, -20), (62, -28))]
taken = [(x - w / 2 - 2, y - w / 2 - 2, x + w / 2 + 2, y + w / 2 + 2) for x, y, w in chips] + [(min(a[0], b[0]) - 3.4, min(a[1], b[1]) - 3.4, max(a[0], b[0]) + 3.4, max(a[1], b[1]) + 3.4) for p in paths for a, b in zip(p, p[1:])]
taken += [(x - 6, y - 6, x + 6, y + 6) for x, y in four(117, 67)]
s = [(prism_me(rr(250, 150, 6), 1.8, MAT["PCB"], .15, holes=[rr(6, 6, 3, x, y) for x, y in four(117, 67)]), (0, 0, 0))]
ring = prism_me(rr(10, 10, 5), .06, MAT["GOLD"], 0, 1.79, [rr(6.6, 6.6, 3.3)])
s += [(ring, (x, y, 0)) for x, y in four(117, 67)]
edge = [(-24, -71, 13, 8, 5, "USB"), (20, -70.5, 22, 7, 4, "I/O"), (-24, 70, 40, 8, 5.4, "DISPLAY"), (40, 70, 26, 8, 6, "CAMERA"), (-86, 70, 22, 8, 6, "POWER"), (88, 70, 22, 8, 6, "SENSOR")]
for x, y, w, d, h, n in edge:                                           # connectors along the edges
    s += [(box_me(w, d, h, MAT["STEEL" if y < 0 else "BLACK"], .5), (x, y, 1.8)), (box_me(w - 3, 1, h - 2, MAT["BLACK"], 0), (x, y + (4.05 if y > 0 else -4.05), 2.8)), flat(n, 2.8, (x, y + (-6.6 if y > 0 else 7), 1.83))]
    s += [(box_me(.7, 2, .3, MAT["GOLD"], 0), (x - w / 2 + 2 + i * 1.6, y - (4.6 if y > 0 else -4.6), 1.8)) for i in range(int((w - 3) / 1.6))]
    taken.append((x - w / 2 - 2, y - 10, x + w / 2 + 2, y + 10))
for x, y, n, me in ((-108, -20, "", "sv_battery"), (108, -20, "", "sv_battery")):
    s.append((P[me], (x, y, 1.8)))
    taken.append((x - 8, y - 8, x + 8, y + 8))
for i in range(6):
    s += [(P["sv_choke"], (-25 + 10 * i, 46, 1.8)), (P["sv_cap"], (-25 + 10 * i, 54, 1.8))]
taken.append((-30, 42, 30, 58))
s += [flat(n, 2.6, (x, y + w / 2 + 3, 1.83)) for (x, y, w), n in zip(chips, ("U1", "U2", "U3", "U4", "U5"))] + [flat("MINDPROS  PRODUCT BOARD", 3.4, (-84, -68.6, 1.83)), flat("REV 1", 3, (72, -68.6, 1.83), bold=False)]
taken += [(-112, -73, -54, -64), (60, -73, 84, -64)]
s += scatter([(-121, -71, 121, 71)], list(taken), 460, 1.8)
tr, ends = bundles([(-121, -71, 121, 71)], 80)
s += [(ribbons(tr, 1.82, .34, MAT["TRACE"]), (0, 0, 0)), (dots(ends, 1.84, .42, MAT["GOLD"]), (0, 0, 0))]
keep("PCB_product", s)

# ---------------------------------------------------------------- the large computer board 900 x 640 of the technology view, top at 6
spots = ((-290, 190), (290, 190), (290, -170), (-290, -170))
s = [(prism_me(rr(900, 640, 16), 6, MAT["PCB"], .8, holes=[rr(14, 14, 7, x, y) for x, y in four(430, 300)]), (0, 0, 0))]
s += [(sized(ring, 2.2), (x, y, 2.03)) for x, y in four(430, 300)]
s += [(prism_me(rr(176, 176, 6), 7, MAT["DARK_STEEL"], 1.2, holes=[rr(154, 154, 3)]), (0, 10, 6))] + screws(four(82, 82, 0, 10), 13, 1.3)
taken = [(-94, -84, 94, 104), (-436, 132, -144, 240), (188, 30, 392, 345), (138, -262, 462, -40), (-456, -254, -124, -88)] + [(x - 12, y - 12, x + 12, y + 12) for x, y in four(430, 300)]
for sx in (-1, 1):                                                      # the lit ways and the memory beside the chip
    taken += [(min(sx * 90, sx * 176), -46, max(sx * 90, sx * 176), 66), (min(sx * 142, sx * 208), -122, max(sx * 142, sx * 208), 122), (min(sx * 94, sx * 134), -84, max(sx * 94, sx * 134), 82)]
    for i in range(3):
        y = -58 + i * 56
        s += [(prism_me(rr(34, 46, 2), 3.4, MAT["BLACK"], .5), (sx * 112, y, 6)), (box_me(28, 40, .5, MAT["SILICON_DARK"], .2), (sx * 112, y, 9.3)), flat(f"MEM {i + 1 + (3 if sx > 0 else 0)}", 6, (sx * 112, y, 9.85))]
        s += [(box_me(1.4, 2, 1, MAT["GOLD"], .1, 1), (sx * 112 + q * 18, y - 19 + 3.2 * j, 6)) for j in range(13) for q in (-1, 1)]
big = {n: sized(P[n], k) for n, k in (("sv_choke", 2.3), ("sv_cap", 2), ("sv_chip_sink", 1.9), ("sv_battery", 1.6))}
for y, q in ((-104, -1), (124, 1)):                                     # power stages above and below
    s += [(big["sv_choke"], (-64 + i * 16, y, 6)) for i in range(9)] + [(big["sv_cap"], (-64 + i * 11.6, y + q * 17, 6)) for i in range(12)]
    taken.append((-76, min(y - 9, y + q * 26), 76, max(y + 9, y + q * 26)))
for x, y in ((-30, -190), (56, 236), (-400, 20)):
    s.append((big["sv_chip_sink"], (x, y, 6)))
    taken.append((x - 32, y - 32, x + 32, y + 32))
for i in range(3):                                                      # expansion slots
    s += [(box_me(9, 150, 11, MAT["BLACK"], .8), (56 + i * 26, -226, 6)), (box_me(2.4, 140, .3, MAT["GOLD"], 0), (56 + i * 26, -226, 17))]
taken.append((44, -306, 118, -146))
s.append((big["sv_battery"], (-60, 236, 6)))
taken.append((-74, 222, -46, 250))
x = -396
while x < 400:                                                          # connectors along both long edges
    w = R.choice((26, 34, 46, 60))
    for y in (-307, 307):
        if not (y < 0 and 34 < x + w and x < 128):
            s += [(box_me(w, 15, 13, MAT[R.choice(("BLACK", "BLACK", "STEEL", "WHITE"))], .8), (x + w / 2, y, 6)), (box_me(w - 5, 1, 8, MAT["BLACK"], 0), (x + w / 2, y + (7.6 if y > 0 else -7.6), 8.5))]
            s += [(box_me(1.4, 4, .5, MAT["GOLD"], 0), (x + 4 + 3 * i, y - (9 if y > 0 else -9), 6)) for i in range(int((w - 5) / 3))]
    x += w + 9
free = [(-440, -292, 440, 292)]
s += scatter(free, list(taken), 90, 6, 3.4) + scatter(free, list(taken), 900, 6, 2.2)
tr, ends = bundles(free, 230, .8, 2, (40, 150))
s += [(ribbons(tr, 6.03, .8, MAT["TRACE"]), (0, 0, 0)), (dots(ends, 6.05, 1, MAT["GOLD"]), (0, 0, 0)), flat("MINDPROS", 15, (-30, 276, 6.05)), flat("TECHNOLOGY BOARD", 8, (-30, 262, 6.05), bold=False)]
keep("PCB_computer", s)

# ---------------------------------------------------------------- fan panel, 238 wide like a server unit
s = [(turned(prism_me([(-108, -22), (108, -22), (108, 22), (-108, 22)], 3, MAT["GRAPHITE"], .4, 0, [[(-84 + 42 * k + 18.6 * math.cos(a * math.pi / 32), 18.6 * math.sin(a * math.pi / 32)) for a in range(64)] for k in range(5)]), "X", 90), (0, 0, 22))]
s += [(box_me(236, 1.4, 42, MAT["DARK_STEEL"], .2), (0, 43, 1)), (box_me(236, 42, 1.4, MAT["DARK_STEEL"], .2), (0, 22, .2)), (box_me(236, 42, 1.4, MAT["DARK_STEEL"], .2), (0, 22, 42.4)), (box_me(234, 1, 40, MAT["BLACK"], 0), (0, 24, 2))]
for k in (-1, 1):
    s += [(P[n], (k * 113.8, 0, 0)) for n in ("sv_ear", "sv_grip", "sv_grip_seat", "sv_thumb")]
for k in range(5):
    x = -84 + 42 * k
    s += [(P[n], (x, 9, 22)) for n in ("sv_fan_frame", "sv_fan_spokes")] + [(me, (x, -3.6, 22)) for me in of("fg_")]
    s += [(turned(sized(screw, .55), "X", 90), (x + a * 17.6, -3, 22 + b * 17.4)) for a in (-1, 1) for b in (-1, 1)]
keep("FAN_panel", s)
keep("FAN_rotor", [rotor_me(), P["sv_fan_hub"]])

# ---------------------------------------------------------------- power unit, plugs, network
s = of("pw_", "pw_front") + screws(four(53, 21), 30, .8) + [flat(str(i + 1), 4, (24 + 10 * i, 19, 30.03)) for i in range(3)] + [flat("MAINS", 4, (-30, -17, 30.03)), (box_me(110, 1, 20, MAT["BLACK"], 0), (0, -26, 4))]
keep("PSU_unit", s)
keep("PLUG_power", of("pl_"))
keep("NET_port", of("nt_port") + [(box_me(13, 1, 11, MAT["BLACK"], 0), (0, -.6, -5.5))])
keep("NET_plug", of("nt_", "nt_port"))

# ---------------------------------------------------------------- business system box and its cable plug
s = of("sy_body") + of("sy_edge") + of("sy_foot") + [(box_me(149, 1, 39, MAT["MATTE"], 0), (0, -73.2, 23.5))] + screws(four(76, 57), 70, 1)
s += [(box_me(180, 1, 9, MAT["BLACK"], 0), (0, -70, 12)), (P["sy_flange"], (0, 75, 24)), (box_me(40, 16, .2, MAT["LABEL"], 0), (60, 48, 70)), flat("MINDPROS SYSTEM", 3.6, (60, 50.6, 70.25), dark), flat("0304-1225", 3.2, (60, 44.8, 70.25), dark, bold=False)]
s += [(turned(sized(screw, .7), "X", -90), (a * 13, 78, 24 + b * 13)) for a in (-1, 1) for b in (-1, 1)]
keep("SYS_box", s)
keep("SYS_plug", of("sy_collar") + of("sy_boot"))

# ---------------------------------------------------------------- office
keep("CLIP_unit", of("cl_"))
s = of("sc_", "sc_lid", "sc_mat", "sc_arm") + [(box_me(234, 306, .8, MAT["SILICON_DARK"], .1), (0, 0, 43.6)), (box_me(262, 1, 12, MAT["BLACK"], 0), (0, 170, 22))]
s += [(box_me(.5, 4 if i % 5 else 7, .1, MAT["WHITE"], 0), (-116 + i * 5.8, 163 if i % 5 else 161.5, 44)) for i in range(41)] + [(box_me(4 if i % 5 else 7, .5, .1, MAT["WHITE"], 0), (-126 if i % 5 else -124.5, -152 + i * 5.8, 44)) for i in range(53)]
s += [flat(n, 3, (-62 + 14 * i, -174.6, 22.7), stand=True) for i, n in enumerate(("ON", "SCAN", "COPY", "PDF"))] + [flat("MINDPROS", 6, (42, -174.6, 28), stand=True), flat("A4", 6, (108, 165, 44.05))]
keep("SCAN_body", s)
keep("SCAN_lid", of("sc_lid") + of("sc_mat") + of("sc_arm") + [flat("MINDPROS", 12, (0, -320, 14.02))])
keep("DRAW_front", [P["dr_holder"], (P["dr_pull"], (0, 0, -34)), (P["dr_seat"], (0, 0, -34))])

# ---------------------------------------------------------------- work and control
keep("CAR_unit", of("ca_", "ca_stop", "ca_pin"))
keep("CAR_stop", of("ca_stop"))
keep("CAR_pin", of("ca_pin"))
keep("POST_unit", [P["po_post"], P["po_base"]] + screws(four(9.2, 10), 6, .6))
keep("POST_sensor", [P["po_sensor"], P["po_eye"]])
guide = [P["dk_guide"], P["dk_roller"], P["dk_lead"]]
keep("DOCK_guide_R", guide)
keep("DOCK_guide_L", [flipped(me) for me in guide])
keep("DOCK_block", of("dk_block") + of("dk_socket") + of("dk_contact") + of("dk_pin") + [flat("MINDPROS", 8, (0, -9.05, 38), stand=True)])
keep("LOCK_body", of("pd_"))
keep("BTN_house", of("bt_house") + of("bt_collar") + screws(four(33, 33), 9.4, .9))
keep("BTN_cap", of("bt_cap"))
keep("DIAL_unit", of("kn_") + [(box_me(1.6, 13, .4, MAT["WHITE"], .1), (0, 8, 15.9))])
keep("CLAMP_unit", of("cm_"))
save(OUT)
