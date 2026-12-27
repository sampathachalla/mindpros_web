"""LCG05: the printed sheets on the desk of the category films (Pillow). python art05.py -> ../Art/*.png
Forms seen from a metre away: rules, fields and lines, no readable words."""
import random
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "Art"
INK, SOFT, BLUE = (38, 44, 56), (150, 156, 166), (52, 112, 190)


def sheet(name, seed, w=920, h=1240):
    r = random.Random(seed)
    im = Image.new("RGB", (w, h), (246, 245, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((70, 70, 128, 128), fill=BLUE)
    d.rectangle((150, 78, 430, 94), fill=INK)
    d.rectangle((150, 108, 340, 118), fill=SOFT)
    d.rectangle((620, 78, 850, 88), fill=SOFT)
    d.line((70, 165, 850, 165), fill=INK, width=4)
    y = 210
    for block in range(3):
        d.rectangle((70, y, 70 + r.randint(200, 330), y + 14), fill=INK)
        y += 42
        for _ in range(r.randint(4, 6)):
            x = 70
            while x < 800:
                n = r.randint(24, 96)
                if x + n > 850:
                    break
                d.rectangle((x, y, x + n, y + 8), fill=(96, 102, 114))
                x += n + 12
            y += 26
        y += 26
    for i in range(4):
        d.rectangle((70, y + i * 52, 850, y + i * 52 + 52), outline=SOFT, width=3)
        d.rectangle((90, y + i * 52 + 20, 90 + r.randint(90, 190), y + i * 52 + 30), fill=(96, 102, 114))
        d.rectangle((480, y + i * 52 + 20, 480 + r.randint(60, 240), y + i * 52 + 30), fill=BLUE if i == 1 else (96, 102, 114))
    d.line((560, h - 100, 850, h - 100), fill=INK, width=3)
    im.save(OUT / f"{name}.png")


for i in range(3):
    sheet(f"form_{i}", 11 + i)
print("sheets done")
