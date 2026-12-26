"""LCG03 + LCG04 film: the other 26 detailed parts (library: build_more_parts.py): electronics, office things, work and control.
Millimetres, fronts face -y, origin at the bottom centre. Things of one size come from the library; things of many sizes are built here."""
from detail import *

MORE = HERE / "Parts" / "LCG0304_more_parts_v001.blend"


def piece(name):
    if name not in bpy.data.meshes:
        with bpy.data.libraries.load(str(MORE)) as (src, dst):
            dst.meshes = [m for m in src.meshes if m.split("_")[0] in ("HW", "LP", "PCB", "FAN", "PSU", "PLUG", "NET", "SYS", "CLIP", "SCAN", "DRAW", "CAR", "POST", "DOCK", "LOCK", "BTN", "DIAL", "CLAMP")]
    return bpy.data.meshes[name]


def screws(spots, z, k=1.):
    me = piece("HW_screw")
    if k != 1:
        me = me.copy()
        me.transform(Matrix.Scale(k, 4))
    return [(me, (x, y, z)) for x, y in spots]


def four(x, y, cx=0, cy=0):
    return [(cx + a * x, cy + b * y) for a in (-1, 1) for b in (-1, 1)]


def circle(r, n=64, x=0, y=0):
    return [(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n)) for i in range(n)]


def upward(me):
    """A plate drawn in (x, y), stood up: y becomes height."""
    me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return me


