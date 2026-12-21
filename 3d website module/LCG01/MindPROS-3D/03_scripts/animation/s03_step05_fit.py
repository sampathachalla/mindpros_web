"""Scene 03, Step 05: the signal reaches Fit, which routes it through the integrated team. Frames 796-870.

Run on the Scene 03 CP04 checkpoint. Only adds the Fit unit and extends existing curves. Saves to the path after "--".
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
START, STOP = 795, 870
scene.frame_set(START)
from build_fit_unit import NEW, body, controls, glow, pointer, route


def now(owner, path):
    values = [c.evaluate(START) for c in sorted(curves_of(owner, path), key=lambda c: c.array_index)]
    return values[0] if len(values) == 1 else tuple(values)


for ob in NEW:
    first = 856 if ob == route else START + 1  # the unit starts inside the platform
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, {first - 1: True, first: False}, "CONSTANT")

# ---------- camera, focus and light ----------

frames = range(START + 1, STOP + 1)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames}, "LINEAR")
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames}, "LINEAR")
center = tuple(a + b for a, b in zip((*UNITS["FIT"], LEVEL), ORIGIN))
old = now(objects["CTRL_FOCUS"], "location")
focus = {f: tuple(a + (b - a) * ease(f, START, 823) for a, b in zip(old, center)) for f in (START, *frames)}  # moves with the camera
animate(objects["CTRL_FOCUS"], "location", {f: focus[f] for f in frames}, "LINEAR")


def softness(frame, fstop):
    """Blur in pixels of something 30% nearer or farther than the focus."""
    (eye, _), forward = camera(frame), look(frame)[1]
    away = sum((p - e) * v for p, e, v in zip(focus[frame], eye, forward)) * 10
    return 1600 / fstop / (away - 40) * 0.3 / 36 * 1920


first = softness(START, now(scene.camera.data, "dof.aperture_fstop"))
animate(scene.camera.data, "dof.aperture_fstop", {f: softness(f, 1) / first for f in frames}, "LINEAR")
strip = objects["LIGHT_MICRO_DIE_REFLECTION"]
eye = [a - b for a, b in zip(camera(STOP)[0], center)]
mirrored = tuple(340 * v / math.hypot(*eye) + c for v, c in zip((-eye[0], -eye[1], eye[2]), center))
animate(strip, "location", {845: mirrored, STOP: mirrored}, flow=False)

# ---------- Clarity stays active, and its output keeps its pace ----------

BEAT, PACE = 0.42, 1.14  # cm per frame, from Step 04
for i in range(1, 6):
    rail = objects[f"CLARITY_INPUT_{i}"]
    animate(rail, '["pulse"]', {STOP: now(rail, '["pulse"]') + BEAT * (STOP - START)}, "LINEAR")
sent = objects["SIGNAL_CLARITY_TO_FIT"]
EVERY = 18.2  # cm between its pulses: the second leaves on frame 796, and the camera follows it to Fit
head = now(sent, '["pulse"]')
animate(sent, '["spacing"]', {START: 1000.0, START + 1: EVERY}, "CONSTANT", flow=False)
animate(sent, '["pulse"]', {STOP: head + PACE * (STOP - START)}, "LINEAR")
animate(sent, '["drawn"]', {802: 25.2, STOP: 25.2}, "LINEAR")
reaches = START + (sent["path_length"] + EVERY - head) / PACE  # the second pulse arrives

# ---------- 796-835: the scheduler rises, routes the signal and shows its three pathways ----------

animate(body, "location", {START: (0, 0, -0.5), 799: (0, 0, -0.5), 814: (0, 0, 0), STOP: (0, 0, 0)}, flow=False)
animate(controls["ROUTING"], '["activity"]', {reaches: 0.0, reaches + 5: 2.6, 836: 5.0, STOP: 9.0}, "LINEAR", flow=False)
SELECT = 836
for name, peak, rest in (("A", 822, 0.10), ("B", 826, 0.0), ("C", 830, 0.10)):
    animate(controls[f"PATHWAY_{name}"], '["preview"]', {peak - 4: 0.0, peak: 0.6, peak + 4: 0.35, SELECT: 0.35, SELECT + 7: rest, STOP: rest}, flow=False)
# The pointer looks at each pathway in turn, then settles on the middle one.
animate(pointer, "rotation_euler", {reaches: (0, 0, 0), 822: (0, 0, math.radians(90)), 824: (0, 0, math.radians(90)), 828: (0, 0, 0),
                                    832: (0, 0, math.radians(-90)), 833: (0, 0, math.radians(-90)), SELECT + 2: (0, 0, 0), STOP: (0, 0, 0)}, flow=False)

# ---------- 836-855: the integrated team works, block by block ----------

gate = objects["FIT_B_CONTROL"]
animate(gate, "location", {SELECT: (0, 0, 0), SELECT + 4: (0, 0, 0.06), STOP: (0, 0, 0.06)}, flow=False)
animate(controls["PATHWAY_B"], '["activity"]', {SELECT + 1: 0.0, 852: 3.9, STOP: 8.5}, "LINEAR", flow=False)
animate(controls["COLLECTOR"], '["activity"]', {851: -0.1, 856: 1.5, STOP: 6.0}, "LINEAR", flow=False)
animate(glow.data, "energy", {SELECT: 0.0, 856: 4.0, STOP: 4.0}, flow=False)

# ---------- 856-870: one coordinated output leaves for Continuity ----------

animate(route, '["pulse"]', {855: -0.1, STOP: -0.1 + PACE * (STOP - 855)}, "LINEAR", flow=False)
animate(route, '["drawn"]', {855: 0.1, STOP: 0.1 + PACE * (STOP - 855)}, "LINEAR", flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target, "second pulse arrives at", round(reaches, 1))