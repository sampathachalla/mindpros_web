"""Scene 02, Step 03: the processor brings several capabilities to each requirement. Frames 436-490.

Run on the Scene 02 CP02 checkpoint. It adds no objects and only extends existing curves, so frames 1-435 keep their
look and motion. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_build import animate, mirror_property
from s01_tour_path import PLACES
from s02_path import camera
from signals import finish_pulse, scale_emission, send

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 435, 490

# ---------- camera ----------

frames = range(START + 5, STOP + 1, 5)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
for name, (x, y) in PLACES.items():  # keep each chip's reflection facing the camera
    keys = {}
    for f in (462, STOP):
        eye = camera(f)[0]
        away = (x - eye[0], y - eye[1], eye[2])
        keys[f] = tuple(11 * v / math.hypot(*away) for v in away)
    animate(objects[f"LIGHT_MODULE_{name}"], "location", keys)

# ---------- signals ----------

for name, end in (("AI_PROGRAM_DELIVERY", 440), ("DATA_CENTER_OPERATIONS", 442), ("TEAM", 437), ("INFRASTRUCTURE", 446)):
    finish_pulse(name, end)

CALL, REPLY = 1.5, 0.7
touches = {name: [] for name in PLACES}  # frames a signal leaves or reaches each chip
for name, direction, start, end, gain in (
        # Two requirements meet at the processor, which calls on Talent and AI together.
        ("MISSION", -1, 438, 449, CALL), ("TEAM", -1, 440, 447, CALL),
        ("TALENT", 1, 447, 458, CALL), ("AI_PROGRAM_DELIVERY", 1, 448, 455, CALL),
        ("AI_PROGRAM_DELIVERY", -1, 457, 464, REPLY), ("TALENT", -1, 460, 471, REPLY), ("TEAM", 1, 462, 469, REPLY),
        # System brings in Product Engineering and Data Center Operations.
        ("SYSTEM", -1, 451, 458, CALL),
        ("PRODUCT_ENGINEERING", 1, 458, 469, CALL), ("DATA_CENTER_OPERATIONS", 1, 459, 466, CALL),
        # Infrastructure shares AI with the first pair and Data Center Operations with System.
        ("INFRASTRUCTURE", -1, 456, 468, CALL),
        ("AI_PROGRAM_DELIVERY", 1, 467, 474, CALL), ("DATA_CENTER_OPERATIONS", 1, 468, 475, CALL),
        # The answers come back and every requirement hears from the processor.
        ("PRODUCT_ENGINEERING", -1, 471, 482, REPLY), ("SYSTEM", 1, 471, 478, REPLY), ("MISSION", 1, 474, 486, REPLY),
        ("AI_PROGRAM_DELIVERY", -1, 477, 484, REPLY), ("DATA_CENTER_OPERATIONS", -1, 478, 485, REPLY),
        ("INFRASTRUCTURE", 1, 478, 490, REPLY), ("TEAM", 1, 481, 488, REPLY),
        # Work continues into the next step.
        ("SYSTEM", -1, 484, 491, CALL), ("AI_PROGRAM_DELIVERY", 1, 487, 494, REPLY)):
    touches[name].append(send(name, direction, start, end, gain, STOP))

# ---------- chips and processor ----------

# A chip's light channel lifts a little as it sends or receives. Every chip gets the same amount.
for name, moments in touches.items():
    control = objects[f"CTRL_MODULE_{name}"]

    def lift(frame):
        return max([0.0] + [(frame - t + 3) / 4 if frame < t + 1 else 1 - (frame - t - 1) / 11 for t in moments if t - 3 < frame < t + 12])

    animate(control, '["selected"]', {1: 0.0, START: 0.0, **{f: lift(f) for f in range(START + 1, STOP + 1, 3)}, STOP: lift(STOP)}, flow=False)
    mirror_property(objects[f"{name}_CHANNEL"], "selected", control)
scale_emission("MAT_MODULE_CHANNEL", lambda s: s.math("ADD", s.math("MULTIPLY", s.attribute("selected", "OBJECT"), 0.7), 1.0))

# The processor answers each arrival, gentler than its first response in Step 02.
animate(objects["CTRL_PROCESSOR"], '["response"]', {440: 0.2, 447: 0.65, 453: 0.35, 458: 0.6, 463: 0.35, 468: 0.6, 474: 0.35,
                                                    480: 0.65, STOP: 0.3}, flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
