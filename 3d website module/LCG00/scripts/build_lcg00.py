"""LCG00: the desk with the parts of all eight items lying on it, and the opening and closing scene of every item.
Base scene for LCG01 to LCG09.

  blender -b LCG01_LCG02_one_film_v002.blend --factory-startup -P build_lcg00.py -- DESK.json OUT.blend
DESK.json comes from desk_values.py. The source files are only read. Nothing is rendered.

Every item has two scenes, marked on the timeline (LCGnn_...):
  OPEN      opening scene of the LCG: the parts of the item lift off the desk into a turning circle
  OPEN_END  last picture of the opening; the LCG's own content comes here
  CLOSE     closing scene of the LCG: the circle turns on, the parts leave it one by one and build the item
  BUILT     the item is whole, turns round once and its light comes on
  ON_DESK   it has landed; the camera goes back to the whole desk, which is the first picture of the next LCG
On the desk the items before are whole, the items after are still in parts.
ITEM_* empties carry a whole item, PART_* empties one part of it."""
import json
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import small_parts as SP  # noqa: E402

DESK, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
desk = json.load(open(DESK))
MODULE = Path(__file__).resolve().parents[2]
MONITOR = MODULE / "LCG07/blend/Monitor_parts_v002.blend"
ROUTER = MODULE / "PHASE00/03_Asset_Library/06_Peripherals/_Proposed/AST-009_Router/04_Blender/AST-009_internals_v002.blend"
FILM34 = MODULE / "PHASE00/07_LCG_Production/LCG03_Capabilities/_Group/03_Assembly/Film/Parts"
D, S = bpy.data, bpy.context.scene

# ---------------------------------------------------------------- timing (frames, 30 a second)
FPS, INTRO, LENGTH = 30, 30, 435
LEAVE, FLIGHT = 34, 66               # opening: the parts leave the desk one after the other within LEAVE, each flies FLIGHT
CLOSE = 110                          # closing scene starts
FIRST, LAST, DOCK = 135, 238, 52     # closing: first and last part leave the circle, each needs DOCK to its place
BUILT, TURNED, HOME, NEXT = 290, 360, 408, 422
STEP = 3                             # a key every so many frames while a part flies
TILT, ROLL, SPEED = 40, -10, -1.3    # the circle as in LCG01: leans back, to one side; degrees a frame, clockwise
TOP, MAT_TOP = .75, .754             # desk top, desk mat
MAT = (-.437, .423, -.425, -.007)
LEAN = -12                           # degrees, panels against the wall

# ---------------------------------------------------------------- 1. the film rig goes, the desk comes back
def include(layer):
    layer.exclude = False
    for c in layer.children:
        include(c)


include(bpy.context.view_layer.layer_collection)
S.camera = None
for ob in list(S.collection.objects) + list(D.collections["LCG01_CIRCLE_RIG"].objects):
    if not ob.name.startswith("LGT_Card_"):
        D.objects.remove(ob, do_unlink=True)
D.collections.remove(D.collections["LCG01_CIRCLE_RIG"])
for m in list(S.timeline_markers):
    S.timeline_markers.remove(m)
animated = []                        # (material, node, socket index or "out")
for m in D.materials:
    nt = m.node_tree
    if m.library or not nt or not nt.animation_data:
        continue
    act = nt.animation_data.action
    if act:
        for lay in act.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for f in bag.fcurves:
                        hit = re.match(r'nodes\["(.+?)"\]\.(inputs|outputs)\[(\d+)\]', f.data_path)
                        animated.append((m.name, hit[1], int(hit[3]) if hit[2] == "inputs" else "out", f.keyframe_points[-1].co[1]))
    nt.animation_data_clear()
for name, node, i, last in animated:         # as on the desk, else as at the end of the film; the signals of the film stay off
    n = D.materials[name].node_tree.nodes[node]
    k = n.outputs[0] if i == "out" else n.inputs[i]
    v = desk["nodes"].get(f"{name}|{node}|{i}")
    k.default_value = v if v is not None else (0, 0, 0) if not isinstance(k.default_value, float) else 0 if name.startswith("FILM_") else last
for ob in S.objects:
    ob.animation_data_clear()
    if ob.data and ob.data.library is None and hasattr(ob.data, "animation_data_clear"):
        ob.data.animation_data_clear()
    if ob.name in desk["energy"] and ob.name != "LGT_Router_Card":
        ob.data.energy = desk["energy"][ob.name]
for a in list(D.actions):
    if a.library is None:
        D.actions.remove(a)
bpy.context.view_layer.update()
for ob in S.objects:                 # what the film turned: fans, the latch of the processor
    if ob.name in desk["world"] and re.search("rotor|__lever|__load_plate", ob.name):
        ob.matrix_world = Matrix(desk["world"][ob.name])
bpy.context.view_layer.update()

LCG00 = D.collections.new("LCG00")
S.collection.children.link(LCG00)
COLS = {}


def col(item):
    if item not in COLS:
        COLS[item] = D.collections.new("LCG00_" + item)
        LCG00.children.link(COLS[item])
    return COLS[item]


def add(name, data, item, matrix):
    ob = D.objects.new(name, data)
    col(item).objects.link(ob)
    ob.matrix_world = matrix
    return ob


O = D.objects
world = {ob.name: ob.matrix_world.copy() for ob in S.objects}
H = {k: world[v] for k, v in {
    "PC": "AST_002_PC_Tower", "CODEX": "AST_003_Codex_Micro", "SPARK": "AST_004_DGX_Spark", "PRODUCTS": "AST_005_Panel",
    "ROUTER": "AST_009_Router", "GOVERNMENT": "AST_007_Panel", "WEBCAM": "AST_008_Webcam", "KEYBOARD": "AST_006_Keyboard"}.items()}

# ---------------------------------------------------------------- 2. the inside of the devices
def load(path, kind, pick):
    with D.libraries.load(str(path)) as (src, dst):
        setattr(dst, kind, [n for n in getattr(src, kind) if pick(n)])
    return getattr(dst, kind)


def basis(x, y, z, at=(0, 0, 0)):
    return Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4()


def normal(ob):
    p = max(ob.data.polygons, key=lambda p: p.area)
    return (ob.matrix_world.to_3x3() @ p.normal).normalized()


# monitors: the 16 layers of LCG07, once for each monitor
temp = D.collections.new("temp")
S.collection.children.link(temp)
layers = load(MONITOR, "objects", lambda n: n.startswith("DSP-002__"))
for ob in layers:
    temp.objects.link(ob)
