"""LCG06: lay the logos on pictures of the draft film with the website's own data and maths.

python check06.py <out.jpg> [picture numbers]   default: the six stops of story.json
Shows whether every logo sits on its tile, without opening the site."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FILM = Path(__file__).resolve().parents[1]
APP = Path(r"F:\3Dassetgenerator\mindpros_web\app")
STORY = json.loads((APP / "src/experiences/LCG06-Clients/story/story.json").read_text("utf-8"))
MAP = json.loads((APP / "src/experiences/LCG06-Clients/story/map.json").read_text("utf-8"))
SHOTS = json.loads((APP / "src/experiences/LCG06-Clients/story/shots.json").read_text("utf-8"))["shots"]
LOGOS = APP / "public/cinematic/LCG06/P06-C04/v001/logos"
W, H = 488, 308  # a tile face in CSS pixels, as in Tiles.jsx


def face(tile, seen, name):
    """Logo and name (each this visible) on one tile, like .face in clients.module.css."""
    im = Image.new("RGBA", (W, H))
    logo = Image.open(LOGOS / tile["file"]).convert("RGBA").resize([max(1, round(v)) for v in tile["logo"]], Image.LANCZOS)
    logo.putalpha(logo.getchannel("A").point(lambda v: round(v * seen)))
    im.alpha_composite(logo, (max(0, (W - logo.width) // 2), max(0, round(H * 0.37 - logo.height / 2))))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("arialbd.ttf", round(tile["size"]))
    top = H * 0.87 - tile["size"] * len(tile["lines"]) / 2
    for n, text in enumerate(tile["lines"]):
        d.text((W / 2, top + tile["size"] * (n + 0.5)), text, fill=(244, 248, 255, round(255 * name)), font=font, anchor="mm")
    return im


def solve(rows, right):
    """Gauss-Jordan for the eight numbers of a perspective."""
    m = [[*r, v] for r, v in zip(rows, right)]
    for c in range(len(m)):
        p = max(range(c, len(m)), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        m[c] = [v / m[c][c] for v in m[c]]
        for r in range(len(m)):
            if r != c:
                m[r] = [a - m[r][c] * b for a, b in zip(m[r], m[c])]
    return [r[-1] for r in m]


def lay(i):
    im = Image.open(FILM / f"Draft/v002_spiral/f_{i:05d}.png").convert("RGBA")
    for n, logo, name, *at in SHOTS[i]:
        ax, ay, bx, by, bw, dx, dy, dw = (v / 1e4 for v in at)
        a, b, d = (ax, ay, 1), (bx, by, bw), (dx, dy, dw)
        c = [q + r - p for p, q, r in zip(a, b, d)]
        rows, right = [], []                                          # Pillow wants the way back: from the picture to the tile face
        for (u, v, w), (fx, fy) in zip((a, b, c, d), [(0, 0), (W, 0), (W, H), (0, H)]):
            x, y = u / w * im.width, v / w * im.height
            rows += [[x, y, 1, 0, 0, 0, -fx * x, -fx * y], [0, 0, 0, x, y, 1, -fy * x, -fy * y]]
            right += [fx, fy]
        im.alpha_composite(face(MAP["tiles"][n], logo / 100, name / 100).transform(im.size, Image.PERSPECTIVE, solve(rows, right), Image.BICUBIC))
    return im.convert("RGB")


out = Path(sys.argv[1])
numbers = [int(a) for a in sys.argv[2:]] or [round(t * STORY["fps"]) for t in STORY["stops"].values()]
sheet = Image.new("RGB", (1280 * 2, 720 * ((len(numbers) + 1) // 2)))
for n, i in enumerate(numbers):
    sheet.paste(lay(i), (1280 * (n % 2), 720 * (n // 2)))
sheet.save(out, quality=90)
print(out, numbers)
