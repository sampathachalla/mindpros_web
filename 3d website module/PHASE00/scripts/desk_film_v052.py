"""The 128 pictures of the main desk view in the v052 look, 1920 x 1080, 128 samples. Finished pictures are kept, so it can be stopped and started.

Same camera as enter_pc.py; nothing is saved to a .blend.
  blender -b MW_P00_Master_v052.blend --factory-startup -P desk_film_v052.py -- desk   OUT   scroll 0-96 and the 21 settle moments
  blender -b MW_P00_Master_v052.blend --factory-startup -P desk_film_v052.py -- idle   OUT   the 10 fan pictures
  blender -b MW_P00_Master_v051.blend --factory-startup -P desk_film_v052.py -- inside OUT   window glass off, the Hero's own look, from picture 85
desk_film_v052_join.py puts them together.
"""
import json
import math
import os
import sys
import time

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import enter_pc as E  # noqa: E402
import look_desk_v052 as L  # noqa: E402

mode, out = sys.argv[sys.argv.index("--") + 1:][:2]
only = sys.argv[sys.argv.index("--") + 3:]                      # optional moments, for tests: 0,62
SITE = os.path.join(HERE, "..", "..", "..", "app", "public", "cinematic", "phase00", "manifest.json")
settle = json.load(open(SITE, encoding="utf-8"))["desktop"]["settle"]["at"]
s = bpy.context.scene
cam = bpy.data.objects.new("CAM_ENTER_PC", bpy.data.objects["CAM_MASTER"].data.copy())
s.collection.objects.link(cam)
s.camera = cam
E.K.cycles(1920, 1080, 128)
L.render()
if mode == "inside":
    for n in E.GLASS:
        bpy.data.objects[n].hide_render = True
    s.render.use_compositing = False
    s.view_settings.look = "AgX - Medium High Contrast"
else:
    E.live_screens.turn_off()

jobs = [(f"f_{i:04}", i) for i in range(97)] + [(f"settle_{i:02}", f) for i, f in enumerate(settle)]
if mode == "inside":
    jobs = [j for j in jobs if j[1] >= 85]
if mode == "idle":
    jobs = [(f"idle_{i:02}", 0) for i in range(10)]
if only and only[0]:
    keep = {float(v) for v in only[0].split(",")}
    jobs = [j for j in jobs if j[1] in keep]
fans = [(o, o.matrix_world.copy()) for o in s.objects if o.type == "MESH" and o.name.startswith("HW-007__rotor")]
folder = os.path.join(out, mode)
os.makedirs(folder, exist_ok=True)
# Real glass shifts the view a little (v054). It eases out before the pictures without glass are blended in, or small text shows twice.
bend = [n for m in bpy.data.materials if m.name.startswith("MP2_Glass") and m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_REFRACTION"]
inner = []                                                      # with no bend, the back of the pane must not mirror: it smeared the view
for m in {n.id_data for n in bend}:
    mix = next(n for n in m.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output).inputs[0].links[0].from_node
    g, k = m.nodes.new("ShaderNodeNewGeometry"), [m.nodes.new("ShaderNodeMath") for _ in range(3)]
    for n, op in zip(k, ("MULTIPLY", "SUBTRACT", "MULTIPLY")):
        n.operation = op
    k[0].inputs[1].default_value, k[1].inputs[0].default_value = 0, 1
    m.links.new(g.outputs["Backfacing"], k[0].inputs[0]); m.links.new(k[0].outputs[0], k[1].inputs[1])
    m.links.new(mix.inputs[0].links[0].from_socket, k[2].inputs[0]); m.links.new(k[1].outputs[0], k[2].inputs[1]); m.links.new(k[2].outputs[0], mix.inputs[0])
    inner.append(k[0].inputs[1])
t0, done = time.time(), 0
for i, (name, f) in enumerate(jobs):
    path = os.path.join(folder, name + ".png")
    if os.path.exists(path):
        continue
    E.set_cam(cam, f / 120)
    x = min(1, max(0, (f - 80) / 8))
    x = x * x * (3 - 2 * x)
    for n in bend:
        n.inputs["IOR"].default_value = 1.5 - .499 * x
    for s_in in inner:
        s_in.default_value = min(1, 4 * x)
    if mode == "idle":
        for o, m in fans:
            o.matrix_world = m @ Matrix.Rotation(math.radians(-360 / 7 * i / 10), 4, "Z")
    bpy.context.view_layer.update()
    s.render.filepath = path[:-4] + "_part.png"                 # renamed when complete: a stopped render leaves no half picture
    bpy.ops.render.render(write_still=True)
    os.replace(s.render.filepath, path)
    done += 1
    print(f"PICTURE {mode} {name} {done}/{len(jobs)} {(time.time() - t0) / done:.1f} s each", flush=True)
print(f"DONE {mode} {done} in {time.time() - t0:.0f} s", flush=True)
