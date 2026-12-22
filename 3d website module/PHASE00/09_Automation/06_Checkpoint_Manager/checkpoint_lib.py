"""Checkpoint core: create / validate / restore / compare. Used by the four CLI scripts here.

Layout: <target>/<checkpoint dir>/<CHECKPOINT_ID>/vNNN/
          checkpoint.json  state.json  dependency_versions.json  notes.md  source_files/  previews/
Small files (<= SMALL_BYTES) are copied into source_files/. Large files (.blend, .glb, textures...) are
stored once in 13_Archive/Checkpoint_Store/<sha[:2]>/<sha> and referenced by hash (no duplicates).
A version folder is never overwritten. Approved checkpoints are made read-only.
"""
import hashlib
import shutil
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01_Project"))
import mp_project as mp  # noqa: E402

SMALL_BYTES = 2 * 1024 * 1024
EXCLUDE_DIRS = {"08_Previews", "09_Previews", "09_Checkpoints", "10_Checkpoints", "10_Approved", "11_Approved",
                "11_Logs", "12_Logs", "__pycache__"}
LEVEL_OF = {"asset": "asset", "master_workstation": "master_workstation", "component": "component_scene",
            "scene": "component_scene", "lcg": "component_scene", "transition": "component_scene"}
SPECIAL_IDS = {"AUTO_PRE_RESTORE", "WIP"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_target(target):
    """ID (HW-001, P03-C02, LCG03, TR_..., MASTER_WORKSTATION, LCG03_P03-C02_S01) -> (kind, id, folder)."""
    if target.startswith("LCG") and "_P" in target:
        comp, folder = mp.find_scene(target)
        return "scene", target, folder
    kind, _, _, e = mp.find_entity(target)
    if kind == "material":
        raise KeyError("materials are checkpointed through the material library file, not here")
    return kind, target, mp.ROOT / e["path"]


def collect(kind, folder):
    out = []
    for p in sorted(folder.rglob("*")):
        if not p.is_file():
            continue
        parts = p.relative_to(folder).parts
        if any(x in EXCLUDE_DIRS for x in parts[:-1]):
            continue
        if kind == "component" and parts[0] == "05_Scenes":
            continue                                   # scenes have their own checkpoints
        if kind == "lcg" and parts[0] != "_Group" and len(parts) > 1:
            continue                                   # components are checkpointed separately
        if p.name.endswith((".blend1", ".blend@", ".tmp")):
            continue
        out.append(p)
    return out


def next_version(base):
    n = 1
    while (base / f"v{n:03d}").exists():
        n += 1
    return base / f"v{n:03d}"


def create(target, checkpoint_id, note="", previews=(), approved=False, approved_by=None):
    kind, tid, folder = resolve_target(target)
    levels = mp.load_definition()["checkpoint_levels"][LEVEL_OF[kind]]
    if checkpoint_id not in levels and checkpoint_id not in SPECIAL_IDS:
        raise ValueError(f"{checkpoint_id} not valid for {kind}; use one of {levels} or {sorted(SPECIAL_IDS)}")
    if approved and not approved_by:
        raise ValueError("an approved checkpoint needs --approved-by (the owner's approval)")
    ck_dir_name = mp.CHECKPOINT_DIR_OF[kind]
    dest = next_version(folder / ck_dir_name / checkpoint_id)
    (dest / "source_files").mkdir(parents=True)
    (dest / "previews").mkdir()
    files = []
    for p in collect(kind, folder):
        r = p.relative_to(folder).as_posix()
        h, size = sha256(p), p.stat().st_size
        if size <= SMALL_BYTES:
            t = dest / "source_files" / r
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, t)
            files.append({"path": r, "sha256": h, "size": size, "stored": "copy"})
        else:
            blob = mp.CHECKPOINT_STORE / h[:2] / h
            if not blob.exists():
                blob.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, blob)
            files.append({"path": r, "sha256": h, "size": size, "stored": "store"})
    for pv in previews:
        shutil.copy2(pv, dest / "previews" / Path(pv).name)
    deps = mp.read_json(folder / "dependencies.json") or {}
    asset_ids = deps.get("shared_assets") or deps.get("device_ids") or deps.get("depends_on") or []
    areg = {a["asset_id"]: a for a in mp.read_json(mp.REG / "asset_registry.json")["assets"]}
    dep_versions = {"assets": {a: {"version": areg.get(a, {}).get("version"), "status": areg.get(a, {}).get("status")} for a in asset_ids}}
    state = mp.read_json(folder / "state.json") or {}
    manifest = {"checkpoint_id": checkpoint_id, "version": dest.name, "target": mp.rel(folder), "target_id": tid,
                "target_kind": kind, "created": mp.now(), "approved": bool(approved), "approved_by": approved_by,
                "files": files, "file_count": len(files), "note": note}
    mp.write_json(dest / "checkpoint.json", manifest)
    mp.write_json(dest / "state.json", state)
    mp.write_json(dest / "dependency_versions.json", dep_versions)
    (dest / "notes.md").write_text(f"# {checkpoint_id} {dest.name}\n\nTarget: {tid}\n\n{note}\n", encoding="utf-8")
    if state:
        state["current_checkpoint"] = f"{checkpoint_id}/{dest.name}"
        state["updated"] = mp.now()
        mp.write_json(folder / "state.json", state)
    if approved:
        for p in dest.rglob("*"):
            if p.is_file():
                p.chmod(stat.S_IREAD)
    ps = mp.STATE / "project_state.json"
    st = mp.read_json(ps)
    st["last_checkpoint"] = f"{tid}:{checkpoint_id}/{dest.name}"
    mp.write_json(ps, st)
    mp.log_production(f"checkpoint {tid} {checkpoint_id}/{dest.name} files={len(files)} approved={bool(approved)}")
    return dest, manifest


