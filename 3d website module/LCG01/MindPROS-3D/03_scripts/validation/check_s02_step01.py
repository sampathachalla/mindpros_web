"""Check Scene 02 Step 01 and compare frames 1-360 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_step01.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_checks import camera_motion, check, compare, drivers, finish, graph_at, screen
from blend_ops import node_tree_data, simple_props

new, previous = sys.argv[sys.argv.index("--") + 1:]
ALL = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION", "TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY",
       "DATA_CENTER_OPERATIONS"]
FIRST, LAST = 361, 395


def contents():
    things = {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}
    looks = {m.name: (simple_props(m), node_tree_data(m.node_tree)) for m in bpy.data.materials}
    return things, looks


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
check(contents() == before, "objects, visibility or materials changed")
check((scene.frame_start, scene.frame_end) == (1, 540), "the timeline changed")

reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}


def steady_values(graph):
    """Everything that must not change after Scene 01: light output, activation and processor signals."""
    result = {}
    for o in objects:
        item = o.evaluated_get(graph)
        if o.type == "LIGHT":
            result[o.name] = item.data.energy
        for key in ("signal", "channel_head", "activation", "contact_head", "perimeter_head", "logo_strength", "master_intensity"):
            if key in o.keys():
                result[o.name, key] = item[key]
    result["fstop"] = scene.camera.evaluated_get(graph).data.dof.aperture_fstop
    return result


def glow(name, graph):
    """Brightest pulse light on a pathway, as in its material."""
    path = objects[f"PATHWAY_{name}"].evaluated_get(graph)
    behind = [(path["pulse_head"] - s) * path["pulse_direction"] for s in (min(reach[name]), max(reach[name]))]
    return 0.0 if max(behind) <= 0 else 3 * math.exp(-1.6 * max(min(behind), 0)), path["pulse_head"]


start, last_glow = steady_values(graph_at(FIRST - 1)), {n: glow(n, graph_at(FIRST - 1)) for n in ALL}
for frame in range(FIRST, LAST + 1):
    graph = graph_at(frame)
    now = steady_values(graph)
    moved = [k for k in start if abs(now[k] - start[k]) > 1e-3]
    check(not moved, f"frame {frame}: changed from Scene 01: {moved[:4]}")
    lit = 0
    for n in ALL:
        level, head = glow(n, graph)
        if abs(head - last_glow[n][1]) > 2.5:
            check(last_glow[n][0] < 0.1, f"{n} pulse jumps while lit at frame {frame}")
        lit += level > 0.1
        last_glow[n] = level, head
    check(1 <= lit <= 4, f"{lit} pathways pulse at frame {frame}")
    chips = screen([f"{n}_SUBSTRATE" for n in ALL], graph)
    check(chips[0] >= 0 and chips[1] <= 1 and chips[2] >= 0 and chips[3] <= 1, f"a chip leaves the frame at {frame}")
    if frame in (361, 362, 368, 375, 382, 388, 390, LAST):
        board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
        print(f"FRAME {frame} board {board[0]:.2f}-{board[1]:.2f}/{board[2]:.2f}-{board[3]:.2f} chips {chips[0]:.2f}-{chips[1]:.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f} pulses {lit}")
check(board[1] <= 0.58 and board[0] >= 0, f"board spans {board[0]:.2f}-{board[1]:.2f} at frame {LAST}")
for n in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{n}_ICON")], graph)
    print(f"ICON {n} at frame {LAST}: {(box[1] - box[0]) * 1920:.0f} x {(box[3] - box[2]) * 1080:.0f} px")

camera_motion(355, LAST, 0.12, 0.15)
drivers()
finish()
