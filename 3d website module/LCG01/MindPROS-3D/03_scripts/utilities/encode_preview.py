"""Join rendered preview frames into an H.264 MP4.

blender -b --factory-startup --python-exit-code 1 --python encode_preview.py -- <frames folder> <first> <last> <output.mp4>
"""
import sys
from pathlib import Path

import bpy

folder, first, last, output = sys.argv[sys.argv.index("--") + 1:]
first, last, output = int(first), int(last), Path(output).resolve()
if output.exists():
    raise SystemExit(f"Refusing to overwrite {output}")
files = [Path(folder).resolve() / f"frame_{f:04d}.png" for f in range(first, last + 1)]
missing = [f.name for f in files if not f.exists()]
if missing:
    raise SystemExit(f"Missing {len(missing)} frames, starting with {missing[0]}")
scene = bpy.context.scene
editor = scene.sequence_editor_create()
strip = editor.strips.new_image("frames", str(files[0]), 1, 1)
for file in files[1:]:
    strip.elements.append(file.name)
strip.frame_final_duration = len(files)
render = scene.render
render.resolution_x, render.resolution_y, render.resolution_percentage, render.fps = 960, 540, 100, 30
scene.view_settings.view_transform = "Standard"  # the frames already have their final colors
scene.frame_start, scene.frame_end = 1, len(files)
if hasattr(render.image_settings, "media_type"):
    render.image_settings.media_type = "VIDEO"
render.image_settings.file_format = "FFMPEG"
render.ffmpeg.format, render.ffmpeg.codec, render.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
render.filepath = str(output)
bpy.ops.render.render(animation=True)
print("ENCODED", output.name, output.stat().st_size, "bytes,", len(files), "frames")