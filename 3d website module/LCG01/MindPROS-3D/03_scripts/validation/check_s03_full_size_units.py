"""Check the full-size functional chips, then that frames 1-686 match the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_full_size_units.py -- <new .blend> <previous .blend> step|earlier
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen

new, previous, mode = sys.argv[sys.argv.index("--") + 1:]
UNITS = ("CLARITY", "FIT", "CONTINUITY")
if mode == "earlier":
    bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
    mounts = [bpy.data.objects[f"MICRO_MOUNT_{n}"] for n in UNITS]
    inside = {o.name for mount in mounts for o in (mount, *mount.children_recursive)}
    compare(previous, new, 686, inside)  # the units themselves are hidden until frame 721
    for frame in (1, 400, 686, 720):
        graph_at(frame)
        check(all(bpy.data.objects[n].hide_render for n in inside if bpy.data.objects[n].type in ("MESH", "CURVE")), f"a unit is visible at frame {frame}")
    finish()
    sys.exit()

bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
objects, scene = bpy.data.objects, bpy.context.scene
for name, frame in (("CLARITY", 721), ("FIT", 796), ("CONTINUITY", 871)):
    graph = graph_at(frame)
    body = [o.name for o in objects[f"UNIT_{name}_BODY"].children_recursive if o.type in ("MESH", "CURVE")]
    top = max(p.z for n in body for p in corners(n, graph)) + 1500 - 0.58
    check(top < 0, f"{name} pops out of the silicon by {top:.3f}")
graph = graph_at(990)


def mesh_of(name):
    item = objects[name].evaluated_get(graph)
    mesh = item.to_mesh()
    result = [item.matrix_world @ v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons], [d.value for d in mesh.attributes["trace_s"].data] if "trace_s" in mesh.attributes else []
    item.to_mesh_clear()
    return result


def tree(name):
    return BVHTree.FromPolygons(*mesh_of(name)[:2])


for name in UNITS:
    deck, mount = mesh_of(f"{name}_DECK")[0], objects[f"MICRO_MOUNT_{name}"].matrix_world.translation
    half = max(abs(p.x - mount.x) for p in deck)
    blocks = objects[f"MICRO_{name}_BLOCKS"].data
    top = max(v.co.z + s.vector[2] for v, s in zip(blocks.vertices, blocks.attributes["size"].data)) - 1500
    edge = max(max(abs(p.x), abs(p.y)) for p in deck)
    inner = min(min(abs(p.x), abs(p.y)) for p in deck)
    print(f"{name} is {2 * half:.2f} cm wide, {inner:.2f} to {edge:.2f} from the middle of the 18 cm half-width die; region blocks end {max(p.z for p in deck) - top:.2f} below its surface")
    check(17.5 < edge < 18 and inner > 5.1 and top < max(p.z for p in deck), f"{name} does not fill its corner")
    check(len(objects[f"{name}_SURFACE_BLOCKS"].data.vertices) > 50, f"{name} has a bare surface")
gaps = {}
for a, b in (("SIGNAL_FIT_TO_CONTINUITY", "CONTINUITY_INPUT"), ("CONTINUITY_OUTPUT", "SIGNAL_CONTINUITY_TO_CLARITY"), ("SIGNAL_CONTINUITY_TO_CLARITY", "CLARITY_LOGIC_CELLS"),
             ("CLARITY_OUTPUT", "SIGNAL_CLARITY_TO_FIT"), ("SIGNAL_CLARITY_TO_FIT", "FIT_INPUT"), ("FIT_OUTPUT", "SIGNAL_FIT_TO_CONTINUITY"),
             *((f"CLARITY_INPUT_{i}", f"CLARITY_RECEIVER_{i}") for i in range(1, 6))):
    ta = tree(a)
    gaps[f"{a} > {b}"] = round(min(ta.find_nearest(p)[3] for p in mesh_of(b)[0]), 3)
print("JOINS, cm apart", gaps)
check(max(gaps.values()) < 0.15, "a signal path no longer reaches its unit")
rails = ["SIGNAL_CLARITY_TO_FIT", "SIGNAL_FIT_TO_CONTINUITY", "SIGNAL_CONTINUITY_TO_CLARITY", *(f"CLARITY_INPUT_{i}" for i in range(1, 6))]
circuits = [o.name for o in objects if o.name.startswith("CIRCUIT_")]
trees = {n: tree(n) for n in rails + circuits}
for i, a in enumerate(rails):
    crossed = [b for b in rails[i + 1:] + circuits if trees[a].overlap(trees[b])]
    check(not crossed, f"{a} crosses {crossed}")
    trace, length = mesh_of(a)[2], objects[a]["path_length"]
    check(abs(max(trace) - min(trace) - length) < 1e-3, f"{a} lost its timing: {min(trace):.2f} to {max(trace):.2f} of {length:.2f}")

TEXT = {(760, 795): ("CLARITY", "left edge", 0.42), (824, 868): ("FIT", "right edge", 0.55), (894, 910): ("CONTINUITY", "left edge", 0.36)}
for (first, last), (name, side, limit) in TEXT.items():
    worst = []
    for frame in range(first, last + 1, 4):
        box = screen([f"{name}_BORDER"], graph_at(frame))
        worst.append(box[0] if side == "left edge" else box[1])
        if frame == first or frame + 4 > last:
            print(f"FRAME {frame} {name} {box[0]:.2f}-{box[1]:.2f} across, {box[2]:.2f}-{box[3]:.2f} up")
    edge = min(worst) if side == "left edge" else max(worst)
    check(edge > limit if side == "left edge" else edge < limit, f"{name}'s {side} reaches {edge:.2f}, into the text")
track, blur = [], []
for frame in range(715, 991):
    graph = graph_at(frame)
    if frame > 720:
        near = min((h[1] - scene.camera.evaluated_get(graph).matrix_world.translation).length for h in
                   (scene.ray_cast(graph, scene.camera.evaluated_get(graph).matrix_world.translation, scene.camera.evaluated_get(graph).matrix_world.to_3x3() @ Vector((i * 0.15, j * 0.085, -1))) for i in range(-3, 4) for j in range(-3, 4)) if h[0])
        check(near > 3, f"the camera is too close to a surface at frame {frame}")
    camera = scene.camera.evaluated_get(graph)
    eye, axis = camera.matrix_world.translation.copy(), camera.matrix_world.to_3x3().normalized().col[2]
    deep = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - eye).dot(-axis)
    track.append((eye, camera.matrix_world.to_quaternion(), deep))
    blur.append(1600 / camera.data.dof.aperture_fstop / (deep * 10 - 40) * 0.3 / 36 * 1920)
pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [math.degrees(a[1].rotation_difference(b[1]).angle) for a, b in zip(track, track[1:])]
for label, v, limit in (("speed", pace, 1.8), ("rotation", turns, 0.25), ("blur", blur, 0.6)):
    jump, where = max((abs(b - a), 716 + i) for i, (a, b) in enumerate(zip(v, v[1:])))
    print(f"CAMERA {label} up to {max(v):.2f}, largest change {jump:.3f} at {where}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f} at {where}")
drivers()
finish()