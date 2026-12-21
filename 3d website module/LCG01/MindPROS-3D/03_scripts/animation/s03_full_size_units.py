"""Let each functional chip fill its whole corner of the silicon die, out to the die's edge, as the user asked.

Run on the Step 07 working file with the original small units (it replaces s03_larger_units.py). The chips grow over
their regions, gain fine blocks on their surface, and the copper between them is refitted. Every path keeps its old
trace_s range, so all signal timing stays exactly the same. Camera framing is in s03_world_path.py.
Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities")]
from mp_build import animate, curves_of, strips
from s03_dive_path import ORIGIN, ease
from s03_world_path import LEVEL, UNITS, camera

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

CENTER = UNITS["CONTINUITY"][0]
CHIP = 6.2               # half the width of a chip: from beside the core's circuits to the edge of the die
K, TALL = 3.2, 2.0       # how much wider and taller the circuits on the chip become
TOP = 0.58               # platform surface
DECK = TOP + 0.22 * TALL # chip surface
HIGH = TOP + 0.28 * TALL # top of the rails on the chips
D = math.sqrt(0.5)
scene, objects = bpy.context.scene, bpy.data.objects
START = {"CLARITY": 721, "FIT": 796, "CONTINUITY": 871}  # first visible frame of each chip
scene.frame_set(990)

# ---------- the regions reach the edge of the die ----------

INNER, STRETCH = 5.12, (17.78 - 5.12) / (14.8 - 5.2)


def outward(v):
    return math.copysign(INNER + (abs(v) - 5.2) * STRETCH, v)


region_blocks = {}
for name in UNITS:
    for part in ("LAYER", "PLATFORM", "BORDER"):
        data = objects[f"MICRO_{name}_{part}"].data
        for point in data.vertices if hasattr(data, "vertices") else [p for s in data.splines for p in s.points]:
            point.co.x, point.co.y = outward(point.co.x), outward(point.co.y)
    mesh, items = objects[f"MICRO_{name}_BLOCKS"].data, []
    for vert, size, tone in zip(mesh.vertices, mesh.attributes["size"].data, mesh.attributes["tone"].data):
        vert.co.x, vert.co.y = outward(vert.co.x), outward(vert.co.y)
        size.vector = (size.vector[0] * STRETCH, size.vector[1] * STRETCH, size.vector[2])
        items.append((vert.co.x, vert.co.y, *size.vector, tone.value))
    region_blocks[name] = items
    mount = objects[f"MICRO_MOUNT_{name}"]
    mount.location = (*UNITS[name], TOP)
    mount.scale = (K, K, TALL)
    mount["open_area_cm"] = 2 * CHIP
    for part in ("GLASS", "DECK", "BORDER"):
        ob = objects[f"{name}_{part}"]
        ob.scale = (CHIP / 1.35 / K,) * 2 + (1,)


# ---------- the copper is refitted, with the old trace_s range ----------

def refit(name, path, width, height, start=0.0, levels=None):
    """Replace the rail's mesh. trace_s runs from start over path_length, as before."""
    ob = objects[name]
    spare = strips(f"{name}_NEW", [path], width, height, ob.data.materials[0], ob.users_collection[0].name, ob.parent)
    mesh = spare.data
    objects.remove(spare)
    trace = mesh.attributes["trace_s"].data
    ratio = ob["path_length"] / max(d.value for d in trace)
    for item in trace:
        item.value = start + item.value * ratio
    for i, (low, high) in enumerate(levels):
        for k, z in enumerate((low, high, high, low)):
            mesh.vertices[i * 4 + k].co.z = z
    ob.data = mesh
    print("REFIT", name, "now", round(ob["path_length"] / ratio, 2), "timed as", round(ob["path_length"], 2))


def at(s, w):
    return ((s + w) * D * K, (w - s) * D * K)


def mirrored(path):
    return [(-y, -x) for x, y in path]


EDGE, inputs = CHIP - 0.45, []
for s, w, run in ((0.75, 1.0, 1.3), (0.75, 0.5, 2.5)):
    x, y = at(s, w)
    inputs.append([(EDGE, y - run), (x + run, y - run), (x, y)])
