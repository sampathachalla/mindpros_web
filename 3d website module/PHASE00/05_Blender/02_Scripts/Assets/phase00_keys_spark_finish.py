"""Phase 00 v049: keyboard letters and icons after 05_keyboard.webp, truer key and case colours; DGX Spark colour, top fade and plate shine.

Letter sizes are measured in the photo (key pitch 19.05 mm). Every letter is laid on the curved key top. Letters use Noto Sans CJK
(open licence, ships with Blender); icons are drawn here as fine lines. Object names, keycap shapes and positions stay.

blender -b <v048.blend> --factory-startup --python-exit-code 3 -P phase00_keys_spark_finish.py -- --out <v049.blend>
An existing --out file is never overwritten. Sizes in mm.
"""
import argparse, math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if os.path.exists(a.out):
    sys.exit("output exists: " + a.out)
O, D = bpy.data.objects, bpy.data

# ---- values to tune
CAP, CAP_ROW, CAP_F = 3.05, 2.85, 2.55       # capital height: letters and words, two-line keys, F keys
LINE, LINE_F = 2.75, 3.0                     # distance of each line from the middle
W = 0.30                                     # icon line width
EXTRA = 0.12                                 # added to icon lines on white keys
LIFT = 0.025                                 # print height above the key top
COLOURS = {"MP_Key_White": (0.350, 0.352, 0.358), "MP_Key_Navy": (0.0060, 0.0074, 0.0125), "MP_Key_Teal": (0.004, 0.200, 0.205),
           "MP_Keyboard_Case_Metal": (0.043, 0.043, 0.045)}
SPARK_SHELL, SPARK_ROUGH = (0.60, 0.465, 0.262), 0.40
SPARK_TOP = ((0.17, 0.36, 0.25), (0.46, 0.34), 1.5)      # place from the asset (m), size, watts
SPARK_PLATE = 1.35


