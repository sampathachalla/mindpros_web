"""The main monitor's screen in the pictures of the LCG07 and LCG08 films, without Blender: the
films show an old dashboard there. screen_off() darkens it, so that the website can lay the live
products' carousel on it. Cameras: view_at() of film07.py and the keys of s00() in film08.py.
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

STORY = json.loads(Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG07-Government\story\story.json").read_text())
FPS = 15
DARK = (3, 4, 7)
# Corners in the desk file, metres: top left, top right, bottom right, bottom left (AST_005_Screen).
X0, X1, Y, Z0, Z1 = -.3399, .3601, .1529, .9396, 1.3336
LEFT = np.array([-.58925, .28325, 1.1569])  # middle of the left screen, the origin of film07.py
TURN = .3176
WEBCAM = np.array([.0101, .1678, 1.3406])  # the origin of film08.py
AIM, FACING, DISTANCE = (.52, .228, .338), (-.33, .1, .94), .3
mix = lambda a, b, k: a + (b - a) * k
soft = lambda x: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, x)))


def corners(border=0.):
    a, b, c, d = X0 + border, X1 - border, Z0 + border, Z1 - border
    return np.array([(a, Y, d), (b, Y, d), (b, Y, c), (a, Y, c)])


def track(keys):
    n, dim, tan = len(keys) - 1, len(keys[0]) - 1, []
    for i, k in enumerate(keys):
        row = [0] * dim
        if 0 < i < n:
            a, b = keys[i - 1], keys[i + 1]
            d0, d1 = k[0] - a[0], b[0] - k[0]
            for j in range(dim):
                p, q = (k[j + 1] - a[j + 1]) / d0, (b[j + 1] - k[j + 1]) / d1
                m = (p * d1 + q * d0) / (d0 + d1)
                row[j] = 0 if p * q <= 0 else math.copysign(min(abs(m), 2.6 * min(abs(p), abs(q))), m)
        tan.append(row)

    def at(t):
        i = max([j for j in range(n) if t >= keys[j][0]], default=0)
        a, b = keys[i], keys[i + 1]
        h = b[0] - a[0]
        s = (t - a[0]) / h
        q, c = s * s, s * s * s
        return [(2 * c - 3 * q + 1) * a[j + 1] + (c - 2 * q + s) * h * tan[i][j] + (3 * q - 2 * c) * b[j + 1] + (c - q) * h * tan[i + 1][j] for j in range(dim)]
    return at


warp0 = track(STORY["w0"])


class Camera:
    """Place and look-at point in the desk file, and the picture's width at distance 1."""

    def __init__(self, pos, look, angle):
        self.pos = np.array(pos, float)
        ahead = np.array(look, float) - self.pos
        self.ahead = ahead / np.linalg.norm(ahead)
        right = np.cross(self.ahead, [0, 0, 1])
        self.right = right / np.linalg.norm(right)
        self.up = np.cross(self.right, self.ahead)
        self.wide, self.shift = 2 * math.tan(math.radians(angle) / 2) * 16 / 9, (0, 0)

    @classmethod
    def of(cls, c):
        """A camera of cams.json (fly_to_section.py)."""
        m, self = np.array(c["matrix"]), cls.__new__(cls)
        self.pos, self.right, self.up, self.ahead = m[:3, 3], m[:3, 0], m[:3, 1], -m[:3, 2]
        self.wide, self.shift = 36 / c["lens"], c["shift"]
        return self

    def see(self, point):
        """x, y (shares of the picture) and the share of the width that one metre takes there."""
        v = np.asarray(point) - self.pos
        z = v @ self.ahead
        return np.array([.5 + v @ self.right / z / self.wide - self.shift[0], .5 - (v @ self.up / z / self.wide - self.shift[1]) * 16 / 9, 1 / (z * self.wide)])

    def quad(self, border=0.):
        """The screen's corners in the picture; None when one lies behind the camera."""
        p = corners(border)
        return None if min((q - self.pos) @ self.ahead for q in p) < .02 else np.array([self.see(q)[:2] for q in p])


def government(i):
    """Camera of picture i of the LCG07 film, None where it does not show the desk."""
    T = i / FPS
    t = warp0(T)[0]
    t15, h0, unit, d = math.tan(math.radians(15)), 81 / 16, .7 / 16, STORY["desk"]
    if t < 5.55:
        end = 14 * STORY["pitch"] * unit / (2 * t15)
        k = min(1, max(0, (T - 1.6) / 4))
        q, o = k * k * (1.6 - .6 * k), 1 - soft((T - 1.2) / 2.8)
        side = -.27 * soft(T / 1.1) * o
        pos = (d["pos"][0] * o + side * .5, 0, math.exp(mix(math.log(d["pos"][2]), math.log(end), q)))
        look, angle = (d["look"][0] * o + side, 0, 0), mix(d["fov"], 30, soft(T / 4))
    elif t >= 44.3:
        far = math.exp(mix(math.log(h0 * unit / (2 * t15)), math.log(1.45), soft((t - 44.3) / 3.1)))
        go, turn = soft((t - 47.3) / 3), soft((t - 47.1) / 2.5)
        near = [a + f * DISTANCE for a, f in zip(AIM, FACING)]
        pos, look = (near[0] * go, near[1] * go, mix(far, near[2], go)), [v * (turn if j < 2 else go) for j, v in enumerate(AIM)]
        angle = mix(30, 26, go)
    else:
        return None
    c, s = math.cos(TURN), math.sin(TURN)
    desk = lambda v: LEFT + np.array([c * v[0] + s * v[2], s * v[0] - c * v[2], v[1]])
    return Camera(desk(pos), desk(look), angle)


people0 = track([(0, -5.8, -342, 74.3, .2, -43.2, 44.3, 26), (.9, 30, -318, 82, 0, -62, 44, 25), (1.9, 268, -385, 146, 0, -120, 40, 27)])


def people(i):
    """Camera of picture i of the LCG08 film, in its first 1.2 seconds."""
    T = i / FPS
    v = people0(T)
    p, q = np.array(v[:3]) / 1000, np.array(v[3:6]) / 1000
    far = np.linalg.norm(q - p)
    sway = lambda a, b: (math.sin(T * a) + math.sin(T * a * 1.7 + b)) * .0012 * far
    return Camera(WEBCAM + p + [sway(.7, 1), 0, sway(.9, 2)], WEBCAM + q, v[6])


def screen_off(im, quad, share=1.):
    """The picture with the main monitor's screen dark. quad: corners as shares of the picture."""
    if quad is None:
        return im
    w, h = im.size
    # Clip far away corners: only what lies near the picture matters.
    pts = [(min(20, max(-20, x)) * w * 2, min(20, max(-20, y)) * h * 2) for x, y in quad]
    mask = Image.new("L", (w * 2, h * 2))
    ImageDraw.Draw(mask).polygon(pts, fill=round(255 * share))
    mask = mask.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(w / 1600))
    return Image.composite(Image.new("RGB", (w, h), DARK), im, mask)
