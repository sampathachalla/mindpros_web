"""LCG03 + LCG04 film: what the part builders share: materials, Sculta import, board tracks, small parts."""
import os
import random
from props import *

SCULTA = HERE.parent / "Sculta" / "Exports"
studio(False)
R = random.Random(304)

own = {"SILICON": ("F_silicon", (.075, .085, .12), .13, .95, .03, 0), "SILICON_DARK": ("F_silicon_dark", (.02, .022, .028), .2, .6, .04, 0), "CERAMIC": ("F_ceramic", (.34, .23, .14), .5, 0, .04, .05),
       "TRACE": ("F_trace", (.006, .05, .062), .45, .3, .04, 0), "LABEL": ("F_label", (.6, .61, .62), .6, 0, .03, .05), "ACCENT": ("F_accent", (.02, .16, .5), .36, 0, .05, .06)}
MAT = {k: mat(*v) for k, v in own.items()}
MAT |= {k: M(k.lower()) for k in ("BLACK", "SHELL", "STEEL", "DARK_STEEL", "ALU", "GRAPHITE", "WHITE", "COPPER", "GOLD", "PCB")}
film = MAT["SILICON"].node_tree.nodes["Principled BSDF"].inputs        # the coloured sheen of a polished die
film["Thin Film Thickness"].default_value, film["Thin Film IOR"].default_value = 330, 1.45
MAT |= {k: M(k.lower()) for k in ("RUBBER", "MATTE", "PAPER", "BLUE")}


def load(*files):
    """Piece name -> mesh in metres, with the film's own material."""
    P = {}
    for f in files:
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
    print("PIECES", len(P))
    return P


SIZED = {}


def sized(me, k):
    """The same mesh k times as large."""
    if k == 1:
        return me
    if (me.name, k) not in SIZED:
        c = me.copy()
        c.transform(Matrix.Scale(k, 4))
        SIZED[me.name, k] = c
    return SIZED[me.name, k]


def flatten(me):
    """Large flat faces get flat shading, so that round edges beside them do not smear light over them."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        if max(abs(n.x), abs(n.y), abs(n.z)) > .99999 and (len(f.verts) > 4 or sum(e.is_manifold and e.calc_face_angle() < 1e-4 for e in f.edges) > (0 if f.calc_area() > 2e-5 else 1)):
            f.smooth = False
    bm.to_mesh(me)
    bm.free()


def save(out):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    out.parent.mkdir(exist_ok=True)
    if out.exists():
        out.unlink()                                                    # still the first draft of this version
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("SAVED", out)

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
    flatten(me)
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


def scatter(boxes, taken, n, z, k=1.):
    out = []
    tries = 0
    while n and tries < 40000:
        tries += 1
        a, b, c, d = R.choice(boxes)
        kind = R.random()
        me, r = (R.choice(ics), 5.2 * k) if kind < .09 else (res, 1.3 * k) if kind < .55 else (cer, 1.4 * k)
        me = sized(me, k)
        row = 1 if kind < .09 else R.choice((1, 2, 3, 5))
        x, y, tz = R.uniform(a + r, c - r), R.uniform(b + r, d - r), R.choice((0, 90))
        spots = [(x, y + i * 1.7 * k) if tz == 0 else (x + i * 1.7 * k, y) for i in range(row)]
        if any(not (a + r < u < c - r and b + r < v < d - r) or any(p - r < u < s + r and q - r < v < t + r for p, q, s, t in taken) for u, v in spots):
            continue
        for u, v in spots:
            out.append((me, (u, v, z), tz))
        taken.append((min(u for u, _ in spots) - r * .5, min(v for _, v in spots) - r * .5, max(u for u, _ in spots) + r * .5, max(v for _, v in spots) + r * .5))
        n -= 1
    return out


def rotor_me():
    """Fan blades, 17.6 mm in radius, turning about y."""
    rotor = bmesh.new()
    for i in range(9):
        a0 = i * 2 * math.pi / 9
        g = [[rotor.verts.new(Vector((q * math.cos(a0 + b * .5 + q / 18 * .35), -4 + b * 8, q * math.sin(a0 + b * .5 + q / 18 * .35))) * MM) for q in (6.2, 9.5, 13, 17.6)] for b in (0, .33, .66, 1)]
        for j in range(3):
            for k in range(3):
                rotor.faces.new((g[j][k], g[j][k + 1], g[j + 1][k + 1], g[j + 1][k]))
    return mesh(rotor, MAT["GRAPHITE"])