def bsdf(name):
    return next(n for n in D.materials[name].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs


# ------------------------------------------------------------------ letters
font = D.fonts.load(str(Path(bpy.utils.system_resource("DATAFILES")) / "fonts" / "Noto Sans CJK Regular.woff2"))


def glyphs(s, bold=0.0):
    """Flat text: vertices, faces, for size 1; origin at the left of the base line."""
    cu = D.curves.new("tmp", "FONT")
    cu.font, cu.body, cu.size, cu.offset, cu.resolution_u = font, s, 1.0, bold, 6
    ob = O.new("tmp", cu)
    me = D.meshes.new_from_object(ob)
    out = [v.co.to_2d() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    O.remove(ob), D.curves.remove(cu), D.meshes.remove(me)
    return out


UNIT = max(v.y for v in glyphs("H")[0])


def text(s, cap, x=0.0, y=0.0, bold=0.0, middle="cap"):
    """Text centred on x; y is the middle of the capitals, or of the drawn shape."""
    k = cap / UNIT
    vs, fs = glyphs(s, bold / k)
    x0, x1 = min(v.x for v in vs), max(v.x for v in vs)
    y0, y1 = (0.0, UNIT) if middle == "cap" else (min(v.y for v in vs), max(v.y for v in vs))
    return [((v.x - (x0 + x1) / 2) * k + x, (v.y - (y0 + y1) / 2) * k + y) for v in vs], fs


# ------------------------------------------------------------------ line icons
def line(pts, w=W, closed=False):
    pts = [Vector(p) for p in pts]
    vs, fs = [], []
    for p, q in zip(pts, pts[1:] + (pts[:1] if closed else [])):
        n = max(1, math.ceil((q - p).length / 0.6))
        d = (q - p).normalized() * (w / 2)
        s = Vector((-d.y, d.x))
        for i in range(n):
            u, v = p.lerp(q, i / n), p.lerp(q, (i + 1) / n)
            b = len(vs)
            vs += [u - s, v - s, v + s, u + s]
            fs.append((b, b + 1, b + 2, b + 3))
    for p in pts:                                    # round ends and corners
        b = len(vs)
        vs += [p + Vector((math.cos(t), math.sin(t))) * (w / 2) for t in [i * math.pi / 5 for i in range(10)]]
        fs.append(tuple(range(b, b + 10)))
    return [tuple(v) for v in vs], fs


def poly(pts):
    return [tuple(p) for p in pts], [tuple(range(len(pts)))]


def arc(cx, cy, r, a0=0, a1=360, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rays(cx, cy, r0, r1, angles, w=W):
    return [line([(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for r in (r0, r1)], w) for t in angles]


def tri(cx, s, w=0.24):
    return line([(cx - 0.85 * s, -1.0), (cx - 0.85 * s, 1.0), (cx + 0.85 * s, 0)], w, True)


SPEAKER = line([(-1.5, -0.55), (-0.85, -0.55), (0.0, -1.3), (0.0, 1.3), (-0.85, 0.55), (-1.5, 0.55)], 0.24, True)
wave = lambda r: line(arc(0.15, 0, r, -42, 42, 8), 0.24)
C, L = 0.72, 0.62                                    # command sign: middle of the loops, straight part
cmd = [line(rect(-L, -L, L, L), 0.36, True)] + [line([(sx * L, sy * L)] + arc(sx * (L + C), sy * (L + C), C, 180 + b, 180 + b + 270, 18) + [(sx * L, sy * L)], 0.36)
                                               for sx, sy, b in ((1, 1, 90), (-1, 1, 180), (-1, -1, 270), (1, -1, 0))]
CHEVRON = [(-1.3, -0.6), (0, 0.65), (1.3, -0.6)]
ICON = {
    "F1": [line(arc(0, 0, 0.72), 0.24)] + rays(0, 0, 1.25, 1.65, range(0, 360, 45), 0.24),
    "F2": [line(arc(0, 0, 0.80), 0.24)] + rays(0, 0, 1.30, 1.95, range(0, 360, 45), 0.24),
    "F3": [line(rect(-2.3, 0.1, -0.5, 1.5), 0.2, True), line(rect(-1.5, -1.5, 0.3, -0.5), 0.2, True), line(rect(1.0, -0.9, 2.2, 1.5), 0.2, True)],
    "F4": [poly(rect(x - 0.52, y - 0.40, x + 0.52, y + 0.40)) for x in (-1.6, 0, 1.6) for y in (-1.2, 0, 1.2)],
    "F5": [line(arc(0, -0.8, 0.62, 0, 180, 12), 0.24), line([(-1.0, -0.8), (1.0, -0.8)], 0.24)] + rays(0, -0.8, 1.15, 1.55, range(15, 180, 30), 0.24),
    "F6": [line(arc(0, -0.8, 0.70, 0, 180, 12), 0.24), line([(-1.2, -0.8), (1.2, -0.8)], 0.24)] + rays(0, -0.8, 1.25, 2.05, range(15, 180, 30), 0.24),
    "F7": [tri(-1.05, -1), tri(1.05, -1)], "F9": [tri(-1.05, 1), tri(1.05, 1)],
    "F8": [tri(-0.9, 1), line([(0.75, -1), (0.75, 1)], 0.28), line([(1.6, -1), (1.6, 1)], 0.28)],
    "F10": [SPEAKER], "F11": [SPEAKER, wave(1.0)], "F12": [SPEAKER, wave(0.8), wave(1.5), wave(2.2)],
    "SNAP": [line([(-1.3, 2.1), (-1.3, -1.3), (2.1, -1.3)]), line([(-2.1, 1.3), (1.3, 1.3), (1.3, -2.1)])],
    "MIC": [line(arc(0, 1.25, 0.8, 0, 180, 12) + arc(0, -0.15, 0.8, 180, 360, 12), W, True), line(arc(0, -0.15, 1.55, 180, 360, 16)), line([(0, -1.7), (0, -2.35)])],
    "LIGHT": [line(arc(0, 0.25, 1.1, -60, 240, 20) + [(-0.45, -1.35), (0.45, -1.35)], W, True), line([(-0.4, -1.95), (0.4, -1.95)])] + rays(0, 0.25, 1.75, 2.2, (0, 45, 90, 135, 180)),
    "M1": [line(arc(0, 0, 2.05, 0, 360, 40))], "M2": [line([(-2.05, -1.7), (2.05, -1.7), (0, 1.85)], W, True)],
    "M3": [line(rect(-1.9, -1.9, 1.9, 1.9), W, True)], "M4": [line([(-1.8, -1.8), (1.8, 1.8)]), line([(-1.8, 1.8), (1.8, -1.8)])],
    "UP": [line(CHEVRON)], "DOWN": [line([(x, -y) for x, y in CHEVRON])],
    "LEFT": [line([(-y, x) for x, y in CHEVRON])], "RIGHT": [line([(y, x) for x, y in CHEVRON])],
    "LCMD": cmd, "RCMD": cmd,
}
SHIFT = ([line([(-0.75, -1.5), (0.75, -1.5), (0.75, 0.1), (1.7, 0.1), (0, 1.75), (-1.7, 0.1), (-0.75, 0.1)], 0.34, True)], 1.85, "shift")
BESIDE = {                                           # icon, half its width, word
    "BACKSPACE": ([line([(2.3, 0), (-2.2, 0)], 0.42), line([(-0.9, 1.2), (-2.3, 0), (-0.9, -1.2)], 0.42)], 2.5, "backspace"),
    "ENTER": ([line([(2.0, 1.2), (2.0, -0.3), (-2.0, -0.3)], 0.36), line([(-0.9, 0.75), (-2.0, -0.3), (-0.9, -1.35)], 0.36)], 2.2, "enter"),
    "LSHIFT": SHIFT, "RSHIFT": SHIFT,
}
TAB = [line([(-1.35, 0.85), (1.35, 0.85)], 0.26), line([(-0.6, 1.45), (-1.3, 0.85), (-0.6, 0.25)], 0.26), line([(-1.5, 1.6), (-1.5, 0.1)], 0.26),
       line([(-1.35, -0.85), (1.35, -0.85)], 0.26), line([(0.6, -0.25), (1.3, -0.85), (0.6, -1.45)], 0.26), line([(1.5, -0.1), (1.5, -1.6)], 0.26)]


def shift(shapes, dx=0.0, dy=0.0):
    return [([(x + dx, y + dy) for x, y in vs], fs) for vs, fs in shapes]


def width(shape):
    xs = [v[0] for v in shape[0]]
    return max(xs) - min(xs)


def legend(kid, body, light):
    b = 0.025 if light else 0.105                    # thin dark print disappears on white keys
    if kid in ICON:
        return ICON[kid] if "\n" not in body else shift(ICON[kid], 0, LINE_F) + [text(kid, CAP_F, 0, -LINE_F, b)]
    if kid in BESIDE:
        icon, half, word = BESIDE[kid]
        t = text(word, CAP, 0, 0, b)
        w, gap = width(t), 1.5
        return shift(icon, -(w + gap) / 2) + shift([t], half + gap / 2)
    if kid == "TAB":
        t = text("tab", CAP, 0, 0, b)
        return shift([t], -2.0) + shift(TAB, width(t) / 2 + 1.2)
    if "\n" in body:
        up, low = body.split("\n")
        if kid == "NUMCLEAR":
            return [text(up, CAP_ROW, 0, LINE, b), text(low, CAP_ROW, 0, -LINE, b)]
        sign = lambda s, y: text(s, CAP_ROW, 0, y, b, "cap" if s.isdigit() or s in ",.;:'\"`^~" else "shape")
        return [sign(up, LINE), sign(low, -LINE)]
    return [text(body, CAP, 0, 0, b, "cap" if body.isalnum() or len(body) > 1 else "shape")]


count = 0
for o in [o for o in O["AST_006_Keyboard"].children_recursive if o.name.startswith("AST_006_Legend_")]:
    kid, cu, key = o.name[15:], o.data, O["AST_006_Keycap_" + o.name[15:]]
    light = "Light" in cu.materials[0].name
    shapes = legend(kid, cu.body, light)
    if not light and kid in ICON:                    # heavier: the same shapes, moved a little to each side
        shapes = [q for s in shapes[:len(ICON[kid])] for t in range(6) for q in shift([s], EXTRA / 2 * math.cos(t * math.pi / 3), EXTRA / 2 * math.sin(t * math.pi / 3))] + shapes[len(ICON[kid]):]
    tree = BVHTree.FromPolygons([v.co for v in key.data.vertices], [tuple(p.vertices) for p in key.data.polygons])
    m = o.matrix_local                               # letter space to keycap space
    inv = m.inverted()
    vs, fs = [], []
    for sv, sf in shapes:
        base = len(vs)
        for x, y in sv:
            p = m @ Vector((x / 1000, y / 1000, 0))
            hit = tree.ray_cast(Vector((p.x, p.y, 0.05)), Vector((0, 0, -1)))[0]
            assert hit is not None, (kid, x, y)
            vs.append(inv @ (hit + Vector((0, 0, LIFT / 1000))))
        fs += [tuple(base + i for i in f) for f in sf]
    me = D.meshes.new("Legend_" + kid + "_v3")
    me.from_pydata(vs, [], fs)
    me.materials.append(cu.materials[0])
    col, par, mw = list(o.users_collection), o.parent, o.matrix_world.copy()
    inverse, name = o.matrix_parent_inverse.copy(), o.name
    props = {k: o[k] for k in o.keys()}
    O.remove(o)
    n = O.new(name, me)
    for c in col:
        c.objects.link(n)
    n.parent, n.matrix_parent_inverse, n.matrix_world = par, inverse, mw
    for k, v in props.items():
        n[k] = v
    n["mp_look"] = "phase00_keys_spark_finish.py"
    count += 1
D.fonts.remove(font)
print("KEYS letters", count)

for name, c in COLOURS.items():
    bsdf(name)["Base Color"].default_value = (*c, 1)

# ------------------------------------------------------------------ DGX Spark
i = bsdf("MP_Spark_Shell")
i["Base Color"].default_value, i["Roughness"].default_value = (*SPARK_SHELL, 1), SPARK_ROUGH
bsdf("MP_Spark_Plate")["Base Color"].default_value = (0.60, 0.465, 0.270, 1)
top, root = O["LGT_Spark_Top"], O["AST_004_DGX_Spark"].matrix_world.translation
off, size, watts = SPARK_TOP
top.location = root + Vector(off)
top.rotation_euler = (Vector(off) - Vector((0, 0, 0.05))).to_track_quat("Z", "Y").to_euler()
top.data.size, top.data.size_y, top.data.energy = *size, watts
top.data.color = (1.0, 0.93, 0.82)
O["LGT_Spark_Plate_Card"].data.energy = SPARK_PLATE
O["LGT_Spark_Plate_Card"].location.z -= 0.016        # its reflection ends halfway up the plates
rest = D.collections.new("LINK_Spark_No_Plates")     # the front light no longer flattens the handle plates
for o in D.collections["LINK_Spark_Only"].objects:
    if "plate_" not in o.name:
        rest.objects.link(o)
O["LGT_Spark_Front"].light_linking.receiver_collection = rest

bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("KEYS saved", a.out)