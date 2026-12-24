"""Publishes the turning fans: only the part of the picture that moves, laid exactly over the resting picture.

python idle_fans_publish.py RENDERS SCENE_DIR VARIANT[,VARIANT] VERSION [desk]
e.g. python idle_fans_publish.py F:/mindpros/10_Cache/PHASE00_idle/overview app/public/cinematic/phase00/pc-overview desktop idle_v001
The change against picture 0 is added to the published picture, so nothing jumps when the fans start or stop.
desk: the loop is one blade distance, so the name badges in the middle of the case fans stay still.
"""
import glob
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

src, root, variants, ver = sys.argv[1:5]
BADGES = [(1727, 531), (1727, 656), (1727, 779)] if sys.argv[5:] == ["desk"] else []     # middle, in the 1920 px picture
files = sorted(glob.glob(src + "/f_*.png"))
path = root + "/manifest.json"
m = json.load(open(path, encoding="utf-8"))
for kind in variants.split(","):
    v = m[kind]
    size = (v["width"], v["height"])
    still = Image.open(f"{root}/{v['pattern'].replace('{index:04}', format(v['start'], '04'))}").convert("RGB")
    F = [Image.open(f).convert("RGB").resize(size, Image.LANCZOS) for f in files]
    moved = Image.new("L", size)
    for im in F[1:]:
        moved = ImageChops.lighter(moved, ImageChops.difference(im, F[0]).convert("L"))
    r = max(2, size[0] // 400)
    core = moved.point(lambda x: 255 if x > 9 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(2 * r + 1))
    mask = core.filter(ImageFilter.GaussianBlur(r))
    if BADGES:
        k, d = size[0] / 1920, ImageDraw.Draw(mask)
        for x, y in BADGES:
            d.ellipse([(x - 16) * k, (y - 18.5) * k, (x + 16) * k, (y + 18.5) * k], fill=0)
    x0, y0, x1, y1 = mask.point(lambda x: 255 if x > 4 else 0).getbbox()
    box = (max(0, x0 - 2), max(0, y0 - 2), min(size[0], x1 + 2), min(size[1], y1 + 2))
    d = f"{root}/{ver}/{kind}"
    os.makedirs(d, exist_ok=True)
    total = 0
    for i, im in enumerate(F):
        up, down = ImageChops.subtract(im, F[0]), ImageChops.subtract(F[0], im)
        new = Image.composite(ImageChops.subtract(ImageChops.add(still, up), down), still, mask)
        new.crop(box).save(f"{d}/idle_{i:02}.webp", quality=86, method=6)
        total += os.path.getsize(f"{d}/idle_{i:02}.webp")
    v["idle"] = {"pattern": f"{ver}/{kind}/idle_{{index:02}}.webp", "count": len(F), "fps": 24,
                 "box": [round(box[0] / size[0], 5), round(box[1] / size[1], 5), round(box[2] / size[0], 5), round(box[3] / size[1], 5)]}
    print(kind, len(F), "pictures", box, round(total / 1e6, 2), "MB")
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