def lathe(profile, m, n=96):
    """A turned body from (radius, height) points, bottom to top."""
    bm = bmesh.new()
    g = [[bm.verts.new(Vector((r * math.cos(a * 2 * math.pi / n), r * math.sin(a * 2 * math.pi / n), z)) * MM) for a in range(n)] for r, z in profile]
    for a, b in zip(g, g[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(g[0][::-1])
    bm.faces.new(g[-1])
    return mesh(bm, m)


# ---------------------------------------------------------------- plates, signs, cards
def deck_me(w, d, h, r=8, fix=True):
    """A machined plate: dark edge, inlaid top, bright line round it, socket screws in the corners."""
    p = [(prism_me(rr(w, d, r), h - .7, M("dark_steel"), min(1.2, h * .2)), (0, 0, 0)), (prism_me(rr(w - 5, d - 5, max(1, r - 2.5)), .8, M("shell"), .3), (0, 0, h - .8)),
         (prism_me(rr(w - 12, d - 12, max(1, r - 6)), .08, M("alu"), 0, holes=[rr(w - 13, d - 13, max(.6, r - 6.5))]), (0, 0, h - .06))]
    if fix:
        p += screws(four(w / 2 - 14, d / 2 - 14), h, 1 if min(w, d) > 120 else .7)
    return p


def deck(w, d, h, r=8, parent=None, at=(0, 0, 0), turn=(0, 0, 0), fix=True):
    return join("deck", deck_me(w, d, h, r, fix), parent, at, turn)


def label(s, size=6, w=None, parent=None, at=(0, 0, 0), h=None, stand=True, feet=None):
    """A name sign: plate in a metal frame with two screws. One that stands on the floor gets feet."""
    w = w or len(s) * size * .66 + size * 1.6
    h = h or size * 1.9
    e = empty("label", parent, at, (90, 0, 0) if stand else (0, 0, 0))
    p = [(box_me(w, h, 1, M("matte"), .2), (0, 0, 0))]
    if h >= 20:
        p = [(prism_me(rr(w, h, 2), 1, M("matte"), .2), (0, 0, 0)), (prism_me(rr(w + 2.4, h + 2.4, 3), 2.8, M("alu"), .5, -1.3, [rr(w - .2, h - .2, 1.9)]), (0, 0, 0)), (prism_me(rr(w + 1.6, h + 1.6, 2.6), 1.4, M("dark_steel"), .2, -1.4), (0, 0, 0))]
        if len(s) * size * .68 < w - 18:
            p += screws(((-w / 2 + 5, 0), (w / 2 - 5, 0)), 1, .6)
        if feet or feet is None and parent is None and stand and at[2] - h / 2 < 3:
            for x in (-w * .36, w * .36):
                p += [(box_me(12, 2, 14, M("dark_steel"), .5), (x, -h / 2 + 1.2, -14)), (box_me(12, h * .6, 2, M("dark_steel"), .5), (x, -h / 2 + h * .3, -3))]
    join("plate", p, e)
    text(s, size, M("ink"), e, (0, 0, 1.02))
    return e


def printed(file, w, h, back=None, t=1.4):
    """A printed card in a thin metal holder with rivets; the back carries a second print."""
    e = empty("card")
    p = [(prism_me(rr(w + 2, h + 2, 3), t, M("white"), .2, -t / 2), (0, 0, 0)), (prism_me(rr(w + 8, h + 8, 6), 3.2, M("alu"), .7, -1.6, [rr(w, h, 2.6)]), (0, 0, 0))]
    dot = cyl_me(1, 3.7, M("dark_steel"), 20, .2, -1.85)
    join("body", p + [(dot, (x, y, 0)) for x, y in four(w / 2 + .9, h / 2 + .9)], e)
    obj("front", sheet_me(w, h, picture(file, 0, .45)), None, e, (0, 0, t / 2 + .05))
    if back:
        obj("rear", sheet_me(w, h, picture(back, 0, .45)), None, e, (0, 0, -t / 2 - .05), (180, 0, 0))
    return e


def upright(file, w=150, h=194, at=(0, 0, 0), tz=0):
    """A sheet in a frame that leans on a small metal stand."""
    e = empty("up", None, at, (0, 0, tz))
    b = w * .8
    join("foot", deck_me(b, 76, 6, 6) + [(box_me(b, 9, 7, M("alu"), 1.4), (0, -13, 5.6)), (box_me(b - 6, 3.4, 4, M("rubber"), .5), (0, -10, 9.6))] + [(box_me(9, 5, h * .62, M("dark_steel"), 1.2), (x, 25, 5.6)) for x in (-b * .3, b * .3)] + [(cyl_me(4, 13, M("steel"), 32, .6, axis="x"), (x - 6.5, 25, h * .62 + 4)) for x in (-b * .3, b * .3)], e)
    s = empty("lean", e, (0, -8, 8 + h / 2 * .97), (76, 0, 0))
    join("b", [(prism_me(rr(w + 4, h + 4, 3), 2, M("white"), .4, -2.1), (0, 0, 0)), (prism_me(rr(w + 9, h + 9, 5), 3.4, M("alu"), .8, -2.9, [rr(w + 1, h + 1, 2)]), (0, 0, 0)), (prism_me(rr(w + 6, h + 6, 4), 1.2, M("shell"), .3, -3.2), (0, 0, 0)),
               (box_me(w * .36, 9, 5, M("steel"), 1.2), (0, h / 2 + 1.5, -2.6)), (box_me(w * .36 - 8, 3, .6, M("black"), .2), (0, h / 2 + 1.5, 2.3))], s)
    obj("p", sheet_me(w, h, picture(file, 0, .6)), None, s, (0, 0, .1))
    return e


def letter_tray(w, d, h, front=False, name="tray", at=(0, 0, 0)):
    """An open metal letter tray: slotted floor and walls, a round rim, feet."""
    n = max(3, round((w - 40) / 26))
    slots = [rr(9, d * .3, 4.4, (i - (n - 1) / 2) * 26, s * d * .2, 4) for i in range(n) for s in (-1, 1)]
    st, al = M("shell"), M("alu")
    p = [(prism_me(rr(w, d, 5), 1.8, st, .4, 2.6, slots), (0, 0, 0)), (box_me(w - 12, d - 12, .3, M("black"), 0), (0, 0, 2))]
    wall = lambda L: [rr(12, h * .32, h * .15, x, h * .42, 4) for x in ((i - (int(L / 22) - 1) / 2) * 22 for i in range(int(L / 22) - 1))]
    side = lambda L: prism_me([(-L / 2, 0), (L / 2, 0), (L / 2, h), (-L / 2, h)], 1.4, st, .3, 0, wall(L - 14))
    p += [(upward(side(w - 6)), (0, d / 2, 3))]
    for s in (-1, 1):
        p.append((upward(side(d - 6)), (s * (w / 2 - (.7 if s > 0 else .7)), 0, 3), 90))
    p += [(box_me(w * .56, 1.4, h * .45, st, .4), (0, -d / 2 + .8, 3))] if front else []
    p += [(cyl_me(5, 2.8, M("rubber"), 32, .4), (x, y, 0)) for x, y in four(w / 2 - 14, d / 2 - 14)]
    o = join(name, p, None, at)
    z = h + 3.4
    a, b = w / 2 - .6, d / 2 - .4
    tube("rim", [(-a, -b, 4), (-a, -b + 3, z * .6), (-a, -b + 10, z), (-a, 0, z), (-a, b - 8, z), (-a + 2.4, b - 2.4, z), (-a + 8, b, z), (0, b, z), (a - 8, b, z), (a - 2.4, b - 2.4, z), (a, b - 8, z), (a, 0, z), (a, -b + 10, z), (a, -b + 3, z * .6), (a, -b, 4)], 1.7, al, o)
    return o


# ---------------------------------------------------------------- electronics
def laptop(w=300, d=205, file="app"):
    """Root, lid (turn about its hinge) and picture."""
    base = obj("base", piece("LP_base"))
    lid = empty("lid", base, (0, d / 2 - 3, 11))
    join("cover", [(prism_me(rr(w, d, 9), 5, M("graphite"), 1.4), (0, 0, 0)), text_logo(9, 5.02)], lid, (0, -d / 2 + 3, 0))
    f = empty("face", lid, (0, -d / 2 + 3, -.1), (180, 0, 0))
    join("glass", [(prism_me(rr(w - 5, d - 5, 7), .3, M("black"), .1), (0, 0, 0)), (prism_me(rr(w - 3, d - 3, 8), .6, M("rubber"), .2, 0, [rr(w - 6, d - 6, 6.6)]), (0, 0, 0)), (cyl_me(1.4, .1, M("dark_steel"), 32, 0), (0, d / 2 - 5.4, .3)), (cyl_me(.7, .1, M("steel"), 24, 0), (0, d / 2 - 5.4, .36)),
                   (text_me("MINDPROS", 3.6, M("ink"), thick=.02), (0, -d / 2 + 5.6, .33))], f)
    pic = tint(obj("pic", sheet_me(w - 16, d - 18, picture(file, 3)), None, f, (0, 0, .4)), WHITE, 0)
    return base, lid, pic


def text_logo(size, z, y=0):
    return (text_me("MINDPROS", size, M("alu"), thick=.03), (0, y, z))


def fan_panel(parent=None, at=(0, 0, 0)):
    """Five fans in a panel of server height. Returns the root and the rotors, which turn about y."""
    e = empty("fanpanel", parent, at)
    obj("panel", piece("FAN_panel"), None, e)
    return e, [obj("rotor", piece("FAN_rotor"), None, e, (-84 + 42 * k, 9, 22)) for k in range(5)]


def power_unit(name, at):
    e = empty("power", None, at)
    obj("unit", piece("PSU_unit"), None, e)
    label(name, 13, 104, e, (0, -27.2, 13.4), 18)
    return e, lamp(96, 1.2, 1.4, e, (0, -28.6, 26), MINT, 1)


def network(points, colour="cable_blue"):
    """A network cable between two ports in fronts that face -y. points[0] and points[-1] are the ports."""
    a, b = points[0], points[-1]
    for p in (a, b):
        obj("port", piece("NET_port"), None, None, p)
    plugs = [obj("plug", piece("NET_plug"), None, None, p) for p in (a, b)]
    end = lambda p, y: (p[0], p[1] - y, p[2] - .6)
    return tube("net", [end(a, 22), end(a, 32)] + points[1:-1] + [end(b, 32), end(b, 22)], 2.1, M(colour), None, 28), plugs


def socket_me(size, z=0):
    """A chip socket: raised frame, lever and rows of gold contacts."""
    a = size / 2
    al, bk = M("dark_steel"), M("black")
    n = 16
    q = size * .82 / n
    pin = box_me(q * .5, q * .5, .25, M("gold"), 0)
    p = [(prism_me(rr(size + 8, size + 8, 3), 1.2, bk, .2), (0, 0, z)), (prism_me(rr(size + 10, size + 10, 4), 2.6, al, .6, 0, [rr(size + 2, size + 2, 1.6)]), (0, 0, z))]
    p += [(pin, ((i - (n - 1) / 2) * q, (j - (n - 1) / 2) * q, z + 1.15)) for i in range(n) for j in range(n)]
    p += [(cyl_me(1, size * .8, M("steel"), 24, .2, axis="y"), (a + 6.6, size * .4, z + 2.6)), (box_me(6, 5, 2.4, M("steel"), .6), (a + 7.6, -size * .4, z + 1.6))]
    return p


def flow(names, step=118, w=100, chip=1):
    """Stations on one rail. Returns the root, the lamps and the place of every station. The AI station is an empty chip socket."""
    e = empty("flow")
    n = len(names)
    L = step * n + 20
    al, gr, bk = M("alu"), M("graphite"), M("black")
    p = deck_me(L, 120, 10, 10) + [(box_me(L - 44, 3, 2.2, al, .5), (0, 46, 10)), (box_me(L - 44, 5, .5, bk, .1), (0, 51.5, 10))]
    p += [(box_me(1, 3, .3, M("gold"), 0), (-L / 2 + 26 + i * 4, 51.5, 10.4)) for i in range(int((L - 50) / 4))]
    ls = []
    for i, s in enumerate(names):
        x = (i - (n - 1) / 2) * step
        ai = i == chip
        p += [(prism_me(rr(w, 72, 5), 7.2, M("dark_steel"), 1), (x, 6, 10)), (prism_me(rr(w - 5, 67, 3), .9, gr, .3), (x, 6, 17.1))]
        p += [(m, (x + a, 6 + b, c), *t) for m, (a, b, c), *t in socket_me(60, 17.4)] if ai else [(prism_me(rr(w - 26, 44, 4), .5, bk, .15), (x, 6, 17.8)), (prism_me(rr(w - 24, 46, 5), .7, al, .15, 0, [rr(w - 27, 43, 3.6)]), (x, 6, 17.8))]
        p += screws(four(w / 2 - 5, 31, x, 6), 18, .6)
        p += [(box_me(8, 10, 5, bk, .8), (x + a, 45, 10)) for a in (-w * .3, w * .3)]
        if i < n - 1 and step - w > 6:                                   # contacts from one station to the next
            p += [(box_me(step - w + 2, 2, 1.2, M("gold"), .2), (x + step / 2, y, 14)) for y in (-10, -2, 6, 14, 22)]
        size = min(13, w * 1.2 / max(6, len(s)))
        lb = empty("lb", e, (x, -74, 1), (62, 0, 0))
        join("p", [(prism_me(rr(w, 22, 2), 1.4, M("matte"), .3), (0, 11, 0)), (prism_me(rr(w + 2, 24, 3), 2.2, al, .4, -.6, [rr(w - .4, 21.6, 1.8)]), (0, 11, 0)), (box_me(w * .5, 14, 1.4, M("dark_steel"), .3), (0, 11, -1.8))], lb)
        text(s, size, M("ink"), lb, (0, 11, 1.5))
        ls.append(lamp(w - 8, 1.6, 1.6, e, (x, -32.4, 17), COOL))
    join("rail", p, e)
    return e, ls, [(i - (n - 1) / 2) * step for i in range(n)]


# ---------------------------------------------------------------- office
def clipboard():
    """The desk of the contract: clipboard with a stack of pages, clip, and the rails of the scan bar. The top page belongs at z = 8.5."""
    join("desk", deck_me(330, 360, 5, 10) + [(prism_me(rr(222, 316, 9), 2.3, M("rubber"), .6), (-20, 0, 5)), (prism_me(rr(218, 312, 7), .7, M("graphite"), .2), (-20, 0, 7.3))]
         + [(box_me(217, 280, .16, M("paper"), 0), (-20 + dx, dy, 8 + i * .15), tz) for i, (dx, dy, tz) in enumerate(((1.2, -1, .5), (-1, .6, -.4), (.5, -.4, .2)))]
         + [(piece("CLIP_unit"), (-20, 146, 8))]
         + [(box_me(5, 344, 3.4, M("alu"), .7), (x, 0, 5)) for x in (-138.4, 98.4)] + [(box_me(9, 8, 7, M("dark_steel"), 1), (x, y, 5)) for x in (-138.4, 98.4) for y in (-172, 172)])


def scan_bar():
    """Light bar on two shoes; its lamp belongs at (0, 0, 0)."""
    al, ds = M("alu"), M("dark_steel")
    return join("scan", [(box_me(236, 11, 5, al, 1.2), (0, 5, 2.6)), (box_me(214, 7, 1, M("black"), .3), (0, 5, 7.3)), (text_me("MINDPROS", 3.6, M("ink"), thick=.03), (-86, 5, 8.32)), (box_me(230, 5, 3.4, ds, .6), (0, 7, -.6))]
                + [(box_me(13, 15, 15, ds, 1.6), (s * 118.4, 5, -8.4)) for s in (-1, 1)] + [(box_me(9, 19, 2.6, M("black"), .6), (s * 118.4, 5, -10.4)) for s in (-1, 1)]
                + screws([(s * 118.4, y) for s in (-1, 1) for y in (1.4, 8.6)], 6.6, .6))


def stamp_unit():
    """A hand stamp: rubber face, metal foot with a knurled ring, turned black handle."""
    al, bk = M("alu"), M("black")
    p = [lathe([(23.6, 0), (23.6, 1.6)], M("rubber")), lathe([(24.4, 1.4), (25, 2), (25, 5), (24.2, 5.6), (24.2, 6.4), (25, 7), (25, 12), (24.2, 13.4), (22, 14.8), (14, 17), (10.6, 19), (9.4, 22), (9, 27), (9, 34)], al),
         lathe([(10, 34), (11, 34.6), (11, 37.4), (10, 38)], M("gold")), lathe([(9, 38), (9.4, 41), (11, 47), (14, 54), (17.4, 62), (19, 69), (18.8, 76), (16.6, 82), (12.6, 86), (7, 88), (2, 88.6)], bk)]
    return join("stamp", p + [(box_me(1, .9, 3.6, M("dark_steel"), 0), (25 * math.cos(a), 25 * math.sin(a), 7.8), math.degrees(a)) for a in (i * math.pi / 36 for i in range(72))])


def seal_unit(r, word, size, h=1.2):
    """A gold seal: toothed wafer, blue centre, two rings, the brand round its edge and two ribbon ends."""
    e = empty("seal")
    g = M("gold")
    n = 40
    teeth = [((r + r * .07 * (i % 2)) * math.cos(i * math.pi / n), (r + r * .07 * (i % 2)) * math.sin(i * math.pi / n)) for i in range(2 * n)]
    ring = lambda a, b, t: prism_me(circle(a, 96), t, g, t * .3, 0, [circle(b, 96)])
    p = [(prism_me(teeth, h, g, h * .25), (0, 0, 0)), (ring(r * .97, r * .93, h * .3), (0, 0, h)), (ring(r * .72, r * .67, h * .4), (0, 0, h))]
    p.append((prism_me(circle(r * .672, 96), h * .2, M("blue"), .05), (0, 0, h)))
    for i, c in enumerate("MINDPROS * MINDPROS * "):
        a = math.pi / 2 - i * 2 * math.pi / 22
        p.append((text_me(c, r * .17, M("ink_dark"), thick=.04), (r * .825 * math.cos(a), r * .825 * math.sin(a), h + .05), math.degrees(a) - 90))
    for s in (-1, 1):                                                    # ribbon ends
        k = r * .4
        tail = prism_me([(-k / 2, 0), (k / 2, 0), (k / 2, -r * 1.75), (0, -r * 1.5), (-k / 2, -r * 1.75)], .35, M("blue"), .08)
        p.append((tail, (s * r * .22, 0, -.3 if s < 0 else -.1), s * 17))
    join("wafer", p, e)
    text(word, size, M("ink"), e, (0, 0, h * 1.2 + .03), thick=.05)
    return e


def archive(at):
    """An open file drawer, 300 x 250: slotted walls, name holder and pull on the front, two rails for the folders."""
    st = M("shell")
    slot = lambda x, z: rr(6, 34, 2.9, x, z, 4)
    side = lambda L, h, xs: upward(prism_me(rr(L, h, 3, 0, h / 2), 3, st, .8, 0, [slot(x, h * .5) for x in xs]))
    p = [(box_me(300, 250, 6, st, 1.4), (0, 0, 2))]
    for s in (-1, 1):
        p += [(side(248, 124, [i * 18 for i in range(-5, 6)]), (s * 146 + 1.5, 0, 4), 90), (box_me(6, 246, 5, M("alu"), 1.2), (s * 146, 0, 126)), (box_me(3, 236, 3, M("steel"), .6), (s * 139.4, 0, 112))]
        p += [(box_me(12, 3, 6, M("dark_steel"), .6), (s * 142, y, 110)) for y in (-100, 0, 100)] + [(box_me(3, 230, 16, M("steel"), .6), (s * 150, 0, 18))]
    p += [(side(294, 130, [i * 24 for i in range(-5, 6)]), (0, 123, 4)), (box_me(300, 6, 92, st, 2), (0, -121, 4)), (box_me(300, 8, 5, M("alu"), 1.4), (0, -121, 95)), (piece("DRAW_front"), (0, -124, 56))]
    p += [(piece_upright_screw(), (x, -124, z)) for x in (-140, 140) for z in (14, 86)] + [(cyl_me(7, 2.4, M("rubber"), 32, .4), (x, y, 0)) for x, y in four(134, 108)]
    return join("archive", p, None, at)


def piece_upright_screw():
    return upward(piece("HW_screw").copy())


def folder(name, i, dark=False):
    """A hanging folder with a tab, a few pages inside and hooks for the rails."""
    e = empty("folder")
    m = M("graphite") if dark else M("paper")
    tx = -88 + (i % 3) * 88
    a, b = max(-135, tx - 45), min(135, tx + 45)
    front = prism_me([(-135, 0), (135, 0), (135, 137.8), (b - .1, 138), (tx + 40, 157), (tx + 37, 160), (tx - 37, 160), (tx - 40, 157), (a + .1, 138), (-135, 137.8)], .9, m, .2)
    p = [(upward(front), (0, -1.6, 0)), (upward(prism_me(rr(270, 138, 5, 0, 69), .9, m, .2)), (0, 9, 0)), (box_me(270, 11, 1, m, .3), (0, 3.4, 0))]
    p += [(box_me(236 - 5 * k, .3, 128 - 3 * (k % 2), M("white"), 0), (3 * (k % 3) - 3, .4 + k * .7, 3)) for k in range(5)]
    p += [(box_me(9, 1.6, 7, M("steel"), .4), (s * 138.6, -1.6, 98)) for s in (-1, 1)]
    join("f", p, e)
    text(name, 13, M("ink") if dark else M("ink_dark"), e, (tx, -2.6, 149), (90, 0, 0))
    return e


def scanner(at):
    """Flatbed scanner. Returns its body and its lid, which turns about its hinge."""
    x, y, z = at
    return obj("scanner", piece("SCAN_body"), None, None, at), obj("lid", piece("SCAN_lid"), None, None, (x, y + 179, z + 46))


# ---------------------------------------------------------------- work and control
def track_rail(X0, X1, y):
    """Double rail with sleepers, scale marks and end stops, on a table top at z = 10."""
    L, c = X1 - X0 + 52, (X0 + X1) / 2
    al, bk = M("alu"), M("black")
    p = [(box_me(L, 26, 1.2, bk, .3), (c, y, 9.6)), (box_me(L - 6, 5, 1, M("dark_steel"), .2), (c, y, 10.6))]
    for s in (-1, 1):
        p += [(box_me(L, 3.4, 2, al, .5), (c, y + s * 9, 10.6)), (box_me(L, 1.4, 1, M("steel"), .3), (c, y + s * 9, 12.2))]
    p += [(box_me(1, 3 if i % 5 else 6, .1, M("white"), 0), (X0 + (X1 - X0) * i / 40, y - 17, 10)) for i in range(41)]
    p.append((piece("CAR_stop"), (X0 - 24, y, 10.6)))
    p += screws([(X0 + (X1 - X0) * i / 6 + 9, y) for i in range(6)], 11.5, .45)
    return join("rail", p)


def gate_unit(x, y=122, z=10):
    """Launch gate over the three tracks: two posts, a beam with the name plate, sensors and a cable."""
    ds, al = M("dark_steel"), M("alu")
    p = [(piece("POST_unit"), (x, s * y, z)) for s in (-1, 1)] + [(box_me(11, 2 * y - 10, 26, ds, 1.8), (x, 0, z + 72)), (box_me(13, 2 * y + 16, 5, al, 1.2), (x, 0, z + 97)), (box_me(13, 2 * y - 12, 2.4, al, .7), (x, 0, z + 70))]
    p += [(piece("POST_sensor"), (x, s * (y - 11), z + 34)) for s in (-1, 1)] + [(piece("POST_sensor"), (x, v, z + 61)) for v in (-78, 0, 78)]
    tube("lead", [(x + 9, y, z + 90), (x + 12, y, z + 60), (x + 10, y + 2, z + 30), (x + 16, y + 6, z + 3)], 1.6, M("cable"))
    return join("gate", p)


def docking_bay():
    """Bay for one server unit: slotted plate, guides with rollers, and a block with contacts and pins at the back."""
    slots = [rr(120, 7, 3.4, x, y, 4) for x in (-62, 62) for y in range(-110, 151, 26)]
    p = [(prism_me(rr(290, 380, 8), 13, M("dark_steel"), 1.6), (0, 165, 0)), (prism_me(rr(284, 374, 6), 2, M("shell"), .5, 0, slots), (0, 165, 13)), (box_me(262, 330, .4, M("black"), 0), (0, 165, 12.9))]
    p += [(piece("DOCK_guide_L"), (-129, 165, 14.6)), (piece("DOCK_guide_R"), (129, 165, 14.6)), (piece("DOCK_block"), (0, 353, 14.6))]
    p += [(box_me(9, 300, 2.6, M("alu"), .7), (x, 165, 15)) for x in (-70, 70)] + screws([(x, y) for x in (-138, 138) for y in (-14, 344)], 15, .9)
    tube("lead", [(60, 356, 30), (62, 376, 28), (70, 410, 6), (150, 520, 3), (500, 900, 3), (1500, 2600, 3)], 3.4, M("cable"))
    return join("dock", p)


def checking_arch():
    """Arch over one candidate, 290 wide: posts on shoes, beam with sensors, cable. Its light belongs at z = 93.6."""
    ds, al, bk = M("dark_steel"), M("alu"), M("black")
    p = [(piece("POST_unit"), (s * 139, 0, 0)) for s in (-1, 1)] + [(box_me(296, 18, 15, ds, 2.4), (0, 0, 96)), (box_me(290, 20, 3, al, .8), (0, 0, 110)), (box_me(256, 7, 2.4, bk, .5), (0, 0, 94.2)), (text_me("MINDPROS", 7, M("ink"), thick=.03), (0, 0, 113.02))]
    line = text_me("CHECK", 7, M("ink"), thick=.03)
    p += [(upward(line), (0, -9.05, 103.6))] + [(piece("POST_sensor"), (s * 128, 0, z), 90 - 90 * s) for s in (-1, 1) for z in (48, 76)]
    p += [(box_me(4, 5, 5, bk, .6), (146.4, 0, 12 + 5.6 * i)) for i in range(16)]
    return join("head", p)


def candidate_plate(names, at):
    """The sheet of results in front of a candidate: four lines, each with a lamp in a small ring."""
    e = empty("pl", None, at)
    ring = prism_me(circle(5, 40), 2.4, M("alu"), .4, 0, [circle(3.6, 40)])
    p = [(prism_me(rr(274, 66, 4), 2, M("matte"), .4), (0, 0, 0)), (prism_me(rr(277, 69, 5.4), 3, M("alu"), .5, -.4, [rr(273.6, 65.6, 3.8)]), (0, 0, 0))]
    ls = []
    for k, n in enumerate(names):
        x, y = (k % 2) * 132, 12 - (k // 2) * 26
        text(n, 11.5, M("ink"), e, (-54 + x, y, 2.1))
        p.append((ring, (-128 + x, y, 1.8)))
        ls.append(tint(obj("lamp", cyl_me(3.5, 1.8, glow(), 32, .5), None, e, (-128 + x, y, 2)), MINT, 0))
    join("p", p, e)
    return e, ls


def decision_board():
    """Board with five slots for the tiles: frame, corner brackets, slot rails and contacts."""
    al, ds = M("alu"), M("dark_steel")
    p = [(prism_me(rr(470, 330, 12), 7.4, M("shell"), 1.6), (0, 0, 0))]
    p += [(box_me(446, 7, 15, al, 1.6), (0, s * 161.4, 0)) for s in (-1, 1)] + [(box_me(7, 306, 15, al, 1.6), (s * 231.4, 0, 0)) for s in (-1, 1)]
    for x, y in four(227, 157):
        p += [(prism_me(rr(22, 22, 5), 16, ds, 1.4), (x, y, 0))] + screws(((x, y),), 16, 1.2)
    for i in range(5):
        y = 122 - i * 61
        p += [(prism_me(rr(444, 55, 6), .6, M("black"), .1), (0, y, 7.2)), (prism_me(rr(120, 5, 2), .5, M("gold"), .1), (150, y - 20, 7.6))]
        p += [(box_me(430, 2.2, 4, ds, .5), (0, y - 30.5, 7.2))] if i < 4 else []
    return join("frame", p)


def decision_tile(a, b):
    """One written decision: key plate with a frame, value, lamp in a slot, screws."""
    e = empty("tile")
    p = [(prism_me(rr(440, 52, 5), 8.2, M("dark_steel"), 1.2), (0, 0, 0)), (prism_me(rr(435, 47, 3.4), .9, M("matte"), .2), (0, 0, 8.1)), (prism_me(rr(122, 42, 3), .8, M("graphite"), .25), (-154, 0, 8.8)), (prism_me(rr(124, 44, 4), 1.1, M("alu"), .25, 0, [rr(121, 41, 2.8)]), (-154, 0, 8.8)),
         (prism_me(rr(9, 43, 3), 1.2, M("alu"), .3, 0, [rr(5, 40, 1.8)]), (208, 0, 8.8))] + screws(((-217, 0), (217, 0)), 9, .35)
    join("t", p, e)
    text(a, 17, M("ink"), e, (-154, 0, 9.65))
    text(b, 21, M("ink"), e, (62, 0, 9.05), bold=False)
    return e, lamp(4, 38, 1.6, e, (208, 0, 8.6), MINT)


def test_bench():
    """Bench 760 x 330 with four card clamps, a chip socket for a 110 mm chip and a row of test pins."""
    p = deck_me(760, 330, 8, 12) + [(m, (a, b - 80, c), *t) for m, (a, b, c), *t in socket_me(110, 6.2)]
    for i in range(4):
        x = -270 + i * 180
        p += [(piece("CLAMP_unit"), (x + s * 44, 86, 8)) for s in (-1, 1)] + [(box_me(140, 13, 2, M("dark_steel"), .6), (x, 46, 7.6)), (box_me(112, 5, 3.4, M("alu"), 1), (x, 74, 8))]
        p += [(text_me(f"SAMPLE {i + 1}", 7, M("ink"), thick=.03), (x, 58, 8.03))]
    p += [(box_me(2, 2, 7, M("gold"), .3), (s * (150 + 6 * j), -118 + 6 * k, 8)) for s in (-1, 1) for j in range(24) for k in range(2)] + [(box_me(146, 13, 3.4, M("black"), .6), (s * 219, -115, 7.8)) for s in (-1, 1)]
    return join("base", p)


def lock(parent=None, at=(0, 0, 0)):
    """Padlock; the second value is its shackle, which opens round its long left leg."""
    e = empty("lock", parent, at)
    obj("body", piece("LOCK_body"), None, e)
    return e, tube("sh", [(-13, 0, 12), (-13, 0, 50), (-9.6, 0, 59.4), (0, 0, 63.4), (9.6, 0, 59.4), (13, 0, 50), (13, 0, 26)], 3.6, M("steel"), e, 24)


def approve_button(x, y):
    """Housing, moving cap and the light ring round it."""
    join("button", [(piece("BTN_house"), (0, 0, 0))], None, (x, y, 0))
    tube("lead", [(x - 38, y + 18, 5), (x - 60, y + 24, 3), (x - 130, y + 50, 2.4), (x - 500, y + 60, 2.4), (x - 1500, y + 200, 2.4)], 2.4, M("cable"))
    cap = obj("cap", piece("BTN_cap"))
    text("APPROVE", 7.6, M("ink_dark"), cap, (0, 0, 9.02), thick=.1)
    ring = prism_me(circle(32.4, 96), 1.2, glow(), .3, 0, [circle(28.6, 96)])
    return cap, tint(obj("ring", ring, None, None, (x, y, 9)), AMBER, 1)


def dial(x, y):
    """Knurled dial on a scale plate, with a light ring under it."""
    al, ink = M("alu"), M("ink")
    p = [(prism_me(rr(104, 100, 14), 2.6, M("shell"), .8), (0, 0, 0)), (prism_me(rr(101, 97, 12.6), .3, al, .05, 0, [rr(100, 96, 12)]), (0, 0, 2.5))] + screws(four(43, 41), 2.6, .7)
    for i in range(31):
        a = math.radians(225 - i * 9)
        k = 7 if i % 5 == 0 else 4
        p.append((box_me(k, .8, .1, ink, 0), ((40 + k / 2) * math.cos(a), (40 + k / 2) * math.sin(a), 2.6), math.degrees(a)))
    join("scale", p, None, (x, y, 0))
    ring = prism_me(circle(37.6, 96), 1, glow(), .3, 0, [circle(34.4, 96)])
    return obj("puck", piece("DIAL_unit"), None, None, (x, y, 2)), tint(obj("ring", ring, None, None, (x, y, 2.4)), COOL, 1)


def system_box(name, at, low=False):
    """A business system: name on the front and on top, cable socket at the back."""
    e = empty("sys", None, at)
    obj("box", piece("SYS_box"), None, e)
    text_ = text_me(name, 28, M("ink"), thick=.05)
    obj("n", upward(text_), None, e, (0, -73.9, 43))
    text(name, 40, M("ink"), e, (0, -46 if low else -2, 70.05))
    obj("plug", piece("SYS_plug"), None, e, (0, 75, 24))
    return e
