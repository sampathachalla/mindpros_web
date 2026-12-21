"""Build the Clarity unit: an instruction decoder that turns five separate inputs into one output.

Import it from a scene step that already has the microscopic world. It does not save. The design language comes from
NB-16. Positions are in cm around MICRO_MOUNT_CLARITY. The flow runs along the region's diagonal, from its outer corner
toward the core and Fit. s is distance along the flow back toward the inputs, w is distance across it.
"""
import math

import bpy

from mp_build import Surface, boxes, empty, mirror_property, plate, strips

if "UNIT_CLARITY_DECODER" in bpy.data.objects:
    raise SystemExit("This file already contains the Clarity unit")

PARTS, BLUE, HALF, DECK = "UNIT_CLARITY", (0.06, 0.32, 1.0), 1.35, 0.22
RAIL = 0.28           # top of the rails; they stand on the silicon and rise above the region's blocks
SPACING = 1.8         # distance between the pulses of one input
D = math.sqrt(0.5)
material = bpy.data.materials
existing = set(bpy.data.objects)
unit = empty("UNIT_CLARITY_DECODER", bpy.data.objects["MICRO_MOUNT_CLARITY"], size=1, shape="CUBE")
body = empty("UNIT_CLARITY_BODY", unit, size=1, shape="SINGLE_ARROW")
unit["activity"] = -0.2


def at(s, w):
    return ((s + w) * D, (w - s) * D)


def mirrored(path):
    """The same path on the other side of the flow."""
    return [(-y, -x) for x, y in path]


# ---------- materials ----------

