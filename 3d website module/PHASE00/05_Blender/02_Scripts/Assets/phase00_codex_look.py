"""AST-003 Codex Micro after REF-P00-03 (angled), REF-P00-04 (corner) and 02_codex.webp, which wins where they disagree.

New: milky layered clear body with soft lamps inside, low straight keycaps, hollow frosted trays with a violet centre,
clear switches on black frames, stabilisers, brighter deck with tiny contact dots, knurled screws.
Names, pivots, anchors, feet, USB port, knob and joystick stay.

blender -b <v043.blend> --factory-startup --python-exit-code 3 -P phase00_codex_look.py -- --out <v044.blend>
An existing --out file is never overwritten. Sizes in mm in the asset's own space.
"""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "phase00_items_detail.py").read_text(encoding="utf-8")
exec(compile(SRC[:SRC.index("# ================================================================== Codex Micro")], "items_detail_helpers", "exec"))   # shared helpers, reads --out

R = "AST_003_Codex_Micro"
H = 8.4                                                    # keycap height
CAP0 = 27.0                                                # underside level of the caps
BODY_TOP = 21.3
GLOW = 4.0                                                 # colours and glow are judged under the strong desk lights
BODY = (0.17, 0.25, 0.22)

rim = mat("MP_Codex_Rim_Frosted", BODY, 0.34, trans=0.50, emit=(0.04, 0.80, 0.38), power=GLOW, glow=True, spec=0.45, ior=1.40, grain=0.10, scale=1500)
deck = mat("MP_Codex_Deck", (0.20, 0.205, 0.215), 0.40, spec=0.45, grain=0.12, scale=1800)
white = mat("MP_Codex_Cap_White", (0.43, 0.44, 0.45), 0.46, spec=0.4, grain=0.10, scale=1600)
frost = mat("MP_Codex_Cap_Frosted", (0.50, 0.50, 0.53), 0.34, trans=0.84, spec=0.5, ior=1.35)
lit = mat("MP_Codex_Cap_Lit", (0.25, 0.62, 0.52), 0.28, trans=0.8, emit=(0.0, 0.72, 0.62), power=3.0, glow=True, ior=1.35)
stem = mat("MP_Codex_Stem_Blue", (0.10, 0.10, 0.42), 0.5, emit=(0.10, 0.10, 0.50), power=0.55)
clear = mat("MP_Codex_Switch_Clear", (0.86, 0.87, 0.88), 0.12, trans=0.92, spec=0.5, ior=1.45)
frame = mat("MP_Codex_Switch_Frame", (0.012, 0.012, 0.013), 0.45)


def paint(me, fn):
    at = me.attributes.get("glow") or me.attributes.new("glow", "FLOAT", "POINT")
    for v, d in zip(me.vertices, at.data):
        d.value = fn(*v.co)
    return me


# ---- body: thick lower layer, bevelled shoulder, flat top
def E(inset, r, z):
    return ring(60.95 - inset, 60.95 - inset, r, 14, 48), z


rows = [E(3.2, 17, 1.5), E(1.3, 18.8, 1.9), E(0.35, 19.8, 2.8)] + [E(0, 20, 3.6 + i * 0.95) for i in range(11)]
rows += [E(0.12, 19.9, 13.4), E(0.5, 19.6, 13.7), E(1.25, 19, 13.9), E(1.45, 18.8, 14.2), E(1.5, 18.8, 15.4), E(1.55, 18.7, 16.9), E(1.75, 18.5, 17.2)]
rows += [E(1.75 + 1.75 * k, 18.5 - 1.6 * k, 17.2 + (BODY_TOP - 17.5) * k) for k in (.25, .5, .75, 1)]
rows += [E(3.8, 16.6, BODY_TOP - 0.06)] + [E(i, 16.4 - (i - 4.4) * 1.75, BODY_TOP) for i in (4.4, 5.6, 6.8, 8.0, 8.9)] + [E(9.3, 7.4, BODY_TOP - 0.4), E(9.45, 7, 17), E(9.5, 7, 3.0)]
base = loft(rows, cap0=True, cap1=True, deg=22)


def lamp(x, y, z):
    """Soft lamps inside: (position along the edge, width, height, spread, strength) per side."""
    ax, ay = abs(x), abs(y)
    out = 0.03
    if ay >= ax:
        u = x
        front = [(-37, 9, 5.6, 2.6, 1.0), (-17, 8, 9.4, 2.0, .45), (2, 9, 4.8, 2.0, .40), (30, 11, 6.2, 2.8, 1.0), (47, 6, 10.5, 2.0, .45), (-6, 15, 18.8, 1.4, .60), (30, 10, 18.6, 1.4, .45), (-42, 7, 18.6, 1.3, .30)]
        sides = front if y < 0 else [(10, 24, 8, 4, .7), (12, 22, 18.6, 1.6, .4)]
    else:
        u = y
        sides = [(-34, 8, 6.0, 2.6, .90), (-12, 10, 9.6, 2.2, .50), (10, 11, 6.0, 2.8, .95), (36, 9, 10.0, 2.4, .45), (-18, 13, 18.7, 1.4, .55), (20, 12, 18.6, 1.4, .40)]
    for c, w, zc, s, k in sides:
        out += k * math.exp(-((u - c) / w) ** 2) * math.exp(-((z - zc) / s) ** 2)
    if z > BODY_TOP - 0.2:                                 # top face: light gathers along the deck edge
        m = max(ax, ay)
        out = 0.07 + .60 * math.exp(-((m - 51.6) / 2.6) ** 2) * sum(k * math.exp(-((u - c) / w) ** 2) for c, w, k in (((2, 24, 1.0),) if ay >= ax and y < 0 else ((-4, 22, 1.0),) if ax > ay else ((14, 26, .5),)))
    return out


