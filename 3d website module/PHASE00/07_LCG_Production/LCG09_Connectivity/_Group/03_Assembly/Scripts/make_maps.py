"""LCG09: draws the two map pictures of the globe of light, once and offline.  python make_maps.py DATA_DIR OUT_DIR
DATA_DIR holds world-atlas (Natural Earth) and us-atlas (US Census) TopoJSON files. Plain longitude/latitude pictures:
world -180..180 x -90..90, region -128..-32 x 8..64 (sharper, with borders and states)."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SEA, LAND, STATE, BORDER, COAST = (5, 14, 34), (20, 52, 104), (44, 92, 160), (110, 170, 240), (150, 205, 255)


def topo(name):
    d = json.loads((DATA / name).read_text(encoding="utf-8"))
    (sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]
    arcs = []
    for a in d["arcs"]:
        x = y = 0
        line = []
        for p in a:
            x, y = x + p[0], y + p[1]
            line.append((x * sx + tx, y * sy + ty))
        arcs.append(line)
    return d["objects"], arcs


def ring(ids, arcs):
    out = []
    for i in ids:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        out += a if not out else a[1:]
    return out


def polygons(obj, arcs):
    if obj["type"] == "GeometryCollection":
        for g in obj["geometries"]:
            yield from polygons(g, arcs)
    elif obj["type"] in ("Polygon", "MultiPolygon"):
        for poly in [obj["arcs"]] if obj["type"] == "Polygon" else obj["arcs"]:
            yield [ring(r, arcs) for r in poly]


def unwrapped(land):
    """Rings that cross the date line, drawn whole: longitudes run on past 180, and each shape is given three times."""
    for poly in land:
        rings = []
        for r in poly:
            out, turn = [r[0]], 0
            for a, b in zip(r, r[1:]):
                turn += -360 if b[0] - a[0] > 180 else 360 if b[0] - a[0] < -180 else 0
                out.append((b[0] + turn, b[1]))
            if turn:                                                # Antarctica goes all the way round: close it over the pole
                out += [(out[-1][0], -90), (out[0][0], -90), out[0]]
            rings.append(out)
        for k in (-360, 0, 360):
            yield [[(x + k, y) for x, y in r] for r in rings]


def shared(obj, arcs):
    """Lines between two neighbours, without the coast."""
    seen = {}
    for g in obj["geometries"]:
        rings = g.get("arcs", []) if g["type"] == "Polygon" else [r for p in g.get("arcs", []) for r in p]
        for i in {i if i >= 0 else ~i for r in rings for i in r}:
            seen[i] = seen.get(i, 0) + 1
    return [arcs[i] for i, n in seen.items() if n > 1]


def draw(size, box, land, lines, coast, name):
    s = 2
    w, h = size[0] * s, size[1] * s
    px = lambda line: [((x - box[0]) / (box[1] - box[0]) * w, (box[3] - y) / (box[3] - box[2]) * h) for x, y in line]
    im = Image.new("RGB", (w, h), SEA)
    d = ImageDraw.Draw(im)
    for poly in land:
        d.polygon(px(poly[0]), fill=LAND)
        for hole in poly[1:]:
            d.polygon(px(hole), fill=SEA)
    ink = Image.new("RGB", (w, h))
    e = ImageDraw.Draw(ink)
    for ls, width, colour in lines:
        for line in ls:
            e.line(px(line), fill=colour, width=width * s, joint="curve")
    for poly in land:
        for r in poly:
            p = px(r)
            for a, b in zip(p, p[1:]):
                if max(a[1], b[1]) < h - 1:                          # not the closing lines at the pole
                    e.line((a, b), fill=COAST, width=coast * s)
    glow = ink.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
    ink, im = ink.resize(size, Image.LANCZOS), im.resize(size, Image.LANCZOS)
    from PIL import ImageChops
    im = ImageChops.add(ImageChops.add(im, glow), ink)
    im.save(OUT / name, quality=88, method=6)
    print("MAP", name, im.size, (OUT / name).stat().st_size)


OUT.mkdir(parents=True, exist_ok=True)
o, a = topo("land-110m.json")
draw((2048, 1024), (-180, 180, -90, 90), list(unwrapped(polygons(o["land"], a))), [], 2, "globe_world.webp")
o, a = topo("countries-50m.json")
u, ua = topo("states-10m.json")
draw((3072, 1792), (-128, -32, 8, 64), list(unwrapped(polygons(o["land"], a))), [(shared(u["states"], ua), 1, STATE), (shared(o["countries"], a), 3, BORDER)], 2, "globe_region.webp")
