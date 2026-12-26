"""blender -b --factory-startup --python-exit-code 3 -P build_main_parts.py
Puts the Sculta pieces SRV-01, CAB-01, MON-07 and CHIP-01 together with board tracks, small parts and print.
Saves one library of finished meshes, which detail.py uses in every shot. Millimetres, fronts face -y."""
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import kit as K

VERSION = "v001"
SCULTA = HERE.parent / "Sculta" / "Exports"
OUT = HERE / "Parts" / f"LCG0304_main_parts_{VERSION}.blend"
studio(False)
R = random.Random(304)

own = {"SILICON": ("F_silicon", (.075, .085, .12), .13, .95, .03, 0), "SILICON_DARK": ("F_silicon_dark", (.02, .022, .028), .2, .6, .04, 0), "CERAMIC": ("F_ceramic", (.34, .23, .14), .5, 0, .04, .05),
       "TRACE": ("F_trace", (.006, .05, .062), .45, .3, .04, 0), "LABEL": ("F_label", (.6, .61, .62), .6, 0, .03, .05), "ACCENT": ("F_accent", (.02, .16, .5), .36, 0, .05, .06)}
MAT = {k: mat(*v) for k, v in own.items()}
MAT |= {k: M(k.lower()) for k in ("BLACK", "SHELL", "STEEL", "DARK_STEEL", "ALU", "GRAPHITE", "WHITE", "COPPER", "GOLD", "PCB")}
film = MAT["SILICON"].node_tree.nodes["Principled BSDF"].inputs        # the coloured sheen of a polished die
film["Thin Film Thickness"].default_value, film["Thin Film IOR"].default_value = 330, 1.45

P = {}
for f in ("SRV-01", "CAB-01", "MON-07", "CHIP-01"):
    bpy.ops.import_scene.gltf(filepath=str(SCULTA / f"{f}_v001.glb"))
    for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
        me = o.data.copy()
        me.transform(o.matrix_world)
        name = me.materials[0].name.split(".")[0]
        me.materials.clear()
        me.materials.append(MAT[name])
        P[o.name.split(".")[0]] = me
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
print("PIECES", len(P), "server body", [round(v * 1000) for v in (max(v.co.x for v in P["sv_tray"].vertices), max(v.co.y for v in P["sv_tray"].vertices), max(v.co.z for v in P["sv_tray"].vertices))])


def flipped(me):
    c = me.copy()
    c.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    c.flip_normals()
    return c


def turned(me, axis, deg):
    c = me.copy()
    c.transform(Matrix.Rotation(math.radians(deg), 4, axis))
    return c


def flat(s, size, at, m=None, stand=False, bold=True):
    me = text_me(s, size, m or M("ink"), bold=bold, thick=.03)
    if stand:
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return (me, at)


def ribbons(paths, z, width, m):
    """Flat tracks: every path is a list of (x, y)."""
    bm = bmesh.new()
    for p in paths:
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            q = math.hypot(x1 - x0, y1 - y0)
            if q < .05:
                continue
            nx, ny = -(y1 - y0) / q * width / 2, (x1 - x0) / q * width / 2
            bm.faces.new([bm.verts.new(Vector((x, y, z)) * MM) for x, y in ((x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny))])
    return mesh(bm, m, False)


def bundles(boxes, n, width=.34, pitch=.85, reach=(18, 60)):
    """Bundles of parallel tracks with 45 degree corners, kept inside the board boxes (x0, y0, x1, y1)."""
    out, ends = [], []
    inside = lambda x, y: any(a <= x <= c and b <= y <= d for a, b, c, d in boxes)
    while n:
        a, b, c, d = R.choice(boxes)
        x, y, k = R.uniform(a, c), R.uniform(b, d), R.randint(4, 9)
        sx, sy = R.choice((-1, 1)), R.choice((-1, 1))
        l1, l2, l3 = R.uniform(*reach), R.uniform(3, 14), R.uniform(*reach)
        side = R.random() < .5
        pts = []
        for i in range(k):
            o = i * pitch
            q = [(x, y + sy * o), (x + sx * (l1 - o * .41), y + sy * o), (x + sx * (l1 + l2 - o * .41), y + sy * (o + l2)), (x + sx * (l1 + l2 - o * .41), y + sy * (o + l2 + l3))]
            pts.append([(u - x + 0, v - y + 0) for u, v in q])
        pts = [[(x + v, y + u) if side else (x + u, y + v) for u, v in q] for q in pts]
        if all(inside(*p) for q in pts for p in q):
            out += pts
            ends += [q[0] for q in pts] + [q[-1] for q in pts]
            n -= 1
    return out, ends


