"""Build the Fit unit: a task scheduler that routes one signal to the right kind of resource.

Pathway A is one block (an individual specialist), B a coordinated group (an integrated team) and C a larger cluster
(a managed program). Import it from a scene step that already has the Clarity unit. It does not save. The outer body
shares Clarity's meshes. Positions are in cm around MICRO_MOUNT_FIT: the signal enters at the corner toward the core,
runs away from it in +Y through one of the pathways, and leaves on the +X side toward Continuity.
"""
import math

import bpy

from mp_build import Surface, boxes, empty, mirror_property, strips

if "UNIT_FIT_SCHEDULER" in bpy.data.objects:
    raise SystemExit("This file already contains the Fit unit")

PARTS, BLUE, DECK = "UNIT_FIT", (0.06, 0.32, 1.0), 0.22
objects, material = bpy.data.objects, bpy.data.materials
existing = set(objects)
unit = empty("UNIT_FIT_SCHEDULER", objects["MICRO_MOUNT_FIT"], size=1, shape="CUBE")
body = empty("UNIT_FIT_BODY", unit, size=1, shape="SINGLE_ARROW")
# One control per stage. activity is how far the signal has come; preview is the low light of an available pathway.
controls = {name: empty(f"FIT_{name}", body, size=0.4, shape="CIRCLE") for name in ("ROUTING", "PATHWAY_A", "PATHWAY_B", "PATHWAY_C", "COLLECTOR")}
for control in controls.values():
    control["activity"], control["preview"] = -0.2, 0.0


# ---------- materials ----------

def scheduler(source, name, low):
    """The Clarity unit's material, plus the low preview light."""
    surface = Surface.copy_of(source, name)
    strength = surface.shader.inputs["Emission Strength"]
    glow = strength.links[0].from_socket
    surface.links.new(surface.math("ADD", glow, surface.math("MULTIPLY", surface.attribute("preview", "OBJECT"), low)), strength)
    return surface.mat


LOGIC = scheduler("MAT_UNIT_LOGIC", "MAT_SCHEDULER_LOGIC", 0.8)
LINK = scheduler("MAT_UNIT_LINK", "MAT_SCHEDULER_LINK", 0.8)


# ---------- parts ----------

for part in ("GLASS", "DECK", "BORDER"):
    source = objects[f"CLARITY_{part}"]
    ob = objects.new(f"FIT_{part}", source.data)
    bpy.data.collections[PARTS].objects.link(ob)
    ob.parent, ob.location = body, source.location


def cells(name, stage, items, bevel=0.012):
    """items: (x, y, size across, size along, underside, height, order)"""
    return boxes(name, [((x, y, z + h / 2), (w, d, h), order) for x, y, w, d, z, h, order in items], LOGIC, PARTS, controls[stage], bevel, "order")


def wires(name, stage, paths, offset, width=0.07, height=0.04, level=DECK):
    ob = strips(name, paths, width, height, LINK, PARTS, controls[stage])
    ob.location.z = level
    for item in ob.data.attributes["trace_s"].data:
        item.value += offset
    return ob


# Routing: the input from the corner, the router and its pointer.
A, B, C, ROUTER = -0.95, -0.20, 0.72, -0.90
wires("FIT_INPUT", "ROUTING", [[(1.345, -1.345), (1.2, -1.2), (0.05, -1.2), (B, -0.95)]], 0.0, 0.10, 0.06)
cells("FIT_ROUTER", "ROUTING", [(B, ROUTER, 0.36, 0.36, DECK, 0.12, 1.75)])
pointer = boxes("FIT_POINTER", [((0, 0.06, 0.025), (0.07, 0.24, 0.05), 1.9)], LOGIC, PARTS, controls["ROUTING"], 0.01, "order")
pointer.location = (B, ROUTER, DECK + 0.12)

# Each pathway: a branch from the router, a resource control, the resources and the way out.
GATE = -0.50
branches = {"A": [(B - 0.18, ROUTER), (A + 0.22, ROUTER), (A, ROUTER + 0.22), (A, -0.1)],
            "B": [(B, ROUTER + 0.18), (B, 0.40)],
            "C": [(B + 0.18, ROUTER), (C - 0.22, ROUTER), (C, ROUTER + 0.22), (C, -0.3)]}
