"""LCG07: the desk pictures with the monitor's new picture (v002: one plain zoom, no pixels, the parts come out of the dark).
No rendering. On the way in the old desk picture nearest to the new camera is moved onto it, so the zoom has no steps;
the monitor shows wall_##### (monitor_film_v002.py reveal). On the way out it shows wall_out. Reads desk_v001 (never changed).
Blender's Python (numpy): monitor_desk_v002.py DIR STEP W H [pictures 0,20,36]"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from monitor_zoom import JOIN, Zoom, old_camera

out, step, W, H = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
APP = Path(r"F:\3Dassetgenerator\mindpros_web\app")
OLD = APP / "public/cinematic/LCG07/_group/desk_v001"
S = json.loads((APP / "src/experiences/LCG07-Government/story/story.json").read_text(encoding="utf-8"))
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
mix = lambda a, b, k: a + (b - a) * k


def ss(a, b, x):
    v = np.clip((x - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def warp(T):                                                     # track() of clock.js for one value
    K = S["w0"]
    n = len(K) - 1
    d = [(K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]) for i in range(n)]
    h = [K[i + 1][0] - K[i][0] for i in range(n)]
    m = [0] + [0 if d[i - 1] * d[i] <= 0 else math.copysign(min(abs((d[i - 1] * h[i] + d[i] * h[i - 1]) / (h[i - 1] + h[i])), 2.6 * min(abs(d[i - 1]), abs(d[i]))), d[i]) for i in range(1, n)] + [0]
    T = clamp(T, K[0][0], K[n][0])
    i = 0
    while i < n - 1 and T > K[i + 1][0]:
        i += 1
    s = (T - K[i][0]) / h[i]
    return (2 * s**3 - 3 * s**2 + 1) * K[i][1] + (s**3 - 2 * s**2 + s) * h[i] * m[i] + (3 * s**2 - 2 * s**3) * K[i + 1][1] + (s**3 - s**2) * h[i] * m[i + 1]


T15, H0, UNIT, PITCH, D = math.tan(math.radians(15)), 81 / 16, .7 / 16, S["pitch"], S["desk"]
AIM, FACE = (.52, .228, .338), (-.33, .1, .94)


def camera(T, t):                                                # the way back out, unchanged
    far = math.exp(mix(math.log(H0 * UNIT / (2 * T15)), math.log(1.45), ss(44.3, 47.4, t)))
    go, turn = ss(47.3, 50.3, t), ss(47.1, 49.6, t)
    near = [v + f * .3 for v, f in zip(AIM, FACE)]
    return (near[0] * go, near[1] * go, mix(far, near[2], go)), tuple(v * (turn if i < 2 else go) for i, v in enumerate(AIM)), mix(30, 26, go)


load = lambda f: np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255
wall_out, zoom = load(out / "wall_out.png"), Zoom(S)
N = 3
ys, xs = np.mgrid[0:H * N, 0:W * N]
sx, sy = (xs + .5) / (W * N) * 2 - 1, 1 - (ys + .5) / (H * N) * 2


def pick(a, u, v, smooth=True):
    h, w = a.shape[:2]
    x, y = np.clip(u * w - .5, 0, w - 1.001), np.clip((1 - v) * h - .5, 0, h - 1.001)
    if not smooth:
        return a[y.round().astype(int), x.round().astype(int)]
    i, j = x.astype(int), y.astype(int)
    f, g = (x - i)[..., None], (y - j)[..., None]
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g


def small(a):
    return a.reshape(H, N, W, N, -1).mean((1, 3))


def rays(cam):                                                    # place, view direction, right, up, size of the view
    p, q = np.array(cam[0], float), np.array(cam[1], float)
    f = (q - p) / np.linalg.norm(q - p)
    r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    return p, f, r, np.cross(r, f), math.tan(math.radians(cam[2]) / 2)


def on_glass(cam):                                               # where every point of the picture lies on the plane of the screen
    p, f, r, u, k = rays(cam)
    ray = f + sx[..., None] * k * W / H * r + sy[..., None] * k * u
    s = -p[2] / np.where(np.abs(ray[..., 2]) < 1e-6, -1e-6, ray[..., 2])
    return s, p[0] + s * ray[..., 0], p[1] + s * ray[..., 1]


done = 0
only = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(0, 1320, step)
for i in [i for i in only if i / 15 < JOIN or i >= 1206]:
    T = i / 15
    if (out / f"f_{i:05}.png").exists():
        continue
    way_in = T < JOIN
    n = round(zoom.time(T) * 15) if way_in else i
    old = load(OLD / f"f_{n:05}.webp")
    if i < 1290:
        cam = zoom.camera(T) if way_in else camera(T, warp(T))
        s, x, y = on_glass(cam)
        if way_in:                                               # the old picture, seen from the new camera
            p, f, r, u_, k = rays(old_camera(S["desk"], S["pitch"], n / 15))
            d = np.stack((x - p[0], y - p[1], np.full_like(x, -p[2])), -1)
            z = d @ f
            a, b = (d @ r) / z / k / W * H / 2 + .5, (d @ u_) / z / k / 2 + .5
            seen = ((a > 0) & (a < 1) & (b > 0) & (b < 1))[..., None]
            old = small(np.where(seen, pick(old, a, b), .035))    # beyond the edge of the old picture: the dark wall
        else:
            old = np.asarray(Image.fromarray((old * 255).round().astype("uint8")).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        u, v = x / .39375 + .5, y / .7 + .5
        inside = ((s > 0) & (u > 0) & (u < 1) & (v > 0) & (v < 1)).astype(np.float32)
        if inside.any():
            a, tall, wide = wall_out, 1., 1.
            if way_in:
                a, (tall, wide) = load(out / f"wall_{i:05}.png"), zoom.part(T)
            pic = pick(a, (u - .5) / wide + .5, (v - .5) / tall + .5)
            m = small(inside[..., None])
            old = old * (1 - m) + small(pic * inside[..., None])
    Image.fromarray((np.clip(old, 0, 1) * 255).round().astype("uint8")).resize((W, H)).save(out / f"f_{i:05}.png")
    done += 1
print("DESK", done, "pictures; way in ends at old time", round(zoom.end, 4), "slope", round(zoom.slope, 4))
