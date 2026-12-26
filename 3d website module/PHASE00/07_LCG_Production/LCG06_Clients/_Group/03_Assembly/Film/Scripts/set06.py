"""LCG06 The Living Network: the router set as functions. Uses the shared film kit of LCG03 (materials, light, camera), only read, never changed.
Lengths in mm at set size (ten times the real router), +Z up, front = -Y, top of the board z = 0. Everything random has a fixed seed."""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
GROUP = HERE.parent
sys.path.insert(0, str(GROUP.parents[2] / "LCG03_Capabilities/_Group/03_Assembly/Film/Scripts"))
import kit as K                                                       # noqa: E402
from kit import MM, M, box_me, card, empty, glow, mat, obj, tube, wire  # noqa: E402,F401

BLUE, TEAL, AMBER, VIOLET = (.05, .24, 1), (.02, .85, .62), (1, .38, .06), (.36, .12, 1)      # Government, Healthcare, Financial Services, Enterprise
SECTORS = (BLUE, TEAL, AMBER, VIOLET)
LIBR = {}


# ---------------------------------------------------------------- parts
def load(name="NET_v002"):
    LIBR.clear()
    bpy.ops.import_scene.gltf(filepath=str(GROUP / f"Sculta/Exports/{name}.glb"))
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), verts=bm.verts[:], edges=bm.edges[:])
        n = o.name.split(".")[0]
        me = bpy.data.meshes.new(n)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(25))
        me.materials.append(material(o.data.materials[0].name.split(".")[0]))
        LIBR[n] = me
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "EMPTY"):
            bpy.data.objects.remove(o, do_unlink=True)


def material(n):
    if n == "CERAMIC":
        return mat("N_ceramic", (.30, .19, .11), .42, 0, .05, .1)
    if n == "DARK_STEEL":
        return mat("N_lid", (.10, .115, .135), .30, 1, .10, .10)
    if n == "GOLD":
        return mat("N_gold", (.88, .56, .21), .24, 1, .08, .05)
    if n == "BLACK":
        return mat("N_black", (.014, .016, .019), .46, 0, .10, .35, grain=.6)
    if n == "RIM":
        return rim()
    if n == "FROST":
        return mat("N_frost", (.80, .84, .90), .42, 0, .06, .05, coat=.2, emit=.18)
    return M(n.lower())


def rim():
    """Clear ring that carries the sector colour of its object."""
    if "N_rim" in K.MATS:
        return K.MATS["N_rim"]
    m = glow("N_rim", 1.)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Transmission Weight"].default_value, b["Roughness"].default_value = (.9, .95, 1, 1), .9, .04
    return m


def P(name, parent=None, at=(0, 0, 0), turn=(0, 0, 0), rgb=None, k=1.):
    o = obj(name, LIBR[name], None, parent, at, turn)
    if rgb:
        o.color = (*rgb, k)
    return o


def group(names, at=(0, 0, 0), turn=(0, 0, 0)):
    e = empty(names[0] + "_group", None, at, turn)
    for n in names:
        P(n, e)
    return e