S.frame_set(1)
bpy.context.view_layer.update()
root = next(o for o in layers if o.name.startswith("DSP-002__root"))
assert abs(root.get("apart", 0)) < 1e-6, "monitor layers are not closed"
DSP = {"PRODUCTS": {}, "GOVERNMENT": {}}
flat = [(ob, ob.matrix_world.copy(), re.search(r"L\d\d_\w+", ob.parent.name)[0]) for ob in layers if ob.type == "MESH"]
for item in DSP:
    for ob, m, layer in flat:
        new = add(f"{item[:3]}_{ob.name[9:]}", ob.data, item, H[item] @ m)
        for mod in ob.modifiers:
            c = new.modifiers.new(mod.name, mod.type)
            for p in mod.bl_rna.properties:
                if not p.is_readonly and p.identifier not in ("name", "type"):
                    try:
                        setattr(c, p.identifier, getattr(mod, p.identifier))
                    except (AttributeError, TypeError):
                        pass
        DSP[item].setdefault(layer, []).append(new)
for ob in layers:
    D.objects.remove(ob, do_unlink=True)

# router: board, heat sink and antennas, seen from the front as in its own file, turned like the router on the desk
ints = load(ROUTER, "objects", lambda n: n == "AST_009_Internals" or "_int_" in n)
for ob in ints:
    temp.objects.link(ob)
bpy.context.view_layer.update()
root = O["AST_009_Internals"]
body = O["AST_009_router_body"]
y = -normal(O["AST_009_router_face"])
z = (Vector((0, 0, 1)) - y * y.z).normalized()
turn = basis(y.cross(z), y, z)
P = [turn.inverted() @ (body.matrix_world @ v.co) for v in body.data.vertices]
at = turn @ Vector(((min(p.x for p in P) + max(p.x for p in P)) / 2, min(p.y for p in P), min(p.z for p in P)))
place = Matrix.Translation(at) @ turn
back = root.matrix_world.inverted()
RINT = []
for ob in ints:
    if ob.type == "MESH":
        m = place @ back @ ob.matrix_world
        ob.parent = None
        temp.objects.unlink(ob)
        col("ROUTER").objects.link(ob)
        ob.matrix_world = m
        RINT.append(ob.name)
D.objects.remove(root, do_unlink=True)
S.collection.children.unlink(temp)
D.collections.remove(temp)

# boards, chip and fan of the LCG03 and LCG04 film for the small devices (they have only plain slabs inside)
board, rotor = [next(m for m in load(FILM34 / "LCG0304_more_parts_v001.blend", "meshes", lambda n, w=w: n == w)) for w in ("PCB_product", "FAN_rotor")]


def pcb(name, item, at, up=(0, 0, 1), x=(1, 0, 0), scale=(.3, .3, .3), mesh=None):
    up, x = Vector(up).normalized(), Vector(x).normalized()
    return add(name, mesh or board, item, basis(x, up.cross(x), up, at) @ Matrix.Diagonal((*scale, 1)))


for w in ("SMD_cer", "SMD_res", "SMD_ic4", "SMD_ic5", "SMD_ic8"):
    load(FILM34 / "LCG0304_more_parts_v001.blend", "meshes", lambda n, w=w: n == w)
SP.mats()
c = H["CODEX"].translation
at = lambda n: (Vector(sum((world[n] @ Vector(q) for q in O[n].bound_box), Vector()) / 8) - c)
keys = [(at(o.name).x, at(o.name).y, o.dimensions.x) for o in sorted(S.objects, key=lambda o: o.name) if o.name.startswith("AST_003_Switch_")]
add("CODEX_board", SP.codex(keys, at("AST_003_codex_knob")[:2], at("AST_003_codex_joystick_base")[:2]), "CODEX", Matrix.Translation(c + Vector((0, 0, .0146))))
O["AST_003_codex_controller"].hide_render = O["AST_003_codex_controller"].hide_viewport = True      # a plain slab, replaced by the board above
c = H["SPARK"].translation
SPARK, CAM = SP.spark(), SP.webcam()
for n, items in SPARK.items():
    for me, place in items:
        q = [Vector(v.co) + Vector(place) for v in me.vertices]
        assert max(abs(v.x) for v in q) < .0735 and min(v.y for v in q) > -.0635 and max(v.y for v in q) < .0725 and min(v.z for v in q) > .003 and max(v.z for v in q) < .0465, ("not inside the Spark", n)
        add("SPARK_" + n, me, "SPARK", Matrix.Translation(c + Vector(place)))
c = H["WEBCAM"].translation
for n, (me, y, *xz) in CAM.items():
    x, z = xz or (0, 0)
    assert max(math.hypot(v.co.x + x, v.co.y + z) for v in me.vertices) < .0305, ("not inside the webcam", n)
    add("WEBCAM_" + n, me, "WEBCAM", basis((1, 0, 0), (0, 0, 1), (0, -1, 0), c + Vector((x, y, .044 + z))))
for n in ("AST_004_spark_concept_board", "AST_004_spark_concept_soc", "AST_004_spark_concept_heatsink", "AST_004_spark_concept_io_block"):
    O[n].hide_render = O[n].hide_viewport = True       # plain boxes, replaced by the parts above
c = (O["AST_006_kb_pcb"].matrix_world @ (sum((Vector(q) for q in O["AST_006_kb_pcb"].bound_box), Vector()) / 8))
up = normal(O["AST_006_kb_pcb"])
for i, dx in enumerate((-.104, .104)):
    pcb(f"KEYBOARD_board_{i}", "KEYBOARD", c + Vector((dx, 0, 0)) + up * .001, up=up, scale=(.8, .74, .4))
c = world["AST_010_Mouse"].translation
pcb("MOUSE_board", "KEYBOARD", c + Vector((0, .004, .005)), scale=(.2, .2, .2), x=(0, 1, 0))
bpy.context.view_layer.update()

# ---------------------------------------------------------------- 3. which objects make a part
PARTS = {}                           # (item, part): {"obs", "apart", "group"}


def part(item, name, obs, apart, group=None):
    obs = [O[o] if isinstance(o, str) else o for o in obs]
    assert obs, (item, name)
    PARTS[item, name] = {"obs": obs, "apart": Vector(apart), "group": group or name}


def like(pattern, but=None):
    return [o for o in S.objects if o.type in ("MESH", "FONT", "CURVE") and re.match(pattern, o.name) and not (but and re.match(but, o.name)) and not o.hide_render]


