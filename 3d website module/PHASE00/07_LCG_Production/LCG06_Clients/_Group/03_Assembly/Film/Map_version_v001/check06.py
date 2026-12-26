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
LOGOS = APP / "public/cinematic/LCG06/P06-C04/v001/logos"
W, H = 488, 308  # a tile face in CSS pixels, as in Tiles.jsx


def face(tile, name=1):
    """Logo and name (this visible) on one tile, like .face in clients.module.css."""
    im = Image.new("RGBA", (W, H))
    logo = Image.open(LOGOS / tile["file"]).convert("RGBA").resize([max(1, round(v)) for v in tile["logo"]], Image.LANCZOS)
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


def ss(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def name_seen(i, quads):
    """nameSeen of Tiles.jsx: 0 when a nearer tile stands in front of the name."""
    a, b, _, d = quads[i]
    tile = MAP["tiles"][i]
    line = (d[1] - a[1]) * tile["size"] / H
    bottom = (a[1] + b[1]) / 2 + (d[1] - a[1]) * 0.87 + line * len(tile["lines"]) / 2
    seen = 1
    for j, (l, r, *_) in enumerate(quads):
        if j == i or l[2] <= 0 or l[2] >= a[2]:
            continue
        shared = (min(b[0], r[0]) - max(a[0], l[0])) / (b[0] - a[0])
        seen = min(seen, 1 - ss(0.02, 0.12, shared) * ss(0, 0.3, (bottom - (l[1] + r[1]) / 2) / line))
    return seen


def lay(i):
    im = Image.open(FILM / f"Draft/v001/f_{i:05d}.png").convert("RGBA")
    cam = MAP["cams"][i]
    quads = []
    for tile in MAP["tiles"]:
        p = [[sum(a * b for a, b in zip(cam[r:r + 4], [*c, 1])) for r in (0, 4, 8)] for c in tile["at"]]
        quads.append([(u / w * im.width, v / w * im.height, w) for u, v, w in p])
    for n, (tile, quad) in enumerate(zip(MAP["tiles"], quads)):
        if i / STORY["fps"] < tile["on"] + 0.35:
            continue
        if min(w for _, _, w in quad) <= 0:
            continue
        pic = face(tile, name_seen(n, quads))
        # Pillow wants the way back: from the picture to the tile face.
        rows, right = [], []
        for (x, y, _), (u, v) in zip(quad, [(0, 0), (W, 0), (W, H), (0, H)]):
            rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
            right += [u, v]
        im.alpha_composite(pic.transform(im.size, Image.PERSPECTIVE, solve(rows, right), Image.BICUBIC))
    return im.convert("RGB")


out = Path(sys.argv[1])
numbers = [int(a) for a in sys.argv[2:]] or [round(t * STORY["fps"]) for t in STORY["stops"].values()]
sheet = Image.new("RGB", (1280 * 2, 720 * ((len(numbers) + 1) // 2)))
for n, i in enumerate(numbers):
    sheet.paste(lay(i), (1280 * (n % 2), 720 * (n // 2)))
sheet.save(out, quality=90)
print(out, numbers)
