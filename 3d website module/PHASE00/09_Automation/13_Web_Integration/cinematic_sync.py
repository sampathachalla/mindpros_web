"""Publish rendered exports into the React delivery folders, one scene at a time.

usage:
  python cinematic_sync.py --scene P03-C02        one component (or PHASE00, S01, TR_LCG01_to_LCG02)
  python cinematic_sync.py --lcg LCG03            every component of one group
  python cinematic_sync.py --all                  every scene that has exports
  python cinematic_sync.py --all --watch          keep watching; publish after each finished render
  options: --force (republish unchanged sources), --dry-run

Export convention (written by the Blender export scripts), per scene:
  <export_dir>/desktop/  and  <export_dir>/mobile/   each holding ONE of:
      still.png                        -> static scene      (optional poster.png)
      frames/<name>_0001.png ...       -> frame sequence    (optional poster.png)
      video/*.mp4 | *.webm             -> video             (optional poster.png)
  <export_dir>/model/<name>.glb  optional real-time 3D model for a still scene (ignored when frames or video exist)
  <export_dir>/export.json   optional: {"camera", "fps", "scroll_distance", "alt", "source"}
  <export_dir>/anchors.json  optional: normalised interaction anchors
  <export_dir>/RENDERING.lock  present while a render is still writing: the scene is skipped

What a publish does:
  1. validates every file (decodes each image, checks sizes and numbering, waits
     until files stop changing) and refuses partial renders;
  2. skips the scene when its source hash matches the published one;
  3. converts PNG to WebP into a new version folder vNNN (unreferenced until
     step 4, so the browser never sees half a version);
  4. rewrites manifest.json last, atomically; older version folders are kept.
Only the named scenes are touched: other components are never rebuilt.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "app" / "public" / "cinematic"
MAP = ROOT / "12_Website" / "01_Manifests" / "react_structure_map.json"
STILL_WIDTHS = (1920, 1280, 960)
THUMB_WIDTH = 480
STILL_QUALITY, FRAME_QUALITY = 92, 85
STABLE_SECONDS = 2.0
VIDEO_TYPES = {".mp4": "video/mp4", ".webm": "video/webm"}


class SyncError(Exception):
    pass


def log(msg):
    print(msg, flush=True)


def scenes():
    """scene_id -> (export_dir, public_dir, group) from the generated structure map."""
    if not MAP.is_file():
        sys.exit("react_structure_map.json missing: run generate_react_structure.py first")
    m = json.loads(MAP.read_text(encoding="utf-8"))
    out = {"PHASE00": (ROOT / m["phase00"]["export"], PUB / "phase00", "PHASE00")}
    for c in m["components"]:
        out[c["component_id"]] = (ROOT / c["production"] / "11_Exports" / "Web", ROOT / c["public"], c["lcg_id"])
    for p in m["pathways"] + m["sequential"]:
        out[p["id"]] = (ROOT / p["export"], PUB / p["publicDir"], "TRANSITIONS")
    return out


def sha_files(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.name.encode())
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def wait_stable(paths):
    """Refuse files that are still being written (size or mtime changing)."""
    def snap():
        return {p: (p.stat().st_size, p.stat().st_mtime) for p in paths}
    first = snap()
    newest = max((t for _, t in first.values()), default=0)
    if time.time() - newest < STABLE_SECONDS:
        time.sleep(STABLE_SECONDS)
    if snap() != first:
        raise SyncError("files are still changing (render in progress)")


def check_image(p):
    if p.stat().st_size == 0:
        raise SyncError(f"{p.name} is empty")
    try:
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            im.load()
            return im.size
    except Exception as e:  # noqa: BLE001
        raise SyncError(f"{p.name} is not a complete image: {e}") from e


def frame_number(p):
    m = re.search(r"(\d+)$", p.stem)
    return int(m.group(1)) if m else None


def detect(vdir):
    """Describe one variant folder, or None when it holds nothing."""
    if not vdir.is_dir():
        return None
    still = vdir / "still.png"
    frames = sorted((vdir / "frames").glob("*.png")) if (vdir / "frames").is_dir() else []
    videos = sorted(p for p in (vdir / "video").glob("*") if p.suffix.lower() in VIDEO_TYPES) if (vdir / "video").is_dir() else []
    kinds = [k for k, v in (("static", still.is_file()), ("frames", frames), ("video", videos)) if v]
    if not kinds:
        return None
    if len(kinds) > 1:
        raise SyncError(f"{vdir.name}: holds more than one media type {kinds}; keep one")
    poster = vdir / "poster.png"
    files = ([still] if kinds[0] == "static" else frames or videos) + ([poster] if poster.is_file() else [])
    wait_stable(files)
    info = {"type": kinds[0], "files": files, "poster": poster if poster.is_file() else None}
    if kinds[0] == "static":
        info["size"] = check_image(still)
    elif kinds[0] == "frames":
        nums = [frame_number(p) for p in frames]
        if None in nums:
            raise SyncError(f"{vdir.name}: frame names must end in a number")
        expected = list(range(nums[0], nums[0] + len(nums)))
        if nums != expected:
            missing = sorted(set(expected) - set(nums))[:10]
            raise SyncError(f"{vdir.name}: frame sequence has gaps, missing {missing}")
        sizes = {check_image(p) for p in frames}
        if len(sizes) != 1:
            raise SyncError(f"{vdir.name}: frames have different sizes {sorted(sizes)}")
        info.update(size=sizes.pop(), start=nums[0], count=len(nums))
    else:
        for v in videos:
            if v.stat().st_size == 0:
                raise SyncError(f"{v.name} is empty")
        info["size"] = None
    if info["poster"]:
        check_image(info["poster"])
    return info


def detect_model(export_dir):
    """The scene's real-time 3D model (model/*.glb), validated, or None."""
    mdir = export_dir / "model"
    glbs = sorted(mdir.glob("*.glb")) if mdir.is_dir() else []
    if not glbs:
        return None
    if len(glbs) > 1:
        raise SyncError(f"model/: holds {len(glbs)} GLB files; keep one")
    glb = glbs[0]
    wait_stable([glb])
    with open(glb, "rb") as f:
        head = f.read(20)
        if len(head) < 20:
            raise SyncError(f"{glb.name} is not a complete GLB")
        magic, version, length = struct.unpack("<4sII", head[:12])
        chunk_len, chunk_type = struct.unpack("<I4s", head[12:20])
        if magic != b"glTF" or version != 2 or chunk_type != b"JSON":
            raise SyncError(f"{glb.name} is not a glTF 2.0 binary")
        if length != glb.stat().st_size:
            raise SyncError(f"{glb.name} is truncated ({glb.stat().st_size} of {length} bytes)")
        try:
            gltf = json.loads(f.read(chunk_len))
        except Exception as e:  # noqa: BLE001
            raise SyncError(f"{glb.name} has an unreadable JSON chunk: {e}") from e
    cams = [n.get("name") for n in gltf.get("nodes", []) if "camera" in n]
    return {"file": glb, "bytes": length, "meshes": len(gltf.get("meshes", [])), "cameras": cams}


