"""LCG03 + LCG04 film: the things that appear in more than one scene. Fronts face -y, origin at the bottom centre."""
from kit import *


def label(s, size=6, w=None, parent=None, at=(0, 0, 0), h=None, stand=True):
    """Printed plate. Standing it faces the viewer, lying it faces up."""
    w = w or len(s) * size * .66 + size * 1.6
    h = h or size * 1.9
    e = empty("label", parent, at, (90, 0, 0) if stand else (0, 0, 0))
    obj("plate", box_me(w, h, 1, M("matte"), .3), None, e)
    text(s, size, M("ink"), e, (0, 0, 1.02))
    return e


def lamp(w, d, h, parent=None, at=(0, 0, 0), rgb=COOL, k=0.):
    o = tint(obj("lamp", box_me(w, d, h, glow(), min(w, d, h) * .3), None, parent, at), rgb, k)
    return o


def vent_me(w, h, nx, ny, m, t=1.2, r=.46):
    """Perforated front: staggered round holes."""
    holes = []
    px, py = w / nx, h / ny
    rad = min(px, py) * r
    for j in range(ny):
        for i in range(nx - (j % 2)):
            x, y = -w / 2 + px * (i + .5 + .5 * (j % 2)), -h / 2 + py * (j + .5)
            holes.append([(x + rad * math.cos(a * math.pi / 3 + math.pi / 6), y + rad * math.sin(a * math.pi / 3 + math.pi / 6)) for a in range(6)])
    me = prism_me(rr(w + 3, h + 3, 1), t, m, .12, holes=holes)
    me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return me


BLADE = {}


def blade(role=None, w=240, d=330, h=44, size=12.5):
    """A server blade: tray, perforated front, drive bays, handles, boards and heat sinks inside. A role is printed on its front."""
    k = (w, d, h)
    if k not in BLADE or BLADE[k].name not in bpy.data.objects:
        st, al, bk, gr = M("dark_steel"), M("alu"), M("black"), M("graphite")
        parts = [(box_me(w, d, 1.6, st, .3), (0, d / 2, 0)), (box_me(1.6, d, h - 3, st, .3), (-w / 2 + .8, d / 2, 0)), (box_me(1.6, d, h - 3, st, .3), (w / 2 - .8, d / 2, 0)), (box_me(w, 1.6, h - 3, st, .3), (0, d - .8, 0)),
                 (box_me(w, 7, 5, gr, .8), (0, 0, 0)), (box_me(w, 7, 5, gr, .8), (0, 0, h - 5)), (box_me(12, 9, h, al, 1.4), (-w / 2 + 6, -1, 0)), (box_me(12, 9, h, al, 1.4), (w / 2 - 6, -1, 0)),
                 (box_me(w - 24, 2, h - 9, bk, 0), (0, 5, 4.5)), (vent_me(w * .26, h - 14, round(w * .26 / 4), round((h - 14) / 4), gr), (w * .305, -2, h / 2)),
                 (box_me(w - 12, d - 30, 1.6, M("pcb"), .2), (0, d / 2 + 6, 5))]
        for s in (-1, 1):  # handles
            x = s * (w / 2 - 6)
            parts += [(box_me(5, 16, 4, al, 1.2), (x, -12, h * .2)), (box_me(5, 16, 4, al, 1.2), (x, -12, h * .8 - 4)), (box_me(5, 4.5, h * .6, al, 1.6), (x, -19, h * .2))]
        for i in range(2):  # processors under finned heat sinks
            x = (-.2 + .4 * i) * w
            parts += [(box_me(58, 70, 5, al, .4), (x, d * .4, 8))] + [(box_me(1, 70, h - 19, al, 0), (x - 27 + 3.4 * j, d * .4, 12)) for j in range(17)]
        parts += [(box_me(3, 78, h - 16, bk, .3), (x, d * .4, 7)) for x in [s * (w * .41 + q) - (0) for s in (-1, 1) for q in (-9, 0)] + [-6, 6]]
        parts += [(box_me(9, 9, 5, bk, .3), (-w * .4 + i * 17, d * .72, 7)) for i in range(round(w * .8 / 17))]
        parts += [(cyl_me(4, 9, al, 20), (-w * .4 + i * 13, d * .84, 7)) for i in range(round(w * .8 / 13))]
        o = join("blade", parts)
        BLADE[k] = o
        e = o
    else:
        e = obj("blade", BLADE[k].data)
    b = empty("blade_root")
    e.parent = b
    if role:
        label(role, size, w * .57, b, (-w * .135, -2.6, h / 2), h - 14)
    b["led"] = 0
    led = lamp(3.2, 1.2, 3.2, b, (w * .455 - 12, -4, h - 13), MINT, .8)
    bar = lamp(w - 30, 1, 1.2, b, (0, -4, 1.6), COOL, .0)
    return b, led, bar


def rack(n, w=240, d=330, h=44, gap=3, side=16, foot=14):
    """Cabinet for n blades. Returns the root and the height of every slot."""
    W, H = w + 2 * side + 4, n * (h + gap) + gap + foot + 16
    st, bk = M("shell"), M("black")
    parts = [(box_me(side - 2, d + 24, H, st, 1.6), (s * (W - side + 2) / 2, d / 2 + 2, 0)) for s in (-1, 1)]
    parts += [(box_me(W, d + 24, 14, st, 1.6), (0, d / 2 + 2, H - 14)), (box_me(W, d + 24, foot, st, 1.6), (0, d / 2 + 2, 0)), (box_me(W - 8, 3, H - 8, bk, 0), (0, d + 12, 4))]
    slots = [foot + gap + i * (h + gap) for i in range(n)]
    for z in slots:
        for s in (-1, 1):
            parts += [(box_me(6, d, 1.6, M("alu"), .3), (s * (w / 2 - 1), d / 2, z - 2.4)), (cyl_me(2.6, 1.6, M("alu"), 16, .3, axis="y"), (s * (w / 2 + side / 2 + 2), -10.6, z + h * .5))]
    return join("rack", parts), slots, H