exits = {"A": [(A, 0.26), (A, 0.78), (A + 0.22, 1.0), (-0.14, 1.0)], "B": [(B, 0.40), (B, 0.78), (0.02, 1.0)], "C": [(C, 0.50), (C, 0.78), (C + 0.22, 1.0)]}
orders = {"A": 2.2, "B": 2.9, "C": 3.6}
for name, x in (("A", A), ("B", B), ("C", C)):
    wires(f"FIT_{name}_BRANCH", f"PATHWAY_{name}", [branches[name]], 0.0, 0.05)
    wires(f"FIT_{name}_EXIT", f"PATHWAY_{name}", [exits[name]], orders[name], 0.05)
    cells(f"FIT_{name}_CONTROL", f"PATHWAY_{name}", [(x, GATE, 0.20, 0.12, DECK, 0.12, 0.25)])
cells("FIT_A_SPECIALIST", "PATHWAY_A", [(A, 0.08, 0.36, 0.36, DECK, 0.14, 1.0), (A, 0.08, 0.22, 0.22, DECK + 0.14, 0.05, 1.3)])
team = [(B + dx, y, 0.22, 0.22, DECK, 0.14, order) for dx, y, order in ((-0.16, -0.06, 0.6), (0.16, -0.06, 1.3), (-0.16, 0.26, 2.0), (0.16, 0.26, 2.7))]
cells("FIT_B_TEAM", "PATHWAY_B", team)
wires("FIT_B_TEAM_LINKS", "PATHWAY_B", [[(B, y), (B + side * 0.06, y)] for y in (-0.06, 0.26) for side in (-1, 1)], 0.6, 0.04)
cells("FIT_C_PLATFORM", "PATHWAY_C", [(C, 0.12, 0.84, 0.84, DECK, 0.05, 0.6)])
cells("FIT_C_PROGRAM", "PATHWAY_C", [(C + (i - 1.5) * 0.19, 0.12 + (j - 1.5) * 0.19, 0.15, 0.15, DECK + 0.05, 0.10, 0.9 + 0.5 * j + 0.15 * i) for i in range(4) for j in range(4)], 0.01)
wires("FIT_OUTPUT", "COLLECTOR", [[(-0.14, 1.0), (1.35, 1.0)]], -0.14, 0.16, 0.06)

# ---------- one route from the output to Continuity, between the circuits that are already there ----------

# x and y from the world's center, underside, top. The second half mirrors the first.
PROFILE = ((-8.66, 11.0, 0.58, 0.86), (-8.10, 11.0, 0.58, 0.86), (-6.75, 12.35, 0.58, 0.86), (-5.24, 12.35, 0.58, 0.86),
           (-5.17, 12.35, 0.0, 0.86), (-5.12, 12.35, 0.0, 0.07))
PROFILE += tuple((-x, *rest) for x, *rest in reversed(PROFILE))
route = strips("SIGNAL_FIT_TO_CONTINUITY", [[p[:2] for p in PROFILE]], 0.20, 0.1, material["MAT_UNIT_SIGNAL"], "INTERNAL_CIRCUIT_PATHWAYS", objects["CTRL_MICRO_WORLD"])
for i, (_, _, low, high) in enumerate(PROFILE):
    for k, z in enumerate((low, high, high, low)):
        route.data.vertices[i * 4 + k].co.z = z
route["path_length"] = sum(math.dist(a[:2], b[:2]) for a, b in zip(PROFILE, PROFILE[1:]))
route["spacing"], route["tail"], route["drawn"], route["pulse"], route["gain"] = 1000.0, 1.1, -0.5, -0.1, 1.5

data = bpy.data.lights.new("LIGHT_UNIT_FIT", "POINT")
data.color, data.energy, data.shadow_soft_size = BLUE, 0.0, 0.5
glow = objects.new("LIGHT_UNIT_FIT", data)
bpy.data.collections["INTERNAL_LIGHTING"].objects.link(glow)
glow.parent, glow.location = unit, (B, 0.1, 1.4)

NEW = [o for o in objects if o not in existing and o.type in ("MESH", "CURVE")]
for ob in NEW:
    if ob.parent in controls.values():
        for name in ("activity", "preview"):
            mirror_property(ob, name, ob.parent)
print("FIT UNIT", len(NEW), "objects, route", round(route["path_length"], 2))