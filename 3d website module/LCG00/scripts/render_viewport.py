"""Renders the LCG00 animation in the Blender viewport and saves one PNG per frame. Never saves the .blend.
blender LCG00_desk_parts_v002.blend -P render_viewport.py -- OUT_FOLDER
Every 4th frame first, then the rest. Frames already in the folder are skipped, so run it again to continue."""
import ctypes
import os
import sys
import time
import traceback
from pathlib import Path

import bpy

OUT = Path(sys.argv[sys.argv.index("--") + 1])
OUT.mkdir(parents=True, exist_ok=True)
S = bpy.context.scene
S.render.image_settings.file_format = "PNG"
frames = list(range(S.frame_start, S.frame_end + 1))
order = frames[::4] + [f for i, f in enumerate(frames) if i % 4]
todo = [f for f in order if not (OUT / f"frame_{f:04d}.png").exists()]


def log(text):
    with open(OUT / "render_log.txt", "a", encoding="utf-8") as h:
        h.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}\n")


def step():
    if not todo:
        log("DONE")
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        return None
    f, t = todo[0], time.time()
    try:
        w, a = next((w, a) for w in bpy.context.window_manager.windows for a in w.screen.areas if a.type == "VIEW_3D")
        sp = a.spaces.active
        sp.region_3d.view_perspective, sp.shading.type = "CAMERA", "RENDERED"
        sp.overlay.show_overlays = sp.show_gizmo = False
        S.frame_set(f)
        part = OUT / "_writing.png"
        S.render.filepath = str(part)
        with bpy.context.temp_override(window=w, area=a, region=next(r for r in a.regions if r.type == "WINDOW")):
            bpy.ops.render.opengl(write_still=True, view_context=True)
        os.replace(part, OUT / f"frame_{f:04d}.png")
    except Exception:
        log(f"STOPPED at frame {f}\n{traceback.format_exc()}")
        return None
    todo.pop(0)
    log(f"frame {f} {time.time() - t:.1f}s left {len(todo)}")
    return .05


ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # the PC does not go to sleep by itself while this runs
log(f"START {len(todo)} frames to do")
bpy.app.timers.register(step, first_interval=3)
