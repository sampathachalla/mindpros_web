"""Joins the two passes of enter_pc.py and publishes the move as the scroll pictures of the desk.

python join_enter_pc.py RENDERS PUBLIC_CINEMATIC VERSION
e.g. python join_enter_pc.py F:/mindpros/10_Cache/PHASE00_enter_pc/v001 <repo>/app/public/cinematic v012
The window glass turns clear between the pictures GLASS. The last picture is the first Hero picture itself.
A click on the PC plays the same pictures up to CLOSE_UP, so going on from there has no jump.
"""
import json
import os
import sys

from PIL import Image

COUNT, GLASS, CLOSE_UP = 121, (85, 104), 62
SIZES = {"desktop": (1920, 1080, 84), "mobile": (1280, 720, 80)}
src, pub, ver = sys.argv[1:4]
root = os.path.join(pub, "phase00")
hero = json.load(open(os.path.join(pub, "LCG01/P01-C01/manifest.json"), encoding="utf-8"))["desktop"]["pattern"].replace("{index:04}", "0000")

for f in range(COUNT):
    x = min(1, max(0, (f - GLASS[0]) / (GLASS[1] - GLASS[0])))
    k = x * x * (3 - 2 * x)
    if f == COUNT - 1:
        im = Image.open(os.path.join(pub, "LCG01/P01-C01", hero)).convert("RGB")
    else:
        a = Image.open(f"{src}/desk/f_{f:04}.png").convert("RGB") if k < 1 else None
        b = Image.open(f"{src}/inside/f_{f:04}.png").convert("RGB") if k > 0 else None
        im = a if k == 0 else b if k == 1 else Image.blend(a, b, k)
    for kind, (w, h, quality) in SIZES.items():
        d = os.path.join(root, ver, kind, "frames")
        os.makedirs(d, exist_ok=True)
        (im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)).save(f"{d}/frame_{f:04}.webp", quality=quality, method=6)

quads = json.load(open(f"{src}/desk/screens.json", encoding="utf-8"))
screens = json.load(open(os.path.join(root, "v011/screens.json"), encoding="utf-8"))
screens["scroll"] = quads
screens["zoom"]["pc"] = {f: v for f, v in quads.items() if int(f) <= CLOSE_UP}
with open(os.path.join(root, ver, "screens.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(screens, fh, separators=(",", ":"))

path = os.path.join(root, "manifest.json")
m = json.load(open(path, encoding="utf-8"))
m["asset_version"] = ver
m["previous_versions"] = sorted({*m["previous_versions"], "v011"} - {ver})
for kind in SIZES:
    m[kind].update(count=COUNT, start=0, pattern=f"{ver}/{kind}/frames/frame_{{index:04}}.webp", poster=f"{ver}/{kind}/frames/frame_0000.webp")
m["poster"] = m["desktop"]["poster"]
m["scroll"]["distance"], m["camera"], m["screens"]["src"] = "330vh", "CAM_ENTER_PC", f"{ver}/screens.json"
m["source"] = "MW_P00_Master_v051.blend, 3d website module/PHASE00/scripts/enter_pc.py and join_enter_pc.py (Cycles 1920x1080; mobile: the same pictures at 1280x720)"
for kind in SIZES:
    m["zoom"].setdefault(kind, {})["pc"] = {"width": SIZES[kind][0], "height": SIZES[kind][1], "start": 0, "count": CLOSE_UP + 1, "pattern": m[kind]["pattern"]}
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
print("published", ver, {k: round(sum(os.path.getsize(os.path.join(root, ver, k, "frames", n)) for n in os.listdir(os.path.join(root, ver, k, "frames"))) / 1e6, 1) for k in SIZES}, "MB")
