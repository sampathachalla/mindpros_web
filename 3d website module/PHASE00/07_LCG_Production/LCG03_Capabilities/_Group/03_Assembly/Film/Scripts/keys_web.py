"""Where the six capability keys stand in the desk pictures, so the page can light and raise one (story/keyShapes.json).
Only the keys are read from the approved master; nothing is rendered or saved.
blender -b --factory-startup --python-exit-code 3 -P keys_web.py -- OUT.json [ANCHORS.json]

shapes[key]  points on the outside of the cap, millimetres from the middle of the Codex (z up)
frames[f]    12 numbers: the picture's camera, millimetres -> (x w, y w, w), x and y as shares of the picture,
             then how far each key is raised in that picture already, millimetres"""
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import kit as K

out, *check = sys.argv[sys.argv.index("--") + 1:]
MASTER = r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend"
S = K.S = bpy.context.scene
O = bpy.data.objects
desk = (Path(__file__).resolve().parent / "desk.py").read_text(encoding="utf-8")
part = lambda a, b: desk[desk.index(a):desk.index(b, desk.index(a))]
names = ["AST_003_Codex_Micro"] + ["AST_003_Keycap_" + k for k in ("K_R3C1", "K_R3C2", "K_R3C3", "K_R3C4", "K_R4C23", "K_R4C4")]
with bpy.data.libraries.load(MASTER) as (src, dst):
    dst.objects = list(names)
for o in O:
    if o.name not in S.collection.all_objects:
        S.collection.objects.link(o)
bpy.context.view_layer.update()

# The cameras and the movement of the keys, as the film itself has them.
exec(part("ORG =", "world ="))
cam = bpy.data.objects.new("FILM", bpy.data.cameras.new("FILM"))
S.collection.objects.link(cam)
S.camera = cam
cam.data.sensor_width, cam.data.clip_start = 36, .004
caps, pads, leap, signal, run = [], [], [], None, lambda *a: None
exec(part("first =", "setup(int(w)"))

S.render.resolution_x, S.render.resolution_y = 1280, 720
local = Matrix.Translation(ORG) @ Matrix.Scale(.001, 4)
shapes = []
for *_, k in KEYS:
    o = O["AST_003_Keycap_" + k]
    pts = [local.inverted() @ (o.matrix_world @ v.co) for v in o.data.vertices]
    keep = set()
    for e in (-60, -20, 10, 35, 60, 90):
        for a in range(0, 360, 15):
            d = Vector((math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))))
            keep.add(max(range(len(pts)), key=lambda i: pts[i].dot(d)))
    shapes.append([[round(c, 2) for c in pts[i]] for i in sorted(keep)])


def camera():
    bpy.context.view_layer.update()
    m = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=1280, y=720) @ cam.matrix_world.inverted() @ local
    x, y, w = m[0], m[1], m[3]
    return [(x + w) / 2, (w - y) / 2, w.copy()]


frames = {}
times = [(.9, 9.3)] + [(a + 1.2, a + 3.8) for a, *_ in HOPS]     # when the names are on screen
for a, b in times:
    for f in range(math.floor(a * FPS / 2) * 2, math.ceil(b * FPS / 2) * 2 + 1, 2):
        pose(f / FPS)
        frames[f] = [float(f"{v:.5g}") for r in camera() for v in r] + [round(lift(f / FPS, i) * 100, 2) for i in range(6)]
worst = 0
if check:
    known = json.loads(Path(check[0]).read_text())
    for f, v in frames.items():
        for i, (_, x, z, _) in enumerate(KEYS):
            if str(f) not in known:
                continue
            p = Vector((x * 100, -z * 100, 37, 1))
            X, Y, W = (sum(v[r * 4 + c] * p[c] for c in range(4)) for r in range(3))
            worst = max(worst, abs(X / W - known[str(f)][i][0]), abs(Y / W - known[str(f)][i][1]))
Path(out).write_text(json.dumps({"shapes": shapes, "frames": frames}, separators=(",", ":")), encoding="utf-8")
print("KEYS", [len(s) for s in shapes], "pictures", len(frames), "largest difference to the film's anchors", round(worst, 5), "bytes", Path(out).stat().st_size)
