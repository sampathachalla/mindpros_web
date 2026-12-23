"""LCG01_P02-C02_S01 Operating philosophy: the socket opens, the processor lifts, three close looks (Clarity, Fit, Continuity), it locks again,
the pump comes down and a blue light runs out along the board.
  blender -b --factory-startup -P philosophy_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES [--save FILE]
  blender -b --factory-startup -P philosophy_s01.py -- --check       clearance of the moving parts
Starts on the last picture of the Company introduction (company_s01.py at t = 1).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [L + r"\_Group\03_Assembly\Scripts", L + r"\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts",
                L + r"\P02-C01_Company_Introduction\05_Scenes\S01_Company_Introduction\03_Blender\Scripts"]
import core_set as K
import hero_s01 as H
import company_s01 as C

COUNT = 180
ease = H.ease
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *C.KEYS[-1][1:]),
    (0.17, (0, 6, 27), 300, -36, 14, 70, -.18, (0, -8, 8), 11, .95),
    (0.25, (0, 0, 3), 215, -27, 33, 84, -.21, (0, -2, 0), 14, .95),     # Clarity: the gold contacts
    (0.38, (0, 0, 3), 207, -23, 35, 84, -.21, (0, -2, 0), 14, .95),
    (0.46, (-10, -12, 3), 185, -44, 30, 84, -.20, (-14, -20, 3), 18, .95),   # Fit: frame, opening, keys
    (0.59, (-10, -12, 3), 178, -49, 31, 84, -.20, (-14, -20, 3), 18, .95),
    (0.70, (5, 2, 18), 285, -33, 22, 72, -.18, (4, -12, 10), 11, .95),       # Continuity: close and lock
    (0.85, (8, 2, 8), 262, -26, 27, 74, -.19, (20, -10, 4), 11, .95),
    (1.00, (4, 4, 34), 470, -20, 26, 60, -.17, (0, -20, 40), 11, 1),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
CPU = ("HW-001__lid", "HW-001__tim", "HW-001__die", "HW-001__substrate")
MOVING = CPU + ("HW-002__load_plate", "HW-002__lever")
BLUE = (.10, .42, 1)
# The pins of the two halves lean opposite ways, so each half shines from its own light direction (measured, 24 directions).
BACK, FRONT = Vector((-45, -26, 30)), Vector((10, 28, 52))
GLINTS = [((-15, 15), (2, 4), BACK), ((15, 14), (5, 5), BACK), ((13, -15), (4, -4), FRONT)]      # start, end (mm on the contacts), light
CARDS = [c for c in H.CARDS if c[1] == "rise"] + [
    ("sock_back", "sock", (60, 330, 190), (0, 0, 20), (300, 40), 1.3, (.75, .87, 1), .07),
    ("sock_low", "sock", (-230, -60, 26), (0, 0, 30), (30, 240), .9, (1, .97, .93), .05),
    ("sock_right", "sock", (260, -90, 90), (0, 0, 20), (24, 260), .8, (.5, .72, 1), .06),
    ("sock_under", "sock", (10, -150, 12), (0, 0, 44), (90, 20), .12, (1, .97, .93), .05),
    ("fit_edge", "fit", (-60, 210, 110), (-15, -15, 2), (150, 26), 1.5, (1, .97, .93), .05),
    ("fit_side", "fit", (-220, -40, 60), (-20, -20, 2), (20, 200), .8, (.75, .87, 1), .05),
    ("gold_front", "gold", (40, -210, 120), (0, -8, 0), (120, 40), .2, (1, .95, .88), 0),
    ("gold_top", "gold", (35, 90, 170), (0, -10, 0), (70, 50), .45, (1, .93, .84), 0),
]


def level(group, t):
    if group == "rise":
        return .78 * (1 - ease(0, .13, t)) + 1.0 * ease(.86, .95, t)
    if group == "fit":
        return ease(.40, .48, t) * (1 - ease(.60, .68, t))
    if group == "gold":
        return ease(.17, .25, t) * (1 - ease(.64, .71, t))
    return ease(0, .13, t) * (1 - .5 * ease(.73, .80, t)) * (1 - ease(.84, .94, t))


def lever(t):
    return ease(.01, .09, t) * (1 - ease(.78, .85, t))


def plate(t):
    return ease(.05, .135, t) * (1 - ease(.71, .785, t))


def cpu(t):
    return 42 * ease(.10, .185, t) * (1 - ease(.62, .715, t))


def pump(t):
    return 200 * (1 - ease(.86, .955, t))


def moved(n, r, t):
    if n in CPU:
        return Matrix.Translation((0, 0, cpu(t) / 1000)) @ r
    if n == "HW-002__load_plate":
        return r @ Matrix.Rotation(math.radians(-112 * plate(t)), 4, "X")
    if n == "HW-002__lever":              # pushed out from under its hook, then turned
        out = 2.2 * min(1, lever(t) / .06)
        return Matrix.Translation((out / 1000, 0, 0)) @ r @ Matrix.Rotation(math.radians(-118 * max(0, (lever(t) - .06) / .94)), 4, "X")
    if n.startswith("HW-008_pump"):
        return Matrix.Translation((0, 0, pump(t) / 1000)) @ r
    return r


def check(P):
    dg = bpy.context.evaluated_depsgraph_get()

    def tree(o, m):
        me = o.evaluated_get(dg).to_mesh()
        return BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]) if me.polygons else None
    mesh = {n: v for n, v in P.items() if v[0].type == "MESH"}
    move = [n for n in mesh if n in MOVING or n.startswith("HW-008_pump")]
    still = {n: tree(*v) for n, v in mesh.items() if n not in move}
    last = None
    for f in range(0, COUNT):
        t = f / (COUNT - 1)
        T = {n: tree(mesh[n][0], moved(n, mesh[n][1], t)) for n in move}
        same = lambda a, b: (a in CPU and b in CPU) or (a.startswith("HW-008") and b.startswith("HW-008"))
        hits = sorted({f"{n[8:]}x{m[8:]}" for n in move for m, b in [*still.items(), *((m, b) for m, b in T.items() if m > n and not same(n, m))] if T[n] and b and T[n].overlap(b)})
        if hits != last:
            print("CHECK", f, f"lever {lever(t):.2f} plate {plate(t):.2f} cpu {cpu(t):.1f} pump {pump(t):.0f}", hits or "clear")
            last = hits


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = K.parts()
    if "--check" in A:
        return check(P)
    save = None
    if "--save" in A:
        i = A.index("--save")
        save = A[i + 1]
        del A[i:i + 2]
    out, kind, scale, samples, todo = A[0], A[1], int(A[2]), int(A[3]), H.frames(A[4])
    os.makedirs(out, exist_ok=True)
    S = bpy.context.scene
    K.world()
    hero, rest = K.light_groups(P)
    gold = bpy.data.collections.new("LL_Contacts")
    gold.objects.link(P["HW-002__contacts"][0])
    lights = [(K.card(n, gold if grp == "gold" else hero, pos, aim, size, col), K.card(n + "_rest", rest, pos, aim, size, col), grp, w, share)
              for n, grp, pos, aim, size, w, col, share in CARDS]
    for a, _b, grp, *_c in lights:
        if grp == "gold":
            a.light_linking.blocker_collection = gold
    spots = []
    for i in range(len(GLINTS)):
        d = bpy.data.lights.new(f"glint_{i + 1}", "SPOT")
        d.spot_size, d.spot_blend, d.shadow_soft_size, d.color = math.radians(6), 1, .001, (.35, .68, 1)
        o = bpy.data.objects.new(d.name, d)
        o.light_linking.receiver_collection = o.light_linking.blocker_collection = gold      # not shaded by the open plate
        S.collection.objects.link(o)
        spots.append(o)
    pulse = K.card("pulse", rest, (0, 0, 14), (0, 0, 0), (16, 70), BLUE)
    cam = bpy.data.objects.new("CAM_PHILOSOPHY", bpy.data.cameras.new("CAM_PHILOSOPHY"))
    S.collection.objects.link(cam)
    S.camera = cam
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1

    def pose(t):
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.clip_start, d.clip_end, d.dof.use_dof = .002, 20, True
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        for n, (o, r) in P.items():
            if n in MOVING or n.startswith("HW-008_pump"):
                o.matrix_world = moved(n, r, t)
            if n.startswith("HW-008_pump") and "mp_glow" in o:
                o["mp_glow"] = .15 + .85 * ease(.86, .96, t)
                o.update_tag()
        for a, b, grp, watts, share in lights:
            k = level(grp, t)
            a.data.energy, b.data.energy = watts * k, watts * k * share
            a.hide_render = b.hide_render = k < .001
        meet = ease(.23, .345, t)
        for o, ((x, y), (u, v2), lit) in zip(spots, GLINTS):
            q = Vector((x + (u - x) * meet, y + (v2 - y) * meet, 0))
            p = q + lit          # the light travels with its glint, so the pins answer all the way
            o.location, o.rotation_euler = K.SEAT + p / 1000, (q - p).to_track_quat("-Z", "Y").to_euler()
            o.data.energy = (.24 if lit is BACK else .8) * ease(.20, .24, t) * (1 - ease(.40, .47, t))
            o.hide_render = o.data.energy < .0005
        run = ease(.95, 1.0, t)
        K.place_card(pulse, (30 + 85 * run, -4, 16), (30 + 85 * run, -4, 0))
        pulse.data.energy = .05 * ease(.945, .965, t)
        pulse.hide_render = pulse.data.energy < .0005

    for f in todo:
        path = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(path):
            continue
        pose(f / (COUNT - 1))
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
    if save:
        for f in range(COUNT):            # real keyframes, so the file plays in the viewport
            pose(f / (COUNT - 1))
            for n, (o, _r) in P.items():
                if n in MOVING or n.startswith("HW-008_pump"):
                    o.keyframe_insert("location", frame=f)
                    o.keyframe_insert("rotation_euler", frame=f)
                    if "mp_glow" in o:
                        o.keyframe_insert('["mp_glow"]', frame=f)
            for o in [l for x in lights for l in x[:2]] + spots + [pulse]:
                o.data.keyframe_insert("energy", frame=f)
                o.keyframe_insert("hide_render", frame=f)
            for o in spots + [pulse, cam]:
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
            for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
                cam.data.keyframe_insert(q, frame=f)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=save, relative_remap=True)
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
