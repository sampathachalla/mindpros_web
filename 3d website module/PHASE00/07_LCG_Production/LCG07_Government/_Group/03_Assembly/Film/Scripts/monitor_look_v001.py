"""LCG07 look test: the world within is the monitor itself. Close-up of the DSP-002 main board with the Texas chip.
Opens DSP-002_monitor_v001.blend (never saved, never changed) and adds board detail in memory. The inside of the monitor is an estimated layout.
Set units: 1 = 1 mm. X right, Y into the picture (towards the ports), Z up from the board.

blender -b --factory-startup --python-exit-code 3 -P monitor_look_v001.py -- OUT.png W H SAMPLES [cam=x,y,z look=x,y,z fov= fstop= focus=x,y,z key= rim= fill= gold= exp=]
"""
import heapq
import json
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

T0 = time.time()
A = sys.argv[sys.argv.index("--") + 1:]
OUT, W, H, SAMPLES = Path(A[0]), int(A[1]), int(A[2]), int(A[3])
OPT = dict(a.split("=", 1) for a in A[4:])
num = lambda k, d: float(OPT.get(k, d))
vec = lambda k, d: Vector([float(v) for v in OPT.get(k, d).split(",")])
BLEND = Path(r"F:\mindpros\03_Asset_Library\05_Displays\DSP-002_Government_Monitor\04_Blender\DSP-002_monitor_v001.blend")
STORY = json.loads(Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG07-Government\story\story.json").read_text(encoding="utf-8"))
TOP = -1.0                                    # board surface
CHIP = Vector((0, 62))
rnd = random.Random(7)

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
root = O["DSP-002__root"]
root.scale, root.rotation_euler = (1000,) * 3, (math.pi / 2, 0, 0)
for o in list(bpy.data.collections["PREVIEW_ONLY"].objects):
    O.remove(o)
HIDE = ("glass", "bezel", "panel_o", "panel_f", "panel_d", "frame_", "main_heatsink", "heatsink", "soc_", "main_small", "main_leads", "traces_main", "print_main", "mount_plate", "light_", "rear_sheet",
        "shell_back", "screws_rear", "cable_light", "cable_joystick", "cable_wireless", "cable_speaker", "cable_antennas", "antennas")
for o in O:
    n = o.name.replace("DSP-002__", "")
    if o.type == "MESH" and n.startswith(HIDE):
        o.hide_render = o.hide_viewport = True
COL = bpy.data.collections.new("LOOK")
S.collection.children.link(COL)


# ------------------------------------------------------------------ materials
class Mat:
    def __init__(self, name, base, rough, metal=0., coat=0., emit=None, power=0.):
        self.m = M.new("LK_" + name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.p = self.t.nodes["Principled BSDF"].inputs
        self.p["Base Color"].default_value = (*base, 1)
        self.p["Roughness"].default_value, self.p["Metallic"].default_value, self.p["Coat Weight"].default_value = rough, metal, coat
        self.p["Coat Roughness"].default_value = .18
        if emit:
            self.p["Emission Color"].default_value, self.p["Emission Strength"].default_value = (*emit, 1), power

    def n(self, kind, **k):
        x = self.t.nodes.new("ShaderNode" + kind)
        for a, v in k.items():
            if a in x.inputs:
                x.inputs[a].default_value = v
            else:
                setattr(x, a, v)
        return x

    def l(self, a, b):
        self.t.links.new(a, b)

    def noise(self, scale, detail=4, stretch=(1, 1, 1), rough=.55):
        g, mp = self.n("NewGeometry"), self.n("Mapping")
        mp.inputs["Scale"].default_value = stretch
        z = self.n("TexNoise", Scale=scale, Detail=detail, Roughness=rough)
        self.l(g.outputs["Position"], mp.inputs[0])
        self.l(mp.outputs[0], z.inputs["Vector"])
        return z.outputs[0]

    def ramp(self, src, lo, hi, a, b):
        r = self.n("MapRange")
        for i, v in zip((1, 2, 3, 4), (lo, hi, a, b)):
            r.inputs[i].default_value = v
        self.l(src, r.inputs[0])
        return r.outputs[0]

    def worn(self, scale, lo, hi, stretch=(1, 1, 1)):       # uneven shine: handling marks, dust film
        self.l(self.ramp(self.noise(scale, 6, stretch), .35, .68, lo, hi), self.p["Roughness"])
        return self

    def bump(self, scale, depth, stretch=(1, 1, 1), detail=3):
        b = self.n("Bump", Strength=1.)
        b.inputs["Distance"].default_value = depth
        self.l(self.noise(scale, detail, stretch), b.inputs["Height"])
        self.l(b.outputs[0], self.p["Normal"])
        return self


BOARD = Mat("Board", (.0035, .0065, .009), .42, coat=.25).worn(.22, .34, .56).bump(3.2, .006, (1, 1, 1))
TRACE = Mat("Trace", (.016, .038, .052), .36, metal=.35, coat=.3).worn(.22, .28, .48)
POUR = Mat("Pour", (.0065, .014, .019), .40, metal=.2, coat=.3).worn(.22, .3, .5)
GOLD = Mat("Gold", (.86, .58, .22), .24, metal=1).worn(1.1, .16, .36).bump(5, .004)
TIN = Mat("Tin", (.66, .67, .68), .28, metal=1).worn(2.4, .18, .42).bump(4, .012)
DARK = Mat("Hole", (.002, .002, .002), .9)
CERAMIC = Mat("Ceramic", (.20, .125, .07), .46).worn(2, .34, .56).bump(9, .004)
CERAMIC2 = Mat("CeramicGrey", (.17, .155, .14), .46).worn(2, .34, .56).bump(9, .004)
WHITE = Mat("Alumina", (.52, .53, .52), .5)
RES = Mat("ResTop", (.006, .006, .007), .32, coat=.4)
EPOXY = Mat("Epoxy", (.0085, .0085, .0095), .55).worn(.5, .42, .64).bump(14, .008)
LASER = Mat("Laser", (.13, .135, .14), .7)
INK = Mat("Ink", (.36, .38, .39), .65)
STEEL = Mat("Can", (.60, .61, .63), .24, metal=1).worn(1.2, .16, .34)
CARRIER = Mat("Carrier", (.004, .011, .015), .34, coat=.4).worn(.6, .26, .44)
LID = Mat("Lid", (.60, .61, .63), .30, metal=1).worn(1.6, .25, .35, (1, 9, 1)).bump(1.4, .005, (1, 34, 1), 5)
RECESS = Mat("Recess", (.78, .43, .10), .30, metal=1, emit=(1., .36, .05), power=num("tex", .035)).worn(1.2, .22, .42, (6, 1, 1)).bump(1.3, .03, (26, 1, 1), 5)
SIGNAL = Mat("Signal", (1, .55, .15), .4, emit=(1., .27, .02), power=num("sig", 2.6))
HOT = Mat("Hot", (1, .8, .5), .4, emit=(1., .50, .14), power=num("hot", 16))
BLUE = Mat("Blue", (.2, .5, 1), .4, emit=(.10, .34, 1.), power=num("blue", 5))
DUST = Mat("Dust", (.42, .41, .39), .9)


# the monitor's own parts get the same close-up quality: grain and uneven shine that suit a 1 mm world
def renew(name, **k):
    old = M.get("MP_Mon_" + name)
    if old:
        old.user_remap(k["to"].m)


renew("Chip_Black", to=EPOXY)
renew("Nickel", to=STEEL)
renew("Gold_Contact", to=GOLD)
renew("Solder", to=TIN)
renew("Board_Black", to=BOARD)
renew("Ferrite", to=Mat("Ferrite", (.017, .017, .019), .5).worn(.8, .38, .62).bump(6, .02))
renew("Aluminium", to=Mat("Alu", (.58, .59, .61), .32, metal=1).worn(.8, .24, .44).bump(5, .004))
renew("Socket_Black", to=Mat("Socket", (.010, .010, .011), .42).worn(.9, .32, .54).bump(7, .008))
renew("Steel", to=Mat("Steel", (.48, .49, .51), .3, metal=1).worn(1, .2, .42).bump(3, .006))
renew("Graphite", to=Mat("Graphite", (.012, .012, .013), .6))


# ------------------------------------------------------------------ mesh helpers
def add(name, me, at=(0, 0, 0), rot=0., layer=COL):
    o = O.new(name, me)
    layer.objects.link(o)
    o.location, o.rotation_euler = at, (0, 0, rot)
    return o


def mesh(name, bm, mats, deg=35, normals=True):
    if normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m.m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def box(bm, x0, x1, y0, y1, z0, z1, mat=0, bevel=0., seg=2):
    vs = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    fs = [bm.faces.new([vs[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    for f in fs:
        f.material_index = mat
    if bevel:
        r = bmesh.ops.bevel(bm, geom=list({e for f in fs for e in f.edges}), offset=bevel, segments=seg, affect="EDGES", profile=.6)
        for f in r["faces"]:
            f.material_index = mat


def fillet(bm, x, sx, w, h, out, mat):                    # solder climbing the end of a part
    prof = [(x, h), (x + sx * out * .22, h * .55), (x + sx * out * .55, h * .2), (x + sx * out, .015), (x, .0)]
    a, b = [[bm.verts.new((px, y, pz)) for px, pz in prof] for y in (-w / 2, w / 2)]
    k = len(prof)
    for i in range(k):
        bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i])).material_index = mat
    bm.faces.new(a).material_index = mat
    bm.faces.new(b[::-1]).material_index = mat


def two_pole(name, L, w, h, body, end=.24, top=None):
    bm = bmesh.new()
    e = L * end
    box(bm, -L / 2 + e * .9, L / 2 - e * .9, -w / 2, w / 2, .02, h, 0, .02)
    if top:
        box(bm, -L / 2 + e, L / 2 - e, -w * .46, w * .46, h, h + .02, 2)
    for s in (-1, 1):
        x0, x1 = sorted((s * (L / 2 - e), s * L / 2))
        box(bm, x0, x1, -w / 2 - .015, w / 2 + .015, .01, h + .015, 1, .035)
        fillet(bm, s * L / 2 - s * .02, s, w * .96, h * .72, L * .2, 1)
        x0, x1 = sorted((s * (L / 2 - e), s * (L / 2 + L * .24)))
        box(bm, x0, x1, -w * .6, w * .6, -.01, .02, 1)
    return mesh(name, bm, [body, TIN] + ([top] if top else []))


CAP2, CAP3, CAP5 = two_pole("c0402", 1.0, .5, .5, CERAMIC), two_pole("c0603", 1.6, .8, .8, CERAMIC2), two_pole("c0805", 2.0, 1.25, 1.1, CERAMIC)
RES2, RES3 = two_pole("r0402", 1.0, .5, .32, WHITE, .22, RES), two_pole("r0603", 1.6, .8, .42, WHITE, .2, RES)
TANT = two_pole("tantalum", 3.4, 2.7, 1.8, EPOXY, .1)


def lead_mesh():                                            # gull-wing leg, root at x=0, foot towards +x
    bm, w, t = bmesh.new(), .24, .13
    line = [(-.2, .55), (.18, .55), (.30, .48), (.42, .16), (.52, .075), (1.0, .07)]
    up, lo = [], []
    for i, (x, z) in enumerate(line):
        p, q = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        d = Vector((q[0] - p[0], q[1] - p[1])).normalized()
        nx, nz = -d.y * t / 2, d.x * t / 2
        up.append((x + nx, z + nz)), lo.append((x - nx, z - nz))
    ring = up + lo[::-1]
    a, b = [[bm.verts.new((x, y, z)) for x, z in ring] for y in (-w / 2, w / 2)]
    k, n = len(ring), len(line)
    for i in range(k):
        bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
    for i in range(n - 1):
        for r in (a, b):
            bm.faces.new((r[i], r[i + 1], r[k - 2 - i], r[k - 1 - i]))
    box(bm, .38, 1.32, -.19, .19, -.01, .025, 0)
    fillet(bm, 1.0, 1, .3, .12, .24, 0)
    return mesh("lead", bm, [TIN], 40)


LEAD = lead_mesh()
FONTS = {k: bpy.data.fonts.load(f"C:/Windows/Fonts/{f}") for k, f in (("b", "arialbd.ttf"), ("r", "arial.ttf"))}
TXT = {}


def text(body, size, at, mat, rot=0., font="r", align="CENTER", h=.008):
    key = (body, size, mat, font, align)
    if key not in TXT:
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.font, cu.align_x, cu.align_y, cu.extrude, cu.resolution_u = body, size, FONTS[font], align, "CENTER", h, 4
        t = O.new("t", cu)
        COL.objects.link(t)
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.materials.clear()
        me.materials.append(mat.m)
        O.remove(t)
        TXT[key] = me
    return add("text", TXT[key], at, rot)


# ------------------------------------------------------------------ what stands where: look down on the board
STEP = .5
X0, Y0, NX, NY = -104., 18., 396, 236
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
busy = [[False] * NX for _ in range(NY)]                    # parts
for j in range(NY):
    for i in range(NX):
        hit, p, *_ = S.ray_cast(dg, Vector((X0 + i * STEP, Y0 + j * STEP, 60)), Vector((0, 0, -1)))
        busy[j][i] = not hit or p.z > TOP + .06 or p.z < TOP - .1
wire = [r[:] for r in busy]                                 # parts and copper


def cell(x, y):
    return round((x - X0) / STEP), round((y - Y0) / STEP)


def free(x0, x1, y0, y1, g):
    (a, b), (c, d) = cell(x0, y0), cell(x1, y1)
    return a >= 0 and b >= 0 and c < NX and d < NY and not any(g[j][i] for j in range(b, d + 1) for i in range(a, c + 1))


def take(x0, x1, y0, y1, *grids):
    (a, b), (c, d) = cell(x0, y0), cell(x1, y1)
    for g in grids:
        for j in range(max(0, b), min(NY, d + 1)):
            for i in range(max(0, a), min(NX, c + 1)):
                g[j][i] = True


# ------------------------------------------------------------------ the Texas chip: carrier, lid with the state cut into it, gold floor
cx, cy = CHIP
bm = bmesh.new()
box(bm, -15.5, 15.5, -15.5, 15.5, -.62, .22, 0, .06)
add("carrier", mesh("carrier", bm, [CARRIER]), (cx, cy, 0))
bm = bmesh.new()
for i in range(37):
    for j in range(37):
        if max(abs(i - 18), abs(j - 18)) > 15:
            bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=.27, matrix=__import__("mathutils").Matrix.Translation((-14.94 + .83 * i, -14.94 + .83 * j, -.8)))
add("balls", mesh("balls", bm, [TIN], 60), (cx, cy, 0))
LZ = 1.35                                                    # lid top
bm = bmesh.new()
box(bm, -13.1, 13.1, -13.1, 13.1, .22, .62, 0, .16, 3)       # flange
box(bm, -11.6, 11.6, -11.6, 11.6, .55, LZ - .42, 0, .12, 3)
add("lid_base", mesh("lid_base", bm, [LID]), (cx, cy, 0))
out = STORY["texas"]
mx, my = [(min(p[k] for p in out) + max(p[k] for p in out)) / 2 for k in (0, 1)]
span = max(max(p[k] for p in out) - min(p[k] for p in out) for k in (0, 1))
TS = 17.4 / span
tex = [((x - mx) * TS, (y - my) * TS + .7) for x, y in out]


def plate(name, loops, depth, bevel, mat, z):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = "2D", "BOTH", depth / 2 - bevel, bevel, 2, -bevel
    for lp in loops:
        s = cu.splines.new("POLY")
        s.points.add(len(lp) - 1)
        for p, q in zip(s.points, lp):
            p.co = (*q, 0, 1)
        s.use_cyclic_u = True
    cu.materials.append(mat.m)
    return add(name, cu, (cx, cy, z - depth / 2))


def rounded(r, c, n=8):
    return [(sx * (r - c) + c * math.cos(a), sy * (r - c) + c * math.sin(a)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in [(q + k / n) * math.pi / 2 for k in range(n + 1)]]


plate("lid_top", [rounded(11.6, .7), tex], .5, .05, LID, LZ)
bm = bmesh.new()
box(bm, -11, 11, -11, 11, LZ - .5, LZ - .34, 0)
add("recess", mesh("recess", bm, [RECESS]), (cx, cy, 0))
cu = bpy.data.curves.new("tex_line", "CURVE")                # thin light along the foot of the cut
cu.dimensions, cu.bevel_depth = "3D", .055
s = cu.splines.new("POLY")
s.points.add(len(tex) - 1)
for p, q in zip(s.points, tex):
    p.co = (*q, LZ - .30, 1)
s.use_cyclic_u = True
cu.materials.append(SIGNAL.m)
add("tex_line", cu, (cx, cy, 0))
text("MindPROS", 1.35, (cx - 10.2, cy - 10.1, LZ), LASER, font="b", align="LEFT")
text("DSP-002  MAIN", .72, (cx + 10.2, cy - 10.15, LZ), LASER, align="RIGHT")
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=28, radius=.42)
add("pin1", mesh("pin1", bm, [GOLD]), (cx - 14.3, cy - 14.3, .235))
for side in range(4):                                         # small capacitors on the carrier, round the lid
    for k in range(15):
        u, v = -11.9 + 1.7 * k, 14.25
        if side == 2 and k == 0:
            continue
        a = side * math.pi / 2
        add("c", CAP2, (cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a), .23), a + (math.pi / 2 if k % 5 == 4 else 0))
take(cx - 16.4, cx + 16.4, cy - 16.4, cy + 16.4, busy, wire)

# ------------------------------------------------------------------ the gold signal: comes in from the front, turns, enters the chip
SIG = [(-34, 10), (-34, 24), (-22, 36), (-9, 36), (-4, 41), (-4, 46.6)]


def strip(bm, pts, w, z0, z1, mat=0):
    off = []
    for i, p in enumerate(pts):
        d0 = Vector((p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])).normalized() if i else None
        d1 = Vector((pts[i + 1][0] - p[0], pts[i + 1][1] - p[1])).normalized() if i < len(pts) - 1 else None
        d = ((d0 or d1) + (d1 or d0)).normalized()
        c = d.dot(d1 or d0)
        nrm = Vector((-d.y, d.x)) * w / 2 / max(c, .4)
        off.append((Vector(p) + nrm, Vector(p) - nrm))
    vs = [[bm.verts.new((q.x, q.y, z)) for q, z in ((a, z0), (a, z1), (b, z1), (b, z0))] for a, b in off]
    for a, b in zip(vs, vs[1:]):
        for k in range(3):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])).material_index = mat
    for v in (vs[0], vs[-1]):
        bm.faces.new(v).material_index = mat


