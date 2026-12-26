"""Lays the real logos and names on the blank discs, the way the website will do it. Also a mock-up of the text on the left.
logos06.py <version> [group]   writes Stills/<version>/discs_logos.png"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
LOGO = HERE.parents[2] / "P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos"
D = HERE / "Stills" / sys.argv[1]
G = sys.argv[2] if len(sys.argv) > 2 else "S04.1-A"
im = Image.open(D / "discs.png").convert("RGBA")
W, H = im.size
S = W / 1920                                              # picture pixels per page pixel
data = [x for x in json.loads((LOGO / "logos.json").read_text(encoding="utf-8"))["logos"] if x["group"] == G]
font = lambda n: ImageFont.truetype(str(HERE / "Art/Inter-Bold.ttf"), int(n * S))
soft = lambda n: ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", int(n * S))
d = ImageDraw.Draw(im)


def wrap(text, f, width):
    out = [""]
    for w in text.split():
        if d.textlength((out[-1] + " " + w).strip(), font=f) > width * S and out[-1]:
            out.append("")
        out[-1] = (out[-1] + " " + w).strip()
    return out


for x, q in zip(data, json.loads((D / "discs.json").read_text())):
    x0, x1, y0, y1 = min(p[0] for p in q) * W, max(p[0] for p in q) * W, min(p[1] for p in q) * H, max(p[1] for p in q) * H
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    l = Image.open(LOGO / x["file"]).convert("RGBA")
    k = min(1.66 * r / (l.width ** 2 + l.height ** 2) ** .5, S)              # inside the circle, never larger than its own pixels
    l = l.resize((max(1, round(l.width * k)), max(1, round(l.height * k))), Image.LANCZOS)
    im.alpha_composite(l, (round(cx - l.width / 2), round(cy - l.height / 2)))
    print(f"{x['name']}: {l.width} x {l.height} px in a disc of {2 * r:.0f} px")
    for i, line in enumerate(wrap(x["name"], font(17), 230)):
        d.text((cx, y1 + (24 + 22 * i) * S), line, font=font(17), fill=(238, 244, 255), anchor="mm", stroke_width=int(3 * S), stroke_fill=(3, 8, 14))
x = 110 * S
d.text((x, 330 * S), "Industries We Support", font=font(22), fill=(120, 170, 255))
d.text((x, 372 * S), "Government", font=font(58), fill=(244, 248, 255))
for i, line in enumerate(wrap("Supporting federal, state, and local public-sector organizations with technology staffing, infrastructure, delivery coordination, and contract support.", soft(23), 470)):
    d.text((x, (462 + 33 * i) * S), line, font=soft(23), fill=(196, 210, 232))
for i, t in enumerate(("Healthcare", "Financial Services", "Enterprise Technology")):
    d.text((x, (668 + 50 * i) * S), t, font=font(26), fill=(128, 142, 166))
im.convert("RGB").save(D / "discs_logos.png")
