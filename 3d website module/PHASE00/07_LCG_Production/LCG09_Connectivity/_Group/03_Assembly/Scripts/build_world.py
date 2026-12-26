"""LCG09 world for the browser: the real keyboard, the Sculta parts, and what Blender makes (letters, city, hills, springs). No render.
blender -b LCG09_keyboard_v002.blend --factory-startup --python-exit-code 3 -P build_world.py -- v001 PARTS_VERSION OUT_DIR
Writes LCG09_world_<v>.blend, OUT_DIR/keyboard.glb and OUT_DIR/parts.glb. World units and slope: see make_story.py.
Meshes named k_* move with their key: the first texture coordinate is the key number + 0.5, the second the height in the key."""
import json
import random
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parents[1]
V, PV, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
OUT = Path(OUT)
BLEND = HERE / f"LCG09_world_{V}.blend"
if BLEND.exists():
    sys.exit(f"{BLEND.name} exists: use a new version")
S = json.loads((HERE / "story.json").read_text(encoding="utf-8"))
U, SLOPE, LIFT = (S["unit"][k] for k in ("mm", "slope", "lift"))
INDEX = {k["id"]: i for i, k in enumerate(S["keys"])}
KEY = {k["id"]: k for k in S["keys"]}
O, D = bpy.data.objects, bpy.data
sc = bpy.context.scene
Y0, CAP = 0.26, 0.44                         # key base and cap height, world units


def world(p):
    x, y, z = (v * 1000 for v in p)
    return Vector((x / U, y / U, (z - SLOPE * y - LIFT) / U))


def new(name, me, coll):
    o = O.new(name, me)
    coll.objects.link(o)
    return o


def keyed(me, index):
    uv = me.uv_layers.get("key") or me.uv_layers.new(name="key")
    for other in [u for u in me.uv_layers if u != uv]:
        me.uv_layers.remove(other)
    uv = me.uv_layers[0]
    for loop in me.loops:
        h = (me.vertices[loop.vertex_index].co.z - Y0) / CAP
        uv.data[loop.index].uv = (index + .5, 1 - h)               # the exporter turns v around


def join(name, meshes, coll, mat):
    objs = [new("tmp", m, coll) for m in meshes]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = objs[0]
    o.name = o.data.name = name
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.material_index = 0
    return o


def mat(name, rgb=(.5, .5, .5), rough=.5, metal=0, glow=0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*rgb, 1), glow
    return m


# ---------- keyboard
KB, PT = D.collections.new("LCG09_WEB_KEYBOARD"), D.collections.new("LCG09_WEB_PARTS")
for c in (KB, PT):
    sc.collection.children.link(c)
dg = bpy.context.evaluated_depsgraph_get()
groups = {}
source = [o for o in O if o.type == "MESH" and o.name.startswith(("AST_006_", "LCG09_Symbol_"))]
for o in source:
    me = D.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    for v in me.vertices:
        v.co = world(v.co)
    m = me.materials[0].name
    cap = o if "_Keycap_" in o.name else o.parent if o.parent and "_Keycap_" in o.parent.name else None
    if cap:
        keyed(me, INDEX[cap.name[15:]])
        kind = "stem" if "_Stem_" in o.name else "symbol" if "Symbol" in o.name else "legend" if "Legend" in o.name else "cap"
        tone = {"MP_Key_White": "_white", "MP_Key_Navy": "_navy", "MP_Key_Teal": "_teal"}.get(m, "_dark" if "Ink_Dark" in m else "_light" if "Ink_Light" in m else "")
        groups.setdefault(f"k_{kind}{tone}", []).append(me)
    else:
        groups.setdefault("b_" + m.replace("MP_", "").lower(), []).append(me)
for name, ms in sorted(groups.items()):
    m = D.materials.new("web_" + name)
    o = join(name, ms, KB, m)
    print("KB", name, "from", len(ms), "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))

# city: one tower under each chosen key, hidden below it until the key climbs
random.seed(9)
body, win = [], []


def quad(vs, target, index):
    me = D.meshes.new("q")
    me.from_pydata(vs, [], [tuple(range(i, i + 4)) for i in range(0, len(vs), 4)])
    keyed(me, index)
    target.append(me)


for c in S["city"]:
    k, H, w = KEY[c["key"]], c["h"], .3
    x, y, i = k["x"], -k["z"], INDEX[c["key"]]
    b, t = Y0 - H, Y0
    side = [((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))]
    vs, ws = [], []
    for (ax, ay), (bx, by) in side:
        vs += [(x + ax, y + ay, b), (x + bx, y + by, b), (x + bx, y + by, t), (x + ax, y + ay, t)]
        nx, ny = (by - ay) / .6, -(bx - ax) / .6
        rows = int(H * 11)
        for r in range(rows):
            for q in range(6):
                if random.random() < .42:
                    continue
                f0, f1, z0 = (q + .24) / 6, (q + .76) / 6, t - (r + .75) / 11
                P = lambda f, z: (x + ax + (bx - ax) * f + nx * .004, y + ay + (by - ay) * f + ny * .004, z)
                ws += [P(f0, z0), P(f1, z0), P(f1, z0 + .045), P(f0, z0 + .045)]
    quad(vs, body, i)
    if ws:
        quad(ws, win, i)
for name, ms in (("c_tower", body), ("c_window", win)):
    print("CITY", name, len(join(name, ms, KB, D.materials.new("web_" + name)).data.polygons))

# ---------- parts
LOOK = {"figure": ((.5, .3, .17), .42, 0, 0), "paper": ((.72, .76, .84), .55, 0, 0), "ink": ((.04, .06, .1), .6, 0, 0), "stone": ((.5, .56, .68), .5, 0, 0),
        "light": ((1, .6, .24), .4, 0, 2), "line": ((1, .52, .17), .4, 0, 3), "leaf": ((.05, .2, .15), .7, 0, 0), "metal": ((.42, .46, .54), .3, .8, 0),
        "signal": ((.95, .42, .1), .38, 0, .25), "screen": ((.3, .6, 1), .4, 0, 1.2), "glass": ((.7, .82, 1), .06, 0, 0), "dark": ((.03, .036, .05), .4, .3, 0)}
before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HERE / "Sculta" / "Exports" / f"KEY-02_parts_{PV}.glb"))
names = set()
for o in [o for o in O if o not in before]:
    if o.type != "MESH":
        continue
    me = o.data.copy()
    me.transform(o.matrix_world)
    base = o.name.split(".")[0]
    base = base if "__" in base else me.name.split(".")[0]
    kind = base.split("__")[1]
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear()
    me.materials.append(mat("LCG09_" + kind, *LOOK[kind]))
    n = new(base + "_", me, PT)
    n.name = me.name = base
    names.add(base)
