"""LCG07: realistic buildings. Opens the v002 world (only read), takes out the old blocks, chips and heatsinks, and builds glass, stone, concrete and
brick buildings with facades, ground floors, setbacks, roofs and lit offices on the same lots. No render.
blender -b --factory-startup --python-exit-code 3 -P build_buildings.py -- v003 REPO_APP_DIR
Writes LCG07_world_<v>.blend (never overwritten) and, into <app>/public/cinematic/LCG07/_group/<v>/: world.glb, tex/*.webp;
updates <app>/src/experiences/LCG07-Government/story/details.json (roof parts, entrances, the names of the building meshes)."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import story as Y  # noqa: E402

V, APP = sys.argv[sys.argv.index("--") + 1:][:2]
ASM, APP = HERE.parent, Path(APP)
BLEND = ASM / f"LCG07_world_{V}.blend"
OUT = APP / f"public/cinematic/LCG07/_group/{V}"
TEX = OUT / "tex"
DETAILS = APP / "src/experiences/LCG07-Government/story/details.json"
if BLEND.exists():
    sys.exit(f"ERROR refusing to overwrite {BLEND}")
TEX.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ASM / "LCG07_world_v002.blend"), load_ui=False)
D, S = bpy.data, bpy.context.scene
CITY, PROJ, KIT = D.collections["LCG07_City"], D.collections["LCG07_Project"], D.collections["LCG07_Details"]
for o in list(D.objects):
    if o.name in {"city_glass", "city_graphite", "city_silver", "city_slab", "city_rim", "city_frames", "city_windows"} or o.name.startswith("project_"):
        D.objects.remove(o)

BAY, FLOOR, GROUND, N = .36, .46, .62, 8                       # one window bay, one floor, the ground floor; bays and floors on one texture
# where the glass sits inside a bay (left, right, bottom, top): the textures and the lit offices both use this
GLASS = dict(curtain=(.035, .965, .27, .975), stone=(.2, .8, .2, .86), ribbon=(.02, .98, .44, .95), brick=(.23, .77, .2, .82))
TINTS = dict(curtain=((.86, .95, 1), (1, 1, 1), (.8, .98, .95), (.95, .92, .88)), stone=((1, .93, .82), (.8, .82, .86), (1, .86, .68), (.6, .62, .67)),
             ribbon=((.95, .96, 1), (.68, .71, .76), (1, .92, .82)), brick=((1, .8, .7), (.86, .66, .58), (.95, .9, .84), (.7, .62, .6)))


def material(name):
    m = D.materials.get("LCG07_" + name)
    if not m:
        m = D.materials.new("LCG07_" + name)
        m.use_nodes = True
    return m


# ------------------------------------------------------------------ quads collected per surface, then turned into one mesh each
class Mesh:
    def __init__(self):
        self.p, self.c, self.uv = [], [], []

    def quad(self, pts, tint=(1, 1, 1), uv=None, low=1.):
        """low: how dark the two lower corners are, for dirt and shade near the street."""
        self.p.append(pts)
        self.c.append([[t * k for t in tint] + [1] for k in (low, low, 1, 1)])
        self.uv.append(uv)

    def box(self, x, y, z, w, d, h, tint=(1, 1, 1), bottom=False):
        a, b, c, e, f, g = x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h
        q = [((a, c, f), (b, c, f), (b, c, g), (a, c, g)), ((b, c, f), (b, e, f), (b, e, g), (b, c, g)), ((a, e, f), (a, c, f), (a, c, g), (a, e, g)),
             ((b, e, f), (a, e, f), (a, e, g), (b, e, g)), ((a, c, g), (b, c, g), (b, e, g), (a, e, g))]
        if bottom:
            q.append(((a, e, f), (b, e, f), (b, c, f), (a, c, f)))
        for k in q:
            self.quad(k, tint)

    def ring(self, x, y, z, w, d, t, h, tint=(1, 1, 1), bottom=False):
        for a in (-1, 1):
            self.box(x, y + a * (d - t) / 2, z, w, t, h, tint, bottom)
            self.box(x + a * (w - t) / 2, y, z, t, d - 2 * t, h, tint, bottom)

    def build(self, name, mat, coll, tile=2.):
        n = len(self.p)
        if not n:
            return None
        me = D.meshes.new(name)
        P = np.array(self.p, "f")
        me.from_pydata(P.reshape(-1, 3).tolist(), [], [tuple(range(i * 4, i * 4 + 4)) for i in range(n)])
        nor = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])).argmax(1)
        T = P / tile
        flat = np.where((nor == 0)[:, None, None], T[..., [1, 2]], np.where((nor == 1)[:, None, None], T[..., [0, 2]], T[..., [0, 1]]))
        flat = flat - np.floor(flat.min(1, keepdims=True))
        for i, uv in enumerate(self.uv):
            if uv is not None:
                flat[i] = uv
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", flat.astype("f").ravel())
        col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        col.data.foreach_set("color", np.array(self.c, "f").ravel())
        me.color_attributes.active_color = col
        me.materials.append(material(mat))
        o = D.objects.new(name, me)
        coll.objects.link(o)
        return o


SURFACES = {"curtain": "facade_curtain", "stone": "facade_stone", "ribbon": "facade_ribbon", "brick": "facade_brick", "trim": "trim", "dark": "dark", "roof": "roof", "shop": "shop", "rim": "rim"}


class Block:
    """Everything one export group is made of: the city, or one project building."""
    def __init__(self, seed):
        self.m = {k: Mesh() for k in SURFACES}
        self.panes, self.r = [], Y.rng(seed)

    def finish(self, name, coll):
        made = []
        for k, m in self.m.items():
            if m.build(f"{name}_{k}", "B_" + k.upper(), coll):
                made.append([f"{name}_{k}", SURFACES[k]])
        n = len(self.panes)
        me = D.meshes.new(name + "_windows")
        me.from_pydata([p for q in self.panes for p in q[0]], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(n)])
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], "f"), n))
        me.uv_layers.new(name="Length").data.foreach_set("uv", np.repeat(np.array([(q[4], 0) for q in self.panes], "f"), 4, axis=0).ravel())
        col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        col.data.foreach_set("color", np.repeat(np.array([(q[1], q[2], q[3], 1) for q in self.panes], "f"), 4, axis=0).ravel())
        me.color_attributes.active_color = col
        me.materials.append(D.materials["LCG07_SIGNAL"])
        coll.objects.link(D.objects.new(name + "_windows", me))
        return made, n


def on(face, x, y, w, d):
    """A point on one face, seen from outside: u to the right, v up, o out of the wall."""
    return {0: lambda u, v, o: (x + u, y - d / 2 - o, v), 1: lambda u, v, o: (x + w / 2 + o, y + u, v),
            2: lambda u, v, o: (x - w / 2 - o, y - u, v), 3: lambda u, v, o: (x - u, y + d / 2 + o, v)}[face]


def bar(m, p, u0, u1, v0, v1, o, tint=(1, 1, 1)):
    """A bar standing o proud of the wall: front, both sides, top and underside."""
    m.quad((p(u0, v0, o), p(u1, v0, o), p(u1, v1, o), p(u0, v1, o)), tint)
    m.quad((p(u1, v0, o), p(u1, v0, 0), p(u1, v1, 0), p(u1, v1, o)), tint)
    m.quad((p(u0, v0, 0), p(u0, v0, o), p(u0, v1, o), p(u0, v1, 0)), tint)
    m.quad((p(u0, v1, o), p(u1, v1, o), p(u1, v1, 0), p(u0, v1, 0)), tint)
    m.quad((p(u0, v0, 0), p(u1, v0, 0), p(u1, v0, o), p(u0, v0, o)), tint)


def body(b, kind, x, y, z, w, d, floors, tint, busy=.3, fl=FLOOR, bay=BAY, relief=True, low=1.):
    """The upper floors of one volume. Offices light up in runs along a floor, as people leave room by room."""
    r, h = b.r, floors * fl
    gl, gr, gb, gt = GLASS[kind]
    shade = tuple(t * .92 for t in tint)
    for face in range(4):
        span = w if face in (0, 3) else d
        p, nx = on(face, x, y, w, d), max(1, round(span / bay))
        cell, i0, j0 = span / nx, int(r() * N), int(r() * N)
        b.m[kind].quad((p(-span / 2, z, 0), p(span / 2, z, 0), p(span / 2, z + h, 0), p(-span / 2, z + h, 0)), tint,
                       [(i0 / N, j0 / N), ((i0 + nx) / N, j0 / N), ((i0 + nx) / N, (j0 + floors) / N), (i0 / N, (j0 + floors) / N)], low)
        if face == 3:                                          # the camera never sees the backs
            continue
        if relief and kind == "stone":                         # piers between the windows, a string course now and then
            for i in range(1, nx):
                u = -span / 2 + i * cell
                bar(b.m["trim"], p, u - .05, u + .05, z, z + h, .06, shade)
            for j in range(4, floors, 5):
                bar(b.m["trim"], p, -span / 2, span / 2, z + j * fl - .035, z + j * fl + .035, .085, tint)
        elif relief and kind == "ribbon":                      # each floor edge is a deep concrete band
            for j in range(floors):
                bar(b.m["trim"], p, -span / 2 - .07, span / 2 + .07, z + j * fl, z + (j + .4) * fl, .07, shade)
        elif relief and kind == "curtain":                     # slim fins outside the glass
            step = 1 if floors > 5 else 2
            for i in range(0, nx + 1, step):
                u = -span / 2 + i * cell
                bar(b.m["dark"], p, u - .011, u + .011, z, z + h, .045)
        elif relief and kind == "brick":                       # sills and lintels
            for i in range(nx):
                for j in range(floors):
                    u = -span / 2 + (i + .5) * cell
                    bar(b.m["trim"], p, u - .13 * cell / .36, u + .13 * cell / .36, z + (j + gb) * fl - .028, z + (j + gb) * fl, .03)
        for j in range(floors):
            k, full, lit = r(), r(), False
            share = busy * (2.4 if full < .16 else .25 if full < .45 else 1)
            level, warmth = .34 + .4 * r(), k
            for i in range(nx):
                lit = r() < (.86 if lit and share > .05 else min(.9, share * .55))
                if not lit:
                    level, warmth = .22 + .62 * r() ** 1.6, r()
                    continue
                u0, v0 = -span / 2 + i * cell, z + j * fl
                q = [p(u0 + a * cell, v0 + c * fl, .012) for a, c in ((gl, gb), (gr, gb), (gr, gt), (gl, gt))]
                b.panes.append((q, level * (.8 + .3 * r()), warmth, r(), kind != "curtain"))
    return z + h


def ground(b, x, y, z, w, d, tint, entrance):
    """Lobby and shop fronts: granite foot, wide glass, stone or metal frames, a sign band on top."""
    r = b.r
    front = [0, 1, 2]
    for face in range(4):
        span = w if face in (0, 3) else d
        p = on(face, x, y, w, d)
        nx = max(1, round(span / .72))
        cell = span / nx
        b.m["shop"].quad((p(-span / 2, z, -.05), p(span / 2, z, -.05), p(span / 2, z + GROUND, -.05), p(-span / 2, z + GROUND, -.05)))
        if face not in front:
            continue
        warmth, glow = .25 * r(), .62 + .3 * r()
        for i in range(nx + 1):
            u = min(span / 2 - .05, max(-span / 2 + .05, -span / 2 + i * cell))
            bar(b.m["trim"], p, u - .05, u + .05, z, z + GROUND - .1, .02, tint)
        bar(b.m["dark"], p, -span / 2, span / 2, z, z + .05, .03)
        bar(b.m["trim"], p, -span / 2, span / 2, z + GROUND - .11, z + GROUND, .035, tint)
        for i in range(nx):
            if r() < .9:
                u0 = -span / 2 + i * cell
                q = [p(u, v, -.035) for u, v in ((u0 + .05, z + .05), (u0 + cell - .05, z + .05), (u0 + cell - .05, z + GROUND - .11), (u0 + .05, z + GROUND - .11))]
                b.panes.append((q, glow * (.8 + .3 * r()), warmth, r(), 0))
        if entrance is not None and face == entrance:
            cx, cy, _ = p(0, 0, .02)
            put("entrance", cx, cy, z - .02, {0: 0, 1: math.pi / 2, 2: -math.pi / 2}[face], 1)
    return z + GROUND


def top(b, x, y, z, w, d, tint, dark=False, cornice=0.):
    """Roof with a parapet; stone buildings get a cornice that stands out."""
    m = b.m["dark" if dark else "trim"]
    if cornice:
        m.ring(x, y, z, w + 2 * cornice, d + 2 * cornice, cornice + .1, .07, tint, True)
        m.ring(x, y, z - .07, w + cornice, d + cornice, cornice / 2 + .02, .07, tint, True)
        z += .07
    b.m["roof"].quad([(x + a * (w / 2 - .02), y + e * (d / 2 - .02), z + .02) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.ring(x, y, z, w + .02, d + .02, .07, .16, tint)
    return z + .02


def clutter(b, x, y, z, w, d, tall, taken=None):
    """Roof parts on a loose grid. taken: the volume standing on this roof."""
    if min(w, d) < 1.3:
        return
    kinds = ("cooler", "unit", "house", "vent", "tank") if tall else ("skylight", "unit", "vent", "skylight")
    nx, ny = max(2, int(w / 1.3)), max(2, int(d / 1.3))
    house = False
    for i in range(nx):
        for j in range(ny):
            cx, cy = x + ((i + .5) / nx - .5) * (w - .5), y + ((j + .5) / ny - .5) * (d - .5)
            if taken and abs(cx - taken[0]) < taken[2] / 2 + .5 and abs(cy - taken[1]) < taken[3] / 2 + .5 or b.r() > .62:
                continue
            kind = kinds[int(b.r() * len(kinds))]
            if kind == "house" and house:
                kind = "unit"
            house |= kind == "house"
            put(kind, cx, cy, z, int(b.r() * 2) * math.pi / 2, .72 + .16 * b.r())


def crown(b, x, y, z, w, d, light):
    """Screen of louvres round the machines on a glass tower, with a thin line of light on some."""
    for i in range(6):
        b.m["dark"].ring(x, y, z + .06 + i * .08, w, d, .03, .045, (1, 1, 1), True)
    for a in (-1, 1):
        for e in (-1, 1):
            b.m["dark"].box(x + a * (w / 2 - .03), y + e * (d / 2 - .03), z, .06, .06, .56)
    if light:
        b.m["rim"].ring(x, y, z + .54, w + .02, d + .02, .03, .022)


SPOTS = json.loads(DETAILS.read_text(encoding="utf-8"))
spots = SPOTS["spots"]
for k in ("unit", "vent", "tank", "mast", "entrance", "house", "cooler", "skylight"):
    spots[k] = []
GROUPS = None                                                  # while a project building is made, its roof parts go here


def put(kind, x, y, z, turn=0., size=1.):
    (spots[kind] if GROUPS is None else GROUPS.setdefault(kind, [])).append([round(v, 3) for v in (x, z, -y, turn, size)])


def raise_building(b, kind, x, y, z, w, d, h, tint, s, entrance, busy=.3):
    """One building no higher than h. kind: curtain, stone, ribbon or brick; s: its own random number."""
    white = (1, 1, 1)
    floors = max(1, int((h - GROUND) / FLOOR))
    t = ground(b, x, y, z, w, d, tint if kind != "curtain" else (.62, .66, .72), entrance)
    tall = floors >= 6
    if kind == "curtain":
        if tall:                                               # base of two floors, a slimmer shaft, some with a second step
            t = body(b, "stone", x, y, t, w, d, 2, (.8, .84, .9), .4, low=.8)
            r0 = top(b, x, y, t, w, d, (.8, .84, .9))
            sw, sd, up = w * .82, d * .82, floors - 2
            first = int(up * .68) if s < .5 else up
            clutter(b, x, y, r0, w, d, False, (x, y, sw, sd))
            t = body(b, kind, x, y, t, sw, sd, first, tint, busy)
            if first < up:
                r0 = top(b, x, y, t, sw, sd, white, True)
                sw, sd, ox = sw * .72, sd * .78, sw * .1 * (1 if s < .25 else -1)
                x += ox
                t = body(b, kind, x, y, t, sw, sd, up - first, tint, busy)
            r0 = top(b, x, y, t, sw, sd, white, True)
            crown(b, x, y, r0, sw - .25, sd - .25, s < .3 or .5 < s < .62)
            clutter(b, x, y, r0, sw - .5, sd - .5, True)
            if s > .7:
                put("mast", x, y, r0, 0, 1.1)
        else:
            t = body(b, kind, x, y, t, w, d, floors, tint, busy)
            r0 = top(b, x, y, t, w, d, white, True)
            clutter(b, x, y, r0, w, d, False)
    elif kind == "stone":
        steps = [(1, 1)] if not tall else [(1, .58), (.78, .27), (.56, .15)] if floors > 11 else [(1, .72), (.76, .28)]
        left = floors
        for n, (k, part) in enumerate(steps):
            nf = left if n == len(steps) - 1 else max(1, round(floors * part))
            left -= nf
            t = body(b, kind, x, y, t, w * k, d * k, nf, tint, busy, low=.72 if n == 0 else .9)
            r0 = top(b, x, y, t, w * k, d * k, tint, cornice=.1 if n == 0 else .06)
            nxt = steps[n + 1][0] if n + 1 < len(steps) else 0
            clutter(b, x, y, r0, w * k, d * k, tall and not nxt, (x, y, w * nxt, d * nxt) if nxt else None)
            t = r0 - .02
        if tall and s < .4:
            put("mast", x, y, r0, 0, 1.2)
    elif kind == "ribbon":                                     # a slab, and a lower wing where there is room
        if tall:
            wing = max(2, int(floors * .55))
            r0 = top(b, x, y, t, w, d, tint)
            a = 1 if s < .5 else -1
            for ox, ww, dd, nf in ((a * w * .22, w * .54, d, floors), (-a * w * .28, w * .42, d * .82, wing)):
                e = body(b, kind, x + ox, y, t, ww, dd, nf, tint, busy, low=.75)
                clutter(b, x + ox, y, top(b, x + ox, y, e, ww + .14, dd + .14, tint), ww, dd, nf == floors)
        else:
            t = body(b, kind, x, y, t, w, d, floors, tint, busy, low=.75)
            clutter(b, x, y, top(b, x, y, t, w + .14, d + .14, tint), w, d, False)
    else:
        t = body(b, kind, x, y, t, w, d, floors, tint, busy, low=.7)
        clutter(b, x, y, top(b, x, y, t, w, d, (.9, .86, .8), cornice=.08), w, d, tall)


# ------------------------------------------------------------------ the city, on the same lots
b = Block(23)
pick = Y.rng(4)
count = {}
for x, y, w, d, h, k, s in Y.city():
    kind = "curtain" if k < .34 else "stone" if k < .62 else "ribbon" if k < .8 else "brick"
    if kind == "brick" and h > 6:                              # nobody builds towers of brick any more
        kind = "stone"
    if kind == "curtain" and h > 9:
        h *= 1.15
    count[kind] = count.get(kind, 0) + 1
    tint = TINTS[kind][int(pick() * len(TINTS[kind]))]
    b.m["trim"].box(x, y, 0, w + .62, d + .62, .12, (.62, .64, .67))                                         # pavement round the building
    face = 0 if abs(x) > 8 else 1 if x < 0 else 2              # on the avenue the doors open to the avenue
    raise_building(b, kind, x, y, .12, w, d, max(h, 1.12) * (1 if h > 3 else 1.12), tint, s, face, .26 if h > 3 else .4)
for a in (-1, 1):                                              # tall windows behind the columns of the civic hall
    body(b, "curtain", a * 8.6, 17, 1.5, 9.2, 11.6, 8, (1, 1, 1), .75, .8, .575)
body(b, "curtain", 0, 17, 9.13, 12.8, 6.8, 4, (1, 1, 1), .8, .74, .64)
for a in (-1, 1):
    for i in range(3):
        put("cooler", a * (6 + i * 3.4), 17 + (i % 2) * 5 - 2.5, 8.62, 0, 1.3)
made, n_win = b.finish("city", CITY)

# ------------------------------------------------------------------ the five buildings of the project
KINDS = ("stone", "curtain", "curtain", "ribbon", "brick")
project = []
for i, (_, _, w, d, h, _) in enumerate(Y.PROJECT):
    GROUPS = {}
    b = Block(50 + i)
    raise_building(b, KINDS[i], 0, 0, .05, w, d, h, TINTS[KINDS[i]][0], (.3, .2, .55, .3, .3)[i], 0, .62)
    parts, n = b.finish(f"project_{i}", PROJ)
    n_win += n
    project.append(dict(parts=parts, roof=GROUPS))
GROUPS = None
for k in ("roofs", "slabs"):
    SPOTS.pop(k, None)
SPOTS.update(city=made, project=project)
DETAILS.write_text(json.dumps(SPOTS, separators=(",", ":")), encoding="utf-8")

# ------------------------------------------------------------------ the hall and the shared parts from Sculta
before = set(D.objects)
bpy.ops.import_scene.gltf(filepath=str(ASM / "Sculta/Exports/WLD-04_buildings_v001.glb"))
new = [o for o in D.objects if o not in before]
hall = {}


def plain_uv(o, tile=2.):
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    co = np.array([v.co[:] for v in me.vertices], "f") / tile
    out = np.empty((len(me.loops), 2), "f")
    for q in me.polygons:
        ax = max(range(3), key=lambda k: abs(q.normal[k]))
        ids = list(q.loop_indices)
        uv = co[list(q.vertices)][:, [k for k in range(3) if k != ax]]
        out[ids] = uv - np.floor(uv.min(0))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", out.ravel())


for o in new:
    if o.type != "MESH":
        continue
    mat = o.data.materials[0].name.split(".")[0]
    w = o.matrix_world.copy()
    o.parent = None
    o.data.transform(w)
    o.matrix_world = Matrix()
    o.name = o.data.name = o.name.split(".")[0]
    o.data.materials.clear()
    o.data.materials.append(material({"STEEL": "SILVER_DARK", "STONE": "SLAB", "LAMP": "INLAY"}.get(mat, mat)))
    for c in list(o.users_collection):
        c.objects.unlink(o)
    (KIT if o.name.startswith("d_") else CITY).objects.link(o)
    if not o.name.startswith("d_"):
        hall.setdefault(mat, []).append(o)
for o in [o for o in D.objects if o not in before and o.type != "MESH"]:
    D.objects.remove(o)
for mat, objs in hall.items():
    if mat == "GLASS":                                         # the hall's windows are made above
        for o in objs:
            D.objects.remove(o)
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = "hall_" + mat.lower()
for o in list(CITY.objects) + list(KIT.objects):
    if o.name.startswith("hall_") or o not in before and o.name.startswith("d_"):
        plain_uv(o)

# ------------------------------------------------------------------ facade textures: 8 bays x 8 floors, seamless
rng = np.random.default_rng(12)
R = 1024
C = R // N


def save(name, rgb, quality=88):
    h, w = rgb.shape[:2]
    im = D.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    px4 = np.ones((h, w, 4), "f")
    px4[..., :3] = np.clip(rgb, 0, 1)[::-1]
    im.pixels.foreach_set(px4.ravel())
    s = S.render.image_settings
    s.file_format, s.quality, s.color_mode = "WEBP", quality, "RGB"
    S.view_settings.view_transform = "Raw"
    im.file_format = "WEBP"
    path = TEX / f"{name}.webp"
    im.save(filepath=str(path), quality=quality)
    print("TEXTURE", name, w, h, "KB", path.stat().st_size // 1024)
    D.images.remove(im)


def noise(n, lo, hi, stretch=1.):
    fx, fy = np.meshgrid(np.fft.fftfreq(n) * n * stretch, np.fft.fftfreq(n) * n)
    f = np.hypot(fx, fy)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1), 0)).real
    return (a - a.mean()) / a.std()


def per_cell(lo, hi):
    return np.kron(rng.uniform(lo, hi, (N, N)), np.ones((C, C)))


yy, xx = np.mgrid[0:R, 0:R]
U, W = (xx % C + .5) / C, 1 - (yy % C + .5) / C                # inside a bay: from the left, from the bottom
gx, gy = (xx + .5) / C, N - (yy + .5) / C                      # bays and floors
stain = noise(R, 2, 40, 5)                                     # long upright streaks
patch, fine = noise(R, 1, 12), noise(R, 60, 400)


def line(a, at, half):
    return np.abs(a - at) < half


def facade(name):
    gl, gr, gb, gt = GLASS[name]
    glass = (U > gl) & (U < gr) & (W > gb) & (W < gt)
    height = np.zeros((R, R))
    # the wall
    if name == "curtain":
        wall = np.array([.055, .07, .09]) * (1 + .06 * per_cell(-1, 1))[..., None]                          # coated spandrel glass
        rough, metal = np.full((R, R), .24), np.full((R, R), .55)
        for m in (line(U, 0, .03) | line(U, 1, .03), line(W, gb, .014) | line(W, 0, .02) | line(W, 1, .02)):
            wall[m], rough[m], metal[m], height[m] = (.2, .22, .25), .42, .85, 2.
    else:
        base = dict(stone=(.27, .255, .235), ribbon=(.22, .22, .222), brick=(.24, .125, .09))[name]
        wall = np.array(base) * (1 + .05 * patch + .05 * fine - .07 * np.clip(stain, 0, 3))[..., None]
        rough, metal = .84 + .05 * fine, np.zeros((R, R))
        height += .16 * fine
        if name == "brick":
            row = np.floor(gy * 24)
            col = gx * 7 + (row % 2) * .5
            tone = rng.uniform(.74, 1.18, (24 * N, 7 * N + 1))[(row.astype(int)) % (24 * N), np.floor(col).astype(int) % (7 * N)]
            mortar = (gy * 24 % 1 < .14) | (col % 1 < .05)
            wall *= tone[..., None]
            wall[mortar] = np.array([.2, .185, .17])
            height -= mortar * .8
        else:
            joint = (gy * 4 % 1 < .035) | ((gx * 2 + np.floor(gy * 4) % 2 * .5) % 1 < .02) if name == "stone" else (gx / 2 % 1 < .012) | line(W, .02, .012) | line(W, .4, .01)
            block = rng.uniform(.93, 1.05, (N * 4, N * 2 + 1))[np.floor(gy * 4).astype(int) % (N * 4), np.floor(gx * 2 + np.floor(gy * 4) % 2 * .5).astype(int) % (N * 2)]
            wall *= block[..., None]
            wall[joint] *= .5
            height -= joint * 1.2
        near = np.clip(1 - (gb - W) / .2, 0, 1) * (W < gb) * (U > gl - .03) * (U < gr + .03)                 # rain marks under the sills
        wall *= (1 - .3 * near * np.clip(.6 + .5 * stain, 0, 1))[..., None]
    # frame, panes, blinds; every pane leans a little, so each mirrors its own piece of sky
    out = wall.copy()
    f = dict(curtain=.0, stone=.045, ribbon=.02, brick=.05)[name]
    inner = (U > gl + f) & (U < gr - f) & (W > gb + f) & (W < gt - f)
    bars = dict(curtain=line(U, 2, 0), stone=line(U, .5, .018) | line(W, gt - .2, .013), ribbon=line(U, .5, .012), brick=line(U, .5, .016) | line(W, (gb + gt) / 2, .018))[name]
    frame_ = glass & (~inner | bars)
    out[frame_], rough, metal = (.11, .12, .13), np.where(frame_, .45, rough), np.where(frame_, .7, metal)
    height = np.where(frame_, -.5, height)
    pane = glass & ~frame_
    tone = per_cell(.75, 1.25)
    deep = np.clip((gt - W) / .16, 0, 1) if name in ("stone", "brick") else np.ones((R, R))                  # shade of the lintel
    colour = np.array([.15, .185, .215]) * (tone * (.45 + .55 * deep))[..., None]
    out[pane] = colour[pane]
    rough, metal = np.where(pane, .07, rough), np.where(pane, .82, metal)
    drop = per_cell(0, 1)
    blind = pane & (per_cell(0, 1) < .36) & (W > gt - (gt - gb) * (.25 + .6 * drop))
    slat = .8 + .2 * ((W * 26) % 1 > .3)
    out[blind] = (np.array([.12, .125, .13]) * (slat * (.55 + .45 * deep))[..., None])[blind]
    rough, metal = np.where(blind, .3, rough), np.where(blind, .3, metal)
    height = np.where(pane, -1.2, height)
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * .22, (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * .22
    dx, dy = np.where(pane, per_cell(-.03, .03) + dx + .006 * patch, dx), np.where(pane, per_cell(-.03, .03) + dy, dy)
    v = np.dstack([-dx, -dy, np.ones_like(dx)])
    v = v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5
    save(f"{name}_color", np.clip(out, 0, 1) ** (1 / 2.2), 86)
    save(f"{name}_orm", np.dstack([np.ones((R, R)), rough, metal]), 84)
    save(f"{name}_normal", v, 90)


for kind in GLASS:
    facade(kind)

# ------------------------------------------------------------------ the offices behind the lit panes: 4 x 4 rooms, looked into from outside
cw, ch = 192, 192
atlas = np.zeros((ch * 4, cw * 4, 3), "f")
y1, x1 = (np.mgrid[0:ch, 0:cw] + .5) / ch
for k in range(16):
    m = .15 + .06 * rng.random()
    left, right, up, down = x1, 1 - x1, y1, 1 - y1
    near = np.minimum(np.minimum(left, right), np.minimum(up, down))
    depth = np.clip(near / m, 0, 1)
    ceil_, floor_ = (up <= near) & (up < m * 1.5), (down <= near) & (down < m)
    wall = np.array([(.62, .6, .56), (.5, .52, .54), (.66, .62, .52), (.44, .47, .5)][k % 4])
    img = np.ones((ch, cw, 1)) * wall * (.62 + .38 * np.clip(1 - y1, 0, 1))[..., None]
    img[(near < m) & ~ceil_ & ~floor_] *= .7
    img[ceil_] = .58
    img[floor_] = (.17, .16, .15)
    glow = np.zeros((ch, cw))
    for a in ((.3, .7), (.5,), (.22, .5, .78))[k % 3]:          # light panels in the ceiling, and their glow on the wall
        img[line(x1, a, .075) & line(y1, m * .55, .022)] = 2.
        glow += np.exp(-((x1 - a) / .16) ** 2 - ((y1 - m) / .22) ** 2)
    img *= (.72 + .5 * np.clip(glow, 0, 1.2))[..., None]
    if k % 8 != 7:
        top_, n_desk = .66 + .04 * rng.random(), 1 + k % 3
        for a in np.linspace(.5 / n_desk, 1 - .5 / n_desk, n_desk):
            a = a * .76 + .12
            img[line(x1, a, .13) & line(y1, top_, .012)] = (.3, .24, .18)
            img[line(x1, a, .12) & (y1 > top_) & (y1 < top_ + .16)] *= .45
            img[line(x1, a - .02, .05) & line(y1, top_ - .06, .036)] = (.04, .05, .06)
            if k % 2:
                img[line(x1, a - .02, .043) & line(y1, top_ - .06, .029)] = (.4, .62, .85)
            chair = (((x1 - a - .07) / .035) ** 2 + ((y1 - top_ - .01) / .07) ** 2) < 1
            img[chair] = (.07, .08, .1)
    if k in (1, 6, 10, 13):                                     # somebody still at work
        a = .3 + .4 * rng.random()
        img[(((x1 - a) / .03) ** 2 + ((y1 - .5) / .036) ** 2 < 1) | ((((x1 - a) / .06) ** 2 + ((y1 - .67) / .14) ** 2 < 1) & (y1 < .82))] = (.08, .08, .1)
    if k in (2, 9, 12):                                         # shelves
        for q in (.34, .44, .54):
            img[line(y1, q, .005) & (x1 > .24) & (x1 < .76)] = (.2, .16, .12)
            for a in np.arange(.26, .75, .026):
                if rng.random() < .8:
                    img[line(x1, a, .009) & (y1 < q) & (y1 > q - .03 - .045 * rng.random())] = rng.uniform(.1, .5, 3)
    if k in (4, 11):                                            # plant and a picture
        img[(((x1 - .8) / .07) ** 2 + ((y1 - .62) / .12) ** 2) < 1] = (.1, .17, .09)
        img[line(x1, .4, .12) & line(y1, .4, .07)] = (.24, .3, .36)
    if k in (0, 3, 5, 8, 14, 15):                               # blinds, part way down, light through them
        end = .2 + .75 * rng.random()
        img = np.where(((y1 < end) & ((y1 * 30) % 1 < .78))[..., None], np.array([.55, .53, .48]) * (.75 + .25 * depth)[..., None], img)
    atlas[(k // 4) * ch:(k // 4 + 1) * ch, (k % 4) * cw:(k % 4 + 1) * cw] = img * (.68 + .32 * depth)[..., None] / 2
save("rooms", atlas, 90)

# ------------------------------------------------------------------ export
world = [o for o in S.objects if o.type == "MESH"]
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in world}
bpy.ops.object.select_all(action="DESELECT")
for o in world:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "world.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                          export_vertex_color="ACTIVE", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                          export_draco_position_quantization=16, export_draco_texcoord_quantization=14, export_draco_color_quantization=12)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
print("BUILDINGS", count, "WORLD MB", round((OUT / "world.glb").stat().st_size / 1e6, 2), "triangles", sum(tris.values()), "lit panes", n_win)
print("HEAVY", sorted(((v, k) for k, v in tris.items()), reverse=True)[:14])
print("SPOTS", {k: len(v) for k, v in spots.items()}, "MESHES", [m[0] for m in made])
