"""LCG01_P01-C01_S01 Hero: the lit pump in the PC, fade to the dark studio, slow pump lift, light across the lid.
One camera path (cam_at) drives two renders, so the pump lands on the same pixels in both:
  pc      blender -b MW_P00_Master_v051.blend --factory-startup -P hero_s01.py -- pc     OUT desktop|mobile SCALE% SAMPLES FRAMES
  studio  blender -b                          --factory-startup -P hero_s01.py -- studio OUT desktop|mobile SCALE% SAMPLES FRAMES [--save FILE]
FRAMES: "0,20,40" or "0-149" or "0-149:5". Existing pictures are skipped, so a stopped render can go on. The desk file is never saved.
join_s01.py dissolves the two together. Scroll position of a frame: frame / (COUNT - 1).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG01_Identity\_Group\03_Assembly\Scripts")
import core_set as K

COUNT = 150
SIZE = {"desktop": (1920, 1080), "mobile": (720, 1080)}
PC_END, STUDIO_START = .155, .08           # the dissolve lies between these two
LIFT = 88                                 # mm
BLUE = (.75, .87, 1)
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop
KEYS = [
    (0.00, (0, -30, 24), 392, -9, 78, 37, -.12, (0, 0, 60), 11),
    (0.12, (0, -12, 34), 385, -13, 66, 46, -.16, (0, 0, 60), 11),
    (0.19, (0, -4, 38), 400, -17, 48, 52, -.18, (0, -10, 58), 11),
    (0.27, (0, 0, 44), 450, -20, 27, 60, -.18, (0, -20, 55), 11),
    (0.45, (0, 0, 64), 560, -19, 18, 60, -.18, (0, -14, 50), 11),
    (0.65, (0, 1, 4), 254, -20, 35, 88, -.235, (0, 2, 5.2), 16),
    (1.00, (0, 1, 4), 244, -16, 37, 88, -.235, (0, 2, 5.2), 16),
]


def ease(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def curve(xs, ys, x):
    """Smooth monotone curve through the keys (no overshoot), slow at both ends."""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = max(0, min(n - 2, next((j for j in range(n - 1) if x <= xs[j + 1]), n - 2)))
    h = xs[i + 1] - xs[i]
    u = (x - xs[i]) / h
    return ((1 + 2 * u) * (1 - u) ** 2 * ys[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * ys[i + 1] + u * u * (u - 1) * h * m[i + 1])


FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8]) for k in KEYS]


def cam_at(t):
    v = [curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
    return {"m": K.orbit(v[0:3], *v[3:6]), "lens": v[6], "shift": v[7], "focus": K.SEAT + Vector(v[8:11]) / 1000, "f": v[11]}


def set_cam(cam, t, kind, base=Matrix()):
    c = cam_at(t)
    cam.matrix_world = base @ c["m"]
    d = cam.data
    d.lens, d.shift_x, d.shift_y = c["lens"], c["shift"], 0
    if kind == "mobile":                  # subject centred in the upper part, text below
        d.lens, d.shift_x, d.shift_y = c["lens"] * (1 - .16 * ease(.45, .65, t)), 0, -.17
    d.clip_start, d.clip_end = .002, 20
    d.dof.use_dof, d.dof.focus_object = True, None
    d.dof.focus_distance = max(.02, -(c["m"].inverted() @ c["focus"]).z)
    d.dof.aperture_fstop = c["f"]


def frames(text):
    out = []
    for part in text.split(","):
        r, _, step = part.partition(":")
        a, _, b = r.partition("-")
        out += range(int(a), int(b or a) + 1, int(step or 1))
    return out


# name, set, position, aim, size, watts, colour, share on the board around it
CARDS = [
    ("rise_back", "rise", (80, 380, 300), (0, 0, 70), (420, 60), 2.0, BLUE, .10),
    ("rise_left", "rise", (-400, -40, 150), (0, 0, 70), (45, 420), 3.6, (1, .97, .93), .05),
    ("rise_right", "rise", (360, -100, 110), (0, 0, 70), (30, 380), 2.0, (.5, .72, 1), .08),
    ("rise_top", "rise", (-40, -160, 480), (0, 0, 0), (200, 200), .35, (1, .97, .93), .15),
    ("lid_sweep", "sweep", (62, 150, 118), (8, 6, 5), (13, 150), .14, (1, .97, .93), .10),
    ("lid_back", "lid", (-150, 240, 90), (0, 0, 0), (260, 30), .3, (.55, .77, 1), .15),
    ("lid_side", "lid", (-240, -40, 50), (0, 0, 5), (24, 200), .3, (1, .97, .93), .10),
]


def level(group, t):
    if group == "rise":
        return ease(.06, .14, t) * (1 - .97 * ease(.46, .60, t))
    if group == "sweep":
        return ease(.47, .53, t)
    return ease(.46, .62, t)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    save = None
    if "--save" in A:
        i = A.index("--save")
        save = A[i + 1]
        del A[i:i + 2]
    mode, out, kind, scale, samples, todo = A[0], A[1], A[2], int(A[3]), int(A[4]), frames(A[5])
    os.makedirs(out, exist_ok=True)
    S = bpy.context.scene
    cam = bpy.data.objects.new("CAM_HERO", bpy.data.cameras.new("CAM_HERO"))
    S.collection.objects.link(cam)
    base = Matrix()
    if mode == "pc":
        base = bpy.data.objects["SET_pump"].matrix_world @ Matrix.Translation(-K.PUMP)
        for n in ("AST_002_case_left_glass", "AST_002_case_corner_glass"):   # the camera is inside the glass
            bpy.data.objects[n].hide_render = True
        S.render.use_compositing = False
        first, last = 0, PC_END
    else:
        P = K.parts()
        K.world()
        hero, rest = K.light_groups(P)
        lights = [(K.card(n, hero, pos, aim, size, col), K.card(n + "_rest", rest, pos, aim, size, col), grp, w, share, pos, aim)
                  for n, grp, pos, aim, size, w, col, share in CARDS]
        first, last = STUDIO_START, 1
    w, h = SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    S.camera = cam
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1

    def pose(t):
        set_cam(cam, t, kind, base)
        if mode == "pc":
            return
        lift = Matrix.Translation((0, 0, LIFT / 1000 * ease(.25, .45, t)))
        glow = 1 - .85 * ease(.45, .60, t)
        for n, (o, r) in P.items():
            if n.startswith("HW-008_pump"):
                o.matrix_world = lift @ r
                if "mp_glow" in o:
                    o["mp_glow"] = float(glow)
                    o.update_tag()
        for a, b, grp, watts, share, pos, aim in lights:
            k = level(grp, t)
            a.data.energy, b.data.energy = watts * k, watts * k * share
            if grp == "sweep":            # the strip of light crosses the lid once, then rests
                x = -150 + 224 * ease(.47, .68, t)
                for o in (a, b):
                    K.place_card(o, (x, pos[1], pos[2]), aim)
            for o in (a, b):
                o.hide_render = k < .001

    for f in todo:
        t = f / (COUNT - 1)
        path = os.path.join(out, f"f_{f:04}.png")
        if not first <= t <= last or os.path.exists(path):
            continue
        pose(t)
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
    if save and mode == "studio":
        for f in range(COUNT):            # real keyframes, so the file plays in the viewport
            pose(f / (COUNT - 1))
            obs = [cam] + [o for n, (o, _r) in P.items() if n.startswith("HW-008_pump")] + [l for x in lights for l in x[:2]]
            for o in obs:
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
                if o.type == "LIGHT":
                    o.data.keyframe_insert("energy", frame=f)
                    o.keyframe_insert("hide_render", frame=f)
                if "mp_glow" in o:
                    o.keyframe_insert('["mp_glow"]', frame=f)
            for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
                cam.data.keyframe_insert(q, frame=f)
        bpy.ops.wm.save_as_mainfile(filepath=save, relative_remap=True)
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()