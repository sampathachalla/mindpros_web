"""Phase 00: the last part of the way to the keyboard, which has no wire. The signal has reached the PC;
a soft wave goes from there through the air to the keyboard. Follows wire_ride.py (route webcam-pc).
The .blend is never saved; finished pictures are kept.
Usage: blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P wire_wave.py -- OUT_DIR WIDTH HEIGHT SAMPLES all|N,N
Writes OUT_DIR/f_00192.png and so on, 24 a second, numbered on from the ride."""
import math
import os
import sys

import bpy
from mathutils import Vector

FIRST, COUNT = 192, 72
BLUE = (.03, .30, 1)
PC, KEYS = Vector((.60, -.02, .80)), Vector((0, -.24, .785))
WAVES, APART, LASTS = 4, .13, .52  # how many, and the share of the time between two and of one on its way
OPEN = math.radians(38)  # half the angle of a wave

out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:5]
S, O = bpy.context.scene, bpy.data.objects
os.makedirs(out, exist_ok=True)


def ss(a, b, x):
    v = min(1, max(0, (x - a) / (b - a)))
    return v * v * (3 - 2 * v)


def see_through(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    n, link = m.node_tree.nodes, m.node_tree.links
    n.clear()
    e, t, mix, o = (n.new("ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    e.inputs[0].default_value = (*BLUE, 1)
    link.new(t.outputs[0], mix.inputs[1])
    link.new(e.outputs[0], mix.inputs[2])
    link.new(mix.outputs[0], o.inputs[0])
    return e.inputs[1], mix.inputs[0]


toward = KEYS - PC
FAR = toward.length + .10
middle = math.atan2(toward.y, toward.x)
waves = []
for i in range(WAVES):
    for wide, bright, solid in ((.0022, 9, .95), (.010, 1.3, .16)):  # the line and the glow round it
        c = bpy.data.curves.new(f"WAVE_{i}", "CURVE")
        c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", wide, 4
        s = c.splines.new("POLY")
        s.points.add(64)
        strength, share = see_through(f"WAVE_{i}_{wide}")
        c.materials.append(bpy.data.materials[f"WAVE_{i}_{wide}"])
        o = O.new(c.name, c)
        S.collection.objects.link(o)
        waves.append((i, s, strength, share, bright, solid, o))


def lamp(name):
    d = bpy.data.lights.new(name, "POINT")
    d.color, d.shadow_soft_size = (.25, .58, 1), .05
    o = O.new(name, d)
    S.collection.objects.link(o)
    return o


travelling, over_keys = lamp("WAVE_light"), lamp("KEYS_light")
over_keys.location = KEYS + Vector((0, .02, .14))
cam = O.new("WAVE_cam", bpy.data.cameras.new("WAVE_cam"))
S.collection.objects.link(cam)
S.camera = cam
cam.data.clip_start, cam.data.sensor_width, cam.data.lens, cam.data.dof.use_dof = .01, 36, 30, False


def pose(f):
    k = f / (COUNT - 1)
    for i, s, strength, share, bright, solid, o in waves:
        go = (k - .04 - i * APART) / LASTS
        o.hide_render = not 0 < go < 1
        r = .10 + (FAR - .10) * min(1, max(0, go))
        for n, q in enumerate(s.points):
            a = middle + OPEN * (n / 32 - 1)
            q.co = (PC.x + math.cos(a) * r, PC.y + math.sin(a) * r, PC.z + (KEYS.z + .02 - PC.z) * go, 1)
            q.radius = math.sqrt(max(0, 1 - (n / 32 - 1) ** 2))  # thin at both ends
        strength.default_value = bright
        share.default_value = solid * ss(0, .12, go) * (1 - ss(.82, 1, go))
    head = min(1, max(0, (k - .04) / LASTS))
    travelling.location = PC + toward * head + Vector((0, 0, .06))
    travelling.data.energy = 1.1 * ss(0, .1, head) * (1 - ss(.75, 1, head))
    over_keys.data.energy = 1.6 * ss(.48, .9, k)
    move = ss(-.1, 1.05, k)
    eye = Vector((.62, -1.02, 1.42)).lerp(Vector((.10, -.86, 1.22)), move)
    look = Vector((.38, -.06, .82)).lerp(KEYS, move)
    cam.location, cam.rotation_euler = eye, (look - eye).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


r = S.render
r.resolution_x, r.resolution_y, r.resolution_percentage = int(w), int(h), 100
r.image_settings.file_format, r.use_compositing, r.use_sequencer = "PNG", False, False
r.engine = "BLENDER_EEVEE"
S.eevee.taa_render_samples = int(samples)
for f in range(COUNT) if todo == "all" else [int(x) for x in todo.split(",")]:
    path = os.path.join(out, f"f_{FIRST + f:05d}.png")
    if os.path.exists(path):
        continue
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
print("DONE wave")
