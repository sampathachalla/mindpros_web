"""LCG09: turns the guide's numbers (main.js) into story.json for the real keyboard. The one source for Blender and React.
blender -b LCG09_keyboard_v002.blend --factory-startup --python-exit-code 3 -P make_story.py -- OUT.json

World units: 1 = one key pitch (19.05 mm). x right, y up, z towards the typist, as in the guide. The keyboard's 5 degree slope
is taken out (y = 0.70 is every key top); see to_world()."""
import json
import re
import sys
from math import cos, exp, floor, hypot, radians, sin
from pathlib import Path

import bpy

OUT = Path(sys.argv[sys.argv.index("--") + 1])
JS = Path(r"F:\mindpros\00_Project_Management\01_Documentation\Source_Documents\LCG09_source_2026-12-24\src\main.js").read_text(encoding="utf-8")
U, SLOPE, LIFT = 19.05, 0.0875, 22.45        # mm per unit; rise of the key rows per mm; mm at y = 0


def to_world(x, y, z):
    """Blender mm in the keyboard's own space -> world units."""
    return x / U, (z - SLOPE * y - LIFT) / U, -y / U


def h1(n):
    s = sin(n * 127.1 + 11.7) * 43758.5453
    return s - floor(s)


assert [round(h1(i), 6) for i in range(4)] == [0.706825, 0.68559, 0.551156, 0.082317]


def table(name, **names):
    body = JS.split(f"const {name} = [", 1)[1].split("\n];", 1)[0]
    return [list(r) for r in eval("[" + re.sub(r"//.*", "", body) + "]", {}, names)]


# ---------- keys, measured on the model
order = [k["id"][2:] for k in json.loads(Path(r"F:\mindpros\06_Master_Workstation\01_Layout\input_params.json").read_text(encoding="utf-8"))["keyboard"]["keys"]]
K, keys = {}, []
for i, kid in enumerate(order):
    o = bpy.data.objects["AST_006_Keycap_" + kid]
    x, y, z = to_world(*(v * 1000 for v in o.matrix_world.translation))
    assert abs(y - 0.222) < 0.03, (kid, y)
    k = {"id": kid, "x": round(x, 4), "z": round(z, 4), "w": round(o.dimensions.x * 1000 / U, 3)}
    k["zone"] = 0 if re.fullmatch("[A-Z]", kid) else {"LCMD": 1, "F5": 2, "F6": 2, "F7": 2, "F8": 2, "UP": 3, "DOWN": 3, "LEFT": 3, "RIGHT": 3, "ENTER": 4}.get(kid, -1)
    keys.append(k)
    K[kid] = k
FX = [K[f"F{i}"]["x"] for i in (5, 6, 7, 8)]
LET, FN, GLO, ARR = [(round(K[a]["x"] - x, 4), round(K[a]["z"] - z, 4)) for a, x, z in (("M", .75, 1), ("F6", -.125, -3.3), ("LCMD", -6.125, 2), ("UP", 6.5, 1))]
chan = [(round(FX[i] - g, 4), FN[1]) for i, g in enumerate((-1.375, -.125, 1.125, 2.375))]
mid = (round(sum(c[0] for c in chan) / 4, 4), FN[1])
print("SHIFT letters", LET, "globe", GLO, "arrows", ARR, "channels", chan)

# ---------- camera: each area keeps the guide's framing, moved to where the area is on our board
AREAS = [(0, 3.6, LET), (11.4, 28, LET), (31.2, 48.5, GLO)] + [(52.7 + 0, 55.6, chan[0]), (56.8, 59.6, chan[1]), (60.9, 63.6, chan[2]), (64.9, 67.7, chan[3])] + \
        [(69.3, 69.3, mid), (72, 93, ARR), (94.4, 115.8, LET)]
WIDE = 1.5


