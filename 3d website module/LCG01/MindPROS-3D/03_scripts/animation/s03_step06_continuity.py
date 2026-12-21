"""Scene 03, Step 06: Continuity closes the loop between all three units. Frames 871-945.

Run on the Scene 03 CP05 checkpoint. Only adds the Continuity unit and extends existing curves. Every signal position is
a straight line over the frame number, so any frame can be shown on its own. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities", "asset_generation")]
from mp_build import animate, curves_of
from s03_dive_path import ORIGIN, ease
from s03_world_path import LEVEL, UNITS, camera, look

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 870, 945
scene.frame_set(START)
from build_continuity_unit import NEW, PULSES, around, back, body, glow, loop, unit


def now(owner, path):
    values = [c.evaluate(START) for c in sorted(curves_of(owner, path), key=lambda c: c.array_index)]
    return values[0] if len(values) == 1 else tuple(values)


for ob in NEW:
    first = 911 if ob == back else START + 1  # the unit starts inside the platform
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, {first - 1: True, first: False}, "CONSTANT")

# ---------- camera, focus and light ----------

frames = range(START + 1, STOP + 1)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames}, "LINEAR")
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames}, "LINEAR")
center = tuple(a + b for a, b in zip((*UNITS["CONTINUITY"], LEVEL), ORIGIN))
old = now(objects["CTRL_FOCUS"], "location")
focus = {f: tuple(a + (b - a) * ease(f, START, 894) for a, b in zip(old, center)) for f in (START, *frames)}  # moves with the camera
animate(objects["CTRL_FOCUS"], "location", {f: focus[f] for f in frames}, "LINEAR")


def softness(frame, fstop):
    """Blur in pixels of something 30% nearer or farther than the focus."""
    (eye, _), forward = camera(frame), look(frame)[1]
    away = sum((p - e) * v for p, e, v in zip(focus[frame], eye, forward)) * 10
    return 1600 / fstop / (away - 40) * 0.3 / 36 * 1920


first = softness(START, now(scene.camera.data, "dof.aperture_fstop"))
# In the wide view all three units should be sharp.
animate(scene.camera.data, "dof.aperture_fstop", {f: softness(f, 1) / (first + (1.5 - first) * ease(f, 901, 936)) for f in frames}, "LINEAR")
strip = objects["LIGHT_MICRO_DIE_REFLECTION"]


def mirrored(frame):
    eye = [a - b for a, b in zip(camera(frame)[0], center)]
    return tuple(340 * v / math.hypot(*eye) + c for v, c in zip((-eye[0], -eye[1], eye[2]), center))


animate(strip, "location", {898: mirrored(898), STOP: mirrored(STOP)}, flow=False)

# ---------- the signals that are already running keep their pace ----------

BEAT, PACE, EVERY = 0.42, 1.14, 18.2  # cm per frame, and cm between pulses, from Steps 04 and 05
PERIOD = EVERY / PACE                 # frames between pulses on every path between the units
for i in range(1, 6):
    rail = objects[f"CLARITY_INPUT_{i}"]
    animate(rail, '["pulse"]', {STOP: now(rail, '["pulse"]') + BEAT * (STOP - START)}, "LINEAR")
to_fit, to_continuity = objects["SIGNAL_CLARITY_TO_FIT"], objects["SIGNAL_FIT_TO_CONTINUITY"]
for route in (to_fit, to_continuity):
    animate(route, '["pulse"]', {STOP: now(route, '["pulse"]') + PACE * (STOP - START)}, "LINEAR")
animate(to_continuity, '["spacing"]', {START: 1000.0, START + 1: EVERY}, "CONSTANT", flow=False)
animate(to_continuity, '["drawn"]', {872: 19.2, STOP: 19.2}, "LINEAR")
arrival = START + (to_continuity["path_length"] + EVERY - now(to_continuity, '["pulse"]')) / PACE  # the pulse the camera follows

# ---------- 871-910: the controller rises, wakes step by step, and its loop starts to run ----------

animate(body, "location", {START: (0, 0, -0.5), 872: (0, 0, -0.5), 885: (0, 0, 0), STOP: (0, 0, 0)}, flow=False)
animate(unit, '["activity"]', {arrival: 0.0, 892: 1.2, 910: 5.6, STOP: 12.0}, "LINEAR", flow=False)
animate(glow.data, "energy", {892: 0.0, 910: 4.0, STOP: 4.0}, flow=False)
spin = around / PULSES / (PERIOD / 2)  # two loop pulses for every pulse between the units
animate(loop, '["pulse"]', {891: -0.1, STOP: -0.1 + spin * (STOP - 891)}, "LINEAR", flow=False)

# ---------- 911-945: the return path to Clarity closes the circle ----------

animate(back, '["pulse"]', {911: -0.1, STOP: -0.1 + PACE * (STOP - 911)}, "LINEAR", flow=False)
length = back["path_length"]
animate(back, '["drawn"]', {911: 0.1, 911 + (length + 0.6) / PACE: length + 0.7, STOP: length + 0.7}, "LINEAR", flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target, "followed pulse arrives at", round(arrival, 1), "period", round(PERIOD, 3), "loop speed", round(spin, 3))