bm = bmesh.new()
strip(bm, SIG, .34, TOP, TOP + .06)
add("signal", mesh("signal", bm, [SIGNAL], 20))
for d in (-1, 1):                                            # its quiet copper neighbours
    bm = bmesh.new()
    strip(bm, [(x + d * .75 * (1 if k < 2 else .75), y - d * .55 * (0 if k < 2 else 1)) for k, (x, y) in enumerate(SIG)], .2, TOP, TOP + .045)
    add("signal_pair", mesh("signal_pair", bm, [GOLD], 20))
for (xa, ya), (xb, yb) in zip(SIG, SIG[1:]):
    n = int(math.hypot(xb - xa, yb - ya) / .4) + 1
    for k in range(n + 1):
        x, y = xa + (xb - xa) * k / n, ya + (yb - ya) * k / n
        take(x - 1.3, x + 1.3, y - 1.3, y + 1.3, busy, wire)

# ------------------------------------------------------------------ copper: real routes, 45 degree corners, never crossing
DIR = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def route(a, b, limit=2500):
    if not (0 <= a[0] < NX and 0 <= a[1] < NY and 0 <= b[0] < NX and 0 <= b[1] < NY):
        return None
    q, seen, back, n = [(0, 0, a, -1)], {}, {}, 0
    while q:
        _, g, c, d = heapq.heappop(q)
        if (c, d) in seen:
            continue
        seen[c, d] = 1
        n += 1
        if c == b:
            path, k = [c], (c, d)
            while k in back:
                k = back[k]
                path.append(k[0])
            return path[::-1]
        if n > limit:
            return None
        for e, (dx, dy) in enumerate(DIR):
            t = min((e - d) % 8, (d - e) % 8) if d >= 0 else 0
            if t > 1:
                continue
            x, y = c[0] + dx, c[1] + dy
            if not (0 <= x < NX and 0 <= y < NY) or (wire[y][x] and (x, y) != b) or (dx and dy and wire[c[1]][x] and wire[y][c[0]]):
                continue
            if ((x, y), e) in seen:
                continue
            g2 = g + (1.414 if dx and dy else 1) + t * 2.2
            back.setdefault(((x, y), e), (c, d))
            ax, ay = abs(x - b[0]), abs(y - b[1])
            heapq.heappush(q, (g2 + max(ax, ay) + .414 * min(ax, ay), g2, (x, y), e))
    return None


