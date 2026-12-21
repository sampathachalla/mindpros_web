"""Check Scene 02 Step 04 and compare frames 1-490 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_step04.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
ALL = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION", "TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY",
       "DATA_CENTER_OPERATIONS"]
FIRST, LAST = 491, 540


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
check(contents() == before, "objects or visibility changed")
check((scene.frame_start, scene.frame_end) == (1, LAST), "the timeline changed")


def assembly(graph):
    """Every processor and logo part in world space. The motherboard never moves, so these must not either."""
    return {o.name: [round(v, 5) for row in o.evaluated_get(graph).matrix_world for v in row]
            for o in objects if o.name.startswith(("PROC_", "LOGO_", "CTRL_PROCESSOR"))}


reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}


def signal(name, graph):
    p = objects[f"PATHWAY_{name}"].evaluated_get(graph)
    behind = [(p["pulse_head"] - s) * p["pulse_direction"] for s in (min(reach[name]), max(reach[name]))]
    return (0.0 if max(behind) <= 0 else 3 * p["pulse_gain"] * math.exp(-1.6 * max(min(behind), 0))), p["pulse_head"], p["pulse_direction"]


together = assembly(graph_at(360))
last, counts = {n: signal(n, graph_at(FIRST - 1)) for n in ALL}, {}
for frame in range(FIRST, LAST + 1):
    graph = graph_at(frame)
    check(assembly(graph) == together, f"the processor is not assembled at frame {frame}")
    lit = []
    for n in ALL:
        control, now = objects[f"CTRL_MODULE_{n}"].evaluated_get(graph), signal(n, graph)
        check(control["activation"] > 0.99, f"{n} went dark at frame {frame}")
        if abs(now[1] - last[n][1]) > 2.5 or now[2] != last[n][2]:
            check(last[n][0] < 0.15, f"{n} pulse changes while lit at frame {frame}")
        elif abs(now[1] - last[n][1]) > 1e-4:
            check((now[1] - last[n][1]) * now[2] > 0, f"{n} pulse travels tail first at frame {frame}")
        if now[0] > 0.1:
            lit.append(n)
        last[n] = now
    counts[frame] = len(lit)
    chips = screen([f"{n}_SUBSTRATE" for n in ALL], graph)
    board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
    check(board[1] <= 0.585 and chips[0] >= 0 and chips[2] >= 0 and chips[3] <= 1, f"framing at {frame}: chips {chips[0]:.3f}, board to {board[1]:.3f}")
    if frame in (491, 500, 510, 520, 530, LAST):
        camera = scene.camera.evaluated_get(graph).matrix_world
        down = math.degrees(math.asin(camera.to_3x3().col[2].z))
        print(f"FRAME {frame} down {down:.0f} board {board[0]:.2f}-{board[1]:.2f}/{board[2]:.2f}-{board[3]:.2f} chips {chips[0]:.2f}-{chips[1]:.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f}/{cpu[2]:.2f}-{cpu[3]:.2f} pulses {len(lit)}")
print("PULSES", list(counts.values()))
check(min(counts.values()) >= 1 and max(counts.values()) <= 4, "too few or too many signals")
check(max(v for f, v in counts.items() if f >= 525) <= 2, "signals do not calm down near the end")
check(board[0] >= 0 and board[2] >= 0 and board[3] <= 1, f"the board is not complete at frame {LAST}: {board}")
check(down >= 77, f"the view is only {down:.0f} degrees at frame {LAST}")

# Nothing may stand between the camera and the processor
eye, spot = camera.translation, objects["CTRL_PROCESSOR"].evaluated_get(graph).matrix_world.translation
hit = scene.ray_cast(graph, eye, (spot - eye).normalized())
print("FIRST THING TOWARD THE PROCESSOR:", hit[4].name if hit[0] else None)
check(hit[0] and hit[4].name.startswith(("PROC_", "LOGO_")), "something blocks the way to the processor")
for n in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{n}_ICON")], graph)
    print(f"ICON {n} at frame {LAST}: {(box[1] - box[0]) * 1920:.0f} x {(box[3] - box[2]) * 1080:.0f} px")
camera_motion(485, LAST, 0.12, 0.15)
drivers()
finish()