def panel(file, w, h, emit=3.2, stand=True, foot=True):
    """A screen with frame, glass and a stand. Returns the root and the picture; its colour alpha is its brightness."""
    e = empty("panel")
    t = empty("tilt", e, (0, 0, 0), (90, 0, 0) if stand else (0, 0, 0))
    z = h / 2 + (58 if foot and stand else 0)
    if stand:
        t.location = Vector((0, 0, z)) * MM
    obj("back", box_me(w + 9, h + 9, 7, M("shell"), 1.6, z0=-7.2), None, t)
    pic = tint(obj("pic", sheet_me(w, h, picture(file, emit)), None, t, (0, 0, .15)), WHITE, 1)
    if foot and stand:
        obj("neck", box_me(34, 9, z, M("alu"), 2), None, e, (0, 12, 0))
        obj("foot", box_me(150, 110, 4, M("alu"), 1.6), None, e, (0, 12, 0))
    return e, pic


def printed(file, w, h, back=None, t=1.4):
    """A thick printed card lying flat; the back carries a second print."""
    e = empty("card")
    obj("body", prism_me(rr(w + 3, h + 3, 4), t, M("white"), .3, -t / 2), None, e)
    obj("front", sheet_me(w, h, picture(file, 0, .45)), None, e, (0, 0, t / 2 + .05))
    if back:
        obj("rear", sheet_me(w, h, picture(back, 0, .45)), None, e, (0, 0, -t / 2 - .05), (180, 0, 0))
    return e


def package(w, name, parent=None):
    """A chip in its carrier: substrate, pads, metal lid with a printed name."""
    p = [(box_me(w, w, 2.2, M("pcb"), .3), (0, 0, 0)), (box_me(w * .74, w * .74, 3, M("alu"), 1.1), (0, 0, 2.2)), (box_me(w * .82, w * .82, .8, M("alu"), .3), (0, 0, 2.2))]
    n = 9
    p += [(box_me(w * .035, w * .02, .7, M("gold"), 0), (s * (w * .455) if a else (i - n / 2 + .5) * w * .095, (i - n / 2 + .5) * w * .095 if a else s * w * .455, 2.2)) for a in (0, 1) for s in (-1, 1) for i in range(n)]
    o = join("package", p, parent)
    obj("nm", box_me(w * .64, w * .3, .5, M("matte"), .15), None, o, (0, 0, 5.1))
    text(name, w * .64 / max(3.2, len(name)) * 1.15, M("ink"), o, (0, 0, 5.65))
    return o


def fan(r=30):
    """Fan with housing; the second value is the rotor."""
    holes = [[(r * math.cos(a * math.pi / 24), r * math.sin(a * math.pi / 24)) for a in range(48)]]
    e = obj("fan", join("f", [(prism_me(rr(2 * r + 8, 2 * r + 8, 4), 12, M("black"), .5, holes=holes), (0, 0, 0))] + [(box_me(r, 2, 2, M("black"), .3, at=(r / 2, 0)), (0, 0, 1), a) for a in (0, 90, 180, 270)]).data)
    bm = bmesh.new()
    for i in range(9):
        a0 = i * 2 * math.pi / 9
        g = [[bm.verts.new(Vector((q * math.cos(a0 + b * .52 + (q / r) * .35), q * math.sin(a0 + b * .52 + (q / r) * .35), 3 + b * 6)) * MM) for q in (r * .3, r * .55, r * .78, r * .96)] for b in (0, .5, 1)]
        for j in range(2):
            for i2 in range(3):
                bm.faces.new((g[j][i2], g[j][i2 + 1], g[j + 1][i2 + 1], g[j + 1][i2]))
    rot = join("rotor", [(mesh(bm, M("graphite")), (0, 0, 0)), (cyl_me(r * .33, 9, M("graphite"), 32, 1), (0, 0, 2)), (cyl_me(r * .2, .4, M("alu"), 32, .1), (0, 0, 11))], e)
    return e, rot


def laptop(w=300, d=205, file="app"):
    """Root, lid (turn about its hinge) and picture."""
    al, bk = M("graphite"), M("black")
    keys = [(box_me(16.4, 15, 2.2, bk, .7), (-w * .44 + 9 + i * 18.6 + (j % 2) * 3 - 1, d * .22 - j * 17.2 + 24, 9.6)) for j in range(5) for i in range(14)]
    base = join("base", [(prism_me(rr(w, d, 9), 10, al, 1.6), (0, 0, 0)), (box_me(w * .92, 92, .4, bk, .1), (0, d * .13 + 1, 9.8)), (box_me(104, 58, .3, M("shell"), .1), (0, -d * .33, 9.95))] + keys)
    lid = empty("lid", base, (0, d / 2 - 3, 11))
    obj("cover", prism_me(rr(w, d, 9), 5, al, 1.4), None, lid, (0, -d / 2 + 3, 0))
    f = empty("face", lid, (0, -d / 2 + 3, -.1), (180, 0, 0))
    obj("glass", box_me(w - 6, d - 6, .3, bk, .1), None, f)
    pic = tint(obj("pic", sheet_me(w - 16, d - 18, picture(file, 3)), None, f, (0, 0, .4)), WHITE, 0)
    return base, lid, pic


# The detailed server unit, cabinet, monitor and AI chip take the place of the simple ones above in every shot.
if os.environ.get("LCG0304_SIMPLE") != "1":
    from detail import blade, rack, panel, package  # noqa: E402
