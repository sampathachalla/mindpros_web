"""Publishes phone pictures made with the scenes' own phone camera. Only the phone part of a manifest changes.

python publish_phone.py SCENE VERSION [SCENE VERSION ...]     e.g. P01-C01 v003 P02-C01 v003
Pictures: 10_Cache/LCG01_phone/v001 and 10_Cache/LCG02_phone/v001; on the website 480x720 WebP.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

CACHE = "F:/mindpros/10_Cache"
PUB = "F:/3Dassetgenerator/mindpros_web/app/public/cinematic"
SIZE = (480, 720)
SCENES = {"P01-C01": ("LCG01", "LCG01_phone/v001/hero/mobile"), "P02-C01": ("LCG01", "LCG01_phone/v001/company"), "P02-C02": ("LCG01", "LCG01_phone/v001/philosophy"),
          "P01-C02": ("LCG02", "LCG02_phone/v001/delivery"), "P03-C03": ("LCG02", "LCG02_phone/v001/engagement"), "P01-C06": ("LCG02", "LCG02_phone/v001/process")}


def ease(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def load(path):
    return Image.open(f"{CACHE}/{path}.png").convert("RGB").resize(SIZE, Image.LANCZOS)


def picture(scene, i):
    src = SCENES[scene][1]
    if scene == "P01-C01":                             # the light of the PC turns into the studio light
        k = ease(12, 23, i)
        a, b = (load(f"{src}/{m}/f_{i:04}") if use else None for m, use in (("pc", k < 1), ("studio", k > 0)))
        return a if k == 0 else b if k == 1 else Image.blend(a, b, k)
    im = load(f"{src}/f_{i:04}")
    if scene == "P01-C06" and i < 11:                  # the scene before goes dark, then the pump stands alone
        im = Image.blend(load(f"{SCENES['P03-C03'][1]}/f_0239"), im, ease(0, 11, i))
    return im


def publish(scene, ver):
    root = f"{PUB}/{SCENES[scene][0]}/{scene}"
    path = root + "/manifest.json"
    m = json.load(open(path, encoding="utf-8"))
    v = m["mobile"]
    d = f"{root}/{ver}/mobile/frames"
    assert not os.path.exists(d), f"{d} exists, versions are never overwritten"
    os.makedirs(d)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: picture(scene, i).save(f"{d}/frame_{i:04}.webp", quality=84, method=5), range(v["count"])))
    still = v["still"].rsplit("/", 1)[1]
    v |= {"width": SIZE[0], "height": SIZE[1], "pattern": f"{ver}/mobile/frames/frame_{{index:04}}.webp", "still": f"{ver}/mobile/frames/{still}"}
    m["previous_versions"] = sorted({*m.get("previous_versions", []), m["asset_version"]} - {ver})
    m["asset_version"] = ver
    m["source"] = m["source"].split("; phone pictures")[0] + f"; phone pictures {ver}: own phone camera, quick test pictures"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print("published", scene, ver, v["count"])


for s, n in zip(sys.argv[1::2], sys.argv[2::2]):
    publish(s, n)