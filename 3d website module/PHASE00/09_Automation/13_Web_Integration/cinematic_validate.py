"""Validate the component-level web structure and every delivery manifest.

usage: python cinematic_validate.py [--quiet]
Read-only except for the report:
  12_Website/09_Integration_Tests/cinematic_validation_latest.json
Exit 1 on any failure.

Checks, per component (42), transition (15) and Phase 00:
  - production export folder, React folder (12 component files) and public folder all exist
  - manifest.json parses, scene_id matches, status is PENDING or ACTIVE
  - an ACTIVE manifest's media files all exist (every frame of a sequence)
  - anchors.json parses and anchors are normalised (0..1)
  - no half-published .staging_* folders are left behind
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "app" / "public" / "cinematic"
MAP = ROOT / "12_Website" / "01_Manifests" / "react_structure_map.json"
REPORT = ROOT / "12_Website" / "09_Integration_Tests" / "cinematic_validation_latest.json"
COMPONENT_FILES = ["index.jsx", "Scene.jsx", "Content.jsx", "Overlay.jsx", "Interactions.jsx", "scene.config.js",
                   "animation.gsap.js", "scroll.config.js", "transitions.js", "content.js", "styles.module.css",
                   "Scene.test.jsx"]


def media_files(entry):
    if not entry:
        return []
    files = [entry.get("src"), entry.get("poster")]
    files += [s["src"] for s in entry.get("srcset", [])] + [s["src"] for s in entry.get("sources", [])]
    if entry.get("type") == "frames":
        start = entry.get("start", 1)
        for i in range(start, start + entry.get("count", 0)):
            files.append(entry["pattern"].replace("{index:04}", f"{i:04d}"))
    return [f for f in files if f]


def check_public(scene_id, pub, errors):
    mp = pub / "manifest.json"
    if not mp.is_file():
        errors.append(f"{scene_id}: {mp.relative_to(ROOT).as_posix()} missing")
        return None
    try:
        m = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errors.append(f"{scene_id}: manifest does not parse: {e}")
        return None
    if m.get("scene_id") != scene_id:
        errors.append(f"{scene_id}: manifest scene_id is {m.get('scene_id')}")
    if m.get("status") not in ("PENDING", "ACTIVE"):
        errors.append(f"{scene_id}: status {m.get('status')}")
    if m.get("owner_approved") is True:
        errors.append(f"{scene_id}: owner_approved set by a tool; approval is recorded in the registries only")
    if m.get("status") == "ACTIVE":
        if not (m.get("desktop") or m.get("mobile")):
            errors.append(f"{scene_id}: ACTIVE without media")
        for key in ("desktop", "mobile"):
            for f in media_files(m.get(key)):
                if not (pub / f).is_file():
                    errors.append(f"{scene_id}: {key} file missing {f}")
        if m.get("asset_version") and not (pub / m["asset_version"]).is_dir():
            errors.append(f"{scene_id}: version folder {m['asset_version']} missing")
    ap = pub / (m.get("anchors") or "anchors.json")
    if ap.is_file():
        try:
            anchors = json.loads(ap.read_text(encoding="utf-8")).get("anchors", [])
            bad = [a.get("id") for a in anchors if not (0 <= a.get("x", -1) <= 1 and 0 <= a.get("y", -1) <= 1)]
            if bad:
                errors.append(f"{scene_id}: anchors outside 0..1: {bad[:5]}")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{scene_id}: anchors.json does not parse: {e}")
    for s in pub.glob(".staging_*"):
        errors.append(f"{scene_id}: leftover {s.name}")
    return m


def main():
    quiet = "--quiet" in sys.argv
    if not MAP.is_file():
        sys.exit("react_structure_map.json missing: run generate_react_structure.py")
    smap = json.loads(MAP.read_text(encoding="utf-8"))
    errors, active, pending = [], [], []
    for c in smap["components"]:
        cid = c["component_id"]
        for rel_dir, label in ((c["production"] + "/11_Exports/Web", "export"), (c["react"], "react"), (c["public"], "public")):
            if not (ROOT / rel_dir).is_dir():
                errors.append(f"{cid}: {label} folder missing {rel_dir}")
        missing = [f for f in COMPONENT_FILES if not (ROOT / c["react"] / f).is_file()]
        if missing:
            errors.append(f"{cid}: React files missing {missing}")
        m = check_public(cid, ROOT / c["public"], errors)
        (active if m and m.get("status") == "ACTIVE" else pending).append(cid)
    for t in smap["pathways"] + smap["sequential"]:
        if not (ROOT / t["export"]).is_dir():
            errors.append(f"{t['id']}: export folder missing {t['export']}")
        m = check_public(t["id"], PUB / t["publicDir"], errors)
        (active if m and m.get("status") == "ACTIVE" else pending).append(t["id"])
    m = check_public("PHASE00", PUB / "phase00", errors)
    (active if m and m.get("status") == "ACTIVE" else pending).append("PHASE00")

    exp = ROOT / "app" / "src" / "experiences"
    groups = sorted(p.name for p in exp.glob("LCG0*") if p.is_dir())
    if len(groups) != 9:
        errors.append(f"expected 9 LCG experience folders, found {len(groups)}")
    for g in groups:
        for f in ("index.jsx", "group.config.js", "group.timeline.js", "components", "transitions"):
            if not (exp / g / f).exists():
                errors.append(f"{g}: {f} missing")

    report = {"ok": not errors, "components": len(smap["components"]),
              "transitions": len(smap["pathways"]) + len(smap["sequential"]),
              "active": active, "pending_count": len(pending), "errors": errors}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"{'PASS' if not errors else 'FAIL'}: {report['components']} components, {report['transitions']} transitions, "
          f"active {active or 'none'}, pending {len(pending)}, errors {len(errors)}")
    if errors and not quiet:
        for e in errors[:40]:
            print("  -", e)
    sys.exit(0 if not errors else 1)


if __name__ == "__main__":
    main()
