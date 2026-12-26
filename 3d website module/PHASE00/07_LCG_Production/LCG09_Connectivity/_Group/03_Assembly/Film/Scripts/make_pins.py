"""Where the pins of the map stand: land or sea, from Natural Earth (Maps/countries-50m.json) -> pins.json.  python make_pins.py
Map: x = (lon + 10) * .6, y = (lat - 18) * .72 in mm. A hexagonal grid; a row is a string, 1 = land."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw
A = Path(__file__).resolve().parents[2]
sys.argv = ["", str(A / "Maps"), str(A / "Textures")]
sys.path.insert(0, str(A / "Scripts"))
src = (A / "Scripts" / "make_maps.py").read_text(encoding="utf-8").split("\ndef ")
ns = {}
exec(src[0] + "".join("\ndef " + f for f in src[1:] if f.split("(")[0] in ("topo", "ring", "polygons", "unwrapped")), ns)
objects, arcs = ns["topo"]("countries-50m.json")
K = 14
im = Image.new("1", (360 * K, 180 * K))
d = ImageDraw.Draw(im)
for poly in ns["unwrapped"](ns["polygons"](objects["land"], arcs)):
    for i, r in enumerate(poly):
        d.polygon([((x + 180) * K, (90 - y) * K) for x, y in r], fill=0 if i else 1)
STEP = .44
W, H = 222, 114
rows, y, n = [], -H / 2 + 1, 0
while y < H / 2 - 1:
    row, x = "", -W / 2 + 1 + (STEP / 2 if n % 2 else 0)
    while x < W / 2 - 1:
        lon, lat = x / .6 - 10, y / .72 + 18
        lon = (lon + 180) % 360
        row += "1" if -58 < lat < 84 and im.getpixel((min(360 * K - 1, int(lon * K)), int((90 - lat) * K))) else "0"
        x += STEP
    rows.append(row)
    y += STEP * .866
    n += 1
(Path(__file__).resolve().parents[1] / "pins.json").write_text(json.dumps({"step": STEP, "w": W, "h": H, "rows": rows}))
print(len(rows), "rows", sum(map(len, rows)), "pins", sum(r.count("1") for r in rows), "land")
