"""Scene 02: make the signals easy to see. They become wide comets, travel slower and follow a simpler order.

Run on the Scene 02 CP04 checkpoint. It replaces the signal keys of Steps 01 to 04 from frame 361 on. The camera and
frames 1-360 are not changed. Saves to the path after "--".
"""
import os
import sys
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "utilities")]
from mp_build import Surface, animate, curves_of, mirror_property
from s01_tour_path import PLACES
from signals import DIRECTION, GAIN, HEAD, TAIL, finish_pulse, send

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
JOIN, STOP = 360, 540
WIDTH = 0.42  # the pathway itself is 0.06 wide


def clear_after_join(owner, path):
    for curve in curves_of(owner, path):
        for key in reversed([k for k in curve.keyframe_points if k.co.x > JOIN + 0.5]):
            curve.keyframe_points.remove(key)
        curve.update()


# ---------- a wide glow over each pathway ----------

glow = Surface("MAT_SIGNAL_GLOW", (0, 0, 0), 0, 1)
glow.shader.inputs["Specular IOR Level"].default_value = 0
glow.mat.surface_render_method = "BLENDED"
behind = glow.math("MULTIPLY", glow.math("SUBTRACT", glow.attribute("pulse_head", "OBJECT"), glow.attribute("trace_s", "GEOMETRY")),
                   glow.attribute("pulse_direction", "OBJECT"))
front = glow.remap(behind, 0.0, 0.3, 0.0, 1.0, True)
tail = glow.remap(behind, 0.2, TAIL - 0.1, 1.0, 0.0, True)  # gone before the pathway is used again
side = glow.attribute("trace_u", "GEOMETRY")
across = glow.math("SUBTRACT", 1.0, glow.math("MULTIPLY", side, side))  # soft edges
shape = glow.math("MULTIPLY", glow.math("MULTIPLY", front, tail), across)
glow.links.new(glow.math("MULTIPLY", shape, glow.attribute("signal_glow", "OBJECT")), glow.shader.inputs["Alpha"])
glow.emit((0.16, 0.50, 1.0), glow.math("MULTIPLY", glow.attribute("pulse_gain", "OBJECT"), 9.0))

# The glow fades in after the join, so nothing pops between the scenes.
lighting = objects["CTRL_LIGHTING"]
animate(lighting, '["signal_glow"]', {1: 0.0, JOIN: 0.0, JOIN + 15: 1.0}, flow=False)


def ribbon(path):
    """Wide flat strip along the middle of a pathway, carrying the same distance values."""
    mesh = path.data
    distance = [a.value for a in mesh.attributes["trace_s"].data]
    points, faces, along, sides = [], [], [], []
    rows = len(mesh.vertices) // 4
    for row in range(rows):
        a, b = mesh.vertices[row * 4].co, mesh.vertices[row * 4 + 3].co
        middle, half = (a + b) / 2, (a - b) / 2 * (WIDTH / 0.06)
        for u in (1, 0.5, 0, -0.5, -1):
            points.append((middle.x + half.x * u, middle.y + half.y * u, 0.0))
            along.append(distance[row * 4])
            sides.append(u)
        if row:
            for k in range(4):
                first = (row - 1) * 5 + k
                faces.append((first, first + 1, first + 6, first + 5))
    new = bpy.data.meshes.new(path.name.replace("PATHWAY", "SIGNAL"))
    new.from_pydata(points, [], faces)
    for name, values in (("trace_s", along), ("trace_u", sides)):
        new.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values)
    new.materials.append(glow.mat)
    ob = bpy.data.objects.new(new.name, new)
    ob.parent, ob.location.z = path.parent, 0.02
    ob.visible_shadow = False
    bpy.data.collections["ELECTRICAL_EFFECTS"].objects.link(ob)
    for name in ("pulse_head", "pulse_direction", "pulse_gain"):
        mirror_property(ob, name, path)
    mirror_property(ob, "signal_glow", lighting)


