"""Scene 01, Step 01: The Motherboard Awakening, frames 1-30. Run after build_motherboard.py.

Saves to the path after "--". Refuses to overwrite.
"""
import os
import sys

import bpy

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene = bpy.context.scene
objects, groups = bpy.data.objects, bpy.data.collections
BLUE = (0.06, 0.32, 1.0)
PULSE_START, PULSE_END = 0.5, 5.3  # distance along the pathway at frames 11 and 30


def drive(owner, prop, expression, **variables):
    driver = owner.driver_add(prop).driver
    driver.type = "SCRIPTED"
    for name, (ob, path) in variables.items():
        item = driver.variables.new()
        item.name = name
        item.targets[0].id, item.targets[0].data_path = ob, path
    driver.expression = expression


def curves_of(ob):
    return [c for layer in ob.animation_data.action.layers for strip in layer.strips
            for bag in strip.channelbags for c in bag.fcurves]


def animate(ob, path, keys, interpolation="BEZIER"):
    for frame, value in keys.items():
        if path.startswith("["):
            ob[path[2:-2]] = value
        else:
            setattr(ob, path, value)
        ob.keyframe_insert(path, frame=frame)
    for curve in curves_of(ob):
        if curve.data_path != path:
            continue
        for i, key in enumerate(curve.keyframe_points):
            key.interpolation = interpolation
            # The last key keeps its speed so Step 02 can continue without a stop.
            kind = "AUTO_CLAMPED" if i == 0 else "VECTOR" if i == len(curve.keyframe_points) - 1 else "AUTO"
            key.handle_left_type = key.handle_right_type = kind
        curve.update()


# ---------- energy pulse ----------

hero = objects["TRACE_HERO"]
pulse = objects.new("CTRL_PULSE", None)
pulse.empty_display_type, pulse.empty_display_size = "SPHERE", 0.3
groups["CONTROLLERS"].objects.link(pulse)
pulse["head"], pulse["strength"] = PULSE_START, 0.0
for name in ("head", "strength"):
    hero[f"pulse_{name}"] = 0.0
    drive(hero, f'["pulse_{name}"]', "v", v=(pulse, f'["{name}"]'))

mat = bpy.data.materials["MAT_COPPER"].copy()
mat.name = "MAT_COPPER_PULSE"
hero.data.materials[0] = mat
nodes, links = mat.node_tree.nodes, mat.node_tree.links
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")


def attribute(name, kind):
    node = nodes.new("ShaderNodeAttribute")
    node.attribute_name, node.attribute_type = name, kind
    return node.outputs["Fac"]


def math_node(operation, a, b=None):
    node = nodes.new("ShaderNodeMath")
    node.operation = operation
    for socket, value in zip(node.inputs, (a, b)):
        if isinstance(value, (int, float)):
            socket.default_value = value
        elif value is not None:
            links.new(value, socket)
    return node.outputs[0]


def smooth(value, low, high, start, end):
    node = nodes.new("ShaderNodeMapRange")
    node.interpolation_type = "SMOOTHSTEP"
    links.new(value, node.inputs["Value"])
    for name, number in (("From Min", low), ("From Max", high), ("To Min", start), ("To Max", end)):
        node.inputs[name].default_value = number
    return node.outputs["Result"]


def decay(distance, rate):
    return math_node("EXPONENT", math_node("MULTIPLY", distance, -rate))


behind = math_node("SUBTRACT", attribute("pulse_head", "OBJECT"), attribute("trace_s", "GEOMETRY"))
front = smooth(behind, 0.0, 0.06, 0.0, 1.0)                     # nothing is lit ahead of the pulse
behind = math_node("MAXIMUM", behind, 0.0)
glow = math_node("ADD", math_node("MULTIPLY", decay(behind, 12), 11.0),  # concentrated leading edge
                 math_node("MULTIPLY", decay(behind, 2.2), 2.2))         # short trail
narrow = smooth(math_node("ABSOLUTE", attribute("trace_u", "GEOMETRY")), 0.15, 0.8, 1.0, 0.08)
glow = math_node("MULTIPLY", math_node("MULTIPLY", glow, front), narrow)
glow = math_node("MULTIPLY", glow, attribute("pulse_strength", "OBJECT"))
shader.inputs["Emission Color"].default_value = (*BLUE, 1)
links.new(glow, shader.inputs["Emission Strength"])

data = bpy.data.lights.new("LIGHT_PULSE", "POINT")
data.color, data.shadow_soft_size = BLUE, 0.06
light = objects.new("LIGHT_PULSE", data)
light.location = (0, 0, 0.16)
groups["ELECTRICAL_EFFECTS"].objects.link(light)
follow = light.constraints.new("FOLLOW_PATH")
follow.target, follow.use_fixed_location = objects["PATH_PULSE"], True
drive(follow, "offset_factor", "head / length", head=(pulse, '["head"]'), length=(hero, '["path_length"]'))
drive(data, "energy", "5 * strength", strength=(pulse, '["strength"]'))

animate(pulse, '["head"]', {11: PULSE_START, 30: PULSE_END}, "LINEAR")
animate(pulse, '["strength"]', {10: 0.0, 13: 1.0}, "BEZIER")


# ---------- camera ----------

dolly, aim, camera = objects["CTRL_CAMERA"], objects["CTRL_CAMERA_TARGET"], objects["CAM_MAIN"]
camera.location = (0, 0, 0)  # the camera now sits exactly on its controller
animate(dolly, "location", {1: (-0.45, -12.7, 0.80), 10: (-0.45, -12.25, 0.88), 20: (-0.6, -10.95, 1.35), 30: (-0.95, -9.3, 2.2)})
animate(aim, "location", {1: (-0.45, -9.1, 0), 10: (-0.48, -8.75, 0), 20: (-0.65, -6.6, 0), 30: (-1.05, -3.6, 0)})

focus = objects.new("CTRL_FOCUS", None)
focus.empty_display_size = 0.3
groups["CONTROLLERS"].objects.link(focus)
focus.constraints.new("COPY_LOCATION").target = light  # focus travels with the pulse
camera.data.lens = 40
camera.data.clip_start = 0.05
camera.data.dof.use_dof = True
camera.data.dof.focus_object = focus
camera.data.dof.aperture_fstop = 1.4


# ---------- lighting ----------

control = objects["CTRL_LIGHTING"]
data = bpy.data.lights.new("LIGHT_BLUE_RIM", "AREA")
data.color, data.size = (0.25, 0.5, 1.0), 14
rim = objects.new("LIGHT_BLUE_RIM", data)
rim.location, rim.parent = (9, 24, 7), control
rim["base_energy"] = 2500.0
groups["LIGHTING"].objects.link(rim)
track = rim.constraints.new("TRACK_TO")
track.target, track.track_axis, track.up_axis = control, "TRACK_NEGATIVE_Z", "UP_Y"
drive(data, "energy", "base * master", base=(rim, '["base_energy"]'), master=(control, '["master_intensity"]'))
animate(control, '["master_intensity"]', {1: 0.05, 10: 0.16, 20: 0.36, 30: 0.65})

if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = True
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
