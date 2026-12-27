"""LCG06 The World of Connectivity: the whole inside of the router as one animated set (LCG06.md). Times: ../story_v005.json, T in seconds of the whole story.
blender -b --factory-startup --python-exit-code 3 -P world06.py -- land                      the board with its wiring, once: ../World/land_v001.blend
blender -b --factory-startup --python-exit-code 3 -P world06.py -- look OUT 5,8.2,.. [W H]    quick grey pictures (Workbench, no film light) to check shape and movement
blender -b --factory-startup --python-exit-code 3 -P world06.py -- movie OUT.mp4 T0 T1 FPS [W H]    the same as a moving preview
blender -b --factory-startup --python-exit-code 3 -P world06.py -- save OUT.blend             everything with keyframes, to open in Blender
blender -b --factory-startup --python-exit-code 3 -P world06.py -- film OUTDIR FIRST LAST       grey WebP pictures for the homepage; picture i shows T = i / 15 + 3.4 (WEB0)
blender -b --factory-startup --python-exit-code 3 -P world06.py -- map OUT.json                where the client panels, sector names and figures stand in every one of these pictures
blender -b --factory-startup --python-exit-code 3 -P world06.py -- enter OUTDIR 0,12,.. [W H]        pictures of the router that opens (enter06.py); writes also OUTDIR/cams.json
blender -b --factory-startup --python-exit-code 3 -P world06.py -- through OUTDIR 48,49,..         the set seen by the cameras of these pictures, for the melt in pack08.py
Lengths in mm at set size, z = 0 top of the board, front = -Y, the way goes to +Y. The desk parts of scenes 00 and 07 are not here."""
import json
import math
import random
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import set06 as X                                                     # noqa: E402
from set06 import K, empty, glow, wire                                # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
FILM = Path(__file__).resolve().parents[1]
WORLD = FILM / "World"
STORY = json.loads((FILM / "story_v005.json").read_text())
T_ = STORY["scenes"]                                                   # scene -> [start, end]
STOP = STORY["stops"]
ss, mix, key = K.ss, K.mix, K.key
T0 = time.time()
WEB0, WEB1, WEBFPS = 3.4, 75.4, 15                                     # the part that is built, for the homepage (pack08.py)
MOVES = []

BLUE, GREEN, GOLD, VIOLET = (.05, .24, 1), (.03, .85, .30), (1, .50, .06), (.36, .12, 1)
ICE = (.35, .62, 1)
# where everything stands: one way to the north
LAND, CPU, RINGS, JOIN, MEET, CORE = (0, -1900), (0, 0), (0, 900), (0, 2650), (0, 4250), (0, 5300)
FIELDS = (((0, 1720), 12, 9), ((-1350, 1950), 9, 9), ((1350, 1950), 9, 9))
SITES = {"Public": (-900, 3350), "Regulated": (0, 3450), "Scaled": (900, 3350)}
HUB = {"Government": ((-1250, 5300), BLUE, 12, 6), "Healthcare": ((-470, 6000), GREEN, 4, 4), "Financial Services": ((470, 6000), GOLD, 3, 3), "Enterprise": ((1250, 5300), VIOLET, 24, 6)}
RZ = 372                                                              # middle of the fourteen rings


