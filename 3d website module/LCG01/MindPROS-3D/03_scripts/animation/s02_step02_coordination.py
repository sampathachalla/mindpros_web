"""Scene 02, Step 02: requirements signal the processor, it responds, then signals the capabilities. Frames 396-435.

Run on the Scene 02 CP01 checkpoint. It adds no objects and only extends existing curves, so frames 1-395 keep their
look and motion. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_build import Surface, animate, curves_of, mirror_property
from s01_tour_path import PLACES
from s02_path import camera

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 395, 435
HEAD, DIRECTION, GAIN = '["pulse_head"]', '["pulse_direction"]', '["pulse_gain"]'
TAIL = 2.5  # distance a pulse runs past the end so its tail leaves too


def scale_emission(material, factor):
    """Multiply a material's glow. factor receives the Surface and returns a socket that is 1 by default."""
    surface = Surface.__new__(Surface)
    surface.mat = bpy.data.materials[material]
    surface._bind()
    strength = surface.shader.inputs["Emission Strength"]
    surface.links.new(surface.math("MULTIPLY", strength.links[0].from_socket, factor(surface)), strength)


# ---------- camera ----------

frames = range(START + 5, STOP + 1, 5)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
eye = camera(STOP)[0]
for name, (x, y) in PLACES.items():  # keep each chip's reflection facing the camera
    away = (x - eye[0], y - eye[1], eye[2])
    animate(objects[f"LIGHT_MODULE_{name}"], "location", {STOP: tuple(11 * v / math.hypot(*away) for v in away)})

# ---------- signals ----------

# The pulse itself gets a strength, so incoming and outgoing signals can be brighter than the replies. The steady
# glow of the pathway is not affected.
route = Surface.__new__(Surface)
route.mat = bpy.data.materials["MAT_MODULE_PATHWAY"]
route._bind()
total = route.shader.inputs["Emission Strength"].links[0].from_node  # steady glow + pulse
pulse = total.inputs[1].links[0].from_socket
route.links.new(route.math("MULTIPLY", pulse, route.attribute("pulse_gain", "OBJECT")), total.inputs[1])
for name in PLACES:
    objects[f"PATHWAY_{name}"]["pulse_gain"] = 1.0


def last_key(path, prop):
    return curves_of(path, prop)[0].keyframe_points[-1]


def finish_pulse(name, end):
    """Let a pulse that was still travelling finish at the speed it already has."""
    path = objects[f"PATHWAY_{name}"]
    a, b = curves_of(path, HEAD)[0].keyframe_points[-2:]
    animate(path, HEAD, {end: b.co.y + (b.co.y - a.co.y) / (b.co.x - a.co.x) * (end - b.co.x)}, "LINEAR")


def send(name, direction, start, end, gain):
    """One signal along a pathway. direction is 1 away from the processor and -1 toward it."""
    path = objects[f"PATHWAY_{name}"]
    length, rest = path["path_length"], last_key(path, HEAD).co.y
    first, last = (-0.1, length + TAIL) if direction == 1 else (length + 0.1, -TAIL)
    stop = min(end, STOP)
    keys = {start: first, stop: first + (last - first) * (stop - start) / (end - start)}
    if round(last_key(path, HEAD).co.x) < start - 1:
        keys = {start - 1: rest, **keys}
    animate(path, HEAD, keys, "LINEAR")
    # Hold the finished pulse, then jump to the new start while it is dark.
    next(k for k in curves_of(path, HEAD)[0].keyframe_points if round(k.co.x) == start - 1).interpolation = "CONSTANT"
    for prop, value in ((DIRECTION, float(direction)), (GAIN, gain)):
        if not curves_of(path, prop):
            animate(path, prop, {1: path[prop[2:-2]]}, "CONSTANT")
        animate(path, prop, {start: value}, "CONSTANT")


finish_pulse("PRODUCT_ENGINEERING", 397)
finish_pulse("MISSION", 401)

# 396-411: all four requirements send to the processor and arrive close together.
send("INFRASTRUCTURE", -1, 397, 410, 1.6)
send("MISSION", -1, 402, 413, 1.6)
send("SYSTEM", -1, 403, 411, 1.6)
send("TEAM", -1, 405, 413, 1.6)
# 423-435: the processor sends to the capabilities. The inner two get a short path, so they answer first.
send("AI_PROGRAM_DELIVERY", 1, 423, 430, 1.6)
send("DATA_CENTER_OPERATIONS", 1, 424, 431, 1.6)
send("TALENT", 1, 422, 433, 1.6)
send("PRODUCT_ENGINEERING", 1, 423, 434, 1.6)
# Fainter replies: the capabilities answer, and the processor confirms to the requirements.
send("AI_PROGRAM_DELIVERY", -1, 431, 440, 0.6)
send("DATA_CENTER_OPERATIONS", -1, 433, 442, 0.6)
send("SYSTEM", 1, 426, 435, 0.6)
send("TEAM", 1, 428, 437, 0.6)
send("INFRASTRUCTURE", 1, 430, 446, 0.6)

# ---------- processor response ----------

# One swell as the signals arrive, settling to a slightly livelier level than before.
root = objects["CTRL_PROCESSOR"]
animate(root, '["response"]', {1: 0.0, 408: 0.0, 416: 1.0, 426: 0.3, STOP: 0.2}, flow=False)
for name, material, amount in (("PROC_LIGHT_CHANNEL", "MAT_PROC_LIGHT_CHANNEL", 0.9),
                               ("PROC_CONTACTS_PERIMETER", "MAT_PROC_CONTACT_ACTIVE", 2.5)):
    mirror_property(objects[name], "response", root)
    scale_emission(material, lambda s, amount=amount: s.math("ADD", s.math("MULTIPLY", s.attribute("response", "OBJECT"), amount), 1.0))
for light in objects:
    if light.name.startswith("LIGHT_CHANNEL_"):  # the glow falling on the metal beside the channel
        driver = next(d for d in light.data.animation_data.drivers if d.data_path == "energy").driver
        item = driver.variables.new()
        item.name = "response"
        item.targets[0].id, item.targets[0].data_path = root, '["response"]'
        driver.expression = f"({driver.expression}) * (1 + 0.9 * response)"
animate(root, '["logo_strength"]', {408: 1.35, 416: 1.75, 428: 1.45, STOP: 1.45}, flow=False)

# The studio reflection used in Scene 01 passes once more across the metal, softer than before.
sweep, away = objects["LIGHT_SWEEP"], camera(416)[0]
mirror = [17 * v / math.hypot(*away) for v in (-away[0], -away[1], away[2])]
across = [v / math.hypot(away[0], away[1]) for v in (-away[1], away[0])]
parked = tuple(sweep.location)
animate(sweep, "location", {396: parked, 408: tuple(m + 7 * a for m, a in zip(mirror, (*across, 0))),
                            424: tuple(m - 7 * a for m, a in zip(mirror, (*across, 0)))}, "LINEAR")
animate(sweep.data, "energy", {408: 0.0, 414: 90.0, 418: 90.0, 424: 0.0}, flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