def shift(t):
    for a, b, s in AREAS:
        if a <= t <= b:
            return s
    i = max(j for j, a in enumerate(AREAS) if a[1] < t)
    (_, t0, p), (t1, _, q) = AREAS[i], AREAS[i + 1]
    k = (t - t0) / (t1 - t0)
    return tuple(u + (v - u) * k for u, v in zip(p, q))


camera = []
for t, x, y, z, a, b, c, ap, fov in table("CK"):
    if 8.9 <= t <= 9.9 or t >= 118.8:
        p, q = [v * WIDE for v in (x, y, z)], [v * WIDE for v in (a, b, c)]
    else:
        dx, dz = shift(t)
        p, q = [x + dx, y, z + dz], [a + dx, b, c + dz]
        if 52.7 <= t <= 67.7:                                     # our four keys are 1 unit wide, the guide's 1.25
            p = [v + (u - v) * .8 for u, v in zip(p, q)]
    camera.append([t] + [round(v, 4) for v in p + q] + [ap, fov])

# The world inside the keyboard (owner, 2026-12-24): the camera drops through the globe key, the keys lift overhead,
# and the globe floats over the circuit board. x and z are measured from the globe key.
INSIDE = [
    [33.5, .1, 1.55, .75, 0, .5, 0, 1.4, 36], [34.2, .1, 1.75, .8, 0, .0, -.15, 1.0, 50], [35.4, .7, 1.3, 2.7, .1, 1.05, -.5, .7, 52],
    [36.8, .5, 1.25, 2.9, 0, 1.0, -.4, .7, 50], [38.2, -.05, 1.1, 1.95, .02, .88, .05, .5, 36],
]
gx, gz = K["LCMD"]["x"], K["LCMD"]["z"]
camera = [c for c in camera if not 33 < c[0] < 39] + [[t, round(gx + x, 4), y, round(gz + z, 4), round(gx + a, 4), b_, round(gz + c, 4), ap, fov] for t, x, y, z, a, b_, c, ap, fov in INSIDE]
# The same for F5 to F8 and the arrows (owner, 2026-12-24): the key presses, the camera falls through it and its scene
# plays on the circuit board. A stage stands where the keys around it make a good ceiling, not always right under its key.
DIVES = [{"id": f"F{5 + i}", "at": round(52.3 + 4 * i, 1), "stage": [K[f"F{5 + i}"]["x"], -.332, -1.5]} for i in range(4)]
DIVES += [{"id": k, "at": round(74.2 + 4 * i, 1), "stage": [K[k]["x"], -.332, 1.3 if k == "UP" else 1.9]} for i, k in enumerate(("UP", "LEFT", "RIGHT", "DOWN"))]
camera = [c for c in camera if not (52 < c[0] < 68.6 or 74 < c[0] < 90.3)]
for d in DIVES:
    at, kx, kz, (sx, _, sz) = d["at"], K[d["id"]]["x"], K[d["id"]]["z"], d["stage"]
    y, look, fov = (.45, .8, 54) if d["id"][0] == "F" else (1.2, .62, 54)
    camera += [[at - .1, kx - .2, 2.15, kz + 1.5, kx - .1, .7, kz, 1.3, 34], [at + .4, kx, 1.95, kz + .8, kx, .1, kz - .1, 1, 44],
               [at + 1.2, sx - .75, y + .1, sz + (2.75 if d["id"][0] == "F" else 3.1), sx - .4, look, sz, .8, fov], [at + 3.3, sx - .4, y, sz + (2.5 if d["id"][0] == "F" else 2.9), sx - .4, look, sz, .8, fov]]
    if d["id"] in ("F8", "DOWN"):
        camera.append([at + 3.9, kx - .2, 2.15, kz + 1.7, kx - .1, .7, kz, 1.2, 34])
camera = [[round(v, 4) for v in c] for c in camera]
camera.sort()

# ---------- the Signal's route
GC, GR, LO = (K["LCMD"]["x"], 0.72, K["LCMD"]["z"]), 0.44, -81     # globe of light: centre, radius, longitude facing us


