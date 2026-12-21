"""Check Scene 03 Step 04, then compare frames 1-720 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step04.py -- <new .blend> <previous .blend>

Add "step" or "earlier" to run only the step checks or only the comparison, for example side by side.
"""
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen

new, previous, *only = sys.argv[sys.argv.index("--") + 1:]
FIRST, LAST = 721, 795
if only == ["earlier"]:
    compare(previous, new, FIRST - 1)
    finish()
    sys.exit()


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
graph_at(FIRST - 1)
before = contents()
bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
objects, scene = bpy.data.objects, bpy.context.scene
added = [o for o in objects if o.name not in before]
solid = [o for o in added if o.type in ("MESH", "CURVE")]
for frame in (1, 400, 687, FIRST - 1):
    graph_at(frame)
    check(all(o.hide_render and o.hide_viewport for o in solid), f"new objects are visible at frame {frame}")
check(all(contents()[n] == v for n, v in before.items()), "earlier objects or visibility changed at frame 720")

# ---------- the unit fits its place ----------

graph = graph_at(FIRST)
mount = objects["MICRO_MOUNT_CLARITY"].evaluated_get(graph).matrix_world.translation.copy()
body = [o.name for o in solid if o.parent and o.parent.name == "UNIT_CLARITY_BODY"]
inputs = [o.name for o in sorted(solid, key=lambda o: o.name) if o.name.startswith("CLARITY_INPUT_")]
check(len(inputs) == 5, "there are not five inputs")
top = max(p.z for n in body for p in corners(n, graph)) - mount.z
print(f"UNIT top is {top:.3f} cm from the platform surface at frame {FIRST}")
check(top < 0, "the unit pops out of the silicon on its first frame")
check(all(objects[n].evaluated_get(graph)["drawn"] < -objects[n]["path_length"] for n in inputs), "an input is visible on its first frame")
graph = graph_at(LAST)
reach = max(max(abs(p.x - mount.x), abs(p.y - mount.y)) for n in body for p in corners(n, graph))
low = min(p.z for n in body for p in corners(n, graph)) - mount.z
print(f"UNIT reaches {reach:.2f} cm from its center, underside {low:.4f}")
check(reach < 1.5 and abs(low) < 1e-3, "the unit does not sit in the open area")
blocks = objects["MICRO_CLARITY_BLOCKS"].data
tallest = max(v.co.z + s.vector[2] for v, s in zip(blocks.vertices, blocks.attributes["size"].data)) - 0.58
rail = max(p.z for p in corners(inputs[0], graph)) - mount.z
print(f"RAILS reach {rail:.3f}, tallest block {tallest:.3f}")
check(rail > tallest, "region blocks stick through the inputs")


def tree(name):
    item = objects[name].evaluated_get(graph)
    mesh = item.to_mesh()
    result = BVHTree.FromPolygons([item.matrix_world @ v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])
    item.to_mesh_clear()
    return result


trees = {n: tree(n) for n in [*inputs, "SIGNAL_CLARITY_TO_FIT"]}
pairs = [(a, b) for i, a in enumerate(trees) for b in list(trees)[i + 1:]]
check(not [p for p in pairs if trees[p[0]].overlap(trees[p[1]])], "signal paths cross each other")
circuits = [o.name for o in objects if o.name.startswith("CIRCUIT_")]
hits = [c for c in circuits if tree(c).overlap(trees["SIGNAL_CLARITY_TO_FIT"])]
check(not hits, f"the route to Fit crosses {hits}")

# ---------- signals ----------

