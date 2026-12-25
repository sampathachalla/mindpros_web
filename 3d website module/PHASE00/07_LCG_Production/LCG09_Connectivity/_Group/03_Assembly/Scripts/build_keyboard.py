"""LCG09 keyboard: the approved desk keyboard (AST-006) with five printed symbols in place of five labels. The master is only read. No render.
blender -b --factory-startup --python-exit-code 3 -P build_keyboard.py -- [v001] [symbols v001]
Every keycap keeps its own origin; its label or symbol and its switch stem are its children, so moving the cap presses the key."""
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parents[1]
MASTER = r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend"
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V, SYM = (arg + ["v001", "v001"][len(arg):])[:2]
OUT = HERE / f"LCG09_keyboard_{V}.blend"
KEYS = {"globe": "LCMD", "phone": "F5", "mail": "F6", "government": "F7", "talent": "F8"}
FIT = {}                                     # symbol: (scale, x, y in mm on the key)
if V >= "v003":                              # scene guide of 2026-12-25: spacebar, F1 to F4, and an arrow on Enter
    KEYS = {"globe": "SPACE", "phone": "F1", "mail": "F2", "government": "F3", "talent": "F4", "enter": "ENTER"}
    FIT = {**{k: (.74, 0, -2.3) for k in ("phone", "mail", "government", "talent")}, "enter": (1, 0, 0)}
MM, PROUD, STEP = 0.001, 0.02, 0.90          # metres per mm; mm above the cap surface; longest edge, mm
if OUT.exists():
    sys.exit(f"{OUT.name} exists: use a new version")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.unit_settings.system, sc.unit_settings.length_unit = "METRIC", "MILLIMETERS"
with bpy.data.libraries.load(MASTER, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("AST_006_")]
col = bpy.data.collections.new("LCG09_KEYBOARD")
sc.collection.children.link(col)
O = bpy.data.objects
for o in [o for o in O if o.name.startswith("AST_006_")]:
    col.objects.link(o)
root = O["AST_006_Keyboard"]
for o in [o for o in O if o.name not in col.objects]:             # helpers pulled in with the copy
    print("DROPPED", o.name)
    O.remove(o)
root.parent = None
root.location, root["mp_source"] = (0, 0, 0), MASTER
bpy.context.view_layer.update()

# LCG09's own label materials, so the labels can light up without touching the shared ones
own = {}
for o in [o for o in O if o.name.startswith("AST_006_Legend_")]:
    for s in o.material_slots:
        s.link = "DATA"
    for i, m in enumerate(o.data.materials):
        if m.name.startswith("LCG09_"):
            continue
        if m.name not in own:
            own[m.name] = m.copy()
            own[m.name].name = "LCG09_" + m.name.replace("MP_", "")
        o.data.materials[i] = own[m.name]
ink = next(m for n, m in own.items() if "Ink_Light" in n).copy()
ink.name = "LCG09_Key_Symbol"

before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HERE / "Sculta" / "Exports" / f"KEY-01_symbols_{SYM}.glb"))
new = [o for o in O if o not in before]
parts = {}
for o in new:
    if o.type == "MESH":
        name = next(k for k in KEYS if k in o.name.lower() or k in o.data.name.lower())
        me = o.data.copy()
        me.transform(o.matrix_world)
        parts[name] = me
for o in new:
    O.remove(o)
assert set(parts) == set(KEYS), sorted(parts)

for name, kid in KEYS.items():
    cap, old, me = O["AST_006_Keycap_" + kid], O.get("AST_006_Legend_" + kid), parts[name]
    k, dx, dy = FIT.get(name, (1, 0, 0))
    me.transform(Matrix.Translation((dx * MM, dy * MM, 0)) @ Matrix.Diagonal((k, k, 1, 1)))
    size = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
    assert 4 * MM < size[0] < 9 * MM and size[2] < MM, (name, size)     # metres, thin side up
    if old:
        O.remove(old)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context="FACES")   # the underside is never seen
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(6):                                            # short edges, so the symbol can follow the curved top
        long = [e for e in bm.edges if e.calc_length() > STEP * MM]
        if not long:
            break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    miss = 0
    for v in bm.verts:
        hit, at, _, _ = cap.ray_cast(Vector((v.co.x, v.co.y, 0.03)), Vector((0, 0, -1)))
        miss += not hit
        v.co.z += (at.z if hit else 0.0091) + PROUD * MM
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(ink)
    me.shade_flat()
    me.name = f"KEY-01_{name}_{SYM}"
    s = O.new("LCG09_Symbol_" + name, me)
    s.parent = cap
    s["lcg09_key"] = "K_" + kid
    col.objects.link(s)
    top = [v.co.z / MM for v in me.vertices]
    print("SYMBOL", name, "on", kid, "tris", len(me.polygons), "missed", miss, "z mm", round(min(top), 2), round(max(top), 2))
    assert not miss, name

for o in [o for o in O if o.name.startswith("AST_006_Stem_")]:    # stems travel with their cap
    cap = O["AST_006_Keycap_" + o.name[13:]]
    w = o.matrix_world.copy()
    o.parent = cap
    o.matrix_parent_inverse = cap.matrix_world.inverted()
    o.matrix_basis = w
bpy.context.view_layer.update()

caps = [o for o in O if o.name.startswith("AST_006_Keycap_")]
labels = [o for o in O if o.name.startswith("AST_006_Legend_")]
print("CHECK caps", len(caps), "labels", len(labels), "symbols", len(KEYS), "materials", sorted(m.name for m in bpy.data.materials if m.users))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
print("SAVED", OUT)
