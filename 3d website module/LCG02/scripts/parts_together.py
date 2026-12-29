"""LCG02 closing film: the parts of the opening film (LCG01/scripts/parts_apart.py), hanging in the same places,
fly together. The case comes out of the dark, each part goes to its real place, then the light of the PC comes on.

  blender -b <MW_P00_Master.blend> --factory-startup -P parts_together.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES
FRAMES: "0,20,40" or "0-149". Existing pictures are kept. The desk file is only read, never saved.
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "LCG01", "scripts"))
import parts_apart as A  # noqa: E402

COUNT = 150
MIDDLE = Vector((.705, .075, .985))                # of the case, on the desk
PLACE = {"desktop": ((.235, -.012, -.12), (9, -26, 0)), "mobile": ((0, .235, -.75), (9, -26, 0))}
FRONT, RISE = Vector((-1, 0, 0)), Vector((-.8, 0, -.6))  # on the desk: out of the open side; from inside, up to the roof
GLASS = ("AST_002_case_left_glass", "AST_002_case_front_glass", "AST_002_case_corner_glass")
ON = (.86, .97)                                    # the light comes on

A.PARTS["board"] = (("HW-002__", "HW-005", "AST_002_m2_1", "AST_002_mb_screws"), ())
# parts that are not in the opening film: how their names start, where they come from (in front of the camera)
MORE = {
    "case": (("AST_002_",), (0, .1, -7)),
    "tubes": (("HW-008T__",), (-.5, .5, 1.6)),
    "cables": (("HW-015_in_pc__",), (.9, -.9, 1.2)),
    **{f"fan_{n}": ((f"HW-007__{n}",), (.3 * n - .6, 1.0, 1.1)) for n in (0, 2, 3, 4, 5)},
}
# part: leaves its place, is home, the side it comes in from
MOVES = {
    "power": (.03, .25, FRONT), "case": (.08, .40, None), "board": (.28, .46, FRONT), "cpu": (.38, .54, FRONT),
    "ram_a": (.44, .59, FRONT), "ram_b": (.48, .63, FRONT), "radiator": (.42, .60, RISE),
    "fan_0": (.50, .66, RISE), "fan": (.52, .68, RISE), "fan_2": (.54, .70, RISE), "fan_3": (.52, .67, FRONT), "fan_4": (.54, .69, FRONT), "fan_5": (.56, .71, FRONT),
    "pump": (.58, .75, FRONT), "tubes": (.62, .77, FRONT), "card": (.64, .82, FRONT), "cables": (.72, .86, FRONT),
}
BRIGHT = 2.6                                       # the light in the PC, times that on the desk
ROUND = .34                                        # metres in front of its place from which a part turns in
DIMMED = {"back": .55, "left": .5, "right": .55, "front": .35, "low": .8}


def copy_number(name):
    return int(name[-3:]) if name[-4:-3] == "." and name[-3:].isdigit() else 0


def stiffen():
    """The hoses hang on helpers that stay on the desk: as plain meshes they keep their shape on the way."""
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in [o for o in bpy.context.scene.objects if o.name.startswith("HW-008T__tube_")]:
        mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        plain = bpy.data.objects.new(ob.name + "_plain", mesh)
        bpy.context.scene.collection.objects.link(plain)
        plain.matrix_world = ob.matrix_world.copy()
        ob.hide_render = True
    bpy.context.view_layer.update()


def collect():
    """The floating parts, and for every object its matrix on the desk."""
    s = bpy.context.scene
    at_home = {ob.name: ob.matrix_world.copy() for ob in s.objects}
    shown = {ob.name for ob in s.objects if ob.type in ("MESH", "CURVE") and not ob.hide_render}
    lights = [ob for ob in s.objects if ob.type == "LIGHT" and ob.name.startswith("LGT_PC_")]
    parts = A.collect()
    used = {ob.name for obs in parts.values() for ob, _m in obs}
    for part, (starts, _from) in MORE.items():
        obs = []
        for ob in s.objects:
            if ob.name not in shown or ob.name in used or ob.name in GLASS:
                continue
            fan = part.startswith("fan_")
            if ob.name.startswith("HW-007__") and fan and copy_number(ob.name) == int(part[4:]) or not fan and ob.name.startswith(starts):
                obs.append(ob)
        for ob in obs:
            used.add(ob.name)
            ob.hide_render = False
            ob.animation_data_clear()
            for c in list(ob.constraints):
                ob.constraints.remove(c)
            ob.parent = None
        parts[part] = [(ob, None) for ob in obs]
        print("PART", part, len(obs))
    for ob in lights:
        ob.parent, ob.hide_render = None, False
    return parts, at_home, lights


def glowing():
    """[(input, its strength)] of the light strips and the screen of the case."""
    out = []
    for m in bpy.data.materials:
        if not m.node_tree or not m.name.startswith(("MP2_LED", "MP2_Power_LED", "MP_Tower_Corner")):
            continue
        for n in list(m.node_tree.nodes):
            i = n.inputs.get("Emission Strength") or (n.inputs.get("Strength") if n.type == "EMISSION" else None)
            if i and i.is_linked:                  # a dimmer between the strength and what sets it
                dim = m.node_tree.nodes.new("ShaderNodeMath")
                dim.operation = "MULTIPLY"
                m.node_tree.links.new(i.links[0].from_socket, dim.inputs[0])
                m.node_tree.links.new(dim.outputs[0], i)
                i = dim.inputs[1]
                i.default_value = 1
            if i and i.default_value:
                out.append((i, i.default_value))
                print("GLOW", m.name, round(i.default_value, 2))
    return out


def main():
    out, kind, scale, samples, todo = sys.argv[sys.argv.index("--") + 1:]
    s = bpy.context.scene
    stiffen()
    parts, at_home, lights = collect()
    watts = {ob.name: ob.data.energy for ob in lights}
    glow = glowing()
    cam = A.setup(kind, int(scale), int(samples))
    lit = bpy.data.collections.new("LL_Studio")    # the studio lights leave the screen of the case dark: no glare
    for obs in parts.values():
        for ob, _m in obs:
            if "orner_" not in ob.name and "corner" not in ob.name:
                lit.objects.link(ob)
    for name in A.LAMPS:
        bpy.data.objects[name].light_linking.receiver_collection = lit
    place, turn = PLACE[kind]
    together = Matrix.Translation(place) @ A.turned(turn) @ A.SEEN @ Matrix.Translation(-MIDDLE)
    for ob in lights:
        ob.matrix_world = together @ at_home[ob.name]
    # each part turns round its own middle
    middle = {}
    for part, obs in parts.items():
        corners = [at_home[ob.name] @ Vector(c) for ob, _m in obs for c in ob.bound_box]
        middle[part] = Vector([(min(c[i] for c in corners) + max(c[i] for c in corners)) / 2 for i in range(3)])
    os.makedirs(out, exist_ok=True)
    for f in A.frames(todo):
        s.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(s.render.filepath):
            continue
        t = f / (COUNT - 1)
        for part, obs in parts.items():
            a, b, side = MOVES[part]
            u = A.ease(a, b, t)
            home = together @ Matrix.Translation(middle[part])
            end, q1 = home.translation, home.to_quaternion()
            if part in A.PARTS:
                at, angle, more, _away = A.PLACES[kind][part]
                start = Vector(at)
                q0 = (A.turned(Vector(angle) + Vector(more) * t) @ A.SEEN).to_quaternion()
            else:
                start = Vector(MORE[part][1]) if part != "case" else end + Vector(MORE[part][1])
                q0 = q1 if part in ("case", "cables", "tubes") else (A.turned((50, 40, 30)) @ A.SEEN).to_quaternion()
            by = end + (together.to_3x3() @ side) * ROUND if side else end.lerp(start, .5)
            pos = start * (1 - u) ** 2 + by * 2 * u * (1 - u) + end * u ** 2
            turned = q0.slerp(q1, A.ease(0, .8, u))
            base = Matrix.Translation(pos) @ turned.to_matrix().to_4x4() @ Matrix.Translation(-middle[part])
            for ob, _m in obs:
                ob.matrix_world = base @ at_home[ob.name]
                if "rotor" in ob.name:
                    ob.matrix_world = ob.matrix_world @ Matrix.Rotation(-6 * t - 14 * max(0, t - ON[0]), 4, "Z")
                ob.hide_render = part not in A.PARTS and u <= 0
        on = A.ease(*ON, t)
        for ob in lights:
            ob.data.energy = watts[ob.name] * BRIGHT * on
        for i, strength in glow:
            i.default_value = strength * (.02 + .98 * on)
        for name, (_pos, _size, _colour, power, _end) in A.LAMPS.items():
            bpy.data.lights[name].energy = power * (1 + (DIMMED[name] - 1) * A.ease(.55, .95, t))
        near = A.ease(.1, .6, t)
        d = cam.data.dof
        d.focus_distance = (A.FAR - .02) * (1 - near) + (A.FAR - place[2] - .06) * near
        d.aperture_fstop = 5.6 + 8 * near
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
