"""Check Scene 01 Step 03 and compare frames 1-60 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s01_step03.py -- <new .blend> <previous .blend>
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
NAMES = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION"]
moved = [f"{kind}_{n}" for n in NAMES for kind in ("CTRL_MODULE", "MODULE_OUTLINE")]
bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
spots = sorted(tuple(round(v, 4) for v in bpy.data.objects[f"MODULE_OUTLINE_{n}"].location) for n in NAMES)
compare(previous, new, 60, moved)
objects = bpy.data.objects
check(spots == sorted(tuple(round(v, 4) for v in objects[f"MODULE_OUTLINE_{n}"].location) for n in NAMES), "a module footprint moved")

# Package consistency, fit and overlap
graph = graph_at(100)
for part in ("SUBSTRATE", "CONTACTS", "BODY", "RIM", "CHANNEL", "TOP", "RECESS"):
    check(len({objects[f"{n}_{part}"].data for n in NAMES}) == 1, f"{part} differs between modules")
# Curves also appear as instances of themselves, so keep only components scattered by Geometry Nodes.
scattered = {o.name for o in objects if any(m.type == "NODES" for m in o.modifiers)}
others = [(i.parent.original.name, i.matrix_world.translation.copy()) for i in graph.object_instances
          if i.is_instance and i.parent.original.name in scattered]
check(len(others) > 2000, f"only {len(others)} scattered components found")
for name in NAMES:
    center = objects[f"CTRL_MODULE_{name}"].matrix_world.translation
    icon = [p for o in objects if o.name.startswith(f"{name}_ICON") for p in corners(o.name, graph)]
    reach = max(max(abs(p.x - center.x), abs(p.y - center.y)) for p in icon)
    edge = max(abs(p.x - center.x) for p in corners(f"{name}_RECESS", graph))
    check(reach < edge - 0.08, f"{name} icon reaches {reach:.2f} cm, too close to the recess edge at {edge:.2f}")
    check(max(p.z for p in icon) < 0.38, f"{name} icon stands above the module surface")
    body = corners(f"{name}_SUBSTRATE", graph)
    check(max(max(abs(p.x - center.x), abs(p.y - center.y)) for p in body) < 1.56, f"{name} is larger than its outline")
    hits = {n for n, p in others if n != "MODULE_PADS" and abs(p.x - center.x) < 1.6 and abs(p.y - center.y) < 1.6}
    check(not hits, f"{name} overlaps {hits}")
    path = corners(f"PATHWAY_{name}", graph)
    check(min((p - center).to_2d().length for p in path) < 1.6, f"{name} pathway does not reach the module")
    check(min(abs(p.x) for p in path) < 3.3, f"{name} pathway does not reach the processor")

# Reveal order and framing
for frame in (60, 65, 70, 75, 80, 85, 90, 95, 100):
    graph = graph_at(frame)
    line = []
    for i, name in enumerate(NAMES):
        control = objects[f"CTRL_MODULE_{name}"].evaluated_get(graph)
        x0, x1, y0, y1 = screen([f"{name}_SUBSTRATE"], graph)
        line.append(f"{name[:4]} {x0:.2f}-{x1:.2f}/{y0:.2f}-{y1:.2f} on {control['activation']:.2f}")
        end = 70 + 10 * i
        if frame >= end:
            check(control["activation"] > 0.99, f"{name} is not active at frame {frame}")
        if frame <= end - 10:
            check(control["activation"] == 0 and control["signal"] < 0, f"{name} starts before frame {end - 9}")
        if frame == end:
            check(x0 >= 0.39 and x1 <= 1 and y0 >= 0 and y1 <= 1, f"frame {frame}: {name} spans {x0:.2f}-{x1:.2f}, {y0:.2f}-{y1:.2f}")
        if frame == 100:
            check(x0 >= 0.42 and x1 <= 1 and y0 >= 0 and y1 <= 1, f"frame 100: {name} spans {x0:.2f}-{x1:.2f}, {y0:.2f}-{y1:.2f}")
    cpu = screen(["PROC_SUBSTRATE"], graph)
    print(f"FRAME {frame}", " | ".join(line), f"| CPU {cpu[0]:.2f}-{cpu[1]:.2f}/{cpu[2]:.2f}-{cpu[3]:.2f}")
for name in NAMES:
    box = screen([o.name for o in objects if o.name.startswith(f"{name}_ICON")], graph)
    width, height = (box[1] - box[0]) * 1920, (box[3] - box[2]) * 1080
    print(f"ICON {name} at frame 100: {width:.0f} x {height:.0f} pixels at 1920 x 1080")
    check(width > 90 and height > 55, f"{name} icon is too small to read")
camera_motion(55, 100, 0.08, 0.25)
drivers()
finish()
