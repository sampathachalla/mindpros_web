"""LCG02_P03-C03_S01 Engagement model (story approved by the owner from the moving sketch, 2026-12-23).
One memory stick tells it. Constraint: the stick waits above its slot, the light arrives and has to stop, the gap is measured. Match: a frame
tries one chip, one group, then the two groups that fit. Carry through: the stick clicks in, the light runs through the chosen groups, fills
the light bar and leaves over the board.
  blender -b --factory-startup -P engagement_s01.py -- --check            clearance of the moving parts
  blender -b --factory-startup -P engagement_s01.py -- --points DIR [N]   point drawings (no rendering), N evenly spaced
  blender -b --factory-startup -P engagement_s01.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P engagement_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of Connected delivery system (delivery_s01.py at t = 1).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG02_Operational_Engine\P01-C02_Connected_Delivery_System"
sys.path.insert(0, L + r"\05_Scenes\S01_Connected_Delivery_System\03_Blender\Scripts")
import delivery_s01 as D

K, H, B, ease, mix, core_points = D.K, D.H, D.B, D.ease, D.mix, D.core_points
COUNT = 240
X = 76.0                                    # the stick stands in slot three
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *D.KEYS[-1][1:]),
    (0.14, (X, -4, 24), 640, 60, 25, 72, -.14, (X, 0, 20), 13, .74),
    (0.21, (X, -4, 26), 600, 63, 22, 72, -.14, (X, 0, 22), 13, .74),
    (0.32, (X, -12, 18), 500, 65, 21, 72, -.14, (X, -20, 12), 14, .74),    # Constraint: the gap
    (0.43, (X, -10, 18), 490, 68, 20, 72, -.14, (X, -20, 14), 14, .74),
    (0.52, (X, -4, 28), 520, 71, 17, 72, -.14, (X, -4, 34), 14, .74),       # Match: the chips
    (0.67, (X, -4, 28), 505, 74, 16, 72, -.14, (X, -4, 34), 14, .74),
    (0.78, (X, -4, 18), 530, 76, 19, 72, -.14, (X, 0, 16), 14, .74),
    (0.93, (80, 0, 14), 650, 79, 23, 72, -.14, (X, 0, 16), 14, .74),        # Carry through: light in and out
    (1.00, (80, 0, 14), 670, 81, 24, 72, -.14, (X, 0, 16), 14, .74),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
VIEWS = (.20, .44, .68, .94)                # where the three steps and the ending begin
LIFT = 15.0
PINS = [-61 + 7 * i for i in range(8)]      # where the light arrives, left half of the slot
OUTS = [9 + 7 * i for i in range(8)]        # where it leaves, right half
CHIP, GROUP, PAIR = (-27.4, -13.4), (-40.6, -13.4), (-40.6, 33.4)          # the measuring frame, along the stick


def seat(t):
    return ease(.70, .765, t)


def lift(t):
    return LIFT * ease(.15, .21, t) * (1 - seat(t))


def cover(t):
    """mm: forward from under the light bar, then up and out of the picture; the same way back at the end"""
    k = ease(.135, .20, t) * (1 - ease(.93, .985, t))
    return 14 * min(1, k / .25), 0, 150 * max(0, (k - .18) / .82) ** 1.3


def card_out(t):
    """The graphics card leaves the way it came."""
    return 0, -520 * ease(.035, .10, t), 45 * ease(.0, .03, t) + 60 * ease(.035, .10, t)


def lines():
    into = [[(90.5 + 1.15 * i, -97, -2.4), (90.5 + 1.15 * i, y, -2.4), (79.5, y, -2.4)] for i, y in enumerate(PINS)]
    out = [[(79.5, y, -2.4), (98.6 - 1.15 * i, y, -2.4), (98.6 - 1.15 * i, 91, -2.4)] for i, y in enumerate(OUTS)]
    return into, out


def bar(name, axis, radius, mat):
    """A thin light rod, 1 mm long along y or z; pose() sets its place and length."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius / 1000, depth=.001)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    if axis == "y":
        o.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return o