put(R, "AST_003_codex_base", paint(base, lamp), rim)
O["AST_003_codex_plate"].data.materials[0] = deck

# ---- keycaps
def cap(hw):
    x = hw - 10.1
    f = lambda i, r, z: (ring(hw - i, 10.1 - i, r, 16), z)
    g = lambda rad, z: (ring(x + rad, rad, rad, 16), z)
    return loft([f(1.2, 3.4, 0.9), f(1.0, 3.6, 0.2), f(0.35, 4.1, 0.2), f(0.08, 4.4, 0.45), f(0, 4.5, 0.9), f(0.28, 4.5, H - 1.5), f(0.42, 4.4, H - 0.95), f(0.72, 4.2, H - 0.4), f(1.15, 3.9, H - 0.1), f(1.6, 3.6, H),
                 g(7.85, H), g(7.65, H - 0.06), g(7.2, H - 0.26), g(6.2, H - 0.55), g(4.8, H - 0.80), g(3.0, H - 0.98), g(1.0, H - 1.05)], cap0=True, deg=50)


def tray():
    f = lambda i, r, z: (ring(10.0 - i, 10.0 - i, r, 16), z)
    g = lambda rad, z: (ring(rad, rad, rad, 16), z)
    fl = H - 3.4
    return loft([g(2.0, fl - 1.0), g(5.0, fl - 1.0), f(2.7, 2.6, fl - 1.0), f(2.2, 2.9, fl - 1.6), f(1.7, 3.2, 0.2), f(0.35, 4.0, 0.2), f(0.05, 4.3, 0.5), f(0, 4.4, 1.0), f(0.3, 4.4, H - 1.3), f(0.45, 4.3, H - 0.6), f(0.8, 4.1, H - 0.15),
                 f(1.2, 3.8, H), f(1.6, 3.5, H), f(2.0, 3.2, H - 0.2), f(2.2, 3.0, H - 0.8), f(2.5, 2.9, fl + 0.5), f(3.0, 2.7, fl), g(5.6, fl), g(4.2, fl), g(3.4, fl), g(1.0, fl)], cap0=True, deg=40)


m1, m2, mt, ml = cap(10.1), cap(20.9), tray(), tray()
top = H - 3.4
paint(ml, lambda x, y, z: (.95 if y > 0 else .55) * (1 if math.hypot(x, y) > 3.9 else 0) if abs(z - top) < .05 and max(abs(x), abs(y)) < 7.6 else .16 if z > 2 else .30)
for n, me, mm in (("codex_cap_white_v3", m1, white), ("codex_cap_wide_v3", m2, white), ("codex_cap_clear_v3", mt, frost), ("codex_cap_lit_v3", ml, lit)):
    me.name = n
    me.materials.append(mm)
    me.transform(MM)


head = lambda x, y, dx, dy: ([(x - dx * 1.9, y), (x, y), (x, y - dy * 1.9)], False)
ICONS = {"K_R3C1": [([(0.95, 2.75), (0.35, 0.75), (2.55, 0.75), (-0.95, -2.75), (-0.35, -0.75), (-2.55, -0.75)], True)],
         "K_R3C2": [(circ(0, 0, 2.65), True), ([(-1.15, 0.05), (-0.35, -0.95), (1.2, 0.95)], False)],
         "K_R3C3": [(circ(0, 0, 2.65), True), ([(-0.9, -0.9), (0.9, 0.9)], False), ([(-0.9, 0.9), (0.9, -0.9)], False)],
         "K_R3C4": [([(-2.6, 0), (-0.2, 0), (2.4, 2.5)], False), ([(0.75, -0.85), (2.4, -2.5)], False), head(2.4, 2.5, 1, 1), head(2.4, -2.5, 1, -1)],
         "K_R4C23": [(ring(1.15, 1.75, 1.15, 8), True), (circ(0, -0.1, 2.15, 24, 190, 350), False), ([(0, -2.3), (0, -3.0)], False), ([(-0.8, -3.0), (0.8, -3.0)], False)],
         "K_R4C4": [(ring(2.7, 2.4, 1.0, 6), True), ([(-1.3, 0.8), (-0.5, 0.1), (-1.3, -0.6)], False), ([(0.1, -0.7), (1.3, -0.7)], False)]}


