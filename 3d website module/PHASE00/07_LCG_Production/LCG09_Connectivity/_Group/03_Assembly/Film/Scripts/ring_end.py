"""The last ring of the office map runs out while the camera stands still (owner, 2026-12-26).
blender -b --factory-startup --python-exit-code 3 -P ring_end.py -- SCRIPTS_DIR OUT_DIR WIDTH HEIGHT SAMPLES NAME,NAME|all
SCRIPTS_DIR: the scripts the film on the website was drawn with. Pictures: f_00330 (only to compare),
ring_01 to ring_10 (story time 22, the ring goes on to its end), f_00331 to f_00335 (the way out, the ring is gone)."""
import os
import sys
import time

scripts, out, w, h, samples, names = sys.argv[sys.argv.index("--") + 1:][:6]
sys.path.insert(0, scripts)
import bpy
import base as B
import world_map

pose = world_map.build()
B.K.S = bpy.context.scene
B.K.setup(int(w), int(h), int(samples))
office = next(c.cell_contents for n, c in zip(pose.__code__.co_freevars, pose.__closure__) if n == "office")
E, T0, SIZE = office[-1]
REST = .4  # what is left of the ring's 1.4 seconds at story time 22

jobs = {"f_00330": (22, 0)}
jobs.update({f"ring_{i:02}": (22, REST * i / 10) for i in range(1, 11)})
jobs.update({f"f_{f:05}": (f / B.FPS, REST) for f in range(331, 336)})
os.makedirs(out, exist_ok=True)
for name in jobs if names == "all" else names.split(","):
    path = os.path.join(out, name + ".png")
    if os.path.exists(path):
        continue
    T, ahead = jobs[name]
    office[-1] = (E, T0 - ahead, SIZE)
    t = time.time()
    pose(T)
    B.K.S.view_settings.exposure = 0
    B.K.S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {name} {time.time() - t:.1f}s", flush=True)
