"""Build the microscopic world inside the chip from reference NB-16. Import it from a scene step; it does not save.

It is the die's own layout, 20 times larger and more detailed, in cm around CTRL_MICRO_WORLD. Small blocks are points
that Geometry Nodes turns into instances of two source blocks, so they stay light and editable. Circuits are curves.
The copper pathway and its landing pad share one mesh between the die and this world, so they match exactly.
"""
import math
import random

import bpy

from mp_build import Surface, empty, mirror_property, plate, rounded, strips
from s03_dive_path import DIAGONAL, ORIGIN, PAD, PAD_TOP, SCALE

if "CTRL_MICRO_WORLD" in bpy.data.objects:
    raise SystemExit("This file already contains the microscopic world")

WORLD, WIRES = "SEMICONDUCTOR_WORLD", "INTERNAL_CIRCUIT_PATHWAYS"
BLUE = (0.06, 0.32, 1.0)
DIE_TOP = 0.112                       # die surface above PROC_MOUNT_SILICON_DIE
INNER, OUTER, CORE = 5.2, 14.8, 3.2   # region and core edges from the center
REGIONS = {"CLARITY": (1, -1), "FIT": (-1, 1), "CONTINUITY": (1, 1)}  # front right, left, rear
PLATES = ((-14.8, -7.0, -10.0, -3.0), (-7.0, -14.8, -3.0, -10.0))      # memory on both sides of the pathway
existing = set(bpy.data.objects)
material, rng = bpy.data.materials, random.Random(16)
root = empty("CTRL_MICRO_WORLD", None, ORIGIN, 4, "CUBE")
root["path_head"], root["path_pulse"] = -0.1, -1.0


# ---------- materials ----------

def micro(source, name):
    """The die's own material, with its color drift stretched to the new scale."""
    surface = Surface.copy_of(source, name)
    noise = next(n for n in surface.nodes if n.type == "TEX_NOISE")
    noise.inputs["Scale"].default_value /= SCALE
    mapping = next(n for n in surface.nodes if n.type == "MAPPING")
    surface.links.new(surface.nodes.new("ShaderNodeNewGeometry").outputs["Position"], mapping.inputs["Vector"])
    return surface


silicon = micro("MAT_DIE_SILICON", "MAT_MICRO_SILICON")
logic = micro("MAT_DIE_LOGIC", "MAT_MICRO_LOGIC")
next(n for n in logic.nodes if n.type == "ATTRIBUTE").attribute_type = "INSTANCER"  # each block carries its own tone
glass = Surface("MAT_MICRO_GLASS", (0.012, 0.030, 0.038), 0, 0.06)
glass.shader.inputs["Coat Weight"].default_value = 0.5
copper = Surface("MAT_MICRO_COPPER", material["MAT_COPPER"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3], 1, 0.34)
copper.rough(copper.noise(6, detail=4), 0.28, 0.42)
pathway = Surface("MAT_COPPER_PATHWAY", copper.shader.inputs["Base Color"].default_value[:3], 1, 0.34)
grain = pathway.noise(70, (1, 1, 1), 6)  # the finest grain fills the frame at the scale change
pathway.rough(grain, 0.26, 0.46)
tint = pathway.nodes.new("ShaderNodeMix")
tint.data_type = "RGBA"
base = pathway.shader.inputs["Base Color"].default_value[:3]
tint.inputs[6].default_value, tint.inputs[7].default_value = (*(v * 0.78 for v in base), 1), (*(min(v * 1.12, 1) for v in base), 1)
pathway.links.new(pathway.remap(grain, 0.3, 0.7, 0.0, 1.0), tint.inputs[0])
pathway.links.new(tint.outputs[2], pathway.shader.inputs["Base Color"])
along = pathway.attribute("trace_s", "GEOMETRY")
drawn = pathway.math("SUBTRACT", pathway.attribute("path_head", "OBJECT"), along)
pathway.links.new(pathway.remap(drawn, 0.0, 0.03, 0.0, 1.0, True), pathway.shader.inputs["Alpha"])
behind = pathway.math("SUBTRACT", pathway.attribute("path_pulse", "OBJECT"), along)
tail = pathway.math("EXPONENT", pathway.math("MULTIPLY", pathway.math("MAXIMUM", behind, 0.0), -16))
pathway.emit(BLUE, pathway.math("MULTIPLY", pathway.math("MULTIPLY", pathway.remap(behind, 0.0, 0.02, 0.0, 1.0, True), tail), 2.5))


# ---------- the shared copper pathway ----------

def diagonal(r):
    return (-r * DIAGONAL, -r * DIAGONAL)