def place(x, y, z):
    for i, g in enumerate((-1.375, -.125, 1.125, 2.375)):
        if z < -2.2 and abs(x - FX[i]) < 1e-6:                     # written as FX[i] in the source
            return [x, y, z + FN[1]]
    dx, dz = FN if z < -2.2 else GLO if x < -5.2 and z > 1 else ARR if x > 5 and z >= .9 else LET
    return [x + dx, y, z + dz]


def on_globe(la, lo, r):
    la, lo = radians(la), radians(lo - LO)
    return [GC[0] + cos(la) * sin(lo) * r, GC[1] + sin(la) * r, GC[2] + cos(la) * cos(lo) * r]


offices = [{"name": n, "lat": la, "lon": lo, "h": h, "t": t} for n, la, lo, h, t in table("OFF")]
route = [[t] + place(x, y, z) for t, x, y, z in table("path")]
GS = GR / 0.3
for o in offices:
    p = on_globe(o["lat"], o["lon"], GR + (o["h"] * 1.55 + .012) * GS)
    route += [[o["t"] - .15] + p, [o["t"] + .45] + p]
    o["at"] = [round(v, 4) for v in on_globe(o["lat"], o["lon"], GR)]
route = [r for r in route if not 32 < r[0] < 39] + [[32.5, GC[0], .82, GC[2]], [33.3, GC[0], .8, GC[2]], [34.2, GC[0], -.15, GC[2]], [34.9, GC[0], .1, GC[2]], [36.2, GC[0] + .62, .95, GC[2] + .2], [37.6, GC[0] + .3, 1.2, GC[2] + .3]]
tail = JS.split("path.push(\n  [46.8", 1)[1].split("\n);", 1)[0]
route += [[t] + place(x, y, z) for t, x, y, z in eval("[[46.8" + tail + "]", {}, {"FX": FX})]
route = [r for r in route if not (51.6 < r[0] < 68.5 or 74 < r[0] < 90.3)]
for d in DIVES:
    at, kx, kz, (sx, _, sz) = d["at"], K[d["id"]]["x"], K[d["id"]]["z"], d["stage"]
    route += [[at - .3, kx, 1.0, kz], [at, kx, .82, kz], [at + .7, sx, -.1, sz + .3], [at + 1.4, sx + 1.15, .3, sz + .3], [at + 3.2, sx + 1.15, .4, sz + .3]]
route.sort()
recall = [[t] + place(x, y, z) for t, x, y, z in table("RECALL")]
recall[2] = [recall[2][0], sum(FX) / 4, 1.0, K["F6"]["z"]]
route += recall + [[128] + recall[-1][1:]]
assert all(a[0] < b[0] for a, b in zip(route, route[1:])), "route times must rise"
route = [[round(v, 4) for v in r] for r in route]


def pch(ks, j, t):
    """The guide's smoothing: cubic, never overshoots."""
    if t <= ks[0][0]:
        return ks[0][j]
    if t >= ks[-1][0]:
        return ks[-1][j]
    i = max(n for n, k in enumerate(ks) if k[0] < t)
    h, d = (lambda q: ks[q + 1][0] - ks[q][0]), (lambda q: (ks[q + 1][j] - ks[q][j]) / (ks[q + 1][0] - ks[q][0]))

    def sl(q):
        if q <= 0 or q >= len(ks) - 1 or d(q - 1) * d(q) <= 0:
            return 0
        w1, w2 = 2 * h(q) + h(q - 1), h(q) + 2 * h(q - 1)
        return (w1 + w2) / (w1 / d(q - 1) + w2 / d(q))
    H, s = h(i), (t - ks[i][0]) / h(i)
    return ks[i][j] * (2 * s**3 - 3 * s**2 + 1) + sl(i) * H * (s**3 - 2 * s**2 + s) + ks[i + 1][j] * (3 * s**2 - 2 * s**3) + sl(i + 1) * H * (s**3 - s**2)


