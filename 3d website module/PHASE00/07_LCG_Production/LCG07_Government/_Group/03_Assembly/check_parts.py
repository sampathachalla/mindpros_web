"""LCG07 · checks the exported parts: names, materials, size, and that nothing on the
assembled board stands in anything else. Works on the .glb files, so it needs no render.

Needs numpy: run it with Blender's own python.exe.

usage: python check_parts.py [v001]
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

LCG07 = Path(__file__).resolve().parents[2]
TYPES = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
# Same places as board.js, in mm.
PLACES = {"MON-03": [(0, 35)], "MON-04": [(-17, -14), (17, -14), (-17, -48), (17, -48)],
          "MON-05": [(0, -76), (0, -97), (0, -118), (0, -139)]}


def read(path):
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc, start = json.loads(data[20:20 + n]), 28 + n

    def array(index):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        dtype, width = TYPES[a["componentType"]], SIZE[a["type"]]
        step = v.get("byteStride") or np.dtype(dtype).itemsize * width
        at = start + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.lib.stride_tricks.as_strided(
            np.frombuffer(data, "u1", offset=at, count=step * (a["count"] - 1) + np.dtype(dtype).itemsize * width),
            (a["count"], np.dtype(dtype).itemsize * width), (step, 1)).copy()
        return raw.view(dtype).reshape(a["count"], width)

    parts = {}

    def walk(i, matrix):
        node = doc["nodes"][i]
        local = np.array(node["matrix"]).reshape(4, 4).T if "matrix" in node else np.eye(4)
        if "matrix" not in node:
            x, y, z, w = node.get("rotation", [0, 0, 0, 1])
            local[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * node.get("scale", [1, 1, 1])
            local[:3, 3] = node.get("translation", [0, 0, 0])
        matrix = matrix @ local
        if "mesh" in node:
            for p in doc["meshes"][node["mesh"]]["primitives"]:
                v = array(p["attributes"]["POSITION"]) @ matrix[:3, :3].T + matrix[:3, 3]
                faces = array(p["indices"]).reshape(-1, 3).astype(int) if "indices" in p else np.arange(len(v)).reshape(-1, 3)
                material = doc["materials"][p["material"]].get("name") if "material" in p else None
                parts[node.get("name", str(i))] = (v * 1000, faces, material)
        for c in node.get("children", []):
            walk(c, matrix)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, np.eye(4))
    return parts


def islands(v, faces):
    """The loose pieces of a part, as boxes (minimum, maximum)."""
    _, same = np.unique(v.round(4), axis=0, return_inverse=True)
    f = same.reshape(-1)[faces]
    label = np.arange(same.max() + 1)
    while True:
        low = label[f].min(axis=1)
        new = label.copy()
        for k in range(3):
            np.minimum.at(new, f[:, k], low)
        if (new == label).all():
            break
        label = new
    of = label[same.reshape(-1)]
    return [(v[of == i].min(axis=0), v[of == i].max(axis=0)) for i in np.unique(of)]


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "v001"
    files = {p.stem[:6]: p for p in sorted(LCG07.glob(f"**/Sculta/Exports/MON-*_{version}.glb"))}
    loaded = {k: read(p) for k, p in files.items()}
    for key, parts in loaded.items():
        lo = np.min([v.min(axis=0) for v, _, _ in parts.values()], axis=0)
        hi = np.max([v.max(axis=0) for v, _, _ in parts.values()], axis=0)
        print(f"{key}: {len(parts)} parts, {sum(len(f) for _, f, _ in parts.values())} triangles, "
              f"{files[key].stat().st_size // 1024} KB, box {lo.round(2)} .. {hi.round(2)} mm (glTF axes)")
        print("   " + ", ".join(f"{n}:{m}" for n, (_, _, m) in parts.items()))

    # glTF is Y up: board X, Y, Z = glTF x, -z, y. Everything that stands on the board, as one footprint each.
    flat = lambda box: (min(box[0][0], box[1][0]), min(-box[0][2], -box[1][2]), max(box[0][0], box[1][0]), max(-box[0][2], -box[1][2]))
    standing = []
    for name in ("board_screws", "display_connector", "driver_chips", "coils", "capacitor_bases", "small_ends", "small_parts"):
        v, f, _ = loaded["MON-06"][name]
        standing += [(name, flat(b)) for b in islands(v, f)]
    for key, places in PLACES.items():
        all_v = np.concatenate([v for v, _, _ in loaded[key].values()])
        x0, y0, x1, y1 = flat((all_v.min(axis=0), all_v.max(axis=0)))
        standing += [(f"{key}@{x},{y}", (x0 + x, y0 + y, x1 + x, y1 + y)) for x, y in places]
    clashes = []
    for i, (a, p) in enumerate(standing):
        for b, q in standing[i + 1:]:
            if {a, b} == {"small_ends", "small_parts"}:
                continue  # each end is joined to its own part
            if min(p[2], q[2]) - max(p[0], q[0]) > 0.01 and min(p[3], q[3]) - max(p[1], q[1]) > 0.01:
                clashes.append((a, b))
    off = [a for a, p in standing if p[0] < -90 or p[2] > 90 or p[1] < -160 or p[3] > 160]
    print(f"standing on the board: {len(standing)}; clashes: {clashes or 'none'}; over the edge: {off or 'none'}")
    sys.exit(bool(clashes or off))
