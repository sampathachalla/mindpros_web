"""LCG01 chapter 2 (Core): look test in a black studio. Links the approved parts; their files are never written.
blender -b --factory-startup --python-exit-code 3 -P core_studio.py -- OUT_DIR WIDTH HEIGHT SAMPLES [stack,lid,chip,socket] [--save FILE.blend]
Frame: HW-002 board frame in metres, +Z off the board. All distances below in mm.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1:]
SAVE = A[A.index("--save") + 1] if "--save" in A else None
if SAVE:
    i = A.index("--save")
    del A[i:i + 2]
OUT, W, H, SAMPLES = A[0], int(A[1]), int(A[2]), int(A[3])
SHOTS = A[4].split(",") if len(A) > 4 else ["stack", "lid", "chip", "socket"]
HW = r"F:\mindpros\03_Asset_Library\03_Internal_Hardware"
FILES = {"HW-001": "HW-001_Processor/04_Blender/HW-001_v005.blend", "HW-002": "HW-002_Motherboard/04_Blender/HW-002_v003.blend",
         "HW-008_pump": "HW-008_Liquid_Cooling/04_Blender/HW-008_pump_v001.blend"}
SEAT = Vector((-13.0, 62.5, 2.6))      # MB_CPU_SEAT
PUMP = Vector((-13.0, 62.5, 2.3))      # copper plate rests on the lid
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
P = {}                                 # name -> (object, rest matrix)
for key, rel in FILES.items():
    with bpy.data.libraries.load(os.path.join(HW, rel), link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(key + "__")]
    linked = [o for o in dst.objects if o]
    for o in linked:
        S.collection.objects.link(o)
    bpy.context.view_layer.update()
    off = {"HW-001": SEAT, "HW-008_pump": PUMP}.get(key, Vector())
    for o in linked:
        if o.type != "EMPTY":
            c = o.copy()               # local object, linked mesh
            c.parent = None
            c.matrix_world = Matrix.Translation(off / 1000) @ o.matrix_world
            S.collection.objects.link(c)
            P[o.name] = (c, c.matrix_world.copy())
    for o in linked:
        S.collection.objects.unlink(o)


def wear(mat, rough, scratch):
    """Local copy of a material with uneven gloss, smudges and hairline scratches."""
    m = mat.copy()
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    for b in [n for n in N if n.type == "BSDF_PRINCIPLED"]:
        co = N.new("ShaderNodeTexCoord")
        n1, n2 = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 90, 6
        n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 900, 3
        for n in (n1, n2):
            L.new(co.outputs["Object"], n.inputs["Vector"])
        mix = N.new("ShaderNodeMath")
        mix.operation = "MULTIPLY_ADD"
        mix.inputs[1].default_value, mix.inputs[2].default_value = rough * 2, -rough
        L.new(n1.outputs["Fac"], mix.inputs[0])
        r = b.inputs["Roughness"]
        add = N.new("ShaderNodeMath")
        add.use_clamp = True
        add.inputs[1].default_value = r.default_value
        if r.is_linked:
            L.new(r.links[0].from_socket, add.inputs[1])
        L.new(mix.outputs[0], add.inputs[0])
        L.new(add.outputs[0], r)
        if scratch and not b.inputs["Normal"].is_linked:
            bump = N.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = scratch, 0.00002
            L.new(n2.outputs["Fac"], bump.inputs["Height"])
            L.new(bump.outputs[0], b.inputs["Normal"])
    return m


WEAR = {"MP_CPU_Lid_Nickel": (.07, 0), "MP_CPU_Solder_Mask": (.08, .15), "HW_Steel": (.025, .04), "HW_Steel_Dark": (.04, .05), "HW_Mask": (.08, 0),
        "HW_Pump_Dark": (.08, .1), "HW_Pump_Gloss": (.05, 0), "HW_Pump_Metal": (.07, .1), "HW_Cold_Plate": (.06, 0), "HW_Plastic": (.08, .1), "HW_Heatsink": (.07, .1)}
local = {}
for c, _ in P.values():
    for sl in c.material_slots:
        m = sl.material
        if m and m.name in WEAR:
            local.setdefault(m.name, wear(m, *WEAR[m.name]))
            sl.link = "OBJECT"
            sl.material = local[m.name]

# ---- studio
w = bpy.data.worlds.new("Black")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.0015, 0.002, 0.003, 1)
S.world = w
C = SEAT / 1000


def card(name, pos, aim, size, watts, colour=(1, .97, .93)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", size[0] / 1000, size[1] / 1000, watts, colour
    o = bpy.data.objects.new(name, d)
    p, q = C + Vector(pos) / 1000, C + Vector(aim) / 1000
    o.location, o.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    S.collection.objects.link(o)
    return o


cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
S.collection.objects.link(cam)
S.camera = cam
cam.data.clip_start, cam.data.clip_end = .002, 20
BLUE = (.10, .42, 1)
CPU = {"HW-001__lid": 0, "HW-001__tim": 0, "HW-001__die": 0, "HW-001__substrate": 0}
STAGE = ("HW-002__socket_body", "HW-002__contacts", "HW-002__retention", "HW-002__load_plate", "HW-002__lever")
SHOT = {
    # lift: mm off the board; cam: position and aim from the socket (mm); shift puts the subject right of centre; rest: share of the light that reaches the board around it
    "stack": {"lift": {"HW-001__substrate": 24, "HW-001__die": 37, "HW-001__tim": 48, "HW-001__lid": 60, "pump": 88}, "only": True, "cam": (-170, -470, 215), "aim": (0, 0, 61), "lens": 60, "shift": -.17,
              "focus": (0, -14, 60), "f": 11, "die": (1.2,) * 6, "ring": .7, "rest": 1,
              "cards": [("back", (80, 380, 300), (0, 0, 70), (420, 60), 2.0, (.75, .87, 1)), ("left", (-400, -40, 150), (0, 0, 70), (45, 420), 3.6), ("right", (360, -100, 110), (0, 0, 70), (30, 380), 2.0, (.5, .72, 1)), ("top", (-40, -160, 480), (0, 0, 0), (200, 200), .35)]},
    "lid": {"lift": {}, "hide": ("pump",), "cam": (-46, -122, 92), "aim": (0, 1, 4), "lens": 88, "shift": -.15, "focus": (0, 2, 5.2), "f": 16, "die": (0,) * 6, "ring": 0, "rest": .25,
            "cards": [("sweep", (62, 150, 118), (8, 6, 5), (13, 150), .16), ("back", (-150, 240, 90), (0, 0, 0), (260, 30), .3, (.55, .77, 1)), ("side", (-240, -40, 50), (0, 0, 5), (24, 200), .3)]},
    "chip": {"lift": {"HW-001__substrate": 14, "HW-001__die": 25}, "hide": ("pump", "HW-001__lid", "HW-001__tim"), "cam": (-60, -124, 104), "aim": (0, 0, 20), "lens": 88, "shift": -.16, "focus": (0, -1, 25), "f": 11, "die": (.9, .9, .9, .35, .06, .06), "ring": 0, "rest": .22,
             "cards": [("back", (-160, 250, 70), (0, 0, 20), (240, 30), 1.1, (.6, .8, 1)), ("glint", (40, 230, 190), (0, 0, 14), (30, 120), .28), ("side", (-240, -40, 70), (0, 0, 20), (26, 200), 1.0), ("right", (220, -40, 50), (0, 0, 20), (26, 200), .9, (.5, .72, 1))]},
    "socket": {"lift": {k: 42 for k in CPU}, "hide": ("pump",), "open": True, "cam": (-150, -205, 84), "aim": (0, 6, 26), "lens": 70, "shift": -.16, "focus": (0, -8, 8), "f": 11, "die": (0,) * 6, "ring": 0, "rest": .07,
               "cards": [("back", (60, 330, 190), (0, 0, 20), (300, 40), 1.3, (.75, .87, 1)), ("low", (-230, -60, 26), (0, 0, 30), (30, 240), .9), ("right", (260, -90, 90), (0, 0, 20), (24, 260), .8, (.5, .72, 1)), ("under", (10, -150, 12), (0, 0, 44), (90, 20), .12)]},
}
HERO, REST = bpy.data.collections.new("LL_Hero"), bpy.data.collections.new("LL_Rest")
for n, (o, _r) in P.items():
    (HERO if n in STAGE or not n.startswith("HW-002") else REST).objects.link(o)
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for d in p.devices:
    d.use = d.type == "OPTIX"
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_adaptive_sampling = "GPU", SAMPLES, True
S.cycles.use_denoising, S.cycles.denoiser = True, "OPTIX"
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.image_settings.file_format = "PNG"
os.makedirs(OUT, exist_ok=True)
for name in SHOTS:
    k = SHOT[name]
    for o in [o for o in S.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    for c in k["cards"]:
        card(*c).light_linking.receiver_collection = HERO
        b = card(c[0] + "_rest", *c[1:])
        b.data.energy *= k["rest"]
        b.light_linking.receiver_collection = REST
    for n, (o, rest) in P.items():
        group = "pump" if n.startswith("HW-008_pump") else n
        o.matrix_world = Matrix.Translation((0, 0, k["lift"].get(group, 0) / 1000)) @ rest
        o.hide_render = group in k.get("hide", ()) or (k.get("only", False) and n.startswith("HW-002") and n not in STAGE)
        if k.get("open") and n in ("HW-002__load_plate", "HW-002__lever"):
            o.matrix_world = rest @ Matrix.Rotation(math.radians(-112 if "plate" in n else -118), 4, "X")
        for g in [g for g in o.keys() if g.startswith("glow_")]:
            o[g] = float(k["die"][int(g[-1]) - 1])
        if "light_ring" in n or "light_side" in n:
            o["mp_glow"] = float(k["ring"])
        o.update_tag()
    pos, aim = C + Vector(k["cam"]) / 1000, C + Vector(k["aim"]) / 1000
    cam.location, cam.rotation_euler = pos, (aim - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.shift_x = k["lens"], k["shift"]
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (C + Vector(k["focus"]) / 1000 - pos).dot((aim - pos).normalized())
    cam.data.dof.aperture_fstop = k["f"]
    S.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, flush=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()