pc = {k: list(D.collections["PC_" + k].all_objects) for k in (
    "case", "case_rear", "case_tray", "case_front", "case_roof", "case_side", "case_screen", "glass_left", "glass_front", "glass_corner",
    "motherboard", "processor", "memory_A2", "memory_B2", "radiator", "fans_front", "pump", "hoses", "power_supply", "graphics_card", "cables")}
for a, b, n in (("case", "case_roof", "AST_002_case_pins"), ("case_tray", "bracket", "AST_002_gpu_riser"), ("case_tray", "support", "AST_002_gpu_support")):
    pc[a].remove(O[n])
    pc.setdefault(b, []).append(O[n])
known = {o for obs in pc.values() for o in obs}
pc["motherboard"] += [o for o in D.collections["FRAME"].all_objects if o.name.startswith("HW-005") and o not in known]
APART = {   # where a part hangs, from its place in the PC (m; x = right, y = back, z = up of the PC)
    "case": (0, 0, -.20), "case_rear": (.02, .30, 0), "case_tray": (.13, 0, 0), "case_front": (.05, -.24, 0), "case_roof": (0, 0, .30),
    "case_side": (.36, 0, 0), "case_screen": (-.20, -.26, 0), "glass_left": (-.52, 0, 0), "glass_front": (.06, -.42, 0), "glass_corner": (-.32, -.36, 0),
    "motherboard": (.03, 0, 0), "processor": (-.13, 0, 0), "memory_A2": (-.10, 0, .02), "memory_B2": (-.17, 0, .02), "radiator": (-.34, 0, 0),
    "fans_front": (.02, -.13, 0), "pump": (-.23, 0, 0), "hoses": (-.30, 0, .10), "power_supply": (.24, .05, 0), "graphics_card": (-.24, 0, -.07),
    "cables": (-.36, 0, -.02), "bracket": (-.10, 0, -.13), "support": (-.12, -.05, -.13)}
for k, obs in pc.items():
    part("PC", k, obs, APART[k])

part("CODEX", "base", like(r"AST_003_codex_(base|feet|usb_c)"), (0, 0, -.045))
part("CODEX", "board", like(r"CODEX_board"), (0, 0, -.012))
part("CODEX", "plate", like(r"AST_003_codex_(dots|labels|leds|plate|plate_line|screws|smd|smd_ends|well_ring)$"), (0, 0, .018))
part("CODEX", "joystick", like(r"AST_003_codex_joystick"), (0, 0, .055))
part("CODEX", "knob", like(r"AST_003_codex_knob"), (0, 0, .06))
part("CODEX", "switches", like(r"AST_003_Switch_"), (0, 0, .04))
for i, cap in enumerate(sorted(like(r"AST_003_Keycap_"), key=lambda o: o.name)):
    part("CODEX", cap.name[8:], [cap] + [o for o in cap.children_recursive], (0, 0, .072 + .004 * (i % 3)), "keycaps")

part("SPARK", "chassis", like(r"AST_004_spark_(chassis|feet|side_screws)"), (0, 0, -.055))
part("SPARK", "rear", like(r"AST_004_spark_(port|ports|power_button|rear_panel)"), (0, .07, -.03))
part("SPARK", "front", like(r"AST_004_spark_(fins|front_frame|grille|led|mark|plate|recess|vent)"), (0, -.08, -.03))
for n, z in {"shield": .050, "board": .054, "chip": .060, "memory": .058, "storage": .062, "network": .062, "cold_plate": .068, "fins": .078, "fan_0": .074, "fan_1": .074,
             "screw_0": .110, "screw_1": .110, "screw_2": .110, "screw_3": .110}.items():      # all go in from above
    part("SPARK", n, like(rf"SPARK_{n}$"), (0, 0, z))
part("SPARK", "cover", like(r"AST_004_spark_cover"), (0, 0, .095))

LAYERS = {  # layer: part, place apart (out of the back), lies on the desk with
    "L01_glass": ("glass", -.27, None), "L02_panel": ("panel", -.18, None), "L05_frame": ("frame", -.10, None), "L03_graphite": ("graphite", -.04, None),
    "L04_heat": ("heat_plate", .02, "chassis"), "L06_source": ("source_boards", .05, "chassis"), "L11_sound": ("speakers", .08, "chassis"),
    "L07_main": ("main_board", .11, "chassis"), "L09_tcon": ("panel_board", .11, "chassis"), "L10_power": ("power_board", .11, "chassis"),
    "L08_ports": ("ports", .15, "chassis"), "L16_heatsink": ("heatsink", .17, "chassis"),
    "L12_mount": ("mount", .20, "back"), "L13_light": ("light", .23, "back"), "L14_shell": ("shell", .29, "back"), "L15_ring": ("ring", .37, "back")}
for item in DSP:
    for layer, (name, y, group) in LAYERS.items():
        part(item, name, DSP[item][layer], (0, y, 0), group)
FINISHED = {"PRODUCTS": like(r"AST_005_(Screen|dsp_)"), "GOVERNMENT": like(r"AST_007_(Screen|dsp_)")}   # the approved monitors

ry = turn.to_3x3().col[1]            # back of the router
rl = H["ROUTER"].to_3x3().inverted() @ ry
part("ROUTER", "body", like(r"AST_009_router_(body|port)"), rl * .07)
part("ROUTER", "face", like(r"AST_009_router_(face|led|mark|seam)"), -rl * .10)
INSIDE = {"carrier": (r"antenna_carrier|carrier_screws", -.030, None), "antennas": (r"antenna_(boards|rivets|solder|traces)", -.045, None), "cables": (r"coax(_plugs)?$", -.055, "antennas"),
          "shields": (r"radio_shield", -.040, None), "heatsink": (r"heatsink|thermal_pad", -.050, None), "pins": (r"push_pin|board_screws", -.075, "board"), "board": (r"", 0, None)}
left = list(RINT)
for n, (pattern, far_, group) in INSIDE.items():
    mine = [o for o in left if re.match(pattern, o.split("_int_")[1])]
    left = [o for o in left if o not in mine]
    part("ROUTER", n, mine, rl * far_, group)
part("ROUTER", "kickstand", like(r"AST_009_router_kickstand"), rl * .13)
part("ROUTER", "stand", like(r"AST_009_router_stand"), (0, 0, -.07))

part("WEBCAM", "shell", like(r"AST_008_cam_(shell|lip|slider|vents)"), (0, .05, 0))
for n, y in {"main_board": -.005, "sensor_board": -.014, "screw_0": -.022, "screw_1": -.022, "screw_2": -.022, "focus_motor": -.022, "lens_stack": -.030, "microphones": -.028}.items():
    part("WEBCAM", n, like(rf"WEBCAM_{n}$"), (0, y, 0))
