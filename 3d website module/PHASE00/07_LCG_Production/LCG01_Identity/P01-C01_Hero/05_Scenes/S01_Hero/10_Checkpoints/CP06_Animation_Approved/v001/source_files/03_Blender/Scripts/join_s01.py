"""Joins the two Hero renders (PC, dark studio) with a dissolve and publishes WebP pictures and the manifest.
python join_s01.py RENDERS PUBLIC_DIR VERSION     e.g. F:/mindpros/10_Cache/LCG01_P01-C01_S01/v001  <repo>/app/public/cinematic/LCG01/P01-C01  v001
"""
import json
import os
import sys

from PIL import Image

COUNT, FROM, TO = 150, 12, 23             # frames of the dissolve
SIZE = {"desktop": (1920, 1080), "mobile": (720, 1080)}
src, pub, ver = sys.argv[1:4]
out = {}
for kind, (w, h) in SIZE.items():
    d = os.path.join(pub, ver, kind, "frames")
    os.makedirs(d, exist_ok=True)
    for f in range(COUNT):
        x = min(1, max(0, (f - FROM) / (TO - FROM)))
        k = x * x * (3 - 2 * x)
        a, b = (os.path.join(src, kind, m, f"f_{f:04}.png") for m in ("pc", "studio"))
        if k == 0 or k == 1:
            im = Image.open(b if k else a).convert("RGB")
        else:
            im = Image.blend(Image.open(a).convert("RGB"), Image.open(b).convert("RGB"), k)
        if f == 0:
            w, h = im.size                # drafts are smaller
        assert im.size == (w, h), (f, im.size)
        im.save(os.path.join(d, f"frame_{f:04}.webp"), quality=84, method=6)
    name = f"{ver}/{kind}/frames/frame_"
    out[kind] = {"type": "frames", "width": w, "height": h, "count": COUNT, "start": 0, "pattern": name + "{index:04}.webp", "still": f"{name}{COUNT - 12:04}.webp"}
manifest = {
    "scene_id": "P01-C01", "schema": "mindpros.cinematic.manifest/1", "status": "ACTIVE", "render_status": "PREVIEW", "owner_approved": False,
    "renderer": "frames", "asset_version": ver, "previous_versions": [], **out,
    "poster": out["desktop"]["still"], "fps": 30, "duration": None, "scroll": {"distance": "450vh"}, "camera": "CAM_HERO",
    "alt": "The liquid cooler pump rises from the MindPROS processor and light crosses its brushed metal lid",
    "source": "LCG01_P01-C01_S01: hero_s01.py and join_s01.py, from MW_P00_Master_v051.blend and the approved parts (Cycles, draft until the final LCG0102 render)"}
with open(os.path.join(pub, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(manifest, fh, indent=1)
print("published", ver, {k: round(sum(os.path.getsize(os.path.join(pub, ver, k, "frames", n)) for n in os.listdir(os.path.join(pub, ver, k, "frames"))) / 1e6, 1) for k in SIZE}, "MB")
