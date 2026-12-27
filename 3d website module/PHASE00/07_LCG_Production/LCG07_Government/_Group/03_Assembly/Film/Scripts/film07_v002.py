"""LCG07 Government, "The World Within", as a rendered film: 88 story seconds, 15 pictures per second (1320).
v002: the fixes of the first scene check (Scene_Checks/*LCG07*, P05-C0*). film07.py made film v001 and stays as it is.
Same world, story times and camera as the live version (story.json, director.js); light and surfaces are real (Cycles).
  blender -b --factory-startup -P film07.py -- wall  OUT in,out W H SAMPLES        the city as the desk monitor shows it (first)
  blender -b --factory-startup -P film07.py -- desk  OUT all|0,1.5,80 W H SAMPLES  the vertical monitor, in and out
  blender -b --factory-startup -P film07.py -- world OUT all|9,20,33|100-200|i:86,101 W H SAMPLES [hdr]     hdr also keeps 16-bit EXR files
Single numbers are story seconds, a-b is a range of pictures. Finished pictures are kept. Versioned files are only read."""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts")
import kit as K  # noqa: E402  (shared film kit)
from kit import clamp, mix, ss  # noqa: E402

G7 = Path(__file__).resolve().parents[2]
APP = Path(r"F:\3Dassetgenerator\mindpros_web\app")
SITE = APP / "src/experiences/LCG07-Government/story"
PUB = APP / "public/cinematic/LCG07/_group"
STORY = json.loads((SITE / "story.json").read_text())
SPOTS = json.loads((SITE / "details.json").read_text())
FPS, TOTAL = 15, 1320
CUT = dict(pixels=5.55, city=6.8, table=29.8, desk=44.3)
HAZE, BG = (.0030, .0091, .0212), (.0009, .0021, .0040)
FOG = .0062
PX, PZ, PLOT = STORY["plot"]
TX, TY, TZ = STORY["tex"]
RAD = math.pi / 180


# ---------------------------------------------------------------- time and camera, as in clock.js and director.js
def track(keys):
    last, dim, tan = len(keys) - 1, len(keys[0]) - 1, []
    for i, k in enumerate(keys):
        if i in (0, last):
            tan.append([0] * dim)
            continue
        a, b, row = keys[i - 1], keys[i + 1], []
        d0, d1 = k[0] - a[0], b[0] - k[0]
        for j in range(1, dim + 1):
            p, q = (k[j] - a[j]) / d0, (b[j] - k[j]) / d1
            m = (p * d1 + q * d0) / (d0 + d1)
            row.append(0 if p * q <= 0 else math.copysign(min(abs(m), 2.6 * min(abs(p), abs(q))), m))
        tan.append(row)

    def at(t):
        t = clamp(t, keys[0][0], keys[last][0])
        i = 0
        while i < last - 1 and t > keys[i + 1][0]:
            i += 1
        a, b = keys[i], keys[i + 1]
        h = b[0] - a[0]
        s = (t - a[0]) / h
        q, c = s * s, s * s * s
        return [(2 * c - 3 * q + 1) * a[j + 1] + (c - 2 * q + s) * h * tan[i][j] + (3 * q - 2 * c) * b[j + 1] + (c - q) * h * tan[i + 1][j] for j in range(dim)]
    return at


warp0 = track(STORY["w0"])
warp = lambda T: warp0(T)[0]
cam_b, cam_c = track(STORY["camB"]), track(STORY["camC"])
T15, H0, UNIT, PITCH = math.tan(15 * RAD), 81 / 16, .7 / 16, STORY["pitch"]
WALL, DESK = STORY["wall"], STORY["desk"]
WP, WL = Vector(WALL["pos"]), Vector(WALL["look"])
FWD = (WL - WP).normalized()
PIXEL_PITCH, PIXEL_DEPTH = .15, 6.3
WEBCAM = dict(aim=(.52, .228, .338), facing=(-.33, .1, .94), distance=.3)


def view_at(T, t):
    """(view, position, target, vertical angle, focus) in the site's axes, for a 16:9 picture."""
    if t < CUT["pixels"]:
        end = 14 * PITCH * UNIT / (2 * T15)
        k = clamp((T - 1.6) / 4)
        q, o = k * k * (1.6 - .6 * k), 1 - ss(1.2, 4, T)
        side = -.27 * ss(0, 1.1, T) * o
        pos = (DESK["pos"][0] * o + side * .5, 0, math.exp(mix(math.log(DESK["pos"][2]), math.log(end), q)))
        look = (DESK["look"][0] * o + side, 0, 0)
        return "desk", pos, look, mix(DESK["fov"], 30, ss(0, 4, T)), math.dist(pos, look)
    if t >= CUT["desk"]:
        far = math.exp(mix(math.log(H0 * UNIT / (2 * T15)), math.log(1.45), ss(CUT["desk"], 47.4, t)))
        go, turn = ss(47.3, 50.3, t), ss(47.1, 49.6, t)
        near = [v + f * WEBCAM["distance"] for v, f in zip(WEBCAM["aim"], WEBCAM["facing"])]
        pos = (near[0] * go, near[1] * go, mix(far, near[2], go))
        look = tuple(v * (turn if i < 2 else go) for i, v in enumerate(WEBCAM["aim"]))
        return "desk", pos, look, mix(30, 26, go), math.dist(pos, look)
    if t < CUT["city"]:
        k = clamp((t - CUT["pixels"]) / (CUT["city"] - CUT["pixels"]))
        q = .35 * k * k * (3 - 2 * k) + .65 * k
        half = math.tan(WALL["fov"] * RAD / 2) * H0 / 16
        pos = WP - FWD * ((PIXEL_DEPTH + 14 * PIXEL_PITCH / (2 * half)) * (1 - q))
        return "pixels", tuple(pos), tuple(pos + FWD * 50), 2 * math.atan(half) / RAD, 50
    x, y, z, a, b, c, f = (cam_b if t < CUT["table"] else cam_c)(t)
    return "world", (x, y, z), (a, b, c), f, math.dist((x, y, z), (a, b, c))


def w3(v):
    return Vector((v[0], -v[2], v[1]))


C3 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
C3I = C3.inverted()


def place(o, pos=(0, 0, 0), rot=(0, 0, 0), size=1.):
    """Site coordinates and turns (radians, x then y then z) to Blender's."""
    s = (size,) * 3 if isinstance(size, (int, float)) else size
    R = Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[2], 4, "Z")
    o.matrix_world = C3 @ Matrix.Translation(pos) @ R @ Matrix.Diagonal((*s, 1)) @ C3I


