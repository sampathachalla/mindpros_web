"""Artwork of the PC corner screen (682 x 2560 px, the real panel resolution). Original MindPROS design: no other brands.

Every layer is saved separately so it can be edited: background, symbol, panels + icons, text, and the combined picture.
Usage: python phase00_corner_screen_art.py --out <CAB-001 06_Textures folder> --version 1     (needs Pillow; never overwrites)
"""
import argparse
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--version", type=int, default=1)
a = ap.parse_args()
OUT = Path(a.out)
W, H = 682, 2560
CX, CY = 341, 1130                      # centre of the rays and of the symbol
rnd = random.Random(7)
FONT = lambda size, bold=True: ImageFont.truetype("C:/Windows/Fonts/" + ("seguisb.ttf" if bold else "segoeui.ttf"), size)
WHITE, SOFT, BLUE, CYAN = (214, 236, 255, 255), (130, 190, 245, 255), (0, 72, 255), (0, 190, 255)


def clear():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


# ------------------------------------------------------------------ background: electric-blue rays on black
def rays(count, r0, length, width, colours, blur):
    lay = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(lay)
    for _ in range(count):
        t = rnd.uniform(0, 2 * math.pi)
        s = r0 + rnd.random() ** 1.4 * 1000
        e = s + rnd.uniform(*length) * (0.35 + s / 600)
        w = rnd.uniform(*width) * (0.4 + s / 700)
        c, k = rnd.choice(colours), rnd.uniform(0.35, 1.0)
        ux, uy = math.cos(t), math.sin(t)
        p = lambda r, o: (CX + ux * r - uy * o, CY + uy * r + ux * o)
        d.polygon([p(s, 0), p((s + e) / 2, w), p(e, w * 0.35), p(e, -w * 0.35), p((s + e) / 2, -w)], fill=tuple(int(q * k) for q in c))
    return lay.filter(ImageFilter.GaussianBlur(blur)) if blur else lay


bg = Image.new("RGB", (W, H), (0, 1, 7))
for lay in (rays(70, 130, (200, 520), (26, 60), [(0, 22, 150), (0, 34, 200), (0, 60, 190)], 26),
            rays(170, 120, (120, 380), (6, 16), [(0, 44, 255), (0, 70, 255), (10, 30, 220)], 7),
            rays(260, 100, (60, 260), (2.0, 5.5), [(0, 90, 255), (0, 140, 255), (0, 60, 255)], 2),
            rays(150, 90, (20, 130), (1.2, 2.8), [(60, 190, 255), (0, 170, 255), (90, 170, 255)], 0.8)):
    bg = ImageChops.add(bg, lay)
glow = Image.new("RGB", (W, H))                 # the bright cyan sweep at the lower left, as in the reference
d = ImageDraw.Draw(glow)
d.polygon([(-60, 2150), (90, 1960), (130, 2100), (60, 2620), (-60, 2620)], fill=(0, 150, 255))
d.ellipse((CX - 130, CY - 130, CX + 130, CY + 130), fill=(0, 40, 170))
bg = ImageChops.add(bg, glow.filter(ImageFilter.GaussianBlur(60)))
shade = Image.new("L", (W, H), 255)             # calmer top for date, clock and status
d = ImageDraw.Draw(shade)
for y in range(0, 760):
    d.line((0, y, W, y), fill=int(70 + 185 * max(0, (y - 520) / 240)))
bg = ImageChops.multiply(bg, Image.merge("RGB", (shade,) * 3))

