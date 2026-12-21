"""Check Scene 03 Step 06, then compare frames 1-870 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step06.py -- <new .blend> <previous .blend>

Add "step" or "earlier" to run only the step checks or only the comparison, for example side by side.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, problems, screen

new, previous, *only = sys.argv[sys.argv.index("--") + 1:]
FIRST, LAST = 871, 945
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
check(all(contents()[n] == v for n, v in before.items()), "earlier objects or visibility changed at frame 870")

# ---------- the unit, its loop and the return path ----------

parts = [o.name for o in solid if o.name.startswith("CONTINUITY_")]
mount = objects["MICRO_MOUNT_CONTINUITY"].matrix_world.translation.copy()
graph = graph_at(FIRST)
top = max(p.z for n in parts for p in corners(n, graph)) - mount.z
print(f"UNIT top is {top:.3f} cm from the platform surface at frame {FIRST}")
check(top < 0, "the unit pops out of the silicon on its first frame")
graph = graph_at(LAST)
reach = max(max(abs(p.x - mount.x), abs(p.y - mount.y)) for n in parts for p in corners(n, graph))
low = min(p.z for n in parts for p in corners(n, graph)) - mount.z
print(f"UNIT reaches {reach:.2f} cm from its center, underside {low:.4f}")
check(reach < 1.5 and abs(low) < 1e-3, "the unit does not sit in the open area")


def mesh_of(name):
    item = objects[name].evaluated_get(graph)
    mesh = item.to_mesh()
    trace = mesh.attributes.get("trace_s")
    result = ([item.matrix_world @ v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons],
              [d.value for d in trace.data] if trace else None, [m and m.name for m in mesh.materials])
    item.to_mesh_clear()
    return result


def tree(name):
    points, faces, *_ = mesh_of(name)
    return BVHTree.FromPolygons(points, faces)


for name, width, height in (("CONTINUITY_LOOP", 0.10, 0.29), ("SIGNAL_CONTINUITY_TO_CLARITY", 0.20, 0.86)):
    points, faces, trace, mats = mesh_of(name)
    length = objects[name]["path_length"]
    base = mount.z if name == "CONTINUITY_LOOP" else -1500
    tall = (min(p.z for p in points) - base, max(p.z for p in points) - base)
    first = [p for p, s in zip(points, trace or []) if s < 1e-4] if trace else []
    wide = max(((a - b).xy.length for a in first for b in first), default=0)
    print(f"{name} {objects[name].type} {len(points)} points, {wide:.3f} wide, {tall[0]:.3f} to {tall[1]:.3f} high, trace_s {min(trace):.2f} to {max(trace):.2f} of {length:.2f}, {mats}")
    check(objects[name].type == "CURVE" and trace is not None and abs(max(trace) - length) < 1e-3, f"{name} has no usable distance along the path")
    check(abs(wide - width) < 0.01 and abs(tall[0]) < 1e-3 and abs(tall[1] - height) < 1e-3, f"{name} has the wrong cross-section")
    check("MAT_UNIT_SIGNAL" in mats, f"{name} has lost its material")
loop = objects["CONTINUITY_LOOP"]
pulses = loop["path_length"] / loop["spacing"]
ends = [p.co.xyz for p in (loop.data.splines[0].points[0], loop.data.splines[0].points[-1])]
print(f"LOOP holds {pulses:.4f} pulses, ends {(ends[0] - ends[1]).length:.6f} apart")
check(abs(pulses - round(pulses)) < 1e-4 and (ends[0] - ends[1]).length < 1e-6, "the loop has a visible seam")
back = tree("SIGNAL_CONTINUITY_TO_CLARITY")
others = [o.name for o in objects if o.name.startswith(("CIRCUIT_", "SIGNAL_", "CLARITY_INPUT_")) and o.name != "SIGNAL_CONTINUITY_TO_CLARITY"]
crossed = [n for n in others if tree(n).overlap(back)]
check(not crossed, f"the return path crosses {crossed}")
gaps = {}
for a, b in (("SIGNAL_FIT_TO_CONTINUITY", "CONTINUITY_INPUT"), ("CONTINUITY_INPUT", "CONTINUITY_LOOP"), ("CONTINUITY_LOOP", "CONTINUITY_OUTPUT"),
             ("CONTINUITY_OUTPUT", "SIGNAL_CONTINUITY_TO_CLARITY"), ("SIGNAL_CONTINUITY_TO_CLARITY", "CLARITY_LOGIC_CELLS"),
             ("CLARITY_OUTPUT", "SIGNAL_CLARITY_TO_FIT"), ("SIGNAL_CLARITY_TO_FIT", "FIT_INPUT"), ("FIT_OUTPUT", "SIGNAL_FIT_TO_CONTINUITY")):
    ta, pb = tree(a), mesh_of(b)[0]
    gaps[f"{a} > {b}"] = round(min(ta.find_nearest(p)[3] for p in pb), 3)
print("JOINS, cm apart", gaps)
check(max(gaps.values()) < 0.15, "the circle between the units is broken")

# ---------- every frame ----------

ROUTES = ("SIGNAL_CLARITY_TO_FIT", "SIGNAL_FIT_TO_CONTINUITY", "SIGNAL_CONTINUITY_TO_CLARITY")
UNITS = ("CLARITY", "FIT", "CONTINUITY")


def sample(frame):
    """Everything that moves or glows in this step, on one frame."""
    graph = graph_at(frame)
    result = {}
    for n in (*ROUTES, "CONTINUITY_LOOP", *(f"CLARITY_INPUT_{i}" for i in range(1, 6))):
        item = objects[n].evaluated_get(graph)
        result |= {(n, k): item[k] for k in ("pulse", "spacing", "drawn", "gain")}
    for n in ("UNIT_CLARITY_DECODER", "FIT_ROUTING", "FIT_PATHWAY_A", "FIT_PATHWAY_B", "FIT_PATHWAY_C", "FIT_COLLECTOR", "UNIT_CONTINUITY_CONTROLLER"):
        result[n, "activity"] = objects[n].evaluated_get(graph)["activity"]
    for n in UNITS:
        result[n, "light"] = objects[f"LIGHT_UNIT_{n}"].evaluated_get(graph).data.energy
    camera = scene.camera.evaluated_get(graph)
    result |= {("camera", i): v for i, v in enumerate(v for row in camera.matrix_world for v in row)}
    result["camera", "fstop"] = camera.data.dof.aperture_fstop
    return result, graph, camera


straight, track, blur, together, follow = {}, [], [], [], []
for frame in range(865, LAST + 1):
    values, graph, camera = sample(frame)
    straight[frame] = values
    eye = camera.matrix_world.translation.copy()
    axes = camera.matrix_world.to_3x3().normalized()
    deep = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - eye).dot(-axes.col[2])
    track.append((eye, camera.matrix_world.to_quaternion(), deep))
    blur.append(1600 / camera.data.dof.aperture_fstop / (deep * 10 - 40) * 0.3 / 36 * 1920)
    check(camera.data.lens == 40 and camera.data.dof.use_dof, f"the lens or focus switches at frame {frame}")
    if frame < FIRST:
        continue
    near = min((h[1] - eye).length for h in (scene.ray_cast(graph, eye, axes @ Vector((i * 0.15, j * 0.085, -1))) for i in range(-3, 4) for j in range(-3, 4)) if h[0])
    check(near > 1.0, f"the camera is too close to a surface at frame {frame}")
    spots = {n: world_to_camera_view(scene, scene.camera, objects[f"MICRO_MOUNT_{n}"].matrix_world.translation) for n in UNITS}
    if all(0.03 < s.x < 0.97 and 0.03 < s.y < 0.97 for s in spots.values()):
        together.append(frame)
    along = values["SIGNAL_FIT_TO_CONTINUITY", "pulse"] - 18.2
    if 0.3 < along < objects["SIGNAL_FIT_TO_CONTINUITY"]["path_length"]:
        for a, b in zip(way := ((-8.66, 11), (-8.1, 11), (-6.75, 12.35), (6.75, 12.35), (8.1, 11), (8.66, 11)), way[1:]):
            if along <= math.dist(a, b):
                break
            along -= math.dist(a, b)
        s = world_to_camera_view(scene, scene.camera, Vector((*(p + (q - p) * along / math.dist(a, b) for p, q in zip(a, b)), 0.5 - 1500)))
        follow.append((frame, round(s.x, 2), round(s.y, 2)))
    if frame in (871, 885, 890, 900, 910, 920, 930, 938, LAST):
        unit = screen(["CONTINUITY_BORDER"], graph)
        print(f"FRAME {frame} distance {deep:.1f} blur {blur[-1]:.1f} Continuity unit {unit[0]:.2f}-{unit[1]:.2f}/{unit[2]:.2f}-{unit[3]:.2f}",
              {n: (round(s.x, 2), round(s.y, 2)) for n, s in spots.items()})
        if frame >= 890:
            check(unit[0] > 0.5, f"Continuity is not on the right at frame {frame}")
left = min(screen([f"MICRO_{n}_PLATFORM"], graph)[0] for n in UNITS)
print(f"ALL THREE units in view from {together[0] if together else None} to {together[-1] if together else None}; regions start {left:.2f} across at {LAST}")
check(together and together[0] <= 934 and together == list(range(together[0], LAST + 1)), "all three units are not in view for the last section")
check(left > 0.25, "there is not enough space on the left for the text")
print("FOLLOWED PULSE", follow[::4], "arrives after", follow[-1][0])
check(all(0.05 < x < 0.95 and 0.05 < y < 0.95 for _, x, y in follow), "the camera loses the signal from Fit")

# Straight-line motion, in step, with every unit active.
series = lambda n, k: [straight[f][n, k] for f in range(FIRST, LAST + 1)]
for n in ROUTES:
    v = series(n, "pulse")
    v = v[911 - FIRST:] if n == ROUTES[2] else v
    steps = {round(b - a, 3) for a, b in zip(v, v[1:])}
    check(steps == {1.14}, f"{n} does not keep one speed: {steps}")
    check(straight[LAST][n, "spacing"] == straight[920][n, "spacing"] and abs(straight[LAST][n, "spacing"] - 18.2) < 1e-4, f"{n} is out of step")
v = series("CONTINUITY_LOOP", "pulse")[891 - FIRST:]
steps = {round(b - a, 3) for a, b in zip(v, v[1:])}
beat = objects["CONTINUITY_LOOP"]["spacing"] / (v[1] - v[0])
print("LOOP speed", steps, "cm per frame, one pulse every", round(beat, 3), "frames; between the units every", round(18.2 / 1.14, 3))
check(len(steps) == 1 and abs(beat * 2 - 18.2 / 1.14) < 1e-2, "the loop is out of step with the other signals")
early = straight[890]["CONTINUITY_LOOP", "pulse"]
check(early < 0, "the loop runs before frame 891")
full = 891 + objects["CONTINUITY_LOOP"]["path_length"] / steps.copy().pop()
print("LOOP is filled with pulses from frame", round(full, 1))
check(full <= 931, "the loop is not full before the final section")
for n, k, least in (("UNIT_CLARITY_DECODER", "activity", 7.9), ("FIT_ROUTING", "activity", 5), ("FIT_PATHWAY_B", "activity", 5), ("FIT_COLLECTOR", "activity", 3), ("CLARITY", "light", 4.9), ("FIT", "light", 3.9)):
    check(min(series(n, k)) >= least, f"{n} does not stay active")
check(max(series("FIT_PATHWAY_A", "activity") + series("FIT_PATHWAY_C", "activity")) < 0, "an unselected pathway became active")
activity = series("UNIT_CONTINUITY_CONTROLLER", "activity")
when = {}
for n in ("CONTINUITY_NODE_1", "CONTINUITY_NODE_2", "CONTINUITY_NODE_3", "CONTINUITY_NODE_4", "CONTINUITY_CONTROLLER", "CONTINUITY_OUTPUT"):
    data = objects[n].data.attributes
    value = max(d.value for d in (data.get("order") or data["trace_s"]).data)
    when[n] = FIRST + next(i for i, a in enumerate(activity) if a >= value)
print("CONTROLLER lights up at", list(when.values()))
check(list(when.values()) == sorted(when.values()) and 891 <= when["CONTINUITY_NODE_1"] and when["CONTINUITY_OUTPUT"] <= 911 and activity[-1] > 6 and straight[LAST]["CONTINUITY", "light"] > 3.9, "the controller does not wake in order or stay active")

# Scrub backward, then jump around at random. Every frame must come out the same as in normal playback.
order = list(range(LAST, 864, -1)) + random.Random(6).sample(range(865, LAST + 1), 60)
worst = max(abs(v - straight[f][k]) for f in order for k, v in sample(f)[0].items())
print(f"SCRUBBING {len(order)} frames backward and at random: largest difference {worst:.8f}")
check(worst < 1e-5, "a frame depends on what was played before it")
history = [o.name for o in solid for m in o.modifiers if m.type == "NODES" and any(n.bl_idname in ("GeometryNodeSimulationInput", "GeometryNodeBake") for n in m.node_group.nodes)]
check(not history, f"these depend on playback history: {history}")

# ---------- camera ----------

pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [math.degrees(a[1].rotation_difference(b[1]).angle) for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame from 865", [round(v, 1) for v in pace])
print("CAMERA degrees per frame from 865", [round(v, 2) for v in turns])
for label, v, limit in (("speed", pace, 1.8), ("rotation", turns, 0.2), ("blur", blur, 0.5)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
drivers()
if not problems and only != ["step"]:
    compare(previous, new, FIRST - 1)
finish()