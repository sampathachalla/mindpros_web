"""Check the Scene 01 chip tour and compare frames 1-60 with the Step 02 checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s01_chip_tour.py -- <new .blend> <Step 02 .blend>
"""
import math
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "animation")]
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen
from s01_tour_path import ARRIVE, DWELL, END, LONG_VIEW

new, previous = sys.argv[sys.argv.index("--") + 1:]
ALL = list(ARRIVE)


def footprints():
    return sorted(tuple(round(v, 4) for v in bpy.data.objects[f"MODULE_OUTLINE_{n}"].location) for n in ALL)


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
spots = footprints()
compare(previous, new, 60, [f"{kind}_{n}" for n in ALL for kind in ("CTRL_MODULE", "MODULE_OUTLINE")])
objects, scene = bpy.data.objects, bpy.context.scene
check(spots == footprints(), "the eight mounting spots changed")
check((scene.frame_start, scene.frame_end) == (1, END), "wrong scene length")
bodies = {o.name for o in objects if o.name.endswith("_BODY") and o.name != "PROC_SPREADER_BODY"}
check(bodies == {f"{n}_BODY" for n in ALL}, f"expected the eight modules, found {sorted(bodies)}")
graph = graph_at(1)
for n in ALL:
    center, path = objects[f"CTRL_MODULE_{n}"].matrix_world.translation, corners(f"PATHWAY_{n}", graph)
    check(min((p - center).to_2d().length for p in path) < 1.6 and min(abs(p.x) for p in path) < 3.3, f"{n} pathway is not connected")

icons = {n: [o.name for o in objects if o.name.startswith(f"{n}_ICON")] for n in ALL}
reach = {n: [a.value for a in objects[f"PATHWAY_{n}"].data.attributes["trace_s"].data] for n in ALL}
whole, track, pulsed = {n: [] for n in ALL}, [], set()
for frame in range(60, END + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    focus = objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation
    track.append((camera.matrix_world.translation.copy(), camera.matrix_world.to_quaternion(), (camera.matrix_world.translation - focus).length))
    on = {n: objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)["activation"] for n in ALL}
    boxes = {n: screen([f"{n}_SUBSTRATE"], graph) for n in ALL}
    for n, arrive in ARRIVE.items():
        check(on[n] == 0 if frame <= arrive - 6 else on[n] > 0.99 if frame >= arrive + 3 else True, f"{n} activation is {on[n]:.2f} at frame {frame}")
        b = boxes[n]
        if frame <= arrive + 25 and b[0] >= 0.42 and b[1] <= 1 and b[2] >= 0 and b[3] <= 1 and on[n] > 0.5:
            whole[n].append(frame)
        if frame == arrive + DWELL // 2:
            i = screen(icons[n], graph)
            width, height = (i[1] - i[0]) * 1920, (i[3] - i[2]) * 1080
            ahead = -camera.matrix_world.to_3x3().col[2]
            eye, lens, stop = camera.matrix_world.translation, camera.data.lens, camera.data.dof.aperture_fstop
            sharp = (focus - eye).dot(ahead)
            far = [(p - eye).dot(ahead) for name in icons[n] for p in corners(name, graph)]
            blur = max(lens / stop * lens / (sharp * 10 - lens) * abs(d - sharp) / d for d in far) / camera.data.sensor_width * 1920
            print(f"CLOSE-UP {n} frame {frame}: chip {b[0]:.2f}-{b[1]:.2f} across, {b[2]:.2f}-{b[3]:.2f} up, icon {width:.0f} x {height:.0f} px, icon edge blur {blur:.1f} px")
            check(width > 250 and blur < 6, f"{n} icon is small or soft in its close-up")
            others = [m for m in ALL if m != n and on[m] > 0 and boxes[m][0] < 0.42 and boxes[m][1] > 0 and boxes[m][2] < 1 and boxes[m][3] > 0]
            check(not others, f"lit chips behind the text during {n}: {others}")
    for n in ALL:
        path = objects[f"PATHWAY_{n}"].evaluated_get(graph)
        behind = [(path["pulse_head"] - s) * path["pulse_direction"] for s in (min(reach[n]), max(reach[n]))]
        if max(behind) > 0 and 3 * math.exp(-1.6 * max(min(behind), 0)) > 0.1:
            pulsed.add(n)
            check(frame > 323, f"{n} pulses early, at frame {frame}")
    if frame in (330, 336, 342, LONG_VIEW, 352, END):
        board, cpu = screen(["PCB_L01_MASK"], graph), screen(["PROC_SUBSTRATE"], graph)
        print(f"FRAME {frame} board {board[0]:.2f}-{board[1]:.2f}/{board[2]:.2f}-{board[3]:.2f} lit chips from {min(b[0] for b in boxes.values()):.2f} CPU {cpu[0]:.2f}-{cpu[1]:.2f}")
        if frame >= 352:
            check(board[0] >= 0.42 and board[1] <= 1 and board[2] >= 0 and board[3] <= 1, f"the board is not complete at frame {frame}")
            check(all(v > 0.99 for v in on.values()), f"a chip is dark at frame {frame}")
for n, frames in whole.items():
    print(f"VISIBLE {n} lit and whole, right of the text: frames {frames[0] if frames else '-'}-{frames[-1] if frames else '-'} ({len(frames)})")
    check(len(frames) >= 12, f"{n} is only fully visible for {len(frames)} frames")
for n in ALL:
    i = screen(icons[n], graph)
    print(f"ICON {n} at frame {END}: {(i[1] - i[0]) * 1920:.0f} x {(i[3] - i[2]) * 1080:.0f} px")
check(pulsed == set(ALL), f"no pulse on {set(ALL) - pulsed}")

# Smoothness relative to distance, because the same speed looks faster in a close-up
pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [a[1].rotation_difference(b[1]).angle * 57.2958 for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame", [round(v, 1) for v in pace][::6])
print("CAMERA degrees per frame", [round(v, 2) for v in turns][::6])
for label, values, limit in (("speed", pace, 1.5), ("rotation", turns, 0.35)):
    jumps = [abs(b - a) for a, b in zip(values, values[1:])]
    print(f"LARGEST {label} change {max(jumps):.2f} at frame {61 + jumps.index(max(jumps))}")
    check(max(jumps) < limit, f"camera {label} jumps at frame {61 + jumps.index(max(jumps))}")
drivers()
finish()
