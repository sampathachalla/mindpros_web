"""Phase 00: the desk pictures of the LCG07 and LCG08 films as the website needs them. No rendering.
1. The main monitor is dark in them: the website lays the live products' carousel on it.
2. The end of the LCG07 film shows the webcam of the LCG08 film, not a stand-in, and stops exactly
   on the first picture of LCG08. The webcam pictures are those of the click on the webcam
   (fly_to_section_film.py), laid on the place and size of the one in the film.
python webcam_tail.py IN_DIR APP_DIR     (IN_DIR: fly_to_section_v001, whose webcam move ends on the first picture of LCG08; needs Pillow and numpy)
Reads LCG07 film_v001 and LCG08 draft_v002; writes LCG07/_group/desk_v001, LCG08/_group/start_v001
and LCG07-Government/story/mainScreen.json (where the screen stands in every picture).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from film_screens import Camera, government, mix, people, screen_off, soft

FIRST, TOTAL = 1282, 1320
CAMERA_BY, ROOM_BY = 1291, 1314  # the real webcam is there by, its darker room is there by
DESK = [*range(0, 84), *range(1206, TOTAL)]  # pictures of the LCG07 film that show the desk
START = 18  # pictures of the LCG08 film in which the monitor is still lit
FACE = np.array([.0101, .1198, 1.3846])  # middle of the webcam's face in the desk file, metres
RADIUS = .034  # its size, with a margin
CLOSE = -.005  # close to the webcam the glass around the screen is lit too

src, app = Path(sys.argv[1]) / "webcam", Path(sys.argv[2])
public = app / "public/cinematic"
film, out, start = public / "LCG07/_group/film_v001", public / "LCG07/_group/desk_v001", public / "LCG08/_group/start_v001"
out.mkdir(exist_ok=True)
start.mkdir(exist_ok=True)
cams = {int(f): Camera.of(c) for f, c in json.loads((src / "cams.json").read_text())["cams"].items()}
have = [f for f in range(29, 45) if (src / f"c_{f:04d}.png").exists()]
places = {f: cams[f].see(FACE) for f in have}
last = government(TOTAL - 1).see(FACE)
print("film ends", last.round(4), "webcam film starts", places[have[-1]].round(4))
W, H = 1280, 720
yy, xx = np.mgrid[0:H, 0:W]


def with_webcam(i, old):
    x, y, s = government(i).see(FACE) + (places[have[-1]] - last) * soft((i - FIRST) / (TOTAL - 1 - FIRST))
    f = have[-1] if i == TOTAL - 1 else min(have, key=lambda n: abs(math.log(places[n][2] / s)))
    px, py, ps = places[f]
    k = s / ps
    new = screen_off(Image.open(src / f"c_{f:04d}.png").convert("RGB"), cams[f].quad(CLOSE))
    # picture point -> point of the webcam picture; past its edge the edge goes on (the wall is made of upright slats)
    sx = np.clip(((xx + .5 - x * W) / k + px * W) * new.width / W - .5, 0, new.width - 1)
    sy = np.clip(((yy + .5 - y * H) / k + py * H) * new.height / H - .5, 0, new.height - 1)
    a = np.asarray(new).astype(float)
    x0, y0 = np.minimum(sx.astype(int), new.width - 2), np.minimum(sy.astype(int), new.height - 2)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    a = (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy
    r = np.hypot(xx - x * W, yy - y * H) / (RADIUS * s * W)
    camera, room = soft((i - FIRST + 1) / (CAMERA_BY - FIRST)), soft((i - FIRST + 1) / (ROOM_BY - FIRST))
    alpha = (room + (camera - room) * np.clip((1.6 - r) / .6, 0, 1))[..., None]
    return Image.fromarray((np.asarray(old) * (1 - alpha) + a * alpha).round().astype("uint8"))


screen = {}
for i in DESK:
    camera = government(i)
    im = screen_off(Image.open(film / f"f_{i:05}.webp").convert("RGB"), camera.quad())
    if i >= FIRST:
        im = with_webcam(i, im)
    im.save(out / f"f_{i:05}.webp", quality=86, method=4)
    q = camera.quad(.0025)
    if q is not None and q[:, 0].min() < 1 and q[:, 0].max() > 0 and q[:, 1].min() < 1:
        screen[i] = [round(float(v), 5) for v in q.flat]
for i in range(START):
    im = Image.open(public / f"LCG08/_group/draft_v002/f_{i:05}.webp").convert("RGB")
    screen_off(im, people(i).quad(CLOSE), min(1, (START - i) / 6)).save(start / f"f_{i:05}.webp", quality=86, method=4)
(app / "src/experiences/LCG07-Government/story/mainScreen.json").write_text(json.dumps(screen, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
print(len(screen), "pictures with the screen, from", min(screen), "to", max(screen), "MB", round(sum(p.stat().st_size for d in (out, start) for p in d.glob("*.webp")) / 1e6, 2))