ends, done = [], 0


def copper(nets, guard=False):
    global done
    for a, b in nets:
        if time.time() - T0 > num("maxroute", 75):
            break
        p = route(cell(*a), cell(*b))
        if not p or len(p) < 4:
            continue
        pts = [p[0]] + [p[i] for i in range(1, len(p) - 1) if (p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) != (p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])] + [p[-1]]
        xy = [(X0 + i * STEP, Y0 + j * STEP) for i, j in pts]
        strip(bm_copper, xy, .2, TOP - .005, TOP + .04)
        for i, j in p:
            wire[j][i] = True
            if guard:
                busy[j][i] = True
        ends.extend((xy[0], xy[-1]))
        done += 1


bm_copper = bmesh.new()
nets = []
for k in range(24):                                          # chip to memory on both sides
    for q in (-1, 1):
        nets.append(((q * 17.2, 47.5 + k * 1.2), (q * 19.4, 47.5 + k * 1.2)))
for k in range(18):                                          # bundles to the front edge, the ports and the sides
    nets.append(((1 + k * .5 * 1.7, 45), (4 + k * 2.1, 19)))
    nets.append(((-14 + k * .5 * 1.7, 45) if k < 8 else (-15, 45 - (k - 8) * .5), (-32 + k * 1.0, 19)))
    nets.append(((-14 + k * 1.5, 79.5), (-40 + k * 4.4, 122)))
    nets.append(((33, 52 + k * 1.0), (61, 50 + k * 1.5)))
    nets.append(((-33, 52 + k * 1.0), (-62, 74 + k * 1.5)))
