"""The desk and back: the approved master, only read, seen on the way between the seated Phase 00 view and K-CAM-00 (S06C; S00A plays it backwards).
blender -b MASTER.blend --factory-startup --python-exit-code 3 -P desk.py -- OUT_DIR path|all|N1,N2 WIDTH HEIGHT SAMPLES     pictures d_00 (keyboard) to d_44 (desk)"""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
out, todo, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:5]
S = K.S = bpy.context.scene
kb = bpy.data.objects["AST_006_Keyboard"].matrix_world.translation.copy()
m = S.camera
sensor = m.data.sensor_width if m.data.sensor_fit != "VERTICAL" else m.data.sensor_height * 16 / 9
end = (m.matrix_world.translation - kb, m.matrix_world.to_quaternion(), sensor / m.data.lens, m.data.shift_x, m.data.shift_y)
c = bpy.data.objects.new("LCG09", bpy.data.cameras.new("LCG09"))
S.collection.objects.link(c)
S.camera = c
c.data.sensor_width, c.data.sensor_fit, c.data.clip_start, c.data.dof.use_dof = 36, "HORIZONTAL", .01, True
camera([home(0), home(1)])(0, Vector((0, 0, 0)), c)
bpy.context.view_layer.update()
start = (c.location.copy(), c.rotation_euler.to_quaternion(), 36 / c.data.lens, c.data.shift_x, c.data.shift_y)
rows = []
for i in range(45):
    x = i / 44
    k = x * x * x * (x * (6 * x - 15) + 10)
    p = start[0].lerp(end[0], k)
    q = start[1].slerp(end[1], k)
    rows.append([*p, *q, mix(start[2], end[2], k), mix(start[3], end[3], k), mix(start[4], end[4], k), p.length, mix(math.log(11), math.log(40), k)])
(HERE / "desk_path.json").write_text(json.dumps([[round(v, 6) for v in r] for r in rows]))
print("PATH from", [round(v, 3) for v in end[0]], "lens", m.data.lens, "shift", end[3:])
if todo == "path":
    sys.exit()
K.setup(int(w), int(h), int(samples))
S.render.use_compositing = False
os.makedirs(out, exist_ok=True)
for i in range(45) if todo == "all" else map(int, todo.split(",")):
    path = os.path.join(out, f"d_{i:02}.png")
    if todo == "all" and os.path.exists(path):
        continue
    t0 = time.time()
    v = rows[i]
    c.location = Vector(v[0:3]) + kb
    c.rotation_euler = Quaternion(v[3:7]).to_euler()
    c.data.lens, c.data.shift_x, c.data.shift_y = 36 / v[7], v[8], v[9]
    c.data.dof.focus_distance, c.data.dof.aperture_fstop = v[10], math.exp(v[11])
    S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME d_{i:02} {time.time() - t0:.1f}s", flush=True)
