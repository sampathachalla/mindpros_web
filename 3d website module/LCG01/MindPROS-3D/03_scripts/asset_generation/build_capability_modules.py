"""Build the four MindPROS capability modules (NB-07 to NB-10) from the requirement modules' master package.

Run after build_requirement_modules.py. It adds objects and does not save. Package geometry is shared by all eight
modules. The lighter titanium is assigned per object, so the graphite modules are not affected.
"""
import math
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "utilities"), str(SCRIPTS / "asset_generation")]
from capability_icons import ICONS
from mp_build import Surface, plate, put, strips

PARTS = "CAPABILITY_MODULES"
objects = bpy.data.objects
if bpy.data.collections[PARTS].objects:
    raise SystemExit("This file already contains capability modules")

# Reveal order mirrors the requirement modules: inner front, inner rear, outer rear, outer front.
PLACES = {"TALENT": (7.8, -3.8), "PRODUCT_ENGINEERING": (7.8, 4.6),
          "AI_PROGRAM_DELIVERY": (12.3, 4.6), "DATA_CENTER_OPERATIONS": (12.3, -3.8)}
# Each route follows the middle of the module's existing trace group, starting at the processor.
ROUTES = {
    "TALENT": [(3.25, -2.1), (3.9, -2.1), (5.6, -3.8), (6.32, -3.8)],
    "PRODUCT_ENGINEERING": [(3.25, 2.3), (3.6, 2.3), (5.9, 4.6), (6.32, 4.6)],
    "AI_PROGRAM_DELIVERY": [(3.25, 1.0), (11.5, 1.0), (12.3, 1.8), (12.3, 3.12)],
    "DATA_CENTER_OPERATIONS": [(3.25, -0.6), (11.5, -0.6), (12.3, -1.4), (12.3, -2.32)],
}

titanium = Surface.copy_of("MAT_PROC_TITANIUM", "MAT_MODULE_TITANIUM")
titanium.shader.inputs["Base Color"].default_value = (0.60, 0.585, 0.565, 1)
icon, route = bpy.data.materials["MAT_MODULE_ICON"], bpy.data.materials["MAT_MODULE_PATHWAY"]
root, half = objects["CTRL_MOTHERBOARD"], objects["CTRL_MODULE_TEAM"]["channel_length"]

for name, place in PLACES.items():
    control = objects[f"CTRL_MODULE_{name}"]
    control.location = (*place, 0.0)
    objects[f"MODULE_OUTLINE_{name}"].location.xy = place
    control["signal"], control["channel_head"], control["activation"] = -0.2, -0.2, 0.0
    control["channel_length"] = half
    for part in ("SUBSTRATE", "CONTACTS", "BODY", "RIM", "CHANNEL", "TOP", "RECESS"):
        ob = objects[f"TEAM_{part}"].copy()
        ob.animation_data_clear()
        ob.name = f"{name}_{part}"
        put(ob, PARTS, control)
        if part in ("BODY", "RIM", "TOP"):
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = titanium.mat
    for i, piece in enumerate(ICONS[name]):
        plate(f"{name}_ICON_{i + 1}", piece, 0.303, 0.362, icon, PARTS, control, 0.007)
    path = strips(f"PATHWAY_{name}", [ROUTES[name]], 0.06, 0.012, route, "CIRCUIT_PATHWAYS", root)
    path["path_length"] = sum(math.dist(a, b) for a, b in zip(ROUTES[name], ROUTES[name][1:]))
print("CAPABILITY MODULES BUILT")
