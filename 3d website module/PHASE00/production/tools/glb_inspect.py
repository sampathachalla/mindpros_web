"""Compact GLB/glTF summary: nodes, meshes, materials, animations, cameras, extensions, bounds.

usage: python glb_inspect.py FILE.glb [--json]
Prints a short report (no geometry dumps) so it is cheap to read in an agent session.
"""
import json
import struct
import sys
from pathlib import Path


def load(path):
    data = Path(path).read_bytes()
    if data[:4] == b"glTF":
        length = struct.unpack_from("<I", data, 8)[0]
        off, doc, binary = 12, None, b""
        while off < length:
            clen, ctype = struct.unpack_from("<II", data, off)
            chunk = data[off + 8: off + 8 + clen]
            if ctype == 0x4E4F534A:
                doc = json.loads(chunk)
            elif ctype == 0x004E4942:
                binary = chunk
            off += 8 + clen
        return doc, binary
    return json.loads(data), b""


def summarize(path):
    doc, _ = load(path)
    acc = doc.get("accessors", [])
    tris = 0
    lo, hi = [float("inf")] * 3, [float("-inf")] * 3
    for m in doc.get("meshes", []):
        for p in m.get("primitives", []):
            if "indices" in p:
                tris += acc[p["indices"]]["count"] // 3
            pos = acc[p["attributes"]["POSITION"]]
            if "min" in pos:
                lo = [min(a, b) for a, b in zip(lo, pos["min"])]
                hi = [max(a, b) for a, b in zip(hi, pos["max"])]
    anims = []
    for a in doc.get("animations", []):
        dur = 0.0
        for s in a.get("samplers", []):
            dur = max(dur, max(acc[s["input"]].get("max", [0])))
        targets = sorted({(doc["nodes"][c["target"]["node"]].get("name", c["target"]["node"]), c["target"]["path"])
                          for c in a.get("channels", []) if "node" in c.get("target", {})})
        anims.append({"name": a.get("name"), "channels": len(a.get("channels", [])),
                      "duration_s": round(dur, 4), "targets": [f"{n}.{p}" for n, p in targets]})
    return {
        "file": str(path),
        "bytes": Path(path).stat().st_size,
        "generator": doc.get("asset", {}).get("generator"),
        "extensionsUsed": doc.get("extensionsUsed", []),
        "nodes": [n.get("name", i) for i, n in enumerate(doc.get("nodes", []))],
        "meshes": len(doc.get("meshes", [])),
        "triangles": tris,
        "mesh_local_bounds": [lo, hi] if tris else None,
        "materials": [m.get("name") for m in doc.get("materials", [])],
        "textures": len(doc.get("textures", [])),
        "skins": len(doc.get("skins", [])),
        "cameras": [c.get("name", c.get("type")) for c in doc.get("cameras", [])],
        "lights": len(doc.get("extensions", {}).get("KHR_lights_punctual", {}).get("lights", [])),
        "animations": anims,
    }


if __name__ == "__main__":
    s = summarize(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(s, indent=1))
    else:
        for k, v in s.items():
            print(f"{k}: {v}")
