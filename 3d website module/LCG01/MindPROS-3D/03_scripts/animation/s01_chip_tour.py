"""Scene 01 from frame 61: a close-up of each chip as it wakes, then the long view of all eight. Ends at frame 360.

Replaces the Step 03 to 05 animation scripts. Run on the Step 02 checkpoint after build_requirement_modules.py and
build_capability_modules.py. Frames 1-60 keep their motion. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_build import Surface, animate, drive, mirror_property, put
from s01_tour_path import ARRIVE, DWELL, END, FIRST, LONG_VIEW, PLACES, camera, subject

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
scene.frame_end = END
LEAVE = max(ARRIVE.values()) + DWELL  # the pull-back starts here

# ---------- capability order ----------

# Outer chips come first, so the neighbour beside the website text is still dark during each close-up.
for a, b in (("TALENT", "DATA_CENTER_OPERATIONS"), ("PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY")):
    first, second = objects[f"PATHWAY_{a}"], objects[f"PATHWAY_{b}"]
    first.data, second.data = second.data, first.data
    first["path_length"], second["path_length"] = second["path_length"], first["path_length"]
for name, place in PLACES.items():
    objects[f"CTRL_MODULE_{name}"].location = (*place, 0.0)
    objects[f"MODULE_OUTLINE_{name}"].location.xy = place

# ---------- modules ----------


def reflection(name, frame):
    """Light position, relative to the chip, whose reflection in the icon faces the camera."""
    eye = camera(frame)[0]
    away = (PLACES[name][0] - eye[0], PLACES[name][1] - eye[1], eye[2])
    return tuple(11 * v / math.hypot(*away) for v in away)


for name, arrive in ARRIVE.items():
    control, path = objects[f"CTRL_MODULE_{name}"], objects[f"PATHWAY_{name}"]
    mirror_property(path, "signal", control)
    mirror_property(objects[f"{name}_CHANNEL"], "channel_head", control)
    for ob in objects:
        if ob.name.startswith(f"{name}_ICON"):
            mirror_property(ob, "activation", control)
    # Power arrives as the camera does, fills the channel, then the icon is lit and stays on.
    animate(control, '["signal"]', {1: -0.2, arrive - 12: -0.2, arrive - 6: path["path_length"] + 0.3}, "LINEAR")
    animate(control, '["channel_head"]', {1: -0.2, arrive - 7: -0.2, arrive - 1: control["channel_length"] + 0.3}, "LINEAR")
    animate(control, '["activation"]', {1: 0.0, arrive - 6: 0.0, arrive + 3: 1.0}, flow=False)

    data = bpy.data.lights.new(f"LIGHT_MODULE_{name}", "AREA")
    data.size, data.color = 5, (0.97, 0.98, 1.0)
    light = put(objects.new(data.name, data), "LIGHTING", control)
    animate(light, "location", {1: reflection(name, arrive + DWELL // 2), LEAVE: reflection(name, arrive + DWELL // 2),
                                LONG_VIEW: reflection(name, END)}, flow=False)
    track = light.constraints.new("TRACK_TO")
    track.target, track.track_axis, track.up_axis = control, "TRACK_NEGATIVE_Z", "UP_Y"
    drive(data, "energy", "110 * activation", activation=(control, '["activation"]'))

# ---------- pulses on the pathways ----------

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

# Requirements flow into the processor and capabilities flow out, a few at a time. The last two are still travelling
# at the end, so Scene 02 can pick them up.
TAIL = 2.5  # distance a pulse runs past the end so its tail leaves too
for name, direction, start, end in (
        ("TEAM", -1, 324, 331), ("DATA_CENTER_OPERATIONS", 1, 328, 335), ("SYSTEM", -1, 332, 339),
        ("AI_PROGRAM_DELIVERY", 1, 336, 343), ("INFRASTRUCTURE", -1, 340, 352), ("PRODUCT_ENGINEERING", 1, 346, 358),
        ("MISSION", -1, 350, 362), ("TALENT", 1, 355, 367)):
    path = objects[f"PATHWAY_{name}"]
    length = path["path_length"]
    first, last = (-0.1, length + TAIL) if direction == 1 else (length + 0.1, -TAIL)
    stop = min(end, END)
    path["pulse_direction"] = float(direction)
    animate(path, '["pulse_head"]', {1: first, start: first, stop: first + (last - first) * (stop - start) / (end - start)}, "LINEAR")

# ---------- shared lighting ----------

sweep = objects["LIGHT_SWEEP"]
animate(sweep, "location", {75: (24.5, 13.9, 12.0)}, "LINEAR")  # the reflection leaves the processor at the same speed
animate(sweep.data, "energy", {72: 0.0}, flow=False)
animate(objects["CTRL_LIGHTING"], '["master_intensity"]', {80: 0.50, LEAVE: 0.55, LONG_VIEW: 0.62}, flow=False)
animate(objects["CTRL_PROCESSOR"], '["logo_strength"]', {LEAVE: 1.0, LONG_VIEW: 1.35}, flow=False)

# ---------- camera ----------

frames = range(FIRST, END + 1, 4)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
animate(objects["CTRL_FOCUS"], "location", {60: (0, -0.2, 0.95), **{f: subject(f) for f in frames}}, flow=False)
# A small aperture keeps a whole chip sharp this close; the long view needs less.
animate(scene.camera.data, "dof.aperture_fstop", {60: 1.4, 76: 22.0, LEAVE: 22.0, LONG_VIEW: 8.0}, flow=False)

scene.frame_set(61)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
