"""Scene 03, Step 02: the processor separates into its seven layers and shows the silicon die. Frames 586-660.

Run on the Scene 03 CP01 checkpoint. It adds the internal layers (hidden until frame 600), one highlight around the
cover edge and one soft light, and only extends existing curves. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities", "asset_generation")]
from mp_build import Surface, animate, curves_of, mirror_property, rounded, strips
from s01_tour_path import PLACES
from s03_path import camera
from signals import finish_pulse, send

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
START, STOP = 585, 660
cpu, cover = objects["CTRL_PROCESSOR"], objects["PROC_LAYER_HEAT_SPREADER"]


def now(owner, path):
    """Value of an animated property at the start of this step."""
    values = [c.evaluate(START) for c in sorted(curves_of(owner, path), key=lambda c: c.array_index)]
    return values[0] if len(values) == 1 else tuple(values)


def show(ob, first, last=None):
    """Visible from first, and hidden again from last."""
    keys = {first - 1: True, first: False, **({last: True} if last else {})}
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, keys, "CONSTANT")


# ---------- internal layers ----------

from build_processor_internals import INTERNALS
for ob in INTERNALS:
    show(ob, 600)  # the cover is still closed here, so nothing appears suddenly

# ---------- 586-600: light inside changes and a thin line traces the edge of the cover ----------

ring = rounded(3.14, 3.14, 0.31)
right = [(0, -1.57)] + ring[27:] + ring[:9] + [(0, 1.57)]
seam = strips("PROC_COVER_SEAM", [right, [(-x, y) for x, y in right]], 0.03, 0.006, None, "ELECTRICAL_EFFECTS", cover)
seam.location.z = 0.50
length = seam["path_length"] = sum(math.dist(a, b) for a, b in zip(right, right[1:]))
cpu["seam_head"], cpu["seam_level"] = -0.2, 0.0
glow = Surface("MAT_COVER_SEAM", (0, 0, 0), 0, 1)
behind = glow.math("SUBTRACT", glow.attribute("seam_head", "OBJECT"), glow.attribute("trace_s", "GEOMETRY"))
level = glow.math("MULTIPLY", glow.remap(behind, 0.0, 0.5, 0.0, 1.0, True), glow.attribute("seam_level", "OBJECT"))
light, clear, mix = (glow.nodes.new(f"ShaderNode{n}") for n in ("Emission", "BsdfTransparent", "MixShader"))
light.inputs["Color"].default_value, light.inputs["Strength"].default_value = (0.45, 0.72, 1.0, 1), 5
for a, b in ((level, mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (light.outputs[0], mix.inputs[2]),
             (mix.outputs[0], next(n for n in glow.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])):
    glow.links.new(a, b)
glow.nodes.remove(glow.shader)
glow.mat.surface_render_method = "BLENDED"  # fully clear while the level is 0
seam.data.materials.clear()
seam.data.materials.append(glow.mat)
seam.visible_shadow = False
for name in ("seam_head", "seam_level"):
    mirror_property(seam, name, cpu)
animate(cpu, '["seam_head"]', {START: -0.2, 599: length + 0.6}, flow=False)
animate(cpu, '["seam_level"]', {START: 0.0, 590: 0.8, 602: 0.8, 618: 0.0}, flow=False)
show(seam, 586, 619)
animate(cpu, '["response"]', {START: now(cpu, '["response"]'), 598: 1.0, 625: 0.7, STOP: 0.4}, flow=False)

# ---------- 601-660: the cover lifts, then each layer follows from the top down; the lower contacts stay seated ----------

DIE_LIFT = 2.45
LIFTS = {
    "PROC_LAYER_HEAT_SPREADER": {600: 0, 625: 2.4, 643: 4.2, STOP: 6.4},
    "PROC_MOUNT_THERMAL_INTERFACE": {620: 0, 643: 3.4, STOP: 5.2},
    "PROC_MOUNT_SILICON_DIE": {622: 0, 646: DIE_LIFT, STOP: DIE_LIFT},
    "PROC_MOUNT_DIE_SUBSTRATE": {625: 0, 647: 1.9, STOP: 1.9},
    "PROC_LAYER_FRAME": {628: 0, 648: 1.4, STOP: 1.4},
    "PROC_LAYER_LIGHT_CHANNEL": {628: 0, 648: 1.4, STOP: 1.4},  # moves with the frame
    "PROC_LAYER_SUBSTRATE": {631: 0, 649: 0.9, STOP: 0.9},
    "PROC_CONTACTS_PERIMETER": {631: 0, 649: 0.9, STOP: 0.9},     # these pads sit on top of the substrate
}
for name, lifts in LIFTS.items():
    x, y, z = objects[name].location
    animate(objects[name], "location", {f: (x, y, z + v) for f, v in lifts.items()}, flow=False)

# ---------- camera and light ----------

frames = range(START + 3, STOP + 1, 3)
animate(objects["CTRL_CAMERA"], "location", {f: camera(f)[0] for f in frames})
animate(objects["CTRL_CAMERA_TARGET"], "location", {f: camera(f)[1] for f in frames})
animate(objects["CTRL_FOCUS"], "location", {600: (0, 0, 0.92), 622: (0, 0, 0.672), 646: (0, 0, 0.672 + DIE_LIFT), STOP: (0, 0, 0.672 + DIE_LIFT)}, flow=False)
# A soft strip sits where the die mirrors it into the final view, so the silicon shows its color.
data = bpy.data.lights.new("LIGHT_DIE_REFLECTION", "AREA")
data.shape, data.size, data.size_y, data.color, data.energy = "RECTANGLE", 9, 3, (0.95, 0.97, 1.0), 0
strip = objects.new("LIGHT_DIE_REFLECTION", data)
bpy.data.collections["INTERNAL_LIGHTING"].objects.link(strip)
eye = [a - b for a, b in zip(camera(STOP)[0], (0, 0, 0.672 + DIE_LIFT))]
mirrored = [17 * v / math.hypot(*eye) for v in (-eye[0], -eye[1], eye[2])]
strip.location = (mirrored[0], mirrored[1], mirrored[2] + 0.672 + DIE_LIFT)
constraint = strip.constraints.new("TRACK_TO")
constraint.target, constraint.track_axis, constraint.up_axis = objects["PROC_MOUNT_SILICON_DIE"], "TRACK_NEGATIVE_Z", "UP_Y"
animate(data, "energy", {604: 0.0, 640: 220.0, STOP: 220.0}, flow=False)

# ---------- signals: the board stays alive, but quieter ----------

animate(objects["CTRL_LIGHTING"], '["signal_glow"]', {640: 0.25, STOP: 0.25}, flow=False)
touches = {name: [] for name in PLACES}


def touch_out(name, start, end):
    reach = objects[f"PATHWAY_{name}"]["path_length"]
    return start + (reach + 0.1) * (end - start) / (reach + 2.6)


touches["TEAM"].append(touch_out("TEAM", 573, 589))  # signals still on their way from Step 01
touches["TALENT"].append(touch_out("TALENT", 570, 594))
touches["DATA_CENTER_OPERATIONS"].append(579)
for name, end in (("TEAM", 589), ("TALENT", 594), ("DATA_CENTER_OPERATIONS", 595)):
    finish_pulse(name, end)
for name, direction, start, end in (
        ("AI_PROGRAM_DELIVERY", -1, 590, 608), ("MISSION", 1, 596, 622), ("TEAM", -1, 606, 624),
        ("DATA_CENTER_OPERATIONS", 1, 614, 632), ("TALENT", -1, 620, 646), ("TEAM", 1, 630, 648),
        ("AI_PROGRAM_DELIVERY", 1, 638, 656), ("DATA_CENTER_OPERATIONS", -1, 646, 664), ("TEAM", -1, 654, 672)):
    touches[name].append(send(name, direction, start, end, 0.8, STOP))
for name, moments in touches.items():
    if moments:
        def lift(frame):
            return max([0.0] + [(frame - t + 3) / 4 if frame < t + 1 else 1 - (frame - t - 1) / 11 for t in moments if t - 3 < frame < t + 12])
        animate(objects[f"CTRL_MODULE_{name}"], '["selected"]', {f: lift(f) for f in range(START + 3, STOP + 1, 3)}, flow=False)

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)