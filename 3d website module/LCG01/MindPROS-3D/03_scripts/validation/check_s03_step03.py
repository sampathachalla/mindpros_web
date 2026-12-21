"""Check Scene 03 Step 03 and compare frames 1-660 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step03.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "animation")]
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen
from s03_dive_path import ORIGIN, SCALE, SURFACE, SWAP

new, previous = sys.argv[sys.argv.index("--") + 1:]
FIRST, LAST = 661, 720
REGIONS = ("CLARITY", "FIT", "CONTINUITY")


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
graph_at(FIRST - 1)
before = contents()
names = compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
solid = [o for o in objects if o.name not in names and o.type in ("MESH", "CURVE")]
sources = {"MICRO_BLOCK_LOGIC", "MICRO_BLOCK_GOLD", "MICRO_WIRE_PROFILE"}
for frame in (1, 300, 600, FIRST - 1):
    graph_at(frame)
    check(all(o.hide_render and o.hide_viewport for o in solid), f"new objects are visible at frame {frame}")
check(all(contents()[n] == before[n] for n in names), "earlier objects or visibility changed at frame 660")
graph_at(SWAP + 1)
check({o.name for o in solid if o.hide_render} == sources, "microscopic objects are still hidden after the scale change")


def view(graph):
    matrix = scene.camera.evaluated_get(graph).matrix_world
    return matrix.translation.copy(), matrix.to_3x3().normalized()


def frame_rays(graph, n=24, m=14):
    """What the camera sees across the whole frame: object name and the spot on it in the object's own coordinates."""
    eye, axes = view(graph)
    result = []
    for i in range(n + 1):
        for j in range(m + 1):
            ray = axes @ Vector(((2 * i / n - 1) * 0.45, (2 * j / m - 1) * 0.45 * 9 / 16, -1))
            hit, spot, _, _, ob, matrix = scene.ray_cast(graph, eye, ray.normalized())
            result.append((ob.name if hit else None, matrix.inverted() @ spot if hit else None, (spot - eye).length if hit else None))
    return result


# ---------- the scale change ----------

print("FRAME FILL around the scale change (share of the frame covered by the copper pad)")
for frame in range(SWAP - 4, SWAP + 7):
    hits = frame_rays(graph_at(frame))
    pad = "PROC_PATHWAY_PAD" if frame <= SWAP else "MICRO_PATHWAY_PAD"
    share = sum(h[0] == pad for h in hits) / len(hits)
    print(f"   {frame} {share:.0%}", "" if share == 1 else sorted({h[0] or "background" for h in hits} - {pad})[:6])
    if frame in (SWAP, SWAP + 1):
        check(share == 1, f"the pad does not fill the frame at {frame}: {share:.0%}")
check(objects["PROC_PATHWAY_PAD"].data == objects["MICRO_PATHWAY_PAD"].data, "the two pads do not share one mesh")


def in_die_space(point, frame):
    return (point - Vector(SURFACE)) if frame <= SWAP else (point - Vector(ORIGIN)) / SCALE


def light_at_pad(graph, large):
    """Brightness of each large light on the pad, without shadows."""
    spot = Vector((-0.438, -0.438, 0.009))
    spot = spot * SCALE + Vector(ORIGIN) if large else spot + Vector(SURFACE)
    result = {}
    for o in objects:
        if o.type != "LIGHT" or o.data.type != "AREA" or o.name.startswith("LIGHT_MICRO_") != large:
            continue
        item = o.evaluated_get(graph)
        way = item.matrix_world.translation - spot
        facing = max(0, way.normalized().dot(item.matrix_world.to_3x3().normalized().col[2]))
        result[o.name.replace("LIGHT_MICRO_", "LIGHT_")] = (item.data.energy / math.pi * facing * max(0, way.normalized().z) / way.length_squared, way.normalized(), item.data.size / way.length)
    return result


graph = graph_at(SWAP)
real = light_at_pad(graph, False)
shadowed = [n for n, (e, way, _) in real.items() if e > 0.001 and scene.ray_cast(graph, Vector(SURFACE) + Vector((-0.438, -0.438, 0.02)), way, distance=30)[0]]
large = light_at_pad(graph_at(SWAP + 1), True)
total, after = sum(v[0] for v in real.values()), sum(v[0] for v in large.values())
print(f"LIGHT ON THE PAD {total:.4f} before, {after:.4f} after; lights behind another part before: {shadowed}")
check(abs(after / total - 1) < 0.01, "the light on the pad changes at the scale change")
for n, (e, way, size) in real.items():
    if e > 0.001:
        check(n in large and abs(large[n][0] - e) < 0.01 * e and way.angle(large[n][1]) < 0.005 and abs(size - large[n][2]) < 1e-3, f"{n} does not match after the scale change")
leak = sum(v[0] for v in light_at_pad(graph_at(SWAP), True).values())
check(leak == 0, "the microscopic lights are on before the scale change")

# ---------- every frame ----------