def seats(name):
    """Place of every client receiver: (x, y, height of its panel). The front row comes first and stands lowest."""
    (x, y), _, n, wide = HUB[name]
    rows = math.ceil(n / wide)
    return [(x + (i % wide - (wide - 1) / 2) * 142, y - 300 - 142 * (rows - 1 - i // wide), 26 + 84 * (i // wide)) for i in range(n)]


def light(rgb, k=.5):
    return tuple(mix(v, 1, k) for v in rgb)


# ---------------------------------------------------------------- ways of the signal: [points, start, seconds, colour, lines]
def ways():
    s, st = T_, STOP
    out = [([LAND, (0, -1250), (60, -1190), (60, -520), (0, -460), (0, -150)], s["00"][0] + 3.6, 4.4, BLUE, 5),
           ([(0, 150), (0, 720)], s["02"][0] - .5, 1.0, BLUE, 5), ([(0, 980), (0, 1290)], st["Years"] + .8, .8, BLUE, 5),
           ([(0, 2130), (0, 2500)], s["03"][0] - .6, 1.2, BLUE, 5)]
    for x in (-1, 1):
        out.append(([(160 * x, 1300), (560 * x, 1240), (880 * x, 1560), (900 * x, 1900)], st["Enterprises"] + .6, 1.0, BLUE, 5))
    a, b, c = SITES.values()
    out += [([(-150, 2650), (-560, 2650), (-900, 2990), (-900, 3130)], s["03"][0] + 1.0, 1.1, BLUE, 4),
            ([(0, 2800), (0, 3080), (-400, 3080), (-440, 3120), (-440, 3410), (-400, 3450), (-325, 3450)], s["03B"][0] - .3, 1.2, BLUE, 4),
            ([(150, 2650), (560, 2650), (900, 2990), (900, 3060)], s["03C"][0] - .4, 1.0, BLUE, 4)]
    go = s["03C"][1] - 1.7                                              # the three join
    out += [([(-900, 3570), (-900, 3800), (-450, 4250), (-20, 4250)], go, 1.3, BLUE, 4), ([(325, 3450), (420, 3450), (460, 3490), (460, 3700), (0, 4160), (0, 4250)], go, 1.3, BLUE, 4),
            ([(900, 3690), (900, 3800), (450, 4250), (20, 4250)], go, 1.3, BLUE, 4), ([MEET, (0, 5070)], s["03C"][1] - .5, 1.9, BLUE, 6)]
    for n, ((x, y), col, *_r) in HUB.items():
        m = 1 if x > 0 else -1
        out.append(([(m * 215, 5300), (x - m * 290, 5300)] if abs(x) > 900 else [(m * 110, 5490), (m * 110, 5620), (m * 450, 5960), (m * 450, 6000)][:3], s["04"][0] + 1.9, 1.0, col, 5))
    return out


# ---------------------------------------------------------------- the board, made once
class Land(X.Board):
    """The board keeps its sleeping routes in groups by their distance from the processor, so that the energy can spread outwards."""

    def scatter(self, parts, bundles, share=.30):
        rest = X.wire
        X.wire = lambda n, pts, r, m, parent=None: SimpleNamespace(color=None)
        super().scatter(parts, bundles)
        X.wire = rest

    ONE = {}

    def place(self, n, x, y, t):
        """Every small part is one object; equal ones share their mesh."""
        if n not in self.ONE:
            names, k, step = {"caps": (("n2_cap", "n2_cap_ends"), 5, 19), "res": (("n2_res", "n2_res_ends"), 4, 17), "chip": (("n2_chip", "n2_chip_leads"), 1, 0), "memory": (("n2_memory", "n2_memory_pads"), 1, 0),
                              "so": (("n2_so", "n2_so_leads"), 1, 0), "coil": (("n2_coil", "n2_coil_ends"), 1, 0), "can": (("n2_can", "n2_can_base"), 1, 0), "crystal": (("n2_crystal",), 1, 0), "socket": (("n2_socket",), 1, 0)}[n]
            self.ONE[n] = joined(names, k, step)
        K.obj(n, self.ONE[n], None, None, (x, y, 0), (0, 0, t))

    def bundle(self, pts, n=6, pitch=6.4, w=2.6, vias=(False, True), force=False):
        ok = super().bundle(pts, n, pitch, w, vias, force)
        if ok and not force:
            self.lines = getattr(self, "lines", [])
            for q in range(0, n, 3):
                self.lines.append([(*v, .9) for v in self.side(pts, (q - (n - 1) / 2) * pitch)])
        return ok


def library():
    """All cleaned parts. Kept in ../World/parts_v001.blend and made again when a GLB or set06.py is newer."""
    store = WORLD / "parts_v001.blend"
    src = [X.GROUP / f"Sculta/Exports/{n}.glb" for n in ("WC_v001", "NET_v002")] + [Path(X.__file__)]
    if not store.exists() or store.stat().st_mtime < max(f.stat().st_mtime for f in src):
        parts = {}
        for f in src[:2]:
            X.load(f.stem)
            parts.update(X.LIBR)
        for n, me in parts.items():
            me["part"] = n
        WORLD.mkdir(exist_ok=True)
        bpy.data.libraries.write(str(store), set(parts.values()), fake_user=True, compress=True)
        X.LIBR.update(parts)
        return
    with bpy.data.libraries.load(str(store)) as (a, b):
        b.meshes = a.meshes
    for me in b.meshes:
        n = me.materials[0].name.split(".")[0]
        me.materials[0] = K.MATS.setdefault(n, me.materials[0])          # one material for each name, also for what is made later
        X.LIBR[me["part"]] = me


def land():
    library()
    b = Land(4300, 8600, 6, (0, 2100))
    b.block(*CPU, 340, 340)
    b.block(*RINGS, 620, 260)
    for (x, y), nx, ny in FIELDS:
        b.block(x, y, nx * 90 + 30, ny * 90 + 30)
    b.block(*JOIN, 340, 340)
    b.block(*SITES["Public"], 690, 460)
    b.block(*SITES["Regulated"], 690, 290)
    b.block(*SITES["Scaled"], 680, 680)
    b.block(*CORE, 860, 860)
    for n, ((x, y), _c, k, wide) in HUB.items():
        rows = math.ceil(k / wide)
        b.block(x, y, 620, 380)
        b.block(x, y - 230 - 71 * rows, wide * 142 + 10, 142 * rows + 90)
    for pts, _t, _l, _c, n in ways():
        b.bundle(pts, n, 7, 3.4, (True, True), True)
    R = random.Random(4)
    tower = joined(("w2_tower", "w2_tower_base", "w2_tower_feet"))
    for i in range(26):                                                # towers beside the first way
        y = -1760 + 62 * i
        x = (1 if i % 2 else -1) * R.choice((190, 250, 330, 420, 520))
        if b.free(x, y, 116, 130, 2):
            b.block(x, y, 116, 130, 2)
            K.obj("tower", tower, None, None, (x, y, 0), (0, 0, R.choice((0, 90, 180)))).scale = (R.choice((.8, 1, 1.15)),) * 3
    b.scatter(520, 700)
    b.done()
    bins = {}
    for pts in b.lines:
        d = min(math.hypot(p[0] - CPU[0], p[1] - CPU[1]) for p in pts)
        if R.random() < .34:
            bins.setdefault((int(d // 150), R.randrange(3)), []).append([Vector(p) for p in pts])
    for (d, c), lines in bins.items():
        o = X.threads(f"web_{d:03}_{c}", lines, .75, glow(), (BLUE, ICE, (.03, .55, .60))[c], .3)
        o["far"] = d * 150.
    WORLD.mkdir(exist_ok=True)
    for me in [m for m in bpy.data.meshes if not m.users]:
        bpy.data.meshes.remove(me)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORLD / "land_v001.blend"), compress=True)
    print("LAND", len(bpy.data.objects), "objects", len(b.lines), "lines", len(bins), "groups", round(time.time() - T0), "s")


# ---------------------------------------------------------------- small helpers
def part(names, parent=None, at=(0, 0, 0), turn=(0, 0, 0), scale=1.):
    """Several library parts that move as one."""
    e = empty(names[0] if isinstance(names, tuple) else names, parent, at, turn)
    for n in names if isinstance(names, tuple) else (names,):
        X.P(n, e)
    e.scale = (scale,) * 3
    return e


TREE = {}


def hide(o, h=True):
    """Switches a thing and everything on it off or on; does nothing when it is so already."""
    if o.name not in TREE:
        TREE[o.name] = [[o, *o.children_recursive], None]
    t = TREE[o.name]
    if t[1] != h:
        t[1] = h
        for c in t[0]:
            c.hide_render = h
            if c is not o and c.name in TREE:                            # what is switched by itself decides again
                TREE[c.name][1] = None


def move(o, at=None, turn=None):
    if at is not None:
        o.location = Vector(at) * X.MM
    if turn is not None:
        o.rotation_euler = [math.radians(v) for v in turn]


def ball(r, rgb, parent=None, k=1., at=(0, 0, 0)):
    o = X.beads("packet", [((0, 0, 0), r)], light(rgb, .45), k)
    o.parent = parent
    o.location = Vector(at) * X.MM
    return o


def along(pts, u):
    """Point at share u of a polyline."""
    V = [Vector(p) if len(p) == 3 else Vector((*p, 0)) for p in pts]
    L = [(b - a).length for a, b in zip(V, V[1:])]
    s = K.clamp(u) * sum(L)
    for a, b, l_ in zip(V, V[1:], L):
        if s <= l_:
            return a.lerp(b, s / max(l_, 1e-6))
        s -= l_
    return V[-1]


def signal(pts, t0, long, rgb, n=5, k=.5, z=1.6, stream=0., until=1e9):
    """A lit way: a bright head with a tail runs along it and leaves the copper glowing. stream: later packets per second."""
    lines = [wire("way", [(*v, z) for v in X.Board.side(pts, (i - (n - 1) / 2) * 7)], 1.1, glow()) for i in range(n)]
    for i, o in enumerate(lines):
        o.color = (*(light(rgb, .1) if i % 2 == 0 else rgb), k)
    head = [ball(r, rgb) for r in (6.5, 4.5, 3)]
    size = sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))
    more = [ball(3.4, rgb) for _ in range(3)] if stream else []

    def pose(t):
        u = (t - t0) / long
        fade = 1 - ss(until, until + .8, t)
        for i, o in enumerate(lines):
            K.run(o, u, 0, k * fade * (1 if i % 2 == 0 else .45))
        for i, o in enumerate(head):
            v = u - i * 26 / size
            K.show(o, 1.4 if 0 < v < 1 else 0)
            o.location = (along(pts, v) + Vector((0, 0, 8))) * X.MM
        for i, o in enumerate(more):
            v = ((t - t0 - long) * stream + i / 3) % 1
            K.show(o, 1.1 * fade if t > t0 + long else 0)
            o.location = (along(pts, v) + Vector((0, 0, 6))) * X.MM
    MOVES.append(pose)


SHELL = {}


def wave(c, t0, reach, rgb, long=1.6, k=.8):
    """One electromagnetic wave: a clear shell of fine particles with three thin rings on the board."""
    if "p" not in SHELL:
        R = random.Random(9)
        pts = []
        for _ in range(900):
            z, a = R.random() ** 1.3, R.random() * 6.2832
            q = math.sqrt(1 - z * z) * R.uniform(.985, 1.0)
            pts.append(((1000 * q * math.cos(a), 1000 * q * math.sin(a), 1000 * z), R.choice((1.6, 2.4, 3.4))))
        SHELL["p"] = X.beads("shell", pts, rgb, 0, 1)
        SHELL["r"] = X.threads("shell_rings", [[Vector((q * math.cos(a * math.pi / 60), q * math.sin(a * math.pi / 60), 3)) for a in range(121)] for q in (1000, 955, 890)], 1.6, glow(), rgb, 0)
        K.show(SHELL["p"], 0)
        K.show(SHELL["r"], 0)
    objs = []
    for n in ("p", "r"):
        o = SHELL[n].copy()
        X.bpy.context.scene.collection.objects.link(o)
        o.location = Vector(c if len(c) == 3 else (*c, 0)) * X.MM
        objs.append(o)

    def pose(t):
        u = (t - t0) / long
        v = 1 - (1 - K.clamp(u)) ** 1.7
        for o in objs:
            o.scale = (max(.001, v * reach / 1000),) * 3
            K.show(o, k * ss(0, .08, u) * (1 - ss(.45, 1, u)) if 0 < u < 1 else 0, light(rgb, .2))
    MOVES.append(pose)


def bake_in(t, a, b, c, d):
    """0 before a, 1 between b and c, 0 again after d."""
    return ss(a, b, t) * (1 - ss(c, d, t))


# ---------------------------------------------------------------- 00 inside, 01
def arrival():
    s = part(("w1_shield", "w1_collar"), None, (0, LAND[1] + 20, 1250))

    def pose(t):
        hide(s, t > T_["01"][0] + 1)
    MOVES.append(pose)


def processor():
    e = part(("n3_base", "n3_lid", "n3_leads"), None, (*CPU, 0), scale=1.5)
    on = T_["00"][0] + 8.0
    rim = wire("rim", [(*p, 2) for p in K.rr(330, 330, 12)] + [(*K.rr(330, 330, 12)[0], 2)], 1.6, glow())
    tie = sign((*CPU, 0), 232, 1.25)
    web = sorted((o for o in bpy.data.objects if o.name.startswith("web_")), key=lambda o: o.name)

    def pose(t):
        K.show(rim, .9 * ss(on - .1, on + .3, t), BLUE)
        tie(ss(on, on + .8, t))
        for i, o in enumerate(web):
            t1 = on + .15 + o["far"] / 1150
            idle = .035 + .10 * ss(t1 + .1, t1 + .9, t) + .10 * max(0, math.sin(t * .9 - o["far"] / 260 + i % 3)) * ss(t1 + 1, t1 + 2, t)
            K.run(o, ss(t1 - .1, t1 + .8, t) if t < t1 + .9 else 1, 0, (idle + .75 * K.flash(t1 + .3, t, 1.1)) if t > t1 - .1 else 0)
    MOVES.append(pose)
    wave((0, 0, 40), on + .25, 1500, BLUE, 2.2)
    R = random.Random(5)
    for i in range(14):                                                # communication structures that answer each other
        a = i * 137.5
        d = 560 + 95 * i
        x, y = CPU[0] + d * math.sin(math.radians(a)), CPU[1] + d * .8 * math.cos(math.radians(a))
        if abs(x) < 190 or math.hypot(x, y - RINGS[1]) < 480 or abs(x) > 2000 or any(abs(x - fx) < nx * 45 + 110 and abs(y - fy) < ny * 45 + 110 for (fx, fy), nx, ny in FIELDS):
            continue
        part(("n7_base", "n7_pins", "n7_board", "n7_trace"), None, (x, y, 0), (0, 0, R.uniform(-35, 35)), .9)
        for j in range(3):
            wave((x, y, 210), on + .7 + d / 1150 + j * 1.9, 330, ICE, 1.5, .7)
    del e


def only_tie(me):
    """Leaves the two blue wings and the tie of the wall sign; the letters go."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    todo, drop = set(bm.verts), []
    while todo:
        piece, edge = set(), [todo.pop()]
        while edge:
            v = edge.pop()
            piece.add(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in todo:
                    todo.discard(w)
                    edge.append(w)
        x0, x1, y0, y1 = (f(v.co[i] for v in piece) for i in (0, 1) for f in (min, max))
        if not (y0 > .3 and x0 > -5 and x1 < -2 or x0 > -4.4 and x1 < -2.6 and y1 - y0 > 2.5):
            drop += piece
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(3.49, -.03, 0))
    bm.to_mesh(me)
    bm.free()


def sign(at, z, size):
    """The MindPROS tie (AST-014). Returns a function that lights it (0 to 1)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(FILM / "Art/mindpros_sign.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = empty("mindpros", None, (at[0], at[1], z))
    root.scale = (size,) * 3
    looks = {"logo_white": ((.86, .89, .93), .35), "logo_blue": ((.0, .33, .84), .7), "logo_silver": ((.62, .67, .74), .25), "logo_glow": (None, 1.5)}
    lit = []
    for o in new:
        n = o.name.split(".")[0]
        if o.type == "MESH" and n in looks:
            me = o.data.copy()
            me.transform(o.matrix_world)
            only_tie(me)
            if not me.vertices:
                continue
            rgb, k = looks[n]
            m = glow() if rgb is None else K.mat("S_" + n, rgb, .2, .2, .05, .04, coat=1, emit=.01)
            me.materials.clear()
            me.materials.append(m)
            p = bpy.data.objects.new("tie_" + n, me)
            bpy.context.scene.collection.objects.link(p)
            p.parent, p.rotation_euler, p.scale = root, (math.pi / 2, 0, 0), (270 / 4463,) * 3
            lit.append((p, m, rgb, k))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)

    def show(v):
        for p, m, rgb, k in lit:
            if rgb is None:
                K.show(p, k * v, (.04, .36, 1))
            else:
                m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .02 + k * v
                p["preview"] = tuple(c * mix(.22, 1, v) for c in rgb)
                p.color = (*p["preview"], 1)
    return show


# ---------------------------------------------------------------- 02
def rings():
    part(("w4_cradle", "w4_rail", "w4_feet"), None, (*RINGS, 0))
    R = random.Random(14)
    t0 = T_["02"][0] + .5
    items = []
    for i in range(14):
        e = part(f"w4_ring_{i + 1:02}", None, (*RINGS, RZ))
        r = 79 + 20 * i
        ring = wire("ring_light", [(r * math.cos(a * math.pi / 48), -9.2, r * math.sin(a * math.pi / 48)) for a in range(97)], 1.5, glow(), e)
        items.append((e, ring, (R.choice((-1, 1)) * R.uniform(28, 62), R.uniform(-180, 180), R.choice((-1, 1)) * R.uniform(18, 50)), t0 + .25 + .13 * i))

    def pose(t):
        for i, (e, ring, (tx, ty, tz), t1) in enumerate(items):
            free = ss(t0 - .65 + .02 * i, t0 + .2 + .02 * i, t) * (1 - ss(t1, t1 + .9, t))   # calm behind the tie, then all open;                              # each one swings into the plane of the others
            move(e, None, (tx * free, ty * free + (t - t1) * (9 if i % 2 else -9) * ss(t1, t1 + 2, t), tz * free))
            K.show(ring, .55 * ss(t1, t1 + .25, t) + 1.2 * K.flash(t1 + .1, t, .6), light(BLUE, .15 + .03 * i))
    MOVES.append(pose)
    done = t0 + .25 + .13 * 13 + .7
    wave((*RINGS, RZ), done, 900, ICE, 1.8)


def joined(names, k=1, step=0):
    """Parts as one mesh (k times in a row), for things that stand a hundred times."""
    import bmesh
    bm, mats = bmesh.new(), []
    for i, n in enumerate(names):
        me = X.LIBR[n]
        for j in range(k):
            a, v0 = len(bm.faces), len(bm.verts)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            bm.verts.ensure_lookup_table()
            for f in bm.faces[a:]:
                f.material_index = i
            for v in bm.verts[v0:]:
                v.co.y += (j - (k - 1) / 2) * step * X.MM
        mats.append(me.materials[0])
    me = bpy.data.meshes.new(names[0])
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def fields():
    me = joined(("w5_base", "w5_mast", "w5_dish"))
    R = random.Random(21)
    for f, ((x, y), nx, ny) in enumerate(FIELDS):
        t0 = STOP["Enterprises"] - 1.0 if f == 0 else STOP["Organizations"] - 1.2 + .15 * f
        start = Vector((x if f == 0 else x * .65, y - ny * 45 - 60))
        bins = {}
        for i in range(nx * ny):
            p = Vector((x + (i % nx - (nx - 1) / 2) * 90, y + (i // nx - (ny - 1) / 2) * 90))
            o = K.obj("receiver", me, None, None, (*p, 0), (0, 0, R.uniform(-24, 24)))
            o.scale = (R.uniform(.92, 1.15),) * 3
            bins.setdefault(int((p - start).length // 45), []).append(p)
        groups = []
        for d, pts in bins.items():
            tip = X.beads("tips", [((*p, 71), 3.6) for p in pts], light(BLUE, .4), 0)
            back = X.threads("answers", [[Vector((*p, 74)), Vector((*((p + start) / 2 if f else (p + Vector(RINGS)) / 2), 190 + d * 4)), Vector((*(start if f else Vector(RINGS)), 90 if f else RZ))] for p in pts[::2]], .55, glow(), ICE, 0)
            groups.append((tip, back, t0 + d * .055))

        def pose(t, groups=groups):
            for tip, back, t1 in groups:
                K.show(tip, .75 * ss(t1, t1 + .15, t) + 1.4 * K.flash(t1, t, .5))
                K.run(back, (t - t1 - .15) / .8, (t - t1 - .55) / .8, .8)
        MOVES.append(pose)
        for j in range(3):
            wave((*start, 20), t0 + j * 1.7, nx * 95, BLUE, 1.5, .8 if j == 0 else .35)


# ---------------------------------------------------------------- 03
def junction():
    t0 = T_["03"][0] + .45
    part(("w6_house", "w6_contacts"), None, (*JOIN, 0), scale=1.7)
    e = part(("w6_rotor", "w6_track", "w6_hub"), None, (*JOIN, 0), scale=1.7)
    core = ball(12, BLUE, None, 1, (*JOIN, 62))

    def pose(t):
        move(e, None, (0, 0, key(t, (t0 - .6, 38.), (t0 + .1, 90.), (T_["03B"][0] - .9, 90.), (T_["03B"][0] - .4, 90.), (T_["03C"][0] - 1.0, 90.), (T_["03C"][0] - .5, 180.))))
        K.show(core, .8 * ss(t0, t0 + .2, t) + 1.2 * K.flash(t0, t, .7), light(BLUE, .3))
    MOVES.append(pose)
    wave((*JOIN, 40), t0, 420, BLUE, 1.0)


def public():
    """Six switches. The signals come at different moments; the switches turn until all channels line up; then everything leaves together."""
    x0, y0 = SITES["Public"]
    t0, go = T_["03A"][0] + .2, STOP["Public"] - .4
    R = random.Random(31)
    for i in range(6):
        x, y = x0 + (i % 3 - 1) * 216, y0 + (i // 3 - .5) * 216
        part(("w6_house", "w6_contacts"), None, (x, y, 0))
        e = part(("w6_rotor", "w6_track", "w6_hub"), None, (x, y, 0))
        lit = [wire("channel", [(-70, -5.2 + 5.2 * j, 20.4), (70, -5.2 + 5.2 * j, 20.4)], .9, glow(), e) for j in range(3)]
        gate = None
        if i % 3 < 2:
            part("w6_post", None, (x + 108, y, 0), (0, 0, 90))
            gate = part("w6_gate", None, (x + 108, y, 0), (0, 0, 90))
        a0, a1, t1 = R.choice((-1, 1)) * R.uniform(50, 130), R.choice((-1, 1)) * R.uniform(20, 60), t0 + .22 * i
        arrive = t0 + .1 + .31 * ((i * 5) % 6)

        def pose(t, e=e, lit=lit, gate=gate, a0=a0, a1=a1, t1=t1, arrive=arrive, y=y, x=x):
            move(e, None, (0, 0, key(t, (t1, a0), (t1 + .8, a1), (go - .75, a1), (go - .1, 0.))))
            k = .35 * ss(arrive, arrive + .2, t) * (.6 + .4 * math.sin(t * 9 + arrive * 5) * (1 - ss(go - .3, go, t))) + .5 * ss(go - .1, go + .1, t)
            for o in lit:
                K.show(o, k, light(BLUE, .2))
            if gate:
                move(gate, (x + 108, y, 34 * ss(go - .35, go, t)))
        MOVES.append(pose)
        if i % 3 == 0:
            signal([(x - 300, y - 90 + 180 * (i // 3)), (x - 190, y - 90 + 180 * (i // 3)), (x - 130, y), (x - 98, y)], arrive - .5, .5, BLUE, 3)
        elif i < 3:
            signal([(x - 40, y - 330), (x - 40, y - 200), (x, y - 160), (x, y - 98)], arrive - .5, .5, BLUE, 3)
        if i % 3 == 2:
            signal([(x + 98, y), (x + 170, y)], go, .45, BLUE, 3, stream=.9)
        run_ = [ball(6, BLUE, None, 1) for _ in range(2)]

        def packets(t, run_=run_, x=x, y=y, i=i):                           # after the start all rows run in step
            for j, o in enumerate(run_):
                v = ((t - go) * 1.1 + j * .5) % 1
                K.show(o, 1.2 if go < t < T_["04"][0] + 1 else 0)
                o.location = Vector((x - 108 + 216 * v, y, 26)) * X.MM
        MOVES.append(packets)
    wave((x0, y0, 30), go, 560, BLUE, 1.4)


def regulated():
    """The chamber: in, the entrance closes, the scan passes, four layers light in turn, then the gates open."""
    x0, y0 = SITES["Regulated"]
    s = T_["03B"][0]
    inn, shut, scan, out = s + .55, s + 1.1, s + 1.45, s + 3.0
    e = part(("w7_floor", "w7_back", "w7_ends", "w7_ribs"), None, (x0, y0, 0))
    clear = X.sheath()
    for d, z, turn in ((-122, 98, 0), (-60, 182, 90)):
        K.obj("clear_layer", K.box_me(632, 3, 164 if not turn else 118, clear, .8, 2, z0=-82 if not turn else -59), None, e, (0, d, z), (turn, 0, 0))
    leaves = []
    for q, x in enumerate((-312, 312)):
        for side in (1, -1):
            leaves.append((q, side, part("w7_leaf", e, (x, 0, 74), (0 if side > 0 else 180, 0, 0))))
    arches = []
    for i in range(4):
        x = -180 + 120 * i
        part("w7_arch_foot", e, (x, 0, 0))
        a = part(("w7_arch", "w7_arch_inner"), e, (x, 0, 79))
        ring = wire("layer", [(0, 43 * math.cos(q * math.pi / 32), 43 * math.sin(q * math.pi / 32)) for q in range(65)], 1.5, glow(), a)
        arches.append((a, ring, scan + .15 + .28 * i))
    line = wire("scan", [(0, 36 * math.cos(q * math.pi / 32), 36 * math.sin(q * math.pi / 32)) for q in range(65)], 1.2, glow(), e)
    pack = K.obj("data_packet", K.box_me(30, 22, 22, glow(), 3, 3, z0=-11), None, e)

    def pose(t):
        for q, side, o in leaves:
            w = 1 - bake_in(t, s + .1, s + .45, shut - .1, shut + .3) if q == 0 else 1 - ss(out - .25, out + .2, t)
            o.location = Vector((-312 if q == 0 else 312, side * 37 * (1 - w), 74)) * X.MM
        for i, (a, ring, t1) in enumerate(arches):
            a.rotation_euler.x = math.radians((50 - 25 * i) * (1 - ss(t1 - .3, t1 + .15, t)) + 7 * (t - t1) * (1 if i % 2 else -1))
            K.show(ring, .7 * ss(t1, t1 + .15, t) + 1.3 * K.flash(t1, t, .5), light(BLUE, .2) if t < out - .3 else light((.03, .8, .75), .2))
        x = key(t, (inn - .35, -470.), (inn + .5, -245.), (scan - .1, -245.), (scan + 1.3, 215.), (out, 215.), (out + .75, 520.))
        pack.location = Vector((x, 0, 74 + 2 * math.sin(t * 3))) * X.MM
        pack.rotation_euler = (t * .9, 0, t * .5)
        K.show(pack, .9 * bake_in(t, inn - .35, inn - .2, out + .5, out + .75), light(BLUE, .35))
        v = (t - scan) / 1.15
        line.location = Vector((mix(-250, 250, K.clamp(v)), 0, 74)) * X.MM
        K.show(line, 1.3 if 0 < v < 1 else 0, ICE)
    MOVES.append(pose)
    wave((x0 + 330, y0, 74), out + .2, 420, BLUE, 1.2)


def scaled():
    """One module first; eight more rise through their frames, push out their connectors and share the work."""
    x0, y0 = SITES["Scaled"]
    s = T_["03C"][0]
    order = (4, 1, 5, 7, 3, 2, 8, 6, 0)
    up = {n: (s - 2 if q == 0 else s + 1.45 + .24 * (q - 1)) for q, n in enumerate(order)}
    for n in range(9):
        x, y, t1 = x0 + (n % 3 - 1) * 226, y0 + (n // 3 - 1) * 226, up[n]
        part("w8_frame", None, (x, y, 0))
        e = part(("w8_body", "w8_core"), None, (x, y, 0))
        glowing = K.obj("core_light", K.box_me(38, 38, 2, glow(), .6, 2), None, e, (0, 0, 65))
        edge = K.rr(152, 152, 6, k=4)
        rim = wire("rim", [(*p, 13.4) for p in edge] + [(*edge[0], 13.4)], 1.1, glow())
        rim.location = Vector((x, y, 0)) * X.MM
        plugs = []
        for dx, dy, a in ((1, 0, 0), (0, 1, 90)):
            if (dx and n % 3 == 2) or (dy and n // 3 == 2):
                continue
            t2 = max(t1, up[n + (1 if dx else 3)]) + .55
            p = part(("w8_plug", "w8_pins"), e, (40, 0, 36), (0, 0, a))
            o = wire("bridge", [(x + dx * 64, y + dy * 64, 36), (x + dx * 162, y + dy * 162, 36)], 2, glow())
            plugs.append((p, dx, dy, t2, o))

        def pose(t, x=x, y=y, t1=t1, e=e, g=glowing, rim=rim, plugs=plugs, n=n):
            r = ss(t1, t1 + .55, t) + .05 * math.sin(math.pi * K.clamp((t - t1 - .4) / .35))
            move(e, (x, y, mix(-74, 0, r)))
            load = .5 + .5 * math.sin(t * 7 + n * 1.7)
            busy = 1 + 1.2 * bake_in(t, s, s + 1.3, s + 2.2, s + 3.4) if n == 4 else 1
            K.show(g, (.45 + .35 * load) * busy * ss(t1 + .4, t1 + .7, t), light(BLUE if n == 4 else VIOLET if n % 2 else BLUE, .25))
            K.show(rim, .7 * ss(t1 - .3, t1, t) + .8 * K.flash(t1 + .5, t, .4), light(BLUE, .15))
            for p, dx, dy, t2, o in plugs:
                q = ss(t2 - .3, t2, t)
                p.location = Vector((dx * mix(40, 84, q), dy * mix(40, 84, q), 36)) * X.MM
                K.run(o, (t - t2) / .3, 0, .9 * (.6 + .4 * math.sin(t * 8 + dx + n)), light(BLUE, .3))
        MOVES.append(pose)
    many = [ball(4, BLUE) for _ in range(9)]
    pts = [(900, 2700), (900, 3060), (x0, y0 - 90)]

    def rush(t):                                                       # more and more data for the single module
        for i, o in enumerate(many):
            n = mix(2, 9, ss(s, s + 1.4, t))
            v = ((t - s) * 1.3 + i / 9) % 1
            K.show(o, 1.1 if s - .1 < t < T_["04"][0] and i < n else 0)
            o.location = (along(pts, v) + Vector((0, 0, 9))) * X.MM
    MOVES.append(rush)
    wave((x0, y0, 50), STOP["Scaled"] - .3, 640, BLUE, 1.5)


# ---------------------------------------------------------------- 04 to 07: the hub
def active(name, t):
    """How far a structure is awake: in its own scene, and together with the others in scene 06. At rest it is always the same."""
    a, b = T_[name]
    own = bake_in(t, a + .4, a + 2.3, b - 1.5, b - .15)
    return max(own, ss(T_["06"][0] + .2, T_["06"][0] + 1.8, t))


def rise(name, t):
    i = list(HUB).index(name)
    a = T_["04"][0] + .8 + .22 * i
    return ss(a, a + 1.1, t)


def base(name):
    """Plinth that comes up out of the board with everything on it, and its light on the board."""
    (x, y), rgb, *_ = HUB[name]
    root = part(("wp_plinth", "wp_pins"), None, (x, y, 0))
    edge = K.rr(600, 340, 14, x, y)
    rim = wire("rim", [(*p, 2) for p in edge] + [(*edge[0], 2)], 1.8, glow())

    def pose(t):
        r = rise(name, t)
        root.location.z = mix(-390, 0, r) * X.MM
        hide(root, r < .002)
        K.show(rim, .55 * ss(0, .2, r) + .8 * K.flash(T_[name][0] + .5, t, 1.2) + .3 * active(name, t), light(rgb, .1))
    MOVES.append(pose)
    a = T_[name][0]
    (hx, hy), m = CORE, 1 if x > 0 else -1
    way = [(m * 215, 5300), (x - m * 290, 5300)] if abs(x) > 900 else [(m * 110, 5490), (m * 110, 5620), (m * 450, 5960)]
    run_ = [ball(9 - 2 * i, rgb) for i in range(3)]

    def pulse(t):                                                      # from the core at the start, back to it at the end of scene 06
        for i, o in enumerate(run_):
            u, w = (t - a - .05) / .6 - i * .06, (t - T_["06"][1] + .9) / .8 - i * .06
            v = u if 0 < u < 1 else 1 - w if 0 < w < 1 else None
            K.show(o, 1.5 if v is not None else 0)
            if v is not None:
                o.location = (along(way, v) + Vector((0, 0, 12))) * X.MM
    MOVES.append(pulse)
    return root, rgb


def core():
    root = part(("w9_foot", "w9_column", "w9_fins", "w9_crown"), None, (*CORE, 0))
    spin = [(part("w9_ring", root, (0, 0, z)), part("w9_ring_teeth", root, (0, 0, z)), z) for z in (110, 205, 300)]
    lit = [[wire("halo", [(r * math.cos(a * math.pi / 48), r * math.sin(a * math.pi / 48), 10.5) for a in range(97)], 1.4, glow(), e) for r in (133, 116)][0] for e, _q, _z in spin]
    tip = ball(11, ICE, root, 1, (0, 0, 468))
    for i in (1, 2):                                                    # only in front: behind the core they would cover the clients
        a = math.radians(45 + 90 * i)
        part(("n7_base", "n7_pins", "n7_board", "n7_trace"), root, (355 * math.sin(a), 355 * math.cos(a), 0), (0, 0, 180 - math.degrees(a) if i in (0, 3) else -math.degrees(a) + 180), .95)
    end = T_["07"][0]

    def pose(t):
        r = ss(T_["04"][0] + .2, T_["04"][0] + 1.5, t)
        root.location.z = mix(-500, 0, r) * X.MM
        hide(root, r < .002)
        lift = ss(end, end + 1.2, t)
        for i, ((a, b, z), o) in enumerate(zip(spin, lit)):
            a.rotation_euler = (math.radians(9 * math.sin(t * .7 + i * 2) * r), math.radians(9 * math.cos(t * .6 + i) * r), t * (.35 + .1 * i))
            b.rotation_euler = (0, 0, -t * (.5 + .1 * i))
            a.location.z = b.location.z = (z + 30 * lift * i) * X.MM
            K.show(o, .5 * r + .9 * K.flash(T_["06"][1] - .1, t, .8) + .8 * lift, light(BLUE, .3))
        K.show(tip, .8 * r + 1.5 * K.flash(end + 1.0, t, 1), ICE)
    MOVES.append(pose)
    wave((*CORE, 60), T_["04"][0] + 1.6, 1100, BLUE, 1.6)
    for i, c in enumerate((BLUE, GREEN, GOLD, VIOLET)):                       # the four colours meet and climb as one
        turns = [(math.cos(i * math.pi / 2 + q * .22) * (70 - q * .75), math.sin(i * math.pi / 2 + q * .22) * (70 - q * .75), 40 + q * 5.6) for q in range(76)]
        o = wire("climb", turns, 2.2, glow(), root)

        def climb(t, o=o, c=c):
            u = (t - end + .1) / 1.2
            w = ss(.3, 1, u)
            K.run(o, u, u - .55, 1.4 if 0 < u < 1.6 else 0, tuple(mix(p, q, w) for p, q in zip(c, ICE)))
        MOVES.append(climb)
    for j in range(3):
        wave((*CORE, 468), end + 1.1 + .28 * j, 1900, BLUE, 2.4, 1. - .25 * j)
    lid = part(("w1_shield", "w1_collar"), None, (0, 5140, 1500))
    MOVES.append(lambda t: hide(lid, t < T_["06"][1] + .3))


FACES = []                                                            # for the live logos: sector, number, the panel


def receivers(name):
    """The clients: a folded panel on every foot. The signal comes, the post rises, the panel swings up; six at a time."""
    (x0, y0), rgb, n, wide = HUB[name]
    a, b = T_[name]
    first = a + 2.35
    lap = .28 if n > 12 else .7
    if "foot" not in SHELL:
        SHELL["foot"], SHELL["head"] = joined(("w5_foot", "w5_pins", "w5_sleeve")), joined(("w5_face", "w5_frame", "w5_neck"))
    for i, (x, y, z) in enumerate(seats(name)):
        foot = K.obj("foot", SHELL["foot"], None, None, (x, y, 0))
        post = part("w5_post", None, (x, y, 0))
        head = K.obj("client", SHELL["head"], None, None, (x, y, 0))
        FACES.append((name, i, head))
        edge = K.rr(133, 85, 3, 0, 48, k=3)
        rim = wire("rim", [(p, -4.8, q) for p, q in edge] + [(edge[0][0], -4.8, edge[0][1])], .9, glow(), head)
        y1 = y0 - 172
        path = [(x0 + (x - x0) * .55, y1), (x0 + (x - x0) * .55, y1 - 20), (x + (28 if i // wide % 2 else -28), y1 - 40), (x + (28 if i // wide % 2 else -28), y + 26)]
        way = wire("way", [(*p, 1.6) for p in path], 1.3, glow())
        t1 = first + lap * (i // wide) + (.04 if n > 12 else .07) * (i % wide)
        t6 = T_["06"][0] + .7 + .02 * i

        def pose(t, post=post, head=head, rim=rim, way=way, t1=t1, t6=t6, x=x, y=y, z=z, i=i, foot=foot):
            r = rise(name, t)
            for o in (foot, post, head):
                hide(o, r < .5)
            up = max(bake_in(t, t1, t1 + .55, b - 1.55 + .01 * i, b - .75 + .01 * i), ss(t6, t6 + .7, t))
            h = mix(30, z + 22, up)
            f = mix(-24, 0, ss(.5, 1, r))
            move(foot, (x, y, f))
            move(post, (x, y, h + f - 2))
            move(head, (x, y, h + f), (mix(-86, -9, ss(.15, 1, up)), 0, 0))
            on = ss(.7, 1, up)
            K.show(rim, .75 * on + .5 * K.flash(t1 + .5, t, .5), light(rgb, .2))
            K.run(way, max(ss(t1 - .35, t1 + .05, t), ss(t6 - .4, t6, t)), 0, .5 * max(up, bake_in(t, t1 - .35, t1, t1 + .3, t1 + .6)), rgb)
        MOVES.append(pose)
    wave((x0, y0 - 120, 60), a + 2.1, 900, rgb, 1.6)


def government():
    name = "Government"
    root, rgb = base(name)
    s = T_[name][0]
    gears = [part(("w6_rotor", "w6_track", "w6_hub"), root, (-139 + 139 * i, -58, 14), (0, 0, 4.5 * (i % 2)), .9) for i in range(3)]
    part(("w10_slab", "w10_feet", "w10_roof", "w10_beam", "w10_columns", "w10_steps"), root, (0, 72, 6))
    y = 59
    L = [[(-172, 82), (172, 82)], [(-159, 95), (159, 95)], [(-146, 108), (146, 108)]] + [[(-120 + 48 * i, 112), (-120 + 48 * i, 236)] for i in range(6)] + [[(-142, 243), (142, 243)], [(-150, 258), (-150, 268), (0, 332), (150, 268), (150, 258), (-150, 258)]]
    lines = [wire("symbol", [(p, y, q) for p, q in ln], 1.7, glow(), root) for ln in L]

    def pose(t):
        w = active(name, t)
        turn = t * 14 + 95 * ss(s + .5, s + 2.2, t)
        for i, g in enumerate(gears):
            g.rotation_euler.z = math.radians((turn if i % 2 == 0 else -turn) + 4.5 * (i % 2))
        for i, o in enumerate(lines):
            K.run(o, ss(.10 + .055 * i, .36 + .055 * i, w), 0, 1.0, light(rgb, .25))
    MOVES.append(pose)


def healthcare():
    name = "Healthcare"
    root, rgb = base(name)
    e = empty("chamber", root, (0, 12, -2))
    e.scale = (.88, .88, .92)
    part("w11_seat", e)
    X.P("w11_stem", e)
    cross, frame = X.P("w11_cross", e), X.P("w11_cross_rim", e)
    halo = wire("cross_light", [(p, -16.5, q) for p, q in ((-28, 88), (28, 88), (28, 144), (84, 144), (84, 200), (28, 200), (28, 256), (-28, 256), (-28, 200), (-84, 200), (-84, 144), (-28, 144), (-28, 88))], 2.2, glow(), e)
    shells = []
    for i in range(4):
        p = part(("w11_shell", "w11_shell_lip"), e, (0, 0, 0), (0, 0, 90 * i))
        if i > 1:
            p.scale = (.9, .9, 1)
        shells.append(p)
    beat = ((-262, 62), (-150, 62), (-128, 74), (-108, 62), (-84, 62), (-70, 44), (-44, 150), (-18, 26), (0, 62), (34, 62), (62, 88), (92, 62), (262, 62))
    pts = [(p, -166, q) for p, q in beat]
    X.threads("channel", [[Vector(p) for p in pts]], 6, X.sheath(), rgb, .25).parent = root
    line = wire("heartbeat", pts, 2.0, glow(), root)
    dot = ball(6, rgb, root)

    def pose(t):
        w = active(name, t)
        o = ss(.25, .95, w)
        for i, p in enumerate(shells):
            p.rotation_euler.z = math.radians(90 * i + (-90 * o if i == 2 else 90 * o if i == 3 else 0))
        u = (t * .8) % 1
        thump = math.exp(-((u - .42) / .06) ** 2) + .5 * math.exp(-((u - .62) / .07) ** 2)
        K.run(line, u * 1.25, u * 1.25 - .5, .45 + .9 * w, light(rgb, .2))
        dot.location = along(pts, u * 1.25) * X.MM
        K.show(dot, (.5 + .8 * w) if u < .8 else 0, light(rgb, .4))
        K.show(halo, (.15 + .75 * w) * (.7 + .6 * thump), light(rgb, .25))
        v = 1 + .035 * thump * w
        for q in (cross, frame, halo):
            q.scale = (v, 1, v)
            q.location.z = 172 * (1 - v) * X.MM
    MOVES.append(pose)
    s = T_[name]
    for j in range(3):
        wave((HUB[name][0][0], HUB[name][0][1] - 150, 70), s[0] + 1.9 + 1.25 * j, 480, rgb, 1.2, .7)


def finance():
    name = "Financial Services"
    root, rgb = base(name)
    s = T_[name][0]
    arms = []
    for i in range(5):
        r = part(("w12_relay", "w12_coil", "w12_axle"), root, (-184 + 92 * i, -96, 16))
        r.children[2].location = Vector((0, 18, 33)) * X.MM
        arms.append(part("w12_arm", root, (-184 + 92 * i, -78, 49)))
    for m in (-1, 1):
        part("w12_tower", root, (232 * m, 20, 0))
    ys = [20 - 36 + 24 * i for i in range(4)]
    for q in ys:
        X.threads("channel", [[Vector((-212, q, 141)), Vector((212, q, 141))]], 5, X.sheath(), rgb, .25).parent = root
    checks = [part("w12_ring", root, (-60 + 40 * i, q, 141), scale=.41) for i, q in enumerate(ys)]
    packs = [(ball(3.6, rgb, root), q, 1 if i % 2 else -1, j) for i, q in enumerate(ys) for j in range(3)]
    H = (74, 96, 88, 128, 150, 176, 232)
    bars = [part("w12_bar", root, (-186 + 62 * i, 112, 0)) for i in range(7)]
    for o in bars:
        o.scale.z = 1.5
    line = wire("graph", [(-186 + 62 * i, 94, 26 + h + 12) for i, h in enumerate(H)], 2.4, glow(), root)
    dots = [ball(5, rgb, root, 1, (-186 + 62 * i, 94, 26 + h + 12)) for i, h in enumerate(H)]

    def pose(t):
        w = active(name, t)
        for i, a in enumerate(arms):
            a.rotation_euler.x = math.radians(7 * math.tanh(4 * math.sin(t * 6.3 + (0 if w > .2 else i))) * mix(.35, 1, w))
        for o, q, d, j in packs:
            u = (t * .55 + j / 3 + q * .01) % 1
            K.show(o, .3 + .9 * w, light(rgb, .35))
            o.location = Vector((d * mix(-205, 205, u), q, 141)) * X.MM
        for i, c in enumerate(checks):
            c.rotation_euler.x = t * (1.2 if i % 2 else -1.2)
        for i, (o, h) in enumerate(zip(bars, H)):
            g = ss(.15 + .08 * i, .45 + .08 * i, w)
            o.location.z = (26 + mix(6, h, g)) * X.MM
            K.show(dots[i], 1.1 * ss(.85, 1, g), light(rgb, .4))
        K.run(line, ss(.35, 1, w), 0, 1.1, light(rgb, .25))
    MOVES.append(pose)


def enterprise():
    name = "Enterprise"
    root, rgb = base(name)
    s = T_[name][0]
    part(("w13_rack", "w13_rails"), root)
    items = []
    for i in range(8):
        e = part(("w13_blade", "w13_blade_front", "w13_blade_pins"), root, (-182 + 52 * i, 0, 0))
        leds = [wire("data", [(-8 + 4 * j, -88.6, 14 + 18 * j), (-8 + 4 * j, -88.6, 150)], .9, glow(), e) for j in range(5)]
        bridge = part("w13_bridge", root, (-156 + 52 * i, 0, 0)) if i < 7 else None
        items.append((e, leds, bridge))

    def pose(t):
        w = active(name, t)
        for i, (e, leds, bridge) in enumerate(items):
            k = (i * 3) % 8
            u = ss(.05 + .07 * k, .42 + .07 * k, w)
            low = -232 if i not in (3, 4) else 44                                # at rest two modules stand in the rack
            z = mix(low, 44, u)
            e.location.z = z * X.MM
            for j, o in enumerate(leds):
                f = (t * (1.1 + .25 * j) + i * .37 + j * .21) % 1.3
                K.run(o, f, f - .45, (.3 if low > 0 else 0) + 1.0 * ss(.85, 1, u) * w, light(rgb, .25))
            if bridge:
                v = ss(.80, .97, w)
                bridge.location.z = mix(420, 301, v) * X.MM
                hide(bridge, v < .01)
    MOVES.append(pose)


# ---------------------------------------------------------------- camera and light
def views():
    s, st = T_, STOP
    hub = ((0, 2620, 1990), (0, 5330, 30), 34, 14)
    P, G, F_, H_ = HUB["Government"][0], HUB["Healthcare"][0], HUB["Financial Services"][0], HUB["Enterprise"][0]
    keys = [(s["00"][0] + 3.4, (0, -2010, 1800), (0, -1880, 1200), 34, 4), (s["00"][0] + 4.3, (0, -1960, 1010), (10, -1500, 150), 34, 4), (s["00"][0] + 5.2, (-40, -1900, 190), (20, -1150, 80), 34, 3),
            (s["01"][0], (-25, -1560, 120), (40, -820, 74), 33, 2.4), (s["01"][0] + 1.1, (-40, -960, 128), (20, -150, 100), 32, 2.4), (s["01"][0] + 2.0, (-150, -760, 210), (0, 0, 170), 30, 3),
            (s["01"][0] + 3.2, (-230, -900, 330), (10, 60, 170), 31, 4), (s["01"][0] + 5.0, (-330, -1350, 1050), (30, 260, 90), 32, 8), (st["Intro"] + .3, (-300, -1400, 1120), (30, 330, 80), 32, 8),
            (s["02"][0] + 1.0, (-350, -800, 900), (0, 900, 330), 31, 5), (st["Years"], (-330, -640, 880), (0, 900, 330), 31, 6), (st["Years"] + .5, (-300, -420, 830), (0, 900, 345), 31, 5),
            (st["Years"] + 1.25, (0, 560, 374), (0, 1400, 340), 34, 3), (st["Years"] + 1.7, (0, 930, 374), (0, 1650, 240), 35, 3), (st["Enterprises"] - .3, (-40, 1010, 470), (10, 1780, 40), 35, 4), (st["Enterprises"] + .3, (-60, 990, 540), (10, 1780, 20), 35, 5),
            (st["Organizations"] - .1, (0, 420, 1900), (0, 1850, 0), 35, 10), (st["Organizations"] + .4, (0, 330, 2000), (0, 1800, 0), 35, 10), (st["Figures"] - .1, (0, -520, 2350), (0, 1450, 90), 36, 14), (st["Figures"] + .3, (0, -540, 2380), (0, 1460, 90), 36, 14),
            (s["03"][0] + .9, (-90, 2020, 430), (0, 2640, 40), 33, 4), (s["03"][0] + 1.9, (-430, 1980, 780), (-440, 3010, 20), 33, 5),
            (s["03A"][0] + 1.2, (-1010, 2690, 560), (-890, 3330, 20), 33, 5), (st["Public"] + .3, (-960, 2590, 640), (-890, 3340, 10), 33, 6),
            (s["03B"][0] + .9, (-230, 2560, 430), (0, 3450, 85), 32, 4), (st["Regulated"] + .3, (-130, 2400, 520), (10, 3450, 75), 32, 5),
            (s["03C"][0] + .9, (760, 2830, 440), (900, 3340, 50), 32, 4), (st["Scaled"] - .1, (740, 2440, 860), (905, 3340, 20), 33, 7), (st["Scaled"] + .3, (740, 2420, 880), (905, 3340, 20), 33, 7),
            (s["03C"][1] - .9, (0, 1560, 1900), (0, 3560, 0), 35, 14), (s["04"][0] + 1.2, (0, 3080, 900), (0, 5000, 150), 34, 8), (s["04"][1] - .8, *hub)]

    def visit(name, near, far):
        a, b = s[name]
        keys.extend([(a, *hub), (a + 1.55, *near), (st[name] - .25, *far), (st[name] + .45, *far), (b, *hub)])
    visit("Government", ((-1420, 4260, 400), (-1240, 5270, 190), 31, 5), ((-1300, 3640, 800), (-1250, 5060, 140), 33, 7))
    visit("Healthcare", ((-560, 5080, 360), (-470, 5980, 170), 32, 5), ((-560, 4900, 470), (-470, 5880, 130), 33, 6))
    visit("Financial Services", ((600, 5080, 360), (470, 5980, 170), 32, 5), ((610, 4960, 470), (470, 5880, 130), 33, 6))
    visit("Enterprise", ((1080, 4200, 460), (1250, 5270, 180), 32, 5), ((1190, 3300, 1040), (1250, 4940, 130), 33, 8))
    keys += [(st["All"], (0, 2560, 2900), (0, 5330, 0), 36, 16), (s["06"][1] - .4, (0, 2620, 2880), (0, 5330, 0), 36, 16),
             (s["07"][0] + 1.1, (0, 4420, 560), (0, 5300, 330), 34, 4), (s["07"][0] + 2.0, (0, 4540, 1000), (0, 5300, 380), 36, 4), (s["07"][0] + 2.4, (0, 5010, 1500), (0, 5330, 260), 37, 5), (s["07"][0] + 2.7, (0, 5100, 2150), (0, 5330, 200), 38, 6), (s["07"][0] + 3.3, (0, 5150, 3000), (0, 5330, 60), 38, 10)]
    keys = sorted({round(k[0], 3): k for k in keys}.values(), key=lambda k: k[0])
    go = K.camera(keys, 0)
    shift = [(s["01"][0], 0.), (s["01"][0] + 1.6, -.13), (st["Intro"] - 1, -.13), (s["02"][0] + .6, -.13), (st["Years"], -.14), (st["Years"] + 1.2, 0.), (st["Enterprises"], -.10), (st["Organizations"] - .3, -.05), (st["Figures"], 0.), (s["03"][0] + .5, 0.), (s["03"][0] + 1.5, -.13), (st["Scaled"] + .4, -.13), (s["03C"][1] - 1, 0.), (s["04"][1], 0.)]
    for n in HUB:
        shift += [(s[n][0] + .1, 0.), (s[n][0] + 1.6, -.14), (st[n] + .5, -.14), (s[n][1], 0.)]

    def pose(t):
        go(t)
        K.S.camera.data.shift_x = key(t, *shift)
    MOVES.append(pose)
    return pose


# ---------------------------------------------------------------- all together
def build():
    K.studio(floor=False)
    library()
    with bpy.data.libraries.load(str(WORLD / "land_v001.blend")) as (a, b):
        b.objects = a.objects
    for o in b.objects:
        if o and o.name.split(".")[0] not in ("CAM",):
            K.S.collection.objects.link(o)
    for pts, t0, long, rgb, n in ways():
        signal(pts, t0, long, rgb, n, stream=.5)
    print("LOADED", round(time.time() - T0), "s", flush=True)
    for f in (arrival, processor, rings, fields, junction, public, regulated, scaled, core, government, healthcare, finance, enterprise):
        f()
        print(" ", f.__name__, round(time.time() - T0), "s", flush=True)
    for n in HUB:
        receivers(n)
    X.dust((-1700, 1700, -1900, 6300, 60, 900), 1100)
    views()


def pose(t):
    for f in MOVES:
        f(t)


# preview colours for Workbench: what a part is made of; lit things keep their own colour
TONE = {"N_gold": (.80, .55, .22), "N_lid": (.16, .19, .23), "N_black": (.05, .06, .07), "N_ceramic": (.32, .22, .14), "N_frost": (.78, .82, .88), "N_pcb": (.012, .035, .045), "N_trace": (.07, .19, .19), "N_sheath": (.45, .62, .75)}


def preview(w, h):
    s = K.S
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    d = s.display.shading
    d.light, d.color_type, d.show_cavity, d.cavity_type, d.show_shadows = "STUDIO", "OBJECT", True, "WORLD", False
    d.background_type = "WORLD" if hasattr(d, "background_type") else d.background_type
    s.world.color = (.004, .008, .014)
    s.view_settings.view_transform = "Standard"
    s.display.render_aa = "FXAA"
    lit = {"F_glow"}
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE") or not o.data.materials or o.data.materials[0] is None:
            continue
        n = o.data.materials[0].name.split(".")[0]
        if n in lit or n.startswith("S_logo"):
            continue
        c = TONE.get(n)
        if c is None:
            b = o.data.materials[0].node_tree and o.data.materials[0].node_tree.nodes.get("Principled BSDF")
            c = tuple(b.inputs["Base Color"].default_value)[:3] if b and not b.inputs["Base Color"].is_linked else (.42, .46, .52)
        o.color = (*((1 if n == "N_frost" else .75) * v for v in c), .22 if n == "N_sheath" else 1)


def place_map(path):
    """For every homepage picture: panels as [client, logo %, name %, corners], see ui/Tiles.jsx; signs as name -> [x, y]; middle of the subject."""
    s = K.S
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    order = [(n, i) for n in HUB for i in range(HUB[n][2])]
    heads = {(n, i): o for n, i, o in FACES}
    tops = {n: (*HUB[n][0], 350) for n in HUB}
    figures = {"Years": (-640, 800, 0), "Enterprises": (0, 2330, 0), "Organizations": (1350, 2520, 0)}
    shots, signs, focus = [], [], []
    for f in range(round((WEB1 - WEB0) * WEBFPS)):
        t = WEB0 + f / WEBFPS
        pose(t)
        cam = s.camera.matrix_basis.normalized().inverted()               # camera and panels have no parent: no need to refresh the whole scene
        c = [v / -v.z for v in s.camera.data.view_frame(scene=s)]
        x0, x1, y0, y1 = (g(v[i] for v in c) for i in (0, 1) for g in (min, max))

        def see(v):
            q = cam @ v
            return Vector(((q.x / -q.z - x0) / (x1 - x0), (q.y / -q.z - y0) / (y1 - y0), -q.z))
        row = []
        for n, key_ in enumerate(order):
            o = heads[key_]
            up = ss(-24, -10, math.degrees(o.rotation_euler.x)) * (1 - ss(T_["07"][0], T_["07"][0] + .5, t))
            if up < .01:
                continue
            q = [see(o.matrix_basis @ (Vector(v) * X.MM)) for v in ((-FACE[0] / 2, -4.1, 48 + FACE[1] / 2), (FACE[0] / 2, -4.1, 48 + FACE[1] / 2), (-FACE[0] / 2, -4.1, 48 - FACE[1] / 2))]
            if min(v.z for v in q) <= 0 or q[1].x < 0 or q[0].x > 1 or q[0].y < 0 or q[2].y > 1:
                continue
            a, b, d = q
            u, w = b.z / a.z, d.z / a.z
            row.append([n, round(100 * up), round(100 * up * ss(95, 135, (b.x - a.x) * 1920)), *(round(1e4 * v) for v in (a.x, 1 - a.y, b.x * u, (1 - b.y) * u, u, d.x * w, (1 - d.y) * w, w))])
        shots.append(row)
        names = {}
        if T_["04"][0] + 2 < t < T_["04"][1] + .5 or T_["06"][0] + 1.5 < t < T_["07"][0] + .6:
            names.update(tops)
        if abs(t - STOP["Figures"]) < 1.2:
            names.update(figures)
        out = {}
        for k, v in names.items():
            c = see(Vector(v) * X.MM)
            out[k] = [round(c.x, 4), round(1 - c.y, 4)]
        signs.append(out or None)
        focus.append(round(.5 - s.camera.data.shift_x, 3))
    Path(path).write_text(json.dumps({"tiles": [{"sector": n, "i": i} for n, i in order], "signs": signs, "shots": shots, "focus": focus}, separators=(",", ":")))
    print("MAP", len(shots), "pictures", max(map(len, shots)), "panels at most", {k: len(shots[round((STOP[k] - WEB0) * WEBFPS)]) for k in (*HUB, "All")})


FACE = (119.6, 71.6)                                                      # the pale plate of a client panel
CHANNELS = ("location", "rotation_euler", "scale", "color")


def save(path):
    """Everything as keyframes, so that the file plays in Blender without this script."""
    fps = 15
    K.S.render.fps = fps
    first, last = 3.4, T_["07"][0] + 3.2
    frames = list(range(round(first * fps), round(last * fps) + 1))
    things = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "EMPTY", "CAMERA")]
    rec = {}

    def note(owner, path_, i, f, v):
        q = rec.setdefault((owner, path_, i), [])
        if len(q) > 1 and q[-1][1] == q[-2][1] == v:                     # a value that rests needs only its first and last key
            q[-1] = (f, v)
        else:
            q.append((f, v))
    for f in frames:
        pose(f / fps)
        for o in things:
            for c in CHANNELS:
                for i, v in enumerate(getattr(o, c)):
                    note(o, c, i, f, v)
            note(o, "hide_render", 0, f, float(o.hide_render))
            if o.type == "CURVE":
                for c in ("bevel_factor_start", "bevel_factor_end"):
                    note(o.data, c, 0, f, getattr(o.data, c))
            elif o.type == "CAMERA":
                for c in ("lens", "shift_x"):
                    note(o.data, c, 0, f, getattr(o.data, c))
    n = 0
    for (owner, p, i), v in rec.items():
        if max(q for _, q in v) - min(q for _, q in v) < 1e-6:
            continue
        keep = [q for j, q in enumerate(v) if j in (0, len(v) - 1) or abs(v[j - 1][1] - q[1]) > 1e-6 or abs(v[j + 1][1] - q[1]) > 1e-6]
        if not owner.animation_data:
            owner.animation_data_create()
        if not owner.animation_data.action:
            owner.animation_data.action = bpy.data.actions.new(owner.name)
        c = owner.animation_data.action.fcurve_ensure_for_datablock(owner, p, index=i)
        c.keyframe_points.add(len(keep))
        c.keyframe_points.foreach_set("co", [w for q in keep for w in q])
        c.keyframe_points.foreach_set("interpolation", [0 if p == "hide_render" else 1] * len(keep))
        if p == "hide_render":
            h = owner.animation_data.action.fcurve_ensure_for_datablock(owner, "hide_viewport", index=0)
            h.keyframe_points.add(len(keep))
            h.keyframe_points.foreach_set("co", [w for q in keep for w in q])
            h.keyframe_points.foreach_set("interpolation", [0] * len(keep))
        n += 1
    K.S.frame_start, K.S.frame_end = frames[0], frames[-1]
    K.S.frame_set(frames[0])
    for name, (a, _b) in T_.items():
        K.S.timeline_markers.new(name, frame=round(a * fps))
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("SAVED", path, n, "animated channels")


if A[0] == "land":
    K.studio(floor=False)
    land()
    sys.exit(0)
def pictures(out, frames, size, draw):
    out.mkdir(parents=True, exist_ok=True)
    preview(*size)
    K.S.display.render_aa = "8"
    im = K.S.render.image_settings
    im.file_format, im.color_mode = "PNG", "RGB"
    for f in frames:
        K.S.render.filepath = str(out / f"{draw(f)}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


if A[0] == "enter":
    import enter06
    K.studio(floor=False)
    library()
    here = sys.modules["__main__"]
    here.set_camera = views()
    go = enter06.build(here)
    tones = {o: tuple(o.color) for o in bpy.data.objects}
    out, cams = Path(A[1]), {}
    size = tuple(map(int, A[3:5])) if len(A) > 4 else (1280, 720)
    for f in range(round(enter06.LONG * enter06.FPS)):
        c = go(f / enter06.FPS)
        cams[f] = [*c.location, *c.rotation_euler, c.data.angle, c.data.shift_y]
    out.mkdir(parents=True, exist_ok=True)
    (out / "cams.json").write_text(json.dumps(cams))
    keep = preview

    def preview(w, h):
        keep(w, h)
        K.S.world.color = (.007, .008, .010)                          # past the wall: dark, not blue
        for o, c in tones.items():
            o.color = c

    def draw(f):
        go(f / enter06.FPS)
        return "r"
    pictures(out, [int(v) for v in A[2].split(",")], size, draw)
    print("DONE", round(time.time() - T0), "s")
    sys.exit(0)
build()
print("BUILT", len(bpy.data.objects), "objects", len(MOVES), "moves", round(time.time() - T0), "s", flush=True)
if A[0] == "save":
    preview(1280, 720)
    save(Path(A[1]))
elif A[0] == "look":
    out = Path(A[1])
    out.mkdir(parents=True, exist_ok=True)
    preview(*(map(int, A[3:5]) if len(A) > 4 else (960, 540)))
    for v in A[2].split(","):
        t = time.time()
        pose(float(v))
        K.S.render.filepath = str(out / f"t_{float(v):06.2f}.png")
        bpy.ops.render.render(write_still=True)
        print(f"LOOK {v} {time.time() - t:.1f}s", flush=True)
elif A[0] == "through":
    cams = json.loads((Path(A[1]) / "cams.json").read_text())
    pose(WEB0)

    def draw(f):
        c, v = K.S.camera, cams[str(f)]
        c.location, c.rotation_euler, c.data.angle, c.data.shift_y = v[0:3], v[3:6], v[6], v[7]
        return "w"
    pictures(Path(A[1]), [int(v) for v in A[2].split(",")], (1280, 720), draw)
elif A[0] == "map":
    place_map(A[1])
elif A[0] == "film":
    out = Path(A[1])
    out.mkdir(parents=True, exist_ok=True)
    preview(1280, 720)
    K.S.display.render_aa = "8"
    im = K.S.render.image_settings
    im.file_format, im.color_mode, im.quality = "WEBP", "RGB", 82
    for f in range(int(A[2]), int(A[3]) + 1):
        pose(WEB0 + f / WEBFPS)
        K.S.render.filepath = str(out / f"f_{f:05}.webp")
        bpy.ops.render.render(write_still=True)
elif A[0] == "movie":
    t0, t1, fps = float(A[2]), float(A[3]), int(A[4])
    preview(*(map(int, A[5:7]) if len(A) > 6 else (960, 540)))
    r = K.S.render
    r.fps = fps
    K.S.frame_start, K.S.frame_end = 0, round((t1 - t0) * fps)
    bpy.app.handlers.frame_change_pre.append(lambda s, *_: pose(t0 + s.frame_current / fps))
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "MEDIUM"
    r.filepath = A[1]
    bpy.ops.render.render(animation=True)
print("DONE", round(time.time() - T0), "s")
