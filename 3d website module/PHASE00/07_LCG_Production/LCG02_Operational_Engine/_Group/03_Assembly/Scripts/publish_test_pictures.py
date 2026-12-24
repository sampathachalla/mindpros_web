"""Publishes the quick test pictures of the last scenes to the website, joined to the scene before and after.

python publish_test_pictures.py client|relationship|overview|exit VERSION
Computer 1280x720, phone 480x720, WebP. Manifests are written once, then only their version changes.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageChops

CACHE = "F:/mindpros/10_Cache"
PUB = "F:/3Dassetgenerator/mindpros_web/app/public/cinematic"
SIZE = {"desktop": (1280, 720), "mobile": (480, 720)}
WAY_IN = CACHE + "/PHASE00_enter_pc/v001"              # full-quality pictures of the way into the PC
PHONE = CACHE + "/PHASE00_enter_pc/phone_v001"
OVERVIEW = 96                                          # its picture that is the PC overview


def ease(a, b, x):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def load(path, kind):
    im = Image.open(path).convert("RGB")
    return im if im.size == SIZE[kind] else im.resize(SIZE[kind], Image.LANCZOS)


def published(scene, kind, last=True):
    """First or last picture of a scene as it is on the website."""
    d = f"{PUB}/{scene}"
    m = json.load(open(d + "/manifest.json", encoding="utf-8"))[kind]
    i = m["start"] + (m["count"] - 1 if last else 0)
    return load(f"{d}/{m['pattern'].replace('{index:04}', f'{i:04}')}", kind)


def way_in(f, kind):
    """Picture f of the way into the PC; the window glass turns clear between 85 and 104."""
    d = WAY_IN if kind == "desktop" else PHONE
    k = ease(85, 104, f)
    a = load(f"{d}/desk/f_{f:04}.png", kind) if k < 1 else None
    b = load(f"{d}/inside/f_{f:04}.png", kind) if k > 0 else None
    return a if k == 0 else b if k == 1 else Image.blend(a, b, k)


def client(kind):
    src, before = f"{CACHE}/LCG02_P06-C05_S01/test_v001/{kind}", published("LCG02/P01-C06", kind)
    black = Image.new("RGB", before.size)

    def picture(i):                                    # the cooling loop goes dark while the card comes in
        im = load(f"{src}/f_{i:04}.png", kind)
        return im if i > 11 else ImageChops.add(im, Image.blend(before, black, ease(0, 11, i)))
    return 240, picture


def relationship(kind):
    src = f"{CACHE}/LCG02_P06-C06_S01/test_v001/{kind}"
    end = way_in(OVERVIEW, kind)

    def picture(i):                                    # the light of the whole PC comes on, then the window glass is back
        k = ease(.775, .885, i / 239)
        a = load(f"{src}_studio/f_{i:04}.png", kind) if k < 1 else None
        b = load(f"{src}_pc/f_{i:04}.png", kind) if k > 0 else None
        im = a if k == 0 else b if k == 1 else Image.blend(a, b, k)
        g = ease(.945, 1, i / 239)
        return Image.blend(im, end, g) if g else im
    return 240, picture


def overview(kind):
    return 121 - OVERVIEW, lambda i: way_in(OVERVIEW + i, kind) if OVERVIEW + i < 120 else published("LCG01/P01-C01", kind, last=False)


def leave(kind):
    """Back out through the glass, then across the desk to the Codex Micro."""
    back = OVERVIEW - 62
    return back + 121, lambda i: way_in(OVERVIEW - i, kind) if i <= back else load(f"{CACHE}/PHASE00_crossing/test_v001/{kind}/f_{i - back:04}.png", kind)


SCENES = {
    "client": (client, "P06-C05", "LCG02/P06-C05", 222, "850vh", None, "LCG02_P06-C05_S01 client_s01.py",
               "A graphics card put together from its parts: power stage, processor and memory, data lines, cooler and cover"),
    "relationship": (relationship, "P06-C06", "LCG02/P06-C06", 239, "850vh", None, "LCG02_P06-C06_S01 relationship_s01.py",
                     "The power plug goes into the graphics card, the cables reach the board and the whole computer comes back to life"),
    "overview": (overview, "PC-OVERVIEW", "phase00/pc-overview", 0, "240vh", [[0, 0], [.5, 0], [.6, .035], [.7, .14], [.82, .4], [1, 1]],
                 "3d website module/PHASE00/scripts/enter_pc.py",
                 "Inside the MindPROS computer: pump, memory, motherboard, cables and graphics card"),
    "exit": (leave, "PC-EXIT", "phase00/pc-exit", 0, "620vh", [[0, 0], [.3, 0], [.36, .012], [.43, .07], [1, 1]],
             "3d website module/PHASE00/scripts/enter_pc.py and crossing_s01.py",
             "The camera leaves the computer through its window and crosses the desk to the Codex Micro keypad"),
}


def main():
    name, ver = sys.argv[1:3]
    make, scene, folder, still, distance, pace, source, alt = SCENES[name]
    root, total = f"{PUB}/{folder}", 0
    for kind in SIZE:
        d = f"{root}/{ver}/{kind}/frames"
        os.makedirs(d, exist_ok=True)
        total, picture = make(kind)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda i: picture(i).save(f"{d}/frame_{i:04}.webp", quality=84, method=4), range(total)))
    path = root + "/manifest.json"
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    m = {"scene_id": scene, "schema": "mindpros.cinematic.manifest/1", "status": "ACTIVE", "render_status": "PREVIEW", "owner_approved": False,
         "renderer": "frames", "asset_version": ver, "previous_versions": sorted({*old.get("previous_versions", []), old.get("asset_version", ver)} - {ver})}
    for kind, (w, h) in SIZE.items():
        m[kind] = {"type": "frames", "width": w, "height": h, "count": total, "start": 0, "pattern": f"{ver}/{kind}/frames/frame_{{index:04}}.webp",
                   "still": f"{ver}/{kind}/frames/frame_{still:04}.webp", **({"pace": pace} if pace else {})}
    m |= {"poster": m["desktop"]["still"], "fps": 30, "duration": None, "scroll": {"distance": distance}, "alt": alt, "source": source + ", quick test pictures"}
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print("published", scene, ver, total)


main()
