"""LCG03 + LCG04 film: the detailed server unit, cabinet, monitor and AI chip (library: build_main_parts.py).
Same calls, sizes and return values as the simple ones in props.py, so every shot can use them."""
from props import *

LIBRARY = HERE / "Parts" / "LCG0304_main_parts_v001.blend"
UNIT = 47


def part(name):
    """A finished mesh from the library, loaded once per scene."""
    if name not in bpy.data.meshes:
        with bpy.data.libraries.load(str(LIBRARY)) as (src, dst):
            dst.meshes = [m for m in src.meshes if m.startswith(("SRV", "CAB", "MON", "CHIP"))]
    return bpy.data.meshes[name]


def blade(role=None, w=240, d=330, h=44, size=12.5):
    """A server unit. A role is printed on its front."""
    b = empty("blade_root")
    obj("unit", part("SRV_unit"), None, b)
    tint(obj("leds", part("SRV_drive_leds"), None, b), MINT, .5)
    if role:
        label(role, size, 141, b, (-33.75, -2.3, 33.2), 15.8)
    b["led"] = 0
    led = lamp(3, 1, 3, b, (87.5, -3.4, 9.7), MINT, .8)
    bar = lamp(w - 34, 1, 1.2, b, (0, -3.6, 1.9), COOL, .0)
    return b, led, bar


def side_me(H):
    """Cabinet side: an outer skin with two fields of air slots, and a dark wall behind it. Drawn in (y, z)."""
    slot = lambda y, z: [(y + a, z + b) for a, b in ((-9, -1.1), (9, -1.1), (9, 1.1), (-9, 1.1))]
    zs = [z for z in range(34, int(H) - 30, 6)]
    skin = prism_me([(4, 15), (340, 15), (340, H - 15), (4, H - 15)], 1.6, M("shell"), .5)
    inner = prism_me([(24, 24), (324, 24), (324, H - 24), (24, H - 24)], 1.4, M("graphite"), .5, holes=[slot(y, z) for z in zs for y in (240, 264, 288)])
    out = []
    for me, x in ((skin, 0), (inner, 1.5)):
        me.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        out.append((me, (x, 0, 0)))
    return out


def rack(n, w=240, d=330, h=44, gap=3, side=16, foot=14):
    """Cabinet for n units. Returns the root and the height of every slot."""
    slots, H = [foot + gap + i * UNIT for i in range(n)], n * UNIT + gap + foot + 16
    name = f"cabinet_{n}"
    if name not in bpy.data.meshes:
        k = (H - 28) / (n * UNIT)
        bk, sh = M("black"), M("shell")
        parts = [(part("CAB_top"), (0, 0, H - 14)), (part("CAB_base"), (0, 0, 0))]
        for s, me in ((1, part("CAB_post_R")), (-1, part("CAB_post_L"))):
            me = me.copy()
            me.transform(Matrix.Diagonal((1, 1, k, 1)))
            for i, z in enumerate(slots):
                parts += [(me, (s * 131, -4, foot + i * UNIT * k)), (part("CAB_rail"), (s * 122.6, 167, z + 12))]
                num = text_me(f"{i + 1:02}", 3.2, M("ink"), thick=.03)
                num.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
                parts.append((num, (s * 129, -10.05, foot + (i + .5) * UNIT * k + 7.6)))
            parts += [(box_me(12, 12, H - 28, sh, .8), (s * 130, 335, foot)), (box_me(1.2, 330, H - 28, bk, 0), (s * 126, 168, foot))]
            wall = side_me(H)
            if s < 0:
                for me2, _ in wall:
                    me2.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
                    me2.flip_normals()
            parts += [(me2, (s * (135.6 + o[0]), 0, 0)) for me2, o in wall]
            for z in (H * .3, H * .7):
                parts.append((part("CAB_latch"), (s * 136.4, 46, z), 0 if s > 0 else 180))
        parts += [(vent_me(236, H - 34, 48, round((H - 34) / 5), M("dark_steel"), 1.2, .4), (0, 340, H / 2)), (box_me(250, 1, H - 28, bk, 0), (0, 343, foot)), (box_me(16, 14, H - 44, M("graphite"), 1), (-108, 331, 22))]
        o = join(name, parts)
        me = o.data
        bpy.data.objects.remove(o)
        me.name = name
    r = empty("rack")
    obj("cabinet", bpy.data.meshes[name], None, r)
    return r, slots, H


def panel(file, w, h, emit=3.2, stand=True, foot=True):
    """A monitor: thin frame, chin, stepped back, hinge, neck and foot. Returns the root and the picture; its colour alpha is its brightness."""
    e = empty("panel")
    t = empty("tilt", e, (0, 0, 0), (90, 0, 0) if stand else (0, 0, 0))
    z = h / 2 + (58 if foot and stand else 0)
    if stand:
        t.location = Vector((0, 0, z)) * MM
    bk, sh, gr = M("black"), M("shell"), M("graphite")
    line = text_me("MINDPROS", 3.4, M("ink"), thick=.03)
    join("frame", [(prism_me(rr(w + 9, h + 15, 3.4, 0, -3), 5.4, bk, .6, -4.4, [rr(w + .8, h + .8, .8)]), (0, 0, 0)), (box_me(w + 6, h + 12, 1, bk, 0, z0=-2.6), (0, -3, 0)),
                   (prism_me(rr(w + 9.6, h + 15.6, 3.7, 0, -3), 1.1, M("alu"), .35, -5.6), (0, 0, 0)), (prism_me(rr(w + 7, h + 13, 3, 0, -3), 3.4, sh, 1, -9), (0, 0, 0)), (prism_me(rr(w * .62, h * .6, 8), 4.4, gr, 1.6, -13.2), (0, 0, 0)),
                   (line, (0, -h / 2 - 5.6, 1.03)), (cyl_me(1.3, .1, gr, 32, 0), (0, h / 2 + 2.4, 1)), (cyl_me(.7, .1, M("steel"), 24, 0), (0, h / 2 + 2.4, 1.05))], t)
    lamp(3.4, .9, .3, t, (w / 2 - 8, -h / 2 - 5.6, .95), MINT, .7)
    pic = tint(obj("pic", sheet_me(w, h, picture(file, emit)), None, t, (0, 0, .15)), WHITE, 1)
    if foot and stand:
        obj("foot", part("MON_foot"), None, e, (0, 12, 0))
        obj("hinge", part("MON_hinge"), None, e, (0, 14.4, z))
        join("neck", [(prism_me(rr(34, 10, 4.6), z - 5, M("alu"), .6), (0, 24, 6)), (box_me(1, .6, z - 60, bk, 0), (0, 18.95, 12))], e)
        obj("ring", part("MON_ring"), None, e, (0, 30, z * .42))
        tube("lead", [(w * .18, 11, z - h * .22), (w * .12, 26, z - h * .36), (6, 32, z * .5), (0, 34, z * .42), (4, 40, z * .2), (30, 90, 2.4), (90, 180, 2.4), (130, 330, 2.4)], 2, M("cable"), e)
    return e, pic


def package(w, name, parent=None):
    """The AI chip, w mm wide, with a name on its die."""
    k = w / 100
    key_ = f"chip_{w}"
    if key_ not in bpy.data.meshes:
        me = part("CHIP_unit").copy()
        me.transform(Matrix.Diagonal((k, k, k, 1)))
        me.name = key_
    o = obj("package", bpy.data.meshes[key_], None, parent)
    text(name, min(17, 50 / max(1, len(name))) * k, M("ink"), o, (0, -.3 * k, 5.06 * k))
    return o
