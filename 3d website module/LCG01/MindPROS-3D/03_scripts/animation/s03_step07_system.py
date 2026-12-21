"""Scene 03, Step 07: the closing view. All three units work together while the camera drifts back. Frames 946-990.

Run on the Scene 03 CP06 checkpoint. Adds nothing new: it only extends existing curves. Every signal keeps its pace, and
the camera comes to rest inside the processor. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities")]
from mp_build import animate, curves_of
from s03_dive_path import ORIGIN
from s03_world_path import LEVEL, UNITS, camera, look

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 945, 990
scene.frame_set(START)
frames = range(START + 1, STOP + 1)
center = tuple(a + b for a, b in zip((*UNITS["CONTINUITY"], LEVEL), ORIGIN))

# ---------- camera, focus and light ----------

animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames}, "LINEAR")
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames}, "LINEAR")


def softness(frame):
    """Blur at f/1, in pixels, of something 30% nearer or farther than the focus, which stays on Continuity."""
    (eye, _), forward = camera(frame), look(frame)[1]
    away = sum((p - e) * v for p, e, v in zip(center, eye, forward)) * 10
    return 1600 / (away - 40) * 0.3 / 36 * 1920


animate(scene.camera.data, "dof.aperture_fstop", {f: softness(f) / 1.5 for f in frames}, "LINEAR")  # as soft as at frame 945
# The reflected light grows from a narrow strip on Continuity to a wide, soft one over the whole architecture.
strip, WIDE = objects["LIGHT_MICRO_DIE_REFLECTION"], 420
eye = [a - b for a, b in zip(camera(STOP)[0], ORIGIN)]
animate(strip, "location", {STOP: tuple(340 * v / math.hypot(*eye) + c for v, c in zip((-eye[0], -eye[1], eye[2]), ORIGIN))}, flow=False)
light = strip.data
energy = 0.6 * light.energy * (WIDE / light.size) ** 2  # dim enough that the signals stay the brightest thing in view
for path, wide in (("size", WIDE), ("size_y", WIDE), ("energy", energy)):
    animate(light, path, {START: getattr(light, path), STOP: wide}, flow=False)
# ---------- every signal keeps the pace it already has ----------

SIGNALS = [*(f"CLARITY_INPUT_{i}" for i in range(1, 6)), "SIGNAL_CLARITY_TO_FIT", "SIGNAL_FIT_TO_CONTINUITY", "CONTINUITY_LOOP", "SIGNAL_CONTINUITY_TO_CLARITY"]
for name in SIGNALS:
    curve = curves_of(objects[name], '["pulse"]')[0]
    last = curve.evaluate(START)
    pace = (last - curve.evaluate(START - 30)) / 30
    animate(objects[name], '["pulse"]', {STOP: last + pace * (STOP - START)}, "LINEAR")

bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)