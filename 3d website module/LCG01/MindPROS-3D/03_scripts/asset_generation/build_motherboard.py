"""Build the LCG01 motherboard from reference NB-01. Units are centimeters, board top at z = 0.

Run inside a file made by init_scene.py. It adds objects and does not save:
blender -b --factory-startup <scene.blend> --python build_motherboard.py --python <animation script> -- <new .blend>
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

BOARD = (30.0, 24.0)
MODULE = 3.2
REQUIREMENTS = {  # customer requirement modules, left side
    "TEAM": (-12.3, 4.6), "SYSTEM": (-7.8, 4.6), "INFRASTRUCTURE": (-12.3, -3.8), "MISSION": (-7.8, -3.8),
}
CAPABILITIES = {  # capability modules, right side
    "TALENT": (7.8, 4.6), "PRODUCT_ENGINEERING": (12.3, 4.6),
    "AI_PROGRAM_DELIVERY": (7.8, -3.8), "DATA_CENTER_OPERATIONS": (12.3, -3.8),
}
MODULES = list(REQUIREMENTS.values()) + list(CAPABILITIES.values())
HERO = [(0.0, -10.2), (0.0, -3.9)]  # the pathway the energy pulse follows
CORNER_HOLES = [(x, y) for x in (-14.1, 14.1) for y in (-11.1, 11.1)]
SOCKET_HOLES = [(x, y) for x in (-4.7, 4.7) for y in (-6.4, 0.2, 6.2)]

if "CTRL_MOTHERBOARD" in bpy.data.objects:
    raise SystemExit("This file already contains a motherboard")

groups = bpy.data.collections
sources = groups.new("MOTHERBOARD_SOURCES")
groups["MOTHERBOARD"].children.link(sources)


def link(ob, collection="MOTHERBOARD", parent=True):
    (sources if collection is sources else groups[collection]).objects.link(ob)
    if parent:
        ob.parent = root
    return ob


root = bpy.data.objects.new("CTRL_MOTHERBOARD", None)
root.empty_display_size = 2
groups["CONTROLLERS"].objects.link(root)


# ---------- materials ----------

def material(name, color, metallic, rough, spread=0.06, scale=3.0, bump=0.0, grain=None):
    """Procedural surface: large soft roughness variation plus fine micro-surface bump."""
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = grain or (1, 1, 1)
    links.new(coords.outputs["Object"], mapping.inputs["Vector"])
    broad = nodes.new("ShaderNodeTexNoise")
    broad.inputs["Scale"].default_value = scale
    broad.inputs["Detail"].default_value = 4
    links.new(mapping.outputs["Vector"], broad.inputs["Vector"])
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.3, 0.7
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = rough - spread, rough + spread
    links.new(broad.outputs[0], ramp.inputs["Value"])
    links.new(ramp.outputs["Result"], shader.inputs["Roughness"])
    if bump:
        fine = nodes.new("ShaderNodeTexNoise")
        fine.inputs["Scale"].default_value = 90
        fine.inputs["Detail"].default_value = 2
        links.new(mapping.outputs["Vector"], fine.inputs["Vector"])
        relief = nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = bump
        relief.inputs["Distance"].default_value = 0.002
        links.new(fine.outputs[0], relief.inputs["Height"])
        links.new(relief.outputs["Normal"], shader.inputs["Normal"])
    return mat


PCB = material("MAT_PCB_MATTE_BLACK", (0.007, 0.0075, 0.009), 0, 0.46, 0.07, 1.5, 0.25)
LAMINATE = material("MAT_PCB_LAMINATE", (0.075, 0.052, 0.028), 0, 0.7, 0.08, 6, 0.3)
COPPER = material("MAT_COPPER", (0.56, 0.29, 0.18), 1, 0.33, 0.08, 5, 0.12)
COPPER_MASKED = material("MAT_COPPER_MASKED", (0.11, 0.058, 0.036), 0.7, 0.42, 0.06, 4)
EMBEDDED = material("MAT_TRACE_EMBEDDED", (0.016, 0.0145, 0.014), 0.2, 0.36, 0.05, 4)
GOLD = material("MAT_GOLD", (0.80, 0.56, 0.23), 1, 0.27, 0.06, 8)
SILVER = material("MAT_SILVER", (0.72, 0.72, 0.73), 1, 0.26, 0.08, 10, 0.1)
TITANIUM = material("MAT_TITANIUM_BRUSHED", (0.44, 0.42, 0.40), 1, 0.36, 0.1, 5, 0.2, (0.4, 14, 14))
CERAMIC = material("MAT_CERAMIC_DARK", (0.016, 0.016, 0.018), 0, 0.5, 0.08, 6, 0.2)
MLCC_BODY = material("MAT_CERAMIC_CAPACITOR", (0.10, 0.075, 0.058), 0, 0.45, 0.06, 10, 0.1)
GRAPHITE = material("MAT_GRAPHITE_METAL", (0.13, 0.13, 0.135), 0.8, 0.48, 0.07, 8, 0.3)
POLYMER = material("MAT_CONNECTOR_POLYMER", (0.010, 0.014, 0.028), 0, 0.42, 0.06, 6, 0.15)


# ---------- geometry helpers ----------

def rounded(w, h, r, steps=8):
    points = []
    for cx, cy, start in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return points


def circle(x, y, r, steps=32):
    return [(x + r * math.cos(math.tau * i / steps), y + r * math.sin(math.tau * i / steps)) for i in range(steps)]


def plate(name, outlines, bottom, top, mat, bevel=0.0, at=(0, 0)):
    """Filled flat plate as an editable 2D curve. Inner outlines become holes."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.fill_mode = "2D", "BOTH"
    curve.extrude = (top - bottom) / 2 - bevel
    curve.bevel_depth, curve.bevel_resolution, curve.offset = bevel, 2, -bevel
    for points in outlines:
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for point, (x, y) in zip(spline.points, points):
            point.co = (x, y, 0, 1)
        spline.use_cyclic_u = True
    curve.materials.append(mat)
    ob = bpy.data.objects.new(name, curve)
    ob.location = (*at, (top + bottom) / 2)
    return link(ob)


