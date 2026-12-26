"""blender -b --factory-startup --python-exit-code 3 -P film.py -- WORLD OUT_DIR T1,T2|all|clips WIDTH HEIGHT SAMPLES
WORLD: kb, under, map, pad, press. Pictures are named by story frame (15 per second) and are never drawn twice. T: story seconds."""
import importlib
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import base as B
from base import K, ss

world, out, times, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:6]
STORY = B.json.loads((B.HERE / "story.json").read_text())
pose = importlib.import_module("world_" + world).build()
K.S = bpy.context.scene
K.setup(int(w), int(h), int(samples))
shots = [s for s in STORY["shots"] if s["world"] == world]
JOINS = STORY["joins"]


def draw(path, T, do=None, dark=None):
    t0 = time.time()
    (do or pose)(T)
    d = dark if dark is not None else min((abs(T - j) for j in JOINS), default=9)
    K.S.view_settings.exposure = -7 * (1 - ss(0, .3, d)) if d < .3 else 0
    K.S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {os.path.basename(path)} T {T:.2f} {time.time() - t0:.1f}s", flush=True)


os.makedirs(out, exist_ok=True)
if times == "all":
    for s in shots:
        for f in range(B.math.ceil(s["from"] * B.FPS - 1e-6), B.math.ceil(s["to"] * B.FPS - 1e-6)):
            p = os.path.join(out, f"f_{f:05}.png")
            if not os.path.exists(p):
                draw(p, f / B.FPS)
            elif os.path.getsize(p) == 0:
                draw(p, f / B.FPS)
elif times == "extra":            # press: the five answers (12 pictures each) and the exit without an envelope. kb, pad: the short ways straight to one item
    if world == "press":
        for n in ("name", "email", "phone", "service", "message"):
            for i in range(12):
                p = os.path.join(out, f"{n}_{i:02}.png")
                if not os.path.exists(p):
                    draw(p, 57, lambda T: pose.clip(n, i / 11), 9)
        for i, f in enumerate(range(885, 896)):
            p = os.path.join(out, f"skip_{i:02}.png")
            if not os.path.exists(p):
                draw(p, f / B.FPS, pose.skip)
    if world == "kb":
        for n in (2, 3, 4):
            for i in range(14):
                p = os.path.join(out, f"F{n}_{i:02}.png")
                if not os.path.exists(p):
                    draw(p, 0, lambda T: pose.clip(n, (i + 1) / 14), 9)
else:
    for t in times.split(","):
        draw(os.path.join(out, f"{world}_{float(t):05.2f}.png"), float(t))
