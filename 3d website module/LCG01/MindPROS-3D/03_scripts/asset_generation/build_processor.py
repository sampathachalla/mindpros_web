"""Build the modular MindPROS processor from reference NB-02, seated in the motherboard socket.

Run after the motherboard exists. It adds objects and does not save. Every part hangs from a PROC_LAYER_ or
PROC_MOUNT_ empty on the processor axis, so Scene 03 can separate the layers by moving those empties along Z.
"""
import math
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / "utilities"), str(SCRIPTS / "asset_generation")]
from mindpros_logo import BOUNDS, SHAPES, outlines
from mp_build import Surface, boxes, empty, plate, put, rounded, strips

if "CTRL_PROCESSOR" in bpy.data.objects:
    raise SystemExit("This file already contains a processor")

PARTS = "CENTRAL_PROCESSOR"
SEAT = 0.30            # bottom of the processor above the board, clear of the socket contacts
BLUE = (0.06, 0.32, 1.0)
LOGO_BLUE = (0.0, 0.407, 0.838)  # #00ABEC in linear color
LOGO_WIDTH = 2.3
GOLD = bpy.data.materials["MAT_GOLD"]
CERAMIC = bpy.data.materials["MAT_CERAMIC_DARK"]
COPPER = bpy.data.materials["MAT_COPPER_MASKED"]


# ---------- materials ----------

def brushed(name, color, low, high, strength, anisotropic):
    """Straight brushing along X. Cycles uses the anisotropic input; Eevee shows the grain through bump only."""
    surface = Surface(name, color, 1, (low + high) / 2)
    grain = surface.noise(3, (0.35, 55, 55), 5)
    surface.rough(grain, low, high)
    surface.bump(grain, strength)
    surface.shader.inputs["Anisotropic"].default_value = anisotropic
    tangent = surface.nodes.new("ShaderNodeCombineXYZ")
    tangent.inputs[0].default_value = 1
    surface.links.new(tangent.outputs[0], surface.shader.inputs["Tangent"])
    return surface.mat


TITANIUM = brushed("MAT_PROC_TITANIUM", (0.47, 0.45, 0.43), 0.24, 0.40, 0.22, 0.75)
FRAME = brushed("MAT_PROC_TITANIUM_DARK", (0.27, 0.26, 0.25), 0.34, 0.46, 0.10, 0.4)
polished = Surface("MAT_PROC_POLISHED_EDGE", (0.68, 0.67, 0.66), 1, 0.14)
polished.rough(polished.noise(6), 0.10, 0.19)
graphite = Surface("MAT_PROC_GRAPHITE", (0.013, 0.0135, 0.016), 0, 0.5)
graphite.rough(graphite.noise(4), 0.42, 0.56)
graphite.bump(graphite.noise(90, detail=2), 0.15)
channel = Surface("MAT_PROC_LIGHT_CHANNEL", (0.22, 0.24, 0.27), 0, 0.5)
channel.travelling_glow(BLUE, "trace_s", "perimeter_head", edge=7, decay=3, steady=1.6)
contact = Surface.copy_of("MAT_GOLD", "MAT_PROC_CONTACT_ACTIVE")
contact.travelling_glow(BLUE, "order", "contact_head", edge=2.5, decay=2.5, steady=0.06)
logo_silver = Surface("MAT_LOGO_SILVER", (0.78, 0.78, 0.79), 1, 0.2)
logo_silver.rough(logo_silver.noise(8), 0.16, 0.25)
logo_silver.emit((0.8, 0.9, 1.0), logo_silver.math("MULTIPLY", logo_silver.attribute("logo_strength", "OBJECT"), 0.12))
logo_blue = Surface("MAT_LOGO_BLUE", LOGO_BLUE, 0.35, 0.28)
logo_blue.emit(LOGO_BLUE, logo_blue.math("MULTIPLY", logo_blue.attribute("logo_strength", "OBJECT"), 0.55))


# ---------- controllers and mounting positions ----------

root = empty("CTRL_PROCESSOR", bpy.data.objects["CTRL_MOTHERBOARD"], (0, 0, SEAT), 3, "CUBE")
root["contact_head"], root["perimeter_head"], root["logo_strength"] = -0.2, -0.2, 0.0


def layer(name, height=0.0, kind="LAYER"):
    return empty(f"PROC_{kind}_{name}", root, (0, 0, height), 0.6, "SINGLE_ARROW")


