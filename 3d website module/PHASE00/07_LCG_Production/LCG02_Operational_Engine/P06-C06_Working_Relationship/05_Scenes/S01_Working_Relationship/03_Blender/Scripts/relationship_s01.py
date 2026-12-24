"""LCG02_P06-C06_S01 Working relationship: the card turns into its place, its power plug goes in, the camera follows
the cables to the board, the memory and the pump return, then the light of the whole PC comes on.
Starts on the last picture of Client delivery (client_s01.py) and ends on picture 96 of the way into the PC (enter_pc.py).
Two passes with the same camera, blended by join_relationship_s01.py:
  studio  only the parts of the story, on black
  pc      the complete PC in its own light
  blender -b <desk.blend> --factory-startup -P relationship_s01.py -- studio|pc OUT desktop|mobile SCALE% SAMPLES FRAMES
The desk file is only read. World positions in metres; x+ goes into the board, y- to the front of the case, z up.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

LCG02 = r"F:\mindpros\07_LCG_Production\LCG02_Operational_Engine"
REPO = r"F:\3Dassetgenerator\mindpros_web"
sys.path[:0] = [LCG02 + r"\P06-C05_Client_Delivery_Capabilities\05_Scenes\S01_Client_Delivery_Capabilities\03_Blender\Scripts",
                REPO + r"\3d website module\PHASE00\scripts"]
import client_s01 as C  # noqa: E402
import enter_pc as E  # noqa: E402

K, H, ease = C.K, C.H, C.ease
COUNT = 240
STUDIO_END, PC_START = .90, .76
OVERVIEW = 96 / 120                                # moment of enter_pc.py that both the overview and this scene show
WHITE, SKY = C.WHITE, C.SKY

root = bpy.data.objects["HW-003_parts__root"].matrix_world.copy()
to_pc = root @ Matrix.Translation(-K.SEAT)         # client delivery's studio -> the card in the PC
v = C.view(1)
eye = to_pc @ K.orbit(v[0:3], *v[3:6])
p0, q0 = eye.translation, eye.to_quaternion()
o = [H.curve(E.TIMES, [k[i] for k in E.FLAT], OVERVIEW) for i in range(1, len(E.FLAT[0]))]
OVER = (o[0:3], o[3:6], o[6:9], o[9], o[10], o[12:15], o[15], 1)
# t, camera, looks at, up, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, p0, p0 + q0 @ Vector((0, 0, -1.18)), q0 @ Vector((0, 1, 0)), 72, -.2, (.62, .13, .876), 40, .84),
    (0.16, (.27, -.29, 1.13), (.655, .10, .92), (0, 0, 1), 60, -.2, (.65, .085, .935), 22, .8),
    (0.24, (.42, -.065, 1.09), (.652, .085, .945), (0, 0, 1), 60, -.2, (.648, .085, .935), 16, .8),
    (0.38, (.43, -.06, 1.08), (.650, .085, .940), (0, 0, 1), 62, -.2, (.648, .085, .935), 16, .8),
    (0.50, (.45, -.10, 1.085), (.695, .045, .958), (0, 0, 1), 58, -.2, (.695, .04, .96), 14, .8),
    (0.62, (.47, -.13, 1.11), (.728, .075, 1.0), (0, 0, 1), 42, -.2, (.725, .045, 1.01), 14, .9),
    (0.78, (.33, -.17, 1.02), (.70, .11, .985), (-.03, -.03, 1), 33, -.17, (.70, .13, 1.0), 12, .9),
    (0.94, *OVER),
    (1.00, *OVER),
]
FLAT = [(k[0], *k[1], *k[2], *k[3], k[4], k[5], *k[6], k[7], k[8]) for k in KEYS]

# parts of the studio pass: name start -> (how far away, metres; arrives from, stands ready; pushed home from, to: the gpu plug downwards, the rest into the board)
MOVES = {
    "HW-015_in_pc__plug_gpu": ((0, 0, .34), .165, .285, .315, .34),
    "HW-015_in_pc__cable_gpu": ((0, 0, .34), .165, .285, .315, .34),
    "HW-015_in_pc__plug_24pin": ((-.03, -.24, .02), .44, .545, .56, .58),
    "HW-015_in_pc__cable_24pin": ((-.03, -.24, .02), .44, .545, .56, .58),
    "HW-004_closeup": ((-.07, 0, .30), .60, .69, .70, .72),
    "HW-008_pump": ((-.09, .02, .32), .63, .725, .735, .755),
}
STANDS = .024                                      # metres off its place before the last push
CLICKS = {"plug": ((.60, .06, .99), .34), "pin": ((.68, .02, 1.05), .58), "ram": ((.62, .06, 1.06), .72), "pump": ((.60, .14, 1.06), .755)}
BOARD = ("HW-002", "HW-001")


def set_cam(cam, t, kind):
    x = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
    pos, aim, up, sharp = (Vector(x[i:i + 3]) for i in (0, 3, 6, 11))
    z = (pos - aim).normalized()
    side = up.cross(z).normalized()
    cam.matrix_world = Matrix.Translation(pos) @ Matrix((side, z.cross(side), z)).transposed().to_4x4()
    d = cam.data
    d.lens, d.shift_x, d.shift_y = x[9], x[10], 0
    if kind == "mobile":
        d.lens, d.shift_x, d.shift_y = x[9] * x[15], 0, -.2 + .03 * ease(.7, .94, t)
    d.clip_start, d.clip_end = .002, 20
    d.dof.use_dof, d.dof.focus_object, d.dof.aperture_fstop = True, None, x[14]
    d.dof.focus_distance = max(.05, (pos - sharp).dot(z))


SLOW = 880.8                                       # degrees the fans still turn after Client delivery, so they stop at rest
STOP = 2 * SLOW / 11031


def turn(t):
    a = C.spin(1) - SLOW * (1 - (1 - min(1, t / STOP)) ** 2)
    u = max(0, (t - .78) / .22)
    return a - 1080 * u ** 1.35                    # the PC runs; at t = 1 every blade is at rest position again


def offset(name, t):
    for start, (away, a, b, c, d) in MOVES.items():
        if name.startswith(start):
            w, push = Vector(away), Vector((0, 0, 1)) if "gpu" in start else Vector((-1, 0, 0))
            far = (1 - ease(a, b, t)) ** 1.3
            return w * far + push * STANDS * (1 - ease(c, d, t)), t >= a
    return Vector(), True


def lamp(name, group, pos, aim, size, colour):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.color = "RECTANGLE", *size, colour
    ob = bpy.data.objects.new(name, d)
    ob.visible_camera = False
    bpy.context.scene.collection.objects.link(ob)
    ob.light_linking.receiver_collection = group
    ob.location, ob.rotation_euler = pos, (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return ob


def studio():
    """Only the parts of the story stay; returns what sets lights and places for a moment."""
    S = bpy.context.scene
    names = ("HW-003_parts__",) + tuple(MOVES) + BOARD
    parts = {}
    for ob in S.objects:
        if ob.type in ("MESH", "CURVE") and ob.name.startswith(names) and not ob.hide_render:
            parts[ob.name] = (ob, ob.matrix_world.copy())
        else:
            ob.hide_render = True
    K.world()
    G = {g: bpy.data.collections.new("LL_" + g) for g in ("card", "plug", "inside")}
    for n, (ob, _m) in parts.items():
        G["card" if n.startswith("HW-003") else "plug" if "gpu" in n else "inside"].objects.link(ob)
    lamps = []
    for n, pos, aim, size, colour, watts in C.CARDS:   # the light of Client delivery, carried over with the card
        a, b = (to_pc @ (K.SEAT + Vector(x) / 1000) for x in (pos, aim))
        ob = lamp(n, G["card"], a, b, (size[0] / 1000, size[1] / 1000), colour)
        ob.matrix_world = to_pc @ K_card(pos, aim)
        lamps.append((ob, lambda t, w=watts: w * (1 - .55 * ease(.14, .26, t))))
    on = lambda a, b: lambda t: ease(a, b, t)
    more = [("plug_top", "plug", (.52, -.06, 1.30), (.65, .085, .945), (.10, .30), SKY, 5, on(.14, .2)),
            ("plug_side", "plug", (.44, .02, 1.00), (.65, .085, .945), (.04, .22), WHITE, 1.6, on(.14, .2)),
            ("board_top", "inside", (.46, -.02, 1.36), (.73, .12, 1.0), (.40, .10), SKY, 9, on(.36, .47)),
            ("board_side", "inside", (.40, -.32, 1.05), (.73, .10, 1.0), (.06, .40), WHITE, 6, on(.38, .5)),
            ("board_left", "inside", (.36, .30, 1.05), (.71, .14, 1.02), (.05, .36), SKY, 4, on(.55, .65))]
    lamps += [(lamp(n, G[g], p, a, s, c), lambda t, w=w, f=f: w * f(t)) for n, g, p, a, s, c, w, f in more]
    where = {"plug": "plug", "pin": "inside", "ram": "inside", "pump": "inside"}
    aims = {"plug": (.645, .085, .94), "pin": (.73, .045, 1.01), "ram": (.71, .095, 1.02), "pump": (.69, .17, 1.02)}
    lamps += [(lamp("click_" + n, G[where[n]], p, aims[n], (.05, .05), (.06, .34, 1)),
               lambda t, m=m: .5 * ease(m - .006, m + .003, t) * (1 - ease(m + .008, m + .04, t))) for n, (p, m) in CLICKS.items()]

    def pose(t):
        for ob, f in lamps:
            ob.data.energy = f(t)
            ob.hide_render = ob.data.energy < .0005
        for n, (ob, m) in parts.items():
            w, here = offset(n, t)
            ob.hide_render = not here or (n.startswith(BOARD) and t < .36)
            if w.length > 0:
                ob.matrix_world = Matrix.Translation(w) @ m
            elif not n.endswith("rotor"):
                ob.matrix_world = m
    return pose


def K_card(pos, aim):
    p, q = K.SEAT + Vector(pos) / 1000, K.SEAT + Vector(aim) / 1000
    return Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    mode, out, kind, scale, samples = A[0], A[1], A[2], int(A[3]), int(A[4])
    S = bpy.context.scene
    cam = bpy.data.objects.new("CAM_RELATIONSHIP", bpy.data.cameras.new("CAM_RELATIONSHIP"))
    S.collection.objects.link(cam)
    S.camera = cam
    rotors = [(ob, ob.matrix_world.copy()) for ob in S.objects if ob.type == "MESH" and "rotor" in ob.name and ob.name.startswith(("HW-003", "HW-007"))]
    pose = studio() if mode == "studio" else (lambda t: None)
    for n in E.GLASS:
        bpy.data.objects[n].hide_render = True
    S.render.use_compositing = False
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    os.makedirs(out, exist_ok=True)
    for f in H.frames(A[5]):
        t = f / (COUNT - 1)
        S.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if (t > STUDIO_END if mode == "studio" else t < PC_START) or os.path.exists(S.render.filepath):
            continue
        set_cam(cam, t, kind)
        pose(t)
        for ob, m in rotors:
            ob.matrix_world = m @ Matrix.Rotation(math.radians(turn(t) if ob.name.startswith("HW-003") else -1080 * max(0, (t - .78) / .22) ** 1.35), 4, "Z")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