def trail(name, start, end, width, height, parent, level):
    """A straight piece of the pathway. trace_s counts from the die edge toward the core on every piece."""
    ob = strips(name, [[diagonal(start), diagonal(end)]], width, height, pathway.mat, "PROCESSOR_INTERNALS" if parent is die else WORLD, parent)
    ob.location.z = level
    for item in ob.data.attributes["trace_s"].data:
        item.value += EDGE - start
    return ob


die = bpy.data.objects["PROC_MOUNT_SILICON_DIE"]
twin = empty("MICRO_SHARED_PATHWAY", root, (0, 0, -DIE_TOP * SCALE), 2)
twin.scale = (SCALE,) * 3
EDGE, CORNER = 0.77 / DIAGONAL, 0.27 / DIAGONAL
trails = [trail("PROC_PATHWAY_COPPER", EDGE, CORNER, 0.05, 0.006, die, DIE_TOP),
          trail("PROC_PATHWAY_PAD", PAD + 0.11, PAD - 0.11, 0.17, PAD_TOP, die, DIE_TOP)]
for source in list(trails):
    ob = bpy.data.objects.new(source.name.replace("PROC_", "MICRO_"), source.data)
    bpy.data.collections[WORLD].objects.link(ob)
    ob.parent, ob.location = twin, source.location
    trails.append(ob)
trails.append(trail("MICRO_PATHWAY_TO_CORE", CORNER, CORE / SCALE / DIAGONAL, 0.05, 0.006, twin, DIE_TOP))
for ob in trails:
    for name in ("path_head", "path_pulse"):
        mirror_property(ob, name, root)


# ---------- instanced blocks ----------

def block(name, mat):
    """Unit block with a chamfered top. Its origin is on its underside."""
    rings = [[(x * half, y * half, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for half, z in ((0.5, 0), (0.5, 0.7), (0.455, 1))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p for ring in rings for p in ring], [], [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4, a + 4 + i) for a in (0, 4) for i in range(4)] + [(8, 9, 10, 11)])
    mesh.materials.append(mat)
    ob = bpy.data.objects.new(name, mesh)
    bpy.data.collections[WORLD].objects.link(ob)
    ob.parent, ob.hide_render, ob.hide_viewport = root, True, True  # only a source for the instances
    group = bpy.data.node_groups.new(f"GN_{name}", "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        group.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
    start, end, size, info, spread = (group.nodes.new(n) for n in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInputNamedAttribute",
                                                                  "GeometryNodeObjectInfo", "GeometryNodeInstanceOnPoints"))
    size.data_type = "FLOAT_VECTOR"
    size.inputs["Name"].default_value, info.inputs["Object"].default_value, info.inputs["As Instance"].default_value = "size", ob, True
    for a, b in ((start.outputs[0], spread.inputs["Points"]), (info.outputs["Geometry"], spread.inputs["Instance"]),
                 (next(o for o in size.outputs if o.enabled and o.name == "Attribute"), spread.inputs["Scale"]), (spread.outputs[0], end.inputs[0])):
        group.links.new(a, b)
    return group


BLOCKS = {"logic": block("MICRO_BLOCK_LOGIC", logic.mat), "gold": block("MICRO_BLOCK_GOLD", material["MAT_GOLD"])}


def field(name, items, kind="logic"):
    """items: (x, y, z of the underside, width, depth, height, tone)"""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([i[:3] for i in items], [], [])
    mesh.attributes.new("size", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [v for i in items for v in i[3:6]])
    mesh.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", [i[6] for i in items])
    ob = bpy.data.objects.new(name, mesh)
    bpy.data.collections[WORLD].objects.link(ob)
    ob.parent = root
    ob.modifiers.new("Blocks", "NODES").node_group = BLOCKS[kind]
    return ob


def stacked(x, y, z, w, d, tone):
    """One computational block with up to two thinner layers on top."""
    h = rng.uniform(0.05, 0.13)
    items = [(x, y, z, w, d, h, tone)]
    while len(items) < 3 and min(w, d) > 0.22 and rng.random() < 0.38:
        z, w, d, h = z + h, w * 0.72, d * 0.72, 0.05
        items.append((x, y, z, w, d, h, min(tone + 0.25, 1)))
    return items


def split(x0, y0, x1, y1, smallest):
    w, h = x1 - x0, y1 - y0
    length = max(w, h)
    if length < 2 * smallest or (length < 4.5 * smallest and rng.random() < 0.2):
        return [(x0, y0, x1, y1)]
    cut = rng.uniform(0.35, 0.65) * length
    parts = ((x0, y0, x0 + cut, y1), (x0 + cut, y0, x1, y1)) if w > h else ((x0, y0, x1, y0 + cut), (x0, y0 + cut, x1, y1))
    return [b for p in parts for b in split(*p, smallest)]


