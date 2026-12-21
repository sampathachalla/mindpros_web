"""Scene 02, Step 04: rise almost directly above the complete motherboard while the activity calms. Frames 491-540.

Run on the Scene 02 CP03 checkpoint. It adds no objects and only extends existing curves, so frames 1-490 keep their
look and motion. Saves to the path after "--".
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
from signals import finish_pulse, send

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 490, 540

# ---------- camera ----------

frames = range(START + 5, STOP + 1, 5)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
for name, (x, y) in PLACES.items():  # keep each chip's reflection facing the camera
    keys = {}
    for f in (515, STOP):
        eye = camera(f)[0]
        away = (x - eye[0], y - eye[1], eye[2])
        keys[f] = tuple(11 * v / math.hypot(*away) for v in away)
    animate(objects[f"LIGHT_MODULE_{name}"], "location", keys)

# ---------- signals ----------

for name, end in (("SYSTEM", 491), ("AI_PROGRAM_DELIVERY", 494)):
    finish_pulse(name, end)

# One last shared request, then fewer and fainter signals. The last reply is still travelling into Scene 03.
touches = {name: [] for name in PLACES}
for name, direction, start, end, gain in (
        ("MISSION", -1, 493, 505, 1.4), ("AI_PROGRAM_DELIVERY", -1, 496, 503, 0.7), ("TEAM", -1, 498, 505, 1.4),
        ("PRODUCT_ENGINEERING", 1, 503, 514, 1.2), ("DATA_CENTER_OPERATIONS", 1, 506, 513, 1.2),
        ("TALENT", 1, 508, 519, 1.2),
        ("PRODUCT_ENGINEERING", -1, 517, 529, 0.6), ("MISSION", 1, 525, 537, 0.5), ("TALENT", -1, 534, 546, 0.5)):
    touches[name].append(send(name, direction, start, end, gain, STOP))

for name, moments in touches.items():
    control = objects[f"CTRL_MODULE_{name}"]
    before = curves_of(control, '["selected"]')[0].evaluate(START)

    def lift(frame):
        fading = max(0.0, before - (frame - START) / 11)
        return max([fading] + [(frame - t + 3) / 4 if frame < t + 1 else 1 - (frame - t - 1) / 11 for t in moments if t - 3 < frame < t + 12])

    animate(control, '["selected"]', {f: lift(f) for f in range(START + 2, STOP + 1, 3)}, flow=False)

# ---------- focus on the processor ----------

# The surroundings dim slightly while the processor brightens, so the eye settles on it.
animate(objects["CTRL_PROCESSOR"], '["response"]', {497: 0.3, 506: 0.6, 516: 0.4, STOP: 0.55}, flow=False)
animate(objects["CTRL_PROCESSOR"], '["logo_strength"]', {START: 1.45, STOP: 1.8}, flow=False)
animate(objects["CTRL_LIGHTING"], '["master_intensity"]', {START: 0.62, STOP: 0.56}, flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
