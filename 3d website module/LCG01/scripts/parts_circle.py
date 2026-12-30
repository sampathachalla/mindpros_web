"""LCG01 opening film, circular (owner, 2026-12-30; idea: Aether 1, beat 3, where the earbuds turn round each other).
The parts of the PC travel round the processor on a tilted circle. Then the circle opens and comes towards the viewer,
the camera passes through it, and only the processor is left: it ends as in parts_apart.py, so the next film goes on with it.

  blender -b <MW_P00_Master.blend> --factory-startup -P parts_circle.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES
FRAMES: "0,20,40" or "0-119". Existing pictures are kept. The desk file is only read, never saved.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts_apart as A  # noqa: E402

# ------------------------------------------------------------------ tunable values
ROOM = {"board": 52, "ram_a": 38, "radiator": 64, "pump": 38, "card": 50, "ram_b": 36, "power": 42, "fan": 40}    # degrees of the circle for each part, in this order
assert sum(ROOM.values()) == 360
PLACE = {part: sum(list(ROOM.values())[:i]) + room / 2 - 26 for i, (part, room) in enumerate(ROOM.items())}
TURN = {"board": (8, 18, 4), "radiator": (66, 0, 0), "power": (16, 34, -6), "card": (-18, -22, 6), "pump": (-14, 6, 6),
        "fan": (74, 0, 24), "ram_a": (0, 74, 90), "ram_b": (0, 70, 90)}
ALONG = ("radiator", "ram_a", "ram_b")             # the long parts lie along the circle, so they never reach far out to the side
# each part shows its good side
FIRST = 118                                        # degrees: where the first part stands at the start
ROUNDS = -330                                      # degrees the circle turns in the whole film (minus: clockwise)
TILT, ROLL = 40, -10                               # degrees: the circle leans back, and to one side
SWAY = 26                                          # degrees a part turns to and fro on its way round
CIRCLE = {"desktop": (.305, -.66), "mobile": (.225, -.78)}                          # radius, middle in front of the camera (metres)
OPEN = {"desktop": (.62, 1.75), "mobile": (.50, 1.75)}                              # the same at the end: wider, behind the camera
LEAVE = (.34, .84)                                 # share of the film in which the circle opens
CPU = {"desktop": ((.0, -.006, .66), (-24, -18, 12)), "mobile": ((.0, .0, .50), (-24, -18, 12))}
CPU_END = {"desktop": ((.0, -.012, 1.40), (-54, 0, 32)), "mobile": A.CPU_END["mobile"]}
LENS = {"desktop": 50, "mobile": 62}


def smooth(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def pose(parts, cam, kind, t):
    leave, near = smooth(*LEAVE, t), A.ease(.34, .92, t)
    (r0, z0), (r1, z1) = CIRCLE[kind], OPEN[kind]
    radius, depth = r0 + (r1 - r0) * leave, z0 + (z1 - z0) * leave ** 1.6
    lean = Matrix.Rotation(math.radians(ROLL), 4, "Z") @ Matrix.Rotation(math.radians(-TILT * (1 - leave)), 4, "X")
    turned = ROUNDS * (.75 * t + .25 * smooth(0, 1, t))
    for part, obs in parts.items():
        if part == "cpu":
            (p0, a0), (p1, a1) = CPU[kind], CPU_END[kind]
            at, angle = Vector(p0).lerp(Vector(p1), near), Vector(a0).lerp(Vector(a1), near)
            gone = False
        else:
            a = math.radians(FIRST + PLACE[part] + turned)
            at = lean @ Vector((radius * math.cos(a), radius * math.sin(a), 0)) + Vector((0, 0, depth))
            angle = Vector(TURN[part]) + Vector((SWAY * .4 * math.cos(a), SWAY * math.sin(a), 0))
            gone = at.z > A.FAR - .12
        base = Matrix.Translation(at) @ A.turned(angle)
        if part in ALONG:
            base = Matrix.Translation(at) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ A.turned(angle)
        for ob, m in obs:
            lift = A.LID.get(ob.name, 0) * A.ease(.74, 1, t)
            ob.matrix_world = base @ Matrix.Translation((0, 0, lift)) @ m
            if "rotor" in ob.name:
                ob.matrix_world = ob.matrix_world @ Matrix.Rotation(-6 * t, 4, "Z")
            ob.hide_render = gone
    for name, (_pos, _size, _colour, watts, end) in A.LAMPS.items():
        bpy.data.lights[name].energy = watts * (.95 + (end - .95) * near)
    d = cam.data.dof
    d.focus_distance = A.FAR - (CPU[kind][0][2] - .75) * (1 - near) - CPU_END[kind][0][2] * near       # between the processor and the circle, then on the processor
    d.aperture_fstop = 22 - 8 * near


def main():
    out, kind, scale, samples, todo = sys.argv[sys.argv.index("--") + 1:]
    s = bpy.context.scene
    parts = A.collect()
    A.LENS.update(LENS)
    cam = A.setup(kind, int(scale), int(samples))
    os.makedirs(out, exist_ok=True)
    for f in A.frames(todo):
        s.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(s.render.filepath):
            continue
        pose(parts, cam, kind, f / (A.COUNT - 1))
        bpy.ops.render.render(write_still=True)
        print("PICTURE", f, flush=True)


main()