def to_webp(src, dst, width=None, quality=STILL_QUALITY):
    with Image.open(src) as im:
        im = im.convert("RGB")
        if width and im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, "WEBP", quality=quality, method=6)
        return im.size


def publish_variant(name, info, stage, version):
    """Write one variant into the staging folder; return its manifest entry (paths relative to the manifest)."""
    out = stage / name
    rel = f"{version}/{name}"
    entry = {"type": info["type"]}
    if info["type"] == "static":
        w, h = info["size"]
        srcset = []
        for target in sorted({min(w, x) for x in STILL_WIDTHS} | {w}, reverse=True):
            fn = f"still-{target}.webp"
            to_webp(info["files"][0], out / fn, target)
            srcset.append({"src": f"{rel}/{fn}", "w": target})
        entry.update(width=w, height=h, src=srcset[0]["src"], srcset=srcset)
    elif info["type"] == "frames":
        w, h = info["size"]
        for i, p in enumerate(info["files"][: info["count"]]):
            to_webp(p, out / "frames" / f"frame_{i + 1:04d}.webp", quality=FRAME_QUALITY)
        entry.update(width=w, height=h, count=info["count"], start=1, pattern=f"{rel}/frames/frame_{{index:04}}.webp")
    else:
        sources = []
        for v in info["files"]:
            if v.suffix.lower() not in VIDEO_TYPES:
                continue
            (out / "video").mkdir(parents=True, exist_ok=True)
            shutil.copy2(v, out / "video" / v.name)
            sources.append({"src": f"{rel}/video/{v.name}", "type": VIDEO_TYPES[v.suffix.lower()]})
        entry["sources"] = sources
        if info["poster"]:
            with Image.open(info["poster"]) as im:
                entry.update(width=im.width, height=im.height)
    if info["poster"]:
        to_webp(info["poster"], out / "poster.webp")
        entry["poster"] = f"{rel}/poster.webp"
    elif info["type"] == "frames":
        to_webp(info["files"][0], out / "poster.webp")
        entry["poster"] = f"{rel}/poster.webp"
    return entry


def read_side_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e:  # noqa: BLE001
        raise SyncError(f"{path.name} does not parse: {e}") from e


def next_version(pub):
    nums = [int(p.name[1:]) for p in pub.glob("v[0-9][0-9][0-9]") if p.is_dir()]
    return f"v{(max(nums) + 1 if nums else 1):03d}"


