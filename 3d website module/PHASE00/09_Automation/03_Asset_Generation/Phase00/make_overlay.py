"""Phase 00 comparison images: reference vs preview at the same size.
Writes <stem>_overlay.png (50/50 blend + target boxes green, projected boxes red) and <stem>_side_by_side.png.

usage: python make_overlay.py <reference> <preview.png> <camera_match_report.json> <out_dir> <stem>
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ref_p, prev_p, rep_p, out_dir, stem = sys.argv[1:6]
prev = Image.open(prev_p).convert("RGB")
W, H = prev.size
ref = Image.open(ref_p).convert("RGB").resize((W, H), Image.LANCZOS)
rep = json.loads(Path(rep_p).read_text(encoding="utf-8"))

ov = Image.blend(ref, prev, 0.5)
d = ImageDraw.Draw(ov)


def rect(x0, x1, y0, y1, col):
    d.rectangle([x0 * W / 100, y0 * H / 100, x1 * W / 100, y1 * H / 100], outline=col, width=2)


def dot(x, y, col):
    cx, cy = x * W / 100, y * H / 100
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=col, width=2)


for row in rep["brief_landmarks"]:
    b, p = row.get("brief"), row.get("projected")
    if isinstance(b, dict):
        rect(b["x"][0], b["x"][1], b["y"][0], b["y"][1], (0, 255, 0))
        rect(p["x"][0], p["x"][1], p["y"][0], p["y"][1], (255, 40, 40))
    elif isinstance(b, list):
        dot(b[0], b[1], (0, 255, 0))
        dot(p[0], p[1], (255, 40, 40))
    elif isinstance(b, (int, float)):
        d.line([0, b * H / 100, W, b * H / 100], fill=(0, 255, 0), width=1)
        d.line([0, p * H / 100, W, p * H / 100], fill=(255, 40, 40), width=1)
d.text((8, 8), "green = brief landmark   red = projected proxy", fill=(255, 255, 255))
out = Path(out_dir)
out.mkdir(parents=True, exist_ok=True)
ov.save(out / f"{stem}_overlay.png")
sbs = Image.new("RGB", (W * 2, H))
sbs.paste(ref, (0, 0))
sbs.paste(prev, (W, 0))
sbs.save(out / f"{stem}_side_by_side.png")
print("wrote", out / f"{stem}_overlay.png", out / f"{stem}_side_by_side.png")