for name in PLACES:
    path = objects[f"PATHWAY_{name}"]
    for prop in (HEAD, DIRECTION, GAIN):
        clear_after_join(path, prop)
    ribbon(path)

# ---------- signals ----------

finish_pulse("MISSION", 362)
finish_pulse("TALENT", 367)
CALL, REPLY = 1.5, 0.8
touches = {name: [] for name in PLACES}
for name, direction, start, end, gain in (
        # Step 01: two single signals introduce the idea.
        ("TEAM", -1, 364, 380, CALL), ("DATA_CENTER_OPERATIONS", 1, 376, 392, CALL),
        # Step 02: all four requirements reach the processor together. It responds, then calls on all four capabilities.
        ("INFRASTRUCTURE", -1, 389, 415, CALL), ("MISSION", -1, 394, 418, CALL),
        ("SYSTEM", -1, 400, 416, CALL), ("TEAM", -1, 401, 417, CALL),
        ("TALENT", 1, 419, 443, CALL), ("PRODUCT_ENGINEERING", 1, 420, 444, CALL),
        ("AI_PROGRAM_DELIVERY", 1, 421, 437, CALL), ("DATA_CENTER_OPERATIONS", 1, 422, 438, CALL),
        ("TEAM", 1, 424, 440, REPLY), ("SYSTEM", 1, 426, 442, REPLY),
        ("AI_PROGRAM_DELIVERY", -1, 441, 457, REPLY), ("DATA_CENTER_OPERATIONS", -1, 442, 458, REPLY),
        # Step 03: Mission and Team bring in Talent and AI.
        ("MISSION", -1, 440, 464, CALL), ("TEAM", -1, 448, 464, CALL),
        ("TALENT", 1, 459, 483, CALL), ("AI_PROGRAM_DELIVERY", 1, 461, 477, CALL),
        # System and Infrastructure bring in Product Engineering, Data Center Operations and AI again.
        ("INFRASTRUCTURE", -1, 456, 480, CALL), ("SYSTEM", -1, 462, 478, CALL),
        ("PRODUCT_ENGINEERING", 1, 474, 498, CALL), ("DATA_CENTER_OPERATIONS", 1, 475, 491, CALL),
        ("AI_PROGRAM_DELIVERY", 1, 479, 495, CALL),
        # Replies, thinning out through Step 04. The last one is still travelling into Scene 03.
        ("TEAM", 1, 484, 500, REPLY), ("TALENT", -1, 486, 510, REPLY), ("SYSTEM", 1, 494, 510, REPLY),
        ("DATA_CENTER_OPERATIONS", -1, 494, 510, REPLY), ("MISSION", 1, 500, 524, REPLY),
        ("PRODUCT_ENGINEERING", -1, 501, 525, REPLY), ("AI_PROGRAM_DELIVERY", 1, 516, 532, REPLY),
        ("INFRASTRUCTURE", 1, 524, 548, REPLY)):
    touches[name].append(send(name, direction, start, end, gain, STOP))

# ---------- chips and processor follow the new timing ----------

for name, moments in touches.items():
    control = objects[f"CTRL_MODULE_{name}"]
    clear_after_join(control, '["selected"]')

    def lift(frame):
        return max([0.0] + [(frame - t + 3) / 4 if frame < t + 1 else 1 - (frame - t - 1) / 11 for t in moments if t - 3 < frame < t + 12])

    animate(control, '["selected"]', {JOIN: 0.0, **{f: lift(f) for f in range(JOIN + 3, STOP + 1, 3)}}, flow=False)

root = objects["CTRL_PROCESSOR"]
clear_after_join(root, '["response"]')
animate(root, '["response"]', {JOIN: 0.0, 374: 0.0, 379: 0.4, 390: 0.1, 406: 0.1, 415: 1.0, 426: 0.3, 452: 0.25, 460: 0.75,
                               468: 0.4, 475: 0.75, 485: 0.35, 506: 0.5, 518: 0.4, STOP: 0.55}, flow=False)

scene.frame_set(JOIN + 1)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
