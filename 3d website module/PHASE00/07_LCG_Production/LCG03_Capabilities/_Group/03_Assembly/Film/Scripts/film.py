"""blender -b --factory-startup --python-exit-code 3 -P film.py -- SHOT OUT_DIR T1,T2|all WIDTH HEIGHT SAMPLES
Pictures are named by story frame (12 per second) and are never drawn twice. The times on the command line are seconds of the shot."""
import importlib
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit as K

shot, out, times, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:6]
build = next(getattr(m, "s" + shot) for m in (importlib.import_module(f[:-3]) for f in sorted(os.listdir(os.path.dirname(os.path.abspath(__file__)))) if f.startswith("scenes_")) if hasattr(m, "s" + shot))
pose = build()
K.setup(int(w), int(h), int(samples))
s = K.STORY["shots"][shot]
start, end = s["from"], s["to"]
if shot == "06":        # the desk leads into the Spark until 187.4
    start, inner = 187.4, pose
    pose = lambda t: inner(t * 10 / 6.6)
if shot == "10D":       # and the last picture draws back
    end = 312
first, last = K.math.ceil(start * K.FPS - 1e-6), K.math.ceil(end * K.FPS - 1e-6)
if times == "anchors":
    import json
    data = {}
    for f in range(first, last):
        pose(f / K.FPS - start)
        data[f] = K.seen([[v * K.MM for v in p] for p in K.ANCHORS])
    with open(os.path.join(out, f"anchors_{shot}.json"), "w") as o:
        json.dump(data, o)
    sys.exit()
frames = [round((start + float(t)) * K.FPS) for t in times.split(",")] if times != "all" else range(first, last)
os.makedirs(out, exist_ok=True)
for f in frames:
    path = os.path.join(out, f"f_{f:05}.png")
    if times == "all" and os.path.exists(path):
        continue
    t0 = time.time()
    pose(f / K.FPS - start)
    K.S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
