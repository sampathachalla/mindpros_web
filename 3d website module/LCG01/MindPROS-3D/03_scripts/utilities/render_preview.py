"""Render preview images at the file's own preview settings (960 x 540, Eevee). Never saves the scene.

blender -b --factory-startup <file> --python-exit-code 1 --python render_preview.py -- <folder> <frames>

<frames> is a list such as 945,946,990 or a range such as 1-990. Images that already exist are kept, so a stopped run
can be continued. Use a new folder for a new version of the scene.
"""
import sys
import time
from pathlib import Path

import bpy

folder, frames = sys.argv[sys.argv.index("--") + 1:]
wanted = []
for part in frames.split(","):
    a, _, b = part.partition("-")
    wanted += range(int(a), int(b or a) + 1)
scene = bpy.context.scene
scene.render.image_settings.file_format = "PNG"
for frame in wanted:
    path = Path(folder).resolve() / f"frame_{frame:04d}.png"
    if path.exists():
        continue
    began = time.time()
    scene.frame_set(frame)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {frame} {time.time() - began:.1f}s", flush=True)