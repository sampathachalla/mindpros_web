"""Phase 00: turns the pictures of fly_to_section.py and fly_to_section_film.py into the site's zoom pictures.
python fly_to_section_pack.py IN_DIR APP_DIR [item,item]     (needs Pillow and numpy)
The colours go from those of the desk pictures to those of the film. The webcam and the left
monitor melt into their film's own set (MELTS), camera for camera. The ring
on the router's cover opens onto the circuit board: the film's first picture, whose round
window lies exactly on the ring. That picture is needed square, to show the whole window:
blender -b --factory-startup --python-exit-code 3 -P world06.py -- look IN_DIR/router/board 3.4 2560 2560
Writes phase00/<version>/zoom (1920) and zoom-mobile (1280), the manifest and the screen positions.
Left monitor: IN_DIR fly_to_section_v001. Spark and webcam: fly_to_section_v002, 30 pictures a second, the last ones with the film already running.
Run it again when LCG06, LCG07 or LCG08 get a new first picture.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from film_screens import Camera, screen_off

COUNT, VERSION = 44, "v014"
VERSIONS = {"spark": "v016", "webcam": "v016"}
MELTS = {"webcam": (44, 58), "monitor-left": (28, 54)}  # the pictures between which that happens
COUNTS = {"monitor-left": 64, "spark": 78, "webcam": 84, "router": 20}  # the router stops when it is wholly in view: LCG06 begins with it and opens it (enter06.py)
LIT = (56, 65)  # webcam: by then the film has darkened the screen itself, and its parts fly out in front of it
RIM = (0.4995, 0.516, 0.4215)  # as in fly_to_section.py
OPENS, OPEN, FILLS = 25, 39, 33  # router: pictures at which the ring starts to open, is open, and the film starts to fill the rest
src, public = Path(sys.argv[1]), Path(sys.argv[2]) / "public/cinematic/phase00"
items = sys.argv[3].split(",") if len(sys.argv) > 3 else ["spark", "webcam"]  # not the left monitor, which has other pictures (IN_DIR); the router: router_open_pack.py
BOARD = src / "router/board/t_003.40.png"


def soft(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def through_the_ring(im, f):
    """The film's first picture inside the ring, and at the end everywhere."""
    if f <= OPENS:
        return im
    x, y, r = json.loads((src / "router/ring.json").read_text())[str(f)]
    w, h = im.size
    if f == COUNT:  # exactly the film's picture
        x, y, r = RIM
    k = r / RIM[2]
    side = round(w * k)
    board = Image.open(BOARD).convert("RGB").resize((side, side), Image.LANCZOS)
    left, top = round(x * w - RIM[0] * w * k), round(y * h - (RIM[1] - .5) * h * k - side / 2)
    a = np.asarray(board)
    need = lambda start, size, full: (max(0, start), max(0, full - start - size))
    a = np.pad(a, (need(top, a.shape[0], h), need(left, a.shape[1], w), (0, 0)), mode="edge")
    a = a[max(0, -top):, max(0, -left):][:h, :w].astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    far = np.hypot(xx - x * w, yy - y * h) / (r * w)
    edge = .03
    inside = np.clip((soft((f - OPENS) / (OPEN - OPENS)) * (1 + edge) - far) / edge, 0, 1)
    alpha = np.maximum(inside * inside * (3 - 2 * inside), soft((f - FILLS) / (COUNT - FILLS)))[..., None]
    return Image.fromarray((np.asarray(im) * (1 - alpha) + a * alpha).round().astype("uint8"))


def picture(item, f):
    load = lambda k: Image.open(src / item / f"{k}_{f:04d}.png").convert("RGB")
    count = COUNTS.get(item, COUNT)
    first, last = MELTS.get(item, (count, count + 1))
    def in_the_film():  # the main monitor is dark: the website shows the products on it
        cam = Camera.of(json.loads((src / item / "cams.json").read_text())["cams"][str(f)])
        if item == "webcam":
            return screen_off(load("c"), cam.quad(-.005), 1 - soft((f - LIT[0]) / (LIT[1] - LIT[0])))
        return screen_off(load("c"), cam.quad())
    if f >= last:
        return in_the_film()
    im = Image.blend(load("a"), load("b"), soft(f / count))
    if f > first:
        im = Image.blend(im, in_the_film(), soft((f - first) / (last - first)))
    return through_the_ring(im, f) if item == "router" else im


if __name__ == "__main__":
    manifest_file, screens_file = public / "manifest.json", public / "pc-screen/v001/desk.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    screens = json.loads(screens_file.read_text(encoding="utf-8"))
    for item in items:
        count, version = COUNTS.get(item, COUNT), VERSIONS.get(item, VERSION)
        for kind, folder, size in (("desktop", "zoom", (1920, 1080)), ("mobile", "zoom-mobile", (1280, 720))):
            (public / version / folder / item).mkdir(parents=True, exist_ok=True)
            manifest["zoom"][kind][item] = {"width": size[0], "height": size[1], "start": 1, "count": count, "pattern": f"{version}/{folder}/{item}/frame_{{index:04}}.webp", **({"melt": MELTS[item]} if item in MELTS else {})}
        for f in range(1, count + 1):
            im = picture(item, f)
            im.save(public / version / "zoom" / item / f"frame_{f:04d}.webp", quality=86, method=4)
            im.resize((1280, 720), Image.LANCZOS).save(public / version / "zoom-mobile" / item / f"frame_{f:04d}.webp", quality=82, method=4)
        screens["zoom"][item] = json.loads((src / item / "screens.json").read_text(encoding="utf-8"))
        print(item, "MB", round(sum(p.stat().st_size for d in ("zoom", "zoom-mobile") for p in (public / version / d / item).glob("*.webp")) / 1e6, 1))
    manifest_file.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    screens_file.write_text(json.dumps(screens, separators=(",", ":")), encoding="utf-8", newline="\n")
