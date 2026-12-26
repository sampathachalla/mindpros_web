"""Lays the real logos, names and headings on the network map, in perspective, the way the website will do it (CSS matrix3d from the exported corners).
network06.py <version> <shot> [sector shown on the left]   writes Stills/<version>/<shot>_logos.png. Without a sector: the final view."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
LOGO = HERE.parents[2] / "P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos"
D, SHOT, NOW = HERE / "Stills" / sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
im = Image.open(D / f"{SHOT}.png").convert("RGBA")
W, H = im.size
S = W / 1920
logos = json.loads((LOGO / "logos.json").read_text(encoding="utf-8"))["logos"]
RGB = {"Government": (120, 170, 255), "Healthcare": (90, 232, 190), "Financial Services": (255, 178, 96), "Enterprise": (190, 150, 255)}
TEXT = {"Government": "Supporting federal, state, and local public-sector organizations, and the contractors who serve them, with technology staffing, infrastructure, delivery coordination, and contract support.",
        "Healthcare": "Engineering, integration, and data capabilities for regulated environments where security, reliability, and careful execution matter.",
        "Financial Services": "Specialized engineering, technology teams, and data-platform support for complex financial operations and enterprise requirements.",
        "Enterprise": "Cloud infrastructure, modern software, and cross-functional delivery support for technology, manufacturing, and other enterprises."}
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
    w, h = face.size
    A, y = [], []
    for (u, v), (px, py) in zip(((0, 0), (w, 0), (w, h), (0, h)), quad):
        A += [[px, py, 1, 0, 0, 0, -u * px, -u * py], [0, 0, 0, px, py, 1, -v * px, -v * py]]
        y += [u, v]
    return face.transform((W, H), Image.PERSPECTIVE, solve(A, y), Image.BICUBIC)


J = json.loads((D / f"{SHOT}.json").read_text())
P = sorted(J["tiles"], key=lambda p: -p["y"])
Q = [[(a * W, b * H) for a, b in p["at"]] for p in P]
small = []
for n, (p, quad) in enumerate(zip(P, Q)):
    if not p["lit"] or max(a for a, b in quad) < 0 or min(a for a, b in quad) > W or min(b for a, b in quad) > H:
        continue
    x = [l for l in logos if l["sector"].startswith(p["sector"].lower().replace(" ", "-"))][p["i"]]
    fw, fh = round(abs(quad[1][0] - quad[0][0])), round(abs(quad[3][1] - quad[0][1]))
    q = 4
    face = Image.new("RGBA", (fw * q, fh * q))
    l = Image.open(LOGO / x["file"]).convert("RGBA")
    k = min(.80 * fw / l.width, .52 * fh / l.height, S) * q                     # never larger than its own pixels on a 1920 page
    l = l.resize((max(1, round(l.width * k)), max(1, round(l.height * k))), Image.LANCZOS)
    face.alpha_composite(l, ((face.width - l.width) // 2, round(face.height * .37 - l.height / 2)))
    if NOW:
        d = ImageDraw.Draw(face)
        size = 17 * S * q
        w, best = x["name"].split(), None
        for lines in [[x["name"]]] + [[" ".join(w[:c]), " ".join(w[c:])] for c in range(1, len(w))]:             # one line, or the two that allow the largest letters
            z = min(size if len(lines) == 1 else .115 * face.height, size * .92 * face.width / max(d.textlength(t, font=bold(size)) for t in lines))
            wide = [d.textlength(t, font=bold(40)) for t in lines]
            k = (len(lines) == 1 and z > .8 * size, round(z), -abs(wide[0] - wide[-1]))
            if best is None or k > best[0]:
                best = k, z, lines
        _, size, lines = best
        for i, t in enumerate(lines):
            d.text((face.width / 2, face.height * .872 + (i - (len(lines) - 1) / 2) * size * 1.06), t, font=bold(size), fill=(244, 248, 255, 255), anchor="mm")
        if p["sector"] == NOW:
            small.append((round(size / q / S), x["name"]))
    layer = warp(face, quad)
    hide = Image.new("L", (W, H), 255)
    for o in Q[n + 1:]:
        ImageDraw.Draw(hide).polygon(o, fill=0)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), hide))
    im.alpha_composite(layer)
d = ImageDraw.Draw(im)
if NOW:
    shade = Image.new("L", (W, 1))
    shade.putdata([round(205 * max(0, 1 - a / (.36 * W)) ** .8) for a in (range(W) if NOW != "Enterprise" else range(W - 1, -1, -1))])
    im.alpha_composite(Image.merge("RGBA", (*(Image.new("L", (W, H), v) for v in (2, 5, 10)), shade.resize((W, H)))))
    d = ImageDraw.Draw(im)
    x0, y = (1400 if NOW == "Enterprise" else 96) * S, 250 * S
    d.text((x0, y), "Industries We Support", font=bold(22 * S), fill=(236, 242, 255))
    y += 60 * S
    for name in TEXT:
        on = name == NOW
        d.text((x0, y), name, font=bold((40 if on else 25) * S), fill=RGB[name] if on else (140, 154, 180), anchor="lt")
        y += (58 if on else 48) * S
        if on:
            line = ""
            for w in TEXT[name].split() + [None]:
                if w is None or d.textlength(line + " " + w, font=soft(20 * S)) > 400 * S:
                    d.text((x0, y), line.strip(), font=soft(20 * S), fill=(204, 216, 238))
                    y, line = y + 29 * S, ""
                line += " " + (w or "")
            y += 24 * S
    d.rounded_rectangle((x0, y + 16 * S, x0 + 214 * S, y + 70 * S), 27 * S, outline=RGB[NOW], width=max(1, round(1.5 * S)))
    d.text((x0 + 107 * S, y + 42 * S), "View All Clients", font=soft(21 * S), fill=(214, 226, 250), anchor="mm")
    print("smallest names (px on a 1920 page):", sorted(small)[:4])
else:
    for name, (a, b) in J["signs"].items():
        d.text((a * W, b * H), name, font=bold(21 * S), fill=RGB[name], anchor="lb", stroke_width=round(3 * S), stroke_fill=(3, 7, 13))
im.convert("RGB").save(D / f"{SHOT}_logos.png")