def fill(rects, level, sign, hole, gap=0.07):
    """Blocks on a region, leaving its center open for the functional unit that comes later."""
    middle, items = (INNER + OUTER) / 2, []
    for x0, y0, x1, y1 in rects:
        if x0 < middle + hole and x1 > middle - hole and y0 < middle + hole and y1 > middle - hole:
            continue
        items += stacked(sign[0] * (x0 + x1) / 2, sign[1] * (y0 + y1) / 2, level, x1 - x0 - gap, y1 - y0 - gap, rng.random())
    return items


# ---------- foundation, regions and core ----------

def box(name, x0, y0, x1, y1, bottom, top, mat, collection=WORLD, bevel=0.02):
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return plate(name, [outline], bottom, top, mat, collection, root, bevel)


def border(name, x0, y0, x1, y1, level, width):
    x = (x0 + x1) / 2
    ob = strips(name, [[(x, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), (x, y0)]], width, 0.05, copper.mat, WORLD, root)
    ob.location.z = level
    return ob


plate("MICRO_FOUNDATION", [rounded(36, 36, 0.04, 1)], -DIE_TOP * SCALE, 0, silicon.mat, WORLD, root, 0.02)
a, b, TOP = INNER + 0.35, OUTER - 0.35, 0.58
rows = [a + i * (b - a) / 16 for i in range(17)]
columns = [a + g * (b - a) / 4 + i * ((b - a) / 4 - 0.25) / 8 for g in range(4) for i in range(8)]
layouts = {
    "CLARITY": [(x, y, x + (b - a) / 4 / 8 - 0.03, y + (b - a) / 16) for x in columns for y in rows[:-1]],
    "FIT": split(a, a, b, b, 0.34),
    "CONTINUITY": [],
}
y = a
while y < b - 0.2:  # long bands; simpler than the others because this region is farthest from the camera
    depth, x = rng.choice((0.22, 0.34, 0.5)), a
    while x < b - 0.4:
        end = min(x + rng.uniform(1.6, 3.6), b)
        layouts["CONTINUITY"].append((x, y, end, min(y + depth, b)))
        x = end
    y += depth
for name, (sx, sy) in REGIONS.items():
    x0, x1 = sorted((sx * INNER, sx * OUTER))
    y0, y1 = sorted((sy * INNER, sy * OUTER))
    box(f"MICRO_{name}_LAYER", x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, 0, 0.32, glass.mat)
    box(f"MICRO_{name}_PLATFORM", x0, y0, x1, y1, 0.32, TOP, silicon.mat)
    border(f"MICRO_{name}_BORDER", x0 + 0.15, y0 + 0.15, x1 - 0.15, y1 - 0.15, TOP, 0.2)
    field(f"MICRO_{name}_BLOCKS", fill(layouts[name], TOP, (sx, sy), 1.5))
    mount = empty(f"MICRO_MOUNT_{name}", root, (sx * 10, sy * 10, TOP), 1.5, "SINGLE_ARROW")
    mount["open_area_cm"] = 3.0
for i, (x0, y0, x1, y1) in enumerate(PLATES):
    box(f"MICRO_MEMORY_{i + 1}", x0, y0, x1, y1, 0, 0.22, silicon.mat)
    n, m = round((x1 - x0) / 0.5), round((y1 - y0) / 0.5)
    w, d = (x1 - x0 - 0.4) / n, (y1 - y0 - 0.4) / m
    field(f"MICRO_MEMORY_{i + 1}_BLOCKS", [(x0 + 0.2 + (p + 0.5) * w, y0 + 0.2 + (q + 0.5) * d, 0.22, w - 0.08, d - 0.08, 0.06, 0.85 + 0.15 * rng.random())
                                         for p in range(n) for q in range(m)])
box("MICRO_CORE_LAYER", -CORE + 0.08, -CORE + 0.08, CORE - 0.08, CORE - 0.08, 0, 0.28, glass.mat)
box("MICRO_CORE", -CORE, -CORE, CORE, CORE, 0.28, 0.5, silicon.mat)
border("MICRO_CORE_BORDER", -CORE + 0.1, -CORE + 0.1, CORE - 0.1, CORE - 0.1, 0.5, 0.1)
field("MICRO_CORE_BLOCKS", [i for x0, y0, x1, y1 in split(-2.9, -2.9, 2.9, 2.9, 0.24)
                            for i in stacked((x0 + x1) / 2, (y0 + y1) / 2, 0.5, x1 - x0 - 0.06, y1 - y0 - 0.06, rng.random())])