def window(axis, a, b):
    """Only between a and b mm along one axis."""
    def f(N, k):
        v = D.place_xyz(N, k)[axis]
        lo = D.math_node(N, k, "MULTIPLY", D.math_node(N, k, "SUBTRACT", v, a), 2, True)
        hi = D.math_node(N, k, "MULTIPLY", D.math_node(N, k, "SUBTRACT", b, v), 2, True)
        return D.math_node(N, k, "MULTIPLY", lo, hi)
    return f


def both(f, g):
    return lambda N, k: D.math_node(N, k, "MULTIPLY", f(N, k), g(N, k))


def build(P):
    S = bpy.context.scene
    before, keyed = D.build(P)
    strong = bpy.data.materials["MP_Light_Line"]
    stick = bpy.data.collections.new("LL_Stick")
    for n, (o, _r) in P.items():
        if n.startswith("RAM2"):
            stick.objects.link(o)
    slots = bpy.data.collections["LL_Memory"]
    rest = bpy.data.collections["LL_Rest"]
    # name, receiver, position, aim, size, watts, colour
    cards = [(K.card(n, c, p, a, s, col), w) for n, c, p, a, s, w, col in (
        ("stick_key", stick, (340, -190, 170), (X, 0, 22), (36, 240), 2.2, (1, .97, .93)),
        ("stick_rim", stick, (-150, 40, 260), (X, 0, 34), (300, 36), 3.6, (.75, .87, 1)),
        ("stick_side", stick, (230, 330, 130), (X, 10, 22), (36, 220), 2.0, (.8, .9, 1)),
        ("slot_low", slots, (300, -120, 160), (80, 0, 0), (30, 240), 2.8, (.8, .9, 1)),
        ("board_low", rest, (260, 120, 260), (100, 0, 0), (60, 360), 1.9, (.75, .87, 1)))]
    click = K.card("click", slots, (130, -4, 60), (X, -4, 5), (14, 130), B.BLUE)
    # the parts of the stick light where the story needs it
    for name, part, f in (("signal_in", "HW_RAM_Trace", both(window("Y", -41, 34), D.line_mask("Z", 4, 14.6))),
                          ("signal_out", "HW_RAM_Trace", D.line_mask("Z", 29.5, 4)),
                          ("bank_2", "HW_RAM_Bank", D.line_mask("Y", -14.2, -39.6))):
        o = P["RAM2__" + name][0]
        D.local(o, part, f)
        o["mp_run"] = 1.0
    a, b = lines()
    into = [B.wire(f"in_{i + 1}", p, .075, strong) for i, p in enumerate(a)]
    out = [B.wire(f"out_{i + 1}", p, .075, strong) for i, p in enumerate(b)]
    frame = [bar(f"frame_{n}", "y" if n in ("low", "high") else "z", .2, strong) for n in ("low", "high", "left", "right")]
    gap = [bar("gap_slot", "y", .2, strong), bar("gap_stick", "y", .2, strong), bar("gap_height", "z", .28, strong)]
    ball = keyed["dots"][0]

    def bead(name, size):
        q = ball.copy()
        q.name = name
        q.animation_data_clear()
        q.scale = (size,) * 3
        S.collection.objects.link(q)
        return q
    wait = [bead(f"wait_{i + 1}", 3.2) for i in range(8)]
    run = [bead(f"flow_{i + 1}", 2.0) for i in range(8)]
    cam = keyed["cam"]
    old_lights = keyed["lights"] + keyed["new_lights"]
    old_lines = keyed["wires"] + keyed["glow"]
    begin = {}

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def put(o, y, z, size, x=X):
        o.location = K.SEAT + Vector((x, y, z)) / 1000
        o.scale = size

    def pose(t, kind="desktop"):
        if begin.get("kind") != kind:
            before(1.0, kind)
            begin.update(kind=kind, lights=[o.data.energy for o in old_lights], lines=[o.color[3] for o in old_lines],
                         glow={n: (o["mp_glow"], o.get("mp_step", 8.0)) for n, (o, _r) in P.items() if "mp_glow" in o})
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        gone = ease(.01, .115, t)                                    # the scene before goes dark
        for o, e in zip(old_lights, begin["lights"]):
            o.data.energy = e * mix(1, .02, gone)
            o.hide_render = o.data.energy < .0005
        for o, e in zip(old_lines, begin["lines"]):
            show(o, e * (1 - ease(.0, .08, t)))
        for o, w in cards:
            o.data.energy = w * ease(.04, .14, t)
            o.hide_render = o.data.energy < .0005
        out_mm, up, c = card_out(t), lift(t), cover(t)
        beat = .9 if t < .80 else mix(.9, .8 + .4 * math.sin((t - .80) * 70) ** 2, ease(.80, .82, t))
        opened, flow, fill = ease(.765, .795, t), ease(.83, .90, t), ease(.815, .88, t)
        for n, (o, r) in P.items():
            if n.startswith("GPU"):
                o.matrix_world = Matrix.Translation(Vector(out_mm) / 1000) @ r
                o.hide_render = o.hide_viewport = t > .105
            if n.startswith("RAM2"):
                q = Vector((0, 0, up)) + (Vector(c) if n.endswith("spreader_front") else Vector())
                o.matrix_world = Matrix.Translation(q / 1000) @ r
            if n.startswith("RAM1"):
                o["mp_fade"] = 1 - ease(.05, .12, t)
                o.hide_render = o.hide_viewport = t > .121
                o.update_tag()
            if "mp_glow" not in o:
                continue
            g, st = begin["glow"][n]
            new = 0.0
            if n == "RAM2__bank_2":                                  # one chip, then the group
                new = beat * ease(.455, .475, t)
                o["mp_run"] = 1.0 if t < .3 else mix(.5, 1, ease(.50, .52, t))
            elif n == "RAM2__bank_3":
                new = beat * ease(.555, .58, t)
            elif n == "RAM2__signal_in":
                new, o["mp_run"] = .8 * ease(.765, .77, t), 1.0 if t < .3 else opened
            elif n == "RAM2__signal_out":
                new, o["mp_run"] = .8 * ease(.81, .815, t), 1.0 if t < .3 else ease(.81, .85, t)
            elif n == "RAM2__light_bar":
                new = .4 * ease(.81, .815, t)
                o["mp_step"] = st if t < .3 else 8 * fill
            o["mp_glow"] = g * (1 - ease(.01, .10, t)) + new
            o.update_tag()
        # 01 the light arrives, stops, and the gap is measured
        for i, o in enumerate(into):
            o.data.bevel_factor_end = max(.001, ease(.225 + .006 * i, .29 + .006 * i, t))
            show(o, .9 * D.LINE * ease(.225, .23, t))
        for i, o in enumerate(wait):
            put(o, PINS[i], 5.6 + .5 * math.sin(t * 62 + i * .8) + 1.5 * opened, (3.2,) * 3)
            show(o, .2 * ease(.285 + .006 * i, .30 + .006 * i, t) * (1 - opened) * (.65 + .35 * abs(math.sin(t * 62))))
        g = ease(.335, .375, t)
        gone2 = 1 - ease(.70, .735, t)
        foot = .3 + up
        put(gap[0], -71 + 69.5 * g, 5.3, (1, max(.01, 139 * g), 1), X + 3.6)
        put(gap[1], -71 + 69.5 * g, foot, (1, max(.01, 139 * g), 1), X + 1)
        put(gap[2], 68.5, (5.3 + foot) / 2, (1, 1, max(.01, foot - 5.3)), X + 1)
        for o, k in zip(gap, (1, 1, ease(.37, .39, t))):
            show(o, D.LINE * .55 * k * ease(.335, .34, t) * gone2)
        # 02 the frame grows from one chip to a group to the pair that fits
        s2, s3 = ease(.495, .52, t), ease(.545, .58, t)
        y0, y1, z0, z1 = mix(CHIP[0], GROUP[0], s2), mix(CHIP[1], PAIR[1], s3), 12.0 + up, 26.8 + up
        put(frame[0], (y0 + y1) / 2, z0, (1, y1 - y0, 1), X + 2.6)
        put(frame[1], (y0 + y1) / 2, z1, (1, y1 - y0, 1), X + 2.6)
        put(frame[2], y0, (z0 + z1) / 2, (1, 1, z1 - z0), X + 2.6)
        put(frame[3], y1, (z0 + z1) / 2, (1, 1, z1 - z0), X + 2.6)
        for o in frame:
            show(o, .6 * D.LINE * ease(.445, .46, t) * (1 - ease(.765, .795, t)))
        # 03 it clicks in, the light goes through and on
        click.data.energy = .22 * ease(.755, .768, t) * (1 - ease(.768, .81, t))
        click.hide_render = click.data.energy < .0005
        for i, o in enumerate(out):
            o.data.bevel_factor_end = max(.001, ease(.84 + .005 * i, .90 + .005 * i, t))
            show(o, .9 * D.LINE * ease(.84, .845, t))
        for i, o in enumerate(run):
            f = (t * 15 + i * .27) % 1
            o.location = K.SEAT + (D.along((a if i % 2 else b)[i], f) + Vector((0, 0, .4))) / 1000
            show(o, .25 * ease(.89, .91, t) * math.sin(math.pi * f))
    keyed = dict(cam=cam, lights=old_lights + [c[0] for c in cards] + [click], lines=old_lines + into + out + wait + run + frame + gap,
                 moving=[o for n, (o, _r) in P.items() if n.startswith(("GPU", "RAM"))], glow=[o for _n, (o, _r) in P.items() if "mp_glow" in o or "mp_fade" in o])
    return pose, keyed


