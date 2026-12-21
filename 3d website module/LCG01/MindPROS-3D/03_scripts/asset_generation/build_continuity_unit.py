"""Build the Continuity unit: a feedback controller with a closed loop, and the return path to Clarity.

Import it from a scene step that already has the Clarity and Fit units. It does not save. The outer body shares Clarity's
meshes. The loop and the return path are editable curves: move their points, and Geometry Nodes rebuilds the copper and
the signal on it. A point's Z is the top of the copper there. Positions are in cm around MICRO_MOUNT_CONTINUITY: the
signal enters on the left, joins the loop, and leaves at the bottom right toward Clarity.
"""
import math

import bpy

from mp_build import boxes, empty, mirror_property, strips

if "UNIT_CONTINUITY_CONTROLLER" in bpy.data.objects:
    raise SystemExit("This file already contains the Continuity unit")

PARTS, BLUE, DECK = "UNIT_CONTINUITY", (0.06, 0.32, 1.0), 0.22
objects, material = bpy.data.objects, bpy.data.materials
LOGIC, LINK = material["MAT_SCHEDULER_LOGIC"], material["MAT_SCHEDULER_LINK"]
existing = set(objects)
unit = empty("UNIT_CONTINUITY_CONTROLLER", objects["MICRO_MOUNT_CONTINUITY"], size=1, shape="CUBE")
body = empty("UNIT_CONTINUITY_BODY", unit, size=1, shape="SINGLE_ARROW")
unit["activity"], unit["preview"] = -0.2, 0.0


# ---------- editable signal curves ----------

def path_group(name, width):
    """Curve to a copper rail. Stores trace_s, the distance along the path, which the signal material reads."""
    group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        group.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
    nodes, links = group.nodes, group.links

    def node(kind, **settings):
        item = nodes.new(kind)
        for key, value in settings.items():
            setattr(item, key, value)
        return item

    def store(attribute, geometry, value):
        item = node("GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT")
        item.inputs["Name"].default_value = attribute
        links.new(geometry, item.inputs["Geometry"])
        links.new(value, next(s for s in item.inputs if s.name == "Value" and s.enabled))
        return item.outputs["Geometry"]

    def height():
        split = node("ShaderNodeSeparateXYZ")
        links.new(node("GeometryNodeInputPosition").outputs[0], split.inputs[0])
        return split

    start, end = node("NodeGroupInput"), node("NodeGroupOutput")
    geometry = store("trace_s", start.outputs[0], node("GeometryNodeSplineParameter").outputs["Length"])
    geometry = store("rail_top", geometry, height().outputs["Z"])
    place, flat = height(), node("ShaderNodeCombineXYZ")
    links.new(place.outputs["X"], flat.inputs["X"])
    links.new(place.outputs["Y"], flat.inputs["Y"])
    flatten = node("GeometryNodeSetPosition")
    links.new(geometry, flatten.inputs["Geometry"])
    links.new(flat.outputs[0], flatten.inputs["Position"])
    profile, sweep = node("GeometryNodeCurvePrimitiveQuadrilateral"), node("GeometryNodeCurveToMesh")
    profile.inputs["Width"].default_value, profile.inputs["Height"].default_value = width, 1.0
    links.new(flatten.outputs[0], sweep.inputs["Curve"])
    links.new(profile.outputs[0], sweep.inputs["Profile Curve"])
    sweep.inputs["Fill Caps"].default_value = True
    # The swept section runs from -0.5 to 0.5; stretch it from the base up to the height of the curve's own point.
    place, raised, top = height(), node("ShaderNodeCombineXYZ"), node("GeometryNodeInputNamedAttribute", data_type="FLOAT")
    top.inputs["Name"].default_value = "rail_top"
    lift, scale = node("ShaderNodeMath", operation="ADD"), node("ShaderNodeMath", operation="MULTIPLY")
    lift.inputs[1].default_value = 0.5
    links.new(place.outputs["Z"], lift.inputs[0])
    links.new(lift.outputs[0], scale.inputs[0])
    links.new(next(s for s in top.outputs if s.enabled and s.name == "Attribute"), scale.inputs[1])
    for a, b in ((place.outputs["X"], "X"), (place.outputs["Y"], "Y"), (scale.outputs[0], "Z")):
        links.new(a, raised.inputs[b])
    shape, paint = node("GeometryNodeSetPosition"), node("GeometryNodeSetMaterial")
    links.new(sweep.outputs[0], shape.inputs["Geometry"])
    links.new(raised.outputs[0], shape.inputs["Position"])
    links.new(shape.outputs[0], paint.inputs["Geometry"])
    paint.inputs["Material"].default_value = material["MAT_UNIT_SIGNAL"]
    links.new(paint.outputs[0], end.inputs[0])
    return group