def dots(ends, z, r, m):
    bm = bmesh.new()
    for x, y in ends:
        bm.faces.new([bm.verts.new(Vector((x + r * math.cos(a * math.pi / 5), y + r * math.sin(a * math.pi / 5), z)) * MM) for a in range(10)])
    return mesh(bm, m, False)


def keep(name, parts):
    """Joins parts to one finished mesh of the library."""
    o = join(name, parts)
    me = o.data
    bpy.data.objects.remove(o)
    me.name = name
    me.use_fake_user = True
    me.calc_loop_triangles()
    print("MESH", name, len(me.loop_triangles), "triangles", len(me.materials), "materials")
    return me


# ---------------------------------------------------------------- small parts, spread over free places of a board
res = keep("SMD_res", [box_me(1.5, .8, .5, MAT["BLACK"], .06, 1)] + [(box_me(.32, .84, .54, MAT["STEEL"], .05, 1), (s * .62, 0, 0)) for s in (-1, 1)])
cer = keep("SMD_cer", [box_me(1.7, .95, .85, MAT["CERAMIC"], .08, 1)] + [(box_me(.38, .99, .89, MAT["STEEL"], .06, 1), (s * .72, 0, 0)) for s in (-1, 1)])
ics = []
for w, d, n in ((5, 5, 7), (8, 5, 10), (4, 3, 4)):
    legs = [(box_me(.28, .9, .22, MAT["STEEL"], .04, 1), ((i - (n - 1) / 2) * w * .88 / n, s * (d / 2 + .3), 0)) for i in range(n) for s in (-1, 1)]
    ics.append(keep(f"SMD_ic{w}", [(box_me(w, d, 1.1, MAT["BLACK"], .12, 2), (0, 0, .12)), (cyl_me(.3, .05, MAT["GRAPHITE"], 16, 0), (-w * .38, -d * .34, 1.2))] + legs))


def scatter(boxes, taken, n, z):
    out = []
    tries = 0
    while n and tries < 40000:
        tries += 1
        a, b, c, d = R.choice(boxes)
        kind = R.random()
        me, r = (R.choice(ics), 5.2) if kind < .09 else (res, 1.3) if kind < .55 else (cer, 1.4)
        row = 1 if kind < .09 else R.choice((1, 2, 3, 5))
        x, y, tz = R.uniform(a + r, c - r), R.uniform(b + r, d - r), R.choice((0, 90))
        spots = [(x, y + i * 1.7) if tz == 0 else (x + i * 1.7, y) for i in range(row)]
        if any(not (a + r < u < c - r and b + r < v < d - r) or any(p - r < u < s + r and q - r < v < t + r for p, q, s, t in taken) for u, v in spots):
            continue
        for u, v in spots:
            out.append((me, (u, v, z), tz))
        taken.append((min(u for u, _ in spots) - r * .5, min(v for _, v in spots) - r * .5, max(u for u, _ in spots) + r * .5, max(v for _, v in spots) + r * .5))
        n -= 1
    return out


# ---------------------------------------------------------------- SRV-01
rotor = bmesh.new()
for i in range(9):
    a0 = i * 2 * math.pi / 9
    g = [[rotor.verts.new(Vector((q * math.cos(a0 + b * .5 + q / 18 * .35), -4 + b * 8, q * math.sin(a0 + b * .5 + q / 18 * .35))) * MM) for q in (6.2, 9.5, 13, 17.6)] for b in (0, .33, .66, 1)]
    for j in range(3):
        for k in range(3):
            rotor.faces.new((g[j][k], g[j][k + 1], g[j + 1][k + 1], g[j + 1][k]))
