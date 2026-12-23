"""LCG01 dark studio as a reusable module, taken from the approved look test (core_studio.py, 2026-12-23).
Links the approved parts into the open scene; their files are never written.
Frame: HW-002 board frame in metres, +Z off the board. Positions passed to the helpers are mm from the processor seat.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

HW = r"F:\mindpros\03_Asset_Library\03_Internal_Hardware"
FILES = {"HW-001": "HW-001_Processor/04_Blender/HW-001_v005.blend", "HW-002": "HW-002_Motherboard/04_Blender/HW-002_v003.blend",
         "HW-008_pump": "HW-008_Liquid_Cooling/04_Blender/HW-008_pump_v001.blend"}
SEAT = Vector((-13.0, 62.5, 2.6)) / 1000      # MB_CPU_SEAT
PUMP = Vector((-13.0, 62.5, 2.3)) / 1000      # copper plate rests on the lid
OFFSET = {"HW-001": SEAT, "HW-008_pump": PUMP}
STAGE = ("HW-002__socket_body", "HW-002__contacts", "HW-002__retention", "HW-002__load_plate", "HW-002__lever")
WEAR = {"MP_CPU_Lid_Nickel": (.07, 0), "MP_CPU_Solder_Mask": (.08, .15), "HW_Steel": (.025, .04), "HW_Steel_Dark": (.04, .05), "HW_Mask": (.08, 0),
        "HW_Pump_Dark": (.08, .1), "HW_Pump_Gloss": (.05, 0), "HW_Pump_Metal": (.07, .1), "HW_Cold_Plate": (.06, 0), "HW_Plastic": (.08, .1), "HW_Heatsink": (.07, .1)}


def link(key):
    """Linked objects of one part file, placed in the scene so their matrices are valid."""
    with bpy.data.libraries.load(os.path.join(HW, FILES[key]), link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(key + "__")]
    obs = [o for o in dst.objects if o]
    for o in obs:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    return obs


def parts():
    """name -> (local object, rest matrix) for processor, board and pump, seated together."""
    P = {}
    for key in FILES:
        obs = link(key)
        for o in obs:
            if o.type != "EMPTY":
                c = o.copy()
                c.parent = None
                c.matrix_world = Matrix.Translation(OFFSET.get(key, Vector())) @ o.matrix_world
                bpy.context.scene.collection.objects.link(c)
                P[o.name] = (c, c.matrix_world.copy())
        for o in obs:
            bpy.context.scene.collection.objects.unlink(o)
    local = {}
    for c, _ in P.values():
        for sl in c.material_slots:
            m = sl.material
            if m and m.name in WEAR:
                local.setdefault(m.name, _wear(m, *WEAR[m.name]))
                sl.link = "OBJECT"
                sl.material = local[m.name]
    return P


def _wear(mat, rough, scratch):
    """Local copy of a material with uneven gloss, smudges and hairline scratches."""
    m = mat.copy()
    N, L = m.node_tree.nodes, m.node_tree.links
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


def world():
    w = bpy.data.worlds.new("Black")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0015, 0.002, 0.003, 1)
    bpy.context.scene.world = w


def light_groups(P):
    """Subject and surroundings are lit separately."""
    hero, rest = bpy.data.collections.new("LL_Hero"), bpy.data.collections.new("LL_Rest")
    for n, (o, _r) in P.items():
        (hero if n in STAGE or not n.startswith("HW-002") else rest).objects.link(o)
    return hero, rest


def place_card(o, pos, aim):
    p, q = SEAT + Vector(pos) / 1000, SEAT + Vector(aim) / 1000
    o.location, o.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()


def card(name, receiver, pos, aim, size, colour=(1, .97, .93)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.color = "RECTANGLE", size[0] / 1000, size[1] / 1000, colour
    o = bpy.data.objects.new(name, d)
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    o.light_linking.receiver_collection = receiver
    place_card(o, pos, aim)
    return o


def orbit(aim, dist, az, el):
    """Camera matrix in the board frame. az 0 looks along +Y, el 90 looks straight down with +Y up."""
    a, e = math.radians(az), math.radians(el)
    p = SEAT + (Vector(aim) + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))) / 1000
    return Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2 - e, 4, "X")


def cycles(w, h, samples):
    S = bpy.context.scene
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    S.render.engine = "CYCLES"
    S.cycles.device, S.cycles.samples, S.cycles.use_adaptive_sampling = "GPU", samples, True
    S.cycles.use_denoising, S.cycles.denoiser = True, "OPTIX"
    S.render.use_persistent_data = True
    S.view_settings.view_transform = "AgX"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100
    S.render.image_settings.file_format = "PNG"
