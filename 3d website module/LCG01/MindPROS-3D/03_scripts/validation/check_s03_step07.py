"""Check Scene 03 Step 07, then compare earlier frames with an earlier file. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step07.py -- <new .blend> <previous .blend> step
blender -b --factory-startup --python-exit-code 1 --python check_s03_step07.py -- <new .blend> <earlier .blend> <last frame to compare>
"""
import math
import random
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, drivers, finish, graph_at

new, previous, mode = sys.argv[sys.argv.index("--") + 1:]
if mode != "step":
    compare(previous, new, int(mode))
    finish()
    sys.exit()

START, LAST = 945, 990
bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
names = {o.name for o in bpy.data.objects}
bpy.ops.wm.open_mainfile(filepath=new, use_scripts=False)
objects, scene = bpy.data.objects, bpy.context.scene
added = {f"{n}_SURFACE_BLOCKS" for n in ("CLARITY", "FIT", "CONTINUITY")}  # fine blocks on the full-size chips
check({o.name for o in objects} - added == names, "objects were added or removed")
check(scene.frame_start == 1 and scene.frame_end == LAST, "the timeline is not 1-990")

UNITS = ("CLARITY", "FIT", "CONTINUITY")
ROUTES = ("SIGNAL_CLARITY_TO_FIT", "SIGNAL_FIT_TO_CONTINUITY", "SIGNAL_CONTINUITY_TO_CLARITY")
SIGNALS = [*(f"CLARITY_INPUT_{i}" for i in range(1, 6)), *ROUTES, "CONTINUITY_LOOP"]
ACTIVE = ("UNIT_CLARITY_DECODER", "FIT_ROUTING", "FIT_PATHWAY_B", "FIT_COLLECTOR", "UNIT_CONTINUITY_CONTROLLER")


def sample(frame):
    graph = graph_at(frame)
    result = {(n, k): objects[n].evaluated_get(graph)[k] for n in SIGNALS for k in ("pulse", "spacing", "drawn", "gain")}
    result |= {(n, "activity"): objects[n].evaluated_get(graph)["activity"] for n in ACTIVE}
    result |= {(n, "light"): objects[f"LIGHT_UNIT_{n}"].evaluated_get(graph).data.energy for n in UNITS}
    camera = scene.camera.evaluated_get(graph)
    result |= {("camera", i): v for i, v in enumerate(v for row in camera.matrix_world for v in row)}
    result["camera", "fstop"] = camera.data.dof.aperture_fstop
    return result, graph, camera


base = objects["CTRL_MICRO_WORLD"].matrix_world.translation.copy()
straight, track, blur = {}, [], []
for frame in range(START - 5, LAST + 1):
    values, graph, camera = sample(frame)
    straight[frame] = values
    eye = camera.matrix_world.translation.copy()
    axes = camera.matrix_world.to_3x3().normalized()
    deep = (objects["CTRL_FOCUS"].evaluated_get(graph).matrix_world.translation - eye).dot(-axes.col[2])
    track.append((eye, camera.matrix_world.to_quaternion(), deep))
    blur.append(1600 / camera.data.dof.aperture_fstop / (deep * 10 - 40) * 0.3 / 36 * 1920)
    place = lambda p: world_to_camera_view(scene, scene.camera, Vector(p))
    spots = {n: place(objects[f"MICRO_MOUNT_{n}"].matrix_world.translation) for n in UNITS}
    check(all(0.4 < s.x < 0.95 and 0.1 < s.y < 0.95 for s in spots.values()), f"a unit leaves the composition at frame {frame}")
    check(eye.z - base.z < 200, f"the camera leaves the inside of the processor at frame {frame}")
    if frame in (945, 946, 960, 975, LAST):
        edge = [place(base + Vector((sx * x, sy * y, 0.6))) for sx, sy in ((1, -1), (-1, 1), (1, 1)) for x in (5.2, 14.8) for y in (5.2, 14.8)]
        print(f"FRAME {frame} distance {deep:.1f} blur {blur[-1]:.2f} regions {min(p.x for p in edge):.2f}-{max(p.x for p in edge):.2f} across, {min(p.y for p in edge):.2f}-{max(p.y for p in edge):.2f} up",
              {n: (round(s.x, 2), round(s.y, 2)) for n, s in spots.items()})
        if frame == LAST:
            check(min(p.x for p in edge) > 0.4 and max(p.x for p in edge) < 1 and min(p.y for p in edge) > 0 and max(p.y for p in edge) < 1, "a unit region is cut off in the last frame")

for n in SIGNALS:
    v = [straight[f][n, "pulse"] for f in sorted(straight)]
    steps = [b - a for a, b in zip(v, v[1:])]
    check(min(steps) > 0 and max(steps) - min(steps) < 1e-3, f"{n} changes speed")
    check(all(straight[f][n, k] == straight[START][n, k] for f in straight if f >= START for k in ("spacing", "drawn", "gain")), f"{n} changes brightness or spacing")
for key in [k for k in straight[START] if k[1] in ("activity", "light")]:
    check(straight[START][key] > 0 and all(abs(straight[f][key] - straight[START][key]) < 1e-5 for f in straight if f >= START), f"{key} does not stay lit")
print("SIGNALS", {n: round(straight[LAST][n, "pulse"] - straight[LAST - 1][n, "pulse"], 3) for n in SIGNALS})

order = list(range(LAST, START - 6, -1)) + random.Random(7).sample(sorted(straight), 30)
worst = max(abs(v - straight[f][k]) for f in order for k, v in sample(f)[0].items())
print(f"SCRUBBING {len(order)} frames: largest difference {worst:.8f}")
check(worst < 1e-5, "a frame depends on what was played before it")

pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [math.degrees(a[1].rotation_difference(b[1]).angle) for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame", [round(v, 2) for v in pace][::4], "degrees", [round(v, 2) for v in turns][::4])
for label, v, limit in (("speed", pace, 0.5), ("rotation", turns, 0.1), ("blur", blur, 0.1)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.3f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
check(pace[-1] < 0.1 and turns[-1] < 0.1, "the camera does not come to rest")
drivers()
finish()