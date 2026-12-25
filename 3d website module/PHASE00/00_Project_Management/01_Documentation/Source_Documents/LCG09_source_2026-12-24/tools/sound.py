# Soundtrack: every sound is generated here. Reads out/cues.json, writes out/sound.wav.
import numpy as np, json, wave
from numpy.fft import rfft, irfft

SR = 48000
D = 128
N = SR * D
L = np.zeros(N + SR * 8, np.float32)
R = L.copy()
rng = np.random.default_rng(3)
wet = [np.zeros_like(L), np.zeros_like(L)]


def add(x, t, g=1, p=0, w=0.3):
    i = int(t * SR)
    x = x[: len(L) - i]
    n = len(x)
    a, b = np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)
    L[i : i + n] += x * g * a
    R[i : i + n] += x * g * b
    wet[0][i : i + n] += x * g * w * a
    wet[1][i : i + n] += x * g * w * b


T = lambda d: np.arange(int(d * SR)) / SR


def bp(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return irfft(
        rfft(x) * np.exp(-((lo / np.maximum(f, 1)) ** 4)) * np.exp(-((f / hi) ** 4)), len(x)
    )


def click(deep=0):
    t = T(0.35)
    n = rng.normal(size=len(t))
    k = rng.uniform(0.93, 1.07)
    x = (
        bp(n, 1500, 6500) * np.exp(-t * 260) * 1.1
        + np.sin(2 * np.pi * (150 - 60 * deep) * k * t)
        * np.exp(-t * (38 - 24 * deep))
        * (0.55 + deep * 0.9)
        + bp(n, 300, 1100) * np.exp(-t * 110) * 0.9
    )
    j = int(0.085 * SR)
    u = np.zeros_like(x)
    u[j:] = (bp(n, 2500, 8000) * np.exp(-t * 380))[:-j] * 0.45
    return x + u


def note(f, d, a=0.01, bright=1):
    t = T(d)
    x = sum(
        np.sin(2 * np.pi * f * m * t * (1 + 0.0004 * m))
        * np.exp(-t * (1.1 + 0.9 * m) / (d * 0.33))
        * c
        for m, c in ((1, 1), (2, 0.4 * bright), (3, 0.18 * bright), (4.02, 0.1 * bright))
    )
    return x * np.minimum(1, t / a) * np.minimum(1, (d - t) / 0.05)


def pad(f, d, a=2, r=2.5):
    t = T(d)
    x = 0
    for m in range(1, 7):
        for dt in (-0.0025, 0, 0.0028):
            x = x + np.sin(2 * np.pi * f * m * (1 + dt) * t + m * 2 + dt * 900) / m**1.7
    return x / 3 * np.clip(t / a, 0, 1) ** 1.3 * np.clip((d - t) / r, 0, 1) ** 1.3


def whoosh(d, lo=200, hi=1800):
    t = T(d)
    return bp(rng.normal(size=len(t)), lo, hi) * np.sin(np.pi * t / d) ** 2.5


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
C = json.load(open("out/cues.json"))
for k, t in C["press"]:
    deep = k == "Enter"
    add(
        click(1.0 if deep else 0.35 if k[0] in "*↑←→↓" else 0),
        t - 0.04,
        1.0 if deep else 0.95,
        0 if deep else rng.uniform(-0.35, 0.35),
        0.5,
    )
for a, b, n in C["type"]:
    for i in range(n):
        add(click(), a + (b - a) * i / n + rng.uniform(0, 0.02), 0.11, rng.uniform(-0.5, 0.5), 0.2)
# hum: from first press; inside glass it falls away
t = T(D)
hum = (
    np.sin(2 * np.pi * 55 * t)
    + 0.5 * np.sin(2 * np.pi * 110.2 * t)
    + 0.2 * np.sin(2 * np.pi * 165 * t)
) * 0.03 + bp(rng.normal(size=len(t)), 60, 240) * 0.05
env = np.interp(
    t,
    [0, 1.5, 2.5, 35, 37, 47.5, 49.5, 52, 115, 122, 126.5],
    [0, 0, 1, 1, 0.12, 0.12, 2.2, 1, 0.8, 0.8, 0],
)
add(hum * env, 0, 1, 0, 0.1)
# one new note per scene: D A E(9) F# B
SC = [(10, 30, 50), (30, 50, 57), (50, 72, 64), (72, 94, 66), (94, 113.5, 71)]
for i, (a, b, m) in enumerate(SC):
    add(note(hz(m + 12), 5), a + 0.1, 0.22, 0, 0.9)
    add(pad(hz(m), b - a + 2.5), a, 0.085, (-1) ** i * 0.25, 0.7)
    if i:
        add(pad(hz(SC[0][2]), b - a + 2.5) if i < 4 else pad(hz(50), 8), a, 0.06, 0, 0.6)
for i, t0 in enumerate(C["off"]):
    add(note(hz([62, 69, 74, 78, 81][i]), 4), t0, 0.2, [-0.0, -0.5, 0.1, -0.1, 0.4][i], 1)
# words, figures, network, city
for i, t0 in enumerate((16.1, 19.2, 22.3, 25.5)):
    add(whoosh(1.1, 600, 4000), t0 - 0.2, 0.16, 0, 0.5)
for i in range(7):
    add(
        note(hz([74, 78, 81, 83, 86, 88, 90][i]), 1.4),
        18.2 if i == 0 else 19.2 + 0.22 * i,
        0.07,
        -0.4 + 0.13 * i,
        0.8,
    )
for i in range(22):
    add(
        note(hz(rng.choice([86, 88, 90, 93, 95])), 0.9),
        22.3 + i * 0.07,
        0.025,
        rng.uniform(-0.8, 0.8),
        1,
    )
for i in range(18):
    add(click(0.3), 25.15 + i * 0.05, 0.13, rng.uniform(-0.6, 0.6), 0.4)
for a, d, g in (
    (2.2, 5.8, 0.10),
    (28, 2.2, 0.22),
    (34.6, 3, 0.28),
    (48, 2, 0.4),
    (49.6, 2.2, 0.42),
    (58.7, 1.4, 0.2),
    (62.3, 1.5, 0.14),
    (69.8, 2.2, 0.2),
    (92.7, 1.6, 0.2),
    (98.8, 2.2, 0.14),
    (112.9, 1, 0.2),
    (116, 3.2, 0.22),
):
    add(whoosh(d), a, g, 0, 0.5)
# conversation: call, pause, answer
t = T(1.0)
for f, t0, p in ((hz(69), 53.05, -0.4), (hz(74), 54.45, 0.4)):
    add(
        np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 6 * t))
        * np.sin(np.pi * t) ** 2
        * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)),
        t0,
        0.07,
        p,
        0.7,
    )