copper(nets, True)

# ------------------------------------------------------------------ extra parts, only where the board is free
pads = []                                                    # copper ends that want a trace


def put(me, x, y, rot, hx, hy, z=TOP, gap=.45):
    if rot % 2:
        hx, hy = hy, hx
    if not free(x - hx - gap, x + hx + gap, y - hy - gap, y + hy + gap, busy):
        return False
    add("p", me, (x, y, z), rot * math.pi / 2 + rnd.gauss(0, .012))
    take(x - hx - .2, x + hx + .2, y - hy - .2, y + hy + .2, busy, wire)
    return True


def chip(x, y, w, d, h, name, legs=0, pitch=.65, rot=0):
    r = w / 2 + (1.4 if legs else 0)
    if not free(x - r - .6, x + r + .6, y - d / 2 - .6, y + d / 2 + .6, busy):
        return
    bm = bmesh.new()
    box(bm, -w / 2, w / 2, -d / 2, d / 2, .1, h, 0, .09)
    bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=.26, matrix=__import__("mathutils").Matrix.Translation((-w / 2 + .7, d / 2 - .7, h + .003)))
    add("chip", mesh("chip", bm, [EPOXY]), (x, y, TOP))
    text(name, min(.95, w / 5), (x, y + .5, TOP + h), LASER, font="b")
    text(f"{rnd.randint(1000, 9999)} {rnd.choice('ABCDEFGH')}{rnd.randint(1, 9)}", min(.7, w / 7), (x, y - .7, TOP + h), LASER)
    for s in (-1, 1):
        for k in range(legs):
            yy = y + (k - (legs - 1) / 2) * pitch
            add("lead", LEAD, (x + s * w / 2, yy, TOP), 0 if s > 0 else math.pi)
            if k % 2 == 0:
                pads.append((x + s * (w / 2 + 1.6), yy))
    take(x - r, x + r, y - d / 2 - .1, y + d / 2 + .1, busy, wire)