track, blur, light, clear = [], [], {}, []
for frame in range(655, LAST + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    eye, axes = view(graph)
    track.append((frame, in_die_space(eye, frame), camera.matrix_world.to_quaternion(), axes))
    check(camera.data.lens == 40, f"the lens zooms at frame {frame}")
    # Distance to the nearest surface in the view, against the near clipping distance.
    near = min((h[2] for h in frame_rays(graph, 8, 5) if h[2]), default=99)
    clear.append((near / camera.data.clip_start, frame))
    dof = camera.data.dof
    focus = objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation
    deep = (focus - eye).dot(-axes.col[2]) * 10
    amount = 1600 / dof.aperture_fstop / (deep - 40) * 0.3 / 36 * 1920 if dof.use_dof else 0.0
    check(not dof.use_dof or deep > 42, f"the focus is nearer than the lens allows at frame {frame}")
    blur.append(amount)
    if frame > SWAP:
        for o in objects:
            if o.name.startswith("LIGHT_MICRO_") and o.type == "LIGHT":
                light.setdefault(o.name, []).append(o.evaluated_get(graph).data.energy)
    if frame in (661, 665, 670, 675, 680, 684, 695, 700, 705, 710, 715, 720):
        seen = {h[0] for h in frame_rays(graph)} - {None}
        line = f"FRAME {frame} distance {deep / 10:.2f} cm, blur {amount:.1f} px, sees {len(seen)} objects"
        if frame > SWAP:
            for n in REGIONS:
                s = screen([f"MICRO_{n}_PLATFORM"], graph)
                c = world_to_camera_view(scene, scene.camera, objects[f"MICRO_MOUNT_{n}"].matrix_world.translation)
                line += f"\n   {n} {s[0]:.2f}-{s[1]:.2f}/{s[2]:.2f}-{s[3]:.2f} center {c.x:.2f},{c.y:.2f}"
        print(line)
centers = {n: world_to_camera_view(scene, scene.camera, objects[f"MICRO_MOUNT_{n}"].matrix_world.translation) for n in REGIONS}
check(all(0.05 < c.x < 0.95 and 0.05 < c.y < 0.95 for c in centers.values()), "a region center is outside the final frame")
check(centers["FIT"].x < 0.4 and centers["CLARITY"].x > 0.6 and centers["CONTINUITY"].z > max(centers["FIT"].z, centers["CLARITY"].z), "the regions are in the wrong places")
check(centers["CLARITY"].z < centers["CONTINUITY"].z, "Clarity is not in front")
top = screen(["MICRO_FOUNDATION"], graph)[3]
print(f"ARCHITECTURE reaches {top:.2f} up the frame at {LAST}")
check(top < 0.76, "there is not enough space above for the text")
worst = min(clear)
print(f"NEAREST surface is {worst[0]:.1f} times the clipping distance, at frame {worst[1]}")
check(worst[0] > 1.3, "geometry is clipped by the camera")

steps, turns, zooms = [], [], []
for a, b in zip(track, track[1:]):
    height = lambda p: max(p.z, 0.01)
    steps.append(100 * (b[1] - a[1]).length / height(a[1]))
    turns.append(math.degrees(a[2].rotation_difference(b[2]).angle))
print("CAMERA travel, % of its height per frame from 655", [round(v) for v in steps])
print("CAMERA degrees per frame from 655", [round(v, 2) for v in turns])
i = SWAP - 655
print(f"SCALE CHANGE travel {steps[i - 1]:.1f}% then {steps[i]:.1f}% then {steps[i + 1]:.1f}%, turn {turns[i - 1]:.2f} then {turns[i]:.2f} then {turns[i + 1]:.2f}")
moves = [(b[1] - a[1]).normalized() for a, b in zip(track, track[1:])]
print("SCALE CHANGE direction turns by", [round(math.degrees(moves[k].angle(moves[k + 1])), 1) for k in range(i - 3, i + 4)], "degrees per frame")
for label, v, limit in (("travel", steps, 7), ("rotation", turns, 0.25)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
print("BLUR px from 655", [round(v, 1) for v in blur])
check(max(abs(b - a) for a, b in zip(blur, blur[1:])) < 4, "the depth of field changes suddenly")
for n, v in light.items():
    step = max(abs(b - a) for a, b in zip(v, v[1:])) / max(v)
    check(step < 0.08, f"{n} changes by {step:.0%} in one frame")
print("LIGHTS fastest change after the scale change", round(max(max(abs(b - a) for a, b in zip(v, v[1:])) / max(v) for v in light.values()), 3))

# ---------- complexity and fit ----------

instances, triangles = 0, 0
for item in graph.object_instances:
    ob = item.object
    if ob.type in ("MESH", "CURVE") and (item.is_instance or ob.name.startswith("MICRO_") or ob.name.startswith("CIRCUIT_")):
        instances += item.is_instance
        if ob.type == "MESH":
            triangles += sum(len(p.vertices) - 2 for p in ob.data.polygons)
print("INSTANCES", instances, "TRIANGLES about", triangles)
check(2000 < instances < 60000, f"unexpected number of instanced blocks: {instances}")
for o in objects:
    if o.name.startswith("CIRCUIT_"):
        z = [p.z - ORIGIN[2] for p in corners(o.name, graph)]
        wide = max(abs(p.x) for p in corners(o.name, graph))
        print("CIRCUIT", o.name, len(o.data.splines), "lines, height", round(min(z), 3), round(max(z), 3), "reach", round(wide, 1))
        check(abs(min(z)) < 2e-3 and abs(max(z) - 0.05) < 2e-3, f"{o.name} does not lie flat on the silicon")
drivers()
finish()