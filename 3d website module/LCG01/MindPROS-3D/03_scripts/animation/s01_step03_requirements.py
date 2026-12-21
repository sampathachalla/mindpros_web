"""Scene 01, Step 03: the four customer requirements wake in turn, frames 61-100.

Run after build_requirement_modules.py. Existing curves are only extended, so frames 1-60 keep their motion.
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

# Camera and aim positions by frame, found by searching for the smoothest path that keeps lit modules off the text.
# The aim drops below the board around frame 75 only to set the viewing angle; focus is controlled separately.
CAMERA = {75: (-12.25, -14.37, 11.07), 100: (-12.84, -22.44, 24.98)}
AIM = {75: (-10.67, 3.84, -5.49), 100: (-12.18, -2.17, 1.51)}

# ---------- modules ----------

for start, name in ((61, "TEAM"), (71, "SYSTEM"), (81, "INFRASTRUCTURE"), (91, "MISSION")):
    control, path = objects[f"CTRL_MODULE_{name}"], objects[f"PATHWAY_{name}"]
    mirror_property(path, "signal", control)
    mirror_property(objects[f"{name}_CHANNEL"], "channel_head", control)
    for ob in objects:
        if ob.name.startswith(f"{name}_ICON"):
            mirror_property(ob, "activation", control)
    # Power leaves the processor, reaches the module, fills its channel, then the icon is lit and stays on.
    animate(control, '["signal"]', {1: -0.2, start: -0.2, start + 5: path["path_length"] + 0.3}, "LINEAR")
    animate(control, '["channel_head"]', {1: -0.2, start + 4: -0.2, start + 8: control["channel_length"] + 0.3}, "LINEAR")
    animate(control, '["activation"]', {1: 0.0, start + 1: 0.0, start + 9: 1.0}, flow=False)

    # A soft light behind each module, placed where its reflection in the icon faces the camera.
    data = bpy.data.lights.new(f"LIGHT_MODULE_{name}", "AREA")
    data.size, data.color = 5, (0.97, 0.98, 1.0)
    light = put(objects.new(data.name, data), "LIGHTING", control)
    light.location = (1.5, 8.0, 8.8)
    track = light.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = control, "TRACK_NEGATIVE_Z", "UP_Y"
    drive(data, "energy", "110 * activation", activation=(control, '["activation"]'))

# ---------- shared lighting ----------

sweep = objects["LIGHT_SWEEP"]
animate(sweep, "location", {75: (24.5, 13.9, 12.0)}, "LINEAR")  # the reflection leaves the processor at the same speed
animate(sweep.data, "energy", {72: 0.0}, flow=False)
animate(objects["CTRL_LIGHTING"], '["master_intensity"]', {80: 0.50, 100: 0.55}, flow=False)

# ---------- camera ----------

animate(objects["CTRL_CAMERA"], "location", CAMERA)
animate(objects["CTRL_CAMERA_TARGET"], "location", AIM)
animate(objects["CTRL_FOCUS"], "location", {60: (0, -0.2, 0.95), 75: (-7.0, -1.0, 0.4), 100: (-9.5, 0.2, 0.4)}, flow=False)

scene.frame_set(61)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