rotor = mesh(rotor, MAT["GRAPHITE"])
Z = 6.6                                                                 # top of the board
zones = [(-117, 100, 117, 226), (-24, 226, 117, 322)]
board = prism_me([(-117, 100), (117, 100), (117, 322), (-24, 322), (-24, 226), (-117, 226)], 1.6, MAT["PCB"], .1, 5)
s = [(P["sv_tray"], (0, 0, 0)), (P["sv_rail"], (0, 0, 0)), (P["sv_front"], (0, 0, 0)), (P["sv_front_line"], (0, 0, 0)), (P["sv_usb"], (0, 0, 0)), (P["sv_button"], (0, 0, 0)), (board, (0, 0, 0))]
for k in (-1, 1):
    s += [(P[n], (k * 113.8, 0, 0)) for n in ("sv_ear", "sv_grip", "sv_grip_seat", "sv_thumb")]
s += [(vent_me(61, 21, 21, 8, MAT["DARK_STEEL"], .8, .47), (74, -1.2, 30)), (box_me(62, 1, 22, MAT["BLACK"], 0), (74, 9, 19)), (box_me(215, 1, 40, MAT["BLACK"], 0), (0, 69, 2))]
for i in range(8):                                                      # drives
    x = -97 + 18 * i
    s += [(P["sv_caddy"], (x, -1.7, 14)), (P["sv_lever"], (x, -1.7, 14)), (P["sv_latch"], (x, -1.7, 14)), (P["sv_sled"], (x, 0, 14)), flat(f"{i:02}", 2.2, (x - 3.6, -3.95, 9.4), stand=True)]
s += [(box_me(63, 58, 1.2, MAT["STEEL"], .3), (74, 38, 34)), (box_me(34, 20, .2, MAT["LABEL"], .05), (70, 36, 35.2)), flat("AIR IN", 5, (70, 36, 35.4), M("ink_dark"))]
s += [(box_me(150, 1.6, 30, MAT["PCB"], .1), (-34, 71.5, 3)), (box_me(150, 60, 1, MAT["DARK_STEEL"], .2), (-34, 36, 25))]
s += [(box_me(1.2, 44, .9, MAT["DARK_STEEL"], .3), (-97 + 18 * i + 9, 36, 25.9)) for i in range(7)] + [(box_me(9, 3, .1, MAT["LABEL"], 0), (-97 + 18 * i, 22, 26)) for i in range(8)]
s += [flat(f"DRIVE {i:02}", 1.7, (-97 + 18 * i, 22, 26.15), M("ink_dark")) for i in range(8)] + [(box_me(26, 12, .1, MAT["BLACK"], 0), (-34, 46, 26.9)), flat("MINDPROS", 4, (-34, 46, 27.05))]
s += [(cyl_me(1.6, .6, MAT["DARK_STEEL"], 24, .2), (-100 + 22 * i, y, 26)) for i in range(7) for y in (12, 60)]
for i in range(5):                                                      # fans
    c = (-88 + 44 * i, 88, 20.4)
    s += [(P[n], c) for n in ("sv_fan_frame", "sv_fan_spokes", "sv_fan_hub", "sv_fan_tab")] + [(rotor, c), flat(f"FAN {i + 1}", 2.6, (c[0] - 13, 88, 39.5))]
for k, x in enumerate((-51, 51)):                                       # processors and memory
    s += [(box_me(66, 78, 2.4, MAT["BLACK"], .4), (x, 172, Z))] + [(P[n], (x, 172, Z + 2.2)) for n in ("sv_sink_base", "sv_sink_fins", "sv_sink_pipes", "sv_sink_screws")]
    s += [(P["sv_choke"], (x - 24 + 9.6 * i, y, Z)) for i in range(6) for y in (120, 222)]
    s += [flat(f"PROCESSOR {k + 1}", 3, (x, 128.6, Z + .02))]
slots = [q * (2.4 + 4.4 * i) for q in (-1, 1) for i in range(4)] + [q * (87 + 4.4 * i) for q in (-1, 1) for i in range(4)]
for x in slots:
    s += [(P[n], (x, 172, Z)) for n in ("sv_dimm", "sv_dimm_chips", "sv_dimm_slot", "sv_dimm_latch")]
    s += [(box_me(.2, 22, 6, MAT["LABEL"], 0), (x + 1.42, 172, Z + 11.5))]
