"""Check Scene 03 Step 05, then compare frames 1-795 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step05.py -- <new .blend> <previous .blend>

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
from mp_checks import check, compare, corners, drivers, finish, graph_at, problems, screen

new, previous, *only = sys.argv[sys.argv.index("--") + 1:]
FIRST, LAST = 796, 870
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
solid = [o for o in objects if o.name not in before and o.type in ("MESH", "CURVE")]
for frame in (1, 400, 720, FIRST - 1):
    graph_at(frame)
    check(all(o.hide_render and o.hide_viewport for o in solid), f"new objects are visible at frame {frame}")
check(all(contents()[n] == v for n, v in before.items()), "earlier objects or visibility changed at frame 795")

# ---------- the unit ----------

parts = [o.name for o in solid if o.name.startswith("FIT_")]
mount = objects["MICRO_MOUNT_FIT"].matrix_world.translation.copy()
graph = graph_at(FIRST)
top = max(p.z for n in parts for p in corners(n, graph)) - mount.z
print(f"UNIT top is {top:.3f} cm from the platform surface at frame {FIRST}")
check(top < 0, "the unit pops out of the silicon on its first frame")
graph = graph_at(LAST)
reach = max(max(abs(p.x - mount.x), abs(p.y - mount.y)) for n in parts for p in corners(n, graph))
low = min(p.z for n in parts for p in corners(n, graph)) - mount.z
print(f"UNIT reaches {reach:.2f} cm from its center, underside {low:.4f}")
check(reach < 1.5 and abs(low) < 1e-3, "the unit does not sit in the open area")


def tree(name):
    item = objects[name].evaluated_get(graph)
    mesh = item.to_mesh()
    result = BVHTree.FromPolygons([item.matrix_world @ v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])
    item.to_mesh_clear()
    return result


paths = {k: [tree(n) for n in parts if n.startswith(f"FIT_{k}_")] for k in "ABC"}
for a, b in ("AB", "BC", "AC"):
    check(not any(x.overlap(y) for x in paths[a] for y in paths[b]), f"pathways {a} and {b} touch")
out = tree("SIGNAL_FIT_TO_CONTINUITY")
crossed = [o.name for o in objects if (o.name.startswith("CIRCUIT_") or o.name == "SIGNAL_CLARITY_TO_FIT") and tree(o.name).overlap(out)]
check(not crossed, f"the route to Continuity crosses {crossed}")
for n in ("FIT", "CONTINUITY"):
    d = objects[f"MICRO_{n}_BLOCKS"].data
    check(max(v.co.z + s.vector[2] for v, s in zip(d.vertices, d.attributes["size"].data)) < 0.86, f"{n} blocks stick through the route")
gap = min((a - b).length for a in corners("SIGNAL_CLARITY_TO_FIT", graph) for b in corners("FIT_INPUT", graph))
leave = min((a - b).length for a in corners("SIGNAL_FIT_TO_CONTINUITY", graph) for b in corners("FIT_OUTPUT", graph))
print(f"JOINS: input {gap:.2f} cm from the Clarity route, output {leave:.2f} cm from the Continuity route")
check(gap < 0.15 and leave < 0.15, "the signal paths do not meet")

# ---------- every frame ----------

log, track, blur = {}, [], []


def note(key, value):
    log.setdefault(key, []).append(value)


follow = []
for frame in range(790, LAST + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    eye = camera.matrix_world.translation.copy()
    axes = camera.matrix_world.to_3x3().normalized()
    deep = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - eye).dot(-axes.col[2])
    track.append((eye, camera.matrix_world.to_quaternion(), deep))
    blur.append(1600 / camera.data.dof.aperture_fstop / (deep * 10 - 40) * 0.3 / 36 * 1920)
    check(camera.data.lens == 40 and camera.data.dof.use_dof, f"the lens or focus switches at frame {frame}")
    if frame < FIRST:
        continue
    value = lambda n, k: objects[n].evaluated_get(graph)[k]
    for n in ("ROUTING", "PATHWAY_A", "PATHWAY_B", "PATHWAY_C", "COLLECTOR"):
        for k in ("activity", "preview"):
            note((n, k), value(f"FIT_{n}", k))
    note("clarity", min([value("UNIT_CLARITY_DECODER", "activity") / 8] + [value(f"CLARITY_RECEIVER_{i}", "level") for i in range(1, 6)]))
    note("clarity light", objects["LIGHT_UNIT_CLARITY"].evaluated_get(graph).data.energy)
    note("fit light", objects["LIGHT_UNIT_FIT"].evaluated_get(graph).data.energy)
    note("to fit", value("SIGNAL_CLARITY_TO_FIT", "pulse"))
    note("to continuity", value("SIGNAL_FIT_TO_CONTINUITY", "pulse"))
    note("input", value("CLARITY_INPUT_1", "pulse"))
    along = value("SIGNAL_CLARITY_TO_FIT", "pulse") - value("SIGNAL_CLARITY_TO_FIT", "spacing")
    if 0.5 < along < 24.5:
        r = (12.26 - along) * math.sqrt(0.5)
        follow.append((frame, world_to_camera_view(scene, scene.camera, Vector((r, -r, 0.8 - 1500)))))
    near = min((h[1] - eye).length for h in (scene.ray_cast(graph, eye, axes @ Vector((i * 0.15, j * 0.085, -1))) for i in range(-3, 4) for j in range(-3, 4)) if h[0])
    check(near > 1.0, f"the camera is too close to a surface at frame {frame}")
    if frame in (796, 805, 815, 825, 835, 845, 855, LAST):
        unit = screen([n for n in parts if "BORDER" in n], graph)
        line = f"FRAME {frame} distance {deep:.1f} blur {blur[-1]:.1f} unit {unit[0]:.2f}-{unit[1]:.2f}/{unit[2]:.2f}-{unit[3]:.2f}"
        if frame >= 835:
            for k, group in (("A", ["FIT_A_SPECIALIST"]), ("B", ["FIT_B_TEAM"]), ("C", ["FIT_C_PLATFORM", "FIT_C_PROGRAM"])):
                s = screen(group, graph)
                visible = [p for n in group for p in corners(n, graph)]
                part = sum(not scene.ray_cast(graph, eye, (p - eye).normalized(), distance=(p - eye).length - 0.02)[0] for p in visible) / len(visible)
                line += f" | {k} {(s[1] - s[0]) * 1920:.0f}x{(s[3] - s[2]) * 1080:.0f} px, {part:.0%} seen"
                check(part > 0.35, f"pathway {k} is hidden at frame {frame}")
        print(line)
check(unit[0] > 0.05 and unit[1] < 0.52, "the unit is not on the left")
at = lambda key, frame: log[key][frame - FIRST]

# The signal from Clarity.
speeds = {round(b - a, 3) for a, b in zip(log["to fit"], log["to fit"][1:])}
print("SIGNAL speed from Clarity", speeds, "on the way to Continuity", {round(b - a, 3) for a, b in zip(log["to continuity"][62:], log["to continuity"][63:])})
check(speeds == {1.14}, "the signal from Clarity changes speed")
print("FOLLOWED PULSE", [(f, round(s.x, 2), round(s.y, 2)) for f, s in follow][::4], "arrives after", follow[-1][0])
check(all(0.05 < s.x < 0.95 and 0.05 < s.y < 0.95 for _, s in follow) and follow[0][0] <= 798, "the camera loses the signal")
check(min(log["clarity"]) > 0.99 and min(log["clarity light"]) > 4.9 and at("input", LAST) > at("input", FIRST) + 25, "Clarity does not stay active")

# The choice between three pathways.
lit = lambda n: FIRST + next(i for i, v in enumerate(log[n, "preview"]) if v > 0.3)
print("PREVIEW starts", {n[-1]: lit(n) for n in ("PATHWAY_A", "PATHWAY_B", "PATHWAY_C")}, "levels at 835", [round(at((f"PATHWAY_{k}", "preview"), 835), 2) for k in "ABC"])
check(816 <= lit("PATHWAY_A") < lit("PATHWAY_B") < lit("PATHWAY_C") <= 835, "the three pathways are not shown one after another")
check(all(0.2 < at((f"PATHWAY_{k}", "preview"), 835) < 0.5 for k in "ABC"), "the three pathways are not at the same low level")
check(all(max(log[f"PATHWAY_{k}", "activity"]) < 0 and 0.05 <= at((f"PATHWAY_{k}", "preview"), LAST) <= 0.15 for k in "AC"), "an unselected pathway is active or disappears")
team = sorted({round(d.value, 2) for d in objects["FIT_B_TEAM"].data.attributes["order"].data})
when = [FIRST + next(i for i, v in enumerate(log["PATHWAY_B", "activity"]) if v >= t) for t in team]
done = FIRST + next(i for i, v in enumerate(log["COLLECTOR", "activity"]) if v >= 1.35)
print("TEAM blocks light up at", when, "output complete at", done)
check(836 < when[0] < when[1] < when[2] < when[3] < done <= 856, "the team does not light up in order inside 836-855")
check(at(("PATHWAY_B", "activity"), LAST) > 4 and at(("ROUTING", "activity"), LAST) > 2 and at("fit light", LAST) > 3.9, "Fit does not stay active")

# The way out.
rest = objects["SIGNAL_FIT_TO_CONTINUITY"]["path_length"] - at("to continuity", LAST)
points = [p[:] for p in ((-8.66, 11), (-8.1, 11), (-6.75, 12.35), (6.75, 12.35), (8.1, 11), (8.66, 11))]
left = at("to continuity", LAST)
for a, b in zip(points, points[1:]):
    if left <= math.dist(a, b):
        spot = [p + (q - p) * left / math.dist(a, b) for p, q in zip(a, b)]
        break
    left -= math.dist(a, b)
spot = world_to_camera_view(scene, scene.camera, Vector((*spot, 0.5 - 1500)))
print(f"OUTGOING PULSE has {rest:.1f} cm left to Continuity at frame {LAST}, on screen at {spot.x:.2f},{spot.y:.2f}")
check(0 < spot.x < 1 and 0 < spot.y < 1 and 0 < rest < 8, "the outgoing pulse is not in view on its way to Continuity")
for key, v in log.items():
    limit = {"to fit": 2, "to continuity": 2, "input": 1}.get(key, 0.7 if "activity" in key else 0.5)
    step = max(abs(b - a) for a, b in zip(v, v[1:]))
    check(step < limit, f"{key} changes suddenly ({step:.2f})")

# ---------- camera ----------

pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [math.degrees(a[1].rotation_difference(b[1]).angle) for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame from 790", [round(v, 1) for v in pace])
print("CAMERA degrees per frame from 790", [round(v, 2) for v in turns])
for label, v, limit in (("speed", pace, 1.8), ("rotation", turns, 0.2), ("blur", blur, 0.5)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
drivers()
if not problems and only != ["step"]:
    compare(previous, new, FIRST - 1)
finish()