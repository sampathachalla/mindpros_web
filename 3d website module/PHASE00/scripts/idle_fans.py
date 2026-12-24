"""Phase 00: the fans turn while the camera rests, on the opening desk picture and on the PC overview.

desk      the case fans, one blade distance (7 blades) in 10 pictures
overview  the three fans of the graphics card, one full turn in 30 pictures (picture 96 of enter_pc.py)
Picture 0 is the rest position. The .blend is never saved. idle_fans_publish.py keeps only what moves.
Usage: blender -b <desk.blend> --factory-startup -P idle_fans.py -- desk|overview OUT_DIR WIDTH HEIGHT SAMPLES [phone]
"""
import math
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enter_pc as E  # noqa: E402

LOOPS = {"desk": ("HW-007__rotor", 0, 360 / 7, 10), "overview": ("HW-003_parts__fan_", 96 / 120, 360, 30)}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    mode, out, w, h, samples = a[0], a[1], *(int(v) for v in a[2:5])
    start, t, angle, count = LOOPS[mode]
    s = bpy.context.scene
    cam = bpy.data.objects.new("CAM_IDLE", bpy.data.objects["CAM_MASTER"].data.copy())
    s.collection.objects.link(cam)
    s.camera = cam
    E.set_cam(cam, t, "phone" in a)
    if mode == "desk":
        E.live_screens.turn_off()
        E.K.cycles(w, h, samples)
    else:
        for n in E.GLASS:
            bpy.data.objects[n].hide_render = True
        s.render.use_compositing = False
        E.K.cycles(w, h, samples)
        s.view_settings.look = "AgX - Medium High Contrast"
    fans = [(o, o.matrix_world.copy()) for o in s.objects if o.type == "MESH" and o.name.startswith(start) and "rotor" in o.name]
    print("FANS", len(fans))
    os.makedirs(out, exist_ok=True)
    for f in range(count):
        s.render.filepath = os.path.join(out, f"f_{f:04}.png")
        if os.path.exists(s.render.filepath):
            continue
        for o, m in fans:
            o.matrix_world = m @ Matrix.Rotation(math.radians(-angle * f / count), 4, "Z")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