COPPER = tuple(next(n for n in material["MAT_MICRO_COPPER"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value[:3])
logic = Surface("MAT_UNIT_LOGIC", (0.028, 0.05, 0.10), 0.85, 0.24)
logic.travelling_glow(BLUE, "order", "activity", edge=3.5, decay=2.4, steady=1.0)
link = Surface("MAT_UNIT_LINK", COPPER, 1, 0.32)
link.travelling_glow(BLUE, "trace_s", "activity", edge=3.0, decay=2.4, steady=0.8)
receiver = Surface("MAT_UNIT_RECEIVER", (0.028, 0.05, 0.10), 0.85, 0.24)
receiver.emit(BLUE, receiver.math("MULTIPLY", receiver.attribute("level", "OBJECT"), 1.4))
signal = Surface("MAT_UNIT_SIGNAL", COPPER, 1, 0.32)
# drawn: how far the copper has appeared. pulse: place of the first pulse; others follow it, spacing apart.
place = signal.attribute("trace_s", "GEOMETRY")
signal.links.new(signal.remap(signal.math("SUBTRACT", signal.attribute("drawn", "OBJECT"), place), 0.0, 0.25, 0.0, 1.0, True), signal.shader.inputs["Alpha"])
behind = signal.math("SUBTRACT", signal.attribute("pulse", "OBJECT"), place)
gap = signal.attribute("spacing", "OBJECT")
since = signal.math("MULTIPLY", signal.math("FRACT", signal.math("DIVIDE", behind, gap)), gap)
shape = signal.math("EXPONENT", signal.math("MULTIPLY", since, signal.math("MULTIPLY", signal.attribute("tail", "OBJECT"), -1.0)))
signal.emit(BLUE, signal.math("MULTIPLY", signal.math("MULTIPLY", shape, signal.remap(behind, 0.0, 0.06, 0.0, 1.0, True)),
                              signal.math("MULTIPLY", signal.attribute("gain", "OBJECT"), 4.0)))


# ---------- body ----------

def slab(name, half, bottom, top, mat, bevel=0.01):
    return plate(name, [[(-half, -half), (half, -half), (half, half), (-half, half)]], bottom, top, mat, PARTS, body, bevel)


def wires(name, paths, width, mat, parent, level, height, offset=0.0):
    ob = strips(name, paths, width, height, mat, PARTS, parent)
    ob.location.z = level
    for item in ob.data.attributes["trace_s"].data:
        item.value += offset
    return ob


slab("CLARITY_GLASS", HALF - 0.05, 0, 0.08, material["MAT_MICRO_GLASS"])
slab("CLARITY_DECK", HALF, 0.08, DECK, material["MAT_MICRO_SILICON"])
e = HALF - 0.05
wires("CLARITY_BORDER", [[(0, -e), (e, -e), (e, e), (-e, e), (-e, -e), (0, -e)]], 0.07, material["MAT_MICRO_COPPER"], body, DECK, 0.025)


def cells(name, items, mat=logic.mat):
    """items: (x, y, size, underside, height, order)"""
    return boxes(name, [((x, y, z + h / 2), (size, size, h), order) for x, y, size, z, h, order in items], mat, PARTS, body, 0.012, "order")


LANES = (1.0, 0.5, 0.0, -0.5, -1.0)
receivers = []
for i, w in enumerate(LANES):
    ob = cells(f"CLARITY_RECEIVER_{i + 1}", [(*at(0.75, w), 0.28, DECK, 0.13, 0)], receiver.mat)
    ob["level"] = 0.0
    receivers.append(ob)
cells("CLARITY_STAGE_2", [(*at(0.1, w), 0.32, DECK, 0.14, 0.95) for w in (0.5, 0.0, -0.5)])
cells("CLARITY_STAGE_3", [(*at(-0.55, 0), 0.62, DECK, 0.14, 1.55), (*at(-0.55, 0), 0.42, DECK + 0.14, 0.06, 1.75)])
side = [(x, y, 0.15, DECK, 0.08, 1.3 + (x + y - 1.36) * 0.9) for x in (0.68, 0.88, 1.08) for y in (0.68, 0.88, 1.08)]
cells("CLARITY_LOGIC_CELLS", side + [(-y, -x, *rest) for x, y, *rest in side])
outer = [at(0.75, 1.0), at(0.6, 1.0), at(0.1, 0.5)]
inner = [at(0.1, 0.5), at(-0.05, 0.5), at(-0.55, 0)]
x, y = at(0.1, 0.5)
branch = [(x, y), (x, 0.78), (0.68, 0.78)]
wires("CLARITY_LINKS_1", [outer, mirrored(outer), *([at(0.75, w), at(0.1, w)] for w in (0.5, 0.0, -0.5))], 0.07, link.mat, body, DECK, 0.04, 0.2)
wires("CLARITY_LINKS_2", [inner, mirrored(inner), [at(0.1, 0), at(-0.55, 0)]], 0.07, link.mat, body, DECK, 0.04, 0.95)
wires("CLARITY_LINKS_CELLS", [branch, mirrored(branch)], 0.05, link.mat, body, DECK, 0.035, 0.95)
wires("CLARITY_OUTPUT", [[at(-0.55, 0), at(-1.9, 0)]], 0.26, link.mat, body, DECK, 0.06, 1.75)

# ---------- five inputs from the region's outer edges ----------

EDGE = 4.62  # just inside the region's border
routes = []
for s, w, run in ((0.75, 1.0, 1.5), (0.75, 0.5, 2.6)):
    x, y = at(s, w)
    routes.append([(EDGE, y - run), (x + run, y - run), (x, y)])
routes = [*routes, [(EDGE, -EDGE), at(0.75, 0)], mirrored(routes[1]), mirrored(routes[0])]
inputs = []
for i, route in enumerate(routes):
    length = sum(math.dist(a, b) for a, b in zip(route, route[1:]))
    ob = wires(f"CLARITY_INPUT_{i + 1}", [route], 0.13, signal.mat, unit, 0.0, RAIL, -length)  # trace_s is 0 at the decoder
    ob["path_length"], ob["spacing"], ob["tail"] = length, SPACING, 3.0
    ob["drawn"], ob["pulse"], ob["gain"] = -length - 0.3, -length - 0.1, 0.0
    inputs.append(ob)

# ---------- one route from the output toward Fit, over the core ----------

# distance from the world's center along the diagonal, underside, top
PROFILE = ((12.26, 0.58, 0.86), (7.40, 0.58, 0.86), (7.33, 0.0, 0.86), (7.28, 0.0, 0.07), (4.60, 0.0, 0.07), (4.55, 0.0, 0.78), (4.50, 0.5, 0.78))
PROFILE += tuple((-r, low, high) for r, low, high in reversed(PROFILE))
route = strips("SIGNAL_CLARITY_TO_FIT", [[(r * D, -r * D) for r, _, _ in PROFILE]], 0.26, 0.1, signal.mat, "INTERNAL_CIRCUIT_PATHWAYS", bpy.data.objects["CTRL_MICRO_WORLD"])
for i, (_, low, high) in enumerate(PROFILE):
    for k, z in enumerate((low, high, high, low)):
        route.data.vertices[i * 4 + k].co.z = z
route["path_length"] = 2 * PROFILE[0][0]
route["spacing"], route["tail"], route["drawn"], route["pulse"], route["gain"] = 1000.0, 1.1, -0.5, -0.1, 1.5

data = bpy.data.lights.new("LIGHT_UNIT_CLARITY", "POINT")
data.color, data.energy, data.shadow_soft_size = BLUE, 0.0, 0.5
glow = bpy.data.objects.new("LIGHT_UNIT_CLARITY", data)
bpy.data.collections["INTERNAL_LIGHTING"].objects.link(glow)
glow.parent, glow.location = unit, (*at(-0.4, 0), 1.4)

NEW = [o for o in bpy.data.objects if o not in existing and o.type in ("MESH", "CURVE")]
for ob in NEW:
    if any(slot and slot.name in ("MAT_UNIT_LOGIC", "MAT_UNIT_LINK") for slot in ob.data.materials):
        mirror_property(ob, "activity", unit)
print("CLARITY UNIT", len(NEW), "objects")