"""Puts the full-quality computer pictures of Working relationship and of the way out of the PC on the website. Phone pictures stay as they are.
python publish_final_relationship_exit.py relationship|exit VERSION
Joined as in publish_test_pictures.py; the desk pictures (the open PC, new look) come from PHASE00_desk_film/v054.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

name, ver = sys.argv[1:3]
CACHE, PUB = Path("F:/mindpros/10_Cache"), Path("F:/3Dassetgenerator/mindpros_web/app/public/cinematic")
OVERVIEW, FIRST_OUT = 96, 62                            # picture of the way in that shows the open PC; where the move across the desk starts


def ease(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def load(p):
    im = Image.open(p).convert("RGB")
    assert im.size == (1920, 1080), (p, im.size)
    return im


def way_in(f):
    d, k = CACHE / "PHASE00_desk_film/v054", ease(85, 104, f)
    im = load(d / f"desk/f_{f:04}.png")
    return Image.blend(im, load(d / f"inside/f_{f:04}.png"), k) if k else im


def relationship(i):
    src, k, g = CACHE / "LCG02_P06-C06_S01/final_v001", ease(.775, .885, i / 239), ease(.945, 1, i / 239)
    a = load(src / f"studio/f_{i:04}.png") if k < 1 else None
    b = load(src / f"pc/f_{i:04}.png") if k > 0 else None
    im = a if k == 0 else b if k == 1 else Image.blend(a, b, k)
    return Image.blend(im, way_in(OVERVIEW), g) if g else im


def leave(i):
    back = OVERVIEW - FIRST_OUT
    return way_in(OVERVIEW - i) if i <= back else load(CACHE / f"PHASE00_crossing/final_v001/f_{i - back:04}.png")


picture, folder, count = {"relationship": (relationship, "LCG02/P06-C06", 240), "exit": (leave, "phase00/pc-exit", 155)}[name]
root = PUB / folder
path = root / "manifest.json"
m = json.loads(path.read_text(encoding="utf-8"))
d = m["desktop"]
assert d["count"] == count
out = root / ver / "desktop" / "frames"
out.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(4) as pool:
    list(pool.map(lambda i: picture(i).save(out / f"frame_{i:04}.webp", quality=84, method=6), range(count)))
still = d["still"].rsplit("/", 1)[1]
d.update(width=1920, height=1080, pattern=f"{ver}/desktop/frames/frame_{{index:04}}.webp", still=f"{ver}/desktop/frames/{still}")
if m["asset_version"] != ver:
    m["previous_versions"] = [*m["previous_versions"], m["asset_version"]]
m.update(asset_version=ver, poster=d["still"], source=m["source"].replace(", quick test pictures", "") + ": full-quality computer pictures (Cycles, 1920x1080, 128 samples); phone pictures: quick test pictures")
path.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("published", folder, ver, count, round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), "MB")
