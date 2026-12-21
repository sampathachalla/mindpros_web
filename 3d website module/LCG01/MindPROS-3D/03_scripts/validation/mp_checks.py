"""Shared calculation checks for scene steps after Step 02. Nothing is rendered and no file is changed."""
import bpy
from bpy_extras.object_utils import world_to_camera_view

problems = []
_vertices = {}


def check(ok, message):
    if not ok:
        problems.append(message)


def finish():
    print("PROBLEMS", problems[:12] or "none")
    if problems:
        raise SystemExit(1)


def graph_at(frame):
    bpy.context.scene.frame_set(frame)
    return bpy.context.evaluated_depsgraph_get()


def state(frames):
    """Evaluated position, light output, camera settings and custom values of every object on each frame."""
    result = {}
    for frame in frames:
        graph = graph_at(frame)
        for ob in bpy.data.objects:
            if ob.hide_render and ob.hide_viewport:  # Blender doesn't update the position of hidden objects
                result[frame, ob.name] = {"hidden": 1.0}
                continue
            item = ob.evaluated_get(graph)
            values = {f"matrix{i}": v for i, v in enumerate(v for row in item.matrix_world for v in row)}
            if ob.type == "LIGHT":
                values |= {"energy": item.data.energy, **{f"color{i}": v for i, v in enumerate(item.data.color)}}
            if ob.type == "CAMERA":
                values |= {"lens": item.data.lens, "fstop": item.data.dof.aperture_fstop}
            values |= {k: item[k] for k in ob.keys() if isinstance(item[k], float)}
            result[frame, ob.name] = values
    return result


def compare(previous, new, last, moved=()):
    """Frames 1 to last must match the previous checkpoint. Leaves the new file open and returns the old names."""
    bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
    before, names = state(range(1, last + 1)), {o.name for o in bpy.data.objects}
    bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
    after = state(range(1, last + 1))
    worst = 0.0
    for (frame, name), values in before.items():
        if name in moved:
            continue
        now = after.get((frame, name))
        if now is None or not values.keys() <= now.keys():
            problems.append(f"{name} is missing or changed at frame {frame}")
            continue
        difference = max(abs(v - now[k]) for k, v in values.items())
        worst = max(worst, difference)
        check(difference <= 1e-3, f"frame {frame}: {name} differs by {difference:.4f}")
    for (frame, name), values in after.items():
        if name not in names and "energy" in values:
            check(values["energy"] == 0, f"new light {name} is on at frame {frame}")
    print(f"FRAMES 1-{last}: {len(names) - len(moved)} earlier objects compared, largest difference {worst:.6f}")
    return names


def corners(name, graph):
    """Real vertices in world space. Bounding boxes of evaluated curves are padded, so they can't be used."""
    item = bpy.data.objects[name].evaluated_get(graph)
    if name not in _vertices:
        _vertices[name] = [v.co.copy() for v in item.to_mesh().vertices]
        item.to_mesh_clear()
    return [item.matrix_world @ c for c in _vertices[name]]


def screen(names, graph):
    """Left, right, bottom and top of the objects as shares of the frame."""
    scene = bpy.context.scene
    points = [world_to_camera_view(scene, scene.camera, p) for n in names for p in corners(n, graph)]
    return min(p.x for p in points), max(p.x for p in points), min(p.y for p in points), max(p.y for p in points)


def camera_motion(first, last, speed_jump, turn_jump):
    """Report and check camera smoothness, including the join with the previous step."""
    track = []
    for frame in range(first, last + 1):
        matrix = bpy.context.scene.camera.evaluated_get(graph_at(frame)).matrix_world
        track.append((matrix.translation.copy(), matrix.to_quaternion()))
    speeds = [(b[0] - a[0]).length for a, b in zip(track, track[1:])]
    turns = [a[1].rotation_difference(b[1]).angle * 57.2958 for a, b in zip(track, track[1:])]
    print(f"CAMERA cm/frame from {first}", [round(s, 2) for s in speeds])
    print(f"CAMERA degrees/frame from {first}", [round(t, 2) for t in turns])
    jumps = [max(abs(b - a) for a, b in zip(v, v[1:])) for v in (speeds, turns)]
    check(jumps[0] < speed_jump, f"camera speed jumps by {jumps[0]:.3f} cm/frame")
    check(jumps[1] < turn_jump, f"camera rotation jumps by {jumps[1]:.3f} degrees/frame")


def drivers():
    for owner in list(bpy.data.objects) + list(bpy.data.lights):
        for curve in (owner.animation_data.drivers if owner.animation_data else []):
            check(curve.driver.is_valid, f"broken driver on {owner.name}")
