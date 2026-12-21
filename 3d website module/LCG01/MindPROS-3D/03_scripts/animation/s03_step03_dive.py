"""Scene 03, Step 03: dive along a copper pathway into the microscopic world. Frames 661-720.

Run on the Scene 03 CP02 v002 checkpoint. At SWAP a copper landing pad fills the whole frame. On the next frame the
camera continues over the same pad in the microscopic world, under the same light, so no cut shows. Only extends
existing curves. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SCRIPTS / n) for n in ("animation", "utilities", "asset_generation")]
from mp_build import animate, curves_of, empty
from s01_tour_path import PLACES
from s03_dive_path import ORIGIN, SCALE, START, SURFACE, SWAP, camera, ease, shot, to_world
from signals import finish_pulse

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
STOP = 720
if abs(scene.unit_settings.scale_length - 0.01) > 1e-6:
    raise SystemExit("The depth of field below expects 1 unit = 1 cm")
scene.frame_set(SWAP)
from build_semiconductor_world import MICRO, ON_DIE
world = objects["CTRL_MICRO_WORLD"]


def show(ob, first):
    for path in ("hide_render", "hide_viewport"):
        animate(ob, path, {first - 1: True, first: False}, "CONSTANT")


def switch(owner, path, value):
    """One key per frame. The value jumps, without in-between frames, from SWAP to the frame after it."""
    animate(owner, path, {f: value(f) for f in range(START + 1, STOP + 1)}, "LINEAR")
    for curve in curves_of(owner, path):
        next(k for k in curve.keyframe_points if round(k.co.x) == SWAP).interpolation = "CONSTANT"


for ob in ON_DIE:
    show(ob, START + 1)  # clear until the signal draws it
for ob in MICRO:
    show(ob, SWAP)       # far outside the view at this frame

# ---------- camera and focus ----------

switch(objects["CTRL_CAMERA"], "location", lambda f: camera(f)[0])
switch(objects["CTRL_CAMERA_TARGET"], "location", lambda f: camera(f)[1])
switch(objects["CTRL_FOCUS"], "location", lambda f: to_world(shot(f)[3], f))
LENS, OFF, ON = scene.camera.data.lens, 667, 700


def distance(frame):
    eye, forward, _, path = shot(frame)
    return sum((p - e) * f for p, e, f in zip(path, eye, forward)) * 10 * (SCALE if frame > SWAP else 1)  # mm


def softness(frame, fstop):
    """Blur in pixels of something 30% nearer or farther than the subject."""
    return LENS * LENS / fstop / (distance(frame) - LENS) * 0.3 / 36 * 1920


# A 40 mm lens can't focus nearer than 40 mm, so the blur fades to nothing before the camera gets there, and returns later.
first = softness(START, 16)
stops = {}
for f in range(START + 1, STOP + 1):
    if f <= OFF:
        wanted = first + (0.25 - first) * (f - START) / (OFF - START)
    elif f >= ON:
        wanted = 0.25 + 1.75 * ease(f, ON, STOP + 10)
    else:
        continue
    stops[f] = softness(f, 1) / wanted
animate(scene.camera.data, "dof.aperture_fstop", {START: 16.0, **stops}, "LINEAR", flow=False)  # the key at START protects earlier frames
animate(scene.camera.data, "dof.use_dof", {START: True, OFF + 1: False, ON: True}, "CONSTANT")

# ---------- the same light in both worlds, then a quieter mood ----------

graph = bpy.context.evaluated_depsgraph_get()
aim = empty("MICRO_LIGHT_AIM", world, (0, 0, -0.112 * SCALE), 1)
mood = {"LIGHT_KEY": 0.45, "LIGHT_FILL": 0.35, "LIGHT_RIM": 0.9, "LIGHT_BLUE_RIM": 1.0, "LIGHT_DIE_REFLECTION": 0.8}
for source in [o for o in objects if o.type == "LIGHT" and o.data.type == "AREA"]:
    state = source.evaluated_get(graph)
    energy = state.data.energy * SCALE ** 2  # the same brightness from SCALE times the distance
    if energy < 1:
        continue
    name = source.name.replace("LIGHT_", "LIGHT_MICRO_")
    data = source.data.copy()
    data.name = name
    data.animation_data_clear()
    data.size, data.size_y, data.energy = source.data.size * SCALE, source.data.size_y * SCALE, 0
    ob = objects.new(name, data)
    bpy.data.collections["INTERNAL_LIGHTING"].objects.link(ob)
    place, turn, _ = state.matrix_world.decompose()
    ob.matrix_world = Matrix.Translation((place - Vector(SURFACE)) * SCALE + Vector(ORIGIN)) @ turn.to_matrix().to_4x4()
    if source.name == "LIGHT_DIE_REFLECTION":  # slides to where the final view mirrors it
        constraint = ob.constraints.new("TRACK_TO")
        constraint.target, constraint.track_axis, constraint.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
        away = Vector(camera(STOP)[0]) - Vector(ORIGIN)
        mirrored = Vector((-away.x, -away.y, away.z)).normalized() * 17 * SCALE + Vector(ORIGIN)
        animate(ob, "location", {SWAP: tuple(ob.location), STOP - 4: tuple(mirrored), STOP: tuple(mirrored)}, flow=False)
    animate(data, "energy", {SWAP: 0.0, SWAP + 1: energy}, "CONSTANT")
    animate(data, "energy", {692: energy, 716: energy * mood.get(source.name, 0.0), STOP: energy * mood.get(source.name, 0.0)}, flow=False)
    curves_of(data, "energy")[0].keyframe_points[1].interpolation = "LINEAR"

# ---------- signals ----------

# The first signal draws the pathway ahead of the camera. The second follows at the same speed in the microscopic world.
pace = 0.057
animate(world, '["path_head"]', {START: -0.1, START + 1: -0.06, START + 19: -0.06 + 18 * pace}, "LINEAR", flow=False)
animate(world, '["path_pulse"]', {START: -1.0, START + 1: -0.06, START + 20: -0.06 + 19 * pace, 699: 0.1, 699 + 21: 0.1 + 21 * pace}, "LINEAR", flow=False)
keys = {round(k.co.x): k for k in curves_of(world, '["path_pulse"]')[0].keyframe_points}
keys[START].interpolation = keys[START + 20].interpolation = "CONSTANT"
finish_pulse("DATA_CENTER_OPERATIONS", 664)
finish_pulse("TEAM", 672)
for name in PLACES:
    control = objects[f"CTRL_MODULE_{name}"]
    curve = curves_of(control, '["selected"]')
    if curve and round(curve[0].keyframe_points[-1].co.x) == START and curve[0].keyframe_points[-1].co.y > 0:
        animate(control, '["selected"]', {START + 12: 0.0}, flow=False)

# ---------- the cover and thermal layer keep moving, out of view ----------

for name, more in (("PROC_LAYER_HEAT_SPREADER", 2.0), ("PROC_MOUNT_THERMAL_INTERFACE", 1.6)):
    x, y, z = (c.evaluate(START) for c in sorted(curves_of(objects[name], "location"), key=lambda c: c.array_index))
    animate(objects[name], "location", {START + 30: (x, y, z + more)})

scene.frame_set(START + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)