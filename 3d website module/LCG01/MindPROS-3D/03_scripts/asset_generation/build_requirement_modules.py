"""Build the four customer requirement modules from one shared master package (NB-03 to NB-06).

Run after the motherboard and processor exist. It adds objects and does not save. All four modules use the same
package data, so editing one package part changes it on every module. Only the icons differ.
"""
import math
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "utilities"), str(SCRIPTS / "asset_generation")]
from module_icons import ICONS, RECESS
from mp_build import Surface, boxes, empty, plate, put, rounded, strips

PARTS = "REQUIREMENT_MODULES"
if bpy.data.collections[PARTS].objects:
    raise SystemExit("This file already contains requirement modules")

BLUE = (0.06, 0.32, 1.0)
GOLD = bpy.data.materials["MAT_GOLD"]
root = bpy.data.objects["CTRL_MOTHERBOARD"]

# Positions in reveal order, so the camera can travel outward from the processor and around the group.
# The four footprints are identical; this only changes which module stands on which one.
PLACES = {"TEAM": (-7.8, -3.8), "SYSTEM": (-7.8, 4.6), "INFRASTRUCTURE": (-12.3, 4.6), "MISSION": (-12.3, -3.8)}
# Each route follows the middle of the module's existing trace group, starting at the processor.
ROUTES = {
    "TEAM": [(-3.25, -2.1), (-3.9, -2.1), (-5.6, -3.8), (-6.32, -3.8)],
    "SYSTEM": [(-3.25, 2.3), (-3.6, 2.3), (-5.9, 4.6), (-6.32, 4.6)],
    "INFRASTRUCTURE": [(-3.25, 1.0), (-11.5, 1.0), (-12.3, 1.8), (-12.3, 3.12)],
    "MISSION": [(-3.25, -0.6), (-11.5, -0.6), (-12.3, -1.4), (-12.3, -2.32)],
}


# ---------- materials ----------

ceramic = Surface("MAT_MODULE_CERAMIC", (0.020, 0.0205, 0.023), 0, 0.5)
ceramic.rough(ceramic.noise(5), 0.42, 0.56)
ceramic.bump(ceramic.noise(80, detail=2), 0.2)
recess = Surface("MAT_MODULE_RECESS", (0.010, 0.0105, 0.012), 0, 0.42)
recess.rough(recess.noise(5), 0.36, 0.46)
base = Surface("MAT_MODULE_SUBSTRATE", (0.085, 0.085, 0.092), 0.85, 0.42)
base.rough(base.noise(6), 0.36, 0.48)
channel = Surface("MAT_MODULE_CHANNEL", (0.22, 0.24, 0.27), 0, 0.5)
channel.travelling_glow(BLUE, "trace_s", "channel_head", edge=6, decay=4, steady=1.4)
route = Surface.copy_of("MAT_COPPER", "MAT_MODULE_PATHWAY")
route.travelling_glow(BLUE, "trace_s", "signal", edge=8, decay=2.5, steady=0.45)
icon_silver = Surface("MAT_MODULE_ICON", (0.76, 0.76, 0.77), 1, 0.24)
icon_silver.rough(icon_silver.noise(8), 0.19, 0.29)
icon_silver.emit((0.8, 0.9, 1.0), icon_silver.math("MULTIPLY", icon_silver.attribute("activation", "OBJECT"), 0.10))


# ---------- master package ----------

master = bpy.data.objects["CTRL_MODULE_TEAM"]
contacts = []
for side in range(4):
    for i in range(14):
        t = (i - 6.5) * 0.17  # same spacing as the pads on the board
        top, edge = (t, -1.36), (t, -1.502)
        c, s = round(math.cos(side * math.pi / 2)), round(math.sin(side * math.pi / 2))
        turn = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c)
        size = (lambda w, d: (w, d) if side % 2 == 0 else (d, w))
        contacts.append(((*turn(top), 0.106), (*size(0.09, 0.22), 0.012), 0))
        contacts.append(((*turn(edge), 0.058), (*size(0.09, 0.012), 0.092), 0))

# The channel runs close to the edge to leave the largest possible recess for the icon.
ring = rounded(2.24, 2.24, 0.16)
right = [(0, -1.12)] + ring[27:] + ring[:9] + [(0, 1.12)]
package = {
    "SUBSTRATE": plate("MODULE_SUBSTRATE", [rounded(3.0, 3.0, 0.22, 1)], 0.012, 0.10, base.mat, PARTS, master, 0.008),
    "CONTACTS": boxes("MODULE_CONTACTS", contacts, GOLD, PARTS, master, 0.002),
    "BODY": plate("MODULE_BODY", [rounded(2.46, 2.46, 0.17)], 0.10, 0.30, ceramic.mat, PARTS, master, 0.004),
    "RIM": plate("MODULE_RIM", [rounded(2.46, 2.46, 0.17), rounded(2.35, 2.35, 0.14)], 0.298, 0.38, ceramic.mat, PARTS, master, 0.012),
    "CHANNEL": strips("MODULE_CHANNEL", [right, [(-x, y) for x, y in right]], 0.12, 0.03, channel.mat, PARTS, master),
    "TOP": plate("MODULE_TOP", [rounded(2.13, 2.13, 0.15), rounded(RECESS, RECESS, 0.12)], 0.298, 0.38, ceramic.mat, PARTS, master, 0.014),
    "RECESS": plate("MODULE_RECESS", [rounded(RECESS + 0.02, RECESS + 0.02, 0.13)], 0.296, 0.305, recess.mat, PARTS, master),
}
package["CHANNEL"].location.z = 0.301
half = sum(math.dist(a, b) for a, b in zip(right, right[1:]))


# ---------- four modules ----------

for name, place in PLACES.items():
    control = bpy.data.objects[f"CTRL_MODULE_{name}"]
    control.location = (*place, 0.0)
    bpy.data.objects[f"MODULE_OUTLINE_{name}"].location.xy = place
    control["signal"], control["channel_head"], control["activation"] = -0.2, -0.2, 0.0
    control["channel_length"] = half
    for part, source in package.items():
        ob = source if name == "TEAM" else put(source.copy(), PARTS, control)
        ob.name = f"{name}_{part}"
    for i, piece in enumerate(ICONS[name]):
        plate(f"{name}_ICON_{i + 1}", piece, 0.303, 0.362, icon_silver.mat, PARTS, control, 0.007)
    path = strips(f"PATHWAY_{name}", [ROUTES[name]], 0.06, 0.012, route.mat, "CIRCUIT_PATHWAYS", root)
    path["path_length"] = sum(math.dist(a, b) for a, b in zip(ROUTES[name], ROUTES[name][1:]))
print("REQUIREMENT MODULES BUILT")
