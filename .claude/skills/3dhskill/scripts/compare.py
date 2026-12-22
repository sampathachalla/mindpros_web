"""Overlay and side-by-side crops of a reference and a render taken with the matched camera (needs Pillow).

python compare.py --ref REF.png --render NEW.png [--previous OLD.png] --out DIR [--region name=x0,y0,x1,y1 ...]      regions are fractions 0..1, from the top left
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("--ref", required=True)
ap.add_argument("--render", required=True)
ap.add_argument("--previous")
ap.add_argument("--out", required=True)
ap.add_argument("--region", action="append", default=[])
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
load = lambda p: Image.open(p).convert("RGB")
ref, new = load(a.ref), load(a.render)
if abs(ref.width / ref.height - new.width / new.height) > 0.01:
    raise SystemExit("ERROR the reference and the render have different shapes; render with the reference's aspect")
bright = lambda i: i.point([int(255 * (v / 255) ** 0.6) for v in range(256)] * 3)      # opens up the dark parts
Image.blend(bright(ref.resize(new.size)), bright(new), 0.5).save(out / "overlay.png")
items = [("Reference", ref)] + ([("Previous", load(a.previous))] if a.previous else []) + [("Current", new)]


def sheet(box, name, h=900):
    ims = [(n, i.crop([int(b * k) for b, k in zip(box, (i.width, i.height) * 2)])) for n, i in items]
    ims = [(n, i.resize((round(i.width * h / i.height), h), Image.LANCZOS)) for n, i in ims]
    s = Image.new("RGB", (sum(i.width for _, i in ims) + 12 * (len(ims) - 1), h + 30), (24, 24, 26))
    d, x = ImageDraw.Draw(s), 0
    for n, i in ims:
        s.paste(i, (x, 30))
        d.text((x + 8, 9), n, fill=(235, 235, 235))
        x += i.width + 12
    s.save(out / f"{name}.png")
    print("saved", out / f"{name}.png")


sheet((0, 0, 1, 1), "side_by_side")
for r in a.region:
    n, v = r.split("=")
    sheet([float(q) for q in v.split(",")], "crop_" + n)