def write_json_atomic(path, data):
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def sync_scene(scene_id, export_dir, pub, force=False, dry=False):
    if (export_dir / "RENDERING.lock").exists():
        return "skipped: RENDERING.lock present"
    variants = {v: detect(export_dir / v) for v in ("desktop", "mobile")}
    variants = {k: v for k, v in variants.items() if v}
    # A model is the real-time view of a still scene; rendered frames or video
    # take priority, and model/ is then ignored.
    desktop = variants.get("desktop") or variants.get("mobile")
    model = detect_model(export_dir) if desktop and desktop["type"] == "static" else None
    if not variants:
        if detect_model(export_dir):
            raise SyncError("a model needs a desktop still too (shown while it loads and as fallback)")
        return "no exports"
    extras = [p for p in (export_dir / "export.json", export_dir / "anchors.json") if p.is_file()]
    files = [f for v in variants.values() for f in v["files"]] + extras + ([model["file"]] if model else [])
    source_hash = sha_files(files)
    manifest_path = pub / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {"scene_id": scene_id}
    if manifest.get("source_hash") == source_hash and not force:
        return f"unchanged ({manifest.get('asset_version')})"
    meta = read_side_json(extras[0]) if extras and extras[0].name == "export.json" else {}
    version = next_version(pub)
    if dry:
        return f"would publish {version}: " + ", ".join(f"{k}={v['type']}" for k, v in variants.items())

    # Written straight into the new version folder: the browser only reaches it
    # through manifest.json, which is rewritten last. (Renaming a staging folder
    # fails on Windows while the Vite dev server watches public/.)
    stage = pub / version
    try:
        entries = {k: publish_variant(k, v, stage, version) for k, v in variants.items()}
        primary = entries.get("desktop") or entries["mobile"]
        thumb_src = variants.get("desktop", variants.get("mobile"))
        thumb_file = thumb_src["poster"] or (thumb_src["files"][0] if thumb_src["type"] != "video" else None)
        if thumb_file:
            to_webp(thumb_file, stage / "thumbnail.webp", THUMB_WIDTH)
        model_entry = None
        if model:
            (stage / "model").mkdir(parents=True, exist_ok=True)
            shutil.copy2(model["file"], stage / "model" / model["file"].name)
            model_entry = {"type": "glb", "src": f"{version}/model/{model['file'].name}", "bytes": model["bytes"],
                           "meshes": model["meshes"], "camera": meta.get("camera") if meta.get("camera") in model["cameras"]
                           else (model["cameras"][0] if model["cameras"] else None)}
        anchors = export_dir / "anchors.json"
        if anchors.is_file():
            write_json_atomic(stage / "anchors.json", read_side_json(anchors))  # must parse before it is published
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise

    previous = manifest.get("asset_version")
    manifest.update({
        "schema": "mindpros.cinematic.manifest/1",
        "status": "ACTIVE",
        "render_status": meta.get("render_status", "PREVIEW"),
        "owner_approved": False,
        "renderer": primary["type"],
        "asset_version": version,
        "previous_versions": ([previous] if previous else []) + manifest.get("previous_versions", []),
        "desktop": entries.get("desktop"),
        "mobile": entries.get("mobile"),
        "model": model_entry,
        "poster": primary.get("poster") or primary.get("src"),
        "thumbnail": f"{version}/thumbnail.webp" if thumb_file else None,
        "anchors": f"{version}/anchors.json" if anchors.is_file() else manifest.get("anchors", "anchors.json"),
        "fps": meta.get("fps", manifest.get("fps", 30)),
        "duration": (primary.get("count") / meta.get("fps", 30)) if primary.get("count") else meta.get("duration"),
        "scroll": {"distance": meta.get("scroll_distance", 0)},
        "camera": meta.get("camera"),
        "alt": meta.get("alt", manifest.get("alt")),
        "source": meta.get("source") or Path(os.path.relpath(export_dir, ROOT)).as_posix(),
        "source_hash": source_hash,
        "synced_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    write_json_atomic(manifest_path, manifest)
    return f"published {version} (" + ", ".join(f"{k}={v['type']}" for k, v in entries.items()) + (", model=glb" if model_entry else "") + ")"


def run(ids, table, force, dry, quiet=False):
    failures = 0
    for sid in ids:
        export_dir, pub, _ = table[sid]
        try:
            result = sync_scene(sid, export_dir, pub, force, dry)
        except SyncError as e:
            failures += 1
            result = f"REFUSED: {e}"
        if quiet and (result == "no exports" or result.startswith("unchanged")):
            continue
        if result != "no exports" or len(ids) == 1:
            log(f"{sid}: {result}")
    return failures


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scene", action="append", default=[])
    ap.add_argument("--lcg")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--watch", action="store_true")
    a = ap.parse_args()
    table = scenes()
    ids = list(a.scene)
    if a.lcg:
        ids += [k for k, v in table.items() if v[2] == a.lcg.upper()]
    if a.all:
        ids = list(table)
    unknown = [i for i in ids if i not in table]
    if unknown or not ids:
        sys.exit(f"unknown or no scenes: {unknown or 'give --scene, --lcg or --all'}")
    failures = run(ids, table, a.force, a.dry_run)
    if not a.watch:
        sys.exit(1 if failures else 0)
    log("watching exports (Ctrl+C to stop)")
    while True:
        time.sleep(3)
        run(ids, table, False, a.dry_run, quiet=True)


if __name__ == "__main__":
    main()