# ---------------------------------------------------------------- shader arithmetic
class X:
    """A number in a node tree: x * 2 + y builds the Math nodes."""
    N = L = None

    def __init__(self, s):
        self.s = s

    @staticmethod
    def op(kind, *a):
        n = X.N.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate(a):
            if isinstance(v, X):
                X.L.new(v.s, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return X(n.outputs[0])

    __add__ = __radd__ = lambda a, b: X.op("ADD", a, b)
    __mul__ = __rmul__ = lambda a, b: X.op("MULTIPLY", a, b)
    __sub__ = lambda a, b: X.op("SUBTRACT", a, b)
    __rsub__ = lambda a, b: X.op("SUBTRACT", b, a)
    __truediv__ = lambda a, b: X.op("DIVIDE", a, b)
    __neg__ = lambda a: X.op("MULTIPLY", a, -1)


def fn(kind):
    return lambda *a: X.op(kind, *a)


xmin, xmax, xabs, xfloor, xexp, xless, xmore, xfract, xmod = map(fn, ("MINIMUM", "MAXIMUM", "ABSOLUTE", "FLOOR", "EXPONENT", "LESS_THAN", "GREATER_THAN", "FRACT", "FLOORED_MODULO"))
xclamp = lambda v, a=0, b=1: xmin(xmax(v, a), b)


def xss(a, b, v):
    k = xclamp((v - a) / (b - a))
    return k * k * (3 - 2 * k)


def new(kind, **k):
    n = X.N.new("ShaderNode" + kind)
    for a, v in k.items():
        setattr(n, a, v)
    return n


def split(sock, kind="SeparateXYZ"):
    n = new(kind)
    X.L.new(sock, n.inputs[0])
    return [X(o) for o in n.outputs[:3]]


def uniform(name, v=0.):
    n = new("Value", name=name)
    n.outputs[0].default_value = v
    return X(n.outputs[0])


def tint(rgb, k):
    """A colour times a number."""
    n = new("VectorMath", operation="SCALE")
    n.inputs[0].default_value = rgb if not hasattr(rgb, "is_linked") else (0, 0, 0)
    if hasattr(rgb, "is_linked"):
        X.L.new(rgb, n.inputs[0])
    X.L.new(k.s, n.inputs["Scale"])
    return n.outputs[0]


def blend(a, b, k):
    n = new("Mix", data_type="RGBA")
    for i, v in ((6, a), (7, b)):
        if hasattr(v, "is_linked"):
            X.L.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = (*v, 1)
    if isinstance(k, X):
        X.L.new(k.s, n.inputs[0])
    else:
        n.inputs[0].default_value = k
    return n.outputs[2]


MATS, AIR, FOGS = {}, [], []


def bloom(strength=.16):
    g = bpy.data.node_groups.new("Finish", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    r, gl, o = g.nodes.new("CompositorNodeRLayers"), g.nodes.new("CompositorNodeGlare"), g.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", 1.), ("Strength", strength), ("Size", .45)):
        gl.inputs[k].default_value = v
    g.links.new(r.outputs["Image"], gl.inputs["Image"]), g.links.new(gl.outputs["Image"], o.inputs[0])
    S.compositing_node_group, S.render.use_compositing = g, True


def begin(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    X.N, X.L = m.node_tree.nodes, m.node_tree.links
    return m


def seen_air():
    """How much of the air's colour lies in front of a point (only what the camera sees)."""
    d = X(new("CameraData").outputs["View Distance"]) * FOG
    FOGS.append(d.s.node.inputs[1])
    return (1 - xexp(-(d * d))) * X(new("LightPath").outputs["Is Camera Ray"])


def finish(m, shader):
    e, x = new("Emission"), new("MixShader")
    e.inputs[0].default_value = (*HAZE, 1)
    AIR.append(e)
    X.L.new(seen_air().s, x.inputs[0]), X.L.new(shader, x.inputs[1]), X.L.new(e.outputs[0], x.inputs[2])
    out = next(n for n in X.N if n.type == "OUTPUT_MATERIAL")
    X.L.new(x.outputs[0], out.inputs[0])
    return m


def tex(path, data=False):
    t = new("TexImage")
    t.image = bpy.data.images.load(str(path), check_existing=True)
    if data:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def surface(name):
    """The surfaces of materials.jsx as physical materials."""
    if name in MATS:
        return MATS[name]
    m = begin(name)
    P = X.N["Principled BSDF"]
    T = {"trim": ((.24, .215, .19), .8, 0, "stone"), "dark": ((.04, .054, .073), .42, .85, "metal"), "roof": ((.034, .042, .054), .92, 0, "stone"), "shop": ((.008, .014, .023), .07, .3, None),
         "glass": ((.011, .028, .062), .05, .5, None), "graphite": ((.062, .082, .11), .42, .8, "metal"), "silver": ((.45, .5, .57), .34, .9, "metal"), "steel": ((.2, .235, .285), .36, .95, "metal"),
         "slab": ((.011, .017, .026), .5, .1, "stone"), "stone": ((.105, .127, .155), .85, 0, "stone"), "suit": ((.115, .147, .194), .36, .85, "metal"), "sheet": ((.003, .007, .018), .22, .3, None),
         "bark": ((.023, .016, .012), .9, 0, None), "leaf": ((.028, .068, .038), .7, 0, None), "floor": ((.0016, .0026, .0043), .16, .5, None), "back": ((.005, .0075, .012), .4, .8, None), "plot": ((.042, .05, .065), .9, 0, "stone"), "figure": ((.46, .47, .48), .3, .95, "metal"), "team": ((.66, .6, .5), .5, 0, "stone")}
    if name.startswith("facade_"):
        f = PUB / "v003/tex" / name[7:]
        c, o, n = tex(f"{f}_color.webp"), tex(f"{f}_orm.webp", True), tex(f"{f}_normal.webp", True)
        v, nm, mu = new("VertexColor"), new("NormalMap"), new("Mix", data_type="RGBA", blend_type="MULTIPLY")
        mu.inputs[0].default_value = 1
        X.L.new(c.outputs[0], mu.inputs[6]), X.L.new(v.outputs[0], mu.inputs[7]), X.L.new(mu.outputs[2], P.inputs["Base Color"])
        _, r, me = split(o.outputs[0], "SeparateColor")
        X.L.new(xclamp(r * .9, .05, 1).s, P.inputs["Roughness"]), X.L.new(me.s, P.inputs["Metallic"])
        X.L.new(n.outputs[0], nm.inputs["Color"]), X.L.new(nm.outputs[0], P.inputs["Normal"])
    elif name in ("lamp", "rim", "gold"):
        rgb, k = {"lamp": ((1, .86, .66), 14), "rim": ((.16, .55, 1), 1.1), "gold": ((1, .5, .13), 3)}[name]
        P.inputs["Base Color"].default_value = (*(c * .1 for c in rgb), 1)
        P.inputs["Emission Color"].default_value, P.inputs["Emission Strength"].default_value = (*rgb, 1), k
    else:
        rgb, rough, metal, grain = T[name]
        P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value, P.inputs["Metallic"].default_value = (*rgb, 1), rough, metal
        if name == "roof":            # patches still wet after the rain
            z = new("NewGeometry").outputs["Position"]
            n1, n2 = new("TexNoise"), new("TexNoise")
            for q, k in ((n1, .55), (n2, 3.)):
                q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = k, 5
                X.L.new(z, q.inputs["Vector"])
            wet = xss(.5, .62, X(n1.outputs["Fac"]))
            X.L.new(tint((.05, .058, .07), (1 - .5 * wet) * (.55 + .9 * X(n2.outputs["Fac"]))), P.inputs["Base Color"])
        if name == "trim":
            v, mu = new("VertexColor"), new("Mix", data_type="RGBA", blend_type="MULTIPLY")
            mu.inputs[0].default_value, mu.inputs[7].default_value = 1, (*rgb, 1)
            X.L.new(v.outputs[0], mu.inputs[6]), X.L.new(mu.outputs[2], P.inputs["Base Color"])
        if grain:
            r, n, nm = tex(PUB / f"v002/tex/{grain}_rough.webp", True), tex(PUB / f"v002/tex/{grain}_normal.webp", True), new("NormalMap")
            nm.inputs["Strength"].default_value = .8 if grain == "stone" else .3
            _, g, _ = split(r.outputs[0], "SeparateColor")
            X.L.new((g * rough * 1.15 * (1 - .72 * wet) if name == "roof" else g * rough * 1.15).s, P.inputs["Roughness"]), X.L.new(n.outputs[0], nm.inputs["Color"]), X.L.new(nm.outputs[0], P.inputs["Normal"])
    MATS[name] = finish(m, P.outputs[0])
    return m


def shine(name, gain=1., gold=0., flow=1., flat=0., room=False, tube=False):
    """Light lines and lit offices (SignalMaterial). The numbers are set for every picture: set_light."""
    m = begin("light " + name)
    X.N.clear()
    u, v, _ = split(new("UVMap", uv_map="UVMap").outputs[0])
    long, _, _ = split(new("UVMap", uv_map="UVMap.001").outputs[0])
    bright, delay, seed = split(new("VertexColor").outputs[0], "SeparateColor")
    U = {k: uniform(k, d) for k, d in dict(reveal=9, head=2, gain=gain, gold=gold, wave=0, time=0).items()}
    front = xless(u, xss(delay, delay + .4, U["reveal"]) + .0001) * xless(u, U["head"] + .00001)
    across = v * 2 - 1
    edge = 1 if flat else xexp(-(across * across * 4))
    if tube:
        face = X(new("LayerWeight").outputs["Facing"])
        core = xexp(-(face * face * 9))
        edge = .62 + .55 * core          # seen along its length it must not turn dull
    way = xmore(seed, .5) * 2 - 1
    pulse = xss(.9, 1., xfract(u * long * .055 - U["time"] * .1 * way + seed * 7)) * flow
    tail = .22 + 1.5 * xexp(-((U["head"] - u) * long / 7))
    whole = xmore(U["head"], 1.5)
    trail = whole + (1 - whole) * tail
    x, y, _ = split(new("NewGeometry").outputs["Position"])
    dx, dz = x - PX, y + PZ
    d = X.op("SQRT", dx * dx + dz * dz)
    on = xmore(U["wave"], .01)
    wave = (1 - xss(U["wave"] - 14, U["wave"], d)) * on
    ring = xexp(-((d - U["wave"]) * (d - U["wave"]) * .02)) * on
    colour = mix_rgb = (.56, .79, 1.) if flat else (.2, .62, 1.)
    if room:
        g = new("NewGeometry")
        up, cross, dot = new("CombineXYZ"), new("VectorMath", operation="CROSS_PRODUCT"), new("VectorMath", operation="DOT_PRODUCT")
        up.inputs[2].default_value = 1
        X.L.new(up.outputs[0], cross.inputs[0]), X.L.new(g.outputs["True Normal"], cross.inputs[1])
        X.L.new(cross.outputs[0], dot.inputs[0]), X.L.new(g.outputs["Incoming"], dot.inputs[1])
        side = X(dot.outputs["Value"])
        dn = new("VectorMath", operation="DOT_PRODUCT")
        X.L.new(g.outputs["Incoming"], dn.inputs[0]), X.L.new(g.outputs["True Normal"], dn.inputs[1])
        face = xmax(xabs(X(dn.outputs["Value"])), .25)
        _, _, rise = split(g.outputs["Incoming"])
        sx, sy = xclamp(-side / face, -1.2, 1.2) * .08, xclamp(rise / face, -1.2, 1.2) * .08
        ax = xclamp(.5 + (u - .5) * .8 + sx, .01, .99)
        ay = xclamp(.5 + ((1 - v) - .5) * .8 + sy, .01, .99)
        n = xfloor(xfract(seed * 7.31) * 16)
        at = new("CombineXYZ")
        X.L.new(((xmod(n, 4) + ax) / 4).s, at.inputs[0]), X.L.new((1 - (xfloor(n / 4) + ay) / 4).s, at.inputs[1])
        pic = tex(PUB / "v003/tex/rooms.webp", True)
        X.L.new(at.outputs[0], pic.inputs[0])
        warm = new("Mix", data_type="RGBA", blend_type="MULTIPLY")
        warm.inputs[0].default_value = 1
        X.L.new(pic.outputs[0], warm.inputs[6]), X.L.new(blend((1.18, .82, .52), (.88, 1., 1.14), delay), warm.inputs[7])
        colour = tint(warm.outputs[2], 2 * (1 - long * xless(xabs(u - .5), .025)))
        goldc = new("Mix", data_type="RGBA", blend_type="MULTIPLY")
        goldc.inputs[0].default_value, goldc.inputs[7].default_value = 1, (1.35, .95, .55, 1)
        X.L.new(colour, goldc.inputs[6])
        colour = blend(colour, goldc.outputs[2], xmax(U["gold"], wave * .45))
    else:
        colour = blend(mix_rgb, blend((1, .42, .08), (1, .58, .18), core) if tube else (1, .5, .13), xmax(U["gold"], wave * .9))
    k = bright * U["gain"] * trail * (.45 + 1.7 * pulse + .5 * wave + .8 * ring) * front * edge * (1 - seen_air())
    e, a, s, o = new("Emission"), new("BsdfTransparent"), new("AddShader"), new("OutputMaterial")
    X.L.new(colour, e.inputs[0]), X.L.new(k.s, e.inputs[1])
    X.L.new(e.outputs[0], s.inputs[0]), X.L.new(a.outputs[0], s.inputs[1]), X.L.new(s.outputs[0], o.inputs[0])
    return m


def set_light(o, **k):
    N = o.data.materials[0].node_tree.nodes
    for a, v in k.items():
        N[a].outputs[0].default_value = v


def lamp_mat(name, rgb=(1, 1, 1), k=1.):
    m = begin(name)
    X.N.clear()
    e, o = new("Emission", name="E"), new("OutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*rgb, 1), k
    X.L.new(e.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- things
S = None
MESH = {}


def link(o):
    S.collection.objects.link(o)
    return o


def load(file, table):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(PUB / file))
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            table[o.name.split(".")[0]] = (o.data, o.matrix_world.copy())
        o.hide_render = True
        S.collection.objects.unlink(o) if o.name in S.collection.objects else None


def part(name, surf=None, pos=(0, 0, 0), rot=(0, 0, 0), size=1., m=None):
    """A copy of a world part; meshes are shared, so a thousand trees cost one."""
    me = MESH[name][0]
    key = (name, surf or (m and m.name))
    if key not in SHARED:
        c = me.copy()
        c.materials.clear()
        c.materials.append(m or surface(surf))
        SHARED[key] = c
    o = link(bpy.data.objects.new(name, SHARED[key]))
    place(o, pos, rot, size)
    return o


SHARED = {}


def light_part(name, **k):
    return part(name, m=shine(name, **k))


def plane(name, w, d, m, pos, rot=(0, 0, 0), uv=(1, 1)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)], [], [(0, 1, 2, 3)])
    layer = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (uv[0], 0), uv, (0, uv[1]))):
        layer.data[i].uv = c
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.matrix_world = C3 @ Matrix.Translation(pos) @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y")
    return o