part("WEBCAM", "face", like(r"AST_008_cam_(face|mic|indicator)"), (0, -.045, 0))
part("WEBCAM", "ring_outer", like(r"AST_008_cam_ring_outer"), (0, -.055, 0))
part("WEBCAM", "ring_inner", like(r"AST_008_cam_(ring_inner|coating|aperture)"), (0, -.072, 0))
part("WEBCAM", "barrel", like(r"AST_008_cam_barrel"), (0, -.092, 0))
part("WEBCAM", "lens", like(r"AST_008_cam_lens_glass"), (0, -.112, 0))
part("WEBCAM", "clip_top", like(r"AST_008_(cam_neck|clip_top|clip_hinge_caps)"), (0, 0, -.03))
part("WEBCAM", "clip_leg", like(r"AST_008_clip_leg"), (0, .02, -.055))

part("KEYBOARD", "case", like(r"AST_006_kb_(case|feet|deck)"), (0, 0, -.06))
part("KEYBOARD", "board", like(r"AST_006_kb_pcb|KEYBOARD_board"), (0, 0, -.02))
part("KEYBOARD", "plate", like(r"AST_006_(kb_plate|kb_stab|Switch)"), (0, 0, .015))
part("KEYBOARD", "knob", like(r"AST_006_kb_knob"), (0, 0, .085), "keys")
caps = like(r"AST_006_Keycap")
rows = {}
for cap in caps:
    p = H["KEYBOARD"].inverted() @ world[cap.name].translation
    rows.setdefault((p.x > .115, round(p.y / .0185)), []).append(cap)
for i, (k, obs) in enumerate(sorted(rows.items())):
    part("KEYBOARD", f"keys_{i:02}", [o for cap in obs for o in [cap, *cap.children_recursive]], (0, 0, .05 + .006 * (i % 6)), "keys")
part("KEYBOARD", "mouse_sole", like(r"AST_010_mouse_sole"), (0, 0, -.04))
part("KEYBOARD", "mouse_board", like(r"MOUSE_board"), (0, 0, -.018))
part("KEYBOARD", "mouse_shell", like(r"AST_010_mouse_(shell|led|thumb_bar)"), (0, 0, .03))
part("KEYBOARD", "mouse_buttons", like(r"AST_010_mouse_(button|mark|mode|side)"), (0, 0, .07))
part("KEYBOARD", "mouse_wheels", like(r"AST_010_mouse_(wheel|thumb_wheel)"), (0, 0, .055))

used = [o for p in PARTS.values() for o in p["obs"]]
assert len(used) == len(set(used)), [o.name for o in used if used.count(o) > 1][:9]
loose = [o.name for o in S.objects if o.type in ("MESH", "CURVE") and not o.hide_render and o not in set(used) and re.match(r"AST_00[2-9]|AST_010|HW-", o.name)
         and o not in FINISHED["PRODUCTS"] + FINISHED["GOVERNMENT"]]
assert not loose, loose[:20]

