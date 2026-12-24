"""Puts the full-quality pictures of LCG02 scenes 04 and 05 on the website as v003.
The phone camera stands in the same place with another zoom, so phone pictures are the computer pictures scaled and moved.
phone_framing_s04_s05.json: per picture [desktop lens, desktop sideways shift, phone lens factor], read from the scene files.
python publish_lcg02_s04_s05.py PUBLIC_LCG02_DIR
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageFilter

PUB, V, COUNT, EDGE, PAD = sys.argv[1], "v003", 240, 96, 1600
SRC = "F:/mindpros/10_Cache/LCG02_%s_S01/final_v001/f_%04d.png"
VIEW = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "phone_framing_s04_s05.json")))
STILL = {"P01-C02": 239, "P03-C03": 221}


def phone(im, lens, up=.17):
    _lens, shift, k = lens
    s = k * 1080 / 1920                                     # phone pixels per computer pixel
    x, y = 360 - s * (960 - shift * 1920), 540 - up * 1080 - s * 540
    m = Image.new("L", im.size, 0)
    m.paste(255, (EDGE, EDGE if y > 0 else 0, 1920 - EDGE, 1080 - EDGE))
    c = Image.new("RGB", (1920 + 2 * PAD, 1080 + 2 * PAD), (1, 1, 2))
    c.paste(im, (PAD, PAD), m.filter(ImageFilter.GaussianBlur(EDGE / 2.4)))
    box = (PAD - x / s, PAD - y / s, PAD + (720 - x) / s, PAD + (1080 - y) / s)
    return c.resize((720, 1080), Image.LANCZOS, box=box)    # part-pixel positions, so a slow camera does not shake


if __name__ == "__main__":
    for cid, still in STILL.items():
        missing = [i for i in range(COUNT) if not os.path.exists(SRC % (cid, i))]
        assert not missing, (cid, "missing", missing)
        root = os.path.join(PUB, cid)
        for kind in ("desktop", "mobile"):
            os.makedirs(os.path.join(root, V, kind, "frames"), exist_ok=True)

        def one(i):
            im = Image.open(SRC % (cid, i)).convert("RGB")
            assert im.size == (1920, 1080), (cid, i, im.size)
            for kind, p in (("desktop", im), ("mobile", phone(im, VIEW[cid][i]))):
                p.save(os.path.join(root, V, kind, "frames", f"frame_{i:04}.webp"), quality=84, method=6)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(one, range(COUNT)))
        path = os.path.join(root, "manifest.json")
        m = json.load(open(path, encoding="utf-8"))
        for kind, (w, h) in (("desktop", (1920, 1080)), ("mobile", (720, 1080))):
            m[kind].update(width=w, height=h, count=COUNT, pattern=f"{V}/{kind}/frames/frame_{{index:04}}.webp", still=f"{V}/{kind}/frames/frame_{still:04}.webp")
        if m["asset_version"] != V:
            m["previous_versions"] = [*m["previous_versions"], m["asset_version"]]
        m.update(asset_version=V, poster=m["desktop"]["still"],
                 source=f"LCG02_{cid}_S01 full-quality computer pictures (Cycles, 1920x1080, 128 samples); phone pictures scaled from them")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
        for kind in ("desktop", "mobile"):
            d = os.path.join(root, V, kind, "frames")
            print(cid, kind, len(os.listdir(d)), round(sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) / 1e6, 1), "MB")