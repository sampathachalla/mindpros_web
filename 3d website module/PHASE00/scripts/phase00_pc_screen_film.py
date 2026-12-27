"""Animated picture of the PC corner screen: light streaks fly past the MindPROS symbol, a loop without a seam.

The light goes through the same AgX view as the master workstation, so the film has the colours of the rendered desk pictures.
Usage: blender -b --factory-startup -P phase00_pc_screen_film.py -- render OUT_DIR [0-191 or 0,48,96] [SAVE.blend]
       blender -b --factory-startup -P phase00_pc_screen_film.py -- encode OUT_DIR FILE.mp4
Pictures are f_0000.png to f_0191.png (512 x 1920); existing ones are kept.
"""
import json
import math
import os
import random
import sys

import bpy

TEX = r"F:\mindpros\03_Asset_Library\02_PC_Cabinet\CAB-001_HYTE_Y70_Touch_Infinite\06_Textures"
W, H, CX, CY = 682, 2560, 341, 1130         # the panel, and the middle of the streaks
COUNT, FPS = 192, 24
FAR = 40                                    # clear pictures are drawn in the order of their origins: streaks first
F = 700                                     # panel pixels per unit at distance 1
VEIL = (0.0090, 0.0092, 0.0140)             # what the glass adds in the desk pictures
rnd = random.Random(7)

