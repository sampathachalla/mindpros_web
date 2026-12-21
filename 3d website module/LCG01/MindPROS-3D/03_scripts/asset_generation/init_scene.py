"""Build the empty LCG01 Scene 01 setup: settings, collections, camera and light controllers.

blender -b --factory-startup --python init_scene.py -- <new working .blend>
"""
import math
import os
import sys

import bpy

COLLECTIONS = [
    "ENVIRONMENT", "MOTHERBOARD", "CENTRAL_PROCESSOR", "REQUIREMENT_MODULES", "CAPABILITY_MODULES",
    "PROCESSOR_INTERNALS", "SEMICONDUCTOR_WORLD", "FUNCTIONAL_UNITS", "CIRCUIT_PATHWAYS",
    "ELECTRICAL_EFFECTS", "LIGHTING", "CAMERAS", "CONTROLLERS",
]

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "LCG01_S01"

# 1 Blender unit = 1 cm, so a real motherboard is about 30 units wide.
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
scene.unit_settings.length_unit = "CENTIMETERS"

scene.frame_start, scene.frame_end = 1, 180
scene.render.fps, scene.render.fps_base = 30, 1.0
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 50
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//../../../../05_renders/test_frames/LCG01_S01_"

scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0

groups = {}
for name in COLLECTIONS:
    groups[name] = bpy.data.collections.new(name)
    scene.collection.children.link(groups[name])


def add(name, data, group, location=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, data)
    ob.location = location
    ob.parent = parent
    groups[group].objects.link(ob)
    return ob


def empty(name, shape, size, **kwargs):
    ob = add(name, None, "CONTROLLERS", **kwargs)
    ob.empty_display_type = shape
    ob.empty_display_size = size
    return ob


def track(ob, goal):
    constraint = ob.constraints.new("TRACK_TO")
    constraint.target = goal
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"


# Rotate or move CTRL_CAMERA to orbit or travel; move CTRL_CAMERA_TARGET to re-aim.
camera_control = empty("CTRL_CAMERA", "CIRCLE", 10)
camera_target = empty("CTRL_CAMERA_TARGET", "SPHERE", 1)
camera_data = bpy.data.cameras.new("CAM_MAIN")
camera_data.lens = 50
camera_data.clip_start, camera_data.clip_end = 0.1, 2000
camera_data.dof.focus_object = camera_target
camera = add("CAM_MAIN", camera_data, "CAMERAS", (0, -60, 35), camera_control)
track(camera, camera_target)
scene.camera = camera

# CTRL_LIGHTING["master_intensity"] scales every light together.
light_control = empty("CTRL_LIGHTING", "CUBE", 5)
light_control["master_intensity"] = 1.0
light_control.id_properties_ui("master_intensity").update(min=0.0, soft_max=3.0, description="Scales all lights")
for name, location, energy, size in (
    ("LIGHT_KEY", (-40, -40, 50), 30000.0, 30),
    ("LIGHT_FILL", (45, -30, 30), 10000.0, 40),
    ("LIGHT_RIM", (10, 50, 40), 20000.0, 25),
):
    data = bpy.data.lights.new(name, "AREA")
    data.size = size
    light = add(name, data, "LIGHTING", location, light_control)
    light["base_energy"] = energy
    track(light, light_control)
    driver = data.driver_add("energy").driver
    driver.type = "SCRIPTED"
    for variable, ob, prop in (("base", light, "base_energy"), ("master", light_control, "master_intensity")):
        item = driver.variables.new()
        item.name = variable
        item.targets[0].id = ob
        item.targets[0].data_path = f'["{prop}"]'
    driver.expression = "base * master"

world = bpy.data.worlds.new("WORLD_MINDPROS")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
background.inputs["Color"].default_value = (0.01, 0.012, 0.018, 1)
background.inputs["Strength"].default_value = 1.0

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False)
print("SAVED", target)
