"""Check Scene 03 Step 01 and compare frames 1-540 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step01.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
ALL = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION", "TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY",
       "DATA_CENTER_OPERATIONS"]
FIRST, LAST = 541, 585


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
check(contents() == before, "objects or visibility changed")


def assembly(graph):
    return {o.name: [round(v, 5) for row in o.evaluated_get(graph).matrix_world for v in row]
            for o in objects if o.name.startswith(("PROC_", "LOGO_", "CTRL_PROCESSOR"))}


def steady(graph):
    """Light output and activation that this step must not change. The moving highlight is the one exception."""
    result = {o.name: o.evaluated_get(graph).data.energy for o in objects if o.type == "LIGHT" and o.name != "LIGHT_SWEEP"}
    for n in ALL:
        item = objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)
        result |= {(n, k): item[k] for k in ("activation", "signal", "channel_head")}
    return result


graph = graph_at(FIRST - 1)
closed, lights = assembly(graph), steady(graph)
logo = [o.name for o in objects if o.name.startswith("LOGO_")]
track, empty, sweep = [], [], {}
for frame in range(535, LAST + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    eye, turn = camera.matrix_world.translation.copy(), camera.matrix_world.to_quaternion()
    track.append((frame, eye, turn, eye.length))
    if frame < FIRST:
        continue
    check(assembly(graph) == closed, f"the processor is not closed at frame {frame}")
    now = steady(graph)
    moved = [k for k in lights if abs(now[k] - lights[k]) > 1e-3]
    check(not moved, f"light changes at frame {frame}: {moved[:3]}")
    check(camera.data.lens == 40, f"the lens zooms at frame {frame}")
    sweep[frame] = objects["LIGHT_SWEEP"].evaluated_get(graph).data.energy
    lit = 0
    for n in ALL:
        o = objects[f"SIGNAL_{n}"].evaluated_get(graph)
        end, head, way = objects[f"PATHWAY_{n}"]["path_length"], o["pulse_head"], o["pulse_direction"]
        lit += max(0.0, min(end, max(head, head - way * 2.4)) - max(0.0, min(head, head - way * 2.4))) > 0.3
    if not lit:
        empty.append(frame)
    cpu, words = screen(["PROC_SUBSTRATE", "PROC_SPREADER_SURFACE"], graph), screen(logo, graph)
    check(cpu[0] >= 0 and cpu[1] <= 1 and cpu[2] >= 0.02, f"the processor leaves the frame at {frame}")
    if frame in (541, 555, 570, LAST):
        ahead = -camera.matrix_world.to_3x3().col[2]
        sharp = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - eye).dot(ahead)
        depths = [(p - eye).dot(ahead) for name in logo for p in corners(name, graph)]
        lens, stop = camera.data.lens, camera.data.dof.aperture_fstop
        blur = max(lens / stop * lens / (sharp * 10 - lens) * abs(d - sharp) / d for d in depths) / camera.data.sensor_width * 1920
        down = math.degrees(math.asin(-ahead.z))
        chips = [n for n in ALL if (b := screen([f"{n}_SUBSTRATE"], graph))[1] > 0 and b[0] < 1 and b[3] > 0 and b[2] < 1]
        print(f"FRAME {frame} down {down:.0f} distance {eye.length:.1f} processor {cpu[0]:.2f}-{cpu[1]:.2f}/{cpu[2]:.2f}-{cpu[3]:.2f}"
              f" logo {(words[1] - words[0]) * 1920:.0f} px, edge blur {blur:.1f} px, f/{stop:.0f}, chips in frame {len(chips)} {chips if len(chips) < 5 else ''}")
        check(blur < 2.5, f"the logo is soft at frame {frame} ({blur:.1f} px)")
check(cpu[3] <= 0.77, f"the processor reaches {cpu[3]:.2f} up the frame, into the title")
check(down <= 56, "the enclosure thickness is not visible enough")
print("HIGHLIGHT peaks at frame", max(sweep, key=sweep.get), "strength", round(max(sweep.values())))
print("FRAMES WITHOUT A SIGNAL", empty)
check(len(empty) <= 3, "the board goes quiet")
pace = [100 * (b[1] - a[1]).length / a[3] for a, b in zip(track, track[1:])]
turns = [a[2].rotation_difference(b[2]).angle * 57.2958 for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame from 535", [round(v, 1) for v in pace])
print("CAMERA degrees per frame from 535", [round(v, 2) for v in turns])
for label, values, limit in (("speed", pace, 0.6), ("rotation", turns, 0.2)):
    jump = max(abs(b - a) for a, b in zip(values, values[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
drivers()
finish()