def validate(dest):
    dest = Path(dest)
    errors = []
    m = mp.read_json(dest / "checkpoint.json")
    if m is None:
        return ["checkpoint.json missing"]
    errors += mp.validate(m, mp.read_json(mp.SCHEMAS / "checkpoint.schema.json"))
    for f in m["files"]:
        src = dest / "source_files" / f["path"] if f["stored"] == "copy" else mp.CHECKPOINT_STORE / f["sha256"][:2] / f["sha256"]
        if not src.is_file():
            errors.append(f"missing {f['path']} ({f['stored']})")
        elif sha256(src) != f["sha256"]:
            errors.append(f"hash mismatch {f['path']}")
    for name in ("state.json", "dependency_versions.json", "notes.md"):
        if not (dest / name).is_file():
            errors.append(f"{name} missing")
    return errors


def restore(dest, dry_run=False):
    dest = Path(dest)
    errs = validate(dest)
    if errs:
        raise ValueError("checkpoint invalid, not restoring: " + "; ".join(errs[:5]))
    m = mp.read_json(dest / "checkpoint.json")
    folder = mp.ROOT / m["target"]
    changed = []
    for f in m["files"]:
        target = folder / f["path"]
        if target.is_file() and sha256(target) == f["sha256"]:
            continue
        changed.append(f["path"])
    if dry_run or not changed:
        return None, changed
    safety, _ = create(m["target_id"], "AUTO_PRE_RESTORE", note=f"automatic snapshot before restoring {m['checkpoint_id']}/{m['version']}")
    for f in m["files"]:
        if f["path"] not in changed:
            continue
        src = dest / "source_files" / f["path"] if f["stored"] == "copy" else mp.CHECKPOINT_STORE / f["sha256"][:2] / f["sha256"]
        target = folder / f["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        target.chmod(stat.S_IREAD | stat.S_IWRITE)
    mp.log_production(f"restore {m['target_id']} from {m['checkpoint_id']}/{m['version']} files={len(changed)} safety={mp.rel(safety)}")
    return safety, changed


def compare(a, b):
    ma, mb = mp.read_json(Path(a) / "checkpoint.json"), mp.read_json(Path(b) / "checkpoint.json")
    fa, fb = {f["path"]: f["sha256"] for f in ma["files"]}, {f["path"]: f["sha256"] for f in mb["files"]}
    return {"added": sorted(fb.keys() - fa.keys()), "removed": sorted(fa.keys() - fb.keys()),
            "changed": sorted(k for k in fa.keys() & fb.keys() if fa[k] != fb[k]),
            "unchanged": len([k for k in fa.keys() & fb.keys() if fa[k] == fb[k]])}
