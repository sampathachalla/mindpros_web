"""AST-009 router internals: import the Sculta GLB, check fit and overlaps, save a .blend, render previews.

blender -b --factory-startup --python-exit-code 3 -P router_internals.py -- --version 1
Never overwrites a .blend: use a new --version. The master workstation file is not opened or changed.
"""
import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--version", type=int, required=True)
ap.add_argument("--shell", default="AST-009_v007.glb")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
V = f"v{a.version:03d}"
ROOT = Path(__file__).resolve().parents[2]
BLEND = ROOT / "04_Blender" / f"AST-009_internals_{V}.blend"
PREV = ROOT / "08_Previews" / "Geometry"
if BLEND.exists():
    raise SystemExit(f"{BLEND} exists: use a new version")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30


def load(path, prefix):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    out = {}
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            m = o.matrix_world.copy()
            o.parent = None
            o.data.transform(m)
            o.matrix_world = Matrix()
            name = o.name.split(".")[0]
            o.name = prefix + name
            out[name] = o
    for o in set(bpy.data.objects) - before:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return out


parts = load(ROOT / "02_Sculta" / "Exports" / f"AST-009_internals_{V}.glb", "AST_009_")
shell = load(ROOT / "02_Sculta" / "Exports" / a.shell, "REF_")

# ---- fit: vertices in the panel frame (millimetres) against the v007 body with a 2 mm wall
to_panel = Matrix.Rotation(math.radians(6), 4, "X") @ Matrix.Translation((0, 22.6, -5))
if abs(sum((to_panel.to_3x3() @ Vector((0, -math.sin(math.radians(6)), 0))))) > 2:
    raise SystemExit("bad frame")
fit = {}
for n, o in parts.items():
    pts = [to_panel @ (v.co * 1000) for v in o.data.vertices]
    rear = min((24 if p.z <= 26 else 24 - 13.5 * (p.z - 26) / 192) - 2 - p.y for p in pts)
    fit[n] = {"front_mm": round(min(p.y for p in pts) - 2.1, 2), "rear_mm": round(rear, 2),
              "side_mm": round(63.6 - max(abs(p.x) for p in pts), 2),
              "z_mm": [round(min(p.z for p in pts), 1), round(max(p.z for p in pts), 1)]}
through_wall = {"int_lan_jacks", "int_power_jack"}  # ports pass through the rear wall on purpose
bad_fit = [n for n, f in fit.items() if f["front_mm"] < -0.02 or f["side_mm"] < 0 or f["z_mm"][0] < 2
           or f["z_mm"][1] > 216 or (f["rear_mm"] < 0 and n not in through_wall)]

# ---- overlaps: shared volume of each pair whose boxes meet (touching faces give about zero)


def box(o):
    c = [v.co for v in o.data.vertices]
    return [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]


def shared(x, y):
    m = x.modifiers.new("t", "BOOLEAN")
    m.operation, m.object, m.solver = "INTERSECT", y, "EXACT"
    bpy.context.view_layer.update()
    e = x.evaluated_get(bpy.context.evaluated_depsgraph_get())
    b = bmesh.new()
    b.from_mesh(e.to_mesh())
    vol = abs(b.calc_volume()) * 1e9
    b.free()
    e.to_mesh_clear()
    x.modifiers.remove(m)
    return vol


boxes = {n: box(o) for n, o in parts.items()}
overlaps = {}
for x, y in itertools.combinations(sorted(parts), 2):
    (l1, h1), (l2, h2) = boxes[x], boxes[y]
    if all(l1[i] < h2[i] and l2[i] < h1[i] for i in range(3)):
        vol = shared(parts[x], parts[y])
        if vol > 0.05:
            overlaps[f"{x} / {y}"] = round(vol, 2)

report = {"version": V, "parts": len(parts), "bad_fit": bad_fit, "overlaps_mm3": overlaps, "fit": fit}
(ROOT / "08_Previews" / "Geometry" / f"AST-009_internals_{V}_check.json").write_text(json.dumps(report, indent=1))
print("CHECK", json.dumps({k: report[k] for k in ("parts", "bad_fit", "overlaps_mm3")}))

# ---- finish: small bevel, one root, solid shell kept only as a hidden size reference
root = bpy.data.objects.new("AST_009_Internals", None)
scene.collection.objects.link(root)
for n, o in parts.items():
    o.parent = root
    if n not in ("int_coax", "int_light_pipe", "int_antenna_traces", "int_smd_parts", "int_lan_pins"):
        m = o.modifiers.new("Edge", "BEVEL")
        m.width, m.segments, m.limit_method = 0.00015, 2, "ANGLE"
for o in shell.values():
    o.parent = root
    o.hide_render = True
    o.hide_set(True)

# ---- lights, cameras, EEVEE previews (development look only)
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background") or world.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value = (0.05, 0.055, 0.065, 1)
bg.inputs[1].default_value = 1.0
centre = Vector((0, -0.002, 0.115))


def aim(o, loc, target):
    o.location = loc
    o.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


for loc, power, size in (((-0.35, -0.45, 0.5), 7, 0.3), ((0.45, -0.3, 0.25), 3, 0.25), ((0.1, 0.45, 0.45), 6, 0.3)):
    ld = bpy.data.lights.new("Preview", "AREA")
    ld.energy, ld.size = power, size
    lo = bpy.data.objects.new("Preview_Light", ld)
    scene.collection.objects.link(lo)
    aim(lo, loc, centre)
cam = bpy.data.objects.new("CAM_Preview", bpy.data.cameras.new("CAM_Preview"))
cam.data.lens = 70
cam.data.clip_start = 0.01
scene.collection.objects.link(cam)
scene.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), relative_remap=True)

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1000, 1100


def shot(name, loc, target=centre):
    aim(cam, loc, target)
    scene.render.filepath = str(PREV / f"AST-009_internals_{V}_{name}.png")
    bpy.ops.render.render(write_still=True)


shot("front", (-0.17, -0.62, 0.2))
shot("rear", (0.25, 0.6, 0.17))
# exploded along the panel's own front-to-back axis (render only, not saved)
n = Matrix.Rotation(math.radians(-6), 3, "X") @ Vector((0, -1, 0))
steps = {"int_heatsink": 70, "int_thermal_pad": 45, "int_heatsink_posts": 25, "int_radio_shields": 35, "int_antenna_traces": 40,
         "int_antenna_boards": 40, "int_coax": 40, "int_antenna_carrier": 18, "int_light_pipe": 35, "int_screws": 55,
         "int_lan_jacks": -30, "int_power_jack": -30, "int_lan_pins": -30, "int_soc": 12, "int_memory": 12}
for k, d in steps.items():
    parts[k].location = n * d / 1000
shot("exploded", (-0.5, -0.62, 0.27), centre + n * 0.02)
print("DONE", BLEND)