# ---------------------------------------------------------------- the board
class Board:
    """Dark board with traces, vias and small parts. Blocked places stay free; glowing routes are laid first."""
    CELL = 10

    def __init__(self, w=3000, d=2600, seed=6, at=(0, 0)):
        self.w, self.d, self.at, self.R = w, d, at, random.Random(seed)
        self.full = set()
        self.dark, self.gold = bmesh.new(), bmesh.new()

    def cell(self, x, y):
        return (int(x // self.CELL), int(y // self.CELL))

    def block(self, x, y, w, d, m=8):
        for i in range(int((x - w / 2 - m) // self.CELL), int((x + w / 2 + m) // self.CELL) + 1):
            for j in range(int((y - d / 2 - m) // self.CELL), int((y + d / 2 + m) // self.CELL) + 1):
                self.full.add((i, j))

    def free(self, x, y, w, d, m=4):
        return all((i, j) not in self.full for i in range(int((x - w / 2 - m) // self.CELL), int((x + w / 2 + m) // self.CELL) + 1)
                   for j in range(int((y - d / 2 - m) // self.CELL), int((y + d / 2 + m) // self.CELL) + 1))

    @staticmethod
    def side(pts, off):
        """The path moved sideways by off, corners mitred."""
        V = [Vector(p) for p in pts]
        out = []
        for i, p in enumerate(V):
            a = (p - V[i - 1]).normalized() if i else (V[1] - p).normalized()
            b = (V[i + 1] - p).normalized() if i < len(V) - 1 else a
            n = Vector((-(a + b).y, (a + b).x)).normalized()
            out.append(p + n * off / max(.5, n.dot(Vector((-a.y, a.x)))))
        return out

    def ribbon(self, bm, pts, w, z):
        l, r = self.side(pts, w / 2), self.side(pts, -w / 2)
        for i in range(len(pts) - 1):
            f = bm.faces.new([bm.verts.new((*(v * MM), z * MM)) for v in (r[i], r[i + 1], l[i + 1], l[i])])
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()

    def via(self, x, y, r=3.2):
        a = [bm_v for bm_v in ((math.cos(t * math.pi / 9), math.sin(t * math.pi / 9)) for t in range(18))]
        o, i = [[self.gold.verts.new(((x + c * q) * MM, (y + s * q) * MM, .55 * MM)) for c, s in a] for q in (r, r * .45)]
        for t in range(18):
            self.gold.faces.new((o[t], o[(t + 1) % 18], i[(t + 1) % 18], i[t]))

    def cells(self, pts, half):
        """Cells a bundle covers."""
        out = set()
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b)
            n = max(1, int((b - a).length / 6))
            s = (b - a).normalized()
            s = Vector((-s.y, s.x))
            for i in range(n + 1):
                p = a.lerp(b, i / n)
                for q in range(-int(half // 6) - 1, int(half // 6) + 2):
                    out.add(self.cell(*(p + s * min(half, max(-half, q * 6)))))
        return out

    def bundle(self, pts, n=6, pitch=6.4, w=2.6, vias=(False, True), force=False):
        half = (n - 1) * pitch / 2 + 3
        c = self.cells(pts, half)
        if not force and c & self.full:
            return False
        self.full |= c
        for i in range(n):
            q = self.side(pts, (i - (n - 1) / 2) * pitch)
            self.ribbon(self.dark, q, w, .4)
            for end, on in zip((q[0], q[-1]), vias):
                if on:
                    self.via(*end, 2.9)
        return True

    def grow(self, pts, half):
        """The longest free beginning of a route, or None."""
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b)
            n, ok = max(1, int((b - a).length / 15)), 0
            for i in range(1, n + 1):
                if self.cells([a.lerp(b, (i - 1) / n), a.lerp(b, i / n)], half) & self.full:
                    break
                ok = i
            if ok * 15 >= half + 12:
                out.append(tuple(a.lerp(b, ok / n)))
            if ok < n:
                break
        return out if len(out) > 1 else None

    def shine(self, pts, rgb, n=5, pitch=6.4, w=1.3, k=1.):
        """Lit route: thin light on its own copper."""
        self.bundle(pts, n, pitch, 3.2, (False, False), True)
        for i in range(n):
            q = self.side(pts, (i - (n - 1) / 2) * pitch)
            o = wire("lit", [(*p, 1.1) for p in q], w / 2, glow(), None)
            o.color = (*rgb, .42 * k * (1 if i % 2 == 0 else .3))

    def scatter(self, parts=330, bundles=900, tint=(TEAL, TEAL, BLUE)):
        parts, bundles = int(parts * 1.9), bundles * 6
        R, W, D = self.R, self.w / 2, self.d / 2
        ax, ay = self.at
        kinds = (("chip", 98, 98, 8), ("memory", 98, 74, 7), ("so", 58, 52, 12), ("coil", 56, 50, 6), ("can", 42, 42, 9), ("crystal", 46, 30, 5), ("caps", 30, 100, 30), ("res", 30, 72, 26), ("socket", 24, 24, 10))
        bag = [k for k in kinds for _ in range(k[3])]
        for _ in range(parts * 5):
            if parts <= 0:
                break
            n, w, d, _w = R.choice(bag)
            t = R.choice((0, 90))
            x, y = round(R.uniform(ax - W, ax + W) / 10) * 10, round(R.uniform(ay - D, ay + D) / 10) * 10
            w, d = (w, d) if t == 0 else (d, w)
            if not self.free(x, y, w, d, 6):
                continue
            self.block(x, y, w, d, 2)
            parts -= 1
            self.place(n, x, y, t)
        turns = [(math.cos(a), math.sin(a)) for a in (i * math.pi / 4 for i in range(8))]
        for _ in range(bundles):
            i = R.randrange(8)
            p = [(round(R.uniform(ax - W, ax + W) / 10) * 10, round(R.uniform(ay - D, ay + D) / 10) * 10)]
            for leg in range(R.choice((2, 3, 3, 4))):
                L = R.choice((R.uniform(30, 90), R.uniform(60, 260))) * (.6 if i % 2 else 1)
                p.append((p[-1][0] + turns[i][0] * L, p[-1][1] + turns[i][1] * L))
                i = (i + R.choice((-1, 1))) % 8
            n = R.choice((3, 4, 6, 8, 11))
            p = self.grow(p, (n - 1) * 3.2 + 3)
            if p and self.bundle(p, n, vias=(R.random() < .6, True)) and R.random() < .07:           # a few sleeping routes with a little light
                for q in range(0, n, 2):
                    o = wire("sleeping", [(*v, .9) for v in self.side(p, (q - (n - 1) / 2) * 6.4)], .5, glow())
                    o.color = (*(R.choice(tint)), R.uniform(.05, .20))
        for _ in range(2600):
            x, y = R.uniform(ax - W, ax + W), R.uniform(ay - D, ay + D)
            if self.cell(x, y) not in self.full:
                self.via(x, y, R.choice((2.2, 2.8, 4.2)))

    def place(self, n, x, y, t):
        if n in ("caps", "res"):
            k, step = (5, 19) if n == "caps" else (4, 17)
            e = empty(n, None, (x, y, 0), (0, 0, t))
            for i in range(k):
                for q in (("n2_cap", "n2_cap_ends") if n == "caps" else ("n2_res", "n2_res_ends")):
                    P(q, e, (0, (i - (k - 1) / 2) * step, 0))
        else:
            group({"chip": ("n2_chip", "n2_chip_leads"), "memory": ("n2_memory", "n2_memory_pads"), "so": ("n2_so", "n2_so_leads"), "coil": ("n2_coil", "n2_coil_ends"),
                   "can": ("n2_can", "n2_can_base"), "crystal": ("n2_crystal",), "socket": ("n2_socket",)}[n], (x, y, 0), (0, 0, t))

    def done(self):
        x, y = self.at
        obj("board", box_me(self.w + 2400, self.d + 2400, 16, mat("N_pcb", (.0012, .0085, .0115), .46, 0, .12, .10, grain=.5), 0, z0=-16, at=(x, y)))
        for bm, n, m in ((self.dark, "traces", mat("N_trace", (.13, .40, .38), .33, 1, .10, .05)), (self.gold, "vias", M_gold())):
            me = bpy.data.meshes.new(n)
            bm.normal_update()
            bm.to_mesh(me)
            bm.free()
            obj(n, me, m)


def M_gold():
    return material("GOLD")


def processor(at=(0, 0)):
    return group(("n3_base", "n3_lid", "n3_leads"), (*at, 0))


# ---------------------------------------------------------------- light things
def sheath():
    """Thin clear tube: only its edges and reflections show."""
    if "N_sheath" in K.MATS:
        return K.MATS["N_sheath"]
    m = bpy.data.materials.new("N_sheath")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    t, g, w, x, r = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeBsdfGlossy"), N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeMapRange")
    g.inputs["Roughness"].default_value, w.inputs["Blend"].default_value = .05, .40
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .05, .95
    L.new(w.outputs["Facing"], r.inputs["Value"])
    L.new(r.outputs[0], x.inputs[0])
    L.new(t.outputs[0], x.inputs[1])
    L.new(g.outputs[0], x.inputs[2])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    L.new(x.outputs[0], out.inputs["Surface"])
    K.MATS["N_sheath"] = m
    return m


def strand():
    """Glass thread with a little light inside; colour from its object."""
    if "N_strand" in K.MATS:
        return K.MATS["N_strand"]
    m = bpy.data.materials.new("N_strand")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    t, g, e, i = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeBsdfGlossy"), N.new("ShaderNodeEmission"), N.new("ShaderNodeObjectInfo")
    w, x, a = N.new("ShaderNodeLayerWeight"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeAddShader")
    g.inputs["Roughness"].default_value, w.inputs["Blend"].default_value = .08, .5
    L.new(i.outputs["Color"], e.inputs["Color"])
    L.new(i.outputs["Alpha"], e.inputs["Strength"])
    L.new(w.outputs["Facing"], x.inputs[0])
    L.new(t.outputs[0], x.inputs[1])
    L.new(g.outputs[0], x.inputs[2])
    L.new(x.outputs[0], a.inputs[0])
    L.new(e.outputs[0], a.inputs[1])
    L.new(a.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    K.MATS["N_strand"] = m
    return m


def smooth(keys, n=160):
    """Even points on a Catmull-Rom path through the keys."""
    V = [Vector(k) for k in keys]
    V = [V[0] * 2 - V[1]] + V + [V[-1] * 2 - V[-2]]
    raw = []
    for a, b, c, d in zip(V, V[1:], V[2:], V[3:]):
        for i in range(40):
            t = i / 40
            raw.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    raw.append(V[-2])
    far = [0]
    for p, q in zip(raw, raw[1:]):
        far.append(far[-1] + (q - p).length)
    out, j = [], 0
    for i in range(n):
        s = far[-1] * i / (n - 1)
        while j < len(raw) - 2 and far[j + 1] < s:
            j += 1
        out.append(raw[j].lerp(raw[j + 1], (s - far[j]) / max(1e-9, far[j + 1] - far[j])))
    return out


def frames(pts):
    """Side and up of every point, without sudden turns."""
    out, up = [], Vector((0, -1, 0))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(up).normalized()
        up = a.cross(d).normalized()
        out.append((a, up))
    return out


def threads(name, lines, r, m, rgb, k):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r * MM, 1
    for ln in lines:
        s = cu.splines.new("POLY")
        s.points.add(len(ln) - 1)
        s.points.foreach_set("co", [c for p in ln for c in (*(p * MM), 1)])
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.color = (*rgb, k)
    return o


def beads(name, pts, rgb, k, sub=2):
    """Many small balls as one mesh. pts: (position in mm, radius)."""
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1)
    v0, f0 = [v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces]
    b.free()
    V, F = [], []
    for p, r in pts:
        n = len(V)
        V += [(Vector(p) + v * r) * MM for v in v0]
        F += [[n + i for i in f] for f in f0]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.shade_smooth()
    o = obj(name, me, glow())
    o.color = (*rgb, k)
    return o


def fiber(path, rgb, r=24, count=20, twist=1.6, seed=1, k=1., bead=70):
    """One fiber: clear tube, glass threads, a few bright ones, light travelling along them."""
    R = random.Random(seed)
    n = len(path)
    F = frames(path)

    def line(q, a0):
        return [path[i] + (F[i][0] * math.cos(a0 + twist * 2 * math.pi * i / n) + F[i][1] * math.sin(a0 + twist * 2 * math.pi * i / n)) * q for i in range(n)]
    soft = [line(r * (.35 + .55 * R.random()), R.random() * 6.283) for _ in range(count)]
    lit = [line(r * (.25 + .6 * R.random()), R.random() * 6.283) for _ in range(5)]
    threads("sheath", [path], r, sheath(), rgb, 1).data.bevel_resolution = 6
    threads("threads", soft, .8, strand(), rgb, .16 * k)
    threads("threads_lit", lit, .5, strand(), tuple(.94 * c + .06 for c in rgb), 2.2 * k)
    out = []
    for _ in range(bead):
        ln = R.choice(lit)
        out.append((ln[int(R.random() ** .9 * (n - 1))], R.choice((1.0, 1.3, 1.8, 2.9))))
    beads("light", out, tuple(.75 * c + .25 for c in rgb), 3 * k)


M_KEYS = ((-1100, -120, 8), (-560, -60, 10), (-430, -30, 34), (-335, -10, 170), (-262, 6, 345), (-178, 0, 432), (-88, 0, 330), (0, 0, 176), (88, 0, 330), (178, 0, 432), (262, 6, 345), (335, -10, 170), (430, -30, 34), (560, -60, 10), (1100, -120, 8))


def weave(at=(0, 0, 0), size=1., dive=False):
    # dive: both ends go down into the board next to the M
    """The four fibers woven into the M."""
    base = smooth([Vector(at) + Vector(k) * size for k in M_KEYS], 800)
    F = frames(base)
    n = len(base)
    for j, c in enumerate((TEAL, BLUE, VIOLET, AMBER)):
        line = []
        for i, p in enumerate(base):
            u = i / (n - 1)
            a = j * math.pi / 2 + u * 2 * math.pi * 2.0
            wide = 1 - .30 * math.cos(2 * math.pi * u) ** 2                    # fuller at the bends, closer on the board
            line.append(p + (F[i][0] * math.cos(a) * 58 + F[i][1] * math.sin(a) * 46) * size * wide)
            low = line[-1].z - 26 * size                                          # settles softly on the board
            line[-1].z = 26 * size + (low + math.hypot(low, 22 * size)) / 2
        for _ in range(3):                                                     # no bend tighter than the tube
            sums = [Vector()]
            for p in line:
                sums.append(sums[-1] + p)
            line = [(sums[i + h + 1] - sums[i - h]) / (2 * h + 1) for i in range(n) for h in (min(9, i, n - 1 - i),)]
        if dive:
            line = [p - Vector((0, 0, max(0, abs(p.x - at[0]) - 400 * size) * .9)) for p in line if abs(p.x - at[0]) < 620 * size]
        fiber(line, c, 25 * size, seed=11 + j, k=.75 if c is AMBER else 1.)


def dust(box, n=420, seed=3, k=.9):
    """Particles in the air. box: (x0, x1, y0, y1, z0, z1)."""
    R = random.Random(seed)
    for j, (c, share) in enumerate(((TEAL, .45), (BLUE, .25), (VIOLET, .2), (AMBER, .1))):
        beads("dust", [((R.uniform(*box[0:2]), R.uniform(*box[2:4]), R.uniform(*box[4:6])), R.choice((.5, .7, .9, 1.5))) for _ in range(int(n * share))], c, k * (.5 + R.random() * .5))


def haze(at=(-500, 2400, 1000), size=(5200, 1700), rgb=(.008, .080, .095), k=.8):
    """Far, very soft light behind the scene, so that the dark has depth."""
    m = bpy.data.materials.new("N_haze")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    c, p, g, r, e = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexGradient"), N.new("ShaderNodeMath"), N.new("ShaderNodeEmission")
    p.inputs["Location"].default_value, p.inputs["Scale"].default_value = (-1, -1, 0), (2, 2, 1)
    g.gradient_type, r.operation = "SPHERICAL", "MULTIPLY"
    r.inputs[1].default_value, e.inputs["Color"].default_value = k, (*rgb, 1)
    L.new(c.outputs["Generated"], p.inputs["Vector"])
    L.new(p.outputs[0], g.inputs["Vector"])
    L.new(g.outputs["Fac"], r.inputs[0])
    L.new(r.outputs[0], e.inputs["Strength"])
    L.new(e.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    o = obj("haze", K.sheet_me(*size, m), None, None, at, (90, 0, 0))
    o.visible_diffuse = o.visible_glossy = False
    return o


def words(text, height, count, seed=5):
    """Points that fill a word in the site's font: (x, z) in mm, centred, and whether each lies on the outline."""
    cu = bpy.data.curves.new("w", "FONT")
    cu.body, cu.font, cu.size, cu.align_x = text, bpy.data.fonts.load(str(HERE / "Art/Inter-Bold.ttf"), check_existing=True), 1, "CENTER"
    t = bpy.data.objects.new("w", cu)
    bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    ys = [v.co.y for v in bm.verts]
    s, y0 = height / (max(ys) - min(ys)), min(ys)
    R = random.Random(seed)
    tri = [[v.co.copy() for v in f.verts] for f in bm.faces]
    edge = [[v.co.copy() for v in e.verts] for e in bm.edges if len(e.link_faces) == 1]
    out = []
    for a, b, c in R.choices(tri, [((b - a).cross(c - a)).length + 1e-12 for a, b, c in tri], k=int(count * .55)):
        u, v = R.random(), R.random()
        u, v = (u, v) if u + v < 1 else (1 - u, 1 - v)
        p = a + (b - a) * u + (c - a) * v
        out.append((p.x * s, (p.y - y0) * s, False))
    for a, b in R.choices(edge, [(b - a).length for a, b in edge], k=int(count * .45)):
        p = a.lerp(b, R.random())
        out.append((p.x * s, (p.y - y0) * s, True))
    bm.free()
    return out


def bloom(k=.16, threshold=1.2, size=.5):
    """Soft light around the brightest places, in the compositor."""
    s = bpy.context.scene
    t = bpy.data.node_groups.new("Bloom", "CompositorNodeTree")
    t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    a, g, o = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeGlare"), t.nodes.new("NodeGroupOutput")
    g.inputs["Type"].default_value = "Bloom"
    for n, v in (("Threshold", threshold), ("Strength", k), ("Size", size), ("Smoothness", .4)):
        if n in g.inputs:
            g.inputs[n].default_value = v
    t.links.new(a.outputs["Image"], g.inputs["Image"])
    t.links.new(g.outputs["Image"], o.inputs[0])
    s.compositing_node_group = t
    s.render.use_compositing = True