def check(P):
    D.card(P)
    dg = bpy.context.evaluated_depsgraph_get()
    skip = ("vias", "silkscreen", "pads", "traces", "contacts", "small_parts")
    T = {}
    for n, (o, r) in P.items():
        if o.type == "MESH" and not n.endswith(skip) and not n.startswith("GPU"):
            v, f = B.mesh_mm(o, r, dg)
            if f:
                T[n] = (v, f)
    front = "RAM2__spreader_front"

    def hits(names, q, others):
        q = Vector(q)
        out = set()
        for n in names:
            tree = BVHTree.FromPolygons([p + q for p in T[n][0]], T[n][1])
            out |= {f"{n[6:]}x{m}" for m in others if tree.overlap(BVHTree.FromPolygons(*T[m]))}
        return sorted(out) or "clear"
    stick = [n for n in T if n.startswith("RAM2") and n != front]
    world = [n for n in T if not n.startswith("RAM2")]
    for z in (0, 1, 3, 6, 10, 15):
        print("CHECK stick up", z, hits(stick, (0, 0, z), world))
    for i in range(11):
        t = .135 + .065 * i / 10
        c = cover(t)
        print("CHECK cover", [round(x, 1) for x in c], "stick:", hits([front], c, stick), "board:", hits([front], (c[0], 0, c[2] + lift(t)), world))
    for n in ("signal_in", "signal_out", "bank_1", "bank_2", "bank_3"):
        o = P["RAM2__" + n][0]
        for sl in o.material_slots:
            if "RAM_" in sl.material.name:
                e = next(q for q in sl.material.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
                print("LIGHT", n, sl.material.name, [round(x, 2) for x in e.inputs["Emission Color"].default_value[:3]], "driven", e.inputs["Emission Strength"].is_linked, "colour linked", e.inputs["Emission Color"].is_linked)


def points(P, pose, keyed, folder, count=0):
    skip = ("vias", "pads", "chips", "silkscreen", "traces")
    obj = {n: o for n, (o, _r) in P.items() if o.type == "MESH" and not n.endswith(skip) and n != "HW-002__small_parts"}
    C = core_points.cloud(obj)
    grey = {"HW-002__board": 26, "GPU__cover": 100, "HW-008_pump__body": 60, "RAM2__pcb": 45, "RAM2__spreader_front": 120, "RAM2__spreader_back": 70, "HW-002__memory_slots": 85}
    for kind, (w, h) in (("desktop", (960, 540)), ("mobile", (360, 540))):
        for t in [i / (count - 1) for i in range(count)] or (0, .04, .08, .12, .16, .21, .27, .32, .40, .47, .53, .62, .73, .79, .85, .96):
            pose(t, kind)
            bpy.context.view_layer.update()
            layers = []
            for n, p in C.items():
                o = obj[n]
                if o.hide_render:
                    continue
                g = grey.get(n, 60 if n.startswith("RAM2") else 38)
                on = "mp_glow" in o and o["mp_glow"] > .3
                q = np_mask(p, o, n) if on else None
                if on and q is not None:
                    layers += [(p[~q], o.matrix_world, (g, g, g * 1.1)), (p[q], o.matrix_world, (90, 190, 255))]
                else:
                    layers.append((p, o.matrix_world, (90, 190, 255) if on else (g, g, g * 1.1)))
            for o in keyed["lines"]:
                if not o.hide_render:
                    k = .5 + .5 * min(1, o.color[3] / D.LINE)
                    layers.append((core_points.edge_points(o, 160 if o.scale.y > 5 else 40 if o.type == "MESH" and not o.name.startswith(("dot", "run", "wait", "flow")) else 4 if o.type == "MESH" else 160), o.matrix_world, (90 * k, 190 * k, 255 * k)))
            core_points.draw(os.path.join(folder, f"{kind}_{int(t * 1000):04}.png"), keyed["cam"], w, h, layers)


def np_mask(p, o, n):
    """Which points of a partly lit piece are lit (the same rule as its material)."""
    import numpy as np
    w = (p @ np.array(o.matrix_world).T)[:, :3] * 1000 - np.array(K.SEAT) * 1000
    if n == "RAM2__light_bar":
        return np.floor((w[:, 1] + 67.2) / 15.9) < o["mp_step"] - .5
    if n == "RAM2__bank_2":
        return (-14.2 - w[:, 1]) / 25.4 < o["mp_run"] * 1.06
    if n == "RAM2__signal_in":
        return ((w[:, 2] - 4) / 10.6 < o["mp_run"] * 1.06) & (w[:, 1] > -41) & (w[:, 1] < 34)
    if n == "RAM2__signal_out":
        return (29.5 - w[:, 2]) / 25.5 < o["mp_run"] * 1.06
    return None


def save(path, pose, k):
    S = bpy.context.scene
    for f in range(COUNT):
        pose(f / (COUNT - 1))
        for o in k["glow"]:
            for q in ("mp_glow", "mp_step", "mp_run", "mp_fade"):
                if q in o:
                    o.keyframe_insert(f'["{q}"]', frame=f)
        for o in k["lights"]:
            o.data.keyframe_insert("energy", frame=f)
            o.keyframe_insert("hide_render", frame=f)
        for o in k["lines"] + k["moving"]:
            for q in ("location", "scale", "hide_render", "hide_viewport"):
                o.keyframe_insert(q, frame=f)
        for o in k["lines"]:
            o.keyframe_insert("color", frame=f)
            if o.type == "CURVE":
                o.data.keyframe_insert("bevel_factor_end", frame=f)
        for q in ("location", "rotation_euler"):
            k["cam"].keyframe_insert(q, frame=f)
        for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
            k["cam"].data.keyframe_insert(q, frame=f)
    S.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("SAVED", path)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = K.parts()
    B.memory(P)
    if A[0] == "--check":
        return check(P)
    pose, keyed = build(P)
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    if A[0] == "--points":
        return points(P, pose, keyed, *A[1:2], *map(int, A[2:3]))
    kind, scale, samples = (A[1], int(A[2]), int(A[3])) if A[0] != "--save" else ("desktop", 100, 128)
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if A[0] == "--save":
        return save(A[1], pose, keyed)
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
