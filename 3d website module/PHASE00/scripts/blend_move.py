"""Blend a quick-render camera move into its high-quality version, so the light
changes gradually while the camera moves. Both sets come from fly_to.py and share
the same camera at every frame.
Usage: python blend_move.py QUICK_DIR HIGH_QUALITY_DIR OUT_DIR
"""
import glob
import os
import sys

from PIL import Image

quick, high, out = sys.argv[1:4]
files = sorted(glob.glob(os.path.join(high, "frame_*.webp")))
os.makedirs(out, exist_ok=True)
for i, path in enumerate(files, 1):
    t = min(1, i / (len(files) * 0.8))  # fully high quality for the last fifth
    weight = t * t * (3 - 2 * t)
    new = Image.open(path).convert("RGB")
    if weight < 1:
        old = Image.open(os.path.join(quick, os.path.basename(path))).convert("RGB").resize(new.size, Image.LANCZOS)
        new = Image.blend(old, new, weight)
    new.save(os.path.join(out, os.path.basename(path)), quality=88, method=6)
print("DONE", len(files))
