"""Check Scene 01 Step 04 and compare frames 1-100 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s01_step04.py -- <new .blend> <previous .blend>
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
OLD = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION"]
NEW = {"TALENT": 111, "PRODUCT_ENGINEERING": 122, "AI_PROGRAM_DELIVERY": 133, "DATA_CENTER_OPERATIONS": 145}
STARTS = {"TALENT": 101, "PRODUCT_ENGINEERING": 112, "AI_PROGRAM_DELIVERY": 123, "DATA_CENTER_OPERATIONS": 134}
ALL = OLD + list(NEW)


def footprints():
    return sorted(tuple(round(v, 4) for v in bpy.data.objects[f"MODULE_OUTLINE_{n}"].location) for n in ALL)


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
spots = footprints()
compare(previous, new, 100, [f"{kind}_{n}" for n in NEW for kind in ("CTRL_MODULE", "MODULE_OUTLINE")])
objects = bpy.data.objects
check(spots == footprints(), "a module footprint moved")

# Structure: eight modules, one shared package, two finishes
graph = graph_at(145)
bodies = [o for o in objects if o.name.endswith("_BODY") and o.name != "PROC_SPREADER_BODY"]
check(len(bodies) == 8 and {o.name for o in bodies} == {f"{n}_BODY" for n in ALL}, f"expected eight modules, found {len(bodies)}")
for part in ("SUBSTRATE", "CONTACTS", "BODY", "RIM", "CHANNEL", "TOP", "RECESS"):
    check(len({objects[f"{n}_{part}"].data for n in ALL}) == 1, f"{part} differs between modules")
for part in ("BODY", "RIM", "TOP"):
    for names, finish_name in ((OLD, "MAT_MODULE_CERAMIC"), (NEW, "MAT_MODULE_TITANIUM")):
        check({objects[f"{n}_{part}"].material_slots[0].material.name for n in names} == {finish_name}, f"wrong finish on {part}")
scattered = {o.name for o in objects if any(m.type == "NODES" for m in o.modifiers)}
others = [(i.parent.original.name, i.matrix_world.translation.copy()) for i in graph.object_instances
          if i.is_instance and i.parent.original.name in scattered]
check(len(others) > 2000, f"only {len(others)} scattered components found")
for name in NEW:
    center = objects[f"CTRL_MODULE_{name}"].matrix_world.translation
    icon = [p for o in objects if o.name.startswith(f"{name}_ICON") for p in corners(o.name, graph)]
    reach = max(max(abs(p.x - center.x), abs(p.y - center.y)) for p in icon)
    edge = max(abs(p.x - center.x) for p in corners(f"{name}_RECESS", graph))
    check(reach < edge - 0.08, f"{name} icon reaches {reach:.2f} cm, too close to the recess edge at {edge:.2f}")
    check(max(p.z for p in icon) < 0.38, f"{name} icon stands above the module surface")
    hits = {n for n, p in others if n != "MODULE_PADS" and abs(p.x - center.x) < 1.6 and abs(p.y - center.y) < 1.6}
    check(not hits, f"{name} overlaps {hits}")
    path = corners(f"PATHWAY_{name}", graph)
    check(min((p - center).to_2d().length for p in path) < 1.6, f"{name} pathway does not reach the module")
    check(min(abs(p.x) for p in path) < 3.3, f"{name} pathway does not reach the processor")

# Reveal order, framing and modules that must stay on
for frame in (100, 103, 105, 108, 111, 114, 116, 122, 127, 133, 139, 145):
    graph = graph_at(frame)
    left = min(screen([f"{n}_SUBSTRATE"], graph)[0] for n in OLD)
    if frame > 100:
        check(left >= 0.42, f"frame {frame}: requirement modules start at {left:.2f}")
    for n in OLD:
        check(objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)["activation"] > 0.99, f"{n} went dark at frame {frame}")
    line = []
    for name, end in NEW.items():
        on = objects[f"CTRL_MODULE_{name}"].evaluated_get(graph)["activation"]
        x0, x1, y0, y1 = screen([f"{name}_SUBSTRATE"], graph)
        line.append(f"{name[:6]} {x0:.2f}-{x1:.2f}/{y0:.2f}-{y1:.2f} on {on:.2f}")
        if frame >= end:
            check(on > 0.99, f"{name} is not active at frame {frame}")
            # The Talent module's outer edge is still entering the frame at 111 and is fully inside from 114.
            check((frame < 114 and name == "TALENT" and x1 < 1.06 or x1 <= 0.995) and y0 >= 0.01 and y1 <= 0.99, f"frame {frame}: {name} spans {x0:.2f}-{x1:.2f}, {y0:.2f}-{y1:.2f}")
        if frame < STARTS[name]:
            check(on == 0, f"{name} starts before frame {STARTS[name]}")
    cpu = screen(["PROC_SUBSTRATE"], graph)
    print(f"FRAME {frame} left from {left:.2f} |", " | ".join(line), f"| CPU {cpu[0]:.2f}-{cpu[1]:.2f}/{cpu[2]:.2f}-{cpu[3]:.2f}")
graph = graph_at(145)
for name in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{name}_ICON")], graph)
    width, height = (box[1] - box[0]) * 1920, (box[3] - box[2]) * 1080
    print(f"ICON {name} at frame 145: {width:.0f} x {height:.0f} pixels at 1920 x 1080")
    check(width > 50 and height > 28, f"{name} icon is too small to read")
camera_motion(95, 145, 0.08, 0.25)
drivers()
finish()
