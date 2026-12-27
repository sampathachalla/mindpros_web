"""Still layer of the PC corner screen for the animated version: panels, gauges, dock and names, without the clock,
the date and the sentence. The website writes those live, plus the years and months of experience in two more blocks.

Usage: python phase00_pc_screen_layer.py --out <CAB-001 06_Textures folder> --version 1     (needs Pillow; never overwrites)
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--version", type=int, default=1)
a = ap.parse_args()
OUT = Path(a.out)
W, H, S = 682, 2560, 3
f = OUT / f"AST002_corner_screen_live_layer_v{a.version:03d}.png"
if f.exists():
    raise SystemExit(f"ERROR refusing to overwrite {f}")

shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))             # the calmer top, as in phase00_corner_screen_art.py
d = ImageDraw.Draw(shade)
for y in range(760):
    d.line((0, y, W, y), fill=(0, 0, 0, 255 - int(70 + 185 * max(0, (y - 520) / 240))))
text = Image.open(OUT / "AST002_corner_screen_text_v001.png").convert("RGBA")
for box in ((0, 20, W, 330), (0, 1510, W, 1610)):            # date and clock; the sentence
    text.paste((0, 0, 0, 0), box)
blocks = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))     # years and months, the size of the clock blocks
d = ImageDraw.Draw(blocks)
for x in (129, 347):
    d.rounded_rectangle([v * S for v in (x, 1376, x + 206, 1582)], 30 * S, fill=(0, 62, 255, 255))
full = shade
for lay in (Image.open(OUT / "AST002_corner_screen_icons_v001.png").convert("RGBA"), blocks.resize((W, H), Image.LANCZOS), text):
    full = Image.alpha_composite(full, lay)
full.save(f)
print("saved", f)
