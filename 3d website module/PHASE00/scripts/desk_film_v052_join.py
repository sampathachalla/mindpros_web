"""Joins the passes of desk_film_v052.py into website pictures, in a folder of their own. The website is not changed.

python desk_film_v052_join.py RENDERS OUT      then OUT holds v018/, settle_v002/, idle_v002/ and manifest.json for review
The window glass turns clear between the pictures 85 and 104, as in join_enter_pc.py.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "..", "..", "app", "public", "cinematic", "phase00")
src, out = sys.argv[1:3]
SIZES = {"desktop": (1920, 1080, 90), "mobile": (1280, 720, 84)}
m = json.load(open(os.path.join(SITE, "manifest.json"), encoding="utf-8"))
at = m["desktop"]["settle"]["at"]
jobs = [(f"f_{i:04}", i, "v018/{}/frames/frame_%04d.webp" % i) for i in range(97)] + [(f"settle_{i:02}", f, "settle_v002/{}/settle_%02d.webp" % i) for i, f in enumerate(at)]
missing = [n for n, f, _ in jobs if not os.path.exists(f"{src}/desk/{n}.png") or (f > 85 and not os.path.exists(f"{src}/inside/{n}.png"))]
assert not missing, missing
for name, f, target in jobs:
    x = min(1, max(0, (f - 85) / 19))
    k = x * x * (3 - 2 * x)
    im = Image.open(f"{src}/desk/{name}.png").convert("RGB")
    if k:
        im = Image.blend(im, Image.open(f"{src}/inside/{name}.png").convert("RGB"), k)
    for kind, (w, h, q) in SIZES.items():
        p = os.path.join(out, target.format(kind))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        (im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)).save(p, quality=q, method=6)

for kind in SIZES:
    m[kind]["pattern"] = f"v018/{kind}/frames/frame_{{index:04}}.webp"
    m[kind]["poster"] = f"v018/{kind}/frames/frame_0000.webp"
    m[kind]["settle"]["pattern"] = f"settle_v002/{kind}/settle_{{index:02}}.webp"
    m["zoom"][kind]["pc"]["pattern"] = m[kind]["pattern"]
m["poster"] = m["desktop"]["poster"]
json.dump(m, open(os.path.join(out, "manifest.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
fans = os.path.join(src, "idle_f")
os.makedirs(fans, exist_ok=True)
for p in glob.glob(f"{src}/idle/idle_*.png"):
    shutil.copy(p, os.path.join(fans, "f_00" + os.path.basename(p)[5:]))
subprocess.run([sys.executable, os.path.join(HERE, "idle_fans_publish.py"), fans, out, "desktop,mobile", "idle_v002", "desk"], check=True)


def diff(a, b):
    a, b = (Image.open(x).convert("RGB").resize((960, 540)) for x in (a, b))
    return round(sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3, 2)


new = lambda i: f"{out}/v018/desktop/frames/frame_{i:04}.webp"
steps = [diff(new(i), new(i + 1)) for i in range(96)]
print("files", {d: len(glob.glob(f"{out}/{d}/**/*.webp", recursive=True)) for d in ("v018", "settle_v002", "idle_v002")})
print("largest steps", sorted(((s, i) for i, s in enumerate(steps)), reverse=True)[:5])
print("last picture against the old one", diff(new(96), f"{SITE}/v012/desktop/frames/frame_0096.webp"), "and first", diff(new(0), f"{SITE}/v012/desktop/frames/frame_0000.webp"))
print("MB", {k: round(sum(os.path.getsize(p) for p in glob.glob(f"{out}/v018/{k}/frames/*")) / 1e6, 1) for k in SIZES}, "old", {k: round(sum(os.path.getsize(f"{SITE}/v012/{k}/frames/frame_{i:04}.webp") for i in range(97)) / 1e6, 1) for k in SIZES})
