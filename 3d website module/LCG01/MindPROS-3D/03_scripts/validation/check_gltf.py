"""Compare an exported glTF with the positions recorded from the approved scene. Plain Python, no Blender.

python check_gltf.py <folder with scene.gltf> <truth .json> [first export folder, for its instances.json]
"""
import bisect
import json
import math
import struct
import sys
from pathlib import Path

folder = Path(sys.argv[1])
g = json.loads(next(folder.glob("*.gltf")).read_text(encoding="utf-8"))
blob, truth = (folder / g["buffers"][0]["uri"]).read_bytes(), json.loads(Path(sys.argv[2]).read_text())
problems = []
nodes, names = g["nodes"], {n["name"]: i for i, n in enumerate(g["nodes"])}
assert len(names) == len(nodes), "two nodes share a name"
WIDTH, KIND = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}, {5126: ("f", 4), 5125: ("I", 4), 5123: ("H", 2), 5121: ("B", 1)}


def read(i):
    a = g["accessors"][i]
    v, n, (c, w) = g["bufferViews"][a["bufferView"]], WIDTH[a["type"]], KIND[a["componentType"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    assert a["count"] * n * w <= v["byteLength"] and start + a["count"] * n * w <= len(blob), "data runs out"
    flat = struct.unpack_from(f"<{a['count'] * n}{c}", blob, start)
    return [flat[k:k + n] for k in range(0, len(flat), n)]


parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
tracks = {}
for clip in g["animations"]:
    for c in clip["channels"]:
        s, key = clip["samplers"][c["sampler"]], (c["target"]["node"], c["target"]["path"])
        if key in tracks:
            problems.append(f"two clips move {nodes[key[0]]['name']} {key[1]}")
        t = [x[0] for x in read(s["input"])]
        if any(b <= a for a, b in zip(t, t[1:])):
            problems.append(f"{clip['name']} has times out of order")
        tracks[key] = t, read(s["output"]), s["interpolation"]


def value(node, path, time, rest):
    if (node, path) not in tracks:
        return nodes[node].get(path, rest)
    t, v, how = tracks[node, path]
    i = bisect.bisect_right(t, time + 1e-5) - 1
    if i < 0:
        return v[0]
    if i == len(t) - 1 or how == "STEP":
        return v[i]
    k = min(max((time - t[i]) / (t[i + 1] - t[i]), 0), 1)
    a, b = v[i], v[i + 1]
    if path == "rotation" and sum(p * q for p, q in zip(a, b)) < 0:
        b = [-x for x in b]
    r = [p + (q - p) * k for p, q in zip(a, b)]
    n = math.hypot(*r) if path == "rotation" else 1
    return [x / n for x in r]


def local(node, time):
    (x, y, z, w), s, p = value(node, "rotation", time, (0, 0, 0, 1)), value(node, "scale", time, (1, 1, 1)), value(node, "translation", time, (0, 0, 0))
    r = ((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
         (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))
    return [[r[i][j] * s[j] for j in range(3)] + [p[i]] for i in range(3)] + [[0, 0, 0, 1]]


mul = lambda a, b: [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def world(node, time):
    m = local(node, time)
    while node in parent:
        node = parent[node]
        m = mul(local(node, time), m)
    return m


UP, BACK = [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]
gap = lambda a, b: max(abs(p - q) for x, y in zip(a, b) for p, q in zip(x, y))
eye = names["CAM_MAIN"]
worst = max((gap(world(eye, f / 30), mul(UP, m)), f) for f, m in enumerate(truth["camera"], 1))
print(f"CAMERA {len(truth['camera'])} frames, largest difference {worst[0]:.5f} at frame {worst[1]}")
if worst[0] > 2e-3:
    problems.append("the camera differs")
half = [world(eye, (f + 0.5) / 30) for f in range(1, 990)]
between = max((min(gap(m, mul(UP, truth["camera"][i])), gap(m, mul(UP, truth["camera"][i + 1]))), i + 1) for i, m in enumerate(half))
print(f"CAMERA between frames: at most {between[0]:.2f} from a neighbouring frame (frame {between[1]})")
if between[0] > 8:
    problems.append("the camera jumps between frames")
drawn = {n["name"] for n in nodes if "mesh" in n}
largest, compared, absent = 0, 0, set()
for frame, shown in truth["objects"].items():
    time = int(frame) / 30
    for name, m in shown.items():
        if name not in drawn:
            absent.add(name)
            continue
        d = gap(world(names[name], time), mul(mul(UP, m), BACK))
        compared, largest = compared + 1, max(largest, d)
        if d > 2e-3:
            problems.append(f"{name} differs by {d:.4f} at frame {frame}")
    for name in drawn - shown.keys():
        if max(abs(v) for row in world(names[name], time)[:3] for v in row[:3]) > 1e-9:
            problems.append(f"{name} is visible at frame {frame} but should not be")
print(f"OBJECTS {compared} positions over {len(truth['objects'])} frames, largest difference {largest:.5f}; not in the file: {sorted(absent)}")
if absent - {"PATH_PULSE"}:
    problems.append("objects are missing")
triangles = calls = 0
for n in nodes:
    if "mesh" not in n:
        continue
    ext = n.get("extensions", {}).get("EXT_mesh_gpu_instancing")
    count = g["accessors"][ext["attributes"]["TRANSLATION"]]["count"] if ext else 1
    for p in g["meshes"][n["mesh"]]["primitives"]:
        triangles += count * g["accessors"][p["indices"]]["count"] // 3
        calls += 1
print(f"DRAWS {triangles} triangles in {calls} draw calls; repeated parts", sum(g["accessors"][n["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]["TRANSLATION"]]["count"] for n in nodes if "EXT_mesh_gpu_instancing" in n.get("extensions", {})))
signals = json.loads((folder / "signals.json").read_text())
lost = [n for n in signals["objects"] if n not in drawn]
if set(lost) - {"PATH_PULSE"}:
    problems.append(f"signal values without an object: {lost}")
used = {i["uri"] for i in g["images"]}
found = {f"textures/{p.name}" for p in (folder / "textures").iterdir()}
if used != found:
    problems.append(f"textures don't match: {used ^ found}")
for i in range(len(g["accessors"])):
    read(i)
size = sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()) / 1e6
print("CLIPS", len(g["animations"]), "| textures", len(used), f"| total {size:.2f} MB")
print("PROBLEMS", problems[:12] or "none")
sys.exit(bool(problems))