# ------------------------------------------------------------------ symbol: the horns and tie of the logo
tri = json.loads((OUT / "mindpros_symbol_triangles.json").read_text())
pts = [p for n in tri for t in tri[n] for p in t]
x0, x1, z0, z1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
K, S = 330 / max(x1 - x0, z1 - z0), 3
big = Image.new("L", (W * S, H * S // 2))
d = ImageDraw.Draw(big)
oy = CY - H // 4
for n in tri:
    for t in tri[n]:
        q = [((CX + (p[0] - (x0 + x1) / 2) * K) * S, (oy - (p[1] - (z0 + z1) / 2) * K) * S) for p in t]
        d.polygon(q, fill=255, outline=255)
m = Image.new("L", (W, H))
m.paste(big.resize((W, H // 2), Image.LANCZOS), (0, H // 4))
symbol = clear()
halo = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: min(255, int(v * 1.2)))
symbol.paste(Image.new("RGBA", (W, H), (0, 110, 255, 255)), (0, 0), halo)
symbol.paste(Image.new("RGBA", (W, H), (0, 6, 30, 255)), (0, 0), m.filter(ImageFilter.MaxFilter(13)))
face = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(face)
for y in range(H):
    f = min(1, max(0, (y - (CY - 165)) / 330))
    d.line((0, y, W, y), fill=(int(70 * (1 - f)), int(205 - 85 * f), 255, 255))
symbol.paste(face, (0, 0), m)

# ------------------------------------------------------------------ panels, clock blocks, gauges and dock icons
S = 2
ic = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(ic)
R = lambda b, r, **k: d.rounded_rectangle([v * S for v in b], r * S, **k)
for i in range(3):
    R((20 + i * 218, 112, 226 + i * 218, 318), 30, fill=(0, 62, 255, 255))
R((14, 1735, 668, 2118), 26, fill=(0, 8, 48, 165))
R((10, 2335, 672, 2548), 28, fill=(0, 6, 34, 190))
for cx, val in ((178, 0.38), (504, 0.52)):
    box = [(cx - 98) * S, (1868 - 98) * S, (cx + 98) * S, (1868 + 98) * S]
    d.arc(box, 0, 360, fill=(0, 58, 200, 255), width=9 * S)
    d.arc(box, -90, -90 + 360 * val, fill=(0, 200, 255, 255), width=9 * S)
for i, on in enumerate((1, 0, 0)):
    d.ellipse([(311 + i * 30) * S, 2272 * S, (325 + i * 30) * S, 2286 * S], fill=(120, 215, 255, 255) if on else (0, 60, 150, 255))
# status chip: a processor drawing
R((58, 478, 138, 558), 14, outline=(0, 190, 255, 255), width=6 * S)
R((80, 500, 116, 536), 6, fill=(0, 120, 255, 255))
for k in range(4):
    for b in ((70 + k * 17, 464, 75 + k * 17, 478), (70 + k * 17, 558, 75 + k * 17, 572), (44, 490 + k * 17, 58, 495 + k * 17), (138, 490 + k * 17, 152, 495 + k * 17)):
        d.rectangle([v * S for v in b], fill=(0, 150, 255, 255))
for i in range(4):                              # dock: work folder, people, chart, automation
    x, y = 26 + i * 160, 2366
    R((x, y, x + 150, y + 150), 30, fill=(0, 24, 96, 235))
    c, l = (0, 160, 255, 255), (150, 220, 255, 255)
    if i == 0:
        R((x + 32, y + 42, x + 82, y + 70), 8, fill=(0, 100, 230, 255))
        R((x + 32, y + 56, x + 118, y + 112), 9, fill=c)
        R((x + 58, y + 84, x + 92, y + 94), 5, fill=(0, 24, 96, 255))
    elif i == 1:
        for ox, col in ((52, l), (98, c)):
            d.ellipse([(x + ox - 15) * S, (y + 36) * S, (x + ox + 15) * S, (y + 66) * S], fill=col)
            d.pieslice([(x + ox - 25) * S, (y + 72) * S, (x + ox + 25) * S, (y + 132) * S], 180, 360, fill=col)
    elif i == 2:
        for k, h in enumerate((30, 52, 40, 70)):
            R((x + 34 + k * 22, y + 112 - h, x + 49 + k * 22, y + 112), 4, fill=l if k == 3 else c)
    else:
        nodes = ((44, 48), (106, 56), (74, 106))
        for p, q in ((0, 1), (1, 2), (2, 0)):
            d.line([(x + nodes[p][0]) * S, (y + nodes[p][1]) * S, (x + nodes[q][0]) * S, (y + nodes[q][1]) * S], fill=c, width=6 * S)
        for p in nodes:
            d.ellipse([(x + p[0] - 14) * S, (y + p[1] - 14) * S, (x + p[0] + 14) * S, (y + p[1] + 14) * S], fill=l)
icons = ic.resize((W, H), Image.LANCZOS)

# ------------------------------------------------------------------ text
text = clear()
d = ImageDraw.Draw(text)
T = lambda x, y, s, size, fill=WHITE, anchor="mm", bold=True: d.text((x, y), s, font=FONT(size, bold), fill=fill, anchor=anchor)
T(341, 62, "January 22, 2026", 36)
for i, s in enumerate(("09", "41", "27")):
    T(123 + i * 218, 208, s, 104)
T(196, 288, "AM", 25, SOFT)
T(182, 494, "MindPROS Workstation", 38, anchor="lm")
T(182, 544, "All systems online", 28, SOFT, "lm", False)
T(341, 1560, "Ready for your next idea", 42)
for cx, v, s in ((178, "38\u00b0", "CPU"), (504, "52\u00b0", "GPU")):
    T(cx + 6, 1856, v, 62)
    T(cx, 1910, s, 26, SOFT)
for x, v, s in ((118, "34\u00b0", "Memory"), (341, "31\u00b0", "Drive"), (564, "29\u00b0", "Coolant")):
    T(x + 4, 2020, v, 48)
    T(x, 2068, s, 24, SOFT, bold=False)

full = bg.convert("RGBA")
for lay in (symbol, icons, text):
    full = Image.alpha_composite(full, lay)
for name, im in (("background", bg), ("symbol", symbol), ("icons", icons), ("text", text), ("full_682x2560", full.convert("RGB"))):
    f = OUT / f"AST002_corner_screen_{name}_v{a.version:03d}.png"
    if f.exists():
        raise SystemExit(f"ERROR refusing to overwrite {f}")
    im.save(f)
    print("saved", f.name)