# legs for the monitor's own chips (their simple legs are hidden)
for x, y, w, d in ((-25, 112, 9, 9), (5, 112, 9, 9), (50, 108, 9, 9), (70, 44, 9, 9), (70, 68, 12, 14)):
    for s in (-1, 1):
        n = int(d / .65) - 1
        for k in range(n):
            add("lead", LEAD, (x + s * w / 2, y + (k - (n - 1) / 2) * .65, TOP), 0 if s > 0 else math.pi)
            if k % 2 == 0:
                pads.append((x + s * (w / 2 + 1.7), y + (k - (n - 1) / 2) * .65))
    take(x - w / 2 - 1.5, x + w / 2 + 1.5, y - d / 2, y + d / 2, busy, wire)
    text("MindPROS", 1.0, (x, y + .8, .012), LASER, font="b")
    text("DSP-002", .8, (x, y - .6, .012), LASER)
for x, y in ((-26, 54), (-26, 71), (26, 54), (26, 71)):
    text("MindPROS", 1.25, (x, y + 1.5, .105), LASER, font="b", rot=math.pi / 2)
    text("MEM  8 Gb", .85, (x + 1.8, y + 1.5, .105), LASER, rot=math.pi / 2)
    for k in range(9):
        for s in (-1, 1):
            put(CAP2, x + s * 6.3, y - 5.6 + 1.4 * k, 0, .62, .3, gap=.05)
