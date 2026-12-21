"""MindPROS checkpoint, approval and backup tool. Run with system Python 3.

  python checkpoint.py init
  python checkpoint.py create LCG01_S01 CP01 --source 04_scenes/LCG_01/Scene_01/working/LCG01_S01_WORK_v001.blend
  python checkpoint.py set-status LCG01_S01_CP01_v001 PREVIEW_READY
  python checkpoint.py approve LCG01_S01_CP01_v001 --approved-by NAME
  python checkpoint.py restore LCG01_S01_CP01_v001
  python checkpoint.py copy-scene LCG01_S01_FINAL_v001 LCG01_S02
  python checkpoint.py verify --all
  python checkpoint.py backup
  python checkpoint.py set-reference NB-01 WAITING_FOR_IMAGE
  python checkpoint.py add-reference 01_references/motherboard/NB-01_motherboard_pcb_v001.png --id NB-01
  python checkpoint.py add-dependency LCG01_S01 "Camera push-in" --depends-on "Board assembly"
  python checkpoint.py status

Running create again for an existing step makes the next revision. Nothing is ever overwritten.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "00_documentation"
BACKUPS = ROOT / "07_backups"
OPS = Path(__file__).with_name("blend_ops.py")
STATES = ["DRAFT", "PREVIEW_READY", "APPROVED", "REVISION_REQUIRED", "SUPERSEDED"]

DIRECTORIES = """
00_documentation
01_references/motherboard
01_references/processor
01_references/requirements
01_references/capabilities
01_references/processor_layers
01_references/internal_environment
01_references/functional_units
01_references/original_branding
02_assets/geometry
02_assets/materials
02_assets/textures
02_assets/icons
02_assets/lighting
02_assets/effects
02_assets/cameras
03_scripts/utilities
03_scripts/asset_generation
03_scripts/animation
03_scripts/validation
03_scripts/rendering
03_scripts/export
05_renders/test_frames
05_renders/preview_videos
05_renders/final_frames
06_web_exports/webp
06_web_exports/webm
06_web_exports/manifests
07_backups/approved_scenes
07_backups/project_metadata
07_backups/scripts
""".split() + [
    f"04_scenes/LCG_01/Scene_{n:02d}/{sub}"
    for n in (1, 2, 3) for sub in ("working", "checkpoints", "previews", "approved")
]

EMPTY_DOCS = {
    "asset_registry.json": {"assets": {}},
    "progress.json": {"scenes": {f"LCG01_S{n:02d}": {"status": "NOT_STARTED"} for n in (1, 2, 3)}},
    "continuity_manifest.json": {"checkpoints": {}},
    "reference_registry.json": {"references": {}},
    "checkpoint_registry.json": {"checkpoints": {}},
    "animation_timeline.json": {"fps": 30, "scenes": {}},
    "approved_versions.json": {"scenes": {}},
}

# ID: (asset, folder in 01_references, references that must be accepted and attached first)
CATALOG = {
    "NB-01": ("Motherboard PCB", "motherboard", []),
    "NB-02": ("MindPROS central processor", "processor", []),
    "NB-03": ("Team semiconductor module", "requirements", []),
    "NB-04": ("System semiconductor module", "requirements", ["NB-03"]),
    "NB-05": ("Infrastructure semiconductor module", "requirements", ["NB-03"]),
    "NB-06": ("Mission semiconductor module", "requirements", ["NB-03"]),
    "NB-07": ("Talent semiconductor module", "capabilities", []),
    "NB-08": ("Product Engineering semiconductor module", "capabilities", ["NB-07"]),
    "NB-09": ("AI and Program Delivery semiconductor module", "capabilities", ["NB-07"]),
    "NB-10": ("Data Center Operations semiconductor module", "capabilities", ["NB-07"]),
    "NB-11": ("Metallic processor cover", "processor_layers", ["NB-02"]),
    "NB-12": ("Thermal interface layer", "processor_layers", ["NB-02"]),
    "NB-13": ("Silicon die", "processor_layers", ["NB-02"]),
    "NB-14": ("Processor substrate", "processor_layers", ["NB-02"]),
    "NB-15": ("Electrical contact layer", "processor_layers", ["NB-02"]),
    "NB-16": ("Internal semiconductor environment", "internal_environment", ["NB-13"]),
}


class ToolError(Exception):
    pass


# ---------- helpers ----------

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rel(path):
    path = Path(path).resolve()
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def project_file(text):
    """Resolve a path given relative to the project root or absolute. It must be an existing project file."""
    path = Path(text)
    path = (path if path.is_absolute() else ROOT / path).resolve()
    if not path.is_file():
        raise ToolError(f"File not found: {path}")
    if not path.is_relative_to(ROOT):
        raise ToolError(f"Copy the file into the project first: {path}")
    return path


def load(name):
    path = DOCS / name
    if not path.exists():
        raise ToolError(f"{name} is missing. Run init or restore it from 07_backups/project_metadata.")
    return json.loads(path.read_text(encoding="utf-8"))


def save(name, data):
    temp = DOCS / (name + ".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, DOCS / name)


def log(message):
    with open(DOCS / "change_log.md", "a", encoding="utf-8") as handle:
        handle.write(f"- {now()} {message}\n")


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def protect(path):
    os.chmod(path, stat.S_IREAD)


def discard(path):
    """Remove a partial file this tool just made."""
    if path.exists():
        os.chmod(path, stat.S_IWRITE)
        path.unlink()


@contextlib.contextmanager
def locked():
    DOCS.mkdir(parents=True, exist_ok=True)
    lock = DOCS / ".checkpoint.lock"
    try:
        handle = os.open(lock, os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        raise ToolError(f"Another checkpoint command is running. If none is, delete {lock}") from None
    try:
        yield
    finally:
        os.close(handle)
        lock.unlink()


def scene_dir(scene_id):
    match = re.fullmatch(r"LCG(\d\d)_S(\d\d)", scene_id)
    if not match:
        raise ToolError(f"Scene ID must look like LCG01_S01, not {scene_id}")
    path = ROOT / "04_scenes" / f"LCG_{match[1]}" / f"Scene_{match[2]}"
    if not path.is_dir():
        raise ToolError(f"Scene folder does not exist: {path}")
    return path


def next_version(folder, prefix, known=()):
    names = [p.name for p in folder.glob(f"{prefix}_v*.blend")] + list(known)
    used = [int(m[1]) for n in names if (m := re.match(rf"{re.escape(prefix)}_v(\d+)", n))]
    return max(used, default=0) + 1


def get_entry(registry, checkpoint_id):
    try:
        return registry["checkpoints"][checkpoint_id]
    except KeyError:
        raise ToolError(f"Unknown checkpoint: {checkpoint_id}") from None


def blender():
    override = os.environ.get("MINDPROS_BLENDER")
    if override:
        return override
    found = []
    for base in (os.environ.get("LOCALAPPDATA", "") + "/Programs", os.environ.get("PROGRAMFILES", "")):
        found += Path(base, "Blender Foundation").glob("Blender */blender.exe")
    if not found:
        raise ToolError("Blender was not found. Set MINDPROS_BLENDER to blender.exe.")
    return str(max(found, key=lambda p: [int(x) for x in re.findall(r"\d+", p.parent.name)]))


def run_ops(*arguments):
    command = [blender(), "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
               "--python", str(OPS), "--", *map(str, arguments)]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    if done.returncode:
        raise ToolError("Blender failed:\n" + (done.stdout + done.stderr)[-2500:])


def inspect(path):
    """Open the file in a separate Blender process and describe it."""
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "inspect.json"
        run_ops("inspect", path, out)
        data = json.loads(out.read_text(encoding="utf-8"))
    for item in data["externals"]:
        full = Path(item["path"])
        if "<UDIM>" in full.name:
            tiles = sorted(full.parent.glob(full.name.replace("<UDIM>", "[0-9][0-9][0-9][0-9]")))
            item["exists"] = bool(tiles)
            item["sha256"] = hashlib.sha256("".join(map(sha256, tiles)).encode()).hexdigest() if tiles else None
        else:
            item["exists"] = full.is_file()
            item["sha256"] = sha256(full) if item["exists"] else None
        item["path"] = rel(full)
        if not item["exists"]:
            data["issues"].append(f"Missing file: {item['path']}")
        elif not item["relative"]:
            data["issues"].append(f"Absolute path stored for {item['path']}")
    for dep in data["animation_dependencies"]:
        for driver in dep.get("drivers", []):
            if not driver["valid"]:
                data["issues"].append(f"Broken driver on {dep['name']}: {driver['property']}")
    return data


def register_reference(references, path):
    path = project_file(path)
    if not path.is_relative_to(ROOT / "01_references"):
        raise ToolError(f"Reference images belong in 01_references: {path}")
    key = rel(path)
    digest = sha256(path)
    old = references["references"].get(key)
    if old and old["sha256"] != digest:
        raise ToolError(f"{key} changed since it was registered. Save the new image under a new name.")
    if not old:
        references["references"][key] = {
            "category": path.relative_to(ROOT / "01_references").parts[0],
            "sha256": digest, "registered": now(), "used_by": [],
        }
    return key


def sidecar(entry):
    return (ROOT / entry["blend_file"]).with_suffix(".json")


def update_indexes(entry, data):
    """Refresh the registries that are derived from a new checkpoint or final."""
    cid, scene_id = entry["checkpoint_id"], entry["scene_id"]
    manifest = load("continuity_manifest.json")
    manifest["checkpoints"][cid] = data["continuity"]
    save("continuity_manifest.json", manifest)

    timeline = load("animation_timeline.json")
    scene = timeline["scenes"].setdefault(scene_id, {"manual_dependencies": []})
    scene.update(frame_range=data["frame_range"], source_checkpoint=cid, dependencies=data["animation_dependencies"])
    save("animation_timeline.json", timeline)

    assets = load("asset_registry.json")
    for name in entry["created_assets"] + entry["modified_assets"]:
        record = assets["assets"].setdefault(f"{scene_id}/{name}", {"created_in": cid})
        record["last_changed_in"] = cid
    save("asset_registry.json", assets)

    progress = load("progress.json")
    state = progress["scenes"].setdefault(scene_id, {})
    state.update(status=entry["status"], latest=cid, updated=now())
    save("progress.json", progress)


def build_entry(cid, scene_id, step, revision, parent, target, data, status, registry):
    before = {}
    if parent:
        before = json.loads(sidecar(get_entry(registry, parent)).read_text(encoding="utf-8"))["inventory"]
    after = data["inventory"]
    digest = sha256(target)
    return {
        "checkpoint_id": cid,
        "scene_id": scene_id,
        "step_id": step,
        "revision": revision,
        "parent_checkpoint": parent,
        "blend_file": rel(target),
        "created": now(),
        "blender_version": data["blender_version"],
        "frame_range": data["frame_range"],
        "current_frame": data["current_frame"],
        "created_assets": sorted(set(after) - set(before)),
        "modified_assets": sorted(k for k in after if k in before and after[k] != before[k]),
        "removed_assets": sorted(set(before) - set(after)),
        "reference_images": [],
        "scripts": [],
        "previews": [],
        "external_dependencies": data["externals"],
        "status": status,
        "known_issues": list(data["issues"]),
        "sha256": digest,
        "verified": {"time": now(), "method": "separate Blender process"},
    }


def publish(partial, target, data):
    """Give a verified partial file its final name, then write its sidecar. Never replaces a file."""
    side = target.with_suffix(".json")
    if target.exists() or side.exists():
        raise ToolError(f"Refusing to overwrite {target}")
    os.rename(partial, target)
    side.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    protect(target)
    protect(side)


# ---------- commands ----------

def cmd_init(args):
    for folder in DIRECTORIES:
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    for name, content in EMPTY_DOCS.items():
        if not (DOCS / name).exists():
            save(name, content)
    references = load("reference_registry.json")
    catalog = references.setdefault("catalog", {})
    for key, (asset, folder, attach) in CATALOG.items():
        catalog.setdefault(key, {"asset": asset, "directory": f"01_references/{folder}", "attach": attach,
                                 "status": "NOT_REQUESTED", "accepted_file": None})
    save("reference_registry.json", references)
    if not (DOCS / "change_log.md").exists():
        (DOCS / "change_log.md").write_text("# Change log\n\n", encoding="utf-8")
        log("Project structure created")
    print(f"Project ready: {ROOT}")


def cmd_create(args):
    folder = scene_dir(args.scene)
    if not re.fullmatch(r"CP\d\d", args.step):
        raise ToolError("Step must look like CP01")
    source = project_file(args.source)
    if source.suffix != ".blend" or source.parent.parent != folder:
        raise ToolError(f"Source must be a .blend inside {folder}. Save the scene to its working folder first.")
    registry, references = load("checkpoint_registry.json"), load("reference_registry.json")
    entries = registry["checkpoints"]
    parent = args.parent or next((k for k, v in reversed(entries.items()) if v["scene_id"] == args.scene), None)
    if parent:
        get_entry(registry, parent)
    scripts = [project_file(p) for p in args.script]
    previews = [project_file(p) for p in args.preview]
    refs = [register_reference(references, p) for p in args.ref]

    prefix = f"{args.scene}_{args.step}"
    revision = next_version(folder / "checkpoints", prefix, entries)
    cid = f"{prefix}_v{revision:03d}"
    target = folder / "checkpoints" / f"{cid}.blend"
    partial = target.with_name(f"{cid}.partial.blend")
    try:
        shutil.copyfile(source, partial)
        if sha256(source) != sha256(partial):
            raise ToolError("The source changed while it was being copied. Try again.")
        data = inspect(partial)
        publish(partial, target, data)
    finally:
        discard(partial)

    entry = build_entry(cid, args.scene, args.step, revision, parent, target, data, "DRAFT", registry)
    used = {e["path"] for e in data["externals"] if e["path"].startswith("01_references/") and e["exists"]}
    refs = sorted(set(refs) | {register_reference(references, p) for p in used})
    entry["reference_images"] = refs
    entry["scripts"] = [{"path": rel(p), "sha256": sha256(p)} for p in scripts]
    entry["previews"] = [rel(p) for p in previews]
    entry["known_issues"] += args.issue
    for old in entries.values():
        if old["scene_id"] == args.scene and old["step_id"] == args.step and old["status"] != "APPROVED":
            old["status"] = "SUPERSEDED"
    entries[cid] = entry
    for key in refs:
        references["references"][key]["used_by"].append(cid)
    save("checkpoint_registry.json", registry)
    save("reference_registry.json", references)
    update_indexes(entry, data)
    log(f"Created {cid}" + (f" from {parent}" if parent else ""))
    print(f"Created and verified {entry['blend_file']}")
    for issue in entry["known_issues"]:
        print(f"  issue: {issue}")


def cmd_set_status(args):
    if args.status == "APPROVED":
        raise ToolError("Use approve, which packs and verifies a FINAL file.")
    registry = load("checkpoint_registry.json")
    entry = get_entry(registry, args.id)
    if entry["status"] == "APPROVED":
        raise ToolError("Approved versions are read-only. Approve a newer checkpoint to replace this one.")
    for text in args.preview:
        preview = rel(project_file(text))
        if preview not in entry["previews"]:
            entry["previews"].append(preview)
    entry["status"] = args.status
    entry["known_issues"] += args.issue
    save("checkpoint_registry.json", registry)
    progress = load("progress.json")
    state = progress["scenes"].get(entry["scene_id"], {})
    if state.get("latest") == args.id:
        state.update(status=args.status, updated=now())
        save("progress.json", progress)
    log(f"{args.id} is now {args.status}")
    print(f"{args.id}: {args.status}")


def check_file(entry):
    """Problems found by hash and by reopening the file in a separate Blender process."""
    path = ROOT / entry["blend_file"]
    if not path.is_file():
        return ["file is missing"]
    if sha256(path) != entry["sha256"]:
        return ["file content changed since it was recorded"]
    if not sidecar(entry).is_file():
        return ["metadata sidecar is missing"]
    data = inspect(path)
    problems = [i for i in data["issues"] if i.startswith(("Missing", "Broken"))]
    recorded = {e["path"]: e["sha256"] for e in entry["external_dependencies"]}
    problems += [f"external file changed: {e['path']}" for e in data["externals"]
                 if e["exists"] and recorded.get(e["path"]) not in (None, e["sha256"])]
    return problems


def cmd_verify(args):
    registry = load("checkpoint_registry.json")
    if not args.all and not args.id:
        raise ToolError("Give a checkpoint ID or --all")
    failed = 0
    for cid in (registry["checkpoints"] if args.all else [args.id]):
        try:
            problems = check_file(get_entry(registry, cid))
        except ToolError as error:
            problems = [str(error)]
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'OK'} {cid}" + "".join(f"\n  {p}" for p in problems))
    if failed:
        raise ToolError(f"{failed} file(s) have problems")


def backup_final(entry):
    folder = BACKUPS / "approved_scenes"
    for source in (ROOT / entry["blend_file"], sidecar(entry)):
        target = folder / source.name
        if not target.exists():
            partial = folder / (source.name + ".partial")
            discard(partial)
            shutil.copyfile(source, partial)
            os.rename(partial, target)
            protect(target)
        if sha256(target) != sha256(source):
            raise ToolError(f"Backup does not match its source: {target}")


def backup_project():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    shutil.copytree(DOCS, BACKUPS / "project_metadata" / stamp, ignore=shutil.ignore_patterns("*.lock", "*.tmp"))
    shutil.copytree(ROOT / "03_scripts", BACKUPS / "scripts" / stamp, ignore=shutil.ignore_patterns("__pycache__"))
    return stamp


def cmd_approve(args):
    registry, approved = load("checkpoint_registry.json"), load("approved_versions.json")
    source = get_entry(registry, args.id)
    if source["status"] != "PREVIEW_READY":
        raise ToolError(f"{args.id} is {source['status']}. Set it to PREVIEW_READY after its preview is reviewed.")
    problems = check_file(source)
    if problems:
        raise ToolError("Cannot approve: " + "; ".join(problems))
    scene_id = source["scene_id"]
    folder = scene_dir(scene_id) / "approved"
    prefix = f"{scene_id}_FINAL"
    revision = next_version(folder, prefix, registry["checkpoints"])
    cid = f"{prefix}_v{revision:03d}"
    target = folder / f"{cid}.blend"
    partial = folder / f"{cid}.partial.blend"
    discard(partial)
    try:
        run_ops("pack", ROOT / source["blend_file"], partial)
        data = inspect(partial)
        if data["externals"] or data["issues"]:
            remaining = [e["path"] for e in data["externals"]] + data["issues"]
            raise ToolError("Not approved. These would leave the file dependent on outside data: " + "; ".join(remaining))
        publish(partial, target, data)
    finally:
        discard(partial)

    entry = build_entry(cid, scene_id, "FINAL", revision, args.id, target, data, "APPROVED", registry)
    for key in ("reference_images", "scripts", "previews"):
        entry[key] = source[key]
    entry["approved_by"] = args.approved_by
    for old in registry["checkpoints"].values():
        if old["scene_id"] == scene_id and old["status"] == "APPROVED":
            old["status"] = "SUPERSEDED"
    source["status"] = "APPROVED"
    registry["checkpoints"][cid] = entry
    record = approved["scenes"].setdefault(scene_id, {"history": []})
    record["history"].append(cid)
    record.update(current=cid, blend_file=entry["blend_file"], sha256=entry["sha256"],
                  source_checkpoint=args.id, approved_by=args.approved_by, approved=now())
    save("checkpoint_registry.json", registry)
    save("approved_versions.json", approved)
    update_indexes(entry, data)
    log(f"Approved {args.id} as {cid} (by {args.approved_by})")
    backup_final(entry)
    backup_project()
    print(f"Approved, packed, verified and backed up: {entry['blend_file']}")


def cmd_backup(args):
    registry = load("checkpoint_registry.json")
    finals = [e for e in registry["checkpoints"].values() if e["step_id"] == "FINAL"]
    for entry in finals:
        if sha256(ROOT / entry["blend_file"]) != entry["sha256"]:
            raise ToolError(f"{entry['checkpoint_id']} changed since approval. Restore it from 07_backups.")
        backup_final(entry)
    stamp = backup_project()
    log(f"Backed up {len(finals)} approved scene(s), metadata and scripts ({stamp})")
    print(f"Backup {stamp}: {len(finals)} approved scene(s), metadata, scripts")


def copy_to_working(checkpoint_id, scene_id):
    entry = get_entry(load("checkpoint_registry.json"), checkpoint_id)
    source = ROOT / entry["blend_file"]
    if sha256(source) != entry["sha256"]:
        raise ToolError(f"{checkpoint_id} changed since it was recorded")
    folder = scene_dir(scene_id) / "working"
    prefix = f"{scene_id}_WORK"
    target = folder / f"{prefix}_v{next_version(folder, prefix):03d}.blend"
    # Every scene subfolder has the same depth, so relative paths in the file stay valid.
    with open(source, "rb") as reader, open(target, "xb") as writer:
        shutil.copyfileobj(reader, writer)
    if sha256(target) != entry["sha256"]:
        raise ToolError(f"Copy does not match its source: {target}")
    log(f"Copied {checkpoint_id} to {rel(target)}")
    print(f"New working file: {rel(target)}")


def cmd_restore(args):
    entry = get_entry(load("checkpoint_registry.json"), args.id)
    copy_to_working(args.id, entry["scene_id"])


def cmd_copy_scene(args):
    copy_to_working(args.id, args.scene)


def cmd_add_reference(args):
    references = load("reference_registry.json")
    if args.id and len(args.paths) != 1:
        raise ToolError("Give exactly one image with --id")
    for path in args.paths:
        key = register_reference(references, path)
        if args.id:
            item = catalog_item(references, args.id)
            if Path(key).parent.as_posix() != item["directory"] or not Path(key).name.startswith(args.id + "_"):
                raise ToolError(f"{args.id} belongs in {item['directory']} with a name starting {args.id}_")
            references["references"][key]["reference_id"] = args.id
            item.update(status="ACCEPTED", accepted_file=key, updated=now())
            log(f"Accepted reference {args.id}: {key}")
        print(f"Registered {key}")
    save("reference_registry.json", references)


def catalog_item(references, reference_id):
    try:
        return references["catalog"][reference_id]
    except KeyError:
        raise ToolError(f"Unknown reference ID: {reference_id}") from None


def cmd_set_reference(args):
    references = load("reference_registry.json")
    item = catalog_item(references, args.id)
    needed = {key: catalog_item(references, key) for key in item["attach"]}
    waiting = [key for key, other in needed.items() if not other["accepted_file"]]
    if waiting and args.status != "NOT_REQUESTED":
        raise ToolError(f"{args.id} needs these accepted first: {', '.join(waiting)}")
    item.update(status=args.status, updated=now())
    save("reference_registry.json", references)
    log(f"Reference {args.id} is now {args.status}")
    print(f"{args.id}: {args.status}")
    for other in needed.values():
        print(f"  attach: {other['accepted_file']}")


def cmd_add_dependency(args):
    scene_dir(args.scene)
    timeline = load("animation_timeline.json")
    scene = timeline["scenes"].setdefault(args.scene, {"manual_dependencies": []})
    scene["manual_dependencies"].append(
        {"animation": args.animation, "depends_on": args.depends_on, "frames": args.frames, "recorded": now()})
    save("animation_timeline.json", timeline)
    print("Dependency recorded")


def cmd_status(args):
    for cid, entry in load("checkpoint_registry.json")["checkpoints"].items():
        print(f"{entry['status']:<18} {cid}  parent={entry['parent_checkpoint']}")
    for scene, record in load("approved_versions.json")["scenes"].items():
        print(f"Current approved {scene}: {record['current']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    p = sub.add_parser("create")
    p.add_argument("scene")
    p.add_argument("step")
    p.add_argument("--source", required=True)
    p.add_argument("--parent")
    for flag in ("--ref", "--script", "--preview", "--issue"):
        p.add_argument(flag, action="append", default=[])
    p = sub.add_parser("set-status")
    p.add_argument("id")
    p.add_argument("status", choices=STATES)
    p.add_argument("--preview", action="append", default=[])
    p.add_argument("--issue", action="append", default=[])
    p = sub.add_parser("approve")
    p.add_argument("id")
    p.add_argument("--approved-by", required=True)
    p = sub.add_parser("verify")
    p.add_argument("id", nargs="?")
    p.add_argument("--all", action="store_true")
    sub.add_parser("backup")
    sub.add_parser("restore").add_argument("id")
    p = sub.add_parser("copy-scene")
    p.add_argument("id")
    p.add_argument("scene")
    p = sub.add_parser("add-reference")
    p.add_argument("paths", nargs="+")
    p.add_argument("--id")
    p = sub.add_parser("set-reference")
    p.add_argument("id")
    p.add_argument("status", choices=["NOT_REQUESTED", "WAITING_FOR_IMAGE", "CORRECTION_REQUESTED"])
    p = sub.add_parser("add-dependency")
    p.add_argument("scene")
    p.add_argument("animation")
    p.add_argument("--depends-on", action="append", required=True)
    p.add_argument("--frames", nargs=2, type=int)
    sub.add_parser("status")
    args = parser.parse_args()
    command = globals()["cmd_" + args.command.replace("-", "_")]
    try:
        with locked():
            command(args)
    except (ToolError, OSError, subprocess.TimeoutExpired) as error:
        sys.exit(f"ERROR: {error}")


if __name__ == "__main__":
    main()
