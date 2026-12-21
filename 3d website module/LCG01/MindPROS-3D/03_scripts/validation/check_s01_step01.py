"""Check Scene 01 Step 01 by calculation. Nothing is rendered and the file is not changed.

blender -b --factory-startup <scene.blend> --python-exit-code 1 --python check_s01_step01.py
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

scene = bpy.context.scene
objects = bpy.data.objects
problems = []


def check(ok, message):
    if not ok:
        problems.append(message)


def evaluated(name, graph):
    return objects[name].evaluated_get(graph)


# Geometry and instances
scene.frame_set(1)
graph = bpy.context.evaluated_depsgraph_get()
counts, triangles, cache, solid_points = {}, 0, {}, []
for item in graph.object_instances:
    ob = item.object
    if ob.type not in {"MESH", "CURVE"} or (not item.is_instance and ob.original.hide_render):
        continue
    key = (ob.original.name, item.is_instance)
    if key not in cache:
        mesh = ob.to_mesh()
        mesh.calc_loop_triangles()
        cache[key] = len(mesh.loop_triangles)
        ob.to_mesh_clear()
    triangles += cache[key]
    if item.is_instance:
        parent = item.parent.original.name
        counts[parent] = counts.get(parent, 0) + 1
        solid_points.append(item.matrix_world.translation.copy())
print("INSTANCES", counts)
print("TRIANGLES", triangles, "including instances")
for ob in objects:
    for mod in ob.modifiers:
        if mod.type == "NODES":
            check(counts.get(ob.name, 0) == len(ob.data.vertices), f"{ob.name}: {counts.get(ob.name, 0)} instances for {len(ob.data.vertices)} points")
check(sum(o.name.startswith("CTRL_MODULE_") for o in objects) == 8, "expected eight module controllers")
check(not any(o.type == "FONT" for o in objects), "text object found")
for ob in objects:
    if ob.type == "MESH" and not ob.hide_render and not ob.modifiers:
        low = min(p.normal.z for p in ob.data.polygons)
        check(low > -0.01, f"{ob.name} has faces pointing down")
size = [max(v[i] for v in objects["PCB_L01_MASK"].bound_box) - min(v[i] for v in objects["PCB_L01_MASK"].bound_box) for i in range(3)]
print("BOARD cm", [round(v, 3) for v in size])

# Motion
hero = objects["TRACE_HERO"].data
start = Vector((0, hero.vertices[0].co.y, 0))
track, views, heads = [], [], []
for frame in range(1, 31):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    camera, light = evaluated("CAM_MAIN", graph), evaluated("LIGHT_PULSE", graph)
    trace, control = evaluated("TRACE_HERO", graph), evaluated("CTRL_LIGHTING", graph)
    position, spot = camera.matrix_world.translation.copy(), light.matrix_world.translation.copy()
    head, strength = trace["pulse_head"], trace["pulse_strength"]
    travelled = spot.y - start.y
    check(abs(travelled - head) < 0.02, f"frame {frame}: light at {travelled:.3f}, pulse at {head:.3f}")
    view = world_to_camera_view(scene, objects["CAM_MAIN"], spot)
    nearest = min((p - position).length for p in solid_points)
    check(nearest > 0.5, f"frame {frame}: camera is {nearest:.2f} cm from a component")
    if frame >= 11:
        check(0.5 < view.x < 0.9 and 0.1 < view.y < 0.9, f"frame {frame}: pulse at {view.x:.2f}, {view.y:.2f} of the frame")
    track.append(position)
    views.append(camera.matrix_world.to_quaternion())
    heads.append(head)
    if frame in (1, 10, 11, 15, 20, 25, 30):
        print(f"FRAME {frame:>2} camera {tuple(round(v, 2) for v in position)} pulse {head:.2f} strength {strength:.2f} "
              f"screen ({view.x:.2f}, {view.y:.2f}) lights {control['master_intensity']:.2f} "
              f"pulse light {light.data.energy:.2f} W nearest part {nearest:.2f}")
speeds = [(b - a).length for a, b in zip(track, track[1:])]
changes = [abs(b - a) for a, b in zip(speeds, speeds[1:])]
turns = [a.rotation_difference(b).angle * 57.2958 for a, b in zip(views, views[1:])]
print("CAMERA cm/frame", [round(s, 3) for s in speeds])
print("CAMERA degrees/frame", [round(t, 3) for t in turns])
check(max(changes) < 0.04, f"camera speed jumps by {max(changes):.3f} cm/frame")
check(max(abs(b - a) for a, b in zip(turns, turns[1:])) < 0.25, "camera rotation jumps")
check(speeds[-1] > 0.05, "camera stops at frame 30")
check(all(b >= a for a, b in zip(heads, heads[1:])), "pulse moves backward")
for owner in list(objects) + list(bpy.data.lights):
    for curve in (owner.animation_data.drivers if owner.animation_data else []):
        check(curve.driver.is_valid, f"broken driver on {owner.name}")

print("PROBLEMS", problems or "none")
if problems:
    raise SystemExit(1)
