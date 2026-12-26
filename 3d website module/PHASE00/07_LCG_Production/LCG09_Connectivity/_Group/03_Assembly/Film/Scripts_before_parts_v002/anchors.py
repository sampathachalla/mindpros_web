"""Where the keys and the offices stand in the picture, for the buttons and labels of the React page -> anchors.json
blender -b --factory-startup --python-exit-code 3 -P anchors.py       no rendering
keys, hold: key -> [x, y, w, h]; offices: per film picture [frame, [x, y] x 5]; all are shares of the picture."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import world_kb
import world_map

S = K.S = bpy.context.scene
c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
S.collection.objects.link(c)
S.camera = c
SIZE = {"SPACE": (118, 18.6), "ENTER": (42, 18.6), "NUMPLUS": (18.6, 37), "LETTERS": (190, 56)}
SPOTS = {k: (*p, 38 if k[0] == "F" else 32) for k, p in CAPS.items()} | {"LETTERS": (-95, -14, 32)}


def boxes(keys):
    out = {}
    for k in keys:
        x, y, z = SPOTS[k]
        w, d = SIZE.get(k, (18.6, 18.6))
        q = K.seen([(px * MM, py * MM, z * MM) for px in (x - w / 2, x + w / 2) for py in (y - d / 2, y + d / 2)])
        a, b = [min(v[i] for v in q) for i in (0, 1)], [max(v[i] for v in q) for i in (0, 1)]
        out[k] = [round(a[0], 4), round(a[1], 4), round(b[0] - a[0], 4), round(b[1] - a[1], 4)]
    return out


camera([home(0), home(1)])(0)
data = {"keys": boxes(SPOTS)}
camera(world_kb.KEYS)(36.5)
data["hold"] = boxes(("F1", "F2", "F3", "F4"))
move, rows = camera(world_map.KEYS), []
for f in range(math.ceil(16.6 * FPS), math.floor(22.95 * FPS) + 1):
    move(f / FPS)
    pts = [(*world_map.at(lon, lat), 2 + 4.6 * (.86 if n == 0 else .42)) for n, (_, lon, lat, _) in enumerate(world_map.OFFICES)]
    rows.append([f, K.seen([Vector(p) * MM for p in pts])])
data["offices"] = rows
(HERE / "anchors.json").write_text(json.dumps(data))
print("ANCHORS", json.dumps(data["keys"]), "\nHOLD", data["hold"], "\nOFFICES", rows[0], rows[len(rows) // 2], rows[-1])