inputs = [*inputs, [(EDGE, -EDGE), at(0.75, 0)], mirrored(inputs[1]), mirrored(inputs[0])]
for i, path in enumerate(inputs):
    name = f"CLARITY_INPUT_{i + 1}"
    refit(name, [(x / K, y / K) for x, y in path], 0.11, 0.05, -objects[name]["path_length"], [(0.2, 0.28)] * len(path))
    objects[name].parent = objects["UNIT_CLARITY_BODY"]  # they lie on the chip now, so they rise with it

low = DECK - 0.04
PROFILE = ((CENTER / D - 1.9 * K + 0.02, low, HIGH), (7.36, low, HIGH), (7.20, 0.0, HIGH), (7.15, 0.0, 0.07), (4.60, 0.0, 0.07), (4.55, 0.0, 0.78), (4.50, 0.5, 0.78))
PROFILE += tuple((-r, a, b) for r, a, b in reversed(PROFILE))
refit("SIGNAL_CLARITY_TO_FIT", [(r * D, -r * D) for r, _, _ in PROFILE], 0.40, 0.1, levels=[p[1:] for p in PROFILE])

PORT, SIDE, LANE = CENTER - 1.34 * K, CENTER + 1.0 * K, 15.1  # side port of a chip, and a free lane between the circuits and the contacts
half = [(PORT, SIDE), (PORT - 0.2, SIDE), (PORT - 0.2 - (LANE - SIDE), LANE), (5.24, LANE), (5.06, LANE), (5.01, LANE)]
levels = [(low, HIGH)] * 4 + [(0.0, HIGH), (0.0, 0.07)]
refit("SIGNAL_FIT_TO_CONTINUITY", [(-x, y) for x, y in half] + half[::-1], 0.36, 0.1, levels=levels + levels[::-1])

back = objects["SIGNAL_CONTINUITY_TO_CLARITY"]
down = [(y, x, top) for (x, y), (_, top) in zip(half, levels)]
way = down + [(x, -y, z) for x, y, z in reversed(down)] + [(SIDE, -(CENTER - 1.16 * K), HIGH)]
points = back.data.splines[0].points
for point, co in zip(points, way, strict=True):
    point.co = (*co, 1)
group = back.modifiers[0].node_group
length = sum(math.dist(a, b) for a, b in zip(way, way[1:]))
link = next(l for l in group.links if l.from_node.bl_idname == "GeometryNodeSplineParameter")
source, sink = link.from_socket, link.to_socket
keep = group.nodes.new("ShaderNodeMath")
keep.operation, keep.label = "MULTIPLY", "Keep the signal timing"
keep.inputs[1].default_value = back["path_length"] / length
group.links.new(source, keep.inputs[0])
group.links.new(keep.outputs[0], sink)
next(n for n in group.nodes if n.bl_idname == "GeometryNodeCurvePrimitiveQuadrilateral").inputs["Width"].default_value = 0.36

# ---------- fine blocks on the chips, wherever the circuits leave room ----------

bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
base = Vector(ORIGIN)
for name, (cx, cy) in UNITS.items():
    body = objects[f"UNIT_{name}_BODY"]
    busy = [o for o in body.children_recursive if o.type in ("MESH", "CURVE") and not o.name.endswith(("_GLASS", "_DECK", "_BORDER"))]
    busy += [objects[n] for n in ("SIGNAL_CLARITY_TO_FIT", "SIGNAL_FIT_TO_CONTINUITY", "SIGNAL_CONTINUITY_TO_CLARITY")]
    points, faces = [], []
    for ob in busy:
        item = ob.evaluated_get(graph)
        mesh, first = item.to_mesh(), len(points)
        points += [(*(item.matrix_world @ v.co - base).xy, 0.0) for v in mesh.vertices]
        faces += [tuple(first + i for i in p.vertices) for p in mesh.polygons]
        item.to_mesh_clear()
    circuits = BVHTree.FromPolygons(points, faces)

    def free(x, y, w, d):
        n, m = max(2, math.ceil(w / 0.15)), max(2, math.ceil(d / 0.15))
        return all(circuits.find_nearest(Vector((x + (i / n - 0.5) * w, y + (j / m - 0.5) * d, 0)), 0.16)[0] is None for i in range(n + 1) for j in range(m + 1))

    def place(x, y, w, d, h, tone):
        """The block, or the parts of it that fit beside the circuits."""
        reach = CHIP - 0.5 - max(abs(x - cx) + w / 2, abs(y - cy) + d / 2)
        if reach >= 0 and free(x, y, w, d):
            return [(x, y, w, d, h, tone)]
        if max(w, d) < 0.36:
            return []
        if w > d:
            return [b for side in (-1, 1) for b in place(x + side * w / 4, y, w / 2 - 0.03, d, h, tone)]
        return [b for side in (-1, 1) for b in place(x, y + side * d / 4, w, d / 2 - 0.03, h, tone)]

    # The middle of the region had no blocks, so its pattern is repeated there.
    pattern = region_blocks[name]
    hole = max(2.2, 1.5 * STRETCH)
    sx, sy = math.copysign(1, cx), math.copysign(1, cy)
    middle = [(x - sx * 3.9, y, *rest) for x, y, *rest in pattern if abs(x - sx * 3.9 - cx) < hole and abs(y - cy) < hole and abs(x - cx) > hole]
    blocks = [b for item in pattern + middle for b in place(*item)]
    chosen, taken = [], {}
    for b in blocks:  # the repeated pattern may not overlap the original
        x, y, w, d = b[:4]
        cells = [(i, j) for i in range(int((x - w / 2) // 1), int((x + w / 2) // 1) + 1) for j in range(int((y - d / 2) // 1), int((y + d / 2) // 1) + 1)]
        near = {o for c in cells for o in taken.get(c, ())}
        if b not in pattern and any(abs(x - o[0]) < (w + o[2]) / 2 and abs(y - o[1]) < (d + o[3]) / 2 and not (abs(x - o[0]) < 1e-6 and abs(y - o[1]) < 1e-6) for o in near):
            continue
        chosen.append(b)
        for c in cells:
            taken.setdefault(c, []).append(b)
    mesh = bpy.data.meshes.new(f"{name}_SURFACE_BLOCKS")
    mesh.from_pydata([((x - cx) / K, (y - cy) / K, 0.22) for x, y, *_ in chosen], [], [])
    mesh.attributes.new("size", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [v for _, _, w, d, h, _ in chosen for v in (w / K, d / K, 0.45 * h / TALL)])
    mesh.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", [b[5] for b in chosen])
    ob = objects.new(mesh.name, mesh)
    bpy.data.collections[f"UNIT_{name}"].objects.link(ob)
    ob.parent = body
    ob.modifiers.new("Blocks", "NODES").node_group = objects[f"MICRO_{name}_BLOCKS"].modifiers[0].node_group
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, {START[name] - 1: True, START[name]: False}, "CONSTANT")
    glow = objects[f"LIGHT_UNIT_{name}"].data
    for curve in curves_of(glow, "energy"):
        for key in curve.keyframe_points:
            key.co.y, key.handle_left.y, key.handle_right.y = key.co.y * 5, key.handle_left.y * 5, key.handle_right.y * 5
        curve.update()
    print("SURFACE", name, len(chosen), "blocks")

# ---------- camera, focus and softness ----------

curves = {n: sorted(curves_of(objects[n], "location"), key=lambda c: c.array_index) for n in ("CTRL_CAMERA", "CTRL_CAMERA_TARGET", "CTRL_FOCUS")}
stop = curves_of(scene.camera.data, "dof.aperture_fstop")[0]
value = lambda n, f: Vector([c.evaluate(f) for c in curves[n]])
frames = range(721, 991)
depth = lambda eye, aim, focus: (focus - eye).dot((aim - eye).normalized())
old = {f: depth(*(value(n, f) for n in curves)) for f in frames}
first = value("CTRL_FOCUS", 720)


def focus(frame):
    point = first
    for name, start, end in (("CLARITY", 720, 748), ("FIT", 795, 823), ("CONTINUITY", 870, 894)):
        point = point.lerp(Vector((*UNITS[name], LEVEL)) + base, ease(frame, start, end))
    return point


new = {f: (*(Vector(p) for p in camera(f)), focus(f)) for f in frames}
for part, group in enumerate(curves.values()):
    for curve in group:
        keys = {round(k.co.x): k for k in curve.keyframe_points}
        for f in frames if part < 2 else range(721, 946):  # the focus has no keys after 945, where it stands still
            keys[f].co.y = new[f][part][curve.array_index]
        curve.update()
keys = {round(k.co.x): k for k in stop.keyframe_points}
for f in frames:  # the same softness from the new distance
    keys[f].co.y *= (old[f] * 10 - 40) / (depth(*new[f]) * 10 - 40)
stop.update()

scene.frame_set(721)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)