def tag(me, i):
    me.polygons.foreach_set("material_index", [i] * len(me.polygons))
    return me


def switch(cx, cy, wide):
    q = lambda hw, r, z: (ring(hw, hw, r, 4), z)
    parts = [tag(moved(loft([q(7.8, .9, 22.0), q(7.8, .9, 22.8), q(7.6, .8, 23.0), q(6.9, .7, 23.0), q(6.9, .7, 23.3)], cap0=True), (cx, cy, 0)), 0)]
    parts += [tag(box((cx + a - .8, cy + s * 7.8 - .5, 22.0), (cx + a + .8, cy + s * 7.8 + .5, 23.5), .15), 0) for a in (-5.6, 5.6) for s in (-1, 1)]
    parts.append(tag(moved(loft([q(6.75, .8, 23.3), q(6.6, .8, 24.6), q(6.0, .8, 24.8), q(5.6, .8, 26.6), q(5.3, .7, 26.8), q(3.2, .6, 26.8)], cap0=True), (cx, cy, 0)), 1))
    parts += [tag(box((cx + a - 1.1, cy + s * 6.55 - .35, 23.4), (cx + a + 1.1, cy + s * 6.55 + .35, 25.2), .12), 1) for a in (-3.4, 0, 3.4) for s in (-1, 1)]
    if wide:
        parts += [tag(box((cx + a - 1.7, cy - 5.5, 22.0), (cx + a + 1.7, cy + 5.5, 26.6), .3), 0) for a in (-13.5, 13.5)]
    bm = bmesh.new()
    for me in parts:
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    return smooth(me, 35)


def place(name, me, mats):
    keep = [p.material_index for p in me.polygons]
    ob = put(R, name, me, mats)
    ob.data.polygons.foreach_set("material_index", keep)


for o in list(O[R].children_recursive):
    n = o.name
    if n.startswith("AST_003_Keycap_"):
        k = n[15:]
        o.data = ml if k == "K_R1C2" else mt if k.startswith(("K_R1", "K_R2")) else m2 if k == "K_R4C23" else m1
        o["mp_look"] = "phase00_codex_look.py"
    elif n.startswith("AST_003_Icon_"):
        me = moved(strokes(ICONS[n[13:]], 0.56), (0, 0, H - 0.98))
        me.materials.append(INK)
        me.transform(MM)
        o.data = me
    elif n.startswith(("AST_003_Switch_", "AST_003_Stem_")):
        kind, k = n.split("_")[2], n.split("_", 3)[3]
        c = O[R].matrix_world.inverted() @ O["AST_003_Keycap_" + k].matrix_world.translation * 1000
        if kind == "Switch":
            place(n, switch(c.x, c.y, k == "K_R4C23"), [frame, clear])
        else:
            hi = CAP0 + top - 1.15 if k.startswith(("K_R1", "K_R2")) else 30.0
            put(R, n, moved(lathe([(0, 26.8), (2.7, 26.8), (3.6, hi - .5), (3.6, hi - .1), (3.4, hi), (2.0, hi), (1.7, hi - .35), (0, hi - .35)], 48, "Z"), (c.x, c.y, 0)), stem if k.startswith(("K_R1", "K_R2")) else clear)

# ---- screws with a knurled head, contact dots on the deck
c96 = circ(0, 0, 1, 96)


def hx(r):
    out = []
    for i in range(96):
        t = TAU * i / 96
        k = math.cos(math.pi / 6) / math.cos((t % (math.pi / 3)) - math.pi / 6)
        out.append((r * k * math.cos(t), r * k * math.sin(t)))
    return out


sc = lambda r: [(x * r, y * r) for x, y in c96]
kn = lambda r: [(x * (r - .10 * (i // 2 % 2)), y * (r - .10 * (i // 2 % 2))) for i, (x, y) in enumerate(c96)]
put(R, "AST_003_codex_screws", join(*[moved(loft([(sc(2.75), 22.0), (kn(2.95), 22.25), (kn(2.95), 24.4), (sc(2.72), 24.7), (sc(2.35), 24.95), (sc(1.95), 24.95), (hx(1.7), 24.8), (hx(1.6), 23.2)], deg=25), (x, y, 0))
                                     for x, y in ((-44.5, 45), (44.5, 45), (-44.5, -41), (44.5, -41))]), BLACK)
DOTS = ((676, 1493), (708, 1510), (1168, 1524), (1180, 1524), (1192, 1524), (1213, 1513), (1110, 1556), (1120, 1558), (1244, 1573), (1244, 1583), (1253, 1578), (1053, 1607), (501, 1240), (512, 1237), (612, 1249), (547, 1471))
put(R, "AST_003_codex_dots", join(*[moved(plate(circ(0, 0, .15, 12), [], .06, .01), ((x - 965) / 13.44, (976 - y) / 13.44, 22.03)) for x, y in DOTS]), INK, "AST_003_plate")

bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("CODEX saved", a.out)