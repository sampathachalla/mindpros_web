"""Puts the full-quality LCG01 computer pictures on the website as v002.
Hero and Company introduction keep their v001 phone drafts. The Operating philosophy phone pictures are cropped from
its computer pictures (no render), so phones tell the same story until the phone render.
python publish_lcg01_final_desktop.py PUBLIC_LCG01_DIR
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageFilter

C, PUB, V = "F:/mindpros/10_Cache/", sys.argv[1], "v002"
SCALE, MIDDLE, TOP = .56, .74, -95        # phone crop: picture scale, hardware middle (share of width), pixels moved up


def rgb(p):
    return Image.open(p).convert("RGB")


def hero(i):                              # same dissolve as join_s01.py
    d = C + "LCG01_P01-C01_S01/final_v001/desktop/%s/f_%04d.png"
    x = min(1, max(0, (i - 12) / 11))
    k = x * x * (3 - 2 * x)
    return rgb(d % ("studio" if k else "pc", i)) if k in (0, 1) else Image.blend(rgb(d % ("pc", i)), rgb(d % ("studio", i)), k)


def phone(im):
    w, h, e = round(1920 * SCALE), round(1080 * SCALE), 40
    m = Image.new("L", (w, h), 0)
    m.paste(255, (e, 0, w - e, h - e))
    c = Image.new("RGB", (720, 1080), (1, 1, 2))
    c.paste(im.resize((w, h), Image.LANCZOS), (round(360 - MIDDLE * w), TOP), m.filter(ImageFilter.GaussianBlur(e / 2.4)))
    return c


def save(im, cid, kind, i):
    im.save(os.path.join(PUB, cid, V, kind, "frames", f"frame_{i:04}.webp"), quality=84, method=6)


def company(i):
    return rgb(C + "LCG01_P02-C01_S01/final_v001/desktop/f_%04d.png" % i)


def philosophy(i):
    return rgb(C + "LCG01_P02-C02_S01/final_v001/desktop/f_%04d.png" % i)


SCENES = (("P01-C01", hero, 150, 138, False), ("P02-C01", company, 150, 69, False), ("P02-C02", philosophy, 210, 193, True))
for cid, picture, count, still, crop in SCENES:
    kinds = ("desktop", "mobile") if crop else ("desktop",)
    for kind in kinds:
        os.makedirs(os.path.join(PUB, cid, V, kind, "frames"), exist_ok=True)

    def one(i):
        im = picture(i)
        assert im.size == (1920, 1080), (cid, i, im.size)
        save(im, cid, "desktop", i)
        if crop:
            save(phone(im), cid, "mobile", i)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, range(count)))
    path = os.path.join(PUB, cid, "manifest.json")
    m = json.load(open(path, encoding="utf-8"))
    for kind, (w, h) in zip(kinds, ((1920, 1080), (720, 1080))):
        base = f"{V}/{kind}/frames/frame_"
        m[kind] = {"type": "frames", "width": w, "height": h, "count": count, "start": 0, "pattern": base + "{index:04}.webp", "still": f"{base}{still:04}.webp"}
    if m["asset_version"] != V:
        m["previous_versions"] = [*m["previous_versions"], m["asset_version"]]
    m.update(asset_version=V, poster=m["desktop"]["still"])
    m["source"] = f"LCG01_{cid}_S01 full-quality computer pictures (Cycles, 1920x1080, 128 samples); phone pictures " + ("cropped from them" if crop else "still the v001 draft")
    if crop:
        m["alt"] = "Blue light outlines the processor socket, fills it as the processor drops in, then runs on to the memory and the pump"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(m, fh, indent=1)
    d = os.path.join(PUB, cid, V)
    print(cid, count, round(sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs) / 1e6, 1), "MB")
