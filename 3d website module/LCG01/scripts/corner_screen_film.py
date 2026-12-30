"""Makes the moving corner screen: 120 small pictures in one sheet (12 across, 10 down).
Streaks fly outward, the clock ticks, the gauges climb. Words and logo stay still.
python corner_screen_film.py TEXTURE_FOLDER OUT.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
COLS, ROWS, CELL, LOOP = 12, 10, (256, 960), 40
WHITE, SOFT = (222, 238, 255, 255), (125, 180, 240, 255)
FONT = lambda size: ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", size)
layer = lambda n: Image.open(SRC / f"AST002_corner_screen_{n}_v001.png")
bg, symbol, icons, words = layer("background").convert("RGB"), layer("symbol"), layer("icons"), layer("text")
W, H = bg.size
CX, CY = 341, 1145
for box in ((456, 130, 662, 300), (110, 1815, 262, 1890), (436, 1815, 588, 1890)):   # seconds, processor, graphics
    words.paste((0, 0, 0, 0), box)

def zoom(p):
    s = 1 - 0.5 * p
    return bg.transform((W, H), Image.AFFINE, (s, 0, CX * (1 - s), 0, s, CY * (1 - s)), Image.BILINEAR)

sheet = Image.new("RGB", (CELL[0] * COLS, CELL[1] * ROWS))
for n in range(COLS * ROWS):
    a, b = (n / LOOP) % 1, (n / LOOP + 0.5) % 1
    im = Image.blend(zoom(a), zoom(b), 1 - (1 - abs(2 * a - 1))).convert("RGBA")
    ic, tx = icons.copy(), words.copy()
    d, t = ImageDraw.Draw(ic), ImageDraw.Draw(tx)
    t.text((559, 208), f"{27 + n // 15:02}", font=FONT(104), fill=WHITE, anchor="mm")
    k = n / (COLS * ROWS - 1)
    for cx, start, end in ((178, 38, 47), (504, 52, 63)):
        v = start + (end - start) * k
        box = (cx - 98, 1770, cx + 98, 1966)
        d.arc(box, 0, 360, fill=(0, 58, 200, 255), width=9)
        d.arc(box, -90, -90 + 3.6 * v, fill=(0, 200, 255, 255), width=9)
        t.text((cx + 6, 1856), f"{round(v)}\u00b0", font=FONT(62), fill=WHITE, anchor="mm")
    for lay in (symbol, ic, tx):
        im.alpha_composite(lay)
    sheet.paste(im.convert("RGB").resize(CELL, Image.LANCZOS), (n % COLS * CELL[0], n // COLS * CELL[1]))
sheet.save(OUT)
print("saved", OUT, sheet.size)
