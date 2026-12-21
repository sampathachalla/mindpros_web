"""Check Scene 01 Step 02 by calculation and compare frames 1-30 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s01_step02.py -- <new .blend> <previous .blend>
"""
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "asset_generation"))
from mindpros_logo import BOUNDS, SHAPES, flatten, outlines

new, previous = sys.argv[sys.argv.index("--") + 1:]
problems = []


def check(ok, message):
    if not ok:
        problems.append(message)


def state(frames):
    """Evaluated position, light output and custom values of every object on each frame."""
    result = {}
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        for ob in bpy.data.objects:
            item = ob.evaluated_get(graph)
            values = [v for row in item.matrix_world for v in row]
            if ob.type == "LIGHT":
                values += [item.data.energy, *item.data.color]
            if ob.type == "CAMERA":
                values += [item.data.lens, item.data.dof.aperture_fstop]
            values += [item[k] for k in sorted(ob.keys()) if isinstance(item[k], float)]
            result[frame, ob.name] = values
    return result


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = state(range(1, 31))
old_names = {o.name for o in bpy.data.objects}
bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
after = state(range(1, 31))
worst = 0.0
for key, values in before.items():
    now = after.get(key)
    if now is None or len(now) != len(values):
        problems.append(f"{key[1]} is missing or changed at frame {key[0]}")
        continue
    difference = max(abs(a - b) for a, b in zip(values, now))
    worst = max(worst, difference)
    if difference > 1e-3:
        problems.append(f"frame {key[0]}: {key[1]} differs by {difference:.4f}")
print(f"FRAMES 1-30: {len(old_names)} earlier objects compared, largest difference {worst:.6f}")
for (frame, name), values in after.items():
    if name not in old_names and bpy.data.objects[name].type == "LIGHT":
        check(values[16] == 0, f"new light {name} is on at frame {frame}")

scene, objects = bpy.context.scene, bpy.data.objects
camera = objects["CAM_MAIN"]


local = {}


def corners(name, graph):
    """Real vertices in world space. Bounding boxes of evaluated curves are padded, so they can't be used."""
    item = objects[name].evaluated_get(graph)
    if name not in local:
        local[name] = [v.co.copy() for v in item.to_mesh().vertices]
        item.to_mesh_clear()
    return [item.matrix_world @ c for c in local[name]]


# Fit and structure
scene.frame_set(60)
graph = bpy.context.evaluated_depsgraph_get()
parts = [o for o in bpy.data.collections["CENTRAL_PROCESSOR"].objects if o.type in {"MESH", "CURVE"}]
points = [p for o in parts for p in corners(o.name, graph)]
low, high = [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]
print("PROCESSOR cm", [round(b - a, 3) for a, b in zip(low, high)], "bottom", round(low[2], 3), "top", round(high[2], 3))
check(high[0] < 2.41 and high[1] < 2.53, "processor does not fit inside the socket walls")
check(low[2] > 0.272, "processor touches the parts inside the socket")
check(all(abs(o.matrix_world.translation.x) < 1e-5 and abs(o.matrix_world.translation.y) < 1e-5 for o in parts), "a part origin is off the axis")


def area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2


scale = 2.3 / (BOUNDS[2] - BOUNDS[0])
logo = sum(area(flatten(o)) * (-1 if i else 1) for _, p in SHAPES.values() for i, o in enumerate(outlines(p))) * scale ** 2
surface = objects["PROC_SPREADER_SURFACE"].evaluated_get(graph)
mesh = surface.to_mesh()
top = max(v.co.z for v in mesh.vertices)
flat = sum(p.area for p in mesh.polygons if all(abs(mesh.vertices[i].co.z - top) < 1e-5 for i in p.vertices))
surface.to_mesh_clear()
expected = 3.03 ** 2 - (4 - 3.14159) * 0.27 ** 2 - logo
print(f"ENGRAVING surface {flat:.3f} cm2, expected {expected:.3f}, logo area {logo:.3f}")
check(abs(flat - expected) < 0.12, "the logo is not cut correctly into the surface")

# Motion and framing
solid = [i.matrix_world.translation.copy() for i in graph.object_instances if i.is_instance]
track, views = [], []
for frame in range(25, 61):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    eye = camera.evaluated_get(graph).matrix_world
    position = eye.translation.copy()
    track.append(position)
    views.append(eye.to_quaternion())
    nearest = min((p - position).length for p in solid)
    check(nearest > 0.8, f"frame {frame}: camera is {nearest:.2f} cm from a component")
    if frame < 30:
        continue
    body = [world_to_camera_view(scene, camera, p) for p in corners("PROC_SUBSTRATE", graph)]
    mark = [world_to_camera_view(scene, camera, p) for n in SHAPES for p in corners(f"LOGO_{n}", graph)]
    box = [min(p.x for p in body), max(p.x for p in body), min(p.y for p in body), max(p.y for p in body)]
    spot = objects["LIGHT_PULSE"].evaluated_get(graph)
    check(spot.matrix_world.translation.y < -3.85, f"frame {frame}: pulse light left its path")
    if frame >= 50:
        check(box[0] > 0.40 and box[1] < 1.0 and box[2] > 0 and box[3] < 1, f"frame {frame}: processor spans {[round(v, 2) for v in box]}")
    if frame == 60:
        check(box[0] >= 0.42, f"frame 60: processor starts at {box[0]:.2f} of the width")
    if frame in (30, 31, 35, 40, 45, 50, 55, 60):
        light = objects["LIGHT_SWEEP"].evaluated_get(graph)
        source, height = light.matrix_world.translation, 0.95
        share = (position.z - height) / (position.z + source.z - 2 * height)
        mirrored = position.x + (source.x - position.x) * share, position.y + (source.y - position.y) * share
        root = objects["CTRL_PROCESSOR"]
        print(f"FRAME {frame} camera {tuple(round(v, 2) for v in position)} processor x {box[0]:.2f}-{box[1]:.2f} y {box[2]:.2f}-{box[3]:.2f} "
              f"logo x {min(p.x for p in mark):.2f}-{max(p.x for p in mark):.2f} | pulse light {spot.data.energy:.2f} "
              f"contacts {root['contact_head']:.2f} channel {root['perimeter_head']:.2f} logo {root['logo_strength']:.2f} "
              f"sweep {light.data.energy:.0f} W at ({mirrored[0]:.2f}, {mirrored[1]:.2f}) master {objects['CTRL_LIGHTING']['master_intensity']:.2f}")
speeds = [(b - a).length for a, b in zip(track, track[1:])]
turns = [a.rotation_difference(b).angle * 57.2958 for a, b in zip(views, views[1:])]
print("CAMERA cm/frame from 25", [round(s, 3) for s in speeds])
print("CAMERA degrees/frame from 25", [round(t, 2) for t in turns])
check(max(abs(b - a) for a, b in zip(speeds, speeds[1:])) < 0.04, "camera speed jumps")
check(max(abs(b - a) for a, b in zip(turns, turns[1:])) < 0.25, "camera rotation jumps")
for owner in list(objects) + list(bpy.data.lights):
    for curve in (owner.animation_data.drivers if owner.animation_data else []):
        check(curve.driver.is_valid, f"broken driver on {owner.name}")
print("PROBLEMS", problems[:12] or "none")
if problems:
    raise SystemExit(1)