spacing = objects[inputs[0]]["spacing"]
pulse = {n: [] for n in inputs}
gain, activity, levels, energy, sent, track, blur = {n: [] for n in inputs}, [], [], [], [], [], []
for frame in range(715, LAST + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    eye = camera.matrix_world.translation.copy()
    axes = camera.matrix_world.to_3x3().normalized()
    focus = objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation
    deep = (focus - eye).dot(-axes.col[2])
    track.append((eye, camera.matrix_world.to_quaternion(), deep))
    blur.append(1600 / camera.data.dof.aperture_fstop / (deep * 10 - 40) * 0.3 / 36 * 1920)
    check(camera.data.lens == 40 and camera.data.dof.use_dof, f"the lens or focus switches at frame {frame}")
    if frame < FIRST:
        continue
    for n in inputs:
        item = objects[n].evaluated_get(graph)
        pulse[n].append(item["pulse"])
        gain[n].append(item["gain"])
    activity.append(objects["UNIT_CLARITY_DECODER"].evaluated_get(graph)["activity"])
    levels.append([objects[f"CLARITY_RECEIVER_{i}"].evaluated_get(graph)["level"] for i in range(1, 6)])
    energy.append(objects["LIGHT_UNIT_CLARITY"].evaluated_get(graph).data.energy)
    sent.append(objects["SIGNAL_CLARITY_TO_FIT"].evaluated_get(graph)["pulse"])
    near = min((h[1] - eye).length for h in (scene.ray_cast(graph, eye, axes @ Vector((i * 0.15, j * 0.085, -1))) for i in range(-3, 4) for j in range(-3, 4)) if h[0])
    check(near > 1.0, f"the camera is too close to a surface at frame {frame}")
    if frame in (721, 740, 750, 760, 770, 780, 788, LAST):
        unit = screen(body, graph)
        ends = [world_to_camera_view(scene, scene.camera, corners(n, graph)[0]) for n in inputs]
        others = {n: world_to_camera_view(scene, scene.camera, objects[f"MICRO_MOUNT_{n}"].matrix_world.translation) for n in ("FIT", "CONTINUITY")}
        regions = {n: screen([f"MICRO_{n}_PLATFORM"], graph) for n in others}
        print(f"FRAME {frame} distance {deep:.1f} blur {blur[-1]:.1f} px unit {unit[0]:.2f}-{unit[1]:.2f}/{unit[2]:.2f}-{unit[3]:.2f}",
              "regions", {n: [round(v, 2) for v in s] for n, s in regions.items()}, "activity", round(activity[-1], 2))
check(unit[0] > 0.5 and unit[1] < 0.95, "the unit is not on the right")
arrivals = []
for n in inputs:
    v = pulse[n]
    arrivals.append(FIRST + next(i for i, p in enumerate(v) if p >= 0))
    speeds = [b - a for a, b in zip(v, v[1:])]
    moving = speeds[751 - FIRST:]
    print(f"{n} length {objects[n]['path_length']:.2f}, first arrival {arrivals[-1]}, speed {min(moving):.2f}-{max(speeds):.2f} cm/frame, brightness {gain[n][755 - FIRST]:.2f}")
    check(min(speeds) > -1e-4 and min(moving) > 0.1 and max(speeds) < 0.9, f"{n} stalls, reverses or rushes")
    check(max(speeds) < spacing / 2, f"{n} moves too fast for the eye to follow its pulses")
check(len(set(arrivals)) >= 4, "the inputs arrive together at first")
for frame, wanted in ((757, False), (775, True), (785, True), (LAST, True)):
    phase = [(pulse[n][frame - FIRST] / spacing) % 1 for n in inputs]
    apart = max(min(abs(a - b), 1 - abs(a - b)) for a in phase for b in phase)
    print(f"RHYTHM at {frame}: inputs are up to {apart:.0%} of a beat apart")
    check((apart < 0.02) == wanted, f"the inputs have the wrong rhythm at frame {frame}")
order = {}
for n in ("CLARITY_STAGE_2", "CLARITY_LOGIC_CELLS", "CLARITY_STAGE_3"):
    values = sorted({round(d.value, 2) for d in objects[n].data.attributes["order"].data})
    order[n] = [FIRST + next(i for i, a in enumerate(activity) if a >= v) for v in (values[0], values[-1])]
end = max(d.value for d in objects["CLARITY_OUTPUT"].data.attributes["trace_s"].data)
lit = FIRST + next(i for i, a in enumerate(activity) if a >= end)
print("BLOCKS light up at", order, "output complete at", lit)
check(761 <= order["CLARITY_STAGE_2"][0] < order["CLARITY_STAGE_3"][0] < lit <= 781, "the blocks do not light in order inside 761-780")
check(all(b >= a - 1e-4 for a, b in zip(activity, activity[1:])) and activity[-1] > end and min(levels[-1]) > 0.99 and energy[-1] > 4.9, "Clarity does not stay active")
r = 12.26 - sent[-1]
spot = world_to_camera_view(scene, scene.camera, Vector((r * math.sqrt(0.5), -r * math.sqrt(0.5), 0.78 - 1500)))
check(sent[780 - FIRST] < 0 <= sent[782 - FIRST], "the outgoing pulse starts at the wrong time")
print(f"OUTGOING PULSE has {2 * 12.26 - sent[-1]:.1f} cm left to Fit at frame {LAST}, on screen at {spot.x:.2f},{spot.y:.2f}")
check(0 < spot.x < 1 and 0 < spot.y < 1 and spot.x < unit[0], "the outgoing pulse is not visible on its way to Fit")
for label, v, limit in (("activity", activity, 0.6), ("unit light", energy, 0.5), *((f"receiver {i + 1}", [x[i] for x in levels], 0.15) for i in range(5))):
    step = max(abs(b - a) for a, b in zip(v, v[1:]))
    check(step < limit, f"{label} changes suddenly ({step:.2f})")

# ---------- camera ----------

pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [math.degrees(a[1].rotation_difference(b[1]).angle) for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame from 715", [round(v, 1) for v in pace])
print("CAMERA degrees per frame from 715", [round(v, 2) for v in turns])
for label, v, limit in (("speed", pace, 1.8), ("rotation", turns, 0.2), ("blur", blur, 0.5)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
drivers()
from mp_checks import problems
if not problems and only != ["step"]:
    compare(previous, new, FIRST - 1)
finish()