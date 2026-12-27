"""Desk look, version 053 (cinematic-checklist-pass02.md): applied on top of MW_P00_Master_v052.blend, which is never changed.

Materials, reflections, bevels, small seams and light only. No device, camera, screen content or animation moves.
To write the new master version once:
  blender -b MW_P00_Master_v052.blend --factory-startup -P look_desk_v053.py -- save MW_P00_Master_v054.blend
(v053 was the first try: its case glass made the inside of the PC too dark.)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from look_desk_v052 import bump, nodes, noise, render  # noqa: E402

# one place for every number that may need tuning
V = dict(screen_rough=(.135, .150), screen_spec=.5, screen_card=3.4, glass_reflect=.80, glass_card=.22, glass_fill=1.2,
         led=1.0, led_core=1.15, led_low=.45, fans=2.8, pools=1.7,
         router_rough=(.42, .54), router_card=4.2, spark_aniso=.45, spark_rough=(.30, .345),
         sign_white=.74, sign_blue=.46, sign_edge=.24, sign_silver=.3, sign_bevel=.0015, sign_depth=.0115,
         codex_glow=2.0, thread=.013, desk_spec=.36)


def math_node(N, L, op, a, b=None, c=None):
    n = N.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


def position(N, L):
    s = N.new("ShaderNodeSeparateXYZ")
    L.new(N.new("ShaderNodeNewGeometry").outputs["Position"], s.inputs[0])
    return s.outputs


def tint(N, L, p, factor):
    """Multiplies the base colour by a grey value from a socket."""
    s = p.inputs["Base Color"]
    m = N.new("ShaderNodeVectorMath")
    m.operation = "SCALE"
    if s.links:
        L.new(s.links[0].from_socket, m.inputs[0])
    else:
        m.inputs[0].default_value = s.default_value[:3]
    L.new(factor, m.inputs["Scale"])
    L.new(m.outputs[0], s)


def per_object(N, L, low, high):
    r = N.new("ShaderNodeMapRange")
    r.inputs[3].default_value, r.inputs[4].default_value = low, high
    L.new(N.new("ShaderNodeObjectInfo").outputs["Random"], r.inputs[0])
    return r.outputs[0]


def bevel(name, width, segments=3):
    o = bpy.data.objects[name]
    m = o.modifiers.new("v053_bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = width, segments, "ANGLE", math.radians(40)
    m.harden_normals = True


def card(name, at, look, size, energy, receivers):
    """Soft reflection card: fades out to its edges, lights only the named objects, never seen by the camera."""
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", *size, energy, (.93, .96, 1.)
    d.use_nodes = True
    N, L = d.node_tree.nodes, d.node_tree.links
    e = next(n for n in N if n.type == "EMISSION")
    uv = N.new("ShaderNodeSeparateXYZ")
    L.new(N.new("ShaderNodeNewGeometry").outputs["Parametric"], uv.inputs[0])
    f = [math_node(N, L, "MULTIPLY", math_node(N, L, "MULTIPLY", uv.outputs[i], math_node(N, L, "SUBTRACT", 1, uv.outputs[i])), 4) for i in (0, 1)]
    L.new(math_node(N, L, "MULTIPLY", *f), e.inputs["Strength"])
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    c = bpy.data.collections.new(name + "_receivers")
    for r in receivers:
        c.objects.link(bpy.data.objects[r])
    o.light_linking.receiver_collection = c
    return o


def monitors():
    for name in ("MP_Screen_Products", "MP_Screen_Government"):
        N, L, p = nodes(name)
        L.new(noise(N, L, 9, 5, *V["screen_rough"], .4, .75), p.inputs["Roughness"])       # anti-glare coating, not a mirror
        p.inputs["Specular IOR Level"].default_value = V["screen_spec"]                      # real glass, IOR 1.5
        p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = .01, .3     # dust, only at grazing angles
        bump(N, L, p, noise(N, L, 2200, 2), .03, .00005)
    N, L, p = nodes("MP_Display_Bezel_Black")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (.004, .004, .0045, 1), .42
    card("LGT_Card_Screens", (-.95, -2.5, 2.0), (-.2, .2, 1.2), (1.7, 1.1), V["screen_card"], ("AST_005_Screen", "AST_007_Screen"))


def pc_glass():
    m = bpy.data.materials["MP2_Glass"]
    N, L = m.node_tree.nodes, m.node_tree.links
    clear = next(n for n in N if n.type == "BSDF_TRANSPARENT")
    mix = next(n for n in N if n.type == "MIX_SHADER")
    k = next(n for n in N if n.type == "MATH")
    k.inputs[1].default_value = V["glass_reflect"]
    bend, pick, path = N.new("ShaderNodeBsdfRefraction"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeLightPath")
    bend.inputs["IOR"].default_value, bend.inputs["Roughness"].default_value = 1.5, 0
    bend.inputs["Color"].default_value = clear.inputs[0].default_value
    L.new(path.outputs["Is Shadow Ray"], pick.inputs[0]); L.new(bend.outputs[0], pick.inputs[1]); L.new(clear.outputs[0], pick.inputs[2])
    L.new(pick.outputs[0], mix.inputs[1])                                    # the pane bends the view, light still passes through
    clear.inputs[0].default_value = (1, 1, 1, 1)
    bend.inputs["Color"].default_value = (.985, .995, 1, 1)
    eye = math_node(N, L, "MULTIPLY", k.outputs[0], math_node(N, L, "SUBTRACT", 1, path.outputs["Is Shadow Ray"]))
    L.new(eye, mix.inputs[0])                                                # light into the case is not dimmed by the pane
    bpy.data.objects["LGT_PC_Glass_Fill"].data.energy *= V["glass_fill"]
    e = m.copy()
    e.name = "MP2_Glass_Edge"                                                # the cut edge of tempered glass is darker and blue-green
    for n in e.node_tree.nodes:
        if n.type in ("BSDF_REFRACTION", "BSDF_TRANSPARENT"):
            n.inputs["Color"].default_value = (.20, .46, .50, 1)
    for n in ("left", "front", "corner"):
        d = bpy.data.objects[f"AST_002_case_{n}_glass"].data
        d.materials.append(e)
        for f in d.polygons:
            if f.area < .01:
                f.material_index = 1
    card("LGT_Card_PC_Front", (1.75, -.95, 1.12), (.78, -.15, 1.0), (.16, 1.3), V["glass_card"], ("AST_002_case_front_glass",))


def pc_light():
    """Strips become frosted diffusers over a row of LEDs: brighter over each LED, dimmer towards the end of each fan."""
    for name, colour, k, frost in (("MP2_LED", (.012, .25, .95), V["led"], .05), ("MP2_LED_Core", (.07, .50, 1.), V["led_core"], .09), ("MP2_LED_Soft", (.02, .34, .95), .35, .04)):
        N, L, p = nodes(name)
        p.inputs["Base Color"].default_value = (frost * .8, frost * .95, frost * 1.1, 1)
        p.inputs["Emission Color"].default_value = (*colour, 1)
        p.inputs["Roughness"].default_value = .5
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = .35, .12
        x, y, z = position(N, L)
        run = math_node(N, L, "ADD", y, z)
        led = math_node(N, L, "MULTIPLY_ADD", math_node(N, L, "SINE", math_node(N, L, "MULTIPLY", run, 2 * math.pi / .0153)), .14, .86)
        end = math_node(N, L, "ABSOLUTE", math_node(N, L, "SINE", math_node(N, L, "MULTIPLY", math_node(N, L, "SUBTRACT", run, .663), math.pi / .1225)))
        fall = math_node(N, L, "MULTIPLY_ADD", math_node(N, L, "POWER", end, .6), 1 - V["led_low"], V["led_low"])
        L.new(math_node(N, L, "MULTIPLY", math_node(N, L, "MULTIPLY", led, fall), k), p.inputs["Emission Strength"])
    for name, k in (("LGT_PC_Front_Fans", V["fans"]), ("LGT_PC_Front_Face", 1.6), ("LGT_Desk_PC_Pool_L", V["pools"]), ("LGT_Desk_PC_Pool_R", V["pools"])):
        bpy.data.objects[name].data.energy *= k
    for n in ("light_ring", "light_side"):                                   # the pane showed the pump ring a second time
        bpy.data.objects["HW-008_pump__" + n].visible_glossy = False


def router():
    N, L, p = nodes("MP_Router_Front")
    L.new(noise(N, L, 30, 4, *V["router_rough"]), p.inputs["Roughness"])
    p.inputs["IOR"].default_value = 1.46
    N, L, p = nodes("MP_Router_Shell")
    L.new(noise(N, L, 40, 4, .40, .52), p.inputs["Roughness"])
    p.inputs["IOR"].default_value = 1.46
    for n, w in (("face", .0007), ("body", .0009), ("stand", .0012), ("kickstand", .0008)):
        bevel("AST_009_router_" + n, w)
    face = bpy.data.objects["AST_009_router_face"]                           # dark hairline where the front plate meets the shell
    front = max((f for f in face.data.polygons if f.normal.y < -.5), key=lambda f: f.area)
    gap = bpy.data.objects.new("AST_009_router_seam", face.data.copy())
    c = sum((v.co for v in gap.data.vertices), Vector()) / len(gap.data.vertices)
    for v in gap.data.vertices:
        v.co = c + Vector(((v.co.x - c.x) * (1 + .0007 / .0632), v.co.y - c.y, (v.co.z - c.z) * (1 + .0007 / .106))) - front.normal * .0004
    m = bpy.data.materials["MP_Router_Line"].copy()
    m.name = "MP_Router_Seam"
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.02, .02, .022, 1)
    gap.data.materials.clear(); gap.data.materials.append(m)
    for col in face.users_collection:
        col.objects.link(gap)
    gap.parent, gap.matrix_parent_inverse = face.parent, face.matrix_parent_inverse.copy()
    gap.matrix_world = face.matrix_world
    k = bpy.data.objects["LGT_Router_Card"]                                  # closer and higher: the light now falls off down the plate
    k.location, k.data.size, k.data.size_y, k.data.energy = (-1.12, -.62, 1.42), .30, .30, V["router_card"]
    k.rotation_euler = (Vector((-.77, -.05, .88)) - k.location).to_track_quat("-Z", "Y").to_euler()


def cables():
    for name, bow in (("CABLE_C02", .020), ("CABLE_C03", .013)):             # the two white leads lay on the desk like rods
        d = bpy.data.objects[name].data
        s = d.splines[0]
        w = bpy.data.objects[name].matrix_world
        q = [w @ Vector(p.co[:3]) for p in s.points]
        i = next(i for i in range(len(q) - 1) if q[i].x < -.7 and q[i].y > .4 and q[i + 1].y < .1)
        steps = 24
        new = [q[i].lerp(q[i + 1], t / steps) + Vector((bow * math.sin(math.pi * t / steps) ** 2 * math.sin(2.2 * math.pi * t / steps + .5), 0, 0)) for t in range(1, steps)]
        q[i + 1:i + 1] = new
        radius = s.points[0].radius
        t = d.splines.new("POLY")
        t.points.add(len(q) - 1)
        for p, c in zip(t.points, q):
            p.co, p.radius = (*(w.inverted() @ c), 1), radius
        t.use_smooth = True
        d.splines.remove(s)


def spark():
    N, L, p = nodes("MP_Spark_Shell")
    L.new(noise(N, L, (30, 5200, 5200), 2, *V["spark_rough"]), p.inputs["Roughness"])
    n, t = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ")     # straight brushing: along the front, and front to back on the sides
    L.new(N.new("ShaderNodeNewGeometry").outputs["Normal"], n.inputs[0])
    side = math_node(N, L, "GREATER_THAN", math_node(N, L, "ABSOLUTE", n.outputs[0]), .7)
    L.new(math_node(N, L, "SUBTRACT", 1, side), t.inputs[0]); L.new(side, t.inputs[1])
    L.new(t.outputs[0], p.inputs["Tangent"])
    p.inputs["Metallic"].default_value, p.inputs["Anisotropic"].default_value = 1, V["spark_aniso"]
    x, y, z = position(N, L)                                                 # hairline gaps: cover to body, front frame to body
    near = [math_node(N, L, "LESS_THAN", math_node(N, L, "ABSOLUTE", math_node(N, L, "SUBTRACT", s, at)), .00035) for s, at in ((z, .7965), (y, .0790))]
    behind = math_node(N, L, "GREATER_THAN", y, .0787)
    line = math_node(N, L, "MULTIPLY", math_node(N, L, "MAXIMUM", *near), behind)
    tint(N, L, p, math_node(N, L, "MULTIPLY_ADD", line, -.93, 1))
    N, L, p = nodes("MP_Spark_Plate")
    p.inputs["Metallic"].default_value = 1
    p.inputs["Roughness"].default_value = .21


def keyboard():
    for name in ("MP_Key_White", "MP_Key_Navy"):
        N, L, p = nodes(name)
        tint(N, L, p, per_object(N, L, .92, 1.03))
        next(n for n in N if n.type == "BUMP").inputs["Strength"].default_value = .32
    N, L, p = nodes("MP_Key_Teal")
    L.new(noise(N, L, 90, 3, .42, .56), p.inputs["Roughness"])
    N, L, p = nodes("MP_Keyboard_Case_Metal")
    L.new(noise(N, L, 45, 4, .37, .41), p.inputs["Roughness"])
    p.inputs["Base Color"].default_value = (.055, .055, .058, 1)
    bevel("AST_006_kb_case", .0010)


def mouse():
    N, L, p = nodes("MP_Mouse_Pads")                                         # rubber
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .68, .22
    N, L, p = nodes("MP_Mouse_Buttons")                                      # plastic, a little smoother where fingers rest
    L.new(noise(N, L, 38, 3, .40, .56), p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = .36
    N, L, p = nodes("MP_Mouse_Wheel_Metal")
    L.new(noise(N, L, 700, 2, .20, .33), p.inputs["Roughness"])


def codex():
    N, L, p = nodes("MP_Codex_Rim_Frosted")
    next(n for n in N if n.type == "MATH").inputs[1].default_value = V["codex_glow"]
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = .68, 1.46
    p.inputs["Base Color"].default_value = (.30, .42, .37, 1)
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = .3, .16
    L.new(noise(N, L, 60, 3, .28, .40), p.inputs["Roughness"])


def desk():
    nodes("MP_Desk_Black_Oak")[2].inputs["Specular IOR Level"].default_value = V["desk_spec"]
    N, L, p = nodes("MP_Mat_Black_Weave")
    L.new(noise(N, L, 14, 3, .78, .92), p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = .12
    nodes("MP_Mat_Edge_Thread")[2].inputs["Base Color"].default_value = (V["thread"], V["thread"], V["thread"] * 1.1, 1)


def wall():
    N, L, p = nodes("MP_Slat_Black_Wood")
    tint(N, L, p, per_object(N, L, .62, 1.55))                               # no two slats are the same
    N, L, p = nodes("MP_Panel_Charcoal")
    L.new(noise(N, L, 2.2, 4, .54, .60), p.inputs["Roughness"])
    tint(N, L, p, noise(N, L, 1.4, 4, .96, 1.05))


def sign():
    """Painted faces on brushed aluminium returns; the wall lights do more of the work, the letters less."""
    for name, k in (("MP_Sign_White_Acrylic", V["sign_white"]), ("MP_Sign_Blue", V["sign_blue"])):
        N, L, p = nodes(name)
        g = N.new("ShaderNodeSeparateXYZ")
        L.new(N.new("ShaderNodeNewGeometry").outputs["Normal"], g.inputs[0])
        face = math_node(N, L, "GREATER_THAN", math_node(N, L, "ABSOLUTE", g.outputs[1]), .35)
        metal = N.new("ShaderNodeBsdfPrincipled")
        metal.inputs["Base Color"].default_value = (.30, .31, .33, 1) if "White" in name else (.02, .11, .30, 1)
        metal.inputs["Metallic"].default_value, metal.inputs["Roughness"].default_value = 1, .34
        mix = N.new("ShaderNodeMixShader")
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        L.new(face, mix.inputs[0]); L.new(metal.outputs[0], mix.inputs[1]); L.new(p.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
        p.inputs["Emission Strength"].default_value = k
        L.new(noise(N, L, 25, 3, .30, .42), p.inputs["Roughness"])
    nodes("MP_Sign_Edge_Glow")[2].inputs["Emission Strength"].default_value = V["sign_edge"]
    nodes("MP_Sign_Silver")[2].inputs["Emission Strength"].default_value = V["sign_silver"]
    for o in bpy.data.objects:
        if o.type == "CURVE" and o.name.startswith("AST_014_Sign_") and not o.name.endswith(("EdgeGlow", "Tagline")):
            c = o.data                                                       # wider bevel, same outline
            c.offset, c.bevel_depth, c.bevel_resolution, c.extrude = c.bevel_depth - V["sign_bevel"], V["sign_bevel"], 4, V["sign_depth"]


ALL = (monitors, pc_glass, pc_light, router, cables, spark, keyboard, mouse, codex, desk, wall, sign, render)


def apply(skip=()):
    for f in ALL:
        if f.__name__ not in skip:
            f()


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "save":
        path = os.path.abspath(a[1])
        assert not os.path.exists(path), "versions are never overwritten"
        apply()
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("SAVED", path)
