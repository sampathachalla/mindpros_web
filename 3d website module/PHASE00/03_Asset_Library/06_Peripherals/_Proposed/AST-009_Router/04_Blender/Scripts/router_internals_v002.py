"""AST-009 router v002: detailed internals and opening body. Import, overlap check, board wiring, materials, previews.

blender -b --factory-startup --python-exit-code 3 -P router_internals_v002.py -- --version 2 [--check-only]
The GLB is in the PANEL FRAME (not leaned). The root AST_009_Internals carries the 6 deg lean, so each part slides out along
its own local Y (minus = towards the viewer). Never overwrites a .blend. The master workstation file is not opened or changed.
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
ap.add_argument("--check-only", action="store_true")
ap.add_argument("--skip-check", action="store_true", help="when the check runs beside this in its own process")
ap.add_argument("--build-only", action="store_true", help="save the .blend, no renders")
ap.add_argument("--shots", default="", help="render only these previews, without saving")
ap.add_argument("--samples", type=int, default=48)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
V = f"v{a.version:03d}"
ROOT = Path(__file__).resolve().parents[2]
BLEND = ROOT / "04_Blender" / f"AST-009_internals_{V}.blend"
PREV = ROOT / "08_Previews" / "Geometry"
if BLEND.exists() and not a.check_only and not a.shots:
    raise SystemExit(f"{BLEND} exists: use a new version")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30

# ================================================================== import
bpy.ops.import_scene.gltf(filepath=str(ROOT / "02_Sculta" / "Exports" / f"AST-009_internals_{V}.glb"))
parts, kind = {}, {}
for o in list(bpy.data.objects):
    if o.type == "MESH":
        m = o.matrix_world.copy()
        if o.data.users > 1:
            o.data = o.data.copy()
        o.parent = None
        o.data.transform(m)
        o.matrix_world = Matrix()
        n = o.name.split(".")[0]
        kind[n] = o.data.materials[0].name.split(".")[0]
        parts[n] = o
for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o)
for n, o in parts.items():
    o.name = o.data.name = "AST_009_" + n


# ================================================================== overlaps (shared volume of each pair)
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
overlaps, tested = {}, 0
for x, y in ([] if a.skip_check else itertools.combinations(sorted(parts), 2)):
    (l1, h1), (l2, h2) = boxes[x], boxes[y]
    if all(l1[i] < h2[i] and l2[i] < h1[i] for i in range(3)):
        tested += 1
        vol = shared(parts[x], parts[y])
        if vol > 0.05:
            overlaps[f"{x} / {y}"] = round(vol, 2)
report = {"version": V, "parts": len(parts), "pairs_tested": tested, "overlaps_mm3": overlaps}
if not a.skip_check:
    (PREV / f"AST-009_internals_{V}_check.json").write_text(json.dumps(report, indent=1))
    print("CHECK", json.dumps(report))
if a.check_only:
    sys.exit(0)

# ================================================================== materials
MATS = {  # base colour, metallic, roughness, extra
    "SHELL": ((0.70, 0.71, 0.73), 0, 0.42, {}), "FACE": ((0.72, 0.73, 0.76), 0, 0.22, {}),
    "RUBBER": ((0.012, 0.012, 0.013), 0, 0.8, {}), "PCB": ((0.006, 0.016, 0.026), 0, 0.36, {}),
    "CHIP": ((0.011, 0.011, 0.012), 0, 0.48, {}), "SUBSTRATE": ((0.012, 0.045, 0.035), 0, 0.4, {}),
    "SOLDER": ((0.66, 0.66, 0.67), 1, 0.3, {}), "NICKEL": ((0.62, 0.61, 0.59), 1, 0.27, {}),
    "CERAMIC": ((0.36, 0.23, 0.13), 0, 0.42, {}), "GOLD": ((0.9, 0.62, 0.25), 1, 0.22, {}),
    "COPPER": ((0.86, 0.42, 0.2), 1, 0.28, {}), "PLASTIC": ((0.013, 0.013, 0.014), 0, 0.45, {}),
    "FERRITE": ((0.045, 0.045, 0.048), 0, 0.62, {}), "ALUMINIUM": ((0.58, 0.6, 0.63), 1, 0.36, {}),
    "PAD": ((0.22, 0.34, 0.46), 0, 0.85, {}), "STEEL": ((0.55, 0.55, 0.56), 1, 0.24, {}),
    "CABLE": ((0.02, 0.02, 0.022), 0, 0.5, {}), "CARRIER": ((0.05, 0.052, 0.057), 0, 0.55, {}),
    "PRINT": ((0.02, 0.025, 0.06), 0, 0.4, {}), "LINK": ((0.1, 0.9, 0.3), 0, 0.3, {"glow": 2.0}),
    "LED": ((1, 1, 1), 0, 0.3, {"glow": 6.0}), "LIGHTPIPE": ((0.9, 0.93, 0.96), 0, 0.08, {"glass": 0.8}),
    "TRACE": ((0.012, 0.045, 0.07), 0, 0.3, {}), "SILK": ((0.62, 0.64, 0.66), 0, 0.6, {}),
}


def material(k):
    name = "MP_RouterInt_" + k.title()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    col, metal, rough, ex = MATS[k]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if "glow" in ex:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = ex["glow"]
    if "glass" in ex:
        b.inputs["Transmission Weight"].default_value = ex["glass"]
    m.diffuse_color = (*col, 1)
    return m


root = bpy.data.objects.new("AST_009_Internals", None)
scene.collection.objects.link(root)
root.matrix_world = Matrix.Translation((0, -0.0226, 0.005)) @ Matrix.Rotation(math.radians(-6), 4, "X")
FINE = ("ball", "lead", "contact", "coax", "trace", "small", "rear_cap", "spring", "pin", "mark", "lids", "rivet", "solder", "balls")
for n, o in parts.items():
    o.data.materials.clear()
    o.data.materials.append(material(kind[n]))
    o.parent = root
    if n.startswith("int_") and not any(f in n for f in FINE):
        m = o.modifiers.new("Edge", "BEVEL")
        m.width, m.segments, m.limit_method = 0.00012, 2, "ANGLE"
        m.harden_normals = False

# ================================================================== board wiring and print (flat, on the board skin)
MM = 0.001


class Flat:
    """Collects flat shapes on the front (y 11, faces -Y) or rear (y 12.6, faces +Y) of the board."""

    def __init__(self, rear=False, lift=0.03):
        self.bm, self.rear = bmesh.new(), rear
        self.y = 12.6 + lift if rear else 11 - lift

    def poly(self, pts):
        f = self.bm.faces.new([self.bm.verts.new((x * MM, self.y * MM, z * MM)) for x, z in pts])
        f.normal_update()
        if (f.normal.y > 0) != self.rear:
            f.normal_flip()

    def disc(self, x, z, r, n=12):
        self.poly([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)])

    def line(self, pts, w):
        """Ribbon with mitred corners."""
        P = [Vector(p) for p in pts]
        left, right = [], []
        for i, p in enumerate(P):
            d0 = (p - P[i - 1]).normalized() if i else None
            d1 = (P[i + 1] - p).normalized() if i < len(P) - 1 else None
            d = ((d0 or d1) + (d1 or d0)).normalized()
            nrm = Vector((-d.y, d.x))
            k = 1 / max(0.5, nrm.dot(Vector((-(d1 or d0).y, (d1 or d0).x))))
            left.append(p + nrm * w / 2 * k)
            right.append(p - nrm * w / 2 * k)
        for i in range(len(P) - 1):
            self.poly([left[i], left[i + 1], right[i + 1], right[i]])

    def frame(self, x, z, w, h, t=0.2):
        x0, x1, z0, z1 = x - w / 2, x + w / 2, z - h / 2, z + h / 2
        for p in ([(x0, z0), (x1, z0)], [(x0, z1), (x1, z1)], [(x0, z0), (x0, z1)], [(x1, z0), (x1, z1)]):
            self.line(p, t)

    def done(self, name, k):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(material(k))
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        o.parent = root
        return o


t, g = Flat(), Flat(lift=0.045)
for s in (-1, 1):
    for i in range(14):  # processor to memory
        z = 89.2 + 0.85 * i
        jog = 0.45 * (1 if i % 2 else -1)
        t.line([(s * 9.6, z), (s * 11.5, z), (s * 12.2, z + jog * 0.6), (s * 14.6, z + jog * 0.6), (s * 15.3, z), (s * 17.5, z)], 0.28)
    for i in range(9):  # processor to radios
        x = s * (1.4 + 0.9 * i)
        t.line([(x, 104.6), (x, 109.6 - 0.37 * i), (x + s * 13, 122.6 - 0.37 * i), (x + s * 13, 125)], 0.3)
for i in range(10):  # processor to network switch
    x = -8.2 + 0.88 * i
    t.line([(x, 85.4), (x, 77.6), (x - 26, 51.6), (x - 26, 49.6)] if i < 8 else [(x, 85.4), (x, 71)], 0.3)
    if i >= 8:
        g.disc(x, 71, 0.42)
for i in range(12):  # switch to transformers
    t.line([(-34.4 + 0.8 * i, 36.5), (-34.4 + 0.8 * i, 35.8)], 0.3)
for i in range(16):  # transformers to jacks
    x = -41.9 + 1.4 * (i % 8) + 14 * (i // 8)
    t.line([(x, 24.7), (x, 23.2)], 0.5)
for x in (-36, -12, 12, 36):  # radios to antenna sockets, with a fence of ground vias
    t.line([(x, 143.1), (x, 146.4)], 0.7)
    for d in (-1.6, 1.6):
        for k in range(3):
            g.disc(x + d, 143.8 + 1.3 * k, 0.28)
for x in (20, 30, 40):  # power chain
    t.line([(x, 36.2), (x, 39.6)], 2.0)
    t.line([(x, 46.4), (x, 52.7)], 2.4)
t.line([(37.6, 17), (41, 20)], 2.2)
t.line([(46.8, 21), (46.8, 26), (44, 28.8), (20, 28.8)], 1.8)
t.line([(16.6, 58), (13, 61.6), (13, 68), (6.5, 74.5), (6.5, 81)], 1.6)
for i in range(8):  # flash fan-out to vias
    z = 51.8 + 1.2 * i
    t.line([(-43, z), (-45.4 - 1.6 * (i % 2), z)], 0.28)
    g.disc(-45.4 - 1.6 * (i % 2), z, 0.42)
for i in range(8):  # power controller fan-out
    x = 1.55 + 0.7 * i
    t.line([(x, 45.7), (x, 41.8 - 1.1 * (i % 2)), ], 0.24)
    g.disc(x, 41.8 - 1.1 * (i % 2), 0.36)
for i in range(4):  # debug lines
    t.line([(-9.81 + 2.54 * i, 31.4), (-9.81 + 2.54 * i, 35 + i), ], 0.3)
    g.disc(-9.81 + 2.54 * i, 35 + i, 0.45)
t.line([(1.2, 13), (2.9, 13)], 0.5)
for i in range(35):  # ground vias round the edge
    z = 11.5 + 4 * i
    for x in (-52.6, 52.6):
        if min(abs(z - 28), abs(z - 148)) > 4:
            g.disc(x, z, 0.38)
for i in range(26):
    x = -50 + 4 * i
    if abs(abs(x) - 50) > 4:
        g.disc(x, 150.6, 0.38)
for x, z in ((-50, 28), (50, 28), (-50, 148), (50, 148)):  # screw pads
    for k in range(24):
        c0, c1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        g.poly([(x + r * math.cos(c), z + r * math.sin(c)) for r, c in ((1.75, c0), (3.3, c0), (3.3, c1), (1.75, c1))])
for i in range(6):  # test pads
    g.disc(-44 + 2.6 * (i % 3), 70 + 2.6 * (i // 3) + 0.0, 0.7, 20)
t.done("AST_009_int_board_traces", "TRACE")
g.done("AST_009_int_board_gold", "GOLD")

s = Flat(lift=0.06)
for f in ((0, 95, 21, 21), (-22, 95, 11, 15), (22, 95, 11, 15), (-36, 56, 15, 11.4), (-30, 43, 14, 14), (4, 50, 9.6, 9.6), (-6, 30, 11.6, 3.8),
          (11.5, 31, 8, 8), (44, 20, 7.2, 3.8), (-37, 30, 13.2, 12), (-23, 30, 13.2, 12), (-22, 134, 35.4, 19.4), (22, 134, 35.4, 19.4)):
    s.frame(*f)
for x in (20, 28, 36, 44):
    s.frame(x, 56, 7.6, 7.6)
for x in (20, 30, 40):
    s.frame(x, 43, 9, 7.8)
s.done("AST_009_int_board_print", "SILK")

# rear: buses, via fields, test pads
r, rg = Flat(True), Flat(True, 0.045)
for i in range(12):
    r.line([(-10 + 0.9 * i, 86), (-10 + 0.9 * i, 74 - 0.37 * i), (-32 + 0.9 * i, 52 - 0.37 * i), (-32 + 0.9 * i, 26)], 0.32)
    r.line([(-5 + 0.9 * i, 104), (-5 + 0.9 * i, 112 + 0.37 * i), (13 + 0.9 * i, 130 + 0.37 * i), (13 + 0.9 * i, 140)], 0.32)
    rg.disc(-32 + 0.9 * i, 26 - 0.9 * (i % 2), 0.36)
    rg.disc(13 + 0.9 * i, 140 + 0.9 * (i % 2), 0.36)
for i in range(3):
    r.line([(20 + 10 * i, 32), (20 + 10 * i, 60), (14 + 6 * i, 66 + 4 * i), (14 + 6 * i, 86)], 2.6)
for i in range(60):
    rg.disc(17 + 3.0 * (i % 10), 30 + 2.4 * (i // 10), 0.34)
for i in range(35):
    z = 11.5 + 4 * i
    for x in (-52.6, 52.6):
        if min(abs(z - 28), abs(z - 148)) > 4:
            rg.disc(x, z, 0.38)
for i in range(8):
    rg.disc(-44 + 4 * i, 125, 1.0, 20)
r.done("AST_009_int_board_rear_traces", "TRACE")
rg.done("AST_009_int_board_rear_gold", "GOLD")


def label(name, body, x, z, size, k="SILK", y=10.93, rear=False, align="CENTER"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.align_x, c.align_y = body, size * MM, align, "CENTER"
    c.materials.append(material(k))
    o = bpy.data.objects.new(name, c)
    scene.collection.objects.link(o)
    o.parent = root
    o.location = (x * MM, y * MM, z * MM)
    o.rotation_euler = (math.pi / 2, 0, math.pi if rear else 0)
    return o


label("AST_009_int_print_name", "MindPROS", -3, 22.3, 4.2)
for i, (txt, x, z) in enumerate((("U1", -12.5, 106.8), ("U2", -26, 103.8), ("U3", 18, 103.8), ("U4", -36, 48.8), ("U5", -30, 51.2),
                                 ("U6", 4, 57.9), ("J1", -48.5, 12), ("J2", 40, 12), ("J3", -13.6, 30), ("L1", 24.9, 47.8), ("L2", 34.9, 47.8),
                                 ("L3", 44.9, 47.8), ("F1", 49, 20), ("D1", 0, 10.6))):
    label(f"AST_009_int_print_ref_{i:02d}", txt, x, z, 1.7)
label("AST_009_int_print_lid", "MindPROS", 0, 96.4, 2.2, "CHIP", 9.57)
label("AST_009_int_print_lid2", "CORE", 0, 93.4, 1.5, "CHIP", 9.57)
for i, x in enumerate((-22, 22)):
    label(f"AST_009_int_print_ram{i}", "MEMORY", x, 94, 1.3, "SILK", 9.97)
label("AST_009_int_print_switch", "NETWORK", -30, 42.4, 1.5, "SILK", 9.72)
label("AST_009_int_print_flash", "STORAGE", -36, 55, 1.6, "SILK", 9.62)
label("AST_009_int_print_rear", "MindPROS", -30, 112, 7, "SILK", 12.67, True)

# ================================================================== development light and cameras
world = bpy.data.worlds.new("Preview_World")
scene.world = world
world.use_nodes = True
bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
bg.inputs[0].default_value = (0.018, 0.021, 0.028, 1)


def aim(o, loc, target):
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def area(name, loc, target, power, sx, sy, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", sx, sy, power, col
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.visible_camera = False
    aim(o, loc, target)


C = (0, -0.01, 0.115)
area("Preview_Key", (-0.45, -0.45, 0.55), C, 9, 0.35, 0.5)
area("Preview_Strip", (0.5, -0.35, 0.2), C, 4, 0.08, 0.7, (0.75, 0.86, 1))
area("Preview_Top", (0.05, -0.1, 0.75), C, 5, 0.6, 0.25)
area("Preview_Rear", (0.4, 0.55, 0.45), C, 9, 0.4, 0.5)
cam = bpy.data.objects.new("CAM_Preview", bpy.data.cameras.new("CAM_Preview"))
cam.data.clip_start = 0.01
scene.collection.objects.link(cam)
scene.camera = cam
aim(cam, (-0.2, -0.75, 0.2), C)
cam.data.lens = 85

scene.render.engine = "CYCLES"
bpy.ops.preferences.addon_enable(module="cycles")
cp = bpy.context.preferences.addons["cycles"].preferences
try:
    cp.compute_device_type = "OPTIX"
    cp.get_devices()
    for d in cp.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
except TypeError:
    print("OptiX not available: CPU")
scene.cycles.samples, scene.cycles.use_denoising = a.samples, True
scene.render.resolution_x, scene.render.resolution_y = 1280, 1280
if not a.shots:
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), relative_remap=True)
    print("SAVED", BLEND)
if a.build_only:
    sys.exit(0)

# ================================================================== previews (poses below are not saved)
SHELL = [n for n in parts if n.startswith("shell_")]


def shot(name, loc, target, lens, hide=()):
    if a.shots and name not in a.shots.split(","):
        return
    for n in parts:
        parts[n].hide_render = n in hide
    cam.data.lens = lens
    aim(cam, loc, target)
    scene.render.filepath = str(PREV / f"AST-009_internals_{V}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


shot("front", (-0.17, -0.78, 0.2), (0, -0.005, 0.112), 100, SHELL)
shot("rear", (0.26, 0.74, 0.2), (0, -0.005, 0.112), 100, SHELL)
shot("macro_ports", (-0.13, -0.27, 0.12), (-0.018, -0.012, 0.045), 85, SHELL)
COOL = [n for n in parts if any(k in n for k in ("heatsink", "push_pin", "thermal_pad"))]
shot("macro_processor", (-0.1, -0.26, 0.19), (0, 0, 0.115), 80, SHELL + COOL + ["int_radio_shield_lids"])
shot("rear_body", (0.3, 0.72, 0.24), (0, 0, 0.108), 90)
OUT = {"shell_front_panel": -150, "heatsink": -85, "push_pin": -112, "spacers": -40, "thermal_pad": -55, "radio_shield_lids": -40,
       "light_pipe": -45, "carrier_screws": -95, "antenna_rivets": -78, "antenna_traces": -62, "antenna_solder": -62, "antenna_boards": -62,
       "coax_plugs": -48, "coax": -62, "antenna_carrier": -25, "board_screws": -60, "soc_lid": -22, "shell_rear": 85, "shell_stand": 85,
       "shell_kick": 110, "shell_rubber": 85, "reset": 0}
for n, o in parts.items():
    for k, d in OUT.items():
        if k in n and "coax_sockets" not in n:
            o.location = (0, d * MM, 0)
            break
shot("exploded", (-0.75, -0.62, 0.36), (0, -0.045, 0.108), 72)
print("DONE")
