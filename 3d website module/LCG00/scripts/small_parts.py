"""The inside of the small devices for LCG00: DGX Spark, webcam and the Codex Micro board. Metres, z = up on a board.
Realistic designs, not copies of the real products. Used by build_lcg00.py; materials F_* come from the LCG03/04 film."""
import math
import random

import bpy
from mathutils import Matrix, Vector

D = bpy.data
T = Matrix.Translation


def material(name, colour, rough, metal=0, emit=0):
    m = D.materials.get(name)
    if not m:
        m = D.materials.new(name)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*colour, 1)
        n.inputs["Roughness"].default_value, n.inputs["Metallic"].default_value = rough, metal
    return m


def mats():
    material("L0_print", (.72, .75, .78), .6)
    material("L0_trace", (.012, .05, .075), .35, .3)
    material("L0_chip", (.012, .013, .015), .42)
    material("L0_die", (.10, .12, .16), .12, .7)
    material("L0_copper", (.80, .36, .18), .28, 1)
    material("L0_cream", (.62, .60, .54), .5)
    material("L0_lens", (.02, .03, .07), .03, .2)
    material("L0_sensor", (.05, .10, .09), .08, .6)


class Build:
    """Collects simple shapes into one mesh."""

    def __init__(self):
        self.v, self.f, self.m, self.mats = [], [], [], []

    def slot(self, mat):
        mat = D.materials[mat] if isinstance(mat, str) else mat
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def put(self, v, f, mat, at=None):
        k, s = len(self.v), self.slot(mat)
        self.v += [at @ Vector(p) for p in v] if at else [Vector(p) for p in v]
        self.f += [[k + i for i in q] for q in f]
        self.m += [s] * len(f)

    def box(self, x, y, z, w, d, h, mat, cut=0, at=None):
        """x, y = middle, z = underside; cut = chamfer round the top."""
        a, b = w / 2, d / 2
        rows = [(a, b, z), (a, b, z + h - cut)] + ([(a - cut, b - cut, z + h)] if cut else [])
        v = [(x + sx * p, y + sy * q, r) for p, q, r in rows for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(3, 2, 1, 0)] + [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in range(len(rows) - 1) for i in range(4)]
        n = 4 * (len(rows) - 1)
        self.put(v, f + [(n, n + 1, n + 2, n + 3)], mat, at)

    def lathe(self, x, y, rows, mat, n=48, at=None, closed=False):
        """rows = (radius, height), outside from below; closed joins the last to the first (a ring)."""
        v = [(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), h) for r, h in rows for i in range(n)]
        k = len(rows)
        f = [(r * n + i, r * n + (i + 1) % n, (r + 1) % k * n + (i + 1) % n, (r + 1) % k * n + i) for r in range(k if closed else k - 1) for i in range(n)]
        if not closed:
            f += [tuple(range(n))[::-1], tuple((k - 1) * n + i for i in range(n))]
        self.put(v, f, mat, at)

    def disc(self, x, y, z, r, h, mat, n=32, at=None):
        c = min(h, r) * .12
        self.lathe(x, y, ((r, z), (r, z + h - c), (r - c, z + h)), mat, n, at)

    def ring(self, x, y, z, r0, r1, h, mat, n=48, at=None):
        self.lathe(x, y, ((r1, z), (r1, z + h), (r0, z + h), (r0, z)), mat, n, at, True)

    def copy(self, mesh, at):
        k, s = len(self.v), [self.slot(m) for m in mesh.materials]
        self.v += [at @ q.co for q in mesh.vertices]
        self.f += [[k + i for i in p.vertices] for p in mesh.polygons]
        self.m += [s[min(p.material_index, len(s) - 1)] for p in mesh.polygons]

    def text(self, words, x, y, z, size, mat="L0_print", turn=0, at=None):
        cu = D.curves.new("t", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.resolution_u = words, size, "CENTER", "CENTER", 3
        ob = D.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        m = T((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        self.put([q.co for q in me.vertices], [tuple(p.vertices) for p in me.polygons], mat, at @ m if at else m)
        D.objects.remove(ob)
        D.curves.remove(cu)
        D.meshes.remove(me)

    def strip(self, pts, wide, z, h, mat):
        """A flat line over a board: traces, printed outlines."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = math.hypot(x1 - x0, y1 - y0)
            if n > 1e-6:
                self.box(0, 0, 0, n + wide * .8, wide, h, mat, at=T(((x0 + x1) / 2, (y0 + y1) / 2, z)) @ Matrix.Rotation(math.atan2(y1 - y0, x1 - x0), 4, "Z"))

    def tube(self, pts, r, mat, n=10, flat=1):
        pts = [Vector(p) for p in pts]
        v = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)))
            a = a.normalized() if a.length > 1e-4 else Vector((1, 0, 0))
            b = a.cross(d)
            v += [p + a * (r * math.cos(t * math.tau / n)) + b * (r * flat * math.sin(t * math.tau / n)) for t in range(n)]
        f = [(i * n + t, i * n + (t + 1) % n, (i + 1) * n + (t + 1) % n, (i + 1) * n + t) for i in range(len(pts) - 1) for t in range(n)]
        self.put(v, f + [tuple(range(n))[::-1], tuple((len(pts) - 1) * n + t for t in range(n))], mat)

    def mesh(self, name):
        me = D.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.validate()
        me.update()
        return me


class Board(Build):
    """A circuit board: the top is z = 0. Chips and sockets first, then fill() with small parts, lines and holes."""

    def __init__(self, w, d, thick=.0014, seed=1, small=.5, round_=None):
        super().__init__()
        self.w, self.d, self.small, self.round, self.full = w, d, small, round_, []
        self.rnd = random.Random(seed)
        self.pads = []
        if round_:
            self.lathe(0, 0, ((round_, -thick), (round_, 0)), "F_pcb", 72)
            self.ring(0, 0, 0, round_ - .0007, round_ - .0004, .00002, "F_gold", 72)
        else:
            self.box(0, 0, -thick, w, d, thick, "F_pcb")
            a, b = w / 2 - .0008, d / 2 - .0008
            self.strip([(-a, -b), (a, -b), (a, b), (-a, b), (-a, -b)], .0003, 0, .00002, "F_gold")

    def block(self, x, y, w, d, gap=.0005):
        self.full.append((x - w / 2 - gap, y - d / 2 - gap, x + w / 2 + gap, y + d / 2 + gap))

    def free(self, x, y, w, d):
        a = x - w / 2, y - d / 2, x + w / 2, y + d / 2
        if self.round and math.hypot(abs(x) + w / 2, abs(y) + d / 2) > self.round - .001 or not self.round and (max(-a[0], a[2]) > self.w / 2 - .0014 or max(-a[1], a[3]) > self.d / 2 - .0014):
            return False
        return all(a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3] for b in self.full)

    def chip(self, x, y, w, d, h=.001, legs=True, words=None, mat="L0_chip"):
        """A chip with legs on all sides (or balls under it), a dot at pin 1, print, and its capacitors round it."""
        lift = .0001
        out = .0007 if legs else 0
        if legs:
            for side in range(4):
                along, reach = (w, d / 2) if side % 2 == 0 else (d, w / 2)
                r = Matrix.Rotation(side * math.pi / 2, 4, "Z")
                n = max(3, int(along / .00065))
                for i in range(n):
                    p = (i - (n - 1) / 2) * (along * .9 / n)
                    self.box(p, reach + out / 2, 0, .00028, out, .0002, "F_steel", at=T((x, y, 0)) @ r)
        self.box(x, y, lift, w, d, h, mat, h * .15)
        self.disc(x - w / 2 + min(w, d) * .13, y + d / 2 - min(w, d) * .13, lift + h, min(w, d) * .035, .00002, "L0_print", 12)
        if words:
            for i, line in enumerate(words.split("\n")):
                self.text(line, x, y - i * d * .2 + d * .06, lift + h + .00002, min(w / max(5, len(line)) * 1.35, d * .2))
        self.block(x, y, w + 2 * out, d + 2 * out)
        self.pads.append((x, y, w, d))
        s = self.small
        for sx, sy in ((0, 1), (0, -1), (1, 0), (-1, 0)):                          # rows of capacitors at the edges
            along = w if sy else d
            for i in range(int(along / (.0018 * s + .0006))):
                p = -along / 2 + (i + .5) * (.0018 * s + .0006)
                q = (x + p, y + sy * (d / 2 + out + .0022 * s)) if sy else (x + sx * (w / 2 + out + .0022 * s), y + p)
                if self.rnd.random() < .75:
                    self.part("SMD_cer", *q, 90 if sy else 0)

    def part(self, name, x, y, turn=0, scale=None):
        me, s = D.meshes[name], scale or self.small
        c = [q.co for q in me.vertices]
        w, d = (max(p[i] for p in c) - min(p[i] for p in c) for i in (0, 1))
        if turn % 180:
            w, d = d, w
        if not self.free(x, y, w * s, d * s):
            return False
        self.copy(me, T((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(s, 4))
        self.block(x, y, w * s, d * s, .00015)
        return True

    def can(self, x, y, r=.002, h=.0035):
        self.box(x, y, 0, r * 2.1, r * 2.1, .0004, "F_black")
        self.disc(x, y, .0004, r, h, "F_alu", 28)
        self.box(x - r * .55, y, .0004 + h, r * .5, r * 1.3, .00002, "L0_chip")
        self.block(x, y, r * 2.1, r * 2.1)

    def coil(self, x, y, w=.005):
        self.box(x, y, 0, w, w, w * .55, "F_graphite", w * .06)
        self.box(x, y, 0, w * 1.12, w * .5, w * .1, "F_steel")
        self.text("R47", x, y, w * .55 + .00002, w * .34)
        self.block(x, y, w * 1.12, w)

    def socket(self, x, y, w, d, h, pins, mat="F_black", turn=0):
        at = T((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        self.box(0, 0, 0, w, d, h * .35, mat, at=at)
        for sy in (-1, 1):
            self.box(0, sy * (d / 2 - d * .1), h * .35, w, d * .2, h * .65, mat, at=at)
        for sx in (-1, 1):
            self.box(sx * (w / 2 - w * .03), 0, h * .35, w * .06, d, h * .65, mat, at=at)
        for i in range(pins):
            self.box((i - (pins - 1) / 2) * w * .86 / pins, 0, h * .35, w * .4 / pins, d * .5, h * .25, "F_gold", at=at)
        self.block(x, y, *((d, w) if turn % 180 else (w, d)))

    def hole(self, x, y, r=.0016):
        self.ring(x, y, 0, r * .6, r, .00004, "F_gold", 28)
        self.disc(x, y, 0, r * .6, .00003, "F_black", 20)
        self.block(x, y, r * 2, r * 2)

    def shield(self, x, y, w, d, h=.0018):
        self.box(x, y, 0, w, d, h, "F_steel", .0002)
        n, m = int(w / .0028), int(d / .0028)
        for i in range(1, n):
            for j in range(1, m):
                self.disc(x - w / 2 + i * w / n, y - d / 2 + j * d / m, h, .0004, .00002, "F_black", 10)
        self.block(x, y, w, d)

    def fill(self, tries, lines, vias):
        reach = self.round or 0
        w, d = (reach * 2, reach * 2) if reach else (self.w, self.d)
        spots = []
        for _ in range(tries):
            x, y = self.rnd.uniform(-w / 2, w / 2), self.rnd.uniform(-d / 2, d / 2)
            x, y = round(x / .0005) * .0005, round(y / .0005) * .0005
            kind = self.rnd.choices(("SMD_cer", "SMD_res", "SMD_ic4", "SMD_ic5", "SMD_ic8"), (44, 36, 9, 7, 4))[0]
            turn = self.rnd.choice((0, 90))
            if self.part(kind, x, y, turn):
                spots.append((x, y))
                if kind in ("SMD_cer", "SMD_res"):                               # small parts stand in rows
                    step = .0034 * self.small if turn == 0 else 0
                    for i in range(1, self.rnd.randint(1, 5)):
                        if not self.part(kind, x if step else x + i * .0034 * self.small, y + i * step, turn if step else 90):
                            break
        ends = spots + [(x + self.rnd.uniform(-.5, .5) * a, y + self.rnd.uniform(-.5, .5) * b) for x, y, a, b in self.pads for _ in range(8)]
        for _ in range(lines if len(ends) > 1 else 0):                           # bundles of copper lines, bent at 45 degrees
            (x0, y0), (x1, y1) = self.rnd.sample(ends, 2)
            dx, dy = x1 - x0, y1 - y0
            k = min(abs(dx), abs(dy))
            mid = (x0 + math.copysign(abs(dx) - k, dx), y0) if abs(dx) > abs(dy) else (x0, y0 + math.copysign(abs(dy) - k, dy))
            for i in range(self.rnd.randint(1, 4)):
                o = i * .0004
                self.strip([(x0 + o, y0 + o), (mid[0] + o, mid[1] + o), (x1 + o, y1 + o)], .00014, 0, .000012, "L0_trace")
        for _ in range(vias):
            x, y = self.rnd.uniform(-w / 2, w / 2), self.rnd.uniform(-d / 2, d / 2)
            if self.free(x, y, .0004, .0004):
                self.ring(x, y, 0, .0001, .0002, .00002, "F_gold", 8)


def screw(name, r=.0016, long=.005):
    """Head up, the underside of the head at z = 0."""
    b = Build()
    b.lathe(0, 0, ((r, 0), (r, r * .45), (r * .8, r * .7)), "F_steel", 32)
    for i in range(3):
        b.box(0, 0, 0, r * .95, r * .22, .00003, "F_black", at=T((0, 0, r * .7)) @ Matrix.Rotation(i * math.pi / 3, 4, "Z"))
    n = int(long / .0005)
    b.lathe(0, 0, [(r * (.5 if i % 2 else .42), -long + i * long / (2 * n)) for i in range(2 * n + 1)], "F_steel", 20)
    return b.mesh(name)


# ---------------------------------------------------------------- DGX Spark: x -.070 to .070, y -.061 to .069, z .005 to .045 of the device
def spark():
    """{part: [(mesh, place in the device)]}"""
    out = {}
    b = Board(.130, .122, seed=4, small=.5)
    for x in (-.0615, .0615):
        for y in (-.0575, .0575):
            b.hole(x, y)
    for x, y in ((-.036, -.022), (.036, -.022), (-.036, .034), (.036, .034)):
        b.hole(x, y, .0013)
    b.block(0, .006, .078, .052)                                                    # chip and memory have parts of their own
    for i in range(19):
        for j in range(19):
            b.disc(-.0189 + i * .0021, -.0129 + j * .0021, 0, .0005, .00003, "F_gold", 8)
    b.socket(-.054, -.030, .021, .006, .0032, 34)                                   # storage
    b.socket(.054, -.030, .021, .006, .0032, 34)                                    # network
    b.box(-.0385, .0555, 0, .036, .010, .0032, "F_steel", .0002)                    # four USB-C sockets
    for i in range(4):
        b.box(-.052 + i * .009, .0608, .0006, .0075, .0002, .0022, "F_black")
    b.block(-.0385, .0555, .038, .010)
    for x, w, h in ((-.008, .0145, .006), (.008, .0155, .013), (.038, .038, .009)):  # picture, network, fast network
        b.box(x, .0555, 0, w, .010, h, "F_steel", .0003)
        b.box(x, .0606, h * .2, w * .8, .0001, h * .6, "F_black")
        b.block(x, .0555, w, .010)
    for i in range(6):
        b.coil(-.030 + i * .0068, -.0375, .0056)
        b.chip(-.030 + i * .0068, -.0445, .004, .004, .0008, False)
    for i in range(8):
        b.can(-.030 + i * .0058, -.0515, .0021, .0032)
    b.chip(.0545, .036, .010, .010, .001, True, "MP-NET\n2610")
    b.chip(-.0545, .036, .009, .009, .001, True, "MP-IO\n2608")
    b.chip(.024, -.049, .007, .007, .0009, True, "MP-PWR")
    b.socket(.044, -.053, .010, .005, .004, 6, "L0_cream")
    b.socket(-.047, -.053, .008, .004, .003, 4, "L0_cream")
    b.text("MindPROS", .046, .047, .00002, .0045)
    b.text("AI COMPUTE BOARD  REV A", -.045, .047, .00002, .0021)
    b.fill(1500, 230, 700)
    out["board"] = [(b.mesh("SPARK_board"), (0, .0035, .0089))]

    b = Build()                                                                     # the chip: carrier, frame, two dies
    b.box(0, 0, 0, .040, .040, .0013, "F_pcb")
    for x, y, w, d in ((0, .0183, .040, .0034), (0, -.0183, .040, .0034), (.0183, 0, .0034, .0332), (-.0183, 0, .0034, .0332)):
        b.box(x, y, .0013, w, d, .0008, "F_steel", .0001)
    b.box(-.0062, 0, .0013, .0165, .022, .0008, "L0_die", .00005)
    b.box(.0090, 0, .0013, .0118, .022, .0008, "L0_die", .00005)
    b.text("MindPROS", -.0062, .003, .00212, .0027)
    b.text("AI 10", -.0062, -.002, .00212, .0021)
    b.text("CPU 20", .0090, 0, .00212, .0019)
    for sy in (-1, 1):
        for i in range(12):
            b.copy(D.meshes["SMD_cer"], T((-.0137 + i * .0025, sy * .0138, .0013)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(.42, 4))
    out["chip"] = [(b.mesh("SPARK_chip"), (0, .0095, .0090))]

    b = Build()                                                                     # eight memory chips beside it
    for sx in (-1, 1):
        for i in range(4):
            x, y = sx * .0305, -.0195 + i * .013
            b.box(x, y, 0, .0135, .0118, .0002, "F_gold")
            b.box(x, y, .0002, .014, .0122, .0009, "L0_chip", .0001)
            b.disc(x - .0055, y + .0046, .0011, .0004, .00002, "L0_print", 12)
            b.text("MindPROS", x, y + .0018, .00112, .0021)
            b.text("16GB LP5X", x, y - .0018, .00112, .0016)
    out["memory"] = [(b.mesh("SPARK_memory"), (0, .0095, .0090))]

    b = Build()                                                                     # copper plate with three flat heat pipes
    b.box(0, 0, 0, .076, .052, .0016, "L0_copper", .0002)
    for y in (-.015, 0, .015):
        b.tube([(-.036 + .072 * i / 20, y + .003 * math.sin(i / 20 * math.pi), .0026) for i in range(21)], .0036, "L0_copper", 16, .3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(sx * .035, sy * .0275, 0, .007, .006, .0012, "F_steel", .0001)
            b.lathe(sx * .035, sy * .0275, ((.0018, .0012), (.0018, .0042), (.0013, .0046)), "F_steel", 20)
    out["cold_plate"] = [(b.mesh("SPARK_cold_plate"), (0, .006, .0113))]

    b = Build()                                                                     # fins
    b.box(0, 0, 0, .076, .050, .0009, "F_alu")
    for i in range(46):
        b.box(-.0375 + i * .075 / 45, 0, .0009, .00035, .050, .0195, "F_alu")
    for y in (-.0245, .0245):
        b.box(0, y, .0204, .076, .0010, .0004, "F_alu")
    out["fins"] = [(b.mesh("SPARK_fins"), (0, .008, .0166))]

    fan = Build()                                                                   # a fan: round hole in a frame with screw holes, arms, blades, label
    n, half = 72, .0185
    square = []
    for i in range(n):
        a = i * math.tau / n
        k = half / max(abs(math.cos(a)), abs(math.sin(a)))
        square.append((min(k, half * 1.30) * math.cos(a), min(k, half * 1.30) * math.sin(a)))
    v = [(x, y, z) for z in (0, .0105) for x, y in square] + [(.0174 * math.cos(i * math.tau / n), .0174 * math.sin(i * math.tau / n), z) for z in (0, .0105) for i in range(n)]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j), (n + i, n + j, 3 * n + j, 3 * n + i), (j, i, 2 * n + i, 2 * n + j)]
    fan.put(v, f, "F_graphite")
    for i in range(4):
        fan.box(.0108, 0, .0001, .0132, .0011, .0010, "F_graphite", at=Matrix.Rotation(i * math.pi / 2 + .6, 4, "Z"))
        x, y = (.0157 * s for s in ((1, 1), (-1, 1), (-1, -1), (1, -1))[i])
        fan.ring(x, y, .0105, .0009, .0015, .0001, "F_steel", 20)
    fan.disc(0, 0, .0001, .0058, .0012, "F_graphite")
    fan.copy(D.meshes["FAN_rotor"], T((0, 0, .0060)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(.86, 4))
    fan.disc(0, 0, .0104, .0045, .0002, "F_alu")
    fan.text("MindPROS", 0, .0006, .01062, .0015, "L0_chip")
    fan.text("5V 0.4A", 0, -.0014, .01062, .0011, "L0_chip")
    for i, m in enumerate(("F_black", "L0_copper", "L0_cream")):
        fan.tube([(-.013 + i * .0011, half * .98, .002), (-.012 + i * .0011, half * 1.10, .0024), (-.010 + i * .0011, half * 1.14, .002)], .0004, m, 8)
    me = fan.mesh("SPARK_fan")
    out["fan_0"], out["fan_1"] = [(me, (-.024, -.0415, .0170))], [(me, (.024, -.0415, .0170))]

    b = Board(.022, .042, .0008, 7, .35)                                            # storage
    b.block(0, -.0195, .020, .004)
    for i in range(33):
        if i not in (5, 6, 7, 8):
            b.box(-.0080 + i * .0005, -.0195, 0, .00032, .003, .00003, "F_gold")
    b.chip(0, -.011, .009, .009, .0008, False, "MP-SSD\nCTRL")
    b.chip(-.0052, .0045, .0092, .0125, .0009, False, "4TB\nFLASH")
    b.chip(.0052, .0045, .0092, .0125, .0009, False, "4TB\nFLASH")
    b.hole(0, .0190, .0018)
    b.fill(260, 40, 60)
    out["storage"] = [(b.mesh("SPARK_storage"), (-.0545, .0030, .0135))]

    b = Board(.022, .030, .0008, 9, .35)                                            # network card
    b.shield(0, .002, .017, .015)
    b.text("MindPROS NET", 0, -.0082, .00002, .0016)
    for i in range(33):
        b.box(-.0080 + i * .0005, -.0135, 0, .00032, .0026, .00003, "F_gold")
    b.block(0, -.0135, .020, .003)
    for x in (-.007, .007):
        b.ring(x, .0123, 0, .0005, .0010, .0006, "F_gold", 20)
        b.block(x, .0123, .002, .002)
    b.fill(160, 20, 40)
    out["network"] = [(b.mesh("SPARK_network"), (.0545, -.0040, .0135))]

    b = Build()                                                                     # plate under the board, with a pattern of slots
    b.box(0, 0, 0, .126, .120, .0005, "F_steel")
    for sx in (-1, 1):
        b.box(sx * .0626, 0, .0005, .0008, .120, .0012, "F_steel")
    for i in range(14):
        for j in range(8):
            b.box(-.0465 + i * .00715, -.042 + j * .012, .0005, .0022, .0080, .00002, "F_black")
    out["shield"] = [(b.mesh("SPARK_shield"), (0, .0035, .0056))]
    me = screw("SPARK_screw", .0019, .006)
    for i, (x, y) in enumerate(((-.066, -.056), (.066, -.056), (-.066, .066), (.066, .066))):
        out[f"screw_{i}"] = [(me, (x, y, .0435))]
    return out


# ---------------------------------------------------------------- webcam: axis along y (front = -y), middle at z .044, radius under .029
def webcam():
    """The meshes look up (z) = to the front of the camera; place = distance along the axis from the front plane, seen from behind."""
    out = {}
    b = Build()                                                                     # lens tube: thread, steps, three glasses
    rows = [(.0088, 0)]
    for i in range(12):
        rows += [(.0095, .0006 + i * .0008), (.0089, .0010 + i * .0008)]
    rows += [(.0098, .0106), (.0098, .0135), (.0090, .0140), (.0078, .0140), (.0068, .0128), (.0052, .0122), (.0050, 0)]
    b.lathe(0, 0, rows, "F_black", 64, None, True)
    for r, z, bulge in ((.0052, .0118, .0010), (.0048, .0070, -.0006), (.0048, .0010, .0007)):
        b.lathe(0, 0, [(r, z)] + [(r * math.cos(t * math.pi / 16), z + bulge * math.sin(t * math.pi / 16)) for t in range(1, 8)], "L0_lens", 48)
    b.ring(0, 0, .0121, .0053, .0058, .0004, "F_gold", 48)
    out["lens_stack"] = (b.mesh("WEBCAM_lens_stack"), -.0255)

    b = Build()                                                                     # focus motor: housing, copper coil, magnets, springs
    for z, h in ((0, .0012), (.0062, .0010)):
        for x, y, w, d in ((0, .0104, .0236, .0028), (0, -.0104, .0236, .0028), (.0104, 0, .0028, .018), (-.0104, 0, .0028, .018)):
            b.box(x, y, z, w, d, h, "F_steel" if z else "F_black", .0001)
    b.ring(0, 0, .0013, .0099, .0110, .0048, "L0_copper", 64)
    for i in range(7):
        b.ring(0, 0, .0016 + i * .00064, .0109, .01118, .0004, "L0_copper", 64)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(sx * .0098, sy * .0098, .0012, .0034, .0034, .0050, "F_alu", .0002)
    for i in range(6):
        b.box(-.005 + i * .002, -.0123, 0, .0008, .0010, .0010, "F_gold")
    out["focus_motor"] = (b.mesh("WEBCAM_focus_motor"), -.0215)

    b = Board(0, 0, .0010, 12, .35, .0262)                                          # sensor board
    b.box(0, 0, 0, .0165, .0140, .0010, "L0_cream", .0001)
    b.box(0, 0, .0010, .0118, .0078, .0002, "L0_sensor")
    b.ring(0, 0, 0, .0001, .0002, .0001, "F_gold", 8)
    for i in range(18):
        for sy in (-1, 1):
            b.box(-.0068 + i * .0008, sy * .0074, 0, .0004, .0012, .0003, "F_gold")
    b.block(0, 0, .0245, .0245)
    for a in (45, 165, 285):
        b.hole(.0225 * math.cos(math.radians(a)), .0225 * math.sin(math.radians(a)), .0014)
    b.chip(-.0165, 0, .0042, .0042, .0007, False)
    b.chip(.0172, -.0005, .0040, .0050, .0007, False)
    b.socket(0, -.0190, .012, .0036, .0016, 20)
    b.text("MindPROS CAM", 0, .0205, .00002, .0021)
    b.fill(700, 60, 160)
    out["sensor_board"] = (b.mesh("WEBCAM_sensor_board"), -.0165)

    b = Board(.040, .032, .0012, 15, .4)                                            # picture processor
    b.chip(-.006, .003, .011, .011, .0011, False, "MindPROS\nVISION")
    b.chip(.009, .005, .009, .0075, .0009, False, "4Gb\nLP4")
    b.chip(-.0155, -.007, .005, .005, .0008, True)
    b.box(.0, -.0125, 0, .009, .0070, .0032, "F_steel", .0003)                      # USB-C, out of the back
    b.box(.0, -.01605, .0007, .0070, .0001, .0018, "F_black")
    b.block(0, -.0125, .010, .0075)
    b.socket(0, .0132, .012, .0036, .0016, 20)
    b.coil(.0125, -.0055, .0036)
    b.can(.0155, .0125, .0016, .0026)
    for x in (-.0182, .0182):
        b.hole(x, -.0140, .0012)
    b.fill(800, 90, 180)
    out["main_board"] = (b.mesh("WEBCAM_main_board"), .0060)

    b = Build()                                                                     # ring with the two microphones and the status light
    b.ring(0, 0, 0, .0212, .0272, .0008, "F_pcb", 72)
    b.ring(0, 0, .0008, .0214, .0216, .00002, "F_gold", 72)
    b.ring(0, 0, .0008, .0268, .0270, .00002, "F_gold", 72)
    for sy in (-1, 1):
        b.box(0, sy * .0242, .0008, .0042, .0032, .0011, "F_gold", .0001)
        b.disc(.0010, sy * .0242, .0019, .0004, .00002, "F_black", 14)
    b.box(-.0242, 0, .0008, .0022, .0016, .0007, "L0_cream", .0001)
    for i in range(40):
        a = math.radians(9 * i + 4.5)
        if min(abs(math.cos(a)), abs(math.sin(a))) > .14:
            b.copy(D.meshes[("SMD_cer", "SMD_res")[i % 2]], T((.0242 * math.cos(a), .0242 * math.sin(a), .0008)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(.42, 4))
    out["microphones"] = (b.mesh("WEBCAM_microphones"), -.0402)

    me = screw("WEBCAM_screw", .0014, .0045)
    for i, a in enumerate((45, 165, 285)):
        out[f"screw_{i}"] = (me, -.0164, .0225 * math.cos(math.radians(a)), .0225 * math.sin(math.radians(a)))
    return out


# ---------------------------------------------------------------- Codex Micro: a board with a place for each key
def codex(keys, knob, stick):
    """keys = [(x, y, wide)], knob and stick = (x, y), from the middle of the board."""
    b = Board(.098, .098, .0012, 21, .45)
    for x in (-.0462, .0462):
        for y in (-.0462, .0462):
            b.hole(x, y, .0014)
    for i, (x, y, w) in enumerate(keys):
        a, d = w / 2 - .0008, .0070
        b.strip([(x - a, y - d), (x + a, y - d), (x + a, y + d), (x - a, y + d), (x - a, y - d)], .00022, 0, .00002, "L0_print")
        b.disc(x, y, 0, .0020, .00004, "F_black", 24)
        for px, py in ((-.0038, .0025), (.0025, .0045)):                            # contacts of the switch
            b.box(x + px - .0012, y + py, 0, .0024, .0024, .0014, "F_black", .0002)
            b.ring(x + px + .0012, y + py, 0, .0006, .0013, .0011, "F_gold", 20)
        b.box(x, y - .0046, 0, .0032, .0028, .0011, "L0_cream", .0001)              # its light
        b.disc(x, y - .0046, .0011, .0010, .00004, "F_ceramic", 18)
        b.box(x + .0050, y - .0046, 0, .0016, .0009, .0007, "L0_chip", .0001)       # its diode
        b.text(f"K{i + 1}", x - .0052, y - .0050, .00002, .0017)
        b.block(x, y, w - .0006, .0150, 0)
    for (x, y), n, word in ((knob, 5, "ENC"), (stick, 6, "JOY")):
        b.ring(x, y, 0, .0060, .0063, .00002, "L0_print", 40)
        for i in range(n):
            a = math.tau * i / n
            b.ring(x + .0042 * math.cos(a), y + .0042 * math.sin(a), 0, .0004, .0009, .00004, "F_gold", 16)
        b.box(x, y, 0, .0050, .0050, .0016, "F_black", .0002)
        b.text(word, x, y - .0078, .00002, .0016)
        b.block(x, y, .0150, .0165)
    b.box(0, .0452, 0, .0092, .0070, .0030, "F_steel", .0003)                       # USB-C
    b.block(0, .0452, .010, .0075)
    b.chip(.0015, -.0408, .0070, .0070, .0009, True, "MindPROS\nM4")
    b.chip(-.0140, -.0412, .0042, .0050, .0008, False)
    b.shield(.0205, -.0412, .0130, .0085, .0016)
    b.text("MindPROS CODEX MICRO", -.0290, -.0466, .00002, .0018)
    b.fill(2600, 170, 420)
    return b.mesh("CODEX_board")