contacts, substrate, frame, light, spreader = (layer(n) for n in ("CONTACTS", "SUBSTRATE", "FRAME", "LIGHT_CHANNEL", "HEAT_SPREADER"))
# Empty space for the detailed layers of Scene 03: 3.0 cm wide, from 0.16 to 0.46 above the processor seat.
for name, height, reference in (("DIE_SUBSTRATE", 0.16, "NB-14"), ("SILICON_DIE", 0.26, "NB-13"),
                                ("THERMAL_INTERFACE", 0.38, "NB-12"), ("CONTACT_LAYER", 0.0, "NB-15")):
    mount = layer(name, height, "MOUNT")
    mount["reference_id"], mount["cavity_cm"] = reference, [3.0, 3.0, 0.30]


# ---------- substrate and electrical contacts ----------

plate("PROC_SUBSTRATE", [rounded(4.70, 4.70, 0.16, 1)], 0, 0.16, graphite.mat, PARTS, substrate, 0.006)
for i, z in enumerate((0.045, 0.08, 0.115)):
    plate(f"PROC_SUBSTRATE_LINE_{i + 1}", [rounded(4.704, 4.704, 0.161, 1)], z, z + 0.006, COPPER, PARTS, substrate)

pads = []
for side in range(4):
    for i in range(30):
        t = (i - 14.5) * 0.115
        # side 0 is the front edge, where the pulse arrives; order is distance from there around the edge
        x, y = ((t, -2.19), (2.19, t), (t, 2.19), (-2.19, t))[side]
        order = (abs(t), 2.19 + t + 2.19, 6.57 + 2.19 - abs(t), 2.19 + t + 2.19)[side]
        size = (0.066, 0.12, 0.012) if side % 2 == 0 else (0.12, 0.066, 0.012)
        pads.append(((x, y, 0.166), size, order))
boxes("PROC_CONTACTS_PERIMETER", pads, contact.mat, PARTS, contacts, 0.003, "order")
boxes("PROC_CONTACTS_UNDERSIDE", [(((i - 14.5) * 0.14, (j - 14.5) * 0.14, -0.006), (0.08, 0.08, 0.012), 0)
                                  for i in range(30) for j in range(30)], GOLD, PARTS, contacts)


# ---------- frame and perimeter light channel ----------

plate("PROC_GASKET", [rounded(4.04, 4.04, 0.34, 1), rounded(3.0, 3.0, 0.2)], 0.16, 0.22, CERAMIC, PARTS, frame, 0.008)
plate("PROC_FRAME", [rounded(3.96, 3.96, 0.34, 1), rounded(3.44, 3.44, 0.46)], 0.22, 0.47, FRAME, PARTS, frame, 0.02)
plate("PROC_CHANNEL_FLOOR", [rounded(3.43, 3.43, 0.455), rounded(3.0, 3.0, 0.24)], 0.22, 0.33, CERAMIC, PARTS, light)
ring = rounded(3.28, 3.28, 0.38)
right = [(0, -1.64)] + ring[27:] + ring[:9] + [(0, 1.64)]
strip = strips("PROC_LIGHT_CHANNEL", [right, [(-x, y) for x, y in right]], 0.26, 0.035, channel.mat, PARTS, light)
strip.location.z = 0.33
strip["path_length"] = sum(math.dist(a, b) for a, b in zip(right, right[1:]))


# ---------- heat spreader with recessed logo ----------

scale = LOGO_WIDTH / (BOUNDS[2] - BOUNDS[0])
middle = ((BOUNDS[0] + BOUNDS[2]) / 2, (BOUNDS[1] + BOUNDS[3]) / 2)


def placed(path):
    return [[tuple(((x - middle[0]) * scale, (middle[1] - y) * scale) for x, y in point) for point in outline]
            for outline in outlines(path)]


plate("PROC_SPREADER_BODY", [rounded(3.12, 3.12, 0.30)], 0.46, 0.61, polished.mat, PARTS, spreader, 0.035)
plate("PROC_SPREADER_SURFACE", [rounded(3.03, 3.03, 0.27)], 0.60, 0.65, TITANIUM, PARTS, spreader, 0.004,
      [outline for _, path in SHAPES.values() for outline in placed(path)])
logo = empty("PROC_LOGO", spreader, (0, 0, 0), 0.8, "CIRCLE")
for name, (color, path) in SHAPES.items():
    mat = logo_silver.mat if color == "#FFFFFF" else logo_blue.mat
    plate(f"LOGO_{name}", [], 0.605, 0.622, mat, PARTS, logo, 0.003, placed(path))
print("PROCESSOR BUILT")