for a in (
    56.75,
    58.95,
    60.95,
    61.15,
    61.35,
    61.5,
    61.6,
    61.7,
    78.7,
    79.2,
    82.6,
    83.3,
    83.9,
    84.4,
    87.1,
    87.25,
    87.4,
    88.4,
    88.7,
    88.85,
    89,
    97.2,
    97.4,
    97.6,
    97.8,
):
    add(click(0.5), a, 0.17, rng.uniform(-0.4, 0.4), 0.5)
for i, m in enumerate((74, 78, 81, 86)):
    add(note(hz(m), 1.8), 74.5 + 4 * i, 0.12, [0, -0.4, 0.4, 0][i], 0.8)
    add(note(hz(m), 3), 91.05, 0.07, 0, 1)
# the press: sub drop + chord bloom
t = T(2.5)
add(
    np.sin(2 * np.pi * (38 * t + 20 * (1 - np.exp(-t * 7)) / 7 * 2)) * np.exp(-t * 2.2),
    113.92,
    0.75,
    0,
    0.2,
)
for m in (38, 50, 57, 62, 66, 69):
    add(pad(hz(m), 8, 0.4, 4), 114.1, 0.06, 0, 0.8)
for i, m in enumerate((62, 69, 76, 78, 83)):
    add(note(hz(m), 6), 119.2 + i, 0.26, [0, -0.5, 0, 0.5, 0.3][i], 1)
for i, m in enumerate((38, 50, 57, 64, 66, 71)):
    add(pad(hz(m), 7.2, 1.2, 3), 119.6, 0.085, (-1) ** i * 0.3, 0.8)
add(click(), 126.9, 0.45, 0, 0.6)
# reverb
n = int(2.8 * SR)
tt = np.arange(n) / SR
M = len(L) + n
nf = 1 << int(np.ceil(np.log2(M)))
out = []
for d, w in zip((L, R), wet):
    ir = bp(rng.normal(size=n), 180, 5200) * np.exp(-tt * 2.5)
    ir /= np.sqrt((ir**2).sum())
    out.append((d + irfft(rfft(w, nf) * rfft(ir, nf), nf)[: len(d)] * 0.55)[:N])
x = np.stack(out, 1)
x *= np.clip((D - np.arange(N) / SR) / 0.35, 0, 1)[:, None]
x = np.tanh(x / np.abs(x).max() * 1.7) * 0.85
wave_ = wave.open("out/sound.wav", "wb")
wave_.setnchannels(2)
wave_.setsampwidth(2)
wave_.setframerate(SR)
wave_.writeframes((x * 32767).astype("<i2").tobytes())
