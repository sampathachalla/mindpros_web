"""Draft pictures -> one small MP4 to look at, with Blender's own encoder (FFmpeg is not installed).
blender -b --factory-startup --python-exit-code 3 -P preview_video.py -- PICTURE_DIR OUT.mp4 PICTURES_PER_SECOND"""
import sys
from pathlib import Path

import bpy

src, out, fps = sys.argv[sys.argv.index("--") + 1:]
if Path(out).exists():
    sys.exit(f"ERROR refusing to overwrite {out}")
fs = sorted(Path(src).glob("f_*.png"))
S = bpy.context.scene
ed = S.sequence_editor_create()
st = ed.strips.new_image("film", str(fs[0]), 1, 1)
for f in fs[1:]:
    st.elements.append(f.name)
st.frame_final_duration = len(fs)
r = S.render
r.resolution_x, r.resolution_y = st.elements[0].orig_width or 1280, st.elements[0].orig_height or 720
r.resolution_percentage, r.fps = 100, int(fps)
S.frame_start, S.frame_end = 1, len(fs)
S.view_settings.view_transform = "Standard"                           # the pictures already carry the film look
if hasattr(r.image_settings, "media_type"):
    r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
r.filepath, r.use_file_extension = out, False
bpy.ops.render.render(animation=True)
print("VIDEO", len(fs), "pictures", round(Path(out).stat().st_size / 1e6, 2), "MB")