def signal_curve(name, points, width, collection, parent, spacing, tail, gain):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.twist_mode = "3D", "Z_UP"
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1)
    curve.materials.append(material["MAT_UNIT_SIGNAL"])
    ob = objects.new(name, curve)
    bpy.data.collections[collection].objects.link(ob)
    ob.parent = parent
    ob.modifiers.new("Signal path", "NODES").node_group = path_group(f"GN_{name}", width)
    ob["path_length"] = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    ob["spacing"], ob["tail"], ob["gain"] = spacing, tail, gain
    ob["drawn"], ob["pulse"] = -0.5, -0.1
    return ob


# The loop starts and ends where the input joins it, in the middle of the upper left corner, and runs clockwise.
R, CUT = 0.85, 0.35
JOIN = R - CUT / 2
corner = [(-R + CUT, R), (R - CUT, R), (R, R - CUT), (R, -R + CUT), (R - CUT, -R), (-R + CUT, -R), (-R, -R + CUT), (-R, R - CUT)]
ring = [(-JOIN, JOIN), *corner, (-JOIN, JOIN)]
PULSES = 3  # a whole number, so the last pulse runs into the first without a seam
around = sum(math.dist(a, b) for a, b in zip(ring, ring[1:]))
loop = signal_curve("CONTINUITY_LOOP", [(x, y, DECK + 0.07) for x, y in ring], 0.10, PARTS, body, around / PULSES, 1.6, 1.0)
loop["drawn"] = around + 1.0  # the copper itself is always there

# From the unit, down the outer channel between the circuits that are already there, to the edge of Clarity's logic cells.
LOW, HIGH = 0.07, 0.86
half = [(11.0, 8.66, HIGH), (11.0, 8.10, HIGH), (12.35, 6.75, HIGH), (12.35, 5.24, HIGH), (12.35, 5.17, HIGH), (12.35, 5.12, LOW)]
way = half + [(x, -y, z) for x, y, z in reversed(half)] + [(11.0, -8.84, HIGH)]
back = signal_curve("SIGNAL_CONTINUITY_TO_CLARITY", way, 0.20, "INTERNAL_CIRCUIT_PATHWAYS", objects["CTRL_MICRO_WORLD"], 18.2, 1.1, 1.5)


# ---------- body and feedback processing ----------

for part in ("GLASS", "DECK", "BORDER"):
    source = objects[f"CLARITY_{part}"]
    ob = objects.new(f"CONTINUITY_{part}", source.data)
    bpy.data.collections[PARTS].objects.link(ob)
    ob.parent, ob.location = body, source.location


def cells(name, items):
    """items: (x, y, size, underside, height, order)"""
    return boxes(name, [((x, y, z + h / 2), (size, size, h), order) for x, y, size, z, h, order in items], LOGIC, PARTS, body, 0.012, "order")


def wires(name, paths, offset, width=0.07, height=0.04):
    ob = strips(name, paths, width, height, LINK, PARTS, body)
    ob.location.z = DECK
    for item in ob.data.attributes["trace_s"].data:
        item.value += offset
    return ob


wires("CONTINUITY_INPUT", [[(-1.35, 1.0), (-1.0, 1.0), (-JOIN, JOIN)]], 0.0, 0.16, 0.06)
sides = ((0, 1), (1, 0), (0, -1), (-1, 0))  # the order in which the loop passes them
for i, (x, y) in enumerate(sides):
    order = 1.4 + 0.7 * i
    cells(f"CONTINUITY_NODE_{i + 1}", [(x * 0.53, y * 0.53, 0.24, DECK, 0.12, order)])
    wires(f"CONTINUITY_NODE_{i + 1}_LINK", [[(x * 0.82, y * 0.82), (x * 0.20, y * 0.20)]], order - 0.2, 0.05)
cells("CONTINUITY_CONTROLLER", [(0, 0, 0.44, DECK, 0.14, 4.1), (0, 0, 0.28, DECK + 0.14, 0.06, 4.3)])
cells("CONTINUITY_CONTEXT_CELLS", [(s * x, s * y, 0.13, DECK, 0.08, 4.5 + (x + y - 1.84)) for s in (1, -1) for x in (0.92, 1.10) for y in (0.92, 1.10)])
wires("CONTINUITY_OUTPUT", [[(JOIN, -JOIN), (1.0, -1.0), (1.0, -1.35)]], 4.6, 0.16, 0.06)

data = bpy.data.lights.new("LIGHT_UNIT_CONTINUITY", "POINT")
data.color, data.energy, data.shadow_soft_size = BLUE, 0.0, 0.5
glow = objects.new("LIGHT_UNIT_CONTINUITY", data)
bpy.data.collections["INTERNAL_LIGHTING"].objects.link(glow)
glow.parent, glow.location = unit, (0, 0, 1.4)

NEW = [o for o in objects if o not in existing and o.type in ("MESH", "CURVE")]
for ob in NEW:
    if any(m in (LOGIC, LINK) for m in ob.data.materials):
        for name in ("activity", "preview"):
            mirror_property(ob, name, unit)
print("CONTINUITY UNIT", len(NEW), "objects, loop", round(around, 3), "return path", round(back["path_length"], 2))