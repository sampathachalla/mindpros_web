"""Phase 00: from the PC sideways across the desk to the Codex Micro, where the capabilities start.

Starts on picture 62 of enter_pc.py (the open PC seen from outside), ends on a three-quarter view of the six lit keys,
left side free for text. One small light travels along the edge of the pad at the end. The .blend is never saved.
Usage: blender -b <desk.blend> --factory-startup -P crossing_s01.py -- OUT_DIR WIDTH HEIGHT SAMPLES COUNT [0-120] [phone]
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enter_pc as E  # noqa: E402

H, K = E.H, E.K
o = [H.curve(E.TIMES, [k[i] for k in E.FLAT], 62 / 120) for i in range(1, len(E.FLAT[0]))]
# t, camera, looks at, up, lens, shift x, focus point, f-stop
KEYS = [
    (0.00, o[0:3], o[3:6], o[6:9], o[9], o[10], o[12:15], o[15]),
    (0.40, (0.17, -0.62, 1.10), (0.24, -0.10, 0.86), (0, 0, 1), 32, -0.03, (0.20, -0.22, 0.79), 11),
    (0.72, (0.00, -0.60, 1.05), (-0.20, -0.23, 0.80), (0, 0, 1), 42, -0.12, (-0.25, -0.24, 0.785), 11),
    (1.00, (-0.115, -0.50, 0.995), (-0.326, -0.232, 0.780), (0, 0, 1), 51, -0.20, (-0.326, -0.236, 0.785), 11),
]
FLAT = [(k[0], *k[1], *k[2], *k[3], k[4], k[5], *k[6], k[7]) for k in KEYS]
SWEEP = (0.80, 0.97)


def set_cam(cam, t, phone):
    v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
    pos, aim, up, sharp = (Vector(v[i:i + 3]) for i in (0, 3, 6, 11))
    z = (pos - aim).normalized()
    x = up.cross(z).normalized()
    cam.matrix_world = Matrix.Translation(pos) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    d = cam.data
    d.lens, d.shift_x, d.shift_y = v[9], v[10], 0
    if phone:
        d.shift_x, d.shift_y = 0, -0.17
    d.clip_start, d.clip_end = 0.002, 20
    d.dof.use_dof, d.dof.focus_object, d.dof.aperture_fstop = True, None, v[14]
    d.dof.focus_distance = max(0.05, (pos - sharp).dot(z))


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out, w, h, samples, count = a[0], *(int(v) for v in a[1:5])
    s = bpy.context.scene
    cam = bpy.data.objects.new("CAM_CROSSING", bpy.data.cameras.new("CAM_CROSSING"))
    s.collection.objects.link(cam)
    s.camera = cam
    light = bpy.data.lights.new("edge_light", "AREA")
    light.shape, light.size, light.size_y, light.color = "RECTANGLE", 0.02, 0.10, (0.35, 0.65, 1)
    edge = bpy.data.objects.new("edge_light", light)
    edge.visible_camera = False
    s.collection.objects.link(edge)
    E.live_screens.turn_off()
    K.cycles(w, h, samples)
    os.makedirs(out, exist_ok=True)
    for f in H.frames(a[5]) if len(a) > 5 else range(count):
        t = f / (count - 1)
        s.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(s.render.filepath):
            continue
        set_cam(cam, t, "phone" in a)
        u = min(1, max(0, (t - SWEEP[0]) / (SWEEP[1] - SWEEP[0])))
        light.energy = 0.55 * math.sin(math.pi * u)
        edge.hide_render = light.energy < 0.001
        p = Vector((-0.43 + 0.21 * u, -0.17, 0.86))
        edge.location, edge.rotation_euler = p, (Vector((-0.40 + 0.15 * u, -0.235, 0.78)) - p).to_track_quat("-Z", "Y").to_euler()
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
