"""Scene 01, Step 04: the four MindPROS capabilities wake in turn, frames 101-145.

Run after build_capability_modules.py. Existing curves are only extended, so frames 1-100 keep their motion.
Saves to the path after "--".
"""
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utilities"))
from mp_build import animate, drive, mirror_property, put

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects

# Camera and aim positions by frame, found by searching for a smooth widening move that fits all eight modules
# beside the website text while staying as close as possible.
CAMERA = {110: (-12.39, -29.17, 32.76), 120: (-11.81, -36.77, 40.96), 132: (-8.81, -37.95, 50.74), 145: (-5.0, -27.71, 51.55)}
AIM = {110: (-11.17, -6.87, 4.71), 120: (-10.74, -6.14, -1.63), 132: (-12.11, -5.13, -0.73), 145: (-9.69, -5.18, 7.99)}

for start, name in ((101, "TALENT"), (112, "PRODUCT_ENGINEERING"), (123, "AI_PROGRAM_DELIVERY"), (134, "DATA_CENTER_OPERATIONS")):
    control, path = objects[f"CTRL_MODULE_{name}"], objects[f"PATHWAY_{name}"]
    mirror_property(path, "signal", control)
    mirror_property(objects[f"{name}_CHANNEL"], "channel_head", control)
    for ob in objects:
        if ob.name.startswith(f"{name}_ICON"):
            mirror_property(ob, "activation", control)
    # Same sequence as the requirement modules, with one extra frame per module.
    animate(control, '["signal"]', {1: -0.2, start: -0.2, start + 5: path["path_length"] + 0.3}, "LINEAR")
    animate(control, '["channel_head"]', {1: -0.2, start + 4: -0.2, start + 9: control["channel_length"] + 0.3}, "LINEAR")
    animate(control, '["activation"]', {1: 0.0, start + 1: 0.0, start + 10: 1.0}, flow=False)

    # A soft light behind each module, placed where its reflection in the icon faces the camera.
    data = bpy.data.lights.new(f"LIGHT_MODULE_{name}", "AREA")
    data.size, data.color = 5, (0.97, 0.98, 1.0)
    light = put(objects.new(data.name, data), "LIGHTING", control)
    light.location = (4.2, 7.4, 8.4)
    track = light.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = control, "TRACK_NEGATIVE_Z", "UP_Y"
    drive(data, "energy", "110 * activation", activation=(control, '["activation"]'))

animate(objects["CTRL_CAMERA"], "location", CAMERA)
animate(objects["CTRL_CAMERA_TARGET"], "location", AIM)
animate(objects["CTRL_FOCUS"], "location", {125: (-2.0, 0.0, 0.4), 145: (0.0, 0.0, 0.4)}, flow=False)

scene.frame_set(101)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