def point(rgb, pos, size=.4):
    d = bpy.data.lights.new("lamp", "POINT")
    d.color, d.shadow_soft_size, d.energy = rgb, size, 0
    o = link(bpy.data.objects.new("lamp", d))
    o.location = w3(pos)
    return o


SIGN = 1.2       # glow of the MindPROS sign; much more washes out its blue
WATT = 9.        # the live version's lamp strength (candela) in Blender's watts, by eye


def power(o, cd):
    o.data.energy = cd * WATT
    o.hide_render = cd < .05


def show(obs, on):
    for o in obs:
        o.hide_render = not on


def along(path, h):
    x = clamp(h) * (len(path) - 1)
    i = min(len(path) - 2, int(x))
    return [mix(a, b, x - i) for a, b in zip(path[i], path[i + 1])]


def rng(seed):
    """The site's seeded generator (mulberry32): same seed, same layout."""
    M = 0xFFFFFFFF
    s = [seed & M]
    imul = lambda a, b: (a * b) & M

    def r():
        s[0] = (s[0] + 0x6D2B79F5) & M
        a = s[0]
        v = imul(a ^ (a >> 15), 1 | a)
        v = ((v + imul(v ^ (v >> 7), 61 | v)) & M) ^ v
        return ((v ^ (v >> 14)) & M) / 4294967296
    return r


KINDS = dict(unit=[("d_unit_steel", "steel"), ("d_unit_graphite", "graphite")], vent=[("d_vent_steel", "steel")], tank=[("d_tank_steel", "steel"), ("d_tank_graphite", "graphite")], mast=[("d_mast_steel", "steel")],
             house=[("d_house_stone", "stone"), ("d_house_graphite", "graphite")], cooler=[("d_cooler_steel", "steel"), ("d_cooler_graphite", "graphite")], skylight=[("d_skylight_steel", "steel"), ("d_skylight_glass", "glass")],
             entrance=[("d_entrance_steel", "steel"), ("d_entrance_stone", "stone"), ("d_entrance_light", "lamp")], lamp=[("d_lamp_graphite", "graphite"), ("d_lamp_light", "lamp")], planter=[("d_planter_stone", "stone")],
             tree=[("d_tree_trunk", "bark"), ("d_tree_leaves", "leaf")])


