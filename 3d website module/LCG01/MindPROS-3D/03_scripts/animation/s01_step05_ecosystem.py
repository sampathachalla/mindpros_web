"""Scene 01, Step 05: pull back to the complete connected motherboard, frames 146-180.

Run on the Step 04 checkpoint. It adds no objects. Existing curves are only extended, so frames 1-145 keep their
motion. Saves to the path after "--".
"""
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utilities"))
from mp_build import Surface, animate

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects

# Camera and aim positions by frame, found by searching for a smooth pull-back that keeps the modules off the text.
# The aim drops below the board only to set the viewing angle; focus stays on the processor.
CAMERA = {156: (-6.54, -19.83, 55.49), 168: (-8.19, -17.62, 62.95), 180: (-10.38, -21.26, 66.53)}
AIM = {156: (-12.59, 5.24, -6.53), 168: (-12.47, 17.45, -33.94), 180: (-10.38, 10.29, -16.75)}

# ---------- pulses on the existing pathways ----------

# A short pulse on top of the steady glow. pulse_direction is 1 away from the processor and -1 toward it.
route = Surface.__new__(Surface)
route.mat = bpy.data.materials["MAT_MODULE_PATHWAY"]
route._bind()
steady = route.shader.inputs["Emission Strength"].links[0].from_socket
offset = route.math("SUBTRACT", route.attribute("pulse_head", "OBJECT"), route.attribute("trace_s", "GEOMETRY"))
behind = route.math("MULTIPLY", offset, route.attribute("pulse_direction", "OBJECT"))
front = route.remap(behind, 0.0, 0.25, 0.0, 1.0, True)
tail = route.math("EXPONENT", route.math("MULTIPLY", route.math("MAXIMUM", behind, 0.0), -1.6))
pulse = route.math("MULTIPLY", route.math("MULTIPLY", front, tail), 3.0)
route.links.new(route.math("ADD", steady, pulse), route.shader.inputs["Emission Strength"])

# Requirements flow into the processor and capabilities flow out. The last two are still travelling at frame 180,
# so Scene 02 can pick them up.
TAIL = 2.5  # distance a pulse runs past the end so its tail leaves too
for name, direction, start, end in (
        ("TEAM", -1, 146, 153), ("TALENT", 1, 150, 157), ("SYSTEM", -1, 154, 161), ("PRODUCT_ENGINEERING", 1, 158, 165),
        ("INFRASTRUCTURE", -1, 161, 173), ("AI_PROGRAM_DELIVERY", 1, 167, 179),
        ("MISSION", -1, 171, 183), ("DATA_CENTER_OPERATIONS", 1, 176, 188)):
    path = objects[f"PATHWAY_{name}"]
    length = path["path_length"]
    first, last = (-0.1, length + TAIL) if direction == 1 else (length + 0.1, -TAIL)
    stop = min(end, 180)
    path["pulse_direction"] = float(direction)
    animate(path, '["pulse_head"]', {1: first, start: first, stop: first + (last - first) * (stop - start) / (end - start)}, "LINEAR")

# ---------- lighting ----------

animate(objects["CTRL_LIGHTING"], '["master_intensity"]', {145: 0.55, 175: 0.62}, flow=False)
animate(objects["CTRL_PROCESSOR"], '["logo_strength"]', {145: 1.0, 175: 1.35}, flow=False)

# ---------- camera ----------

animate(objects["CTRL_CAMERA"], "location", CAMERA)
animate(objects["CTRL_CAMERA_TARGET"], "location", AIM)
# Deeper focus for the wide view, so the outer icons stay sharp.
animate(scene.camera.data, "dof.aperture_fstop", {145: 1.4, 170: 4.0}, flow=False)

scene.frame_set(146)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
