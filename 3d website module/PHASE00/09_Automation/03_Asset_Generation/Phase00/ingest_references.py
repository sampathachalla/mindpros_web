"""Phase 00.01: copy the supplied reference images into the project under their brief aliases,
record path, pixel size, SHA-256 and intended asset IDs, and register them in references.json.
Idempotent: an alias whose content hash already matches is left alone; a different hash is refused.

usage: python ingest_references.py <source_dir> [--map 1.webp=00_master.webp ...]
"""
import argparse, hashlib, json, shutil, sys
from datetime import datetime
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "02_Visual_References" / "02_Workstation" / "Phase00_References"
INDEX = ROOT / "02_Visual_References" / "07_Reference_Index" / "references.json"

# source file (as attached in the owner message, matched by image content) -> brief alias, Phase00 IDs, registry IDs
DEFAULT_MAP = {
    "1.webp":  ("00_master.webp",    ["ALL"],              ["MASTER_WORKSTATION"], "framing, environment, spacing, colour balance, relative placement"),
    "2.png":   ("01_pc.png",         ["AST-002", "AST-001"], ["CAB-001", "HW-001"], "black HYTE Y70 build, blue fans, GPU, corner screen, CPU cooler"),
    "3.webp":  ("02_codex.webp",     ["AST-003"],          ["DEV-001"], "Codex Micro deck: dial, joystick, keys, translucent mint rim"),
    "4.webp":  ("03_spark.webp",     ["AST-004"],          ["DEV-002"], "champagne-gold DGX Spark, perforated front, end recesses"),
    "5.webp":  ("04_displays.webp",  ["AST-005", "AST-007", "AST-011", "AST-008"], ["DSP-001", "DSP-002", "DSP-003"], "panel angles, shared dual arm, webcam placement"),
    "6.webp":  ("05_keyboard.webp",  ["AST-006"],          ["PER-001"], "Keychron Q6 Max layout, knob, colour pattern"),
    "7.webp":  ("06_webcam.webp",    ["AST-008"],          ["(new) webcam"], "Dell WB7022 cylindrical body, lens, hinged clip"),
    "8.webp":  ("07_router.webp",    ["AST-009"],          ["(new) router"], "white upright wedge router, ring markings, base, rear kickstand"),
    "9.png":   ("08_mouse.png",      ["AST-010"],          ["PER-002"], "MX Master graphite, top view (transparent background)"),
    "10.webp": ("08_mouse_alt.webp", ["AST-010"],          ["PER-002"], "MX Master graphite, top view (white background), same object"),
    "11.webp": ("09_logo.webp",      ["AST-014"],          ["(new) wall sign"], "MindPROS wordmark, tie symbol, white/blue split, tagline"),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source_dir")
    a = ap.parse_args()
    src = Path(a.source_dir)
    DEST.mkdir(parents=True, exist_ok=True)
    records, problems = [], []
    for name, (alias, phase_ids, reg_ids, controls) in DEFAULT_MAP.items():
        s = src / name
        d = DEST / alias
        if not s.is_file():
            problems.append(f"missing source {s}")
            continue
        h = sha256(s)
        if d.exists():
            if sha256(d) != h:
                problems.append(f"refused: {d.name} exists with different content")
                continue
        else:
            shutil.copy2(s, d)
        with Image.open(d) as im:
            w, hgt, mode, fmt = im.width, im.height, im.mode, im.format
        records.append({
            "reference_id": "REF-MW-P00-" + alias.split("_")[0],
            "alias": alias, "path": d.relative_to(ROOT).as_posix(),
            "source_name": name, "width": w, "height": hgt, "mode": mode, "format": fmt,
            "sha256": h, "phase00_asset_ids": phase_ids, "registry_asset_ids": reg_ids,
            "controls": controls, "kind": "visual guide (not a technical drawing)",
            "registered": datetime.now().isoformat(timespec="seconds"),
        })
    manifest = DEST / "reference_manifest.json"
    manifest.write_text(json.dumps({"references": records, "problems": problems}, indent=1), encoding="utf-8")

    idx = json.loads(INDEX.read_text(encoding="utf-8"))
    known = {r.get("reference_id") for r in idx.get("references", [])}
    for r in records:
        if r["reference_id"] not in known:
            idx.setdefault("references", []).append({k: r[k] for k in ("reference_id", "path", "sha256", "width", "height", "registry_asset_ids", "controls")})
    INDEX.write_text(json.dumps(idx, indent=1), encoding="utf-8")

    for r in records:
        print(f"{r['alias']:<20} {r['width']}x{r['height']:<5} {r['mode']:<5} {r['sha256'][:12]}")
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
