"""LCG01 opening film: the parts of the PC, apart. They hang in the dark round the title, then all but the
processor drift out of the picture; the processor comes forward and its lid lifts off the chip.
The next film (P02-C01, from picture 84) goes on with that chip.

  blender -b <MW_P00_Master.blend> --factory-startup -P parts_apart.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES
FRAMES: "0,20,40" or "0-119". Existing pictures are kept. The desk file is only read, never saved.

Everything is placed in front of the camera: x to the right, y up, z towards the camera, in metres.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

COUNT = 120
SIZE = {"desktop": (1920, 1080), "mobile": (720, 1080)}
FAR = 1.6                                          # camera to the plane the parts hang in
LENS = {"desktop": 50, "mobile": 62}
WHITE, SKY, BLUE = (1, .97, .93), (.72, .86, 1), (.10, .42, 1)
# The PC stands with its open side to the left on the desk: seen along x+, right is y-, up is z+.
SEEN = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4()

# part: how its names start, turn in degrees (x, y, z) once it faces the camera
PARTS = {
    "board": (("HW-002__", "HW-005"), ()),
    "power": (("HW-006",), ()),
    "card": (("HW-003_parts__",), ()),
    "radiator": (("HW-008R__",), ()),
    "pump": (("HW-008_pump__",), ()),
    "ram_a": (("HW-004_closeup__",), (".001",)),
    "ram_b": (("HW-004_closeup__",), ()),
    "fan": (("HW-007__",), (".001",)),
    "cpu": (("HW-001__",), ()),
}
# part: place, turn, turn while it drifts, where it goes (added to its place)
PLACES = {
    "desktop": {
        "board": ((-.45, .075, -.02), (12, 30, 7), (6, -14, 4), (-.60, .05, .2)),
        "power": ((-.43, -.225, -.04), (16, 38, -8), (6, 12, 4), (-.60, -.10, .2)),
        "card": ((.37, -.195, .10), (-20, -26, 9), (8, 14, -5), (.65, -.30, .3)),
        "radiator": ((.36, .235, -.06), (62, -14, -10), (10, 10, 4), (.65, .25, .2)),
        "pump": ((-.185, -.20, .26), (-20, 26, 6), (10, -18, 4), (-.40, -.40, .4)),
        "ram_a": ((.06, .225, .18), (0, 78, 98), (8, 14, 5), (.10, .40, .3)),
        "ram_b": ((-.135, .215, .20), (0, 74, 84), (8, 16, 7), (-.15, .45, .3)),
        "fan": ((.53, .035, .06), (70, 0, 30), (8, 8, 5), (.55, .05, .3)),
        "cpu": ((.045, -.205, .32), (-24, -18, 12), (0, 0, 0), (0, 0, 0)),
    },
    "mobile": {
        "board": ((-.075, .30, -.14), (12, 28, 8), (6, -14, 4), (-.45, .30, .2)),
        "power": ((-.11, -.49, -.12), (16, 38, -8), (6, 12, 4), (-.45, -.30, .2)),
        "card": ((.0, -.36, .0), (-20, -24, 14), (8, 14, -5), (.45, -.40, .3)),
        "radiator": ((.135, .35, -.06), (62, -14, -62), (10, 10, 4), (.50, .30, .2)),
        "pump": ((-.095, -.215, .14), (-20, 26, 6), (10, -18, 4), (-.40, -.25, .4)),
        "ram_a": ((.105, .165, .14), (0, 78, 98), (8, 14, 5), (.40, .15, .3)),
        "ram_b": ((-.10, .15, .16), (0, 74, 84), (8, 16, 7), (-.40, .10, .3)),
        "fan": ((.125, -.215, -.04), (70, 0, 30), (14, 14, 9), (.45, .05, .3)),
        "cpu": ((.012, -.165, .26), (-24, -18, 12), (0, 0, 0), (0, 0, 0)),
    },
}
# the processor at the end: place and turn, close to the first picture of the next film
CPU_END = {"desktop": ((.040, -.012, 1.40), (-54, 0, 32)), "mobile": ((.0, .034, 1.37), (-54, 0, 32))}
LID = {"HW-001__lid": .085, "HW-001__tim": .07}    # metres off the chip at the end, towards its own top


def ease(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * x * (x * (x * 6 - 15) + 10)


def turned(degrees):
    x, y, z = (math.radians(v) for v in degrees)
    return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


def frames(text):
    if "-" in text:
        a, b = text.split("-")
        return range(int(a), int(b) + 1)
    return [int(v) for v in text.split(",")]


def collect():
    """part -> its objects with their matrix round the middle of the part, already facing the camera."""
    out, used = {}, set()
    for ob in bpy.context.scene.objects:
        ob.hide_render = ob.hide_render or ob.type not in ("MESH", "CURVE")
    for part, (starts, ends) in PARTS.items():
        obs = []
        for ob in bpy.context.scene.objects:
            copy = ob.name[-4:] if ob.name[-4:-3] == "." and ob.name[-3:].isdigit() else ""
            if ob.type not in ("MESH", "CURVE") or ob.hide_render or not ob.name.startswith(starts):
                continue
            if part not in ("board", "power", "card") and copy != (ends[0] if ends else ""):
                continue
            obs.append(ob)
        corners = [ob.matrix_world @ Vector(c) for ob in obs for c in ob.bound_box]
        mid = Vector([(min(c[i] for c in corners) + max(c[i] for c in corners)) / 2 for i in range(3)])
        out[part] = [(ob, SEEN @ Matrix.Translation(-mid) @ ob.matrix_world) for ob in obs]
        used.update(ob.name for ob in obs)
        print("PART", part, len(obs))
    for ob in bpy.context.scene.objects:
        if ob.name not in used:
            ob.hide_render = True
    for obs in out.values():                       # free of their parents, so a matrix is a place in front of the camera
        for ob, _m in obs:
            ob.animation_data_clear()
            for c in list(ob.constraints):
                ob.constraints.remove(c)
            ob.parent = None
    return out


LAMPS = {                                          # place, size, colour, watts, share of it at the end
    "back": ((0, 1.5, -.9), (2.6, .5), SKY, 210, 1),
    "left": ((-1.7, .3, .9), (.3, 1.6), WHITE, 80, .55),
    "right": ((1.8, .1, .5), (.25, 1.6), SKY, 90, .8),
    "front": ((.2, 1.1, 1.9), (1.6, .4), WHITE, 44, .5),
    "low": ((0, -1.5, .4), (2.2, .2), BLUE, 30, 1),
}


def lamp(name):
    pos, size, colour, watts, _end = LAMPS[name]
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.color, d.energy = "RECTANGLE", *size, colour, watts
    ob = bpy.data.objects.new(name, d)
    ob.visible_camera = False
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = pos, (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def setup(kind, scale, samples):
    s = bpy.context.scene
    w = bpy.data.worlds.new("Black")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    s.world = w
    for name in LAMPS:
        lamp(name)
    cam = bpy.data.objects.new("CAM_PARTS", bpy.data.cameras.new("CAM_PARTS"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.location = (0, 0, FAR)
    d = cam.data
    d.lens, d.clip_start, d.clip_end = LENS[kind], .01, 20
    d.dof.use_dof, d.dof.aperture_fstop = True, 4
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for device in p.devices:
        device.use = device.type == "OPTIX"
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples, s.cycles.use_adaptive_sampling = "GPU", samples, True
    s.cycles.use_denoising, s.cycles.denoiser = True, "OPTIX"
    s.render.use_persistent_data = True
    s.render.use_compositing = False
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *SIZE[kind], scale
    s.render.image_settings.file_format = "PNG"
    return cam


def pose(parts, cam, kind, t):
    drift, leave, near = t, ease(.30, .92, t), ease(.28, .90, t)
    for part, obs in parts.items():
        place, turn, more, away = PLACES[kind][part]
        at, angle = Vector(place), Vector(turn)
        if part == "cpu":
            end, end_turn = (Vector(v) for v in CPU_END[kind])
            at, angle = at.lerp(end, near), angle.lerp(end_turn, near)
        else:
            at = at + Vector(away) * leave
            angle = angle + Vector(more) * drift
        base = Matrix.Translation(at) @ turned(angle)
        for ob, m in obs:
            lift = LID.get(ob.name, 0) * ease(.72, 1, t)
            ob.matrix_world = base @ Matrix.Translation((0, 0, lift)) @ m
            if "rotor" in ob.name:
                ob.matrix_world = ob.matrix_world @ Matrix.Rotation(-6 * t, 4, "Z")
            ob.hide_render = part != "cpu" and leave > .999
    for name, (_pos, _size, _colour, watts, end) in LAMPS.items():
        bpy.data.lights[name].energy = watts * (1 + (end - 1) * near)
    chip = CPU_END[kind][0][2]
    d = cam.data.dof
    d.focus_distance = (FAR - .02) * (1 - near) + (FAR - chip) * near
    d.aperture_fstop = 5.6 + 8 * near


def main():
    out, kind, scale, samples, todo = sys.argv[sys.argv.index("--") + 1:]
    s = bpy.context.scene
    parts = collect()
    cam = setup(kind, int(scale), int(samples))
    os.makedirs(out, exist_ok=True)
    for f in frames(todo):
        s.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(s.render.filepath):
            continue
        pose(parts, cam, kind, f / (COUNT - 1))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
