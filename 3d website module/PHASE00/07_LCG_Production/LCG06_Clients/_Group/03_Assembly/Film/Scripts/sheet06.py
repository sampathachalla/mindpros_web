"""Puts the six look-test pictures of one version on one sheet. sheet06.py <version> <out.png> [width]"""
import sys
from pathlib import Path
from PIL import Image
d = Path(__file__).resolve().parents[1] / "Stills" / sys.argv[1]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 900
h = w * 9 // 16
s = Image.new("RGB", (w * 2, h * 3))
for i, n in enumerate(("contacts", "m", "hundred", "shield", "acam", "discs")):
    p = d / f"{n}.png"
    if p.exists():
        s.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (i % 2 * w, i // 2 * h))
s.save(sys.argv[2])