chip(-46, 80, 6, 8, 1.1, "AUDIO", 11)
chip(38, 34, 5, 6.5, 1.0, "CLOCK", 8)
chip(24, 33, 4.4, 5, .95, "FLASH", 6)
chip(-52, 32, 5, 6.5, 1.0, "POWER", 8)
chip(42, 88, 6, 6, 1.0, "USB", 8)
chip(-12, 92, 5, 5, .9, "HDMI", 6)
chip(18, 94, 5, 5, .9, "DP", 6)

# can crystals
bm = bmesh.new()
box(bm, -1.6, 1.6, -1.25, 1.25, 0, .35, 0, .1)
box(bm, -1.45, 1.45, -1.1, 1.1, .3, .75, 0, .14, 3)
XTAL = mesh("xtal", bm, [STEEL])
for x, y in ((13, 38), (47, 33), (-34, 90), (31, 88)):
    if put(XTAL, x, y, 0, 1.6, 1.25):
        text("27.000", .6, (x, y, TOP + .75), LASER)

# choke coils in a row beside the chip: the chip's own supply
bm = bmesh.new()
box(bm, -2.6, 2.6, -2.6, 2.6, .12, 2.9, 0, .32, 3)
for s in (-1, 1):
    x0, x1 = sorted((s * 1.9, s * 2.78))
    box(bm, x0, x1, -1.5, 1.5, 0, .9, 1, .06)
    fillet(bm, s * 2.76, s, 2.9, .7, .5, 1)
CHOKE = mesh("choke", bm, [Mat("Choke", (.024, .024, .027), .5).worn(.9, .36, .6).bump(5, .03), TIN])
for x, y in ((9, 25), (16, 25), (23, 25), (30, 25), (-38, 44), (-38, 51), (-38, 58), (-38, 65)):
    if put(CHOKE, x, y, 0, 3.2, 2.6, gap=.3):
        text("R47", 1.35, (x, y, TOP + 2.9), LASER, font="b")
        for k in range(3):
            put(CAP5, x - 1.9 + 1.9 * k, y + 4.2, 1, 1.3, .7, gap=.1)

