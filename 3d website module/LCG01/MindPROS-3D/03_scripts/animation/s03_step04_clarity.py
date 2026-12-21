"""Scene 03, Step 04: Clarity decodes five separate signals into one. Frames 721-795.

Run on the Scene 03 CP03 checkpoint. Only adds the Clarity unit and extends existing curves. Saves to the path after "--".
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
START, STOP = 720, 795
scene.frame_set(START)
from build_clarity_unit import NEW, SPACING, body, glow, inputs, receivers, route, unit


def now(owner, path):
    values = [c.evaluate(START) for c in sorted(curves_of(owner, path), key=lambda c: c.array_index)]
    return values[0] if len(values) == 1 else tuple(values)


for ob in NEW:
    first = 781 if ob == route else START + 1  # the unit starts inside the platform, and the rails start clear
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, {first - 1: True, first: False}, "CONSTANT")

# ---------- camera, focus and light ----------

frames = range(START + 1, STOP + 1)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames}, "LINEAR")
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames}, "LINEAR")
center = tuple(a + b for a, b in zip((*UNITS["CLARITY"], LEVEL), ORIGIN))
old = now(objects["CTRL_FOCUS"], "location")
focus = {f: tuple(a + (b - a) * ease(f, START, 748) for a, b in zip(old, center)) for f in (START, *frames)}
animate(objects["CTRL_FOCUS"], "location", {f: focus[f] for f in frames}, "LINEAR")


def softness(frame, fstop):
    """Blur in pixels of something 30% nearer or farther than the focus."""
    (eye, _), forward = camera(frame), look(frame)[1]
    away = sum((p - e) * v for p, e, v in zip(focus[frame], eye, forward)) * 10
    return 1600 / fstop / (away - 40) * 0.3 / 36 * 1920


first = softness(START, now(scene.camera.data, "dof.aperture_fstop"))
animate(scene.camera.data, "dof.aperture_fstop", {f: softness(f, 1) / (first + (6 - first) * ease(f, START, 765)) for f in frames}, "LINEAR")
# The soft light moves to where the silicon mirrors it into the closer view.
strip, place = objects["LIGHT_MICRO_DIE_REFLECTION"], now(objects["LIGHT_MICRO_DIE_REFLECTION"], "location")
eye = [a - b for a, b in zip(camera(STOP)[0], center)]
mirrored = [340 * v / math.hypot(*eye) for v in (-eye[0], -eye[1], eye[2])]
animate(strip, "location", {778: tuple(a + b for a, b in zip(mirrored, center)), STOP: tuple(a + b for a, b in zip(mirrored, center))}, flow=False)

# ---------- 721-742: the decoder rises out of the silicon and the copper inputs draw in ----------

animate(body, "location", {START: (0, 0, -0.5), 740: (0, 0, 0), STOP: (0, 0, 0)}, flow=False)
for i, rail in enumerate(inputs):
    length = rail["path_length"]
    animate(rail, '["drawn"]', {724 + i: -length - 0.3, 740 + i % 3: 0.4, STOP: 0.4}, flow=False)

# ---------- 741-780: five uneven signals, then one rhythm ----------

# start frame, speed in cm per frame, brightness
UNEVEN = ((743, 0.36, 0.70), (741, 0.44, 1.00), (748, 0.52, 0.55), (745, 0.40, 0.85), (751, 0.46, 0.65))
BEAT, TOGETHER = 0.42, 770  # shared speed, and the frame from which all five arrive at the same moment
for rail, port, (start, speed, gain) in zip(inputs, receivers, UNEVEN):
    length = rail["path_length"]
    alone = lambda f: -length - 0.1 + speed * (f - start)
    beat = lambda f: SPACING * steps + BEAT * (f - TOGETHER)
    steps = round(alone(763) / SPACING - BEAT * (763 - TOGETHER) / SPACING)  # the shared beat nearest to where this input is
    animate(rail, '["pulse"]', {f: alone(f) + (beat(f) - alone(f)) * ease(f, 756, TOGETHER) for f in (start, *range(756, TOGETHER + 1, 2), STOP)}, "LINEAR", flow=False)
    animate(rail, '["gain"]', {START: 0.0, start: gain, 762: gain, TOGETHER: 1.0, STOP: 1.0}, flow=False)
    arrival = start + (length + 0.1) / speed
    port["arrival"] = arrival
    animate(port, '["level"]', {arrival - 1: 0.0, arrival + 4: 0.35 * gain, TOGETHER + 4: 1.0, STOP: 1.0}, flow=False)
animate(unit, '["activity"]', {761: 0.1, 781: 3.4, STOP: 8.0}, "LINEAR", flow=False)
animate(glow.data, "energy", {766: 0.0, 785: 5.0, STOP: 5.0}, flow=False)

# ---------- 781-795: one concentrated pulse leaves for Fit ----------

pace = 1.14  # the same speed as the signal that led into this world
animate(route, '["pulse"]', {780: -0.1, STOP: -0.1 + pace * (STOP - 780)}, "LINEAR", flow=False)
animate(route, '["drawn"]', {780: 0.1, STOP: 0.1 + pace * (STOP - 780)}, "LINEAR", flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)