s += [(P["sv_cap"], (-112 + 8.3 * i, 107.5, Z)) for i in range(28)]
for i, x in enumerate((-96, -50)):                                      # power supplies
    s += [(P["sv_psu"], (x, 278, 20.3)), (P["sv_psu_label"], (x, 278, 20.3)), flat("POWER " + "AB"[i], 4.6, (x, 266, 39.2), M("ink_dark"))]
    s += [(turned(cyl_me(13, 1, MAT["BLACK"], 64, .2), "X", 90), (x, 322.4, 20))]
s += [(P["sv_power_socket"], (-14, y, Z)) for y in (238, 254)] + [(P["sv_chip_sink"], (93, 262, Z)), (P["sv_battery"], (14, 238, Z))]
for i, x in enumerate((8, 32, 60)):                                     # card slots, two of them filled
    s += [(P["sv_card_slot"], (x, 286, Z))]
    if i:
        s += [(box_me(1.4, 84, 27, MAT["PCB"], .1), (x, 280, Z + 3)), (box_me(7, 44, 18, MAT["ACCENT" if i == 2 else "ALU"], .4), (x + 4.2, 286, Z + 9))]
        s += [(box_me(1, 42, 16, MAT["ALU"], 0), (x + 8 + 1.5 * j, 286, Z + 10)) for j in range(4)] + [(res if j % 3 else cer, (x + 1, 244 + j * 1.9, Z + 10 + (j % 2) * 6), 90) for j in range(9)]
s += [(P["sv_net_port"], (x, 317, 14.2)) for x in (62, 94)]
taken = [(x - 36, 128, x + 36, 214) for x in (-51, 51)] + [(-120, 114, 120, 126.5), (-120, 100, 120, 112), (-18, 128, 18, 214), (83, 128, 104, 214), (-104, 128, -83, 214), (-80, 217, 80, 226), (-24, 232, -4, 260), (75, 245, 111, 280), (5, 229, 23, 247)] + [(x - 4, 236, x + 15, 322) for x in (8, 32, 60)] + [(54, 306, 102, 322)]
s += scatter(zones, list(taken), 420, Z)
tr, ends = bundles([(-115, 102, 115, 224), (-22, 228, 115, 320)], 90)
s += [(ribbons(tr, Z + .03, .34, MAT["TRACE"]), (0, 0, 0)), (dots(ends, Z + .05, .42, MAT["GOLD"]), (0, 0, 0))]
s += [flat("MEMORY", 3, (0, 220.5, Z + .02)), flat("MINDPROS", 4.6, (93, 232, Z + .02))]
for i in range(6):                                                      # drive cable along the right wall
    t = tube("c", [(108, 236, 10 + 2 * i), (111, 226, 9 + 3.4 * i), (113.2, 205, 9 + 3.6 * i), (113.2, 120, 9 + 3.6 * i), (113.2, 92, 9 + 3.6 * i), (111, 76, 9 + 3.6 * i), (100, 73, 9 + 3.4 * i)], 1.35, M("cable_blue") if i in (2, 3) else M("cable"))
    s.append((bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())), (0, 0, 0)))
for i in range(8):                                                      # supply to the board
    t = tube("p", [(-28, 240 + 2.6 * i, 26), (-22, 240 + 2.6 * i, 25), (-15.5 + (i % 2) * 3, 238 + 2.3 * i, 21), (-15.5 + (i % 2) * 3, 238 + 2.3 * i, 12)], 1.1, M("cable_amber") if i in (1, 5) else M("cable"))
    s.append((bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())), (0, 0, 0)))
keep("SRV_unit", s)
keep("SRV_drive_leds", [(cyl_me(.62, .5, glow(), 20, .1, axis="y"), (-97 + 18 * i + 4.6, -3.5, 20.9)) for i in range(8)])

# ---------------------------------------------------------------- CAB-01: pieces only, detail.py stacks them
post = [(P["cb_post"], (0, 0, 0))] + [(P["cb_washer"], (-2, -6.2, 23.5)), (P["cb_screw"], (-2, -7.2, 23.5)), (P["cb_nut"], (-2, 7, 23.5))]
keep("CAB_post_R", post)
keep("CAB_post_L", [(flipped(m), (-a[0], a[1], a[2])) for m, a in post])
top = [(P["cb_top"], (0, 167, 0)), (P["cb_brush_frame"], (0, 289, 14)), (P["cb_brush"], (0, 289, 13)), flat("MINDPROS", 5.2, (0, -10.05, 7), stand=True)]
for x in (-62, 62):
    top += [(P["cb_grille"], (x, 177, 13.4)), (P["cb_grille_ring"], (x, 177, 14.1)), (cyl_me(6, 1.2, MAT["DARK_STEEL"], 48, .3), (x, 177, 13.6))]