for o in [o for o in O if o not in before and o.name not in PT.objects]:
    O.remove(o)
for n in list(PT.objects):
    n.name = n.data.name = n.name.rstrip("_").split(".")[0]
print("PARTS", len(PT.objects), sorted({b for b in names} ^ {o.name for o in PT.objects}))

font = D.fonts.load(str(Path(bpy.utils.system_resource("DATAFILES")) / "fonts" / "Inter.woff2"))
for ch in "ABCDEFGHILMNPRSTUVWY":
    cu = D.curves.new("L", "FONT")
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y = ch, font, 1.0, "CENTER", "CENTER"
    cu.extrude, cu.offset, cu.resolution_u = .03, .012, 5
    t = O.new("L", cu)
    PT.objects.link(t)
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    O.remove(t)
    xs = [v.co.x for v in me.vertices]
    me.transform(Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Translation((-(min(xs) + max(xs)) / 2, 0, 0)))   # stands up, faces the typist
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear()
    me.materials.append(mat("LCG09_line", *LOOK["line"]))
    o = new("letter_" + ch, me, PT)
    o["w"] = max(xs) - min(xs)
    me.name = o.name

# hills with a valley for the path (up arrow)
noise.seed_set(4)
nx, ny, W, H = 44, 34, 1.9, 1.4
path = lambda y: .42 * sin(y * 3.1 + .5) * (1 - abs(y) * .35)


def ground(x, y):
    edge = min(1, (W / 2 - abs(x)) * 7, (H / 2 - abs(y)) * 7)
    hill = max(0, noise.noise(Vector((x * 1.7, y * 1.7, 3))) * .3 + .1 + .16 * max(0, y))
    valley = min(1, abs(x - path(y)) / .3)
    return max(0, hill * (.12 + .88 * valley ** 1.4)) * max(0, edge) + .03


vs = [(W * (i / (nx - 1) - .5), H * (j / (ny - 1) - .5), 0) for j in range(ny) for i in range(nx)]
vs = [(x, y, ground(x, y)) for x, y, _ in vs]
fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
low = len(vs)
vs += [(vs[i][0], vs[i][1], -.05) for i in rim]
fs += [(rim[a], low + a, low + (a + 1) % len(rim), rim[(a + 1) % len(rim)]) for a in range(len(rim))]
me = D.meshes.new("land__leaf")
me.from_pydata(vs, [], fs)
me.validate()
me.shade_flat()
me.materials.append(mat("LCG09_leaf", *LOOK["leaf"]))
new("land__leaf", me, PT)
trail = [[round(path(y), 3), round(ground(path(y), y) + .02, 3), round(-y, 3)] for y in [-.66 + 1.12 * i / 40 for i in range(41)]]
rnd = random.Random(12)
trees = []
while len(trees) < 26:
    x, y = rnd.uniform(-.86, .86), rnd.uniform(-.6, .6)
    if abs(x - path(y)) > .2:
        trees.append([round(x, 3), round(ground(x, y) - .01, 3), round(-y, 3), round(rnd.uniform(.6, 1.15), 2)])

# spring under the Enter key, one unit high
cu = D.curves.new("spring", "CURVE")
cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .014, 2
sp = cu.splines.new("POLY")
sp.points.add(159)
for i, p in enumerate(sp.points):
    a = i / 159
    p.co = (.13 * cos(a * 2 * pi * 7), .13 * sin(a * 2 * pi * 7), a, 1)
t = O.new("s", cu)
PT.objects.link(t)
bpy.context.view_layer.update()
me = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
O.remove(t)
me.materials.clear()
me.materials.append(mat("LCG09_metal", *LOOK["metal"]))
me.name = "spring__metal"
new("spring__metal", me, PT)

S["land"] = {"trail": trail, "trees": trees}
S["letters"] = {o.name[7:]: round(o["w"], 3) for o in PT.objects if o.name.startswith("letter_") and "w" in o}
(OUT.parent / "story.json").parent.mkdir(parents=True, exist_ok=True)
(HERE / "story_web.json").write_text(json.dumps(S, separators=(",", ":")), encoding="utf-8")

for o in source:
    O.remove(o)
for o in [o for o in O if o.type == "EMPTY"]:
    O.remove(o)
OUT.mkdir(parents=True, exist_ok=True)
for coll, file in ((KB, "keyboard.glb"), (PT, "parts.glb")):
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / file), export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_texcoords=True,
                              export_draco_mesh_compression_enable=True, export_draco_position_quantization=16, export_draco_normal_quantization=10, export_draco_texcoord_quantization=16)
    print("GLB", file, (OUT / file).stat().st_size, "objects", len(coll.objects), "tris", sum(len(p.vertices) - 2 for o in coll.objects for p in o.data.polygons))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
print("SAVED", BLEND)
