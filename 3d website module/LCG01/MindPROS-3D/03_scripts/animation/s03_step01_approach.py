"""Scene 03, Step 01: travel from the overhead view down to the closed processor. Frames 541-585.

Run on the Scene 03 CP00 checkpoint. It adds no objects and only extends existing curves, so frames 1-540 keep their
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
from s03_path import camera
from signals import finish_pulse, send

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 540, 585


def now(owner, path):
    """Value of an animated property at the start of this step."""
    values = [c.evaluate(START) for c in sorted(curves_of(owner, path), key=lambda c: c.array_index)]
    return values[0] if len(values) == 1 else tuple(values)


# ---------- camera ----------

frames = range(START + 3, STOP + 1, 3)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
# Focus rises to the logo. A smaller aperture keeps the whole logo sharp up close and lets the board soften.
focus = objects["CTRL_FOCUS"]
animate(focus, "location", {START: now(focus, "location"), 565: (0, 0, 0.92), STOP: (0, 0, 0.92)}, flow=False)
animate(scene.camera.data, "dof.aperture_fstop", {START: 8.0, 575: 16.0, STOP: 16.0}, flow=False)

# ---------- signals ----------

# The board stays busy, but the wide glow softens as the camera nears it, or it would outshine the processor.
lighting = objects["CTRL_LIGHTING"]
animate(lighting, '["signal_glow"]', {START: 1.0, 578: 0.4, STOP: 0.4}, flow=False)
finish_pulse("INFRASTRUCTURE", 548)
# The later signals use the front pathways, below the title.
touches = {name: [] for name in PLACES}
for name, direction, start, end in (
        ("TEAM", -1, 544, 560), ("AI_PROGRAM_DELIVERY", 1, 549, 565), ("MISSION", -1, 554, 578),
        ("DATA_CENTER_OPERATIONS", 1, 561, 577), ("TALENT", 1, 570, 594), ("TEAM", 1, 573, 589),
        ("DATA_CENTER_OPERATIONS", -1, 579, 595)):
    touches[name].append(send(name, direction, start, end, 0.8, STOP))
for name, moments in touches.items():
    if moments:
        def lift(frame):
            return max([0.0] + [(frame - t + 3) / 4 if frame < t + 1 else 1 - (frame - t - 1) / 11 for t in moments if t - 3 < frame < t + 12])
        control = objects[f"CTRL_MODULE_{name}"]
        keys = {f: lift(f) for f in range(START + 3, STOP + 1, 3)}
        animate(control, '["selected"]', keys, flow=False)

# ---------- reflected highlight ----------

# The studio reflection crosses the cover once, from left to right, as the processor fills the frame.
sweep, away = objects["LIGHT_SWEEP"], camera(573)[0]
mirror = [17 * v / math.hypot(*away) for v in (-away[0], -away[1], away[2])]
across = [v / math.hypot(away[0], away[1]) for v in (-away[1], away[0])]
animate(sweep, "location", {START: now(sweep, "location"), 556: tuple(m - 8 * a for m, a in zip(mirror, (*across, 0))),
                            584: tuple(m + 8 * a for m, a in zip(mirror, (*across, 0)))}, "LINEAR")
animate(sweep.data, "energy", {557: 0.0, 566: 100.0, 575: 100.0, 584: 0.0}, flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