top += [(P["cb_bolt"], (x, y, 15)) for x in (-126, 126) for y in (4, 330)]
keep("CAB_top", top)
keep("CAB_base", [(P["cb_base"], (0, 167, 0))] + [(P["cb_foot"], (x, y, 0)) for x in (-118, 118) for y in (12, 322)])
keep("CAB_latch", [P["cb_latch"], (P["cb_latch_key"], (.8, 0, 0))])
keep("CAB_rail", [P["cb_rail"]])

# ---------------------------------------------------------------- MON-07
keep("MON_foot", [P["mn_foot"], P["mn_foot_pad"], (P["mn_neck_seat"], (0, 12, -1.4))])
keep("MON_hinge", [(P[n], (0, 5.5, 0)) for n in ("mn_hinge", "mn_barrel", "mn_hinge_cap")] + [(P["mn_plate"], (0, 0, 0))] + [(turned(cyl_me(3, 1.4, MAT["STEEL"], 32, .3), "X", 90), (31 * a, 1.4, 31 * b)) for a in (-1, 1) for b in (-1, 1)])
keep("MON_ring", [P["mn_cable_ring"]])

# ---------------------------------------------------------------- CHIP-01, 100 mm wide
c = [P[n] for n in ("ch_board", "ch_edge", "ch_frame", "ch_frame_pins", "ch_base", "ch_die", "ch_glue", "ch_pads")]
c += [(P["ch_stack"], (sx * 29.6, -19.8 + 13.2 * i, 3.3 + .85)) for sx in (-1, 1) for i in range(4)]
c += [flat(f"M{i + 1 + (4 if sx > 0 else 0)}", 2.6, (sx * 29.6, -19.8 + 13.2 * i, 5.02)) for sx in (-1, 1) for i in range(4)]
cap = lambda x, y, tz=0: [(P["ch_cap"], (x, y, 3), tz), (P["ch_cap_end"], (x, y, 3), tz)]
for i in range(25):
    for y in (30.2, 32.2):
        c += cap(-32.4 + 2.7 * i, y) + cap(-32.4 + 2.7 * i, -y)
    if abs(-36 + 3 * i) > 4:
        for q in (-1, 1):
            c += cap(-36 + 3 * i, q * 47) + cap(q * 47, -36 + 3 * i, 90)
u = -22.2                                                               # the blocks that shimmer on a polished die
tiles = []
while u < 21.5:
    w, v = R.uniform(2.2, 6.4), -23.2
    w = min(w, 22.2 - u)
    while v < 22.5:
        h = min(R.uniform(1.8, 8), 23.2 - v)
        if not (u + w > -19.2 and u < 19.2 and v + h > -9.2 and v < 9.2) and w > .6 and h > .6:
            tiles.append((box_me(w - .3, h - .3, .03, MAT["SILICON_DARK" if R.random() < .4 else "SILICON"], 0), (u + w / 2, v + h / 2, 5.0)))
        v += h
    u += w
c += tiles + [(ribbons([[(-18.5, -8.5), (18.5, -8.5), (18.5, 8.5), (-18.5, 8.5), (-18.5, -8.5)]], 5.03, .3, MAT["ALU"]), (0, 0, 0))]
tri = prism_me([(-47.5, -41), (-47.5, -44), (-44.5, -44)], .1, MAT["GOLD"], 0, 2.6)
c += [tri, flat("MINDPROS  AI-01", 2.5, (-22, -40.2, 5.02), M("ink_dark")), flat("0304-1225", 2.5, (24, -40.2, 5.02), M("ink_dark"), bold=False)]
grid = [(box_me(.62, .62, .05, M("ink_dark"), 0), (30 + (i % 9) * .62, 37.4 + (i // 9) * .62, 5)) for i in range(81) if i % 9 == 0 or i // 9 == 0 or R.random() < .5]
keep("CHIP_unit", c + grid)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
OUT.parent.mkdir(exist_ok=True)
if OUT.exists():
    OUT.unlink()                                                        # still the first draft of this version
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
print("SAVED", OUT)