def solid(bm, center, size, slot=0, bevel=0.01, round_part=False):
    """Add one beveled box, or a cylinder with size = (diameter, _, height)."""
    part = bmesh.new()
    if round_part:
        bmesh.ops.create_cone(part, cap_ends=True, segments=40, radius1=size[0]/2, radius2=size[0]/2, depth=size[2])
        edges = [e for e in part.edges if e.calc_face_angle(0) > 1]
    else:
        bmesh.ops.create_cube(part, size=1)
        bmesh.ops.scale(part, vec=size, verts=part.verts)
        edges = list(part.edges)
    if bevel:
        bmesh.ops.bevel(part, geom=edges, offset=bevel, segments=2, profile=0.5, affect="EDGES")
    bmesh.ops.translate(part, vec=center, verts=part.verts)
    for face in part.faces:
        face.material_index, face.smooth = slot, True
    temp = bpy.data.meshes.new("temp")
    part.to_mesh(temp)
    part.free()
    bm.from_mesh(temp)
    bpy.data.meshes.remove(temp)


def mesh_object(name, parts, mats, collection="MOTHERBOARD"):
    bm = bmesh.new()
    for part in parts:
        solid(bm, **part)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for mat in mats:
        mesh.materials.append(mat)
    ob = link(bpy.data.objects.new(name, mesh), collection, collection is not sources)
    ob.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    if collection is sources:
        ob.hide_render = True
        ob.hide_viewport = True
    return ob


