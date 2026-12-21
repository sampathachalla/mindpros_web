"""Check that Scene 02 signals are large and slow enough to see, and that nothing else changed. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_signals.py -- <new .blend> <previous .blend> <approved Scene 01>
"""
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, drivers, finish, graph_at

new, previous, approved = sys.argv[sys.argv.index("--") + 1:]
NEEDS = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION"]
SKILLS = ["TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY", "DATA_CENTER_OPERATIONS"]
ALL = NEEDS + SKILLS


def view():
    result = {}
    for frame in range(361, 541):
        camera = bpy.context.scene.camera.evaluated_get(graph_at(frame))
        result[frame] = [v for row in camera.matrix_world for v in row] + [camera.data.dof.aperture_fstop]
    return result


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
names, camera_before = {o.name for o in bpy.data.objects}, view()
compare(approved, new, 360)
objects, scene = bpy.data.objects, bpy.context.scene
check({o.name for o in objects} - names == {f"SIGNAL_{n}" for n in ALL} and not names - {o.name for o in objects}, "unexpected objects")
check(max(abs(a - b) for f, row in view().items() for a, b in zip(row, camera_before[f])) < 1e-4, "the camera changed")
for frame in range(1, 361):
    graph = graph_at(frame)
    check(all(objects[f"SIGNAL_{n}"].evaluated_get(graph)["signal_glow"] == 0 for n in ALL), f"the new glow shows at frame {frame}")

rows = {}
for n in ALL:
    mesh = objects[f"SIGNAL_{n}"].data
    distance = [a.value for a in mesh.attributes["trace_s"].data]
    rows[n] = [(distance[i], [mesh.vertices[i + k].co.copy() for k in (0, 2, 4)]) for i in range(0, len(distance), 5)]


def at(name, s):
    """Edges and middle of the ribbon at a distance along it."""
    for (a, p), (b, q) in zip(rows[name], rows[name][1:]):
        if a <= s <= b:
            return [x.lerp(y, (s - a) / (b - a)) for x, y in zip(p, q)]


def pixels(point):
    p = world_to_camera_view(scene, scene.camera, point)
    return p.x * 1920, p.y * 1080


def apart(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


seen, last, busy, quiet = [], {}, {}, []
for frame in range(361, 541):
    graph, lit = graph_at(frame), 0
    for n in ALL:
        o = objects[f"SIGNAL_{n}"].evaluated_get(graph)
        head, way, end = o["pulse_head"], o["pulse_direction"], rows[n][-1][0]
        path = objects[f"PATHWAY_{n}"].evaluated_get(graph)
        check(abs(head - path["pulse_head"]) < 1e-4 and way == path["pulse_direction"], f"{n} glow and pathway disagree at {frame}")
        if n in last and (way != last[n][1] or (head - last[n][0]) * way < -0.01):
            old, old_way = last[n]
            check((old - end if old_way > 0 else -old) >= 2.39 or not 0 <= old <= end and last[n, "dark"], f"{n} is cut off at frame {frame}")
            seen.append({"name": n, "start": frame, "way": way, "frames": 0, "width": [], "step": []})
        front, back = head, head - way * 2.4
        visible = max(0.0, min(end, max(front, back)) - max(0.0, min(front, back)))
        last[n, "dark"] = visible == 0
        last[n] = (head, way)
        lit += visible > 0.3
        if 0 <= head <= end:
            edges = [pixels(objects[f"SIGNAL_{n}"].matrix_world @ p) for p in at(n, head)]
            record = next((r for r in reversed(seen) if r["name"] == n), None)
            if record:
                record["frames"] += 1
                record["width"].append(apart(edges[0], edges[2]))
                record["step"].append(edges[1])
    busy[frame] = lit
    if lit == 0:
        quiet.append(frame)
for r in seen:
    span = sum(apart(a, b) for a, b in zip(r["step"], r["step"][1:]))
    print(f"{r['start']} {r['name']:<24}{'to processor' if r['way'] < 0 else 'from processor':<16}{r['frames']:>3} frames on the path, {min(r['width']):.0f} px wide, travels {span:.0f} px")
    if r["start"] < 520:
        check(r["frames"] >= 9, f"{r['name']} at {r['start']} is on its path for only {r['frames']} frames")
    check(min(r["width"]) >= 7, f"{r['name']} at {r['start']} is only {min(r['width']):.0f} px wide")
print("MOST AT ONCE", max(busy.values()), "| AFTER FRAME 526", max(v for f, v in busy.items() if f > 526), "| FRAMES WITHOUT A SIGNAL", quiet)
check(max(busy.values()) <= 6 and len(quiet) <= 4, "too many signals at once, or too many empty frames")
drivers()
finish()