# ---------------------------------------------------------------- 4. how the parts lie on the desk
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
CORNER = Vector((1, 1, 0)).normalized()
#   (item, group): side that looks up, side that looks to the wall, x, y, lies on (group or height), leans
LIE = {
    ("PC", "case"): (Z, Y, .640, .095, None), ("PC", "radiator"): (-Z, Y, .570, .095, .804), ("PC", "fans_front"): (-Y, Z, .712, .095, .804),
    ("PC", "case_roof"): (Z, Y, .985, .095, None), ("PC", "case_rear"): (Y, Z, .985, .095, "case_roof"),
    ("PC", "cables"): (-X, Z, .985, .180, "case_rear"), ("PC", "hoses"): (-X, Z, .985, -.015, "case_rear"),
    ("PC", "motherboard"): (-X, Y, .628, -.305, None), ("PC", "graphics_card"): (-X, Z, .960, -.395, None),
    ("PC", "power_supply"): (-X, Z, .872, -.240, None), ("PC", "pump"): (-X, Z, 1.005, -.270, None), ("PC", "processor"): (-X, Z, 1.005, -.190, None),
    ("PC", "memory_A2"): (Y, Z, 1.090, -.240, None), ("PC", "memory_B2"): (Y, Z, 1.145, -.240, None), ("PC", "bracket"): (Z, Y, 1.155, -.390, None), ("PC", "support"): (Z, Y, 1.090, -.156, None),
    ("PC", "case_side"): (Z, -X, .702, .430, "lean"), ("PC", "glass_front"): (Z, Y, 1.065, .430, "lean"),
    ("PC", "case_tray"): (Z, X, .690, .390, "lean"), ("PC", "case_front"): (Z, Y, 1.030, .390, "lean"),
    ("PC", "glass_left"): (Z, X, .660, .352, "lean"), ("PC", "case_screen"): (Z, CORNER, .925, .352, "lean"), ("PC", "glass_corner"): (Z, CORNER, 1.075, .352, "lean"),
    ("CODEX", "base"): (Z, Y, -.3325, -.395, None), ("CODEX", "plate"): (Z, Y, -.3325, -.276, None), ("CODEX", "board"): (Z, Y, -.3325, -.170, None),
    ("CODEX", "keycaps"): (Z, Y, -.360, -.076, None), ("CODEX", "switches"): (Z, Y, -.360, .007, None),
    ("CODEX", "knob"): (Z, Y, -.290, -.085, None), ("CODEX", "joystick"): (Z, Y, -.290, -.045, None),
    ("SPARK", "chassis"): (Z, Y, .338, .145, None), ("SPARK", "cover"): (Z, Y, .175, .145, None), ("SPARK", "front"): (-Y, Z, .376, .250, None),
    ("SPARK", "rear"): (Y, Z, .217, .245, None), ("SPARK", "board"): (Z, Y, .018, .1280, None), ("SPARK", "shield"): (Z, Y, -.275, .1280, None),
    ("SPARK", "fins"): (Z, Y, -.167, .0920, None), ("SPARK", "cold_plate"): (Z, Y, -.167, .1540, None), ("SPARK", "memory"): (Z, Y, -.089, .0935, None),
    ("SPARK", "storage"): (Z, X, -.275, .2150, None), ("SPARK", "network"): (Z, X, -.228, .2150, None),
    ("SPARK", "screw_0"): (-Z, Y, -.082, .215, None), ("SPARK", "screw_1"): (-Z, Y, -.070, .215, None), ("SPARK", "screw_2"): (-Z, Y, -.058, .215, None), ("SPARK", "screw_3"): (-Z, Y, -.046, .215, None),
    ("SPARK", "chip"): (Z, Y, -.089, .1520, None), ("SPARK", "fan_0"): (Z, Y, -.170, .2110, None), ("SPARK", "fan_1"): (Z, Y, -.122, .2110, None),
    ("ROUTER", "body"): (-rl, None, -1.115, -.1385, None), ("ROUTER", "face"): (-rl, None, -.965, -.1385, None),
    ("ROUTER", "heatsink"): (-rl, None, -1.140, .0055, None), ("ROUTER", "shields"): (-rl, None, -1.054, .0055, None), ("ROUTER", "carrier"): (-rl, None, -.945, .0055, None), ("ROUTER", "board"): (-rl, None, -.815, -.040, None),
    ("ROUTER", "antennas"): (-rl, "side", -.725, -.040, None), ("ROUTER", "stand"): (Z, Y, -1.105, -.300, None), ("ROUTER", "kickstand"): (rl, "side", -.965, -.285, None),
    ("WEBCAM", "shell"): (-Y, Z, -1.160, -.400, None), ("WEBCAM", "face"): (-Y, Z, -1.094, -.400, None), ("WEBCAM", "clip_leg"): (-Y, Z, -1.034, -.3745, None),
    ("WEBCAM", "microphones"): (-Y, Z, -1.034, -.4315, None), ("WEBCAM", "lens_stack"): (-Y, Z, -1.034, -.4315, None), ("WEBCAM", "sensor_board"): (-Y, Z, -.977, -.4320, None),
    ("WEBCAM", "main_board"): (-Y, Z, -.926, -.4410, None), ("WEBCAM", "focus_motor"): (-Y, Z, -.889, -.4460, None),
    ("WEBCAM", "screw_0"): (Y, Z, -.900, -.358, None), ("WEBCAM", "screw_1"): (Y, Z, -.890, -.358, None), ("WEBCAM", "screw_2"): (Y, Z, -.880, -.358, None),
    ("WEBCAM", "ring_outer"): (-Y, Z, -.926, -.3980, None), ("WEBCAM", "ring_inner"): (-Y, Z, -.886, -.3860, None), ("WEBCAM", "barrel"): (-Y, Z, -.926, -.3980, None),
    ("WEBCAM", "lens"): (-Y, Z, -.889, -.4170, None), ("WEBCAM", "clip_top"): (Z, Y, -.977, -.3840, None),
    ("KEYBOARD", "keys"): (Z, Y, -.640, -.390, None), ("KEYBOARD", "case"): (Z, Y, -.640, -.245, None), ("KEYBOARD", "board"): (Z, Y, -.640, -.215, "case"),
    ("KEYBOARD", "plate"): (Z, Y, -.640, -.188, "board"),
    ("KEYBOARD", "mouse_shell"): (Z, Y, -.632, -.042, None), ("KEYBOARD", "mouse_sole"): (Z, Y, -.540, -.075, None), ("KEYBOARD", "mouse_board"): (Z, Y, -.540, -.010, None),
    ("KEYBOARD", "mouse_buttons"): (Z, Y, -.463, -.072, None), ("KEYBOARD", "mouse_wheels"): (Z, Y, -.465, .004, None),
}
STACK = ("back", "frame", "glass", "panel", "graphite", "chassis")        # a monitor, from the desk up, each a step further
for i, k in enumerate(STACK):
    side = -Y if k in ("back", "glass", "panel", "graphite") else Y
    on = STACK[i - 1] if i else None
    LIE["PRODUCTS", k] = (side, Z, .105, -.2475 + .02 * i, on)
    LIE["GOVERNMENT", k] = (side, Z, -.832 + .024 * i, .2535, on)
LIE = {k: v for k, v in LIE.items()}

dg = bpy.context.evaluated_depsgraph_get()


def points(ob):
    """The corners of an object on the desk, as an array."""
    if ob.type == "CURVE" or ob.type == "MESH" and ob.name.startswith("HW-008T"):
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        ev.to_mesh_clear()
    elif ob.type == "MESH":
        a = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", a)
    else:
        return np.empty((0, 3))
    m = np.array(ob.matrix_world)
    return a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def box(a):
    return Vector(a.min(0)), Vector(a.max(0))


for p in PARTS.values():
    p["pts"] = np.concatenate([points(o) for o in p["obs"]])
    lo, hi = box(p["pts"])
    p["mid"] = (lo + hi) / 2

groups = {}
for (item, name), p in PARTS.items():
    groups.setdefault((item, p["group"]), []).append(p)
assert set(groups) == set(LIE), set(groups) ^ set(LIE)
top = {}
for key, (up, north, x, y, on) in LIE.items():
    item = key[0]
    h3 = H[item].to_3x3()
    up = (h3 @ up).normalized()
    if north is None or north == "side":                    # router: its own upright, or that turned a quarter
        north = turn.to_3x3().col[2]
        if key[1] in ("antennas", "kickstand"):
            north = turn.to_3x3().col[0]
        north = (north - up * north.dot(up)).normalized()
    else:
        north = (h3 @ north).normalized()
    lean = on == "lean"
    if lean:                                                # up and north as said, then tipped to the wall
        r = Matrix.Rotation(math.radians(LEAN), 3, "X") @ Matrix((north.cross(up), north, up))
    else:
        r = Matrix((north.cross(up), north, up))
    a = np.concatenate([p["pts"] for p in groups[key]]) @ np.array(r).T
    lo, hi = box(a)
    if lean:
        foot = a[a[:, 2] < lo.z + .02]
        dy = y - float(foot[:, 1].min())
    else:
        dy = y - (lo.y + hi.y) / 2
    dx = x - (lo.x + hi.x) / 2
    if isinstance(on, float):
        z = on
    elif on and not lean:
        z = top[item, on] + .0006
    else:
        z = MAT_TOP if hi.x + dx > MAT[0] and lo.x + dx < MAT[1] and lo.y + dy < MAT[3] else TOP
    top[key] = z + hi.z - lo.z
    lie = Matrix.Translation((dx, dy, z - lo.z)) @ r.to_4x4()
    for p in groups[key]:
        p["good"], p["north"] = (-north, up) if lean else (up, north)      # the side to show, and what is above it
        p["table"] = lie @ Matrix.Translation(p["mid"])
        p["rest_z"] = z + float((p["pts"] @ np.array(r).T)[:, 2].min()) - lo.z