# Fine structures beside the pathway, smallest where the camera passes closest.
fine = []
for i in range(28):
    for j in range(28):
        x, y = -15.2 + i * 0.42, -15.2 + j * 0.42
        r, off = -(x + y) * DIAGONAL, abs(x - y) * DIAGONAL
        if off < (2.1 if 9.7 < r < 15.1 else 0.95) or any(x0 - 0.3 < x < x1 + 0.3 and y0 - 0.3 < y < y1 + 0.3 for x0, y0, x1, y1 in PLATES):
            continue
        if math.sin(i * 0.9) + math.sin(j * 0.9) < -0.9:  # open silicon between the groups
            continue
        if off < 3.2:
            fine += [(x + p * 0.1, y + q * 0.1, 0, 0.15, 0.15 * rng.choice((1, 0.6)), rng.uniform(0.02, 0.06), rng.random()) for p in (-1, 1) for q in (-1, 1)]
        else:
            fine.append((x, y, 0, 0.34, rng.choice((0.34, 0.2)), rng.uniform(0.03, 0.08), rng.random()))
field("MICRO_FINE_STRUCTURES", fine)


# ---------- circuits ----------

profile = bpy.data.curves.new("MICRO_WIRE_PROFILE", "CURVE")
profile.dimensions = "2D"
shape = profile.splines.new("POLY")
shape.points.add(3)
for point, co in zip(shape.points, ((-0.08, 0), (0.08, 0), (0.06, 0.05), (-0.06, 0.05))):
    point.co = (*co, 0, 1)
shape.use_cyclic_u = True
section = bpy.data.objects.new("MICRO_WIRE_PROFILE", profile)
bpy.data.collections[WIRES].objects.link(section)
section.parent, section.hide_render, section.hide_viewport = root, True, True


def circuit(name, paths):
    """Editable copper lines: move the curve points to reroute them."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.twist_mode, curve.bevel_mode, curve.bevel_object, curve.use_fill_caps = "3D", "Z_UP", "OBJECT", section, True
    for path in paths:
        spline = curve.splines.new("POLY")
        spline.points.add(len(path) - 1)
        for point, (x, y) in zip(spline.points, path):
            point.co = (x, y, 0, 1)
    curve.materials.append(copper.mat)
    ob = bpy.data.objects.new(name, curve)
    bpy.data.collections[WIRES].objects.link(ob)
    ob.parent = root
    return ob


gold = []


def bundle(sign, far, pitch, stop, corner):
    """Seven lines from each of two core sides, turning once at 45 degrees into the block in that corner."""
    paths = []
    for i in range(7):
        t, x = 0.6 + 0.33 * i, far - pitch * i
        line = [(CORE, t), (x - corner, t), (x, t + corner), (x, stop)]
        for swap in (False, True):
            paths.append([(sign[0] * q, sign[1] * p) if swap else (sign[0] * p, sign[1] * q) for p, q in line])
            for (p, q), size in (((CORE + 0.2, t), (0.4, 0.2)), ((x, stop - 0.25), (0.26, 0.4))):
                if swap:
                    p, q, size = q, p, size[::-1]
                gold.append((sign[0] * p, sign[1] * q, 0, *size, 0.075, 0))
    return paths


for name, sign in REGIONS.items():
    circuit(f"CIRCUIT_CORE_{name}", bundle(sign, 12.0, 0.75, INNER + 0.08, 1.4))
circuit("CIRCUIT_CORE_MEMORY", bundle((-1, -1), 14.0, 0.6, 3.04, 0.35))
links = [[(-INNER - 0.08, y), (-1, y), (-0.4, y + 0.6), (INNER + 0.08, y + 0.6)] for y in (12.7, 13.2, 13.7)]
circuit("CIRCUIT_FIT_CONTINUITY", links)
circuit("CIRCUIT_CONTINUITY_CLARITY", [[(q, -p) for p, q in path] for path in links])
circuit("CIRCUIT_CHANNELS", [[turn(CORE, t), turn(11.8, t)] for t in (-0.25, 0.0, 0.25)
                             for turn in (lambda p, q: (p, q), lambda p, q: (-p, q), lambda p, q: (q, p), lambda p, q: (q, -p))])
for side in range(4):
    for i in range(69):
        for out, depth in ((16.9, 0.8), (16.05, 0.32)):
            t = (i - 34) * 0.44
            x, y = ((t, -out), (out, t), (t, out), (-out, t))[side]
            gold.append((x, y, 0, *((0.24, depth) if side % 2 == 0 else (depth, 0.24)), 0.05, 0))
field("MICRO_GOLD_CONTACTS", gold, "gold")

MICRO = [o for o in bpy.data.objects if o not in existing and o.type != "EMPTY" and not o.hide_render and not o.name.startswith("PROC_")]
ON_DIE = trails[:2]
print("MICRO WORLD", len(MICRO), "objects,", sum(len(o.data.vertices) for o in MICRO if o.modifiers), "instanced blocks")