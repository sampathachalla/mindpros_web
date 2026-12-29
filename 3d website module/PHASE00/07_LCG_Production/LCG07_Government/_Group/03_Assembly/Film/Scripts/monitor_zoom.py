"""LCG07: the way into the upright monitor (owner, 2026-12-27): one plain zoom, no pixels. Shared by monitor_film_v002.py
and monitor_desk_v002.py. Up to KEEP the camera is that of the desk pictures (the click on the homepage joins it);
then it slows down and at JOIN stands exactly where the camera inside starts. No packages needed."""
import math

KEEP, JOIN, FOV, CLOSE = 2.7, 5.0, 50, 16.786
T15 = math.tan(math.radians(15))
UNIT = .7 / 16
RATE = .045                                                      # how fast the camera inside starts (share per second)
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
mix = lambda a, b, k: a + (b - a) * k


def ss(a, b, x):
    v = clamp((x - a) / (b - a))
    return v * v * (3 - 2 * v)


def old_camera(D, pitch, T):                                     # director.js, desk part
    end = 14 * pitch * UNIT / (2 * T15)
    k = clamp((T - 1.6) / 4)
    q, o = k * k * (1.6 - .6 * k), 1 - ss(1.2, 4, T)
    side = -.27 * ss(0, 1.1, T) * o
    return (D["pos"][0] * o + side * .5, 0, math.exp(mix(math.log(D["pos"][2]), math.log(end), q))), (D["look"][0] * o + side, 0, 0), mix(D["fov"], 30, ss(0, 4, T))


def half(cam):                                                   # half of the height that is seen on the screen, metres
    return cam[0][2] * math.tan(math.radians(cam[2]) / 2)


class Zoom:
    def __init__(self, story):
        self.D, self.pitch = story["desk"], story["pitch"]
        goal = .35 * math.tan(math.radians(CLOSE) / 2) / math.tan(math.radians(FOV) / 2)
        a, b = KEEP, 5.
        for _ in range(60):
            m = (a + b) / 2
            a, b = (m, b) if half(old_camera(self.D, self.pitch, m)) > goal else (a, m)
        self.end = b
        self.slope = RATE * .01 / math.log(half(old_camera(self.D, self.pitch, b - .01)) / goal)

    def time(self, T):                                           # where the desk pictures stand at story time T
        if T <= KEEP:
            return T
        h, s = JOIN - KEEP, clamp((T - KEEP) / (JOIN - KEEP))
        return (2 * s**3 - 3 * s**2 + 1) * KEEP + (s**3 - 2 * s**2 + s) * h + (3 * s**2 - 2 * s**3) * self.end + (s**3 - s**2) * h * self.slope

    def camera(self, T):
        p, q, fov = old_camera(self.D, self.pitch, self.time(T))
        k = 1 - ss(KEEP, JOIN, T)                                # ends exactly in front of the middle
        return (p[0] * k, 0, p[2]), (q[0] * k, 0, 0), fov

    def part(self, T):                                           # share of the screen's height and width that has to be rendered
        v = min(1., 1.15 * half(self.camera(T)) / .35 + .06)
        return v, min(1., v * (16 / 9) ** 2)
