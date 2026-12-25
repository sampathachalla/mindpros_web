"""LCG07 The World Within: clocks, camera keys, seeds and layout. Plain Python, no Blender: used by the Sculta
generator, the Blender world and the web export. Numbers come from LCG07_source_2026-12-24/scene.js.
Positions are Blender world metres (x right, y into the picture, z up). T = story time, t = scene time."""
import math

DUR = 88
PLOT = (16, -14, 8)            # the empty plot: centre x, y, half size
TEX = (3, 120, 8.6)            # Texas
HX, HT, HALLY = (-8.4, -2.8, 2.8, 8.4), (44.0, 45.9, 47.8, 49.7), 210     # credential platforms, story time each lights up
WPOS, WLOOK, WFOV = (0, -112, 40), (0, -26, 0), 50                        # wallpaper camera (9:16)
SW, SH, PITCH = 9, 16, 9 / 271                                            # screen in guide units; one pixel
H0 = SW * 9 / 16
WF = math.degrees(2 * math.atan(math.tan(math.radians(WFOV / 2)) * H0 / SH))
SCENES = {                     # id: story from, to, pictures
    "TR_LCG06_to_LCG07": (0, 7.6, 120), "P05-C01": (7.6, 20.6, 180), "P05-C02": (20.6, 37, 150),
    "P05-C03": (37, 54.3, 180), "P05-C04": (54.3, 76, 180), "TR_LCG07_to_LCG08": (76, 88, 150)}
W0 = [(0, 0), (5, 5), (7.3, 6.8), (9.4, 8.7), (13, 11.4), (17.2, 13.6), (21, 17.4), (24.2, 20.2), (25.9, 20.6), (28, 21.4), (36, 22.5),
      (41.4, 25.5), (43.6, 26.9), (53, 29.4), (54.3, 30.2), (59.6, 31.7), (63.4, 33.8), (67.4, 36.2), (71.4, 38.4), (75.4, 40.2), (78, 42.2),
      (80.4, 44.3), (84.2, 47.6), (88, 51)]


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ss(a, b, x):
    x = clamp((x - a) / (b - a))
    return x * x * (3 - 2 * x)


def mix(a, b, k):
    return a + (b - a) * k


def rng(seed):
    """The guide's seeded generator (mulberry32): same seed, same city."""
    m, s = 0xFFFFFFFF, seed

    def nxt():
        nonlocal s
        s = (s + 0x6D2B79F5) & m
        v = ((s ^ s >> 15) * (1 | s)) & m
        v = ((v + (((v ^ v >> 7) * (61 | v)) & m)) & m) ^ v
        return (v ^ v >> 14) / 4294967296
    return nxt


def track(keys):
    """Smooth path through (time, values) keys, never overshooting."""
    n, dim = len(keys), len(keys[0][1])
    tan = [[0.0] * dim for _ in keys]
    for i in range(1, n - 1):
        d0, d1 = keys[i][0] - keys[i - 1][0], keys[i + 1][0] - keys[i][0]
        for j in range(dim):
            p, q = (keys[i][1][j] - keys[i - 1][1][j]) / d0, (keys[i + 1][1][j] - keys[i][1][j]) / d1
            if p * q > 0:
                m = (p * d1 + q * d0) / (d0 + d1)
                tan[i][j] = math.copysign(min(abs(m), 2.6 * min(abs(p), abs(q))), m)

    def at(t):
        t = clamp(t, keys[0][0], keys[-1][0])
        i = 0
        while i < n - 2 and t > keys[i + 1][0]:
            i += 1
        h = keys[i + 1][0] - keys[i][0]
        s = (t - keys[i][0]) / h
        s2, s3 = s * s, s * s * s
        return [(2 * s3 - 3 * s2 + 1) * keys[i][1][j] + (s3 - 2 * s2 + s) * h * tan[i][j] + (3 * s2 - 2 * s3) * keys[i + 1][1][j]
                + (s3 - s2) * h * tan[i + 1][j] for j in range(dim)]
    return at


_warp = track([(T, (t,)) for T, t in W0])


def warp(T):
    return _warp(T)[0]