# ---------- presses, and the keys the Signal lights as it passes
press = [["M", 1.5], ["LCMD", 32.5]] + [[c, t] for c, t in zip("WENEEDHELP", (10.5, 10.95, 11.7, 12, 12.25, 12.5, 13.3, 13.5, 13.68, 13.86))]
press += [[f"F{5 + i}", 52.3 + 4 * i] for i in range(4)]
for i, k in enumerate(("UP", "LEFT", "RIGHT", "DOWN")):
    press += [[k, 74.2 + 4 * i], [k, 90.45]]
for k in keys:
    k["press"], k["pass"] = sorted(t for n, t in press if n == k["id"]), []
t = 1.5
while t < 100:
    if not 31 < t < 49 and not any(d["at"] - .4 < t < d["at"] + 3.8 for d in DIVES):
        x, y, z = (pch(route, j, t) for j in (1, 2, 3))
        if y <= 1.25:
            for k in keys:
                if k["id"] != "ENTER" and hypot(max(0, abs(x - k["x"]) - k["w"] / 2 + .4), z - k["z"]) < .75 and not (k["pass"] and k["pass"][-1] > t - 1.5):
                    k["pass"].append(round(t, 3))
    t += 1 / 30

# ---------- scene 01: people, network, city
people = ["H", "G", "J", "Y", "B", "T", "N"]
nodes = [[K[p]["x"], 1.12, K[p]["z"]] for p in people]
nodes += [[-.4 + (h1(i * 2.1) - .5) * 8.5 + LET[0], 1 + h1(i * 5.3) * .5, -.2 + (h1(i * 3.7) - .5) * 4.6 + LET[1]] for i in range(34)]
edges = []
for i, a in enumerate(nodes):
    near = sorted((hypot(*(u - v for u, v in zip(a, b))), j) for j, b in enumerate(nodes))
    edges += [[i, j] for _, j in near[1:5] if i < j or [j, i] not in edges]
city = []
for i, c in enumerate(c for i, c in enumerate("QWERTYUIOPASDFGHJKLZXCVBNM234567890") if h1(i * 1.7 + 3) > .22):
    gx, gz = K[c]["x"] - LET[0], K[c]["z"] - LET[1]
    h = .35 + h1(i * 4.1 + 2) ** 1.6 * 2.3 * (1 - min(.75, abs(gx + .3) / 7)) * (.35 if gz > .5 else 1)
    city.append({"key": c, "h": round(h, 4), "i": i})

story = {
    "about": "Written by make_story.py from the guide's main.js. Do not edit.", "dur": 128, "hold": [104, 113],
    "scenes": {"TR_LCG08_to_LCG09": [0, 10], "P09-C01": [10, 30], "P09-C05": [30, 50], "P09-C02": [50, 72], "P09-C03": [72, 94], "P09-C04": [94, 128]},
    "unit": {"mm": U, "slope": SLOPE, "lift": LIFT}, "keys": keys, "camera": camera, "route": route, "recall": recall,
    "room": table("AMB"), "signal": table("SI"), "size": table("SS"), "globe": {"at": GC, "r": GR, "lon": LO}, "offices": offices, "dives": DIVES,
    "people": people, "nodes": [[round(v, 3) for v in n] for n in nodes], "edges": edges, "city": city,
}
OUT.write_text(json.dumps(story, separators=(",", ":")), encoding="utf-8")
print("STORY keys", len(keys), "camera", len(camera), "route", len(route), "edges", len(edges), "city", len(city), "bytes", OUT.stat().st_size)
for t, x, y, z in route:                                          # every area visit must land on its keys
    if t in (4.6, 32.5, 51.5, 73.8, 101):
        print("SIGNAL", t, "->", min(keys, key=lambda k: hypot(x - k["x"], z - k["z"]))["id"])
enter = K["ENTER"]
assert not enter["press"] and not enter["pass"], "only the visitor presses Enter"
