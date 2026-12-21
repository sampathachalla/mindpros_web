"""Check Scene 02 Step 02 and compare frames 1-395 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_step02.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
NEEDS = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION"]
SKILLS = ["TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY", "DATA_CENTER_OPERATIONS"]
ALL = NEEDS + SKILLS
FIRST, LAST = 396, 435


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
check(contents() == before, "objects or visibility changed")

# The new material factors must be exactly 1 before this step, so earlier frames look the same.
for frame in range(1, FIRST):
    graph = graph_at(frame)
    for n in ALL:
        check(objects[f"PATHWAY_{n}"].evaluated_get(graph)["pulse_gain"] == 1, f"{n} pulse strength differs at frame {frame}")
    for n in ("PROC_LIGHT_CHANNEL", "PROC_CONTACTS_PERIMETER"):
        check(objects[n].evaluated_get(graph)["response"] == 0, f"{n} responds at frame {frame}")

reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}


def signal(name, graph):
    """Brightness, head position, direction and strength of the pulse on a pathway, as in its material."""
    p = objects[f"PATHWAY_{name}"].evaluated_get(graph)
    behind = [(p["pulse_head"] - s) * p["pulse_direction"] for s in (min(reach[name]), max(reach[name]))]
    level = 0.0 if max(behind) <= 0 else 3 * p["pulse_gain"] * math.exp(-1.6 * max(min(behind), 0))
    return level, p["pulse_head"], p["pulse_direction"], p["pulse_gain"]


last = {n: signal(n, graph_at(FIRST - 1)) for n in ALL}
arrivals, response = {}, {}
for frame in range(FIRST, LAST + 1):
    graph = graph_at(frame)
    response[frame] = objects["CTRL_PROCESSOR"].evaluated_get(graph)["response"]
    arrows = {}
    for n in ALL:
        now = signal(n, graph)
        if abs(now[1] - last[n][1]) > 2.5 or now[2] != last[n][2]:
            check(last[n][0] < 0.15, f"{n} pulse changes while lit at frame {frame} ({last[n][0]:.2f})")
        elif abs(now[1] - last[n][1]) > 1e-4:
            check((now[1] - last[n][1]) * now[2] > 0, f"{n} pulse travels tail first at frame {frame}")
        if now[2] < 0 and now[1] <= 0 < last[n][1]:
            arrivals[n] = frame
        if now[0] > 0.15:
            arrows[n] = ("in" if now[2] < 0 else "out", now[3])
        last[n] = now
    strong = {n: a for n, a in arrows.items() if a[1] >= 1}
    if frame <= 411:
        check(all(a[0] == "in" for n, a in strong.items() if n in NEEDS), f"a requirement signal points the wrong way at {frame}")
    if 398 <= frame <= 421:
        check(not [n for n in arrows if n in SKILLS], f"a capability signal is early at frame {frame}")
    if frame >= 423:
        check(all(n in SKILLS and a[0] == "out" for n, a in strong.items()), f"unexpected strong signal at frame {frame}: {strong}")
    chips = screen([f"{n}_SUBSTRATE" for n in ALL], graph)
    board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
    check(board[1] <= 0.58 and chips[0] >= 0 and chips[2] >= 0 and chips[3] <= 1, f"framing at {frame}: chips {chips[0]:.3f}, board to {board[1]:.3f}")
    check(cpu[0] > 0.1 and cpu[1] < 0.5, f"processor leaves its place at frame {frame}")
    if frame in (396, 400, 405, 410, 416, 420, 424, 428, 432, LAST):
        energy = objects["LIGHT_SWEEP"].evaluated_get(graph).data.energy
        print(f"FRAME {frame} chips {chips[0]:.2f}-{chips[1]:.2f} board to {board[1]:.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f} response {response[frame]:.2f} sweep {energy:.0f}",
              " ".join(f"{n[:6]}:{a}{'' if g >= 1 else '(faint)'}" for n, (a, g) in arrows.items()))
print("ARRIVALS AT PROCESSOR", arrivals)
check(all(405 <= arrivals.get(n, 0) <= 412 for n in NEEDS), "requirement signals do not arrive together")
peak = max(response, key=response.get)
check(414 <= peak <= 422 and peak > max(arrivals[n] for n in NEEDS), f"processor response peaks at frame {peak}")
for n in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{n}_ICON")], graph)
    print(f"ICON {n} at frame {LAST}: {(box[1] - box[0]) * 1920:.0f} x {(box[3] - box[2]) * 1080:.0f} px")
camera_motion(390, LAST, 0.12, 0.15)
drivers()
finish()