# ---------------------------------------------------------------- the world
def ground_mat():
    m = begin("ground")
    P = X.N["Principled BSDF"]
    c, pool, r = tex(PUB / "v002/tex/ground.webp"), tex(PUB / "v002/tex/ground_pool.webp", True), tex(PUB / "v002/tex/ground_rough.webp", True)
    X.L.new(c.outputs[0], P.inputs["Base Color"])
    _, g, _ = split(r.outputs[0], "SeparateColor")
    X.L.new(xclamp(g * .75, .06, 1).s, P.inputs["Roughness"])          # wet after rain
    n = new("TexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 3.2, 6
    X.L.new(new("NewGeometry").outputs["Position"], n.inputs["Vector"])
    b = new("Bump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .12, .02
    X.L.new(n.outputs["Fac"], b.inputs["Height"]), X.L.new(b.outputs[0], P.inputs["Normal"])
    mu = new("Mix", data_type="RGBA", blend_type="MULTIPLY")            # the pools of light under the street lamps
    mu.inputs[0].default_value = 1
    X.L.new(c.outputs[0], mu.inputs[6]), X.L.new(pool.outputs[0], mu.inputs[7])
    warm = new("Mix", data_type="RGBA", blend_type="MULTIPLY")
    warm.inputs[0].default_value, warm.inputs[7].default_value = 1, (1, .86, .68, 1)
    X.L.new(mu.outputs[2], warm.inputs[6]), X.L.new(warm.outputs[2], P.inputs["Emission Color"])
    P.inputs["Emission Strength"].default_value = 2.8
    return finish(m, P.outputs[0])


def water_mat():
    m = begin("water")
    P = X.N["Principled BSDF"]
    P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value, P.inputs["IOR"].default_value = (.0015, .004, .008, 1), .07, 1.33
    n, mp, b, z = new("TexNoise"), new("Mapping", name="FLOW"), new("Bump"), new("NewGeometry")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = .55, 5
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .35, .25
    X.L.new(z.outputs["Position"], mp.inputs[0]), X.L.new(mp.outputs[0], n.inputs["Vector"]), X.L.new(n.outputs["Fac"], b.inputs["Height"]), X.L.new(b.outputs[0], P.inputs["Normal"])
    a, x, f = new("BsdfTransparent"), new("MixShader"), uniform("solid", 1)
    X.L.new(f.s, x.inputs[0]), X.L.new(a.outputs[0], x.inputs[1]), X.L.new(P.outputs[0], x.inputs[2])
    return finish(m, x.outputs[0])


def disc(name, r, m, y, inner=0, n=160):
    ring = [(math.cos(i * 2 * math.pi / n), math.sin(i * 2 * math.pi / n)) for i in range(n)]
    v = [(c * r, s * r, 0) for c, s in ring] + ([(c * inner, s * inner, 0) for c, s in ring] if inner else [])
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] if inner else [tuple(range(n))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        x, z, _ = me.vertices[l.vertex_index].co
        uv.data[l.index].uv = (x / r / 2 + .5, z / r / 2 + .5)
    me.materials.append(m)
    o = link(bpy.data.objects.new(name, me))
    o.location.z = y
    return o


def clean_sky():
    """The drawn sky with the same skyline and colours, but a smooth evening gradient, soft thin cloud and stars above it."""
    import numpy as np
    src = bpy.data.images.load(str(PUB / "v002/tex/sky.webp"), check_existing=True)
    w, h = src.size
    a = np.empty(w * h * 4, np.float32)
    src.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)                                     # row 0 is the bottom; as numbers of the file (sRGB)
    base = round(h * (1 - 384 / 800))                          # just over the highest roof of the skyline
    row = np.percentile(a[base:, :, :3], 25, axis=1)           # below the smears and stars
    y = np.linspace(0, 1, len(row))
    fit = np.stack([np.polyval(np.polyfit(y, row[:, c], 7), y) for c in range(3)], 1)
    fit[:6] = row[:6] * np.linspace(1, 0, 6)[:, None] + fit[:6] * np.linspace(0, 1, 6)[:, None]
    r = np.random.default_rng(7)
    sky = np.repeat(np.clip(fit, 0, 1)[:, None], w, 1)
    cloud = np.zeros((len(row), w))
    for nx, ny, k in ((6, 5, .5), (14, 11, .3), (30, 26, .2)):  # soft, wide and flat; the ends meet
        g = r.random((ny + 1, nx))
        g = np.concatenate([g, g[:, :1]], 1)
        u, v = np.linspace(0, nx, w, endpoint=False), np.linspace(0, ny, len(row), endpoint=False)
        i, j = u.astype(int), v.astype(int)
        fu, fv = u - i, (v - j)[:, None]
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        cloud += k * ((g[j][:, i] * (1 - fu) + g[j][:, i + 1] * fu) * (1 - fv) + (g[j + 1][:, i] * (1 - fu) + g[j + 1][:, i + 1] * fu) * fv)
    sky *= (1 + .22 * (cloud - .5) * np.exp(-y * 2.2)[:, None])[..., None]
    n = 900
    sy, sx = (r.random(n) ** .8 * (len(row) - 60) + 50).astype(int), r.integers(0, w, n)
    sky[sy, sx] += (r.random(n) ** 3 * .45 + .05)[:, None] * np.array([.85, .93, 1])
    a[base:, :, :3] = np.clip(sky, 0, 1)
    c = a[..., :3]
    a[..., :3] = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    im = bpy.data.images.new("sky clean", w, h, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(a.ravel())
    im.update(), im.pack()
    return im


def studio(kind):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(), SHARED.clear(), MESH.clear(), AIR.clear(), FOGS.clear(), K.MATS.clear()
    K.S = S = bpy.context.scene
    w = bpy.data.worlds.new("Air")
    w.use_nodes = True
    S.world = w
    X.N, X.L = w.node_tree.nodes, w.node_tree.links
    X.N.clear()
    o, b = new("OutputWorld"), new("Background", name="LIGHT")
    if kind == "city":
        # Dusk: the drawn sky, as the camera sees it, and stronger as the light of the scene.
        c, mp, e = new("TexCoord"), new("Mapping"), new("TexEnvironment")
        e.image = clean_sky()
        mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
        X.L.new(c.outputs["Generated"], mp.inputs[0]), X.L.new(mp.outputs[0], e.inputs[0]), X.L.new(e.outputs[0], b.inputs[0])
        cam = X(new("LightPath").outputs["Is Camera Ray"])
        X.L.new((cam * uniform("seen", .9) + (1 - cam) * uniform("sheds", 9)).s, b.inputs[1])
    else:
        b.inputs[0].default_value = (.010, .013, .018, 1)
    X.L.new(b.outputs[0], o.inputs[0])
    cam = link(bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")))
    S.camera = cam
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 9


def aim(view, pos, look, fov, focus):
    c = S.camera
    p, q = w3(pos), w3(look)
    c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    c.data.sensor_width = 36
    c.data.angle = 2 * math.atan(math.tan(fov * RAD / 2) * 16 / 9)
    c.data.clip_start, c.data.clip_end = (.002, 30) if view == "desk" else (.02 if view == "pixels" else .3, 900)
    c.data.dof.use_dof = view != "pixels"
    c.data.dof.focus_distance = focus
    # A lens opening in proportion to the distance: the same soft depth at the desk and over the city.
    open_ = focus * (.012 if view == "desk" else .0026)
    c.data.dof.aperture_fstop = max(.02, c.data.lens / 1000 / open_)


def build_city():
    """Everything of the group that stands in the city's space; returns pose(T, t)."""
    studio("city")
    for f in ("v004/world.glb",):
        load(f, MESH)
    logo, boards = {}, {}
    load("v002/logo.glb", logo)
    load("v001/boards.glb", boards)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.color, sun.energy, sun.angle = (.62, .77, 1), 1.5, 6 * RAD
    so = link(bpy.data.objects.new("sun", sun))
    so.rotation_euler = (-w3((-50, 75, 60))).to_track_quat("-Z", "Y").to_euler()

    # The district
    city = [part(n, s) for n, s in SPOTS["city"]] + [part("hall_silver", "silver"), part("hall_graphite", "graphite"), part("hall_rim", "rim")]
    for kind, spots in SPOTS["spots"].items():
        for x, y, z, turn, size in spots:
            city += [part(n, s, (x, y, z), (0, turn, 0), size) for n, s in KINDS[kind]]
    windows, streets = light_part("city_windows", flow=0, flat=1, room=True), light_part("city_streets")
    edge = light_part("plot_edge", gold=1)
    water = disc("water", 420, water_mat(), -.01, 62.7)
    city += [windows, streets, edge, disc("ground", 62.8, ground_mat(), .012), plane("plot", PLOT * 2 - .4, PLOT * 2 - .4, surface("plot"), (PX, .04, PZ), (-math.pi / 2, 0), (4, 4))]
    sign, smats = [], []
    for n, rgb, em in (("logo_white", (.31, .37, .43), (.13, .15, .18)), ("logo_blue", (.003, .114, .342), (.003, .1, .3)), ("logo_silver", (.266, .31, .371), (.1, .12, .15)), ("logo_glow", (0, 0, 0), (.06, .3, .6))):
        m = begin(n)
        P = X.N["Principled BSDF"]
        P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value, P.inputs["Emission Color"].default_value = (*rgb, 1), .35, (*em, 1)
        me = logo[n][0]
        me.materials.clear()
        me.materials.append(finish(m, P.outputs[0]))
        sign.append(link(bpy.data.objects.new(n, me)))
        smats.append(P)
    sign_lamp = point((.27, .6, 1), (PX, 4, PZ), .8)

    # The gold light
    P1, P2, P3 = (STORY["paths"][f"thread_{i}"] for i in (1, 2, 3))
    h1, h2, h3 = lambda t: ss(8.2, 11.2, t), lambda t: ss(12.2, 18.6, t), lambda t: ss(22.6, 27.6, t)
    threads = [light_part(f"thread_{i}", gold=1, flow=0, gain=4.2, tube=True) for i in (1, 2, 3)]
    head = link(bpy.data.objects.new("head", K.cyl_me(240, 480, lamp_mat("gold light", (1, .53, .155), 26), 24, 0)))
    bpy.data.meshes.remove(head.data) if False else None
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.24)
    me = bpy.data.meshes.new("head")
    bm.to_mesh(me), bm.free()
    me.materials.append(bpy.data.materials["gold light"])
    head.data = me
    head_lamp = point((1, .45, .085), (0, 0, 0), .24)

    # C01: the ribbon cable and the monitor's boards
    intro, under = [part("ribbon", "graphite")], plane("under", 1600, 1600, surface("floor"), (0, -.02, -125), (-math.pi / 2, 0))
    for x, turn in ((20.5, 0), (-20.5, math.pi)):
        G = C3 @ Matrix.Translation((x, 0, -89)) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((90, 90, 90, 1)) @ C3I
        for n, (me, W) in boards.items():
            o = link(bpy.data.objects.new(n, me))
            o.matrix_world = G @ W
            intro.append(o)
    intro_lamps = [point((.55, .78, 1), (-9, 12, -84), 2), point((.55, .78, 1), (10, 10, -100), 2)]

    # C02: Texas in machined blocks
    outline, random, blocks = STORY["texas"], rng(77), []

    def inside(x, y):
        hit, j = False, len(outline) - 1
        for i, (a, b) in enumerate(outline):
            d, e = outline[j]
            if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
                hit = not hit
            j = i
        return hit
    bmats = []
    for i in range(12):
        v = (i + .5) / 12
        l = .12 + .9 * v ** 3
        m = begin(f"block{i}")
        P = X.N["Principled BSDF"]
        P.inputs["Base Color"].default_value, P.inputs["Metallic"].default_value, P.inputs["Roughness"].default_value = (.32 * l + .05, .62 * l + .07, l + .1, 1), .75, .26
        bmats.append(finish(m, P.outputs[0]))
    x = -7.
    while x < 7:
        y = -7.
        while y < 7:
            if inside(x, y):
                angle, reach = random() * 2 * math.pi, 0
                reach = 4 + random() * 13
                u, v, w = random(), random(), random()
                out = Vector((x, y, .6 * (v - .5)))
                blocks.append((part("k_block", m=bmats[min(11, int(v * 12))]), (TX + x, TY + y, TZ), (TX + math.cos(angle) * reach, .1, TZ + math.sin(angle) * reach), out / (out.length or 1), u, v, .3 + w * w * 1.1))
            y += .4
        x += .4
    border = light_part("texas_border", gold=1, flow=0, flat=1)
    texas = [border, *(part(n, s, (TX, 0, TZ)) for n, s in (("k_plaza", "slab"), ("k_plaza_line", "rim"), ("k_plaza_gold", "gold")))]
    tex_lamps = [point((.2, .53, 1), (TX - 6, 14, TZ + 12), 2.5), point((.75, .88, 1), (TX + 12, 15, TZ - 8), 2.5)]

    # C03: the colonnade and the hall
    pairs = [(1 if i % 2 else -1, -138 - (i >> 1) * 4.7, (i >> 1) * .072) for i in range(22)]
    cross = [(0, -138 - i * 9.4, i * .144) for i in range(6)]
    raised = []
    for n, s, lst, x, y, dz, late, drop in (("k_base", "graphite", pairs, 5.8, 0, 0, 0, 0), ("k_column", "silver", pairs, 5.8, .5, 0, 0, 0), ("k_capital", "graphite", pairs, 5.8, 8.5, 0, .12, 1), ("k_beam", "graphite", pairs, 5.8, 9, -2.35, .18, 1),
                                            ("k_beam_line", "rim", pairs, 5.8, 9, -2.35, .18, 1), ("k_cross", "graphite", cross, 0, 9.8, 0, .24, 1)):
        raised += [(part(n, s), side * x, y, z + dz, delay + late, drop) for side, z, delay in lst]
    clauses, lines = light_part("clauses", flow=0, gain=1.3), light_part("hall_lines", gain=.9)
    Z = STORY["hallZ"]
    hall = [clauses, lines, *(part("k_pilaster", "graphite", ((1 if i % 2 else -1) * 14.6, 0, -192 - (i >> 1) * 4.6)) for i in range(16)), plane("hall floor", 120, 130, surface("floor"), (0, 0, -202), (-math.pi / 2, 0)),
            plane("back", 38, 16, surface("back"), (0, 8, -227.7))]
    for i in range(-7, 8):
        h = 13.5 - abs(i) * .7
        hall.append(plane("bar", .06, h, surface("rim"), (i * 2.1, h / 2, -227.4)))
    deep = [(o, o.matrix_world.copy()) for o in hall if o not in (clauses, lines) and o.name.split(".")[0] != "hall floor"]
    sheets = []
    for i, name in enumerate(("sheet0", "sheet1", "sheet2", "sheet3")):
        m = begin(name)
        P, t = X.N["Principled BSDF"], tex(sheet_picture(i))
        P.inputs["Roughness"].default_value = .22
        P.inputs["Base Color"].default_value = (.003, .007, .018, 1)
        X.L.new(t.outputs[0], P.inputs["Emission Color"])
        P.inputs["Emission Strength"].default_value = 1.6
        e = link(bpy.data.objects.new("sheet", None))
        obs = [part("k_sheet", "sheet"), part("k_sheet_line", "rim"), part("k_sheet_mark", "gold"), plane("face", 4.4, 5.87, finish(m, P.outputs[0]), (0, 0, .046))]
        for o in obs:
            o.parent = e
        sheets.append((e, obs))
    creds = []
    kinds = ("contract", "people", "seal", "network")
    kinds = tuple(OBJECTS) if OBJECTS else kinds
    for i, kind in enumerate(kinds):
        e = link(bpy.data.objects.new("credential", None))
        m = lamp_mat(f"inlay{i}")
        if kind == "people":
            obs = []
            for j, (x, y, z, s) in enumerate(((0, -1.2, .35, 1.12), (-.95, -1.2, -.2, .92), (.95, -1.2, -.2, .92))):
                obs.append(part(("k_person", "k_person_c", "k_person_b")[j], "figure", (x * 1.25, 0, z * 1.25), size=s * 1.3))
        else:
            obs = [part(f"k_{kind}_body", "steel"), part(f"k_{kind}_inlay", m=m)]
        for o in obs:
            o.parent = e
        stand = [part("k_platform", "graphite", (STORY["hx"][i], 0, Z)), part("k_platform_line", "rim", (STORY["hx"][i], 0, Z))]
        creds.append((e, obs, stand, m, point((1, .54, .195), (STORY["hx"][i], 4.6, Z + 2.6), .6), light_part(f"fork_{i}", gold=1, flow=0, gain=4.6, tube=True)))
    for i, (e, obs, stand, m, lamp, fork) in enumerate(creds):    # their lamps light them, with a highlight, and leave no spot on the floor
        only = bpy.data.collections.new(f"lit by lamp {i}")
        for o in (*obs, *stand):
            only.objects.link(o)
        lamp.light_linking.receiver_collection = only
    hall_lamps = [point((.35, .6, 1), (0, 13, -200), 3), point((.5, .72, 1), (0, 12.5, -160), 3), point((.85, .93, 1), (0, 11, Z + 12), 3)]

    # A long soft light over the platforms, for the metal of the four objects.
    d = bpy.data.lights.new("softbox", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", 20, 3, 0, (.8, .9, 1)
    box = link(bpy.data.objects.new("softbox", d))
    box.location = w3((0, 11, Z + 9))
    box.rotation_euler = (w3((0, 3, Z)) - box.location).to_track_quat("-Z", "Y").to_euler()
    box.visible_camera = False

    # C04: the table, the plan, the team and the project
    table = [part("k_table", "graphite"), part("k_table_line", "rim")]
    plan, links = light_part("blueprint", gold=1, flow=0), light_part("team_links")
    team = []
    for i, (x, z) in enumerate(STORY["team"]):
        e = link(bpy.data.objects.new("person", None))
        obs = [part(("k_person", "k_person_b", "k_person_c")[i % 3], "team")] + ([part("k_tablet", "glass")] if i % 3 == 1 else [])
        for o in obs:
            o.parent = e
        team.append((e, obs, x, z, math.sin(i * 2.3) * 1.1 - .3))
    project = []
    for i, (x, z, _, delay) in enumerate(STORY["project"]):
        e, d = link(bpy.data.objects.new("project", None)), SPOTS["project"][i]
        obs = [part(n, s) for n, s in d["parts"]]
        for kind, spots in d["roof"].items():
            obs += [part(n, s, (rx, h, rz), (0, turn, 0), size) for rx, h, rz, turn, size in spots for n, s in KINDS[kind]]
        w = light_part(f"project_{i}_windows", flow=0, flat=1, room=True, gold=.35)
        for o in (*obs, w):
            o.parent = e
        project.append((e, [*obs, w], w, x, z, delay))
    gold_lamp = point((1, .51, .155), (PX - 2, 9, PZ + 12), 1.5)
    d = bpy.data.lights.new("site light", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color, d.spread = "RECTANGLE", 12, 12, 0, (.9, .95, 1), 75 * RAD
    site = link(bpy.data.objects.new("site light", d))
    site.location = w3((PX - 3, 27, PZ + 13))
    site.rotation_euler = (w3((PX, 1, PZ)) - site.location).to_track_quat("-Z", "Y").to_euler()
    site.visible_camera = site.visible_glossy = False
    only = bpy.data.collections.new("lit by site light")       # not the ground and the roofs around it: they would turn grey
    for group in (*(g[1] for g in team), *(g[1] for g in project)):
        for o in group:
            only.objects.link(o)
    site.light_linking.receiver_collection = only

    for o in (sign_lamp, *intro_lamps, *tex_lamps, *hall_lamps, gold_lamp):
        o.visible_glossy = False         # they light things; they are not things themselves

    def pose(T, t):
        end = t >= CUT["table"]
        dusk = 1 if end else 1 - ss(17.1, 18.9, t)      # the water and its evening light fade out, never in one step
        air = [mix(b, h, dusk) for b, h in zip(BG, HAZE)]
        for e in AIR:
            e.inputs[0].default_value = (*air, 1)
        fog = mix(.0024, FOG, ss(30.6, 34, t)) if end else FOG
        for q in FOGS:
            q.default_value = fog
        in_city = t < 18 or end
        S.world.node_tree.nodes["sheds"].outputs[0].default_value = mix(2, 9, dusk)
        show(city, in_city)
        show([water], dusk > .002 and not (end and t < 41.4))
        water.data.materials[0].node_tree.nodes["solid"].outputs[0].default_value = ss(41.4, 43.2, t) if end else dusk
        water.data.materials[0].node_tree.nodes["FLOW"].inputs["Location"].default_value = (T * .1, T * .22, T * .12)
        wave, lit = (ss(40.2, 43.2, t) * 150, mix(.62, .9, ss(30.6, 33, t)) + .16 * ss(40.3, 43, t)) if end else (0, .95)
        set_light(windows, wave=wave, gain=4.2 * lit)
        set_light(streets, wave=wave, gain=1.6 * lit, time=T)
        set_light(edge, gain=4 * (1 - .6 * ss(39, 40, t)) if end else 2.2 + 3 * ss(10.6, 11.4, t) * (1 - ss(12.6, 14, t)), time=T)
        gone = ss(30.9, 31.7, t) if end else 0
        on = (.7 + .5 * ss(9.6, 11, t)) * (1 - gone)
        show(sign, in_city and gone < 1)
        for o in sign:
            place(o, (PX, .05 - gone * .6, PZ))
        for P in smats:
            P.inputs["Emission Strength"].default_value = on * SIGN
        power(sign_lamp, 26 * on if in_city else 0)

        # the gold light
        for o, h, (a, b) in zip(threads, (h1, h2, h3), ((0, 14.2), (11.9, 24), (22.95, CUT["table"]))):
            o.hide_render = not a <= t < b
            set_light(o, head=h(t), gain=4.2 * (1 - ss(22.6, 22.95, t)) if o is threads[1] else 4.2)
        if end:
            at, size = [mix(-8, PX - PLOT, ss(30.4, 31.8, t)), .6, PZ], 1 - ss(31.8, 33, t)
        else:
            at = along(P1, h1(t)) if t < 12.2 else along(P2, h2(t)) if t < 22.6 else along(P3, h3(t))
            size = 1 - ss(27.4, 28, t) if t > 27 else 1 - ss(18.4, 18.9, t) if 18.4 < t < 22.6 else ss(22.95, 23.3, t) if t >= 22.6 else 1
        head.hide_render = size < .01
        place(head, at, size=max(.001, size * (1 + .08 * math.sin(T * 3))))
        head_lamp.location = w3((at[0], at[1] + .9, at[2]))
        power(head_lamp, 260 * size)

        # C01
        on = 13 <= t < 20.05
        show(intro, on), show([under], 13 <= t < CUT["table"])
        for o in intro_lamps:
            power(o, 420 * ss(13, 14, t) * (1 - ss(17.5, 19, t)) if on else 0)

        # C02
        on = 14.5 <= t < 25.2
        show(texas, on), show([b[0] for b in blocks], on)
        for o, k in zip(tex_lamps, (520, 420)):
            power(o, k if on else 0)
        if on:
            set_light(border, head=ss(18.4, 20.4, t) * 1.01, gain=4 * (1 - ss(22.6, 23.1, t)))
            built, burst = ss(17.2, 20, t), ss(22.7, 23.9, t) ** 2
            for o, home, floor, out, u, v, depth in blocks:
                k = ss(u * .6, u * .6 + .4, built)
                lift, size, b = math.sin(k * math.pi), mix(.16, .36, k) * (1 - .75 * math.sqrt(burst)), burst * (14 + 12 * v)
                place(o, (mix(floor[0], home[0], k) + lift * (v - .5) * 8 + out[0] * b, mix(floor[1], home[1], k) + lift * 2 + out[1] * b, mix(floor[2], home[2], k) + lift * (u - .5) * 8 + out[2] * b + burst * (u - .5) * 20),
                      ((1 - k) * v * 3 + burst * v * 4, (1 - k) * u * 3 + burst * u * 4, 0), (size, size, mix(size, depth, k) * (1 - .6 * burst)))

        # C03
        on = 20.3 <= t < CUT["table"]
        risen = 22.68 <= t < CUT["table"]
        show(hall, risen)
        for o, m in deep:
            o.matrix_world = Matrix.Translation((0, 0, -17 * (1 - ss(22.68, 24.2, t)))) @ m
        for o, k in zip(hall_lamps, (600, 420, 700)):
            power(o, k * ss(22.7, 24, t) if on else 0)
        box.data.energy = 1500 * ss(25.5, 27, t) if on else 0
        box.hide_render = not on
        all_ = clamp((t - 22.9) / 2.5, 0, 1.3)
        for o, x, y, z, late, drop in raised:
            up = ss(late, late + .3, all_)
            o.hide_render = not on or up < .004
            if on and up >= .004:
                place(o, (x, y + ((1 - up) * 7 if drop else 0), z), size=(1, 1 if drop else max(up, .0001), 1))
        set_light(clauses, reveal=all_, gain=3)
        set_light(lines, time=T, gain=2 * ss(22.7, 23.6, t))
        for i, (e, obs) in enumerate(sheets):
            on_i = on and 20.35 < t < 26.75 and (i == 0 or t > 22.6)
            out, fly, gone = ss(20.3, 21.1, t), ss(22.8, 25.9, t), ss(25.7, 26.7, t)
            spread, hidden = ss(22.5, 22.8, t) * (i - 1.5), ss(21, 21.5, t) * (1 - ss(22.45, 22.6, t))
            lane, apart, small = ss(22.75, 23.7, t), ss(24.9, 25.9, t), ss(22.5, 22.72, t)
            size = mix(.05, 1, out) * mix(mix(1, .55, small), .62, apart) * (1 - gone * .98) * max(.001, 1 - hidden)
            show(obs, on_i and size > .004)
            x = mix(mix(TX, mix(11.6, 16.6, ss(20.8, 21.5, t)), out) + spread * 2.55, (i - 1.5) * 2.55, lane)
            place(e, (mix(x, STORY["hx"][i], apart), mix(7.8, 3.05, fly) + math.sin(fly * math.pi) * 1.2, mix(mix(-116.5, -113, out), Z + .4, fly)),
                  (-.05, mix(1.1, -.3, out) * (1 - lane), 0), size)
        for i, (e, obs, stand, m, lamp, fork) in enumerate(creds):
            come, at = ss(25.9 + i * .1, 26.9 + i * .1, t), STORY["ht"][i]
            lit = ss(at, at + .7, T)
            now = lit * (1 - .45 * ss(at + 1.9, at + 2.7, T) if i < 3 else 1)
            show([*stand, fork], risen), show(obs, on and come > .004)
            people = kinds[i] == "people"          # they stand on their platform; the others hover
            place(e, (STORY["hx"][i], 1.24 if people else 3.05 + math.sin(T * .8 + i) * .05, Z), (0, 0 if people else .36 * math.sin(T * .5 + i * 1.3) + (1 - come) * 3, 0), max(.001, come * (1 if people else .98 + .08 * now)))
            for o in stand:
                place(o, (STORY["hx"][i], -1.7 * (1 - ss(22.9, 24.3, t)), Z))
            m.node_tree.nodes["E"].inputs[0].default_value = (mix(.12, 2.4, now), mix(.36, 1.25, now), mix(.6, .34, now), 1)
            m.node_tree.nodes["E"].inputs[1].default_value = mix(1.2, 2.6, now)
            power(lamp, (34 + 90 * now) * (1.3 if people else 1.15) if risen else 0)
            set_light(fork, head=ss(at - .7, at + .25, T))

        # C04
        show(table, end and t < 43.6)
        for o in table:
            place(o, (0, -ss(41.2, 43.4, t) * 90, 0))
        show([plan, links], end)
        set_light(plan, reveal=ss(31.7, 33.7, t) * 1.25, gain=5 * (1 - .85 * ss(36.6, 38.4, t)) * (1 - ss(39, 40, t)))
        set_light(links, reveal=ss(35, 36.2, t) - .001, gain=4 * ss(35, 35.1, t) * (1 - ss(38, 39, t)), time=T)
        all_, size = clamp((t - 33.8) / 2.2), mix(1.15, .29, ss(36.3, 37.8, t))
        for i, (e, obs, x, z, turn) in enumerate(team):
            k = ss(i * .055, i * .055 + .5, all_)
            show(obs, end and k > .001)
            place(e, (mix(PX + x * 1.1 - 16 - i * 1.3, PX + x, k), .15 + math.sin(k * math.pi) * 2.4, mix(PZ + 11 + (i % 3) * 1.2, PZ + z, k)), (0, turn, 0), size * min(1, k * 4) + .001)
        rise = ss(36.2, 38.6, t) * 1.05
        for e, obs, w, x, z, delay in project:
            up = ss(delay, delay + .45, rise)
            show(obs, end and up > .004)
            place(e, (x, 0, z), size=(1, max(up, .001), 1))
            set_light(w, gain=3 * ss(38.4, 39.8, t))
        power(gold_lamp, 160 * ss(38, 39.8, t) if end else 0)
        site.data.energy = 1250 * ss(33.3, 34.8, t) * (1 - ss(40.4, 42.6, t)) if end else 0
        site.hide_render = site.data.energy < 1
    return pose


OBJECTS = []


def read_objects():
    """Which object stands for which credential, from the page's own content file."""
    import re
    s = (APP / "src/experiences/LCG07-Government/components/P05-C03-ProcurementCredentials/content.js").read_text(encoding="utf-8")
    OBJECTS[:] = re.findall(r"object:\s*'(\w+)'", s)
    return re.findall(r"sheet:\s*'([^']+)'", s)


def sheet_picture(i):
    """The face of a sheet, drawn by draw_sheets.py."""
    return G7 / "Film" / "Art" / f"sheet_{i}.png"


# ---------------------------------------------------------------- the flight between the monitor's pixels
def pixel_field(light):
    import numpy as np
    img = bpy.data.images.load(str(light), check_existing=True)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    random, V, F, C = rng(9), [], [], []
    cols, rows = 69, 41
    for x in range(cols):
        for y in range(rows):
            depth = 1.2 + random() * 2.6
            gx, gy = x - (cols - 1) / 2, y - (rows - 1) / 2
            u, v = .5 + gx * PITCH / 9, .5 + gy * PITCH / 16
            px = a[min(h - 1, max(0, int(v * h))), min(w - 1, max(0, int(u * w))), :3]
            if gx == 0 and gy == 0:
                continue                                         # the way through
            c = (px / max(1., float(px.max()))) ** 1.3          # richer, less cream
            for p in (-1, 0, 1):
                cx, cy, sx, sy = (gx + p * .31) * PIXEL_PITCH, gy * PIXEL_PITCH, .13 * PIXEL_PITCH, .4 * PIXEL_PITCH
                n = len(V)
                V += [(cx + i * sx, cy + j * sy, z) for z in (0, -depth) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                F += [(n, n + 1, n + 2, n + 3), (n + 1, n, n + 4, n + 5), (n + 2, n + 1, n + 5, n + 6), (n + 3, n + 2, n + 6, n + 7), (n, n + 3, n + 7, n + 4)]
                k = .75 + .25 * (p + 1)
                C += [(*(c * k * q + (.006, .014, .028)), 1) for q in (.3, .3, 1, 1)] + [(*((c * k + (.006, .014, .028)) * .3), 1)] * 4
    me = bpy.data.meshes.new("pixels")
    me.from_pydata(V, [], F)
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    col.data.foreach_set("color", [v for c in C for v in c])
    m = begin("pixels")
    P, v = X.N["Principled BSDF"], new("VertexColor")
    P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value = (.01, .012, .016, 1), .12
    X.L.new(v.outputs[0], P.inputs["Emission Color"])
    _, _, z = split(new("TexCoord").outputs["Object"])
    lines = xless(xfract(z * 5.5), .035) + .5 * xless(xfract(z * 5.5 + .12), .02)
    far = xss(.15, 3.2, X(new("CameraData").outputs["View Distance"]))       # close by they are dark glass, not lit walls
    X.L.new(((.62 * xexp(z * 6) + .05) * (.06 + .94 * far) * .62 + .4 * xexp(z * .8) * lines).s, P.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"        # thousands of small lights only make speckles
    me.materials.append(m)
    o = link(bpy.data.objects.new("pixels", me))
    # Its own axes: x right, y up, z towards the camera, standing behind the wallpaper camera.
    z = -FWD
    x = Vector((0, 1, 0)).cross(z).normalized()
    y = z.cross(x)
    R = Matrix((x, y, z)).transposed().to_4x4()
    o.matrix_world = C3 @ Matrix.Translation(WP - FWD * PIXEL_DEPTH) @ R
    return o


# ---------------------------------------------------------------- the desk
def screen_mat(out):
    """The city on the vertical monitor; close up it turns into its three-part pixels."""
    m = begin("screen")
    X.N.clear()
    u, v, _ = split(new("UVMap", uv_map="UVMap").outputs[0])
    near = uniform("pixels", 0)
    a, b = tex(out), tex(out)
    for t in (a, b):
        t.extension = "EXTEND"
    b.interpolation = "Linear"
    gx, gy = (u - .5) * (9 / PITCH), (v - .5) * (16 / PITCH)
    q = new("CombineXYZ")
    X.L.new((.5 + xfloor(gx + .5) / (9 / PITCH)).s, q.inputs[0]), X.L.new((.5 + xfloor(gy + .5) / (16 / PITCH)).s, q.inputs[1]), X.L.new(q.outputs[0], b.inputs[0])
    fx, fy = xfract(gx + .5) - .5, xfract(gy + .5) - .5
    row = 1 - xss(.385, .415, xabs(fy))
    bars = [(1 - xss(.12, .14, xabs(fx + d))) * row * k for d, k in ((.31, .75), (0, 1.), (-.31, 1.25))]
    lit = tint(b.outputs[0], (bars[0] + bars[1] + bars[2]) * 1.75 + .03)
    e, g, s, f, o = new("Emission"), new("BsdfGlossy"), new("MixShader"), new("Fresnel"), new("OutputMaterial")
    g.inputs["Roughness"].default_value = .07
    X.L.new(blend(a.outputs[0], lit, near), e.inputs[0])
    X.L.new((X(f.outputs[0]) * uniform("glass", .35)).s, s.inputs[0]), X.L.new(e.outputs[0], s.inputs[1]), X.L.new(g.outputs[0], s.inputs[2]), X.L.new(s.outputs[0], o.inputs[0])
    return m


def build_desk(out):
    studio("desk")
    mon, desk = {}, {}
    load("v001/monitor.glb", mon)
    load("v001/desk.glb", desk)

    def model(table, skip, z=0.):
        for n, (me, _) in table.items():
            if any(k in n for k in skip):
                continue
            o = link(bpy.data.objects.new(n, me))
            place(o, (0, 0, z))
            for i, m in enumerate(me.materials):
                if m and "Glass" in m.name:
                    c = bpy.data.materials.get("clear") or begin("clear")
                    if "MIXED" not in c:
                        c["MIXED"] = 1
                        X.N, X.L = c.node_tree.nodes, c.node_tree.links
                        X.N.clear()
                        a, g, s, f, q = new("BsdfTransparent"), new("BsdfGlossy"), new("MixShader"), new("Fresnel"), new("OutputMaterial")
                        g.inputs["Roughness"].default_value = .1
                        X.L.new(f.outputs[0], s.inputs[0]), X.L.new(a.outputs[0], s.inputs[1]), X.L.new(g.outputs[0], s.inputs[2]), X.L.new(s.outputs[0], q.inputs[0])
                    me.materials[i] = c
                elif m and "Coating" in m.name:
                    P = m.node_tree.nodes["Principled BSDF"]
                    P.inputs["Base Color"].default_value, P.inputs["Roughness"].default_value, P.inputs["Metallic"].default_value = (.002, .0015, .0037, 1), .14, 0
                    P.inputs["Specular Tint"].default_value, P.inputs["Emission Strength"].default_value = (.54, .45, 1, 1), 0
    model(mon, ("MP_Mon_Glass",), -.0142)
    model(desk, ("main_screen", "cam_indicator"))
    pics = {k: screen_mat(out / "light" / f"wall_{k}.exr") if (out / "light" / f"wall_{k}.exr").exists() else None for k in ("in", "out")}
    screen = plane("screen", .39375, .7, pics["in"] or pics["out"], (0, 0, 0))
    m = begin("dashboard")
    X.N.clear()
    e, t, o = new("Emission"), tex(APP / "public/cinematic/phase00/screens/main.webp"), new("OutputMaterial")
    e.inputs[1].default_value = 1.1
    X.L.new(t.outputs[0], e.inputs[0]), X.L.new(e.outputs[0], o.inputs[0])
    ind = lamp_mat("indicator", (1, .54, .15), .05)
    for n, mm in (("main_screen", m), ("cam_indicator", ind)):
        me = desk[n][0]
        me.materials.clear()
        me.materials.append(mm)
        link(bpy.data.objects.new(n, me))
    # The dark slat wall and the desk top behind the monitors
    root = link(bpy.data.objects.new("room", None))
    slat, wall = K.mat("slat", (.013, .0135, .0155), .5, .1, .1, .15), K.mat("behind", (.003, .0035, .004), .8, 0, .05, .1)
    top = K.mat("desk top", (.012, .0125, .014), .3, 0, .14, .1, .2)
    me = K.box_me(22, 20, 1900, slat, 2)
    for i in range(110):
        K.obj("slat", me, None, root, ((i - 55) * 34, 270, -600))
    K.obj("wall", K.box_me(5000, 20, 2400, wall, 0), None, root, (0, 300, -700))
    K.obj("top", K.box_me(4200, 1300, 36, top, 3), None, root, (0, -300, -456))
    root.rotation_euler.z = -.32
    K.card((-900, -1100, 900), (0, 0, 0), (700, 500), 30, (.86, .93, 1), "key")
    K.card((1200, -900, 1100), (500, 0, 100), (600, 500), 34, (1, .95, .88), "warm")
    K.card((200, 200, 1250), (200, -100, -300), (1800, 200), 34, (.8, .9, 1), "rim")

    K.card((-1500, -700, 500), (-900, 260, 0), (900, 700), 16, (.75, .86, 1), "wall wash")

    def pose(T, t):
        late = t >= CUT["desk"]
        pic = pics["out" if late else "in"]
        if not pic:
            raise SystemExit("render the wall picture first")
        screen.data.materials[0] = pic
        _, p, q, fov, far = view_at(T, t)
        # How wide one screen pixel is in this picture's own pixels decides whether its three parts show.
        cell = PITCH * UNIT / (2 * math.dist(p, q) * math.tan(fov * RAD / 2) / S.render.resolution_y)
        k = ss(3.2, 8, cell) * (ss(CUT["desk"], CUT["desk"] + .7, t) if late else 1)
        N = pic.node_tree.nodes
        N["pixels"].outputs[0].default_value = k
        N["glass"].outputs[0].default_value = .35 * (ss(45, 47, t) if late else 1 - ss(3, 5, T))
        ind.node_tree.nodes["E"].inputs[1].default_value = .05 + 6 * ss(49.4, 50.6, t)
    return pose


# ---------------------------------------------------------------- pictures
def save(out, name, light):
    r, st = bpy.data.images["Render Result"], S.render.image_settings
    if light:
        (out / "light").mkdir(exist_ok=True)
        st.file_format, st.color_mode, st.color_depth, st.exr_codec = "OPEN_EXR", "RGB", "16", "DWAA"
        r.save_render(str(out / "light" / f"{name}.exr"), scene=S)
    st.file_format, st.color_mode, st.color_depth, st.compression = "PNG", "RGB", "8", 20
    tmp = out / f"{name}.part.png"
    r.save_render(str(tmp), scene=S)
    tmp.replace(out / f"{name}.png")


def frames(what, times):
    mine = lambda i: (view_at(i / FPS, warp(i / FPS))[0] == "desk") == (what == "desk")
    if times == "all":
        return [i for i in range(TOTAL) if mine(i)]
    if times.startswith("i:"):
        return [i for i in map(int, times[2:].split(",")) if mine(i)]
    if "-" in times:
        a, b = map(int, times.split("-"))
        return [i for i in range(a, b + 1) if mine(i)]
    return [round(float(v) * FPS) for v in times.split(",")]


def main():
    what, out, times, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:6]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    read_objects()
    a = time.time()
    if what == "wall":
        pose = build_city()
        K.setup(1080, 1920, int(samples))
        for name in times.split(","):
            t = 3 if name == "in" else 45.5
            pose(3 if name == "in" else 81, t)
            for o in S.objects:
                if o.name.startswith("k_table"):
                    o.hide_render = False
                    place(o)
                elif o.name == "water":
                    o.hide_render = True
            c = S.camera
            p, q = w3(WP), w3(WL)
            c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
            c.data.sensor_fit, c.data.angle, c.data.clip_end, c.data.dof.use_dof = "VERTICAL", WALL["fov"] * RAD, 900, False
            bpy.ops.render.render()
            save(out, f"wall_{name}", True)
            print(f"WALL {name} {time.time() - a:.0f} s", flush=True)
        print("DONE", flush=True)
        return
    todo = [i for i in frames(what, times) if not (out / f"f_{i:05}.png").exists()]
    if not todo:
        return print("DONE nothing to do", flush=True)
    pose = build_desk(out) if what == "desk" else build_city()
    field = None
    if what == "world" and any(view_at(i / FPS, warp(i / FPS))[0] == "pixels" for i in todo):
        field = pixel_field(out / "light" / "wall_in.exr")
    if what == "desk":
        samples = int(samples) * 4        # cheap here, and the lens needs it
    K.setup(int(w), int(h), int(samples))
    bloom()
    S.cycles.transparent_max_bounces = 24
    S.cycles.adaptive_threshold = 1.6 / int(samples)
    print(f"BUILT {what} in {time.time() - a:.0f} s, {len(todo)} pictures, {len(S.objects)} objects", flush=True)
    for i in todo:
        a = time.time()
        T = i / FPS
        t = warp(T)
        view, *cam = view_at(T, t)
        pose(T, t)
        aim(view, *cam)
        if field:
            field.hide_render = view != "pixels"
        S.cycles.samples = int(samples) * (6 if view == "pixels" else 5 if view == "desk" and T > 84 else 1)
        S.cycles.adaptive_threshold = (.8 if view == "pixels" or view == "desk" and T > 84 else 1.6) / S.cycles.samples
        S.cycles.sample_clamp_indirect = .6 if view == "pixels" else 4
        bpy.ops.render.render()
        save(out, f"f_{i:05}", "hdr" in sys.argv)
        print(f"PICTURE {i} T={T:.2f} t={t:.2f} {view} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


main()
