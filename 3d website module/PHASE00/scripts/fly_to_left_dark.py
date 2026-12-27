"""Phase 00: the click on the left monitor with dark glass (owner, 2026-12-27): the pictures of fly_to_section.py and
fly_to_section_film.py as before, but the old city on the screen is replaced by what the new LCG07 film shows there at
that story second (wall_#####.png of Monitor_draft_v003). The website plays its endless signs over it. No rendering.
Blender's Python (numpy): fly_to_left_dark.py IN_DIR APP_DIR WALL_DIR [picture,picture TEST_DIR]
Writes phase00/v017/zoom and zoom-mobile, and the pattern in manifest.json."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

args = sys.argv[1:]
src, app, walls = map(Path, args[:3])
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG07_Government\_Group\03_Assembly\Film\Scripts")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import fly_to_section_pack as P  # noqa: E402  (reads the same IN_DIR and APP_DIR)
from film_screens import Camera, screen_off  # noqa: E402
from monitor_zoom import Zoom  # noqa: E402

ITEM, COUNT, VERSION, N = "monitor-left", 64, "v017", 2
EDGE = .011  # the glass of the film reaches a little further than the screen; there the city still showed
public = app / "public/cinematic/phase00"
cams = json.loads((src / ITEM / "cams.json").read_text())["cams"]
places = json.loads((src / ITEM / "screens.json").read_text(encoding="utf-8"))
zoom = Zoom(json.loads((app / "src/experiences/LCG07-Government/story/story.json").read_text(encoding="utf-8")))


def on_the_glass(im, corners, T):
    """The film's own screen at story second T, seen on the glass; around its part of the picture it is black."""
    w, h = im.size
    wall = np.asarray(Image.open(walls / f"wall_{min(74, round(T * 7.5) * 2):05}.png").convert("RGB")).astype(np.float32)
    tall, wide = zoom.part(T)
    to = [(0, 0), (1, 0), (1, 1), (0, 1)]
    rows, goal = [], []
    for (u, v), (x, y) in zip(to, zip(corners[::2], corners[1::2])):
        x, y = x * w, y * h
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        goal += [u, v]
    a, b, c, d, e, f, g, k = np.linalg.solve(np.array(rows, float), np.array(goal, float))
    ys, xs = np.mgrid[0:h * N, 0:w * N].astype(np.float32)
    xs, ys = (xs + .5) / N, (ys + .5) / N
    z = g * xs + k * ys + 1
    u, v = (a * xs + b * ys + c) / z, (d * xs + e * ys + f) / z
    inside = ((u > -EDGE) & (u < 1 + EDGE) & (v > -EDGE / 2) & (v < 1 + EDGE / 2) & (z > 0))
    hh, ww = wall.shape[:2]
    p, q = ((u - .5) / wide + .5) * ww - .5, ((v - .5) / tall + .5) * hh - .5
    i, j = np.clip(p.round(), 0, ww - 1).astype(int), np.clip(q.round(), 0, hh - 1).astype(int)
    pic = np.where(((p > -1) & (p < ww) & (q > -1) & (q < hh))[..., None], wall[j, i], 0) * inside[..., None]
    small = lambda m: m.reshape(h, N, w, N, -1).mean((1, 3))
    m = small(inside[..., None].astype(np.float32))
    return Image.fromarray((np.asarray(im) * (1 - m) + small(pic)).round().clip(0, 255).astype("uint8"))


def picture(f):
    load = lambda k: Image.open(src / ITEM / f"{k}_{f:04d}.png").convert("RGB")
    first, last = P.MELTS[ITEM]

    def in_the_film():
        im = screen_off(load("c"), Camera.of(cams[str(f)]).quad())
        return on_the_glass(im, places[str(f)]["left"], cams[str(f)]["T"])
    if f >= last:
        return in_the_film()
    im = Image.blend(load("a"), load("b"), P.soft(f / COUNT))
    return Image.blend(im, in_the_film(), P.soft((f - first) / (last - first))) if f > first else im


def make(f):
    im = picture(f)
    im.save(public / VERSION / "zoom" / ITEM / f"frame_{f:04d}.webp", quality=86, method=4)
    im.resize((1280, 720), Image.LANCZOS).save(public / VERSION / "zoom-mobile" / ITEM / f"frame_{f:04d}.webp", quality=82, method=4)


if len(args) > 3:
    for f in map(int, args[3].split(",")):
        picture(f).save(Path(args[4]) / f"f_{f:05}.png")
else:
    for folder in ("zoom", "zoom-mobile"):
        (public / VERSION / folder / ITEM).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(make, range(1, COUNT + 1)))
    file = public / "manifest.json"
    text = file.read_text(encoding="utf-8")
    for folder in ("zoom", "zoom-mobile"):
        old = f"v014/{folder}/{ITEM}/" if f"v014/{folder}/{ITEM}/" in text else f"v014/{folder}/{{item}}/"
        if f"{VERSION}/{folder}/{ITEM}/" in text:
            continue
        assert text.count(old) == 1, old
        text = text.replace(old, old.replace("v014", VERSION))
    file.write_text(text, encoding="utf-8", newline="\n")
print("DONE")
