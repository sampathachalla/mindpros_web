"""LCG07, look test: the city of film07_v002.py as a photographed place. Same lots, plot, civic hall and gold line;
the buildings are built with recessed windows and rooms behind the glass, the streets are wet asphalt with kerbs, cars and
real street lamps, the light is a blue hour sky. One picture, nothing else: the film script and the .blend files are only read.
  blender -b --factory-startup --python-exit-code 3 -P city_look_v003.py -- OUT.png W H SAMPLES [key=value ...]
Keys: cam=x,y,z  look=x,y,z  fov=degrees (upright)  sky=strength  lamps=watts  exp=stops"""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
A = sys.argv[sys.argv.index("--") + 1:]
OUT, W, H, SAMPLES = Path(A[0]), int(A[1]), int(A[2]), int(A[3])
KEY = dict(a.split("=", 1) for a in A[4:])
num = lambda k, d: float(KEY.get(k, d))
vec = lambda k, d: tuple(map(float, KEY.get(k, d).split(",")))

src = (HERE / "film07_v002.py").read_text(encoding="utf-8")
F = {"__file__": str(HERE / "film07_v002.py"), "__name__": "film07"}
exec(compile(src[:src.rindex("\nmain()")], "film07_v002.py", "exec"), F)
sys.path.insert(0, str(HERE.parents[1] / "Scripts"))
import story as Y  # noqa: E402

t0 = time.time()
F["studio"]("city")
S, D = F["S"], bpy.data
F["load"]("v004/world.glb", F["MESH"])
LOGO = {}
F["load"]("v002/logo.glb", LOGO)
MESH = F["MESH"]
rand = np.random.default_rng(31)
CAM, LOOK, FOV = vec("cam", "-5.4,-37.5,9.0"), vec("look", "7.6,-9,2.0"), num("fov", 31)
HAZE = (.062, .058, .066)


# ---------------------------------------------------------------- materials
def mat(name):
    m = D.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def node(N, kind, **k):
    n = N.new("ShaderNode" + kind)
    for a, v in k.items():
        setattr(n, a, v)
    return n


