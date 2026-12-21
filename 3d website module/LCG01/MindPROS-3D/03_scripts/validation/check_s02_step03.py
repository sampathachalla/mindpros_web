"""Check Scene 02 Step 03 and compare frames 1-435 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_step03.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
NEEDS = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION"]
SKILLS = ["TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY", "DATA_CENTER_OPERATIONS"]
ALL = NEEDS + SKILLS
FIRST, LAST = 436, 490


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
check(contents() == before, "objects or visibility changed")
for frame in range(1, FIRST):
    graph = graph_at(frame)
    check(all(objects[f"{n}_CHANNEL"].evaluated_get(graph)["selected"] == 0 for n in ALL), f"a chip is lifted at frame {frame}")

# Pathways must not touch each other
routes = {n: corners(f"PATHWAY_{n}", graph) for n in ALL}


def gap(a, b):
    """Smallest distance between two pathways, measured along their edges."""
    def along(points):
        rings = [sum((p.to_2d() for p in points[i:i + 4]), points[0].to_2d() * 0) / 4 for i in range(0, len(points), 4)]
        return [p.lerp(q, k / 20) for p, q in zip(rings, rings[1:]) for k in range(21)]
    return min((p - q).length for p in along(a) for q in along(b))


gaps = {(a, b): gap(routes[a], routes[b]) for i, a in enumerate(ALL) for b in ALL[i + 1:]}
closest = min(gaps, key=gaps.get)
print(f"CLOSEST PATHWAYS {closest}: {gaps[closest]:.2f} cm apart")
check(gaps[closest] > 0.12, f"pathways {closest} touch")

reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}


def signal(name, graph):
    p = objects[f"PATHWAY_{name}"].evaluated_get(graph)
    behind = [(p["pulse_head"] - s) * p["pulse_direction"] for s in (min(reach[name]), max(reach[name]))]
    level = 0.0 if max(behind) <= 0 else 3 * p["pulse_gain"] * math.exp(-1.6 * max(min(behind), 0))
    return level, p["pulse_head"], p["pulse_direction"], p["pulse_gain"]


last = {n: signal(n, graph_at(FIRST - 1)) for n in ALL}
steady, log, busiest = None, [], (0, 0)
for frame in range(FIRST - 1, LAST + 1):
    graph = graph_at(frame)
    levels = {n: (objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)["activation"], objects[f"LIGHT_MODULE_{n}"].evaluated_get(graph).data.energy) for n in ALL}
    steady = steady or levels
    check(levels == steady and len(set(levels.values())) == 1, f"chip lighting differs at frame {frame}")
    lit = []
    for n in ALL:
        now = signal(n, graph)
        if abs(now[1] - last[n][1]) > 2.5 or now[2] != last[n][2]:
            check(last[n][0] < 0.15, f"{n} pulse changes while lit at frame {frame} ({last[n][0]:.2f})")
            log.append((frame, n, "to processor" if now[2] < 0 else "from processor", "call" if now[3] >= 1 else "reply"))
        elif abs(now[1] - last[n][1]) > 1e-4:
            check((now[1] - last[n][1]) * now[2] > 0, f"{n} pulse travels tail first at frame {frame}")
        if now[0] > 0.15:
            lit.append(n)
        last[n] = now
    busiest = max(busiest, (len(lit), frame))
    check(1 <= len(lit) <= 6, f"{len(lit)} pathways pulse at frame {frame}")
    chips = screen([f"{n}_SUBSTRATE" for n in ALL], graph)
    board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
    check(board[1] <= 0.585 and chips[0] >= 0 and chips[2] >= 0 and chips[3] <= 1, f"framing at {frame}: chips {chips[0]:.3f}, board to {board[1]:.3f}")
    if frame in (435, 450, 465, 480, LAST):
        picks = [f"{n[:6]} {objects[f'CTRL_MODULE_{n}'].evaluated_get(graph)['selected']:.1f}" for n in ALL]
        print(f"FRAME {frame} chips {chips[0]:.2f}-{chips[1]:.2f}/{chips[2]:.2f}-{chips[3]:.2f} board to {board[1]:.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f} pulses {len(lit)} lifted", picks)
for entry in log:
    print("SIGNAL", *entry)
print(f"BUSIEST {busiest[0]} pulses at frame {busiest[1]}")
for n in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{n}_ICON")], graph)
    print(f"ICON {n} at frame {LAST}: {(box[1] - box[0]) * 1920:.0f} x {(box[3] - box[2]) * 1080:.0f} px")
camera_motion(430, LAST, 0.12, 0.15)
drivers()
finish()
