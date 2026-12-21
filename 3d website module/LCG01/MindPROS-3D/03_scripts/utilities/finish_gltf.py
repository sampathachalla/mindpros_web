"""Finish the export of export_gltf.py: add the repeated parts as GPU instances and clean up the animation keys.

python finish_gltf.py <folder from export_gltf.py> <output folder> <name>

- EXT_mesh_gpu_instancing: each repeated part is stored once and drawn in one call.
- Visibility (scale) keys are exact steps, and channels that never change are dropped.
- At the cut into the microscopic world (frame 687) position keys hold until the cut, so no in-between frame shows.
"""
import json
import math
import shutil
import struct
import sys
from array import array
from pathlib import Path

source, target = (Path(p) for p in sys.argv[1:3])
name_out = sys.argv[3]
gltf = json.loads((source / "scene.gltf").read_text(encoding="utf-8"))
blob = (source / "scene.bin").read_bytes()
instances = json.loads((source / "instances.json").read_text(encoding="utf-8"))
if (target / f"{name_out}.gltf").exists():
    raise SystemExit("Refusing to overwrite an earlier export")
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
views, accessors = gltf["bufferViews"], gltf["accessors"]


def read(index):
    a = accessors[index]
    v, n = views[a["bufferView"]], WIDTH[a["type"]]
    assert a["componentType"] == 5126 and "byteStride" not in v
    flat = struct.unpack_from(f"<{a['count'] * n}f", blob, v.get("byteOffset", 0) + a.get("byteOffset", 0))
    return [flat[i:i + n] for i in range(0, len(flat), n)]


kept, chunks, new_views, new_accessors, size = {}, [], [], [], 0


def add_bytes(data, target_kind=None):
    global size
    pad = -size % 4
    chunks.append(b"\0" * pad)
    size += pad
    view = {"buffer": 0, "byteOffset": size, "byteLength": len(data)}
    if target_kind:
        view["target"] = target_kind
    new_views.append(view)
    chunks.append(data)
    size += len(data)
    return len(new_views) - 1


def copy(index):
    """Keep an accessor from the export, with its data."""
    if index not in kept:
        a = dict(accessors[index])
        v = views[a["bufferView"]]
        start = v.get("byteOffset", 0)
        a["bufferView"] = add_bytes(blob[start:start + v["byteLength"]], v.get("target"))
        new_accessors.append(a)
        kept[index] = len(new_accessors) - 1
    return kept[index]


shared = {}


def add(rows, kind, limits=False):
    data = array("f", [x for r in rows for x in r]).tobytes()
    if (data, kind) not in shared:
        a = {"bufferView": add_bytes(data), "componentType": 5126, "count": len(rows), "type": kind}
        if limits:
            real = struct.unpack(f"<{len(rows)}f", data)
            a["min"], a["max"] = [min(real)], [max(real)]
        new_accessors.append(a)
        shared[data, kind] = len(new_accessors) - 1
    return shared[data, kind]


for mesh in gltf["meshes"]:
    for p in mesh["primitives"]:
        p["attributes"] = {k: copy(i) for k, i in p["attributes"].items()}
        if "indices" in p:
            p["indices"] = copy(p["indices"])

# ---------- repeated parts ----------

turned = lambda v: (v[0], v[2], -v[1])  # Blender's Z up to glTF's Y up
nodes = gltf["nodes"]
by_name = {n["name"]: n for n in nodes}
parts = 0
for name, entry in instances.items():
    node, rows = by_name[name], entry["rows"]
    assert "mesh" in node, name
    attributes = {"TRANSLATION": add([turned(r[0:3]) for r in rows], "VEC3"),
                  "ROTATION": add([(r[4], r[6], -r[5], r[3]) for r in rows], "VEC4"),
                  "SCALE": add([(r[7], r[9], r[8]) for r in rows], "VEC3")}
    if "colors" in entry:
        attributes["_COLOR_0"] = add(entry["colors"], "VEC3")
    node.setdefault("extensions", {})["EXT_mesh_gpu_instancing"] = {"attributes": attributes}
    parts += len(rows)
gltf["extensionsUsed"] = sorted({*gltf.get("extensionsUsed", []), "EXT_mesh_gpu_instancing"})
gltf["extensionsRequired"] = sorted({*gltf.get("extensionsRequired", []), "EXT_mesh_gpu_instancing"})

# ---------- animation ----------

REST = {"translation": (0, 0, 0), "rotation": (0, 0, 0, 1), "scale": (1, 1, 1)}
CUT = struct.unpack("<f", struct.pack("<f", 687 / 30))[0]
clips, held = [], []
for clip in gltf.get("animations", []):
    samplers, channels = [], []
    for c in clip["channels"]:
        s, path = clip["samplers"][c["sampler"]], c["target"]["path"]
        node = nodes[c["target"]["node"]]
        times, values = [t[0] for t in read(s["input"])], read(s["output"])
        how = "STEP" if path == "scale" else s.get("interpolation", "LINEAR")
        assert len(times) == len(values), clip["name"]
        rest = node.get(path, REST[path])
        if all(max(abs(a - b) for a, b in zip(v, values[0])) < 1e-6 for v in values):
            if max(abs(a - b) for a, b in zip(values[0], rest)) < 1e-5:
                continue  # the node already stands like this
            times, values = times[:1], values[:1]
        elif how == "STEP":
            keep = [i for i in range(len(values)) if i == 0 or values[i] != values[i - 1]]
            times, values = [times[i] for i in keep], [values[i] for i in keep]
        else:
            for i in range(1, len(values)):
                if path == "translation" and math.dist(values[i], values[i - 1]) > 500:
                    assert abs(times[i] - CUT) < 1e-5, (clip["name"], times[i])
                    times.insert(i, times[i] - 0.0005)
                    values.insert(i, values[i - 1])
                    held.append(clip["name"])
                    break
        samplers.append({"input": add([(t,) for t in times], "SCALAR", True), "interpolation": how, "output": add(values, "VEC4" if path == "rotation" else "VEC3")})
        channels.append({"sampler": len(samplers) - 1, "target": c["target"]})
    if channels:
        clips.append({"name": clip["name"], "channels": channels, "samplers": samplers})
dropped = len(gltf["animations"]) - len(clips)
gltf["animations"] = clips

data = b"".join(chunks)
gltf["bufferViews"], gltf["accessors"] = new_views, new_accessors
gltf["buffers"] = [{"byteLength": len(data), "uri": f"{name_out}.bin"}]
target.mkdir(parents=True, exist_ok=True)
(target / f"{name_out}.bin").write_bytes(data)
(target / f"{name_out}.gltf").write_text(json.dumps(gltf, separators=(",", ":")), encoding="utf-8")
shutil.copy2(source / "signals.json", target / "signals.json")
shutil.copytree(source / "textures", target / "textures")
print("FINISHED", len(instances), "instanced objects with", parts, "parts;", len(clips), "clips,", dropped, "empty clips dropped; held at the cut:", held)