def unwarp(t):
    a, b = 0.0, DUR
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if warp(m) < t else (a, m)
    return a


# scene time, camera xyz, look-at xyz, vertical field of view
KEYS_B = [(k[0], k[1:]) for k in [
    (6.7, *WPOS, *WLOOK, WF), (8.9, -6, -58, 20, 4, -14, 0, 32), (11.4, -7, -39, 17, 5, -9, 0, 39), (13.6, -5, -34, 12.5, 4.5, -6, 1, 40),
    (15, 0, -7, 3.2, 0, 20, 4, 46), (16.2, 0, 24, 3.2, 0, 62, 4.6, 46), (17.4, -.6, 60, 5, 0, 110, 8.4, 46), (19, -5.4, 90, 7.4, -1.2, 120, 8, 41),
    (20.6, -4.8, 92, 7.3, -.8, 120, 7.9, 40), (21.4, 8.2, 91, 7.2, 12.4, 120, 7.7, 41), (22.5, 9.4, 93, 7.5, 13.2, 120, 7.7, 40),
    (24, 0, 124, 5, 0, 160, 4.8, 48), (25.5, 0, 160, 4.2, 0, 205, 4.4, 48), (26.9, 0, 187, 6, 0, 210, 1.2, 42), (30.2, 0, 188.6, 5.7, 0, 210, 1.2, 41)]]
KEYS_C = [(k[0], k[1:]) for k in [
    (29.2, -24, -132, 92, 0, 0, -6, 42), (31.7, -6, -51, 27, 9, -14, 1.5, 36), (36, 2, -49, 23, 9.4, -14, 2.6, 35),
    (40.2, 10, -46, 20, 10.5, -13, 3, 35), (42.2, 4, -70, 26, 4, -18, 1, 30), (44.3, *WPOS, *WLOOK, WF)]]
cam_b, cam_c = track(KEYS_B), track(KEYS_C)


def times(scene):
    """Story time of every picture: evenly spaced in scene time, so a reading stop costs few pictures."""
    a, b, n = SCENES[scene]
    s0, s1 = warp(a), warp(b)
    return [a if i == 0 else b if i == n - 1 else unwarp(mix(s0, s1, i / (n - 1))) for i in range(n)]


def pace(scene, step=0.5):
    """[scroll progress, share of the pictures] pairs for the site's FrameSequencePlayer."""
    a, b, _ = SCENES[scene]
    s0, s1, n = warp(a), warp(b), math.ceil((b - a) / step)
    return [[round(i / n, 4), round((warp(mix(a, b, i / n)) - s0) / (s1 - s0), 4)] for i in range(n + 1)]


def city():
    """Lots of the district: (x, y, w, d, height, kind 0..1, seed). Same places and sizes as the guide."""
    r, lots = rng(11), []
    for i in range(-8, 8):
        for j in range(-8, 8):
            x, z = i * 8 + 4, j * 8 + 2
            ave = abs(x) < 5
            if ave:
                x = math.copysign(5.6, x)
            if math.hypot(x, z) > 61 or (abs(x - 16) < 10 and abs(z - 14) < 10) or (abs(x) < 20 and -32 < z < -4):
                continue
            back, front = clamp((26 - z) / 80), z > 20 or (ave and z > -3)
            if front:
                h = .6 + r() * .7 if 7 < x < 28 and z < 36 else 1 + r() * 1.6
            else:
                h = 2 + r() * 3.2 + back * back * 12 * r() + back * 3
            w = 3.4 if ave else 4.2 + r() * 1.6
            d, s = 4.2 + r() * 1.6, r()
            px = x + (0 if ave else (r() - .5) * .6)
            pz = z + (r() - .5) * .6
            lots.append((px, -pz, w, d, h, r(), s))
    return lots


