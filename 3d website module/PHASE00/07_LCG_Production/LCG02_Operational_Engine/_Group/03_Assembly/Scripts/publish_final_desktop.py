"""Puts the full-quality computer pictures of one LCG02 scene on the website; its phone pictures stay as they are.
python publish_final_desktop.py P01-C06 VERSION      (reads 10_Cache/LCG02_<ID>_S01/final_v001/f_####.png)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

cid, ver = sys.argv[1:3]
CACHE = "F:/mindpros/10_Cache/LCG02_{}_S01/final_v001"
SRC = Path(CACHE.format(cid))
# The last picture of the scene before goes dark over the first 11 pictures, as in publish_test_pictures.py.
BEFORE = {"P06-C05": "P01-C06"}.get(cid)
LAST = BEFORE and Image.open(CACHE.format(BEFORE) + "/f_0239.png").convert("RGB")
ROOT = Path(f"F:/3Dassetgenerator/mindpros_web/app/public/cinematic/LCG02/{cid}")
path = ROOT / "manifest.json"
m = json.loads(path.read_text(encoding="utf-8"))
d, count = m["desktop"], m["desktop"]["count"]
missing = [i for i in range(count) if not (SRC / f"f_{i:04}.png").exists()]
assert not missing, ("missing", missing)
out = ROOT / ver / "desktop" / "frames"
out.mkdir(parents=True, exist_ok=True)


def one(i):
    im = Image.open(SRC / f"f_{i:04}.png").convert("RGB")
    assert im.size == (1920, 1080), (i, im.size)
    if LAST and i < 11:
        k = i / 11
        im = ImageChops.add(im, Image.eval(LAST, lambda v: round(v * (1 - k * k * (3 - 2 * k)))))
    im.save(out / f"frame_{i:04}.webp", quality=84, method=6)


with ThreadPoolExecutor(4) as pool:
    list(pool.map(one, range(count)))
still = d["still"].rsplit("/", 1)[1]
d.update(width=1920, height=1080, pattern=f"{ver}/desktop/frames/frame_{{index:04}}.webp", still=f"{ver}/desktop/frames/{still}")
if m["asset_version"] != ver:
    m["previous_versions"] = [*m["previous_versions"], m["asset_version"]]
phone = m["source"].split("; phone pictures ", 1)
m.update(asset_version=ver, poster=d["still"], source=f"LCG02_{cid}_S01 full-quality computer pictures (Cycles, 1920x1080, 128 samples); phone pictures "
         + (phone[1] if len(phone) > 1 else "quick test pictures"))
path.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("published", cid, ver, count, round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), "MB")
