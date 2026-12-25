"""Finished pictures -> WebP for the React page.  python pack.py APP_DIR [film|extra|join ...]   (all parts without a name)
film: Frames f_00030 to f_00944; join: the desk and the way to it (frames 0-29 and 945-989); extra: short ways, answers, exit without envelope.
Pictures that are newer than their WebP are packed again; the others are kept."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter
from finish import finish

HERE = Path(__file__).resolve().parents[1]
F, D, X = HERE / "Frames", HERE / "Desk", HERE / "Extra"
APP = Path(sys.argv[1])
OUT = APP / "public/cinematic/LCG09/_group/film_v001"
STORY = APP / "src/experiences/LCG09-Connectivity/story"
FIELDS = ("name", "email", "phone", "service", "message")


def save(im, name):
    im.save(OUT / f"{name}.webp", quality=80, method=4)


def stale(name, *src):
    p = OUT / f"{name}.webp"
    return all(s.exists() for s in src) and (not p.exists() or p.stat().st_mtime < max(s.stat().st_mtime for s in src))


def one(job):
    name, src = job
    if stale(name, src):
        save(finish(Image.open(src)), name)


def desk(i):
    """Picture i of the way from the keyboard to the desk; the film melts into the desk's own render in the first 15."""
    d = Image.open(D / f"d_{i:02}.png").convert("RGB")
    if i > 14:
        return finish(d)
    x = i / 14
    return finish(Image.blend(Image.open(F / f"f_{945 + i:05}.png").convert("RGB"), d, x * x * (3 - 2 * x)))


def join(job):
    name, i = job
    src = [D / f"d_{i:02}.png"] + ([F / f"f_{945 + i:05}.png"] if i < 15 else [])
    if stale(name, *src):
        save(desk(i), name)


def answers():
    """Only what an answer changes, with a soft edge, so two answers can lie over each other."""
    boxes = {}
    for n in FIELDS:
        ims = [finish(Image.open(X / f"{n}_{i:02}.png")) for i in range(12)]
        change = Image.new("L", ims[0].size)
        for im in ims[1:]:
            r, g, b = ImageChops.difference(im, ims[0]).split()
            change = ImageChops.lighter(change, ImageChops.lighter(r, ImageChops.lighter(g, b)))
        mask = change.filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(4))
        x0, y0, x1, y1 = mask.getbbox()
        w, h = mask.size
        boxes[n] = [round(v, 5) for v in (x0 / w, y0 / h, (x1 - x0) / w, (y1 - y0) / h)]
        for i, im in enumerate(ims):
            im.putalpha(mask)
            save(im.crop((x0, y0, x1, y1)), f"field_{n}_{i:02}")
    (STORY / "fields.json").write_text(json.dumps(boxes) + "\n")
    print("fields", boxes)


if __name__ == "__main__":
    parts = sys.argv[2:] or ["film", "join", "extra"]
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        if "film" in parts:
            list(pool.map(one, [(f"f_{f:05}", F / f"f_{f:05}.png") for f in range(30, 945)], chunksize=16))
        if "join" in parts:
            list(pool.map(join, [(f"f_{f:05}", round(44 * (1 - f / 30))) for f in range(30)] + [(f"f_{945 + i:05}", i) for i in range(45)]))
        if "extra" in parts:
            list(pool.map(one, [(f"clip_F{n}_{i:02}", X / f"F{n}_{i:02}.png") for n in (2, 3, 4) for i in range(14)] + [(f"skip_{i:02}", X / f"skip_{i:02}.png") for i in range(11)]))
    if "extra" in parts and all((X / f"{n}_11.png").exists() for n in FIELDS):
        answers()
    missing = [f for f in range(990) if not (OUT / f"f_{f:05}.webp").exists()]
    print("pictures", len(list(OUT.glob("*.webp"))), "MB", round(sum(p.stat().st_size for p in OUT.glob("*.webp")) / 1e6, 1), "missing", len(missing), missing[:3], missing[-3:])