def math_(N, L, op, a, b=None, c=None):
    n = node(N, "Math", operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


def ramp(N, L, v, a, b, lo=0., hi=1.):
    n = node(N, "MapRange", interpolation_type="SMOOTHSTEP")
    L.new(v, n.inputs[0])
    for i, q in enumerate((a, b, lo, hi)):
        n.inputs[i + 1].default_value = q
    return n.outputs[0]


def noise(N, L, vec_, scale, detail=6, rough=.55):
    n = node(N, "TexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
    L.new(vec_, n.inputs["Vector"])
    return n.outputs[0]


def times(N, L, a, b):
    n = node(N, "Mix", data_type="RGBA", blend_type="MULTIPLY")
    n.inputs[0].default_value = 1
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            n.inputs[i].default_value = (*v, 1)
        else:
            L.new(v, n.inputs[i])
    return n.outputs[2]


def haze(m, shader):
    """Damp evening air between the camera and far things."""
    N, L = m.node_tree.nodes, m.node_tree.links
    d, p = node(N, "CameraData").outputs["View Distance"], node(N, "LightPath").outputs["Is Camera Ray"]
    k = math_(N, L, "MULTIPLY", ramp(N, L, d, 30, 120, 0, .72), p)
    e, x = node(N, "Emission"), node(N, "MixShader")
    e.inputs[0].default_value = (*HAZE, 1)
    L.new(k, x.inputs[0]), L.new(shader, x.inputs[1]), L.new(e.outputs[0], x.inputs[2])
    L.new(x.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    return m


def wall(name, kind):
    """Walls carry their own colour (attribute) and their place in units (UV): joints, streaks and dirt follow from it."""
    m, N, L, P = mat(name)
    tint, uv, pos = node(N, "VertexColor", layer_name="Tint").outputs[0], node(N, "UVMap").outputs[0], node(N, "NewGeometry").outputs["Position"]
    big, fine = noise(N, L, pos, .9), noise(N, L, pos, 26, 5)
    streak = node(N, "Mapping")
    streak.inputs["Scale"].default_value = (9, .55, 1)
    L.new(uv, streak.inputs[0])
    run = noise(N, L, streak.outputs[0], 1.6, 6, .62)
    dirt = math_(N, L, "MULTIPLY", ramp(N, L, big, .2, .8, .72, 1.14), ramp(N, L, run, .3, .66, .74, 1.05))
    dirt = math_(N, L, "MULTIPLY", dirt, ramp(N, L, fine, .2, .8, .88, 1.08))
    c = node(N, "CombineColor")
    for i in range(3):
        L.new(dirt, c.inputs[i])
    colour, height = times(N, L, tint, c.outputs[0]), None
    if kind in ("brick", "stone"):
        b = node(N, "TexBrick")
        L.new(uv, b.inputs["Vector"])
        w, h, gap = (.05, .017, .0022) if kind == "brick" else (.21, .105, .0028)
        for k, v in (("Scale", 1), ("Brick Width", w), ("Row Height", h), ("Mortar Size", gap), ("Mortar Smooth", .3), ("Bias", 0)):
            b.inputs[k].default_value = v
        a, z = ((1.12, 1.05, 1), (.66, .62, .62)) if kind == "brick" else ((1.06, 1.05, 1.03), (.88, .87, .86))
        b.inputs["Color1"].default_value, b.inputs["Color2"].default_value = (*a, 1), (*z, 1)
        b.inputs["Mortar"].default_value = (.8, .78, .76, 1) if kind == "brick" else (.45, .44, .43, 1)
        colour, height = times(N, L, colour, b.outputs[0]), b.outputs[1]
    L.new(colour, P.inputs["Base Color"])
    P.inputs["Roughness"].default_value = dict(brick=.86, stone=.72, concrete=.78, metal=.38)[kind]
    P.inputs["Metallic"].default_value = .85 if kind == "metal" else 0
    bump = node(N, "Bump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .35, .004
    L.new(math_(N, L, "SUBTRACT", fine, height) if height is not None else fine, bump.inputs["Height"])
    L.new(bump.outputs[0], P.inputs["Normal"])
    return haze(m, P.outputs[0])


def plain(name, rgb, rough, metal=0., scale=8., vary=.35, bump=.2, coat=0.):
    m, N, L, P = mat(name)
    pos = node(N, "NewGeometry").outputs["Position"]
    k = ramp(N, L, noise(N, L, pos, scale), .25, .75, 1 - vary, 1 + vary)
    s = node(N, "VectorMath", operation="SCALE")
    s.inputs[0].default_value = rgb
    L.new(k, s.inputs["Scale"]), L.new(s.outputs[0], P.inputs["Base Color"])
    L.new(ramp(N, L, noise(N, L, pos, scale * 2.7), .3, .7, max(.03, rough - .12), min(1, rough + .1)), P.inputs["Roughness"])
    P.inputs["Metallic"].default_value, P.inputs["Coat Weight"].default_value = metal, coat
    if bump:
        b = node(N, "Bump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, .006
        L.new(noise(N, L, pos, scale * 9), b.inputs["Height"]), L.new(b.outputs[0], P.inputs["Normal"])
    return haze(m, P.outputs[0])


def glow(name, rgb, k):
    m = D.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    e, o = node(N, "Emission"), node(N, "OutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*rgb, 1), k
    L.new(e.outputs[0], o.inputs[0])
    return m


def glass():
    """A pane: mirror at a flat angle, the room behind it straight on. No refraction, a pane is thin."""
    m = D.materials.new("glass")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    t, g, x, f, o, b = (node(N, k) for k in ("BsdfTransparent", "BsdfGlossy", "MixShader", "Fresnel", "OutputMaterial", "Bump"))
    t.inputs[0].default_value = (.74, .80, .80, 1)
    g.inputs["Roughness"].default_value, f.inputs[0].default_value = .025, 1.75
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .10, .02
    L.new(noise(N, L, node(N, "NewGeometry").outputs["Position"], 3.2, 2), b.inputs["Height"])
    L.new(b.outputs[0], g.inputs["Normal"]), L.new(b.outputs[0], f.inputs["Normal"])
    L.new(f.outputs[0], x.inputs[0]), L.new(t.outputs[0], x.inputs[1]), L.new(g.outputs[0], x.inputs[2])
    L.new(x.outputs[0], o.inputs[0])
    return m


def room():
    """Behind the glass. Tint = (light, warmth, own number); UV = place on that wall, v up. Lit from its ceiling."""
    m, N, L, P = mat("room")
    c = node(N, "SeparateColor")
    L.new(node(N, "VertexColor", layer_name="Tint").outputs[0], c.inputs[0])
    light, warm, seed = c.outputs
    q = node(N, "SeparateXYZ")
    uv = node(N, "UVMap").outputs[0]
    L.new(uv, q.inputs[0])
    shift = node(N, "CombineXYZ")
    L.new(math_(N, L, "MULTIPLY_ADD", seed, 37., q.outputs[0]), shift.inputs[0]), L.new(q.outputs[1], shift.inputs[1])
    things = node(N, "TexVoronoi", distance="CHEBYCHEV")       # shelves, desks, pictures: only soft dark shapes
    things.inputs["Scale"].default_value = 3.1
    L.new(shift.outputs[0], things.inputs["Vector"])
    s = node(N, "SeparateColor")
    L.new(things.outputs["Color"], s.inputs[0])
    low = ramp(N, L, q.outputs[1], .42, .72, 1, 0)
    k = math_(N, L, "SUBTRACT", 1, math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", s.outputs[0], .75), low))
    k = math_(N, L, "MULTIPLY", k, ramp(N, L, q.outputs[1], -.1, 1.05, .38, 1.15))
    mix = node(N, "Mix", data_type="RGBA")
    mix.inputs[6].default_value, mix.inputs[7].default_value = (1, .52, .20, 1), (1, .86, .66, 1)
    L.new(warm, mix.inputs[0])
    L.new(mix.outputs[2], P.inputs["Emission Color"])
    L.new(math_(N, L, "MULTIPLY", k, light), P.inputs["Emission Strength"])
    P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value = (.10, .095, .09, 1), .9
    m.cycles.emission_sampling = "NONE"
    return m


def blind():
    m, N, L, P = mat("blind")
    c = node(N, "SeparateColor")
    L.new(node(N, "VertexColor", layer_name="Tint").outputs[0], c.inputs[0])
    P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value = (.42, .40, .36, 1), .8
    P.inputs["Emission Color"].default_value = (1, .72, .44, 1)
    L.new(math_(N, L, "MULTIPLY", c.outputs[0], .30), P.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    return m


M = dict(brick=wall("w brick", "brick"), stone=wall("w stone", "stone"), concrete=wall("w concrete", "concrete"), panel=wall("w panel", "metal"),
         frame=plain("frame", (.028, .030, .034), .38, .8, 30, .2, 0), glass=glass(), room=room(), blind=blind(),
         roof=None, gear=plain("gear", (.30, .31, .32), .42, .7, 5, .35), gear2=plain("gear dark", (.085, .088, .095), .55, .3, 5, .35),
         lampmetal=plain("lamp metal", (.02, .021, .023), .4, .8, 20, .2, 0), kerb=plain("kerb", (.17, .165, .155), .75, 0, 7, .3), sign=plain("shop sign", (.035, .037, .042), .5, 0, 3, .5, 0))


def roof_mat():
    """Bitumen sheets in strips, patched, with water standing on them."""
    m, N, L, P = mat("roof")
    pos = node(N, "NewGeometry").outputs["Position"]
    b = node(N, "TexBrick")
    L.new(pos, b.inputs["Vector"])
    for k, v in (("Scale", 1), ("Brick Width", 1.5), ("Row Height", .17), ("Mortar Size", .006), ("Mortar Smooth", .6)):
        b.inputs[k].default_value = v
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = (.060, .061, .063, 1), (.088, .087, .085, 1), (.024, .024, .025, 1)
    wet = ramp(N, L, noise(N, L, pos, .75, 5), .53, .60)
    k = node(N, "CombineColor")
    v = math_(N, L, "MULTIPLY", ramp(N, L, noise(N, L, pos, 5, 8), .3, .7, .6, 1.35), ramp(N, L, wet, 0, 1, 1, .5))
    for i in range(3):
        L.new(v, k.inputs[i])
    L.new(times(N, L, b.outputs[0], k.outputs[0]), P.inputs["Base Color"])
    L.new(ramp(N, L, wet, 0, 1, .82, .06), P.inputs["Roughness"])
    q = node(N, "Bump")
    q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = .3, .006
    L.new(math_(N, L, "MULTIPLY", noise(N, L, pos, 60, 3), math_(N, L, "SUBTRACT", 1, wet)), q.inputs["Height"]), L.new(q.outputs[0], P.inputs["Normal"])
    return haze(m, P.outputs[0])


M["roof"] = roof_mat()


# ---------------------------------------------------------------- quads, gathered per material
class Heap:
    def __init__(self):
        self.d = {}

    def add(self, m, p, uv, tint):
        """p: (n, 4, 3), uv: (n, 4, 2), tint: (n, 3)"""
        self.d.setdefault(m, []).append((p, uv, np.repeat(np.asarray(tint, float)[:, None], 4, 1)))

    def build(self):
        for m, rows in self.d.items():
            p, uv, c = (np.concatenate([r[i] for r in rows]).astype("f") for i in range(3))
            n = len(p)
            me = D.meshes.new("city " + m)
            me.vertices.add(n * 4), me.loops.add(n * 4), me.polygons.add(n)
            me.vertices.foreach_set("co", p.ravel())
            me.loops.foreach_set("vertex_index", np.arange(n * 4, dtype="i"))
            me.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype="i"))
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
            me.color_attributes.new("Tint", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate([c, np.ones((n, 4, 1), "f")], 2).ravel())
            me.update(calc_edges=True), me.validate()
            me.materials.append(M[m])
            S.collection.objects.link(D.objects.new("city " + m, me))
            print("QUADS", m, n, flush=True)


HEAP = Heap()


class Face:
    """One side of a volume: u to the right, v up, o out of the wall."""
    def __init__(self, side, x, y, w, d):
        self.o, self.u, self.n = {0: ((x, y - d / 2), (1, 0), (0, -1)), 1: ((x + w / 2, y), (0, 1), (1, 0)), 2: ((x - w / 2, y), (0, -1), (-1, 0)), 3: ((x, y + d / 2), (-1, 0), (0, 1))}[side]
        self.span = w if side in (0, 3) else d

    def __call__(self, q):
        q = np.asarray(q, float)
        r = np.empty(q.shape)
        for i in (0, 1):
            r[..., i] = self.o[i] + q[..., 0] * self.u[i] + q[..., 2] * self.n[i]
        r[..., 2] = q[..., 1]
        return r


def rect(u0, u1, v0, v1, o):
    return [(u0, v0, o), (u1, v0, o), (u1, v1, o), (u0, v1, o)]


def block(u0, u1, v0, v1, back, out):
    """Front, sides, top and underside of a bar on a wall."""
    return [rect(u0, u1, v0, v1, out), [(u1, v0, out), (u1, v0, back), (u1, v1, back), (u1, v1, out)], [(u0, v0, back), (u0, v0, out), (u0, v1, out), (u0, v1, back)],
            [(u0, v1, out), (u1, v1, out), (u1, v1, back), (u0, v1, back)], [(u0, v0, back), (u1, v0, back), (u1, v0, out), (u0, v0, out)]]


def put(m, face, quads, tint):
    q = np.array(quads, float)
    HEAP.add(m, face(q), q[..., :2], np.tile(tint, (len(q), 1)))


def cell(w, h, hole, wall_m, deep, bars, blind_to, sill, room_deep=.34):
    """One window with its piece of wall. Returns {material: quads}, u from 0 to w, v from 0 to h."""
    l, r, b, t = hole[0] * w, hole[1] * w, hole[2] * h, hole[3] * h
    g = {}
    a = g.setdefault(wall_m, [])
    a += [rect(0, w, 0, b, 0), rect(0, w, t, h, 0), rect(0, l, b, t, 0), rect(r, w, b, t, 0)]
    a += [[(l, b, 0), (l, b, -deep), (l, t, -deep), (l, t, 0)], [(r, b, -deep), (r, b, 0), (r, t, 0), (r, t, -deep)],
          [(l, b, 0), (r, b, 0), (r, b, -deep), (l, b, -deep)], [(l, t, -deep), (r, t, -deep), (r, t, 0), (l, t, 0)]]
    if sill:
        a += block(l - .02, r + .02, b - .025, b, 0, .022)
    f, e = g.setdefault("frame", []), .011
    f += block(l, l + e, b, t, -deep, -deep + .012) + block(r - e, r, b, t, -deep, -deep + .012) + block(l, r, b, b + e, -deep, -deep + .012) + block(l, r, t - e, t, -deep, -deep + .012)
    for kind, x in bars:
        f += block(l + (r - l) * x - .005, l + (r - l) * x + .005, b, t, -deep, -deep + .010) if kind == "u" else block(l, r, b + (t - b) * x - .005, b + (t - b) * x + .005, -deep, -deep + .010)
    j = rand.uniform(-.0009, .0009, 4)
    g["glass"] = [[(l, b, -deep + .002 + j[0]), (r, b, -deep + .002 + j[1]), (r, t, -deep + .002 + j[2]), (l, t, -deep + .002 + j[3])]]
    z, y0, y1 = -deep - room_deep, .02 * h, .97 * h
    g["room"] = [rect(.01, w - .01, y0, y1, z), [(.01, y0, -deep), (.01, y0, z), (.01, y1, z), (.01, y1, -deep)], [(w - .01, y0, z), (w - .01, y0, -deep), (w - .01, y1, -deep), (w - .01, y1, z)],
                 [(.01, y0, -deep), (w - .01, y0, -deep), (w - .01, y0, z), (.01, y0, z)], [(.01, y1, z), (w - .01, y1, z), (w - .01, y1, -deep), (.01, y1, -deep)]]
    if blind_to:
        g["blind"] = [rect(l, r, t - (t - b) * blind_to, t, -deep - .012)]
    return g


STYLE = dict(brick=dict(bay=.33, hole=(.25, .75, .24, .84), deep=.045, bars=[("v", .5)], sill=True), stone=dict(bay=.36, hole=(.22, .78, .18, .86), deep=.06, bars=[("u", .5), ("v", .68)], sill=True),
             concrete=dict(bay=.5, hole=(.03, .97, .40, .94), deep=.05, bars=[("u", .33), ("u", .67)], sill=False), panel=dict(bay=.34, hole=(.03, .97, .20, .985), deep=.022, bars=[("v", .28)], sill=False))
BLINDS = (0, 0, 0, .22, .45, .8)


def windows(face, kind, z, floors, fl, tint, busy):
    """All upper floors of one side at once: a few window types, put in place with numpy."""
    st = STYLE[kind]
    n = max(1, round(face.span / st["bay"]))
    w = face.span / n
    u, v = np.meshgrid(np.arange(n) * w - face.span / 2, z + np.arange(floors) * fl)
    level = np.where(rand.random((floors, 1)) < .22, busy * 2.3, busy * rand.uniform(.35, 1.1, (floors, 1)))
    lit = rand.random((floors, n)) < level
    run = rand.random((floors, n)) < .55                       # a room is often wider than one window
    lit[:, 1:] = np.where(run[:, 1:], lit[:, :-1], lit[:, 1:])
    power = np.where(lit, rand.uniform(.5, 2.3, (floors, n)) * rand.uniform(.6, 1.2, (floors, 1)), rand.uniform(0, .012, (floors, n)))
    warm = np.clip(np.repeat(rand.random((floors, 1)), n, 1) * .7 + rand.random((floors, n)) * .3, 0, 1)
    pick = rand.integers(0, len(BLINDS), (floors, n))
    for i, b in enumerate(BLINDS):
        at = pick == i
        if not at.any():
            continue
        o = np.stack([u[at], v[at], np.zeros(at.sum())], 1)
        info = np.stack([power[at], warm[at], rand.random(at.sum())], 1)
        for m, quads in cell(w, fl, st["hole"], kind, st["deep"], st["bars"], b, st["sill"]).items():
            q = np.array(quads)
            p = (q[None] + o[:, None, None]).reshape(-1, 4, 3)
            if m == "room":
                uv = np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]] * 3 + [[(0, 0)] * 4] + [[(0, 1.05)] * 4], float)
                uv = np.tile(uv, (len(o), 1, 1))
            else:
                uv = p[..., :2]
            HEAP.add(m, face(p), uv, np.repeat(info, len(q), 0) if m in ("room", "blind") else np.tile(tint, (len(p), 1)))


LAMPS = []                                                     # (place, watts, colour, size)


def box(m, x, y, z, w, d, h, tint):
    for s in range(4):
        f = Face(s, x, y, w, d)
        put(m, f, [rect(-f.span / 2, f.span / 2, z, z + h, 0)], tint)
    a, b = w / 2, d / 2
    for zz in (z + h, z):
        q = np.array([[(x - a, y - b, zz), (x + a, y - b, zz), (x + a, y + b, zz), (x - a, y + b, zz)]])
        HEAP.add(m, q if zz > z else q[:, ::-1], q[..., :2], np.array([tint]))


def ring(m, x, y, z, w, d, t, h, tint):
    for a in (-1, 1):
        box(m, x, y + a * (d - t) / 2, z, w, t, h, tint)
        box(m, x + a * (w - t) / 2, y, z, t, d - 2 * t, h, tint)


PARTS = dict(unit=(("d_unit_steel", "gear"), ("d_unit_graphite", "gear2")), vent=(("d_vent_steel", "gear"),), tank=(("d_tank_steel", "gear"), ("d_tank_graphite", "gear2")), mast=(("d_mast_steel", "gear"),),
             house=(("d_house_stone", "kerb"), ("d_house_graphite", "gear2")), cooler=(("d_cooler_steel", "gear"), ("d_cooler_graphite", "gear2")), skylight=(("d_skylight_steel", "gear"), ("d_skylight_glass", "glass")))
SHARED = {}


def part(name, m, x, y, z, turn=0., size=1.):
    if (name, m) not in SHARED:
        me = MESH[name][0].copy()
        me.materials.clear()
        me.materials.append(M[m] if isinstance(m, str) else m)
        SHARED[name, m] = me
    o = D.objects.new(name, SHARED[name, m])
    S.collection.objects.link(o)
    o.location, o.rotation_euler.z, o.scale = (x, y, z), turn, (size,) * 3
    return o


def gear(x, y, z, w, d, tall):
    """Machines, pipes and ducts of a flat roof."""
    if min(w, d) < 1.4:
        return
    spots = [(i, j) for i in (-.28, 0, .28) for j in (-.28, .02, .30)]
    rand.shuffle(spots)
    names = ["house", "unit", "unit", "vent", "skylight", "vent", "cooler" if tall else "skylight", "tank" if tall else "vent"]
    done = []
    for name, (i, j) in zip(names, spots[:5 + int(tall)]):
        px, py = x + i * w + rand.uniform(-.1, .1), y + j * d + rand.uniform(-.1, .1)
        size = .62 if name != "vent" else .5
        for n, m in PARTS[name]:
            part(n, m, px, py, z, rand.integers(0, 4) * math.pi / 2, size)
        done.append((px, py))
    for (a, b), (c, e) in zip(done, done[1:]):                 # ducts from one machine to the next, square to the walls
        box("gear", (a + c) / 2, b, z + .05, abs(c - a) + .07, .07, .055, (1, 1, 1))
        box("gear", c, (b + e) / 2, z + .05, .07, abs(e - b), .055, (1, 1, 1))
    for i in range(3):                                         # pipes along the parapet
        box("gear2", x, y + d / 2 - .22 - i * .035, z + .03, w * .8, .014, .014, (1, 1, 1))
    if rand.random() < .6:
        LAMPS.append(((done[0][0] + .1, done[0][1] - .42, z + .34), .5, (1, .72, .42), .02))


TINT = dict(brick=((.30, .125, .082), (.225, .105, .078), (.34, .19, .125), (.20, .13, .11)), stone=((.44, .39, .32), (.36, .33, .29), (.50, .46, .40), (.29, .27, .25)),
            concrete=((.34, .335, .32), (.27, .265, .26), (.42, .40, .37)), panel=((.055, .060, .068), (.10, .105, .11), (.040, .048, .060)))
GROUND, FL = .62, .46


def shops(x, y, z, w, d, tint, wall_m, sides):
    """Ground floor: stone piers, big panes, a lit shop or lobby behind them, a sign band and here and there an awning."""
    for s in range(4):
        f = Face(s, x, y, w, d)
        n = max(1, round(f.span / .8))
        c = f.span / n
        warm, bright = rand.random() * .55, rand.uniform(1.6, 3.4)
        for i in range(n):
            open_ = s in sides and rand.random() < .82
            g = cell(c, GROUND, (.09, .91, .05, .78), wall_m, .07, [("u", .5)] if rand.random() < .6 else [("u", .34), ("u", .67)], 0, False, .55)
            for m, quads in g.items():
                q = np.array(quads) + (i * c - f.span / 2, z, 0)
                uv = q[..., :2]
                if m == "room":
                    uv = np.array([[(0, 0), (1.6, 0), (1.6, 1), (0, 1)]] * 3 + [[(0, 0)] * 4] + [[(0, 1.05)] * 4], float)
                HEAP.add(m, f(q), uv, np.tile((bright * rand.uniform(.7, 1.15) if open_ else .02, warm, rand.random()) if m == "room" else tint, (len(q), 1)))
            if open_ and rand.random() < .45:
                u0 = i * c - f.span / 2
                put("sign", f, block(u0 + .06, u0 + c - .06, z + .505, z + .575, 0, .03), (1, 1, 1))
            if open_ and rand.random() < .3 and f.span < 6:
                u0, a = i * c - f.span / 2, rand.integers(0, 3)
                put("concrete", f, [[(u0 + .05, z + .38, .26), (u0 + c - .05, z + .38, .26), (u0 + c - .05, z + .50, 0), (u0 + .05, z + .50, 0)],
                                    [(u0 + .05, z + .345, .26), (u0 + c - .05, z + .345, .26), (u0 + c - .05, z + .38, .26), (u0 + .05, z + .38, .26)]], ((.20, .03, .025), (.02, .07, .05), (.03, .035, .05))[a])
        put(wall_m, f, block(-f.span / 2 - .03, f.span / 2 + .03, z + GROUND - .03, z + GROUND + .02, 0, .045), tint)


def volume(kind, x, y, z, w, d, floors, tint, busy, sides=(0, 1, 2, 3)):
    fl = FL
    for s in sides:
        f = Face(s, x, y, w, d)
        windows(f, kind, z, floors, fl, tint, busy)
        n = max(1, round(f.span / STYLE[kind]["bay"]))
        if kind == "panel":                                    # slim fins outside the glass
            for i in range(n + 1):
                u = -f.span / 2 + i * f.span / n
                put("frame", f, block(u - .008, u + .008, z, z + floors * fl, 0, .045), (1, 1, 1))
        elif kind == "stone":
            for i in range(0, n + 1, 2):                       # flat piers through all floors
                u = min(f.span / 2 - .045, max(-f.span / 2 + .045, -f.span / 2 + i * f.span / n))
                put(kind, f, block(u - .045, u + .045, z, z + floors * fl, 0, .035), tint)
        elif kind == "concrete":
            for j in range(floors):
                put(kind, f, block(-f.span / 2 - .05, f.span / 2 + .05, z + j * fl + .02, z + j * fl + .15, 0, .05), tint)
        else:
            for j in range(2, floors, 4):
                put(kind, f, block(-f.span / 2 - .012, f.span / 2 + .012, z + j * fl - .02, z + j * fl + .02, 0, .018), tuple(1.35 * c for c in tint))
    return z + floors * fl


def cap(kind, x, y, z, w, d, tint, tall, top):
    """Cornice, parapet with its coping, roof sheet."""
    out = {"stone": .10, "brick": .07, "concrete": .05, "panel": .02}[kind]
    if kind in ("stone", "brick"):
        for k, h in ((.45, .035), (.75, .035), (1, .03)):
            ring(kind, x, y, z, w + 2 * out * k, d + 2 * out * k, out * k + .12, h, tint)
            z += h
    ring(kind, x, y, z, w + .02, d + .02, .08, .17, tint)
    ring("gear2", x, y, z + .17, w + .06, d + .06, .12, .014, (1, 1, 1))
    q = np.array([[(x - w / 2, y - d / 2, z + .02), (x + w / 2, y - d / 2, z + .02), (x + w / 2, y + d / 2, z + .02), (x - w / 2, y + d / 2, z + .02)]])
    HEAP.add("roof", q, q[..., :2], np.ones((1, 3)))
    if top:
        gear(x, y, z + .02, w - .3, d - .3, tall)
    return z + .02


def building(x, y, w, d, h, k, s):
    kind = "panel" if k < .34 else "stone" if k < .62 else "concrete" if k < .8 else "brick"
    if kind == "brick" and h > 6:
        kind = "stone"
    tint = TINT[kind][int(s * 977) % len(TINT[kind])]
    base = "stone" if kind == "panel" else kind
    btint = TINT["stone"][3] if kind == "panel" else tint
    floors = max(1, int((h * 1.12 - GROUND) / FL))
    z = .035
    shops(x, y, z, w, d, btint, base, (0, 1, 2))
    z += GROUND + .02
    busy = rand.uniform(.10, .27) if floors > 5 else rand.uniform(.2, .36)
    if floors < 6:
        z = volume(kind, x, y, z, w, d, floors, tint, busy)
        cap(kind, x, y, z, w, d, tint, False, True)
        return
    low = 2 if kind == "panel" else int(floors * .6)
    z = volume(base, x, y, z, w, d, low, btint, busy)
    z = cap(base, x, y, z, w, d, btint, True, False)
    a, ox = .8 if kind == "panel" else .76, 0
    if kind == "concrete":
        a, ox = .62, w * .16 * (1 if s < .5 else -1)
    z = volume(kind, x + ox, y, z, w * a, d * a, floors - low, tint, busy)
    cap(kind, x + ox, y, z, w * a, d * a, tint, True, True)
    if floors > 12:
        for n, m in PARTS["mast"]:
            part(n, m, x + ox, y + .2, z + .2, 0, 1)


LOTS = Y.city()
for lot in LOTS:
    if lot[1] > -46:                                           # behind the camera nothing is seen
        building(*lot)
print(f"BUILDINGS {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------- streets
def asphalt(name="asphalt", rgb=(.052, .052, .054), rough=.50, puddles=(.44, .60)):
    m, N, L, P = mat(name)
    pos = node(N, "NewGeometry").outputs["Position"]
    grain, big, tar = noise(N, L, pos, 70, 4, .7), noise(N, L, pos, .8, 6), noise(N, L, pos, 3.4, 7, .6)
    wet = math_(N, L, "MULTIPLY", ramp(N, L, noise(N, L, pos, .42, 6, .6), *puddles), ramp(N, L, tar, .3, .6, .55, 1))
    far = node(N, "SeparateXYZ")                               # seen flat, far puddles would look like a lake
    L.new(pos, far.inputs[0])
    wet = math_(N, L, "MULTIPLY", wet, ramp(N, L, far.outputs[1], -4, 12, 1, .12))
    v = math_(N, L, "MULTIPLY", ramp(N, L, grain, .25, .75, .70, 1.25), ramp(N, L, big, .3, .7, .75, 1.2))
    v = math_(N, L, "MULTIPLY", v, ramp(N, L, wet, 0, 1, 1, .48))
    s = node(N, "VectorMath", operation="SCALE")
    s.inputs[0].default_value = rgb
    L.new(v, s.inputs["Scale"]), L.new(s.outputs[0], P.inputs["Base Color"])
    L.new(ramp(N, L, wet, 0, 1, rough, .055), P.inputs["Roughness"])
    b = node(N, "Bump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .45, .004
    L.new(math_(N, L, "MULTIPLY", grain, ramp(N, L, wet, 0, 1, 1, .06)), b.inputs["Height"]), L.new(b.outputs[0], P.inputs["Normal"])
    return haze(m, P.outputs[0])


def paving():
    m, N, L, P = mat("paving")
    pos = node(N, "NewGeometry").outputs["Position"]
    b = node(N, "TexBrick", offset=0)
    L.new(pos, b.inputs["Vector"])
    for k, v in (("Scale", 1), ("Brick Width", .16), ("Row Height", .16), ("Mortar Size", .003), ("Mortar Smooth", .2)):
        b.inputs[k].default_value = v
    b.inputs["Color1"].default_value, b.inputs["Color2"].default_value, b.inputs["Mortar"].default_value = (.145, .14, .13, 1), (.115, .112, .106, 1), (.045, .044, .042, 1)
    v = ramp(N, L, noise(N, L, pos, 2.6, 8, .65), .3, .7, .55, 1.25)
    c = node(N, "CombineColor")
    for i in range(3):
        L.new(v, c.inputs[i])
    L.new(times(N, L, b.outputs[0], c.outputs[0]), P.inputs["Base Color"])
    L.new(ramp(N, L, noise(N, L, pos, 1.1, 5), .42, .62, .62, .16), P.inputs["Roughness"])
    q = node(N, "Bump")
    q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = .4, .004
    L.new(b.outputs[1], q.inputs["Height"]), L.new(q.outputs[0], P.inputs["Normal"])
    q.invert = True
    return haze(m, P.outputs[0])


M.update(asphalt=asphalt(), paving=paving(), paint=plain("road paint", (.50, .49, .46), .55, 0, 22, .55, 0), yellow=plain("yellow paint", (.46, .27, .045), .55, 0, 22, .5, 0),
         site=asphalt("site", (.135, .118, .098), .85, (.53, .60)), rubber=plain("iron", (.02, .02, .021), .45, .6, 20, .2, 0))
flat = lambda m, x0, x1, y0, y1, z: HEAP.add(m, np.array([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]], float), np.array([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], float), np.ones((1, 3)))
flat("asphalt", -90, 90, -90, 90, 0)
PASSAGE = []
AVE, HALF = 2.72, .78                                          # half widths of the avenue and of a street
PLOT = (8, 24, -22, -6)


def slab(x0, x1, y0, y1):
    """A pavement: granite kerb round slabs, .03 above the road."""
    for a, b, c, d in ((x0, x1, y0, y0 + .035), (x0, x1, y1 - .035, y1), (x0, x0 + .035, y0 + .035, y1 - .035), (x1 - .035, x1, y0 + .035, y1 - .035)):
        box("kerb", (a + b) / 2, (c + d) / 2, 0, b - a, d - c, .034, (1, 1, 1))
    flat("paving", x0 + .035, x1 - .035, y0 + .035, y1 - .035, .032)


for x, turn in ((-3.05, 0), (3.05, math.pi)):                  # the passage under the civic hall
    for y in np.arange(5.6, 44, 3.2):
        PASSAGE.append((x, y, turn))
CELLS = []
for i in range(-8, 8):
    for j in range(-8, 8):
        cx, cy = i * 8 + 4, -(j * 8 + 2)
        if math.hypot(cx, cy) > 66 or cy < -52 or abs(cx) < 20 and 4 < cy < 32:
            continue
        x0, x1 = cx - 4 + HALF, cx + 4 - HALF
        if i == 0:
            x0 = AVE
        elif i == -1:
            x1 = -AVE
        y0, y1 = cy - 4 + HALF, cy + 4 - HALF
        if abs(cx - 16) < 8 and abs(cy + 14) < 8:
            continue
        slab(x0, x1, y0, y1)
        CELLS.append((x0, x1, y0, y1))
slab(PLOT[0] + HALF, PLOT[1] - HALF, PLOT[2] + HALF, PLOT[3] - HALF)
flat("site", PLOT[0] + 1.35, PLOT[1] - 1.35, PLOT[2] + 1.35, PLOT[3] - 1.35, .036)
for a, b in ((-19.5, -AVE), (AVE, 19.5)):
    slab(a, b, 4.8, 31.5)

# paint: lanes, stop lines, crossings
for x in (-1.82, -.91, .91, 1.82):
    for y in np.arange(-52, 40, .62):
        if abs((y - 2 + 4) % 8 - 4) > 1.25:
            flat("paint", x - .011, x + .011, y, y + .3, .003)
for x in (-.035, .035):
    for j in range(-7, 1):
        flat("yellow", x - .011, x + .011, j * 8 + 2 + 1.25, j * 8 + 10 - 1.25, .003)
for j in range(-7, 1):
    y = j * 8 + 2
    if y > 4:
        continue
    for a in (-1, 1):
        for x in np.arange(-AVE + .12, AVE - .1, .17):        # across the avenue
            flat("paint", x, x + .085, y + a * 1.0 - .13, y + a * 1.0 + .13, .003)
        for i in range(-7, 8):                                 # across the streets
            for yy in np.arange(y - HALF + .08, y + HALF - .1, .17):
                e = AVE + .16 if i == 0 else HALF + .16
                if not (PLOT[0] + 1 < i * 8 + a * e < PLOT[1] - 1 and PLOT[2] + 1 < y < PLOT[3] - 1):
                    flat("paint", i * 8 + a * e - .13, i * 8 + a * e + .13, yy, yy + .085, .003)
for i in range(-7, 8):
    if i:
        for y in np.arange(-52, 60, .6):
            if abs((y - 2 + 4) % 8 - 4) > 1.3 and not (i == 2 and -21 < y < -7) and not (abs(i) < 3 and 4 < y < 32):
                flat("yellow", i * 8 - .009, i * 8 + .009, y, y + .28, .003)
for _ in range(70):                                            # covers in the road
    x, y = rand.uniform(-24, 26), rand.uniform(-40, 3)
    if abs(x) < 2.4 or abs((x + 4) % 8 - 4) < .6:
        o = part("d_planter_stone", "rubber", x, y, .0015, 0, .2)
        o.scale.z = .012

# ---------------------------------------------------------------- lamps, trees, cars, people
LAMP = glow("lamp head", (1, .66, .34), 42)
HEADS, TAILS = glow("head light", (1, .90, .76), 60), glow("tail light", (1, .018, .008), 14)
WARM = (1, .58, .27)


def street_lamp(x, y, turn, size=1.):
    part("d_lamp_graphite", "lampmetal", x, y, .03, turn, size)
    part("d_lamp_light", LAMP, x, y, .03, turn, size)
    LAMPS.append(((x + math.cos(turn) * .25 * size, y + math.sin(turn) * .25 * size, .03 + 1.13 * size), 1, WARM, .035, "street"))


LEAF, L2 = None, None
m, N, L, P = mat("leaf")
P.inputs["Roughness"].default_value = .5
oi = node(N, "ObjectInfo").outputs["Random"]
c = node(N, "Mix", data_type="RGBA")
c.inputs[6].default_value, c.inputs[7].default_value = (.030, .062, .018, 1), (.085, .080, .022, 1)
L.new(oi, c.inputs[0]), L.new(c.outputs[2], P.inputs["Base Color"])
tr, x_ = node(N, "BsdfTranslucent"), node(N, "MixShader")
L.new(c.outputs[2], tr.inputs[0])
x_.inputs[0].default_value = .35
L.new(P.outputs[0], x_.inputs[1]), L.new(tr.outputs[0], x_.inputs[2])
LEAF = haze(m, x_.outputs[0])
BARK = plain("bark", (.045, .034, .026), .9, 0, 20, .3)


def tree(x, y, size):
    a = rand.uniform(0, 6.28)
    part("d_tree_trunk", BARK, x, y, .03, a, size)
    part("d_tree_leaves", LEAF, x, y, .03, a, size)
    part("d_tree_leaves", LEAF, x + .03, y - .02, .03 - .05 * size, a + 2.1, size * 1.04)      # a fuller crown


for x0, x1, y0, y1 in CELLS:
    if y1 < -44 or y0 > 40:
        continue
    ave = x0 == AVE or x1 == -AVE
    e = x0 + .14 if x0 == AVE else x1 - .14
    if ave:
        for y in np.linspace(y0 + .5, y1 - .5, 3):
            street_lamp(e, y, math.pi if x0 == AVE else 0, 1.15)
        for y in np.linspace(y0 + 1.4, y1 - 1.4, 3):
            tree(e + (.08 if x0 == AVE else -.08), y, rand.uniform(.75, 1.05))
    else:
        for y in (y0 + .8, y1 - .8):
            street_lamp(x0 + .1, y, math.pi)
            street_lamp(x1 - .1, (y0 + y1) / 2, 0)
        for y in np.linspace(y0 + 1.7, y1 - 1.7, 2):
            tree(x0 + .2, y, rand.uniform(.55, .85))
            tree(x1 - .2, y + .5, rand.uniform(.55, .85))
    for x in np.linspace(x0 + 1, x1 - 1, 2):
        street_lamp(x, y0 + .1, -math.pi / 2)
for q in PASSAGE:
    street_lamp(*q, 1.1)
for x in np.linspace(PLOT[0] + 2.2, PLOT[1] - 2.2, 5):
    street_lamp(x, PLOT[2] + HALF + .1, -math.pi / 2)
    tree(x + 1.2, PLOT[3] - HALF - .22, rand.uniform(.6, .9))
for y in np.linspace(PLOT[2] + 2.2, PLOT[3] - 2.2, 4):
    street_lamp(PLOT[0] + HALF + .1, y, math.pi)
    tree(PLOT[1] - HALF - .22, y, rand.uniform(.6, .9))

PAINTS = [plain(f"car {i}", rgb, .22, metal, 3, .05, 0, 1.) for i, (rgb, metal) in enumerate((((.012, .013, .015), .3), ((.42, .43, .44), .1), ((.17, .18, .19), .7), ((.30, .31, .32), .6), ((.06, .062, .066), .6), ((.03, .045, .08), .5), ((.13, .012, .012), .2)))]
CARGLASS = plain("car glass", (.006, .007, .008), .06, 0, 3, 0, 0)
DARK = plain("car dark", (.012, .012, .013), .6, 0, 9, .2, 0)


def car(x, y, turn, lights):
    p = PAINTS[int(rand.random() ** 1.5 * len(PAINTS))]
    for n, m in (("d_car_dark", DARK), ("d_car_paint", p), ("d_car_glass", CARGLASS), ("d_car_front", HEADS if lights else DARK), ("d_car_rear", TAILS if lights else DARK)):
        part(n, m, x, y, .003, turn, .86)
    if lights:
        fx, fy = -math.sin(turn), math.cos(turn)
        LAMPS.append(((x + fx * .42, y + fy * .42, .12), .55, (1, .88, .72), .02, "car", turn))


busy_at = []
gold_free = lambda x, y: not (abs(x) < .5 or (abs(y + 14) < .55 and -1 < x < 8))
for lane, way in ((-2.27, -1), (-1.36, -1), (1.36, 1), (2.27, 1)):
    y = -50 + rand.uniform(0, 3)
    while y < 2:
        if gold_free(lane, y) and abs((y - 2 + 4) % 8 - 4) > .7:
            car(lane + rand.uniform(-.03, .03), y, 0 if way > 0 else math.pi, True)
        y += rand.uniform(1.5, 5.5)
for i in range(-5, 6):
    if not i:
        continue
    for way in (-1, 1):
        y = -48 + rand.uniform(0, 4)
        while y < 34:
            inside = PLOT[0] < i * 8 < PLOT[1] and PLOT[2] + 1 < y < PLOT[3] - 1
            if not inside and not (abs(i) < 3 and 3.5 < y < 32) and abs((y - 2 + 4) % 8 - 4) > 1:
                if rand.random() < .3:
                    car(i * 8 + way * .22, y, 0 if way > 0 else math.pi, True)
                car(i * 8 + way * .60, y + .5, 0 if way > 0 else math.pi, False)              # at the kerb
            y += rand.uniform(.95, 3.2)
for j in range(-6, 1):
    for way in (-1, 1):
        x = -40 + rand.uniform(0, 4)
        while x < 40:
            y = j * 8 + 2
            if abs(x) > 3.6 and abs((x + 4) % 8 - 4) > 1.1 and gold_free(x, y) and not (PLOT[0] + .5 < x < PLOT[1] - .5 and PLOT[2] + 1 < y < PLOT[3] - 1) and y < 4:
                car(x, y - way * .24, -math.pi / 2 * way, rand.random() < .6)
            x += rand.uniform(1.6, 6)

COATS = [plain(f"coat {i}", c, .85, 0, 30, .2, 0) for i, c in enumerate(((.02, .021, .025), (.09, .07, .05), (.05, .055, .07), (.16, .15, .14)))]
for x0, x1, y0, y1 in CELLS:
    if -44 < y0 < 0 and abs(x0) < 20:
        for _ in range(7):
            side = rand.integers(0, 4)
            a = rand.random()
            px, py = (x0 + (x1 - x0) * a, y0 + rand.uniform(.2, .5)) if side < 2 else (x0 + rand.uniform(.2, .45), y0 + (y1 - y0) * a) if side == 2 else (x1 - rand.uniform(.2, .45), y0 + (y1 - y0) * a)
            part("k_person", COATS[rand.integers(0, 4)], px, py, .032, rand.uniform(0, 6.28), .135 * rand.uniform(.92, 1.06))

# ---------------------------------------------------------------- the civic hall, floodlit
HALL = plain("limestone", (.46, .41, .335), .74, 0, 2.4, .28, .35)
for n, m in (("hall_silver", HALL), ("hall_graphite", "gear2")):
    part(n, m, 0, 0, 0)
for a in (-1, 1):
    f = lambda s, w=9.2, d=11.6, x=a * 8.6: Face(s, x, 17, w, d)
    for s in (0, 1, 2):
        windows(f(s), "stone", 1.5, 11, .62, (.40, .36, .30), .5)
for s in (0, 1, 2):
    windows(Face(s, 0, 17, 12.8, 6.8), "stone", 9.13, 5, .62, (.40, .36, .30), .5)
for x in (*np.linspace(-15.6, -4.8, 8), *np.linspace(4.8, 15.6, 8)):
    LAMPS.append(((x, 5.1, .35), 1, (1, .70, .42), .12, "flood"))
for x in np.linspace(-11, 11, 7):
    LAMPS.append(((x, 7.6, 9.2), 1, (1, .74, .48), .2, "attic"))

for i in range(9):
    box("kerb", 10.4 + i * .62, -20.35, .036, .52, .10, .15, (1, 1, 1))
for i, (x, y) in enumerate(((21.6, -18.4), (21.6, -17.7), (20.9, -18.5), (21.7, -9.3), (21.0, -9.2))):
    for k in range(2 + i % 3):
        box("kerb" if i % 2 else "gear2", x, y, .04 + k * .10, .5, .34, .085, (1, 1, 1))

# ---------------------------------------------------------------- the MindPROS sign and the gold line
white, blue = plain("sign white", (.78, .78, .77), .32, 0, 4, .05, 0, .6), None
m, N, L, P = mat("sign blue")
P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value = (.004, .14, .42, 1), .22
P.inputs["Emission Color"].default_value, P.inputs["Emission Strength"].default_value = (.004, .13, .55, 1), .38
blue = m
for n, m in (("logo_white", white), ("logo_blue", blue), ("logo_silver", white), ("logo_glow", glow("sign edge", (.10, .48, 1), .28))):
    me = LOGO[n][0]
    me.materials.clear()
    me.materials.append(m)
    o = D.objects.new(n, me)
    S.collection.objects.link(o)
    o.location, o.rotation_euler.x = (16, -13.6, 1.98), math.radians(66)       # stands on a steel frame, leaning back
    o.scale = (.84,) * 3
for x in np.linspace(11.4, 20.6, 7):                           # posts, struts and rails of the frame
    box("gear2", x, -13.45, .036, .07, .07, 3.2, (1, 1, 1))
    c = D.curves.new("strut", "CURVE")
    c.dimensions, c.bevel_depth = "3D", .028
    q = c.splines.new("POLY")
    q.points.add(1)
    q.points[0].co, q.points[1].co = (x, -13.4, 2.7, 1), (x, -11.6, .05, 1)
    c.materials.append(M["gear2"])
    S.collection.objects.link(D.objects.new("strut", c))
for z in (.35, 1.3, 2.2):
    box("gear2", 16, -13.42, z, 9.6, .05, .05, (1, 1, 1))
for x, y in ((11.2, -16.6), (14.4, -16.8), (17.6, -16.8), (20.8, -16.6)):
    LAMPS.append(((x, y, .5), 1, (1, .88, .74), .1, "sign"))
gold = glow("gold", (1, .47, .115), 11)
for k in ("thread_1",):
    pts = [Vector((p[0], -p[2], .055)) for p in F["STORY"]["paths"][k]]
    c = D.curves.new("gold line", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .016, 3
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        q.co = (*p, 1)
    c.materials.append(gold)
    S.collection.objects.link(D.objects.new("gold line", c))
x0, x1, y0, y1 = PLOT[0] + 1.3, PLOT[1] - 1.3, PLOT[2] + 1.3, PLOT[3] - 1.3
for x, y, w, d in (((x0 + x1) / 2, y0, x1 - x0, .03), ((x0 + x1) / 2, y1, x1 - x0, .03), (x0, (y0 + y1) / 2, .03, y1 - y0), (x1, (y0 + y1) / 2, .03, y1 - y0)):
    M.setdefault("goldedge", glow("gold edge", (1, .47, .115), 4.5))
    box("goldedge", x, y, .036, w, d, .02, (1, 1, 1))
HEAP.build()

# ---------------------------------------------------------------- light
KINDS = {}


def light(kind, watts, colour, size, spot=None, blend=.6):
    key = (kind, watts, colour, size)
    if key not in KINDS:
        d = D.lights.new(kind, "SPOT" if spot else "POINT")
        d.energy, d.color, d.shadow_soft_size = watts, colour, size
        if spot:
            d.spot_size, d.spot_blend = math.radians(spot), blend
        KINDS[key] = d
    return KINDS[key]


eye = Vector(CAM)
for p, k, colour, size, *kind in LAMPS:
    kind = kind or ["small"]
    if (Vector(p) - eye).length > (75 if kind[0] in ("street", "flood", "attic") else 45):
        continue
    if kind[0] == "street":
        o = D.objects.new("lamp", light("street", num("lamps", 420), colour, size, 150, .8))
    elif kind[0] == "car":
        o = D.objects.new("beam", light("car", 60 * k, colour, size, 62, .9))
        o.rotation_euler = (math.radians(84), 0, kind[1])
    elif kind[0] == "flood":
        o = D.objects.new("flood", light("flood", 900, colour, size, 78, .9))
        o.rotation_euler = (math.radians(152), 0, 0)
    elif kind[0] == "attic":
        o = D.objects.new("attic", light("attic", 600, colour, size, 110, .9))
        o.rotation_euler = (math.radians(140), 0, 0)
    elif kind[0] == "sign":
        o = D.objects.new("sign light", light("sign", num("signw", 520), colour, size, 70, .9))
        o.rotation_euler = (Vector((p[0], -13.6, 1.6)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    else:
        o = D.objects.new("small", light("small", 30 * k, colour, size))
    o.location = p
    S.collection.objects.link(o)

w = S.world.node_tree
w.nodes.clear()
sky, bg, out = (w.nodes.new("ShaderNode" + k) for k in ("TexSky", "Background", "OutputWorld"))
sky.sky_type, sky.sun_disc, sky.sun_elevation, sky.sun_rotation = "MULTIPLE_SCATTERING", False, math.radians(num("sun", -3.5)), math.radians(num("sunaz", 40))
sky.ozone_density, sky.aerosol_density = 3., 1.4
bg.inputs[1].default_value = num("sky", 2.05)
hsv = w.nodes.new("ShaderNodeHueSaturation")                   # a city's sky is never pure blue
hsv.inputs["Saturation"].default_value = num("skysat", .78)
w.links.new(sky.outputs[0], hsv.inputs["Color"]), w.links.new(hsv.outputs[0], bg.inputs[0]), w.links.new(bg.outputs[0], out.inputs[0])

# ---------------------------------------------------------------- the camera and the picture
c = S.camera
c.location, c.rotation_euler = CAM, (Vector(LOOK) - eye).to_track_quat("-Z", "Y").to_euler()
c.data.sensor_width, c.data.angle = 36, 2 * math.atan(math.tan(math.radians(FOV) / 2) * W / H)
c.data.clip_start, c.data.clip_end = .1, 900
c.data.dof.use_dof, c.data.dof.focus_distance = True, num("focus", 27)
c.data.dof.aperture_fstop = c.data.lens / 1000 / num("open", .035)

K = F["K"]
K.setup(W, H, SAMPLES)
S.cycles.adaptive_threshold, S.cycles.max_bounces, S.cycles.diffuse_bounces, S.cycles.glossy_bounces = .012, 8, 3, 4
S.cycles.transparent_max_bounces, S.cycles.use_light_tree, S.cycles.sample_clamp_indirect = 16, True, 3
S.cycles.denoiser = "OPENIMAGEDENOISE"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = num("exp", 0)
F["bloom"](.10)
print(f"BUILT {time.time() - t0:.0f} s, {len(S.objects)} objects, {len([o for o in S.objects if o.type == 'LIGHT'])} lights", flush=True)
bpy.ops.render.render()
OUT.parent.mkdir(parents=True, exist_ok=True)
D.images["Render Result"].save_render(str(OUT), scene=S)
print(f"PICTURE {OUT.name} {time.time() - t0:.0f} s in all", flush=True)