# ---------------------------------------------------------------- 5. opening and closing scene of each item
ITEMS = [   # item, LCG, turn in the air (degrees round x, z), middle in the air, the way to its place (from its place), stays in the middle of the circle
    ("PC", "LCG01", (8, 48), (0, -1.05, 1.62), [(0, 0, .30)], ("case", "case_rear", "case_tray", "case_front", "case_roof")),
    ("CODEX", "LCG03", (24, 22), (-.15, -.55, 1.28), [(0, 0, .12)], ("base",)),
    ("SPARK", "LCG04", (12, 28), (.10, -.55, 1.28), [(0, -.10, .22)], ("chassis",)),
    ("PRODUCTS", "LCG05", (6, 38), (0, -1.10, 1.62), [(0, -.35, 0)], ("heat_plate", "source_boards", "speakers")),
    ("ROUTER", "LCG06", (6, 26), (-.35, -.62, 1.32), [(0, -.04, .16)], ("body",)),
    ("GOVERNMENT", "LCG07", (6, 38), (-.10, -1.10, 1.62), [(0, -.62, .28), (0, -.10, .28)], ("heat_plate", "source_boards", "speakers")),  # left first, then over the router
    ("WEBCAM", "LCG08", (8, 40), (0, -.50, 1.42), [(0, -.05, .12)], ("shell",)),
    ("KEYBOARD", "LCG09", (30, 12), (0, -1.05, 1.50), [(0, 0, .12)], ("case",)),
]
ORDER = {   # who comes first; the other items go by the distance to their place
    "PC": ("case_tray", "case_rear", "case_front", "motherboard", "power_supply", "processor", "memory_A2", "memory_B2", "case", "radiator", "bracket", "support",
           "fans_front", "pump", "hoses", "graphics_card", "cables", "case_roof", "case_screen", "case_side", "glass_left", "glass_front", "glass_corner")}
MON = ("source_boards", "speakers", "main_board", "panel_board", "power_board", "heatsink", "ports", "heat_plate", "graphite", "frame", "panel", "glass", "mount", "light", "shell", "ring")
ORDER["PRODUCTS"] = ORDER["GOVERNMENT"] = MON
ORDER["SPARK"] = ("chassis", "shield", "rear", "board", "chip", "memory", "storage", "network", "cold_plate", "fins", "fan_0", "fan_1", "front", "cover", "screw_0", "screw_1", "screw_2", "screw_3")
ORDER["ROUTER"] = ("body", "board", "shields", "carrier", "antennas", "cables", "heatsink", "pins", "face", "kickstand", "stand")
ORDER["WEBCAM"] = ("shell", "main_board", "sensor_board", "screw_0", "screw_1", "screw_2", "focus_motor", "lens_stack", "microphones", "face", "ring_outer", "ring_inner", "barrel", "lens", "clip_top", "clip_leg")
CLEAR = {"PRODUCTS": (-.10, -.40, .30)}      # first way off the desk where something stands close
start = lambda i: INTRO + 1 + i * LENGTH
END = start(len(ITEMS)) + 45
turns = {}


