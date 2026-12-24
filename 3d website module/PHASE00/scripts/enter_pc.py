"""Phase 00: one camera move from CAM_MASTER round to the side window of the PC, where the Hero starts.

t = 0 is exactly the desk view, t = 1 exactly the first Hero camera (hero_s01.py). The .blend is never saved.
Two passes with the same camera, blended by join_enter_pc.py:
  desk    the desk's own look, glass in place, monitors dark for the live website content
  inside  the Hero's look: window glass off, only needed near the end
Usage: blender -b <desk.blend> --factory-startup -P enter_pc.py -- desk|inside|check OUT_DIR WIDTH HEIGHT SAMPLES COUNT [0,5,10 or 0-120] [phone]
Pictures are f_0000.png to f_<COUNT - 1>.png; existing ones are kept. phone: upright framing, as the Hero has it. check: only distances, no pictures.
"""
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
LCG01 = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [HERE, LCG01 + r"\_Group\03_Assembly\Scripts", LCG01 + r"\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts"]
import core_set as K  # noqa: E402
import hero_s01 as H  # noqa: E402
import live_screens  # noqa: E402

GLASS = ("AST_002_case_left_glass", "AST_002_case_corner_glass")

s = bpy.context.scene
master = bpy.data.objects["CAM_MASTER"]
base = bpy.data.objects["SET_pump"].matrix_world @ Matrix.Translation(-K.PUMP)
hero = H.cam_at(0)
end = base @ hero["m"]
q1 = end.to_quaternion()
p0, p1 = master.matrix_world.translation.copy(), end.translation.copy()
focus1 = base @ hero["focus"]
aim1 = p1 + q1 @ Vector((0, 0, -1)) * 0.36
up1 = q1 @ Vector((0, 1, 0))

# t, camera, looks at, up, lens, shift x, shift y, focus distance is to the "sharp" point, f-stop
KEYS = [
    (0.00, p0, (p0.x, 0.12, p0.z), (0, 0, 1), master.data.lens, 0, master.data.shift_y, (0.0, 0.0, 1.0), 22),
    (0.50, (0.13, -0.52, 1.06), (0.62, 0.02, 1.00), (0, 0, 1), 30, 0, 0.01, (0.60, 0.0, 1.0), 14),
    (0.76, (0.255, -0.20, 0.985), (0.68, 0.10, 0.985), (-0.05, -0.04, 1), 33, -0.05, 0, (0.70, 0.15, 1.0), 11),
    (1.00, p1, aim1, up1, hero["lens"], hero["shift"], 0, focus1, hero["f"]),
]
FLAT = [(k[0], *k[1], *k[2], *k[3], k[4], k[5], k[6], *k[7], k[8]) for k in KEYS]
TIMES = [k[0] for k in FLAT]


def set_cam(cam, t, phone=False):
    v = [H.curve(TIMES, [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
    pos, aim, up, sharp = (Vector(v[i:i + 3]) for i in (0, 3, 6, 12))
    z = (pos - aim).normalized()
    x = up.cross(z).normalized()
    rot = Matrix((x, z.cross(x), z)).transposed()
    cam.matrix_world = Matrix.Translation(pos) @ rot.to_4x4()
    d = cam.data
    d.lens, d.shift_x, d.shift_y = v[9:12]
    if phone:
        d.shift_x, d.shift_y = 0, -0.17
    d.dof.use_dof, d.dof.focus_object, d.dof.aperture_fstop = True, None, v[15]
    d.dof.focus_distance = max(0.05, (pos - sharp).dot(z))
    d.clip_start, d.clip_end = 0.002, 20
    return pos


def nearest(pos):
    """Closest surface around the camera, from rays in 600 directions."""
    dg, best = bpy.context.evaluated_depsgraph_get(), (9, "")
    for i in range(600):
        z = 1 - 2 * (i + 0.5) / 600
        a, r = i * 2.399963, math.sqrt(1 - z * z)
        hit, loc, _n, _i, ob, _m = s.ray_cast(dg, pos, Vector((r * math.cos(a), r * math.sin(a), z)))
        if hit and (loc - pos).length < best[0]:
            best = ((loc - pos).length, ob.name)
    return best


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    mode, out, w, h, samples, count = a[0], a[1], *(int(v) for v in a[2:6])
    todo = H.frames(a[6]) if len(a) > 6 else range(count)
    cam = bpy.data.objects.new("CAM_ENTER_PC", master.data.copy())
    s.collection.objects.link(cam)
    s.camera = cam
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    err = 0
    set_cam(cam, 1)
    err = max(abs(cam.matrix_world[i][j] - end[i][j]) for i in range(3) for j in range(4))
    set_cam(cam, 0)
    err0 = max(abs(cam.matrix_world[i][j] - master.matrix_world[i][j]) for i in range(3) for j in range(4))
    print(f"ENDS desk {err0:.6f} hero {err:.6f}")
    if mode == "check":
        last = None
        for f in todo:
            pos = set_cam(cam, f / (count - 1))
            d, name = nearest(pos)
            q = cam.matrix_world.to_quaternion()
            step = 0 if last is None else (pos - last[0]).length * 1000
            turn = 0 if last is None else math.degrees(last[1].rotation_difference(q).angle)
            print(f"POS {f:4} {pos.x:.3f} {pos.y:.3f} {pos.z:.3f} step {step:5.1f} mm turn {turn:4.2f} nearest {d * 1000:4.0f} mm {name}")
            last = (pos, q)
        return
    os.makedirs(out, exist_ok=True)
    if mode == "desk":
        live_screens.turn_off()
        K.cycles(w, h, samples)
    else:
        for n in GLASS:
            bpy.data.objects[n].hide_render = True
        s.render.use_compositing = False
        K.cycles(w, h, samples)
        s.view_settings.look = "AgX - Medium High Contrast"
    quads, t0, done = {}, time.time(), 0
    for f in todo:
        set_cam(cam, f / (count - 1), "phone" in a)
        bpy.context.view_layer.update()
        quads[f] = live_screens.corners(s, cam)
        path = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(path):
            continue
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
    if mode == "desk":
        live_screens.save(os.path.join(out, "screens.json"), quads)
    print(f"DONE {mode} {done} pictures in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