# rows of small parts, in families, as on a real board
ref = 100
for x, y, n, me, rot, dx, dy, pit in [(-17.9 - 1.0, 62 - 12 + 0, 0, CAP2, 0, 0, 1, 1.3)] + [
        (rnd.uniform(-60, 88), rnd.uniform(20, 128), rnd.randint(2, 7), rnd.choice((CAP2, CAP2, CAP2, RES2, RES2, CAP3, RES3, CAP5)), rnd.randint(0, 1), None, None, None) for _ in range(900)]:
    if not n:
        continue
    hx, hy = {CAP2: (.74, .3), RES2: (.74, .3), CAP3: (1.2, .48), RES3: (1.2, .48), CAP5: (1.5, .75)}[me]
    x, y, pit = round(x / 1.3) * 1.3, round(y / 1.3) * 1.3, hy * 2 + rnd.choice((.45, .45, .8))
    ok = 0
    for k in range(n):
        px, py = (x, y + k * pit) if rot == 0 else (x + k * pit, y)
        if put(me, px, py, rot, hx, hy, gap=.2):
            ok += 1
            ux, uy = (hx + .5, 0) if rot == 0 else (0, hx + .5)
            pads += [(px + ux, py + uy)] if k % 2 else [(px - ux, py - uy)]
    if ok > 1 and rnd.random() < .7:
        ref += 1
        lx, ly = (x - .2, y - hy - .95) if rot == 0 else (x + (n - 1) * pit / 2, y - hx - .95)
        if free(lx - 1.2, lx + 1.2, ly - .4, ly + .4, busy):
            text(f"{'R' if me in (RES2, RES3) else 'C'}{ref}", .75, (lx, ly, TOP), INK)
            take(lx - 1.2, lx + 1.2, ly - .4, ly + .4, busy)
for x, y in ((-55, 45), (40, 46), (46, 96), (58, 90)):
    put(TANT, x, y, 0, 2.2, 1.4)

nets = []
rnd.shuffle(pads)
for p in pads:
    near = [q for q in rnd.sample(pads, min(60, len(pads))) if 5 < math.dist(p, q) < 34]
    if near:
        nets.append((p, min(near, key=lambda q: math.dist(p, q))))
    else:
        nets.append((p, (p[0] + rnd.choice((-1, 1)) * rnd.uniform(4, 14), p[1] + rnd.uniform(4, 12))))
copper(nets)
nets = []
for _ in range(700):                                         # the free areas get their own short bundles
    x, y, dx, dy, sx, sy = rnd.uniform(-62, 80), rnd.uniform(19, 120), rnd.uniform(-14, 14), rnd.uniform(5, 16), *rnd.choice(((1, 0), (0, 1), (1, 0)))
    if free(x - 1, x + 1, y - 1, y + 1, wire):
        for k in range(rnd.randint(2, 7)):
            nets.append(((x + sx * k, y + sy * k), (x + dx + sx * k, y + dy + sy * k)))
copper(nets)
add("traces", mesh("traces", bm_copper, [TRACE], 25))
for _ in range(1500):                                        # stitching holes to the ground layer
    x, y = X0 + rnd.randrange(NX) * STEP, Y0 + rnd.randrange(NY) * STEP
    if free(x - .5, x + .5, y - .5, y + .5, wire) and free(x - .5, x + .5, y - .5, y + .5, busy):
        ends.append((x, y))
        take(x - .3, x + .3, y - .3, y + .3, wire)
bm = bmesh.new()
for x, y in ends:
    r = [[bm.verts.new((x + q * math.cos(k * math.pi / 8), y + q * math.sin(k * math.pi / 8), z)) for k in range(16)] for q, z in ((.31, TOP + .02), (.28, TOP + .055), (.15, TOP + .055), (.14, TOP + .01))]
    for a, b in zip(r, r[1:]):
        for k in range(16):
            bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k])).material_index = 0
    bm.faces.new(r[-1]).material_index = 1
add("vias", mesh("vias", bm, [GOLD, DARK], 40))

# printed outlines
bm = bmesh.new()
for x, y, a, b in ((0, 62, 17.2, 17.2), (-26, 54, 5.6, 7.6), (-26, 71, 5.6, 7.6), (26, 54, 5.6, 7.6), (26, 71, 5.6, 7.6)):
    for sx in (-1, 1):
        for sy in (-1, 1):
            strip(bm, [(x + sx * (a - 2), y + sy * b), (x + sx * a, y + sy * b), (x + sx * a, y + sy * (b - 2))], .13, TOP, TOP + .05)
