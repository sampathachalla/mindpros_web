"""LCG01_P02-C01_S01 Company introduction: down to the processor edge, the layers rise into a stack, six chip areas light up, the layers close.
  blender -b --factory-startup -P company_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES [--save FILE]
  blender -b --factory-startup -P company_s01.py -- --check          clearance of the moving layers
Starts on the last picture of the Hero (hero_s01.py at t = 1). Frames, easing and curves come from hero_s01.py.
"""
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [L + r"\_Group\03_Assembly\Scripts", L + r"\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts"]
import core_set as K
import hero_s01 as H

COUNT = 150
ease = H.ease
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *H.KEYS[-1][1:], .84),
    (0.20, (0, 0, 8), 250, -24, 15, 80, -.22, (0, -16, 5), 14, .84),
    (0.47, (0, 0, 72), 545, -20, 17, 60, -.17, (0, -14, 55), 11, 1),
    (0.58, (0, 0, 35), 212, -25, 36, 88, -.20, (0, -1, 38), 11, .84),
    (0.86, (0, 0, 35), 200, -21, 38, 88, -.20, (0, -1, 38), 11, .84),
    (1.00, (0, 4, 16), 330, -32, 20, 74, -.19, (0, -10, 8), 11, .95),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
PLATE = ("HW-002__load_plate", "HW-002__lever")
# object: height in the stack, start of the rise, height while the camera is on the chip, end of closing
LAYERS = {"HW-001__lid": (60, .25, 132, .95), "HW-001__tim": (48, .27, 108, .94), "HW-001__die": (37, .29, 37, .93), "HW-001__substrate": (24, .31, 24, .92)}
SETTLE, NEAR, FAR = .46, .47, .57       # all layers settle together; lid, sheet and pump then clear the view
CLOSE = .85
ZONES = [.57 + .045 * i for i in range(6)]
CARDS = [c for c in H.CARDS] + [
    ("chip_back", "chip", (-160, 250, 82), (0, 0, 32), (240, 30), 1.1, (.6, .8, 1), .15),
    ("chip_glint", "chip", (40, 230, 202), (0, 0, 26), (30, 120), .28, (1, .97, .93), .12),
    ("chip_side", "chip", (-240, -40, 82), (0, 0, 32), (26, 200), 1.0, (1, .97, .93), .12),
    ("chip_right", "chip", (220, -40, 62), (0, 0, 32), (26, 200), .9, (.5, .72, 1), .12),
]


def level(group, t):
    if group == "rise":
        return .03 + .97 * ease(.08, .30, t) * (1 - ease(.46, .57, t)) + .75 * ease(.84, .95, t)
    if group == "chip":
        return ease(.46, .57, t) * (1 - ease(.84, .95, t))
    return 1 - ease(.04, .24, t)


def height(n, t):
    if n.startswith("HW-008_pump"):
        return 88 + 112 * ease(NEAR, FAR, t)
    h, start, near, end = LAYERS[n]
    return (h * ease(start, SETTLE, t) + (near - h) * ease(NEAR, FAR, t)) * (1 - ease(CLOSE, end, t))


def plate(t):
    """The closed load plate holds the lid down, so it fades out before the layers rise and back when they are home."""
    return 1 - ease(.16, .245, t) + ease(.952, .99, t)


def zone(i, t):
    a = ZONES[i]
    return (.95 * ease(a, a + .03, t) - .6 * ease(a + .045, a + .08, t)) * (1 - ease(CLOSE, .92, t))


def fader(m):
    m = m.copy()
    N, Lk = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    src = out.inputs["Surface"].links[0].from_socket
    mix, clear, a = N.new("ShaderNodeMixShader"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeAttribute")
    a.attribute_type, a.attribute_name = "OBJECT", "fade"
    Lk.new(a.outputs["Fac"], mix.inputs[0])
    Lk.new(clear.outputs[0], mix.inputs[1])
    Lk.new(src, mix.inputs[2])
    Lk.new(mix.outputs[0], out.inputs["Surface"])
    return m


def check(P):
    dg = bpy.context.evaluated_depsgraph_get()

    def tree(o, m):
        me = o.evaluated_get(dg).to_mesh()
        return BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]) if me.polygons else None
    mesh = {n: v for n, v in P.items() if v[0].type == "MESH"}
    move = [n for n in mesh if n in LAYERS or n.startswith("HW-008_pump")]
    still = {n: tree(*v) for n, v in mesh.items() if n not in move}
    for f in range(0, COUNT, 3):
        t = f / (COUNT - 1)
        T = {n: tree(mesh[n][0], Matrix.Translation((0, 0, height(n, t) / 1000)) @ mesh[n][1]) for n in move}
        hits = set()
        for n in move:
            for m, b in list(still.items()) + [(m, b) for m, b in T.items() if m > n and not (m.startswith("HW-008") and n.startswith("HW-008"))]:
                if m in PLATE and plate(t) < .02:
                    continue
                if T[n] and b and T[n].overlap(b):
                    hits.add(f"{n}x{m}")
        print("CHECK", f, {k[7:]: round(height(k, t), 1) for k in LAYERS}, "plate", round(plate(t), 2), sorted(hits) or "clear")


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
    lights = [(K.card(n, hero, pos, aim, size, col), K.card(n + "_rest", rest, pos, aim, size, col), grp, w, share)
              for n, grp, pos, aim, size, w, col, share in CARDS]
    for x in lights:                      # the light strip rests where the Hero left it
        if x[2] == "sweep":
            for o in x[:2]:
                K.place_card(o, (74, 150, 118), (8, 6, 5))
    for n in PLATE:
        for sl in P[n][0].material_slots:
            m = fader(sl.material)
            sl.link = "OBJECT"
            sl.material = m
    cam = bpy.data.objects.new("CAM_COMPANY", bpy.data.cameras.new("CAM_COMPANY"))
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
            if n in LAYERS or n.startswith("HW-008_pump"):
                o.matrix_world = Matrix.Translation((0, 0, height(n, t) / 1000)) @ r
            if n.startswith("HW-008_pump") and "mp_glow" in o:
                o["mp_glow"] = .15 + .7 * ease(.18, .36, t) * (1 - ease(.46, .56, t))
            if n in PLATE:
                o["fade"] = float(plate(t))
                o.hide_render = plate(t) < .002
            for g in [g for g in o.keys() if g.startswith("glow_")]:
                o[g] = float(zone(int(g[-1]) - 1, t))
            o.update_tag()
        for a, b, grp, watts, share in lights:
            k = level(grp, t)
            a.data.energy, b.data.energy = watts * k, watts * k * share
            a.hide_render = b.hide_render = k < .001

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
                if n in LAYERS or n.startswith("HW-008_pump"):
                    o.keyframe_insert("location", frame=f)
                for g in [g for g in o.keys() if g in ("mp_glow", "fade") or g.startswith("glow_")]:
                    o.keyframe_insert(f'["{g}"]', frame=f)
                if n in PLATE:
                    o.keyframe_insert("hide_render", frame=f)
            for x in lights:
                for o in x[:2]:
                    o.data.keyframe_insert("energy", frame=f)
                    o.keyframe_insert("hide_render", frame=f)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
                cam.data.keyframe_insert(q, frame=f)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=save, relative_remap=True)
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main()