a = sys.argv[sys.argv.index("--") + 1:]
mode, out = a[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.fps = FPS
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 512, 1920, 100
s.frame_start, s.frame_end = 0, COUNT - 1


def encode(path):
    s.view_settings.view_transform = "Standard"
    ed = s.sequence_editor_create()
    names = [f"f_{i:04d}.png" for i in range(COUNT)]
    st = ed.strips.new_image("film", os.path.join(out, names[0]), 1, 0)
    for n in names[1:]:
        st.elements.append(n)
    im = s.render.image_settings
    im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    ff = s.render.ffmpeg
    ff.format, ff.codec, ff.constant_rate_factor, ff.ffmpeg_preset = "MPEG4", "H264", "HIGH", "BEST"
    ff.gopsize, ff.audio_codec = 48, "NONE"
    s.render.use_file_extension = False
    s.render.filepath = path
    bpy.ops.render.render(animation=True)


if mode == "encode":
    encode(a[2])
    print("ENCODED", os.path.getsize(a[2]))
    sys.exit()

s.render.engine = "BLENDER_EEVEE"
s.eevee.taa_render_samples = 24
s.view_settings.view_transform = "AgX"
s.view_settings.look = "None"
s.render.image_settings.file_format = "PNG"
s.render.use_motion_blur = False
s.world = bpy.data.worlds.new("black")
s.world.use_nodes = True
s.world.node_tree.nodes.clear()               # no light but the picture itself

cam = bpy.data.objects.new("CAM_SCREEN", bpy.data.cameras.new("CAM_SCREEN"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 24
cam.data.lens = 24 * F / H
cam.data.shift_y = (CY - H / 2) / H         # the middle of the streaks lies above the middle of the panel
cam.data.clip_start, cam.data.clip_end = 0.01, 60


def srgb(c):
    return tuple(v / 255 / 12.92 if v <= 10.3 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def node(nt, kind, inputs=(), **props):
    n = nt.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    for i, v in enumerate(inputs):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, n.inputs[i])
        elif v is not None:
            n.inputs[i].default_value = v
    return n


def maths(nt, op, *v, clamp=False):
    return node(nt, "ShaderNodeMath", v, operation=op, use_clamp=clamp).outputs[0]


def add_light(nt, end, colour, strength):
    e = node(nt, "ShaderNodeEmission", (colour, strength))
    t = node(nt, "ShaderNodeBsdfTransparent")
    nt.links.new(node(nt, "ShaderNodeAddShader", (e.outputs[0], t.outputs[0])).outputs[0], end.inputs[0])


def picture(name, file, z, parent=None, box=(0, 0, W, H)):
    """A flat picture that covers `box` of the panel exactly, at distance z."""
    k = z / F
    x0, x1, y0, y1 = (box[0] - CX) * k, (box[2] - CX) * k, (CY - box[3]) * k, (CY - box[1]) * k
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV").data
    for i, (x, y) in enumerate(((box[0], box[3]), (box[2], box[3]), (box[2], box[1]), (box[0], box[1]))):
        uv[i].uv = (x / W, 1 - y / H)
    m, nt, end = material(name)
    t = node(nt, "ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(TEX, file)))
    mix = node(nt, "ShaderNodeMixShader", (t.outputs["Alpha"], node(nt, "ShaderNodeBsdfTransparent").outputs[0], node(nt, "ShaderNodeEmission", (t.outputs["Color"], 1.0)).outputs[0]))
    nt.links.new(mix.outputs[0], end.inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location.z = -z
    s.collection.objects.link(ob)
    return ob


def streaks(name, count, period, turns, radius, length, width, colours, strength, soft):
    """Ribbons along the line of sight. The whole set moves by `turns` periods in one loop, so the loop has no seam."""
    vs, fs, uvs, cols = [], [], [], []
    for _ in range(count):
        t, r, z0 = rnd.uniform(0, 2 * math.pi), rnd.uniform(*radius), rnd.uniform(0, period)
        ln, w, c, k = rnd.uniform(*length), rnd.uniform(*width) / 2, srgb(rnd.choice(colours)), rnd.uniform(0.35, 1)
        x, y, ox, oy = math.cos(t) * r, math.sin(t) * r, -math.sin(t) * w, math.cos(t) * w
        for copy in range(int(16 / period) + turns + 2):
            z = -z0 - copy * period + period + FAR
            i = len(vs)
            vs += [(x - ox, y - oy, z), (x + ox, y + oy, z), (x + ox, y + oy, z - ln), (x - ox, y - oy, z - ln)]
            fs.append((i, i + 1, i + 2, i + 3))
            uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
            cols += [(c[0] * k, c[1] * k, c[2] * k, 1)] * 4
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    uv, col = me.uv_layers.new(name="UV").data, me.color_attributes.new("light", "FLOAT_COLOR", "CORNER").data
    for i in range(len(uvs)):
        uv[i].uv, col[i].color = uvs[i], cols[i]
    m, nt, end = material(name)
    sep = node(nt, "ShaderNodeSeparateXYZ", (node(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0],))
    bell = lambda v, p: maths(nt, "POWER", maths(nt, "SINE", maths(nt, "MULTIPLY", v, math.pi)), p)
    shape = maths(nt, "MULTIPLY", bell(sep.outputs[0], soft), bell(sep.outputs[1], 0.8))
    depth = node(nt, "ShaderNodeCameraData").outputs["View Z Depth"]
    far = node(nt, "ShaderNodeMapRange", (depth, 11.0, 4.0, 0.0, 1.0), interpolation_type="SMOOTHSTEP").outputs[0]
    near = node(nt, "ShaderNodeMapRange", (depth, 0.25, 0.9, 0.0, 1.0), interpolation_type="SMOOTHSTEP").outputs[0]
    power = maths(nt, "MULTIPLY", maths(nt, "MULTIPLY", shape, maths(nt, "MULTIPLY", far, near)), strength)
    add_light(nt, end, node(nt, "ShaderNodeVertexColor", layer_name="light").outputs[0], power)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    s.collection.objects.link(ob)
    return ob, period * turns


moving = [
    streaks("streaks_wide", 34, 8, 1, (0.7, 2.6), (2.5, 5), (0.16, 0.40), [(0, 22, 150), (0, 34, 200), (0, 60, 190)], 1.3, 2.0),
    streaks("streaks_mid", 130, 8, 1, (0.6, 2.8), (1.2, 3.2), (0.035, 0.09), [(0, 44, 255), (0, 70, 255), (10, 30, 220)], 1.5, 1.5),
    streaks("streaks_thin", 130, 8, 1, (0.55, 2.8), (0.7, 2.2), (0.012, 0.028), [(0, 90, 255), (0, 140, 255), (0, 170, 255)], 1.5, 1.0),
    streaks("streaks_spark", 60, 8, 2, (0.55, 2.8), (0.4, 1.2), (0.007, 0.014), [(60, 190, 255), (0, 170, 255), (90, 170, 255)], 1.5, 0.8),
]

# the light behind the symbol, breathing once per loop
gm, gnt, gend = material("core")
g = node(gnt, "ShaderNodeSeparateXYZ", (node(gnt, "ShaderNodeTexCoord").outputs["Object"],))
r2 = maths(gnt, "SQRT", maths(gnt, "ADD", maths(gnt, "POWER", maths(gnt, "ABSOLUTE", g.outputs[0]), 2.0), maths(gnt, "POWER", maths(gnt, "ABSOLUTE", g.outputs[1]), 2.0)))
core = node(gnt, "ShaderNodeMapRange", (r2, 1.0, 0.0, 0.0, 1.0), interpolation_type="SMOOTHSTEP").outputs[0]
breath = node(gnt, "ShaderNodeValue")
add_light(gnt, gend, (*srgb((0, 52, 190)), 1), maths(gnt, "MULTIPLY", core, breath.outputs[0]))
me = bpy.data.meshes.new("core")
me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
me.materials.append(gm)
glow = bpy.data.objects.new("core", me)
glow.location.z, glow.scale = -12, (280 / F * 12,) * 3
s.collection.objects.link(glow)

# the symbol: the solid logo in front of its own dark edge and halo, turning a little to both sides
Z = 3.0
turn = bpy.data.objects.new("symbol", None)
turn.location.z = -Z
s.collection.objects.link(turn)
back = picture("symbol_edge", "AST002_corner_screen_symbol_v001.png", Z, box=(CX - 260, CY - 260, CX + 260, CY + 260))
back.parent, back.location = turn, (0, 0, -0.03)
tri = json.load(open(os.path.join(TEX, "mindpros_symbol_triangles.json")))
pts = [p for n in tri for t in tri[n] for p in t]
x0, x1, z0, z1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
k = 330 / max(x1 - x0, z1 - z0) * Z / F
sm, nt, end = material("symbol_face")
sm.surface_render_method = "DITHERED"
obj = node(nt, "ShaderNodeSeparateXYZ", (node(nt, "ShaderNodeTexCoord").outputs["Object"],))
half = 165 * Z / F
up = node(nt, "ShaderNodeMapRange", (obj.outputs[1], -half, half, 0.0, 1.0)).outputs[0]
face = node(nt, "ShaderNodeMix", data_type="RGBA")
nt.links.new(up, face.inputs[0])
face.inputs[6].default_value, face.inputs[7].default_value = (*srgb((0, 120, 255)), 1), (*srgb((70, 205, 255)), 1)
front = maths(nt, "ABSOLUTE", node(nt, "ShaderNodeSeparateXYZ", (node(nt, "ShaderNodeNewGeometry").outputs["Normal"],)).outputs[2])
lit = node(nt, "ShaderNodeMapRange", (front, 0.3, 0.96, 0.22, 1.0)).outputs[0]
glint = node(nt, "ShaderNodeValue")         # a soft band of light crosses the symbol once per loop
band = maths(nt, "ABSOLUTE", maths(nt, "SUBTRACT", maths(nt, "ADD", obj.outputs[0], maths(nt, "MULTIPLY", obj.outputs[1], 0.45)), glint.outputs[0]))
shine = node(nt, "ShaderNodeMapRange", (band, 0.16, 0.0, 0.0, 0.7), interpolation_type="SMOOTHSTEP").outputs[0]
nt.links.new(node(nt, "ShaderNodeEmission", (face.outputs[2], maths(nt, "ADD", lit, shine))).outputs[0], end.inputs[0])
for n in tri:
    vs, fs, seen = [], [], {}
    for t in tri[n]:
        q = []
        for p in t:
            key = (round(p[0], 5), round(p[1], 5))
            if key not in seen:
                seen[key] = len(vs)
                vs.append(((p[0] - (x0 + x1) / 2) * k, (p[1] - (z0 + z1) / 2) * k, 0))
            q.append(seen[key])
        if len(set(q)) == 3:
            (ax, ay, _), (bx, by, _), (cx, cy, _) = (vs[i] for i in q)
            fs.append(q if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0 else q[::-1])
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.materials.append(sm)
    ob = bpy.data.objects.new("symbol_" + n, me)
    ob.parent = turn
    s.collection.objects.link(ob)
    solid = ob.modifiers.new("depth", "SOLIDIFY")
    solid.thickness, solid.offset = 0.06, 0

ui = picture("panels", "AST002_corner_screen_live_layer_v001.png", 0.2)
vm, vnt, vend = material("veil")
add_light(vnt, vend, (*VEIL, 1), 1.0)
veil = picture("veil", "AST002_corner_screen_live_layer_v001.png", 0.15)
veil.data.materials[0] = vm


def pose(f):
    u = 2 * math.pi * f / COUNT
    for ob, way in moving:
        ob.location.z = way * f / COUNT - FAR
    breath.outputs[0].default_value = 0.8 + 0.25 * math.sin(u)
    turn.rotation_euler = (0.05 * math.sin(2 * u), math.radians(20) * math.sin(u), 0)
    glint.outputs[0].default_value = -1.2 + 3.2 * f / COUNT


todo = range(COUNT)
if len(a) > 2:
    todo = [int(v) for v in a[2].split(",")] if "-" not in a[2] else range(int(a[2].split("-")[0]), int(a[2].split("-")[1]) + 1)
os.makedirs(out, exist_ok=True)
for f in todo:
    s.render.filepath = os.path.join(out, f"f_{f:04d}.png")
    if not os.path.exists(s.render.filepath):
        pose(f)
        bpy.ops.render.render(write_still=True)
if len(a) > 3 and not os.path.exists(a[3]):
    pose(0)
    bpy.ops.wm.save_as_mainfile(filepath=a[3])
print("DONE", len(todo))