add("outline", mesh("outline", bm, [INK], 20))
text("MindPROS", 3.6, (-50, 23.5, TOP), INK, font="b")
text("DSP-002 MAIN  REV A", 1.3, (-50, 20.6, TOP), INK)
text("U1", 1.2, (-15.8, 43.6, TOP), INK, font="b")

# fine dust, a few fibres
bm = bmesh.new()
for _ in range(2600):
    x, y = rnd.uniform(-60, 60), rnd.uniform(16, 100)
    hit, p, nrm, *_ = S.ray_cast(dg, Vector((x, y, 60)), Vector((0, 0, -1)))
    z = LZ if max(abs(x - cx), abs(y - cy)) < 11.4 else TOP + .02
    r = abs(rnd.gauss(.012, .014)) + .006
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=__import__("mathutils").Matrix.Translation((x, y, z + r * .4)))
add("dust", mesh("dust", bm, [DUST], 60, False))

# ------------------------------------------------------------------ light: near black, one soft key on the metal, blue edge, gold from the signal
W_ = S.world = bpy.data.worlds.new("LK")
W_.use_nodes = True
W_.node_tree.nodes["Background"].inputs[0].default_value = (.010, .014, .022, 1)
W_.node_tree.nodes["Background"].inputs[1].default_value = num("world", .35)


def area(name, at, to, size, sy, watts, col, spread=180):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color, li.spread = "RECTANGLE", size, sy, watts, col, math.radians(spread)
    o = add(name, li, at)
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


area("key", (22, 150, 78), (2, 62, 0), 70, 26, num("key", 11000), (.92, .96, 1), 110)
area("rim", (-95, 100, 34), (0, 62, 0), 60, 10, num("rim", 13000), (.16, .42, 1.), 120)
area("fill", (60, -20, 70), (5, 60, 0), 60, 60, num("fill", 1500), (.70, .82, 1), 120)
area("far", (110, 170, 40), (60, 120, 0), 50, 14, num("far", 6000), (.30, .55, 1.), 120)
for x, y, z, w in ((-22, 36, 3, 1), (-6, 39, 2.2, .8), (-34, 20, 3, .8)):
    li = bpy.data.lights.new("gold", "POINT")
    li.energy, li.color, li.shadow_soft_size = num("gold", 160) * w, (1, .48, .12), .8
    add("gold", li, (x, y, z)).visible_camera = False
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=.42)
sp = add("spark", mesh("spark", bm, [HOT], 60), (-14, 36, TOP + .05))      # a pulse lying in the line
sp.scale = (6.5, .42, .12)

# ------------------------------------------------------------------ camera and render
cam = bpy.data.cameras.new("CAM")
co = add("CAM", cam, vec("cam", "-25,13,21"))
co.rotation_euler = (vec("look", "-9,58,1") - co.location).to_track_quat("-Z", "Y").to_euler()
cam.sensor_fit, cam.angle_y = "VERTICAL", math.radians(num("fov", 36))
cam.clip_start, cam.clip_end = .2, 2000
cam.dof.use_dof = True
cam.dof.aperture_blades = 9
fp = vec("focus", "0,55,1.3")
cam.dof.focus_distance = (fp - co.location).dot((vec("look", "-9,58,1") - co.location).normalized())
# 1 unit = 1 mm here, but Blender reads units as metres: f-number for the wanted lens opening (blur) in mm
f_mm = cam.sensor_height / 2 / math.tan(cam.angle_y / 2)
cam.dof.aperture_fstop = f_mm / 1000 / num("open", .7)
S.camera = co
R = S.render
R.engine, R.resolution_x, R.resolution_y, R.resolution_percentage, R.filepath = "CYCLES", W, H, 100, str(OUT)
R.image_settings.file_format = "PNG"
C = S.cycles
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "OPTIX"
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "OPTIX"
C.device, C.samples, C.use_adaptive_sampling, C.adaptive_threshold = "GPU", SAMPLES, True, .01
C.use_denoising, C.denoiser, C.max_bounces, C.glossy_bounces, C.sample_clamp_indirect = True, "OPENIMAGEDENOISE", 8, 5, 8
S.view_settings.view_transform, S.view_settings.look, S.view_settings.exposure = "AgX", "AgX - Medium High Contrast", num("exp", 0)
print(f"BUILT {time.time() - T0:.0f}s parts {len(COL.objects)} traces {done}/{len(nets)} vias {len(ends)}")
if not (OPT.get("force") or not OUT.exists()):
    sys.exit(f"ERROR refusing to overwrite {OUT}")
t = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDERED {time.time() - t:.0f}s")
