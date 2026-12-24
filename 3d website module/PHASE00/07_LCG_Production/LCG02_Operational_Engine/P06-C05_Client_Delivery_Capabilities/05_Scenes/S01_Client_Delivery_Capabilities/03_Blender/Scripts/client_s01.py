"""LCG02_P06-C05_S01 Client delivery capabilities: the graphics card opens into its layers and is put together again.
Government = power parts, Enterprise = processor and memory, Healthcare = data lines, cooler and cover.
Movement and camera are the ones checked in the live 3D draft on the homepage.
  blender -b --factory-startup -P client_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES
  blender -b --factory-startup -P client_s01.py -- --save FILE
FRAMES: "0,20,40" or "0-239" or "0-239:5". Existing pictures are kept. Positions in mm, card centre = 0, z off the board.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

LCG01 = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [LCG01 + r"\_Group\03_Assembly\Scripts", LCG01 + r"\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts"]
import core_set as K  # noqa: E402
import hero_s01 as H  # noqa: E402

COUNT = 240
CARD = K.HW + r"\HW-003_GPU\04_Blender\HW-003_parts_v001.blend"
KEY = "HW-003_parts__"
BLUE = (.06, .34, 1)
ENTER, OPEN = (0, .085), (.095, .155)
# part: x, y, z away from its place while open, moment it starts back, moment it is home
PARTS = {
    # Government: the power stage goes in first, in order
    "power_chips": (0, 0, 36, .205, .255), "coils": (0, 0, 50, .262, .312), "capacitors": (0, 0, 64, .318, .368), "power_socket": (0, 26, 40, .345, .39),
    # Enterprise: one processor, the memory around it
    "graphics_chip_frame": (0, 0, 34, .445, .48), "graphics_chip": (0, 0, 62, .475, .535), "graphics_chip_die": (0, 0, 62, .475, .535),
    "memory_chips": (0, 0, 46, .55, .605), "control_chips": (0, 0, 40, .56, .61), "fan_plugs": (0, 0, 40, .57, .615),
    # Healthcare: the data lines run, then everything closes round them
    "spring_plate": (0, 0, -76, .725, .765), "backplate": (0, 0, -50, .735, .775), "display_sockets": (-12, 0, 0, .73, .765), "slot_bracket": (-26, 0, 0, .74, .78),
    "thermal_pads": (0, 0, 99, .73, .765), "base_plate": (0, 0, 121, .735, .777), "cold_plate": (0, 0, 147, .742, .787), "heatpipes": (0, 0, 173, .75, .797),
    "fins": (0, 0, 203, .757, .807), "fan_1_frame": (0, 0, 261, .768, .822), "fan_2_frame": (0, 0, 261, .774, .828), "fan_3_frame": (0, 0, 261, .78, .834),
    "fan_1_rotor": (0, 0, 307, .782, .84), "fan_2_rotor": (0, 0, 307, .788, .846), "fan_3_rotor": (0, 0, 307, .794, .852),
    "cover": (0, 0, 421, .803, .872), "cover_screws": (0, 0, 455, .812, .886),
}
# t, aim x y z, distance, azimuth, elevation, shift x, lens factor on phones; lens 72 mm
KEYS = [
    (0, 0, 0, 20, 1290, 24, 26, -.2, .86),
    (.09, 0, 0, 24, 1290, 21, 25, -.2, .86),
    (.16, -8, 0, 188, 2150, 17, 17, -.2, .86),     # open, all layers
    (.19, -8, 0, 180, 2100, 15, 18, -.2, .86),
    (.27, -62, 0, 22, 850, 4, 40, -.2, .8),        # Government
    (.41, -58, 0, 14, 820, -2, 43, -.2, .8),
    (.49, -34, 0, 22, 1000, 4, 44, -.2, .8),       # Enterprise
    (.65, -34, 0, 8, 960, 10, 48, -.2, .8),
    (.72, -18, 0, 24, 1160, 16, 42, -.2, .84),     # Healthcare
    (.8, 0, 0, 70, 1420, 20, 27, -.2, .86),
    (.89, 0, 0, 26, 1290, 26, 28, -.2, .86),
    (1, 6, 6, 24, 1180, 36, 32, -.2, .84),
]
WHITE, SKY = (1, .97, .93), (.75, .87, 1)
# name, place, aim, size in mm, colour, watts; all of them stay out of the camera's way
CARDS = [
    ("top_back", (-250, 520, 760), (0, 0, 10), (700, 220), SKY, 13),
    ("front", (780, -620, 700), (0, 0, 20), (260, 620), WHITE, 9),
    ("left", (-820, -160, 420), (0, 0, 30), (160, 620), WHITE, 11),
    ("right", (820, 160, 260), (0, 0, 40), (90, 620), SKY, 11),
    ("low", (0, -640, 150), (0, 0, 120), (800, 60), SKY, 3.5),
]


def ease(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def offset(n, t):
    if n not in PARTS:
        return Vector()
    x, y, z, a, b = PARTS[n]
    return Vector((x, y, z)) * ease(*OPEN, t) * (1 - ease(a, b, t))


def flash(n, t):
    """The short light when a part of the board is home."""
    home = PARTS.get(n, (0,) * 5)[4]
    return ease(home - .006, home + .004, t) * (1 - ease(home + .01, home + .03, t)) if 0 < home < .7 else 0


def run(t):
    return ease(.665, .735, t)                     # the data lines, outwards from the processor


def die(t):
    return ease(.61, .635, t) * (1 - ease(.8, .83, t))


def spin(t):
    return -20800 * max(0, t - .875) ** 1.5        # degrees


def view(t):
    return [H.curve([k[0] for k in KEYS], [k[i] for k in KEYS], t) for i in range(1, 9)]


def set_cam(cam, t, kind):
    v = view(t)
    d = cam.data
    cam.matrix_world = K.orbit(v[0:3], *v[3:6])
    d.lens, d.shift_x, d.shift_y = (72, v[6], 0) if kind == "desktop" else (72 * v[7], 0, -.2)
    d.clip_start, d.clip_end, d.dof.use_dof = .02, 10, False


def glowing(o, data):
    """Own copies of the materials of one part, with a blue light set by mp_glow; data lines light up to the distance mp_run."""
    for sl in o.material_slots:
        if data and not sl.material.name.startswith("HG_Data"):
            continue
        m = sl.material.copy()
        sl.link, sl.material = "OBJECT", m
        N, L = m.node_tree.nodes, m.node_tree.links
        b = next(n for n in N if n.type == "BSDF_PRINCIPLED").inputs
        for l in list(b["Emission Strength"].links) + list(b["Emission Color"].links):
            L.remove(l)
        b["Emission Color"].default_value = (*BLUE, 1)
        a = N.new("ShaderNodeAttribute")
        a.attribute_type, a.attribute_name = "OBJECT", "mp_glow"
        out = a.outputs["Fac"]
        if data:
            co, sep = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeVectorMath")
            sep.operation = "DISTANCE"
            sep.inputs[1].default_value = (-.002, 0, 0)
            L.new(co.outputs["Object"], sep.inputs[0])
            r = N.new("ShaderNodeAttribute")
            r.attribute_type, r.attribute_name = "OBJECT", "mp_run"
            front = N.new("ShaderNodeMath")
            front.operation = "SUBTRACT"
            L.new(r.outputs["Fac"], front.inputs[0])
            L.new(sep.outputs["Value"], front.inputs[1])
            k = N.new("ShaderNodeMath")
            k.operation, k.use_clamp, k.inputs[1].default_value = "MULTIPLY", True, 80
            L.new(front.outputs[0], k.inputs[0])
            e = N.new("ShaderNodeMath")
            e.operation = "MULTIPLY"
            L.new(k.outputs[0], e.inputs[0])
            L.new(out, e.inputs[1])
            out = e.outputs[0]
        L.new(out, b["Emission Strength"])
    o["mp_glow"], o["mp_run"] = 0.0, 0.0


def build():
    S = bpy.context.scene
    for o in list(bpy.data.objects):               # the cube, light and camera of a new file
        bpy.data.objects.remove(o)
    with bpy.data.libraries.load(CARD, link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(KEY)]
    for o in dst.objects:
        S.collection.objects.link(o)
    bpy.context.view_layer.update()
    P, light = {}, bpy.data.collections.new("LL_Card")
    for o in dst.objects:
        if o.type != "EMPTY":
            c = o.copy()
            c.parent = None
            S.collection.objects.link(c)
            light.objects.link(c)
            c.hide_render = False
            n = o.name[len(KEY):]
            P[n] = (c, Matrix.Translation(K.SEAT) @ o.matrix_world)
    for o in dst.objects:
        S.collection.objects.unlink(o)
    for n, (o, _r) in P.items():
        if n == "data_lines":
            glowing(o, True)
        elif 0 < PARTS.get(n, (0,) * 5)[4] < .7:
            glowing(o, False)
    K.world()
    lamps = [(K.card(n, light, p, a, s, c), w) for n, p, a, s, c, w in CARDS]
    cam = bpy.data.objects.new("CAM_CLIENT", bpy.data.cameras.new("CAM_CLIENT"))
    S.collection.objects.link(cam)
    S.camera = cam

    def pose(t, kind="desktop"):
        set_cam(cam, t, kind)
        turn = Matrix.Translation(K.SEAT) @ Matrix.Rotation(-math.radians(16 * (1 - ease(0, .1, t))), 4, "Z") @ Matrix.Translation(-K.SEAT)
        base = Matrix.Translation((.64 * (1 - ease(*ENTER, t)) ** 1.4, 0, 0)) @ turn
        for n, (o, r) in P.items():
            m = base @ Matrix.Translation(offset(n, t) / 1000) @ r
            if n.endswith("rotor"):
                m = m @ Matrix.Rotation(math.radians(spin(t)), 4, "Z")
            o.matrix_world = m
            if "mp_glow" in o:
                o["mp_glow"] = 3.0 if n == "data_lines" else max(flash(n, t) * .5, die(t) * 1.1 if n == "graphics_chip_die" else 0)
                o["mp_run"] = run(t) * .15
                o.update_tag()
        for o, w in lamps:
            o.data.energy = w
    return pose, P, cam, lamps


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    pose, P, cam, _lamps = build()
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    save = A[0] == "--save"
    kind, scale, samples = ("desktop", 100, 128) if save else (A[1], int(A[2]), int(A[3]))
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if save:
        for f in range(COUNT):
            pose(f / (COUNT - 1))
            for o in [cam] + [v[0] for v in P.values()]:
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
                for q in ("mp_glow", "mp_run"):
                    if q in o:
                        o.keyframe_insert(f'["{q}"]', frame=f)
            cam.data.keyframe_insert("shift_x", frame=f)
        os.makedirs(os.path.dirname(A[1]), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=A[1], relative_remap=True)
        return
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
