"""Make the three functional units twice as large, as the user asked after seeing Step 07.

Run on the Step 07 working file. The units grow around their own centers, the region blocks make room, and the copper
between the units is refitted. Every path keeps its old trace_s range, so all signal timing stays exactly the same. The
close-up cameras step back a little (see s03_world_path.py). Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities")]
from mp_build import curves_of, strips
from s03_world_path import camera

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

K = 2.0                  # size of the units compared with Steps 04 to 07
HALF = 1.35 * K          # half the width of a unit now
HIGH = 0.58 + 0.28 * K   # top of the rails where they meet a unit
LOW = 0.86               # and over the region's blocks, as before
D = math.sqrt(0.5)
scene, objects = bpy.context.scene, bpy.data.objects
scene.frame_set(721)
UNITS = ("CLARITY", "FIT", "CONTINUITY")
for name in UNITS:
    mount = objects[f"MICRO_MOUNT_{name}"]
    mount.scale = (K,) * 3
    mount["open_area_cm"] = 3.0 * K

# ---------- the region blocks make room ----------

ROOM = HALF + 0.12
for name in UNITS:
    ob, mount = objects[f"MICRO_{name}_BLOCKS"], objects[f"MICRO_MOUNT_{name}"]
    old, items = ob.data, []
    for vert, size, tone in zip(old.vertices, old.attributes["size"].data, old.attributes["tone"].data):
        (x, y, z), (w, d, h) = vert.co, size.vector
        x, y = x - mount.location.x, y - mount.location.y
        box = (x - w / 2, y - d / 2, x + w / 2, y + d / 2)
        if box[0] < ROOM and box[2] > -ROOM and box[1] < ROOM and box[3] > -ROOM:  # keep the largest part outside
            parts = [(box[0], box[1], -ROOM, box[3]), (ROOM, box[1], box[2], box[3]), (box[0], box[1], box[2], -ROOM), (box[0], ROOM, box[2], box[3])]
            box = max(parts, key=lambda p: max(p[2] - p[0], 0) * max(p[3] - p[1], 0))
            if min(box[2] - box[0], box[3] - box[1]) < 0.12:
                continue
        items.append(((box[0] + box[2]) / 2 + mount.location.x, (box[1] + box[3]) / 2 + mount.location.y, z, box[2] - box[0], box[3] - box[1], h, tone.value))
    mesh = bpy.data.meshes.new(old.name)
    mesh.from_pydata([i[:3] for i in items], [], [])
    mesh.attributes.new("size", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [v for i in items for v in i[3:6]])
    mesh.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", [i[6] for i in items])
    print("BLOCKS", name, len(old.vertices), "to", len(items))
    ob.data = mesh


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
    for i, (low, high) in enumerate(levels or ()):
        for k, z in enumerate((low, high, high, low)):
            mesh.vertices[i * 4 + k].co.z = z
    ob.data = mesh
    print("REFIT", name, "now", round(ob["path_length"] / ratio, 2), "timed as", round(ob["path_length"], 2))


def at(s, w):
    return ((s + w) * D * K, (w - s) * D * K)


def mirrored(path):
    return [(-y, -x) for x, y in path]


EDGE, inputs = 4.62, []
for s, w, run in ((0.75, 1.0, 1.5), (0.75, 0.5, 2.1)):
    x, y = at(s, w)
    inputs.append([(EDGE, y - run), (x + run, y - run), (x, y)])
inputs = [*inputs, [(EDGE, -EDGE), at(0.75, 0)], mirrored(inputs[1]), mirrored(inputs[0])]
for i, path in enumerate(inputs):
    name = f"CLARITY_INPUT_{i + 1}"
    # Low over the blocks, and up the side of the unit right at its edge.
    (ax, ay), (bx, by) = path[-2:]
    reach = min(v for v in ((ax - HALF) / (ax - bx) if ax > HALF else 1, (-ay - HALF) / (by - ay) if -ay > HALF else 1) if v > 0)
    edge = lambda out: tuple(a + (b - a) * (reach - out / math.dist(*path[-2:])) for a, b in zip(*path[-2:]))
    path = [*path[:-1], edge(0.07), edge(0.02), path[-1]]
    tops = [0.28] * (len(path) - 2) + [0.28 * K] * 2
    refit(name, [(x / K, y / K) for x, y in path], 0.13, 0.1, -objects[name]["path_length"], [(0.0, top / K) for top in tops])

start = 10 / D - 1.9 * K + 0.02
PROFILE = ((start, 0.58, HIGH), (start - 0.10, 0.58, HIGH), (start - 0.15, 0.58, LOW), (7.40, 0.58, LOW), (7.33, 0.0, LOW), (7.28, 0.0, 0.07), (4.60, 0.0, 0.07), (4.55, 0.0, 0.78), (4.50, 0.5, 0.78))
PROFILE += tuple((-r, low, high) for r, low, high in reversed(PROFILE))
refit("SIGNAL_CLARITY_TO_FIT", [(r * D, -r * D) for r, _, _ in PROFILE], 0.36, 0.1, levels=[p[1:] for p in PROFILE])

PORT, LANE = 10 - 1.34 * K, 10 + 1.0 * K  # where a unit's side port is, and how far out
half = [(PORT, LANE), (PORT - 0.08, LANE), (PORT - 0.13, LANE), (PORT - 0.32, LANE), (PORT - 0.32 - (12.35 - LANE), 12.35), (5.24, 12.35), (5.17, 12.35), (5.12, 12.35)]
levels = [(0.58, HIGH)] * 2 + [(0.58, LOW)] * 4 + [(0.0, LOW), (0.0, 0.07)]
refit("SIGNAL_FIT_TO_CONTINUITY", [(-x, y) for x, y in half] + half[::-1], 0.30, 0.1, levels=levels + levels[::-1])

back = objects["SIGNAL_CONTINUITY_TO_CLARITY"]
down = [(y, x, top) for (x, y), (_, top) in zip(half, levels)]
way = down + [(x, -y, z) for x, y, z in reversed(down)] + [(LANE, -(10 - 1.16 * K), HIGH)]
points = back.data.splines[0].points
points.add(len(way) - len(points))
for point, co in zip(points, way):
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
next(n for n in group.nodes if n.bl_idname == "GeometryNodeCurvePrimitiveQuadrilateral").inputs["Width"].default_value = 0.30

# ---------- light and camera ----------

for name in UNITS:
    glow = objects[f"LIGHT_UNIT_{name}"]
    glow.location.z /= 1.4  # 2 cm above the larger unit
    for curve in curves_of(glow.data, "energy"):
        for key in curve.keyframe_points:
            key.co.y, key.handle_left.y, key.handle_right.y = key.co.y * 2, key.handle_left.y * 2, key.handle_right.y * 2
        curve.update()

eye, aim, focus = ([sorted(curves_of(objects[n], "location"), key=lambda c: c.array_index) for n in ("CTRL_CAMERA", "CTRL_CAMERA_TARGET", "CTRL_FOCUS")])
stop = curves_of(scene.camera.data, "dof.aperture_fstop")[0]
value = lambda curves, f: Vector([c.evaluate(f) for c in curves])
frames = range(721, 991)


def depths(where):
    return {f: (value(focus, f) - Vector(a)).dot((Vector(b) - Vector(a)).normalized()) for f, (a, b) in where.items()}


old_depth = depths({f: (value(eye, f), value(aim, f)) for f in frames})
path = {f: camera(f) for f in frames}
new_depth = depths(path)
for curves, part in ((eye, 0), (aim, 1)):
    for curve in curves:
        keys = {round(k.co.x): k for k in curve.keyframe_points}
        for f in frames:
            keys[f].co.y = path[f][part][curve.array_index]
        curve.update()
keys = {round(k.co.x): k for k in stop.keyframe_points}
for f in frames:  # the same softness from the new distance
    keys[f].co.y *= (old_depth[f] * 10 - 40) / (new_depth[f] * 10 - 40)
stop.update()

bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)