def scatter(name, source, points):
    """Instance one source on points (x, y, z, rotation in degrees) with Geometry Nodes."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p[:3] for p in points], [], [])
    turns = mesh.attributes.new("turn", "FLOAT_VECTOR", "POINT")
    for item, point in zip(turns.data, points):
        item.vector = (0, 0, math.radians(point[3]))
    ob = link(bpy.data.objects.new(name, mesh))
    tree = bpy.data.node_groups.new(f"GN_{name}", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes, links = tree.nodes, tree.links
    start, end = nodes.new("NodeGroupInput"), nodes.new("NodeGroupOutput")
    place = nodes.new("GeometryNodeInstanceOnPoints")
    info = nodes.new("GeometryNodeObjectInfo")
    info.inputs["Object"].default_value = source
    turn = nodes.new("GeometryNodeInputNamedAttribute")
    turn.data_type = "FLOAT_VECTOR"
    turn.inputs["Name"].default_value = "turn"
    euler = nodes.new("FunctionNodeEulerToRotation")
    links.new(next(s for s in turn.outputs if s.enabled), euler.inputs[0])
    links.new(start.outputs[0], place.inputs["Points"])
    links.new(info.outputs["Geometry"], place.inputs["Instance"])
    links.new(euler.outputs[0], place.inputs["Rotation"])
    links.new(place.outputs[0], end.inputs[0])
    ob.modifiers.new("Instances", "NODES").node_group = tree
    return ob


def miters(points):
    """Left-hand offset direction at each point, lengthened at bends to keep spacing even."""
    points = [Vector(p) for p in points]
    directions = [(b - a).normalized() for a, b in zip(points, points[1:])]
    result = []
    for i in range(len(points)):
        before, after = directions[max(i - 1, 0)], directions[min(i, len(directions) - 1)]
        normals = [Vector((-d.y, d.x)) for d in (before, after)]
        middle = (normals[0] + normals[1]).normalized()
        result.append(middle / middle.dot(normals[0]))
    return points, result


def shifted(points, distance):
    points, normals = miters(points)
    return [tuple(p + n * distance) for p, n in zip(points, normals)]


def traces(name, paths, width, height, mat):
    """Raised traces with chamfered sides. trace_s is distance along the path, trace_u is -1 to 1 across it."""
    bm = bmesh.new()
    along, across = bm.verts.layers.float.new("trace_s"), bm.verts.layers.float.new("trace_u")
    chamfer = min(height, width * 0.25)
    inner = 1 - 2 * chamfer / width
    for path in paths:
        points, normals = miters(path)
        rings, distance = [], 0.0
        for i, (p, n) in enumerate(zip(points, normals)):
            distance += (p - points[i - 1]).length if i else 0
            ring = []
            for u, z in ((1, 0), (inner, height), (-inner, height), (-1, 0)):
                vert = bm.verts.new((*(p + n * u * width / 2), z))
                vert[along], vert[across] = distance, u
                ring.append(vert)
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for k in range(3):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return link(bpy.data.objects.new(name, mesh), "CIRCUIT_PATHWAYS")


def bus(points, count=9, pitch=0.1):
    return [shifted(points, (i - (count - 1) / 2) * pitch) for i in range(count)]


# ---------- board ----------

holes = [circle(x, y, 0.18) for x, y in CORNER_HOLES] + [circle(x, y, 0.16) for x, y in SOCKET_HOLES]
z = 0.0
for i, (kind, mat, thick, inset) in enumerate([
    ("MASK", PCB, 0.012, 0), ("COPPER", COPPER, 0.006, 0.004), ("LAMINATE", LAMINATE, 0.034, 0.002),
    ("COPPER", COPPER, 0.006, 0.004), ("CORE", LAMINATE, 0.084, 0.001), ("COPPER", COPPER, 0.006, 0.004),
    ("LAMINATE", LAMINATE, 0.034, 0.002), ("COPPER", COPPER, 0.006, 0.004), ("MASK", PCB, 0.012, 0),
]):
    outline = rounded(BOARD[0] - 2 * inset, BOARD[1] - 2 * inset, 0.7)
    plate(f"PCB_L{i + 1:02d}_{kind}", [outline] + holes, z - thick, z, mat, 0.004 if kind == "MASK" else 0)
    z -= thick

for i, (x, y) in enumerate(CORNER_HOLES):
    plate(f"MOUNT_RING_{i + 1}", [circle(0, 0, 0.36), circle(0, 0, 0.185)], 0, 0.008, GOLD, 0.002, (x, y))
for i, (x, y) in enumerate([(-13.1, 11.1), (13.1, 10.2), (-13.9, -9.4), (13.9, -9.6)]):
    plate(f"FIDUCIAL_{i + 1}", [circle(0, 0, 0.08)], 0, 0.006, COPPER, 0.001, (x, y))


# ---------- circuit pathways ----------

hero = traces("TRACE_HERO", [HERO], 0.30, 0.014, COPPER)
length = sum((Vector(b) - Vector(a)).length for a, b in zip(HERO, HERO[1:]))
hero["path_length"] = length

module_buses, deep = [], []
for side in (-1, 1):
    for path in (
        [(6.2, 4.6), (5.9, 4.6), (3.6, 2.3), (3.25, 2.3)],        # inner rear module
        [(12.3, 3.0), (12.3, 1.8), (11.5, 1.0), (3.25, 1.0)],     # outer rear module
        [(6.2, -3.8), (5.6, -3.8), (3.9, -2.1), (3.25, -2.1)],    # inner front module
        [(12.3, -2.2), (12.3, -1.4), (11.5, -0.6), (3.25, -0.6)], # outer front module
        [(6.2, -9.95), (6.2, -9.2), (1.5, -4.5), (1.5, -3.75)],   # front connector
    ):
        module_buses += bus([(side * x, y) for x, y in path])
    for path in (
        [(7.8, 6.2), (7.8, 6.6), (7.1, 7.3), (2.6, 7.3), (1.6, 6.3), (1.6, 3.75)],
        [(7.8, -5.4), (7.8, -6.6), (7.0, -7.4), (5.4, -7.4)],
        [(12.3, -5.4), (12.3, -7.2), (11.1, -8.4), (8.9, -8.4), (7.6, -9.7)],
        [(12.3, 6.2), (12.3, 7.2), (11.1, 8.4), (9.4, 8.4)],
    ):
        deep += bus([(side * x, y) for x, y in path], 7, 0.12)
traces("TRACES_COPPER", module_buses, 0.038, 0.007, COPPER_MASKED)
traces("TRACES_EMBEDDED", deep, 0.05, 0.003, EMBEDDED)

path = bpy.data.curves.new("PATH_PULSE", "CURVE")
path.dimensions, path.use_path = "3D", True
spline = path.splines.new("POLY")
spline.points.add(len(HERO) - 1)
for point, (x, y) in zip(spline.points, HERO):
    point.co = (x, y, 0.014, 1)
link(bpy.data.objects.new("PATH_PULSE", path), "CIRCUIT_PATHWAYS")


# ---------- component sources ----------

def chip(name, size, body, pad=0.02):
    """Two-terminal ceramic part with metal ends and solder pads."""
    x, y, h = size
    end = x * 0.2
    return mesh_object(name, [
        dict(center=(0, 0, h/2 + 0.012), size=(x - 2*end + 0.01, y * 0.97, h * 0.97), slot=0, bevel=0.006),
        *[dict(center=(s * (x - end) / 2, 0, h/2 + 0.012), size=(end, y, h), slot=1, bevel=0.012) for s in (-1, 1)],
        *[dict(center=(s * (x - end) / 2, 0, 0.008), size=(end + 2*pad, y + 2*pad, 0.016), slot=1, bevel=0.006)
          for s in (-1, 1)],
    ], [body, SILVER], sources)


MLCC = chip("SRC_CAPACITOR_CERAMIC", (0.34, 0.2, 0.18), MLCC_BODY)
RESISTOR = chip("SRC_RESISTOR", (0.2, 0.11, 0.06), CERAMIC)
CAN = mesh_object("SRC_CAPACITOR_ALUMINUM", [
    dict(center=(0, 0, 0.06), size=(0.8, 0.8, 0.12), slot=0, bevel=0.02),
    dict(center=(0, 0, 0.16), size=(0.66, 0, 0.1), slot=1, bevel=0.02, round_part=True),
    dict(center=(0, 0, 0.5), size=(0.72, 0, 0.62), slot=1, bevel=0.05, round_part=True),
    *[dict(center=(0, s * 0.42, 0.015), size=(0.14, 0.16, 0.03), slot=1, bevel=0.006) for s in (-1, 1)],
], [CERAMIC, SILVER], sources)
INDUCTOR = mesh_object("SRC_INDUCTOR", [
    dict(center=(0, 0, 0.28), size=(1.0, 1.0, 0.5), slot=0, bevel=0.05),
    *[dict(center=(0, s * 0.49, 0.1), size=(0.36, 0.06, 0.2), slot=1, bevel=0.012) for s in (-1, 1)],
], [GRAPHITE, SILVER], sources)
IC = mesh_object("SRC_REGULATOR", [
    dict(center=(0, 0, 0.06), size=(0.56, 0.56, 0.09), slot=0, bevel=0.012),
    *[dict(center=(s * 0.3, (i - 2.5) * 0.085, 0.012), size=(0.09, 0.04, 0.024), slot=1, bevel=0.005)
      for s in (-1, 1) for i in range(6)],
], [CERAMIC, SILVER], sources)
PAD = mesh_object("SRC_MODULE_PAD", [dict(center=(0, 0, 0.005), size=(0.1, 0.26, 0.01), bevel=0.003)], [GOLD], sources)
VIA = mesh_object("SRC_VIA", [
    dict(center=(0, 0, 0.003), size=(0.11, 0, 0.006), slot=0, bevel=0.002, round_part=True),
    dict(center=(0, 0, 0.0035), size=(0.05, 0, 0.006), slot=1, bevel=0, round_part=True),
], [COPPER, CERAMIC], sources)
PIN = mesh_object("SRC_SOCKET_CONTACT", [dict(center=(0, 0, 0.012), size=(0.06, 0.04, 0.024), bevel=0.006)], [GOLD], sources)
CONTACT = mesh_object("SRC_CONNECTOR_CONTACT", [
    dict(center=(0, 0.2, 0.14), size=(0.034, 0.05, 0.2), bevel=0.006),
    dict(center=(0, 0.36, 0.012), size=(0.034, 0.16, 0.024), bevel=0.005),
], [GOLD], sources)


# ---------- module positions ----------

pads, vias = [], []
half = MODULE / 2
for x, y in MODULES:
    for i in range(14):
        t = (i - 6.5) * 0.17
        pads += [(x + t, y - half + 0.3, 0, 0), (x + t, y + half - 0.3, 0, 0),
                 (x - half + 0.3, y + t, 0, 90), (x + half - 0.3, y + t, 0, 90)]
    for i in range(4):
        t = (i - 1.5) * 0.3
        vias += [(x - half - 0.2, y + 1.0 + t * 0.6, 0, 0), (x + half + 0.2, y - 1.0 + t * 0.6, 0, 0)]
for kind, table in (("REQUIREMENT", REQUIREMENTS), ("CAPABILITY", CAPABILITIES)):
    for name, (x, y) in table.items():
        plate(f"MODULE_OUTLINE_{name}", [rounded(MODULE, MODULE, 0.04, 2), rounded(MODULE - 0.08, MODULE - 0.08, 0.02, 2)],
              0, 0.007, COPPER, 0.001, (x, y))
        control = bpy.data.objects.new(f"CTRL_MODULE_{name}", None)
        control.empty_display_type, control.empty_display_size = "CUBE", half
        control.location = (x, y, 0.01)
        control["module_type"], control["footprint_cm"] = kind, MODULE
        link(control, "CONTROLLERS")
scatter("MODULE_PADS", PAD, pads)


# ---------- processor socket ----------

mesh_object("SOCKET_BASE", [
    dict(center=(0, 0, 0.1), size=(5.2, 5.5, 0.2), bevel=0.03),
    *[dict(center=(s * 2.5, 0, 0.27), size=(0.18, 5.3, 0.16), bevel=0.025) for s in (-1, 1)],
    *[dict(center=(0, s * 2.62, 0.27), size=(4.8, 0.18, 0.16), bevel=0.025) for s in (-1, 1)],
    *[dict(center=(s * 0.86, 0, 0.225), size=(0.08, 1.8, 0.07), bevel=0.01) for s in (-1, 1)],
    *[dict(center=(0, s * 0.86, 0.225), size=(1.64, 0.08, 0.07), bevel=0.01) for s in (-1, 1)],
], [POLYMER])
plate("SOCKET_FRAME", [rounded(6.4, 7.4, 0.25), rounded(5.3, 5.6, 0.2)], 0.14, 0.3, TITANIUM, 0.025)
mesh_object("SOCKET_HARDWARE", [
    *[dict(center=(sx * 2.9, sy * 3.28, 0.34), size=(0.5, 0, 0.14), bevel=0.04, round_part=True)
      for sx in (-1, 1) for sy in (-1, 1)],
    *[dict(center=(sx * 2.9, sy * 3.28, 0.408), size=(0.2, 0, 0.012), slot=1, bevel=0.002, round_part=True)
      for sx in (-1, 1) for sy in (-1, 1)],
    *[dict(center=(sx * 2.9, sy * 3.28, 0.07), size=(0.4, 0, 0.14), bevel=0.01, round_part=True)
      for sx in (-1, 1) for sy in (-1, 1)],
    *[dict(center=(sx * 1.5, sy * 3.5, 0.34), size=(0.7, 0.36, 0.12), bevel=0.04)
      for sx in (-1, 1) for sy in (-1, 1)],
], [SILVER, CERAMIC])
lever = bpy.data.curves.new("SOCKET_LEVER", "CURVE")
lever.dimensions, lever.bevel_depth, lever.bevel_resolution = "3D", 0.07, 4
spline = lever.splines.new("POLY")
shape = [(-1.5, -3.5, 0.36), (-0.95, -3.5, 0.36), (-0.75, -3.66, 0.36), (0.75, -3.66, 0.36), (0.95, -3.5, 0.36), (1.5, -3.5, 0.36)]
spline.points.add(len(shape) - 1)
for point, co in zip(spline.points, shape):
    point.co = (*co, 1)
lever.materials.append(SILVER)
link(bpy.data.objects.new("SOCKET_LEVER", lever))
grid = [((i - 18) * 0.125, (j - 19) * 0.125, 0.2, 45) for i in range(37) for j in range(39)]
scatter("SOCKET_CONTACTS", PIN, [p for p in grid if max(abs(p[0]), abs(p[1])) > 0.95])


# ---------- supporting components ----------

row = [-8.4 + 1.4 * i for i in range(13)]
cans = [(x, 7.95, 0, 0) for x, kind in zip(row, "CCCLCLLLLCCLC") if kind == "C"]
coils = [(x, 7.95, 0, 0) for x, kind in zip(row, "CCCLCLLLLCCLC") if kind == "L"]
cans += [(-9.3, -10.3, 0, 0), (9.3, -10.3, 0, 0)]
chips = [(x, 9.2, 0, 0) for x in row] + [(-2.5, -10.1, 0, 45), (2.5, -10.1, 0, 45)]
ceramic = [(x, 10.1, 0, 0) for x in row if abs(x) > 2.4]
small = [(x + dx, 9.2 + dy, 0, 90) for x in row for dx, dy in ((0.55, 0.2), (0.55, -0.2))]
for s in (-1, 1):
    ceramic += [(s * (1.0 + 0.3 * i), -9.7, 0, 90) for i in range(3)]          # beside the pulse pathway
    small += [(s * (1.0 + 0.3 * i), -9.3, 0, 90) for i in range(3)]
    small += [(s * 0.55, -8.4 + 0.62 * i, 0, 90) for i in range(7)]
    ceramic += [(s * (3.5 + 0.3 * i), -4.75, 0, 90) for i in range(3)]         # front corners of the socket
    small += [(s * (3.5 + 0.3 * i), -5.15, 0, 90) for i in range(3)]
    ceramic += [(s * (0.55 + 0.3 * i), 4.5, 0, 90) for i in range(3)]          # behind the socket
    small += [(s * (0.55 + 0.3 * i), 4.95, 0, 90) for i in range(3)]
    ceramic += [(s * 8.55, -10.5 + 0.3 * i, 0, 0) for i in range(3)]           # beside the front connectors
    vias += [(s * (1.1 + 0.2 * i), -10.6, 0, 0) for i in range(6)] + [(s * 0.3, -10.6 + 0.25 * i, 0, 0) for i in range(2)]
small += [((i - 2) * 0.28, (j - 2) * 0.28, 0.2, 0) for i in range(5) for j in range(5)]  # inside the socket opening
scatter("CAPACITORS_ALUMINUM", CAN, cans)
scatter("INDUCTORS", INDUCTOR, coils)
scatter("REGULATORS", IC, chips)
scatter("CAPACITORS_CERAMIC", MLCC, ceramic)
scatter("RESISTORS", RESISTOR, small)
scatter("VIAS", VIA, vias)

contacts = []
for name, x, y, turn in (("FRONT_LEFT", -6.2, -10.4, 0), ("FRONT_RIGHT", 6.2, -10.4, 0), ("REAR", 0, 10.95, 180)):
    body = mesh_object(f"CONNECTOR_{name}", [
        dict(center=(0, 0, 0.06), size=(4.0, 0.62, 0.12), bevel=0.02),
        *[dict(center=(0, s * 0.27, 0.22), size=(4.0, 0.08, 0.28), bevel=0.02) for s in (-1, 1)],
        *[dict(center=(s * 1.92, 0, 0.22), size=(0.16, 0.62, 0.28), bevel=0.02) for s in (-1, 1)],
        dict(center=(0, 0, 0.17), size=(3.5, 0.14, 0.16), bevel=0.015),
    ], [POLYMER])
    body.location = (x, y, 0)
    for i in range(44):
        t = (i - 21.5) * 0.08
        contacts += [(x + t, y, 0, 0), (x + t, y, 0, 180)]
scatter("CONNECTOR_CONTACTS", CONTACT, contacts)
print("MOTHERBOARD BUILT")
