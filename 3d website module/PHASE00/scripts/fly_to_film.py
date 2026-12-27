"""Phase 00: the click on the Codex Micro and the keyboard, as one camera move that ends
exactly on a picture of that section's own film (same camera, light, keys and colours).
fly_to.py renders the other items. The .blend is never saved.
Usage: blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P fly_to_film.py -- codex|keyboard OUT_DIR WIDTH HEIGHT SAMPLES all|N,N
Writes OUT_DIR/<item>/a_0001.png (colours of the desk pictures), b_0001.png (colours of the
film) to _0044 and screens.json. fly_to_film_pack.py turns them into the site's pictures.
"""
import math
import os
import sys
import time

import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_screens  # noqa: E402

COUNT = 44  # picture 0 would be the opening desk picture
CODEX_T = 6.6  # story second of the LCG03 film on which the move ends: the keys are up, the heading is there
LCG = r"F:\mindpros\07_LCG_Production"
FILMS = {
    # item: (script of the film's desk pictures, the line from which it is not needed)
    "codex": (LCG + r"\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts\desk.py", "\nsetup(int(w)"),
    "keyboard": (LCG + r"\LCG09_Connectivity\_Group\03_Assembly\Film\Scripts\desk.py", '\n(HERE / "desk_path.json")'),
}

item, out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:6]
out = os.path.join(out, item)
os.makedirs(out, exist_ok=True)
S = bpy.context.scene
master = bpy.data.objects["CAM_MASTER"]
look0, comp0 = S.view_settings.look, S.render.use_compositing and bool(S.compositing_node_group if hasattr(S, "compositing_node_group") else S.use_nodes)
print("MASTER look", look0, "exposure", S.view_settings.exposure, "compositing", comp0)
hidden = {o.name: o.hide_render for o in bpy.data.objects}

# The film's own scene set-up: its key symbols, lights and cameras.
script, stop = FILMS[item]
source = open(script, encoding="utf-8").read()
assert source.count(stop) == 1, stop
sys.path.insert(0, os.path.dirname(script))
sys.argv = [script, "--", out, "0", w, h, samples]
film = {"__name__": "film_desk", "__file__": script}
exec(compile(source[:source.index(stop)], script, "exec"), film)
for name, state in hidden.items():  # what the desk hides stays hidden: here the whole desk is seen
    if name.startswith(("AST_002", "HW-")):
        bpy.data.objects[name].hide_render = state

cam = S.camera
data = cam.data


def sensor(d):
    return d.sensor_width if d.sensor_fit != "VERTICAL" else d.sensor_height * 16 / 9


if item == "codex":
    film["pose"](CODEX_T)
    bpy.context.view_layer.update()
    end = (cam.location.copy(), cam.rotation_euler.to_quaternion(), sensor(data) / data.lens, data.shift_x, data.shift_y, data.dof.focus_distance, data.dof.aperture_fstop)
    m = master.data
    start = (master.matrix_world.translation.copy(), master.matrix_world.to_quaternion(), sensor(m) / m.lens, m.shift_x, m.shift_y)
    far = (film["ORG"] - start[0]).length


def place(f):
    """Camera (and keys) of picture f."""
    t = f / COUNT
    e = t * t * t * (t * (6 * t - 15) + 10)
    if item == "keyboard":
        v = film["rows"][COUNT - f]
        cam.location, q = Vector(v[0:3]) + film["kb"], Quaternion(v[3:7])
        wide, sx, sy, focus, stop_ = v[7], v[8], v[9], v[10], math.exp(v[11])
    else:
        film["pose"](4.4 + (CODEX_T - 4.4) * max(0, (t - .35) / .65))  # the keys rise on the way in
        mix = lambda a, b: a + (b - a) * e
        cam.location, q = start[0].lerp(end[0], e), start[1].slerp(end[1], e)
        wide, sx, sy, focus, stop_ = mix(start[2], end[2]), mix(start[3], end[3]), mix(start[4], end[4]), mix(far, end[5]), 22 * (end[6] / 22) ** e
    cam.rotation_euler = q.to_euler()
    data.lens, data.shift_x, data.shift_y = sensor(data) / wide, sx, sy
    data.dof.focus_distance, data.dof.aperture_fstop = focus, stop_
    bpy.context.view_layer.update()


import kit as K  # noqa: E402
K.S = S
K.setup(int(w), int(h), int(samples))
S.render.use_compositing = False
look1 = S.view_settings.look
live_screens.turn_off()
frames = range(1, COUNT + 1)
quads = {}
for f in frames:
    place(f)
    quads[f] = live_screens.corners(S, cam)
live_screens.save(os.path.join(out, "screens.json"), quads)
for f in frames if todo == "all" else map(int, todo.split(",")):
    a, b = (os.path.join(out, f"{k}_{f:04d}.png") for k in "ab")
    if os.path.exists(b):
        continue
    t0 = time.time()
    place(f)
    S.view_settings.look = look0
    S.render.filepath = a
    bpy.ops.render.render(write_still=True)
    S.view_settings.look = look1
    bpy.data.images["Render Result"].save_render(b, scene=S)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE")