def streets():
    """Lines of light: (x0, y0, x1, y1, flow seed, width)."""
    L = []

    def seg(x0, z0, x1, z1, s, w=.16):
        L.append((x0, -z0, x1, -z1, s, w))
    for i in range(-7, 8):
        c, m = i * 8, math.sqrt(max(0, 62 * 62 - (i * 8) ** 2))
        if i == 0:
            continue
        if c == 16:
            seg(c, -m, c, -32, .3), seg(c, -4, c, 6, .8), seg(c, 22, c, m, .7)
        elif abs(c) < 20:
            seg(c, -m, c, -32, .3), seg(c, -4, c, m, .8)
        else:
            seg(c, -m, c, m, .3 if i & 1 else .8)
    for j in range(-7, 8):
        c = j * 8 - 2
        m = math.sqrt(max(0, 62 * 62 - c * c))
        if c == 14:
            seg(-m, c, 8, c, .3), seg(24, c, m, c, .7)
        elif -32 < c < -4:
            seg(-m, c, -20, c, .3), seg(20, c, m, c, .8)
        else:
            seg(-m, c, m, c, .3 if j & 1 else .8)
    seg(-2.2, 60, -2.2, -2, .8, .14), seg(2.2, 60, 2.2, -2, .8, .14)
    return L


_TX = [(-103.04, 36.5), (-100, 36.5), (-100, 34.56), (-99.2, 34.3), (-98.6, 34.15), (-98.1, 34.13), (-97.95, 33.9), (-97.2, 33.85), (-96.9, 33.95),
       (-96.6, 33.85), (-95.9, 33.87), (-95.5, 33.9), (-95.2, 33.95), (-94.5, 33.65), (-94.04, 33.55), (-94.04, 31.99), (-93.8, 31.6), (-93.55, 31.2),
       (-93.7, 30.6), (-93.72, 30.1), (-93.85, 29.7), (-94.7, 29.35), (-95.1, 29.1), (-95.9, 28.6), (-96.5, 28.35), (-97, 27.95), (-97.3, 27.5),
       (-97.4, 26.9), (-97.2, 26.3), (-97.15, 25.95), (-97.6, 25.88), (-98.2, 26.05), (-98.8, 26.35), (-99.15, 26.5), (-99.3, 26.9), (-99.5, 27.5),
       (-99.85, 27.8), (-100.3, 28.3), (-100.65, 28.95), (-100.8, 29.25), (-101.4, 29.77), (-102.3, 29.88), (-102.7, 29.7), (-102.85, 29.35),
       (-103.15, 28.98), (-104, 29.3), (-104.5, 29.65), (-104.9, 30.55), (-105.4, 30.85), (-106.2, 31.47), (-106.53, 31.78), (-106.62, 32), (-103.06, 32)]
TX = [((a + 100.1) * .857 * 1.2, (b - 31.2) * 1.2) for a, b in _TX]


def inside(x, y):
    c, j = False, len(TX) - 1
    for i, (a, b) in enumerate(TX):
        d, e = TX[j]
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            c = not c
        j = i
    return c


# the project on the plot: x, y offset from the plot centre, w, d, h, delay
PROJECT = [(-4.6, 4.2, 4.4, 5, 9.5, 0), (1.2, 4.8, 4.6, 4, 13, .12), (5.4, -.2, 3, 6.4, 7, .24), (-5, -2.6, 3.4, 4.6, 5.5, .34), (.2, -.2, 3.6, 3.2, 3.2, .42)]
TEAM = [(-1.8, -5.6), (1.6, -6), (-6.6, -6.2), (4.2, -5.4), (6.7, -5.4), (-1.9, -2.7), (2.7, 1.4), (-1.7, 1.6), (2.9, -2.6)]
LINKS = [(0, 1), (0, 5), (1, 8), (3, 8), (3, 4), (2, 0), (5, 7), (6, 8), (6, 7), (5, 8)]

if __name__ == "__main__":
    r = rng(11)
    got = [round(r(), 10) for _ in range(3)]
    assert got == [0.5115870486, 0.5299464082, 0.6081185641], got
    want = {0: 0, 7.6: 7.06, 20.6: 17.01, 37: 22.92, 54.3: 30.20, 76: 40.61, 88: 51}
    assert all(abs(warp(T) - v) < .006 for T, v in want.items())
    print("lots", len(city()), "streets", len(streets()), "clocks and seeds match the guide")
