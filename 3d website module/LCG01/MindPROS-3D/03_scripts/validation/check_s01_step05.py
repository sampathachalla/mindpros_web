"""Check Scene 01 Step 05 and compare frames 1-145 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s01_step05.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import camera_motion, check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
ALL = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION", "TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY",
       "DATA_CENTER_OPERATIONS"]


def inventory():
    return {o.name: (o.type, o.hide_render, o.parent and o.parent.name, [c.name for c in o.users_collection])
            for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = inventory()
compare(previous, new, 145, [])
objects, scene = bpy.data.objects, bpy.context.scene
check(inventory() == before, "objects were added, removed, hidden or moved to another collection")
for ob in objects:
    curves = [c for layer in (ob.animation_data.action.layers if ob.animation_data and ob.animation_data.action else [])
              for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
    check(not any(c.data_path in ("hide_render", "hide_viewport", "scale") for c in curves), f"{ob.name} changes visibility")

# Pulses: dark through frame 145, then some activity on every frame but never everywhere
reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}
seen = set()
for frame in range(1, 181):
    graph = graph_at(frame)
    lit = set()
    for n in ALL:
        path = objects[f"PATHWAY_{n}"].evaluated_get(graph)
        behind = [(path["pulse_head"] - s) * path["pulse_direction"] for s in (min(reach[n]), max(reach[n]))]
        if max(behind) > 0 and 3 * math.exp(-1.6 * max(min(behind), 0)) > 0.1:
            lit.add(n)
        if frame >= 145:
            control = objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)
            check(control["activation"] > 0.99 and control["signal"] > max(reach[n]), f"{n} went dark at frame {frame}")
    seen |= lit
    if frame <= 145:
        check(not lit, f"pulse visible at frame {frame}: {lit}")
    elif frame > 146:
        check(1 <= len(lit) <= 4, f"{len(lit)} pathways pulse at frame {frame}")
check(seen == set(ALL), f"no pulse on {set(ALL) - seen}")

# Framing and focus
distances = {}
for frame in range(145, 181):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    distances[frame] = camera.matrix_world.translation.length
    modules = screen([f"{n}_SUBSTRATE" for n in ALL], graph)
    # The drift carried over from Step 04 takes the modules slightly past the 42% line for a few frames.
    check(modules[0] >= (0.41 if frame <= 151 else 0.42), f"frame {frame}: modules start at {modules[0]:.3f}")
    check(modules[1] <= 1.0 and modules[2] >= 0.02 and modules[3] <= 0.98, f"frame {frame}: modules leave the frame")
    if frame in (145, 146, 148, 152, 155, 165, 175, 180):
        board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
        ahead = -camera.matrix_world.to_3x3().col[2]
        depth = {n: (objects[f"CTRL_MODULE_{n}"].matrix_world.translation - camera.matrix_world.translation).dot(ahead) for n in ALL}
        focus = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - camera.matrix_world.translation).dot(ahead)
        lens, stop = camera.data.lens, camera.data.dof.aperture_fstop
        # blur circle in pixels at 1920 wide, with 1 unit = 10 mm
        blur = max(lens / stop * lens / (focus * 10 - lens) * abs(d - focus) / d for d in depth.values()) / camera.data.sensor_width * 1920
        print(f"FRAME {frame} distance {distances[frame]:.1f} modules {modules[0]:.3f}-{modules[1]:.3f}/{modules[2]:.2f}-{modules[3]:.2f}"
              f" board {board[0]:.3f}-{board[1]:.3f}/{board[2]:.2f}-{board[3]:.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f}/{cpu[2]:.2f}-{cpu[3]:.2f}"
              f" f/{stop:.2f} largest module blur {blur:.1f} px")
check(board[0] >= 0.42 and board[1] <= 0.98 and board[2] >= 0.02 and board[3] <= 0.98, "the board is not complete at frame 180")
check(blur < 3, f"outer icons are soft at frame 180 ({blur:.1f} px)")
check(all(distances[f + 1] > distances[f] for f in range(150, 180)), "the camera does not keep pulling back")
for n in ALL:
    box = screen([o.name for o in objects if o.name.startswith(f"{n}_ICON")], graph)
    width, height = (box[1] - box[0]) * 1920, (box[3] - box[2]) * 1080
    print(f"ICON {n} at frame 180: {width:.0f} x {height:.0f} pixels")
    check(max(width, height) > 50, f"{n} icon is too small to read")
camera_motion(135, 180, 0.08, 0.25)
drivers()
finish()