def smooth(a, b, f):
    x = min(1, max(0, (f - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def ease(ob, frame, m):
    """Keys place and turn, taking the short way round."""
    loc, q, _s = m.decompose()
    if ob.name in turns and turns[ob.name].dot(q) < 0:
        q.negate()
    turns[ob.name] = q.copy()
    ob.location, ob.rotation_quaternion = loc, q
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def between(a, b, u):
    return Matrix.Translation(a.translation.lerp(b.translation, u)) @ a.to_quaternion().slerp(b.to_quaternion(), u).to_matrix().to_4x4()


def empty(name, item, size, shape):
    ob = D.objects.new(name, None)
    ob.empty_display_type, ob.empty_display_size, ob.rotation_mode = shape, size, "QUATERNION"
    col(item).objects.link(ob)
    return ob


def show(ob, keys):
    for frame, visible in keys:
        ob.hide_render = ob.hide_viewport = not visible
        ob.keyframe_insert("hide_render", frame=frame)
        ob.keyframe_insert("hide_viewport", frame=frame)


def hang(ob, holder, holder_home):
    m = ob.matrix_world.copy()
    ob.parent = holder
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = holder_home.inverted() @ m


def corners(a):
    lo, hi = box(a)
    return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]


circle_points, item_points, home_points, circles = {}, {}, {}, {}
lean = Matrix.Rotation(math.radians(ROLL), 3, "Y") @ Matrix.Rotation(math.radians(TILT), 3, "X")
for i, (item, lcg, (rx, rz), middle, over, core) in enumerate(ITEMS):
    s, h, middle = start(i), H[item], Vector(middle)
    mine = {n: p for (it, n), p in PARTS.items() if it == item}
    every = np.concatenate([p["pts"] for p in mine.values()])
    lo, hi = box(every)
    home_points[item] = corners(every)
    centre = h.inverted() @ ((lo + hi) / 2)
    facing = Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(rz), 4, "Z") @ h.to_quaternion().to_matrix().to_4x4()
    air = Matrix.Translation(middle) @ facing @ Matrix.Translation(-centre)
    rest = {n: h.inverted() @ Matrix.Translation(p["mid"]) for n, p in mine.items()}
    apart = lambda n, f: air @ Matrix.Translation(mine[n]["apart"] * f) @ rest[n]
    item_points[item] = [middle + facing.to_3x3() @ Matrix.Rotation(math.radians(r), 3, "Z") @ (h.to_3x3().inverted() @ (c - (lo + hi) / 2)) for r in range(0, 360, 30) for c in home_points[item]]

    # the circle: every part shows its good side outwards and has room for its length; the frame of the item is in the middle
    ring, reach = [n for n in mine if n not in core], 0
    for n in core:
        a = (mine[n]["pts"] - np.array(mine[n]["mid"])) @ np.array(apart(n, .6))[:3, :3].T + np.array(apart(n, .6).translation - middle)
        reach = max(reach, float(np.sqrt((a ** 2).sum(1)).max()))
    for n in ring:
        p = mine[n]
        good, north = p["good"].normalized(), p["north"].normalized()
        side = north.cross(good)
        size = lambda v: float(np.ptp(p["pts"] @ np.array(v)))
        up = north if size(side) >= size(north) else side       # the long side lies along the circle
        p["show"] = Matrix((good, up.cross(good), up))
        p["wide"], p["thick"] = size(up.cross(good)), size(good)
    gap = .035 * reach
    need = lambda r: sum(2 * math.atan((mine[n]["wide"] / 2 + gap) / max(1e-4, r - mine[n]["thick"] / 2)) for n in ring) - math.tau
    r0, r1 = 0, 5
    for _ in range(40):
        r = (r0 + r1) / 2
        r0, r1 = (r, r1) if need(r) > 0 else (r0, r)
    radius = max(r1, .95 * reach + max(mine[n]["thick"] for n in ring) / 2)
    ways = [2 * math.atan((mine[n]["wide"] / 2 + gap) / (radius - mine[n]["thick"] / 2)) for n in ring]
    spare = (math.tau - sum(ways)) / len(ring)
    # big and small parts take turns round the circle
    big = sorted(ring, key=lambda n: (-mine[n]["wide"], n))
    mixed = [n for pair in zip(big[: (len(big) + 1) // 2], big[(len(big) + 1) // 2:][::-1] + [None]) for n in pair if n]
    at = 0
    for n in mixed:
        w = ways[ring.index(n)] + spare
        mine[n]["angle"], at = at + w / 2, at + w
    circles[item] = radius
    print("CIRCLE", item, "radius", round(radius, 3), "parts", len(ring), "middle reaches", round(reach, 3))

    def circle(n, f):
        if n in core:
            return apart(n, .6)
        a = mine[n]["angle"] + math.radians(SPEED * (f - s))
        out, along = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        turn_ = lean @ Matrix((out, along, Vector((0, 0, 1)))).transposed() @ mine[n]["show"]
        return Matrix.Translation(middle + lean @ (out * radius)) @ turn_.to_4x4()

    holder = empty("ITEM_" + item, item, .12, "PLAIN_AXES")
    holder["lcg"] = lcg
    ease(holder, 1, air)
    for f in range(BUILT, TURNED + 1, 5):                       # once round, as at the end of the PC film
        r = -math.tau * smooth(BUILT, TURNED, f)
        ease(holder, s + f, Matrix.Translation(middle) @ facing @ h.to_quaternion().inverted().to_matrix().to_4x4() @ Matrix.Rotation(r, 4, "Z") @ h.to_quaternion().to_matrix().to_4x4() @ Matrix.Translation(-centre))
    for k, way in enumerate(over):
        ease(holder, s + TURNED + round((HOME - TURNED) * (.62 if len(over) == 1 else (.45, .75)[k])), Matrix.Translation(way) @ h)
    ease(holder, s + HOME, h)

    lift = sorted(mine, key=lambda n: (-round(mine[n]["rest_z"], 4), n))              # what lies on top leaves first
    build = list(ORDER.get(item, sorted(mine, key=lambda n: (n.startswith("mouse"), mine[n]["apart"].length, n))))
    assert set(build) == set(mine), set(build) ^ set(mine)
    back = air.inverted()
    for n, p in mine.items():
        e = empty(f"PART_{item}_{n}", item, .03, "SPHERE")
        e.parent = holder
        go = s + 2 + round(LEAVE * lift.index(n) / max(1, len(lift) - 1))
        leave = s + FIRST + round((LAST - FIRST) * build.index(n) / max(1, len(build) - 1))
        table = p["table"]
        if item == "GOVERNMENT":                                # out between its arm and the router: the front edge up, up over the router, then forward
            pivot = Matrix.Translation((0, .2535, .80))
            first = Matrix.Translation((0, -.10, .30)) @ pivot @ Matrix.Rotation(math.radians(-70), 4, "X") @ pivot.inverted() @ table
            second = Matrix.Translation((0, -.02, .17)) @ first
            path = lambda f: between(between(table, first, smooth(go, go + 24, f)), second, smooth(go + 16, go + 38, f))
            join = (go + 32, go + FLIGHT + 6)
        else:
            up = Matrix.Translation(CLEAR.get(item, (0, 0, .14))) @ table
            path = lambda f: between(table, up, smooth(go, go + 26, f))
            join = (go + (16 if item in CLEAR else 8), go + FLIGHT)

        def pose(f):
            if f <= go:
                return table
            if f < join[1]:
                return between(path(f), circle(n, f), smooth(*join, f))
            if f <= leave:
                return circle(n, f)
            near = apart(n, 1 - smooth(leave + DOCK * .55, leave + DOCK, f)) if n not in core else apart(n, .6 * (1 - smooth(leave, leave + DOCK, f)))
            return between(circle(n, f), near, smooth(leave, leave + DOCK * .7, f)) if n not in core else near

        ease(e, 1, back @ table)
        for f in range(go, leave + DOCK, STEP):
            if n in core and join[1] + STEP < f < leave - STEP:
                continue
            ease(e, f, back @ pose(f))
        ease(e, leave + DOCK, rest[n])
        inside = set(p["obs"])
        for ob in p["obs"]:
            if ob.parent not in inside:
                hang(ob, e, Matrix.Translation(p["mid"]))
    spots = []
    for n in mine:
        for f in (range(s + CLOSE, s + CLOSE + 270, 18) if n not in core else (s + CLOSE,)):
            m = np.array(circle(n, f) @ Matrix.Translation(-mine[n]["mid"]))
            spots += corners(mine[n]["pts"][:: max(1, len(mine[n]["pts"]) // 400)] @ m[:3, :3].T + m[:3, 3])
    circle_points[item] = spots
    if item in FINISHED:                                        # the layers close to the approved monitor, which then takes over
        e = empty(f"PART_{item}_finished", item, .03, "SPHERE")
        e.parent = holder
        e.matrix_basis = Matrix.Identity(4)
        for ob in FINISHED[item]:
            hang(ob, e, h)
            show(ob, ((1, False), (s + BUILT, True)))
        for p in mine.values():
            for ob in p["obs"]:
                show(ob, ((1, True), (s + BUILT, False)))
    for name, f in (("OPEN_" + item, 0), ("OPEN_END", CLOSE - 1), ("CLOSE", CLOSE), ("BUILT", BUILT), ("ON_DESK", HOME)):
        S.timeline_markers.new(f"{lcg}_{name}", frame=s + f)
S.timeline_markers.new("ALL_BUILT", frame=start(len(ITEMS)))

# ---------------------------------------------------------------- 6. light: off in parts, on when the item is together
def rise(owner, path, value, frame, low=.0):
    target, prop = path
    setattr(target, prop, value * low)
    target.keyframe_insert(prop, frame=frame)
    setattr(target, prop, value)
    target.keyframe_insert(prop, frame=frame + 18)


on = {item: start(i) + BUILT + 8 for i, (item, *_r) in enumerate(ITEMS)}
GLOW = {"PC": ("MP2_LED", "MP2_Power_LED", "HW_Pump_Light", "HW_RAM_", "HW_Display_", "MP_Tower_Corner_Screen"), "CODEX": ("MP_Codex_",),
        "SPARK": ("MP_Spark_LED",), "PRODUCTS": ("MP_Screen_Products",), "GOVERNMENT": ("MP_Screen_Government",), "ROUTER": ("MP_Status_LED",),
        "WEBCAM": ("MP_Indicator_White",)}
for item, starts in GLOW.items():
    n_ = 0
    for m in D.materials:
        if m.library or not m.node_tree or not m.name.startswith(starts):
            continue
        for n in list(m.node_tree.nodes):
            k = n.inputs.get("Emission Strength") or (n.inputs.get("Strength") if n.type == "EMISSION" else None)
            if not k:
                continue
            if k.is_linked:
                dim = m.node_tree.nodes.new("ShaderNodeMath")
                dim.operation, dim.name = "MULTIPLY", "LCG00_dimmer"
                m.node_tree.links.new(k.links[0].from_socket, dim.inputs[0])
                m.node_tree.links.new(dim.outputs[0], k)
                k = dim.inputs[1]
                k.default_value = 1
            if k.default_value > 0:
                rise(m, (k, "default_value"), k.default_value, on[item])
                n_ += 1
    print("GLOW", item, n_)
for ob in [o for o in S.objects if o.type == "LIGHT"]:
    item = "PC" if ob.name.startswith(("LGT_PC_", "LGT_Desk_PC_Pool")) else "PRODUCTS" if ob.name == "LGT_Screen_Spill_Products" else \
        "GOVERNMENT" if ob.name == "LGT_Screen_Spill_Government" else None
    if item and ob.data.energy > 0:
        rise(ob, (ob.data, "energy"), ob.data.energy, on[item])


def lamp(name, at, to, size, energy, colour):
    li = D.lights.new(name, "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", *size, energy, colour
    ob = D.objects.new(name, li)
    LCG00.objects.link(ob)
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return ob


lamp("LGT_LCG00_Table", (0, -.35, 2.75), (0, .0, .75), (2.4, 1.0), 26, (.86, .92, 1))           # the parts on the desk
lamp("LGT_LCG00_Air", (-2.0, -2.8, 2.7), (0, -1.0, 1.6), (1.4, 1.4), 70, (1, .97, .93))            # the parts in the air

# cables: each grows when the items at both its ends stand on the desk
def owner(p):
    best = None
    for item, corners in home_points.items():
        d = max(max(min(c[a] for c in corners) - p[a], p[a] - max(c[a] for c in corners), 0) for a in range(3))
        if d < .05 and (best is None or d < best[0]):
            best = (d, item)
    return best and best[1]


names = [it[0] for it in ITEMS]
for ob in [o for o in S.objects if re.fullmatch(r"CABLE_C\d\d", o.name)]:
    ends = [owner(world[f"{ob.name}_{e}"].translation) for e in "AB"]
    items = [e for e in ends if e]
    if ob.name == "CABLE_C06" and "WEBCAM" not in items:
        items.append("WEBCAM")
    f = start(max(names.index(e) for e in items)) + HOME if items else 1
    print("CABLE", ob.name, ends, f)
    if items:
        for e in "AB":
            show(O[f"{ob.name}_{e}_Plug"], ((1, False), (f, True)))
        show(ob, ((1, False), (f, True)))
        ob.data.bevel_factor_end = 0
        ob.data.keyframe_insert("bevel_factor_end", frame=f)
        ob.data.bevel_factor_end = 1
        ob.data.keyframe_insert("bevel_factor_end", frame=f + 22)

# ---------------------------------------------------------------- 7. camera: the whole desk, near each item, the desk again
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage, S.render.fps = 1920, 1080, 100, FPS
cam = D.objects.new("CAM_LCG00", D.cameras.new("CAM_LCG00"))
look = D.objects.new("CAM_LCG00_LOOK", None)
look.empty_display_size = .05
for ob in (cam, look):
    LCG00.objects.link(ob)
cam.data.lens, cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = 35, 36, .01, 50
t = cam.constraints.new("TRACK_TO")
t.target, t.track_axis, t.up_axis = look, "TRACK_NEGATIVE_Z", "UP_Y"
cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop = True, look, 16
S.camera = cam


def fit(spots, target, way, wide, high):
    """The nearest place on the line target + way from which all spots fill at most wide and high of the picture."""
    way, target = Vector(way).normalized(), Vector(target)
    q = way.to_track_quat("Z", "Y").to_matrix()
    f = cam.data.lens / cam.data.sensor_width * 2
    d = 0
    for p in spots:
        v = q.inverted() @ (Vector(p) - target)
        d = max(d, v.z + abs(v.x) * f / wide, v.z + abs(v.y) * f * 16 / 9 / high)
    return target + way * d, d


table_spots = [Vector((sx * 1.2, sy * .475, .75)) for sx in (-1, 1) for sy in (-1, 1)] + [p for c in home_points.values() for p in c]
TARGET = Vector((0, .02, .93))
wide_at, d = fit(table_spots, TARGET, (0, -.84, .54), .95, .93)
print("CAMERA desk", [round(v, 3) for v in wide_at], round(d, 3))
cam["overview"] = list(wide_at)


def aim(frame, at, target):
    cam.location, look.location = at, target
    cam.keyframe_insert("location", frame=frame)
    look.keyframe_insert("location", frame=frame)


aim(1, wide_at, TARGET)
for i, (item, _lcg, _turn, middle, *_r) in enumerate(ITEMS):
    s = start(i)
    around, d0 = fit(circle_points[item], middle, (0, -.95, .31), .74, .88)         # the whole circle
    near, d1 = fit(item_points[item], middle, (0, -.95, .31), .46, .72)             # the item, with room for text on both sides
    print("CAMERA", item, "circle", round(d0, 3), "item", round(d1, 3), [round(v, 3) for v in around])
    middle = Vector(middle)
    aim(s, wide_at, TARGET)
    aim(s + 92, middle + (around - middle) * 1.03, middle)
    aim(s + CLOSE, around, middle)
    aim(s + FIRST + 20, around, middle)
    aim(s + BUILT, near, middle)
    aim(s + TURNED, near, middle)
    aim(s + NEXT, wide_at, TARGET)

# ---------------------------------------------------------------- 8. save
S.frame_start, S.frame_end = 1, END
S.name = "LCG00"
S.frame_set(1)
text = D.texts.new("LCG00_README")
text.write(__doc__ + "\n\n" + "\n".join(f"{m.frame:5}  {m.name}" for m in sorted(S.timeline_markers, key=lambda m: m.frame)))
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
for win in bpy.context.window_manager.windows:
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, "parts", len(PARTS), "frames", END)
