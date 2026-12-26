"""Lays the real logos and names on the glass panels of the client spiral, in perspective, the way the website will do it (CSS matrix3d).
spiral06.py <version> <shot> <number of the client in front>   writes Stills/<version>/<shot>_logos.png"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
LOGO = HERE.parents[2] / "P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos"
D, SHOT, FIRST = HERE / "Stills" / sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(D / f"{SHOT}.png").convert("RGBA")
W, H = im.size
S = W / 1920
logos = json.loads((LOGO / "logos.json").read_text(encoding="utf-8"))["logos"]
bold = lambda n: ImageFont.truetype(str(HERE / "Art/Inter-Bold.ttf"), round(n))
soft = lambda n: ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", round(n))


def solve(A, y):
    n = len(y)
    M = [r[:] + [v] for r, v in zip(A, y)]
    for i in range(n):
        p = max(range(i, n), key=lambda q: abs(M[q][i]))
        M[i], M[p] = M[p], M[i]
        for q in range(n):
            if q != i:
                f = M[q][i] / M[i][i]
                M[q] = [a - f * b for a, b in zip(M[q], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def warp(face, quad):
    """The flat face drawn into its four corners in the picture (order: top left, top right, bottom right, bottom left)."""
    w, h = face.size
    A, y = [], []
    for (u, v), (px, py) in zip(((0, 0), (w, 0), (w, h), (0, h)), quad):
        A += [[px, py, 1, 0, 0, 0, -u * px, -u * py], [0, 0, 0, px, py, 1, -v * px, -v * py]]
        y += [u, v]
    return face.transform((W, H), Image.PERSPECTIVE, solve(A, y), Image.BICUBIC)


P = sorted(json.loads((D / f"{SHOT}.json").read_text()), key=lambda p: p["near"])
front = [(x * W, y * H) for x, y in P[-1]["at"]]
fw, fh = round(max(p[0] for p in front) - min(p[0] for p in front)), round(max(p[1] for p in front) - min(p[1] for p in front))
for n, p in enumerate(P):
    if not 0 <= FIRST + p["i"] < len(logos):
        continue
    x = logos[FIRST + p["i"]]
    q = 2                                                                       # drawn at double size, then placed
    face = Image.new("RGBA", (fw * q, fh * q))
    l = Image.open(LOGO / x["file"]).convert("RGBA")
    k = min(.66 * fw / l.width, .46 * fh / l.height, S) * q                     # never larger than its own pixels on a 1920 page
    l = l.resize((round(l.width * k), round(l.height * k)), Image.LANCZOS)
    face.alpha_composite(l, ((face.width - l.width) // 2, round(face.height * .40 - l.height / 2)))
    d = ImageDraw.Draw(face)
    size = 22 * S * q
    while d.textlength(x["name"], font=bold(size)) > .84 * face.width:
        size *= .96
    d.text((face.width / 2, face.height * .875), x["name"], font=bold(size), fill=(240, 246, 255, 255), anchor="mm")
    layer = warp(face, [(a * W, b * H) for a, b in p["at"]])
    a = layer.getchannel("A").point(lambda v, k=min(1, max(0, (p["near"] - .3) / .5)): round(v * k))
    hide = Image.new("L", (W, H), 255)
    for o in P[n + 1:]:
        ImageDraw.Draw(hide).polygon([(u * W, v * H) for u, v in o["at"]], fill=0)
    layer.putalpha(ImageChops.multiply(a, hide))
    im.alpha_composite(layer)
    print(f"{x['name']}: logo {l.width // q} px wide on a panel of {fw} px, strength {p['near']:.2f}")
d = ImageDraw.Draw(im)
x0, t = 96 * S, soft(21 * S)
d.text((x0, 560 * S), "Industries We Support", font=bold(22 * S), fill=(236, 242, 255))
now = logos[FIRST]["sector"].lower()
for i, name in enumerate(("Government", "Healthcare", "Financial Services", "Enterprise Technology")):
    on = now[:6] in name.lower()
    d.text((x0, (612 + 46 * i) * S), name, font=bold(30 * S) if on else bold(24 * S), fill=(104, 160, 255) if on else (132, 146, 172), anchor="lt")
d.rounded_rectangle((x0, 812 * S, x0 + 214 * S, 866 * S), 27 * S, outline=(86, 128, 214), width=max(1, round(1.5 * S)))
d.text((x0 + 107 * S, 838 * S), "View All Clients", font=t, fill=(205, 220, 250), anchor="mm")
im.convert("RGB").save(D / f"{SHOT}_logos.png")
