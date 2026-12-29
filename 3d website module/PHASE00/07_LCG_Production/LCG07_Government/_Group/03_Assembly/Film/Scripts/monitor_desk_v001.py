"""LCG07: the desk pictures with the new picture on the upright monitor. No rendering: the camera of every desk
picture is known (director.js), so the screen's place is worked out exactly and the wall picture is laid on it,
with its three-part pixels close up. Reads desk_v001 (never changed).
python monitor_desk_v001.py DIR STEP W H      DIR holds wall_in.png and wall_out.png; writes DIR/f_#####.png"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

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


def camera(T, t):
    if t < 20:
        end = 14 * PITCH * UNIT / (2 * T15)
        k = clamp((T - 1.6) / 4)
        q, o = k * k * (1.6 - .6 * k), 1 - ss(1.2, 4, T)
        side = -.27 * ss(0, 1.1, T) * o
        return (D["pos"][0] * o + side * .5, 0, math.exp(mix(math.log(D["pos"][2]), math.log(end), q))), (D["look"][0] * o + side, 0, 0), mix(D["fov"], 30, ss(0, 4, T))
    far = math.exp(mix(math.log(H0 * UNIT / (2 * T15)), math.log(1.45), ss(44.3, 47.4, t)))
    go, turn = ss(47.3, 50.3, t), ss(47.1, 49.6, t)
    near = [v + f * .3 for v, f in zip(AIM, FACE)]
    return (near[0] * go, near[1] * go, mix(far, near[2], go)), tuple(v * (turn if i < 2 else go) for i, v in enumerate(AIM)), mix(30, 26, go)


wall = {k: np.asarray(Image.open(out / f"wall_{k}.png").convert("RGB")).astype(np.float32) / 255 for k in ("in", "out")}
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


done = 0
for i in [i for i in range(0, 1320, step) if i < 90 or i >= 1206]:
    T, t = i / 15, warp(i / 15)
    if (out / f"f_{i:05}.png").exists() or 5.55 <= t < 20:
        continue
    file = OLD / f"f_{i:05}.webp"                                # missing once the screen fills the whole picture
    old = np.asarray((Image.open(file) if file.exists() else Image.new("RGB", (W, H))).convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    if i < 1290:
        p, q, fov = camera(T, t)
        p, q = np.array(p, float), np.array(q, float)
        f = (q - p) / np.linalg.norm(q - p)
        r = np.cross(f, (0, 1, 0))
        r /= np.linalg.norm(r)
        u_ = np.cross(r, f)
        k = math.tan(math.radians(fov) / 2)
        ray = f + sx[..., None] * k * W / H * r + sy[..., None] * k * u_
        s = -p[2] / np.where(np.abs(ray[..., 2]) < 1e-6, -1e-6, ray[..., 2])
        u, v = (p[0] + s * ray[..., 0]) / .39375 + .5, (p[1] + s * ray[..., 1]) / .7 + .5
        inside = ((s > 0) & (u > 0) & (u < 1) & (v > 0) & (v < 1)).astype(np.float32)
        if inside.any():
            a = wall["in" if t < 20 else "out"]
            pic = pick(a, u, v)
            cell = PITCH * UNIT / (2 * np.linalg.norm(p - q) * k / 1080)
            near = float(ss(3.2, 8, cell) * (1 if t < 20 else ss(44.3, 45, t)))
            if near > 0:
                gx, gy = (u - .5) * 9 / PITCH + .5, (v - .5) * 16 / PITCH + .5
                fx, fy = gx - np.floor(gx) - .5, gy - np.floor(gy) - .5
                row = 1 - ss(.385, .415, np.abs(fy))
                bars = sum((1 - ss(.12, .14, np.abs(fx + d))) * row * b for d, b in ((.31, .75), (0, 1.), (-.31, 1.25)))
                lit = pick(a, .5 + np.floor(gx) * PITCH / 9, .5 + np.floor(gy) * PITCH / 16) * np.clip(bars * 1.25 + .03, 0, 1.6)[..., None]
                pic = pic * (1 - near) + lit * near
            m = small(inside[..., None])
            old = old * (1 - m) + small(pic * inside[..., None])
    Image.fromarray((np.clip(old, 0, 1) * 255).round().astype("uint8")).save(out / f"f_{i:05}.png")
    done += 1
print("DESK", done, "pictures")
