"""Scene 02, Step 01: orbit the motherboard and slide it to the left, frames 361-395.

Run on the Scene 02 CP00 checkpoint. It adds no objects and only extends existing curves, so frames 1-360 keep their
motion. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_build import animate, curves_of
from s01_tour_path import PLACES
from s02_path import camera

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 360, 395

# ---------- camera ----------

frames = range(START + 5, STOP + 1, 5)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})

# Each chip's light moves with the camera, so its reflection stays in the icon.
eye = camera(STOP)[0]
for name, (x, y) in PLACES.items():
    light = objects[f"LIGHT_MODULE_{name}"]
    now = tuple(c.evaluate(START) for c in sorted(curves_of(light, "location"), key=lambda c: c.array_index))
    away = (x - eye[0], y - eye[1], eye[2])
    animate(light, "location", {START: now, STOP: tuple(11 * v / math.hypot(*away) for v in away)}, flow=False)

# ---------- pulses on the pathways ----------

PATH = '["pulse_head"]'
TAIL = 2.5  # distance a pulse runs past the end so its tail leaves too


def head(name):
    return curves_of(objects[f"PATHWAY_{name}"], PATH)[0]


# The two pulses still travelling at frame 360 finish at the speed they already have.
for name, end in (("MISSION", 362), ("TALENT", 367)):
    a, b = head(name).keyframe_points[-2:]
    animate(objects[f"PATHWAY_{name}"], PATH, {end: b.co.y + (b.co.y - a.co.y) / (b.co.x - a.co.x) * (end - b.co.x)}, "LINEAR")

# Then the same rhythm goes round again. The last ones are still travelling at frame 395.
for name, start, end in (("TEAM", 363, 370), ("DATA_CENTER_OPERATIONS", 367, 374), ("SYSTEM", 371, 378),
                         ("AI_PROGRAM_DELIVERY", 375, 382), ("INFRASTRUCTURE", 379, 391),
                         ("PRODUCT_ENGINEERING", 385, 397), ("MISSION", 389, 401)):
    path = objects[f"PATHWAY_{name}"]
    length, rest = path["path_length"], head(name).keyframe_points[-1].co.y
    first, last = (-0.1, length + TAIL) if path["pulse_direction"] == 1 else (length + 0.1, -TAIL)
    stop = min(end, STOP)
    animate(path, PATH, {start - 1: rest, start: first, stop: first + (last - first) * (stop - start) / (end - start)}, "LINEAR")
    # Hold the finished pulse, then jump back to the start while it is dark.
    next(k for k in head(name).keyframe_points if round(k.co.x) == start - 1).interpolation = "CONSTANT"

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
