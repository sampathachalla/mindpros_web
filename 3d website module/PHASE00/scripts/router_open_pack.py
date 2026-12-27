"""Phase 00 and LCG06: the pictures of router_open.py for the website.
python router_open_pack.py IN_DIR APP_DIR     (needs numpy and opencv)
1. The click on the desk: pictures 1 to 60 as phase00/v015/zoom/router and zoom-mobile/router. The last 15 show
   the router already opening: over them the page changes over to the film (DeskZoom.jsx, `runs`).
   The website lays the live monitors on them (screens in pc-screen/v001/desk.json).
2. LCG06, way in: pictures 45 to 152 as LCG06/_group/enter_v002 (0 to 107, 30 a second). Here the portrait
   monitor's picture is laid on, as DeskScreens.jsx does it, and the end melts into the first room of the film
   (IN_DIR/board, world06.py mode `through` with cams.json).
Run it again when the portrait monitor or the first picture of LCG06 changes.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

JOIN, LAST, ZOOM, VERSION = 45, 152, 60, "v015"
MELT = (139, 153)  # the pictures between which the film's first room comes in
src, public = Path(sys.argv[1]), Path(sys.argv[2]) / "public/cinematic"
desk, film = public / "phase00", public / "LCG06/_group/enter_v002"
screens = json.loads((src / "screens.json").read_text())
masks = json.loads((src / "masks.json").read_text())


def read(path, size=None):
    im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f"missing {path}")
    return cv2.resize(im, size, interpolation=cv2.INTER_AREA) if size else im


def write(path, im, quality):
    ok, data = cv2.imencode(".webp", im, [cv2.IMWRITE_WEBP_QUALITY, quality])
    assert ok
    data.tofile(path)


def on_screen():
    """The picture of the portrait monitor with the filter of workstation.css: brightness(1.35) saturate(1.1)."""
    im = np.clip(read(desk / "screens/left-government.webp").astype(np.float32) / 255 * 1.35, 0, 1)
    grey = (im * (.072, .715, .213)).sum(2, keepdims=True)  # blue, green, red
    return np.clip(grey + (im - grey) * 1.1, 0, 1)


CITY = on_screen()


def with_city(im, n):
    q = screens[str(n)].get("left")
    if not q:
        return im
    h, w = im.shape[:2]
    ch, cw = CITY.shape[:2]
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]]), np.float32(q).reshape(4, 2) * np.float32([w, h]))
    scale = max(1, int(cw / max(1, abs(q[2] - q[0]) * w)))  # soften first, or thin lines flicker
    city = cv2.blur(CITY, (scale, scale)) if scale > 1 else CITY
    lit = cv2.warpPerspective(city, m, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    rows = masks.get(str(n))
    if rows:
        free = 1 - np.float32([[float(c) for c in r] for r in rows])
        free = cv2.resize(free, (cw, ch), interpolation=cv2.INTER_LINEAR)
        lit *= cv2.warpPerspective(free, m, (w, h), flags=cv2.INTER_LINEAR)[..., None]
    a = im.astype(np.float32) / 255
    return ((1 - (1 - a) * (1 - lit)) * 255).round().astype(np.uint8)


def one(n):
    im = read(src / f"p_{n:04d}.png")
    if n <= ZOOM:
        write(desk / VERSION / "zoom/router" / f"frame_{n:04d}.webp", im, 86)
        write(desk / VERSION / "zoom-mobile/router" / f"frame_{n:04d}.webp", cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA), 82)
    if n >= JOIN:
        small = cv2.resize(with_city(im, n), (1280, 720), interpolation=cv2.INTER_AREA)
        x = min(1, max(0, (n - MELT[0]) / (MELT[1] - MELT[0])))
        k = x * x * (3 - 2 * x)
        if k:
            small = cv2.addWeighted(small, 1 - k, read(src / "board" / f"w_{n:04d}.png", (1280, 720)), k, 0)
        write(film / f"f_{n - JOIN:05d}.webp", small, 86)


for d in (desk / VERSION / "zoom/router", desk / VERSION / "zoom-mobile/router", film):
    d.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(4) as pool:
    list(pool.map(one, range(1, LAST + 1)))

manifest_file, screens_file = desk / "manifest.json", desk / "pc-screen/v001/desk.json"
manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
for kind, folder, size in (("desktop", "zoom", (1920, 1080)), ("mobile", "zoom-mobile", (1280, 720))):
    manifest["zoom"][kind]["router"] = {"width": size[0], "height": size[1], "start": 1, "count": ZOOM, "pattern": f"{VERSION}/{folder}/router/frame_{{index:04}}.webp"}
manifest["zoom"].get("steps", {}).pop("router", None)  # 30 pictures a second need no growing in between
manifest_file.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
places = json.loads(screens_file.read_text(encoding="utf-8"))
places["zoom"]["router"] = {n: screens[n] for n in map(str, range(1, ZOOM + 1))}
screens_file.write_text(json.dumps(places, separators=(",", ":")), encoding="utf-8", newline="\n")
print("MB", round(sum(p.stat().st_size for d in (desk / VERSION, film) for p in d.rglob("*.webp")) / 1e6, 1))
