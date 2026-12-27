"""Phase 00: the last pictures of the moves to the webcam and the left monitor, in the set of
their own films, with the camera of fly_to_section.py (cams.json). Files are only read.
Usage: blender -b --factory-startup --python-exit-code 3 -P fly_to_section_film.py -- webcam|monitor-left OUT_DIR WIDTH HEIGHT SAMPLES all|N,N
Writes OUT_DIR/<item>/c_0029.png (webcam: c_0044.png) to the last picture.
"""
import json
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix

FIRST = {"webcam": 44, "monitor-left": 29}  # the first picture that melts into this set (fly_to_section_pack.py)
LCG = r"F:\mindpros\07_LCG_Production"
FILMS = {
    "webcam": (LCG + r"\LCG08_People\_Group\03_Assembly\Film\Scripts\film08.py", "\nA = sys.argv["),
    "monitor-left": (LCG + r"\LCG07_Government\_Group\03_Assembly\Film\Scripts\film07.py", "\nmain()\n"),
}
item, out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:6]
out = Path(out) / item
script, stop = FILMS[item]
source = open(script, encoding="utf-8").read()
assert source.count(stop) == 1, stop
sys.path.insert(0, os.path.dirname(script))
film = {"__name__": "film", "__file__": script}
exec(compile(source[:source.index(stop)], script, "exec"), film)
K = film["K"]
if item == "webcam":
    pose = film["s00"]()
    K.setup(int(w), int(h), int(samples))
    pose(list(json.load(open(out / "cams.json"))["cams"].values())[-1]["T"])
else:
    film["read_objects"]()
    pose = film["build_desk"](Path(script).resolve().parents[1] / "Draft/v001")
    K.setup(int(w), int(h), int(samples))
    bpy.context.scene.cycles.transparent_max_bounces = 24
    pose(0, film["warp"](0))
    T = json.load(open(out / "cams.json"))["cams"]
    T = T[str(len(T))]["T"]
    film["aim"](*film["view_at"](T, film["warp"](T)))
S = bpy.context.scene
cam = S.camera
d = cam.data
bpy.context.view_layer.update()
data = json.load(open(out / "cams.json"))
back = Matrix(data["frame"]).inverted()
COUNT = len(data["cams"])
last = data["cams"][str(COUNT)]
print("OWN CAMERA", [round(v, 4) for v in cam.matrix_world.translation], round(d.lens, 3), round(d.dof.focus_distance, 4), round(d.dof.aperture_fstop, 3))
print("OUR CAMERA", [round(v, 4) for v in (back @ Matrix(last["matrix"])).translation], round(last["lens"], 3), round(last["focus"], 4), round(last["stop"], 3))
for f in range(FIRST[item], COUNT + 1) if todo == "all" else map(int, todo.split(",")):
    path = out / f"c_{f:04d}.png"
    if path.exists():
        continue
    t0 = time.time()
    c = data["cams"][str(f)]
    if item == "monitor-left":
        pose(c["T"], film["warp"](c["T"]))
    else:
        pose(c["T"])
    cam.matrix_world = back @ Matrix(c["matrix"])
    d.sensor_width, d.lens, d.shift_x, d.shift_y = 36, c["lens"], *c["shift"]
    d.dof.focus_distance, d.dof.aperture_fstop = c["focus"], c["stop"]
    S.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", item)
