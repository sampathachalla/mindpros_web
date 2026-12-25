"""Contact sheet of finished pictures. python strip.py OUT.jpg STEP A-B [A-B ...]   (story seconds; STEP in pictures)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
SRC = Path(__file__).resolve().parents[1] / "Frames24"
out, step, *spans = sys.argv[1:]
files = []
for s in spans:
    a, b = (round(float(v) * 24) for v in s.split("-"))
    files += [p for i in range(a, b, int(step)) if (p := SRC / f"f_{i:05}.png").exists()]
w, h, cols = 384, 216, 5
im = Image.new("RGB", (cols * w, -(-len(files) // cols) * h))
d = ImageDraw.Draw(im)
for n, p in enumerate(files):
    x, y = n % cols * w, n // cols * h
    im.paste(Image.open(p).convert("RGB").resize((w, h)), (x, y))
    d.text((x + 6, y + 4), f"{int(p.stem[2:]) / 24:.1f}", fill=(255, 210, 90))
im.save(out, quality=88)
print(len(files))
