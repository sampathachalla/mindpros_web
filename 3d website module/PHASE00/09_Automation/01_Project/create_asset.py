"""Register a new shared asset and create its folder from the asset template (never overwrites).

usage: python create_asset.py <ASSET_ID> <Name_With_Underscores> --category-dir 03_Internal_Hardware [--parent HW-002]
       python create_asset.py <ASSET_ID> --repair      # recreate missing folders/stubs for a registered asset
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("asset_id")
    ap.add_argument("name", nargs="?")
    ap.add_argument("--category-dir")
    ap.add_argument("--parent")
    ap.add_argument("--repair", action="store_true")
    a = ap.parse_args()
    if not re.match(r"^(ENV|CAB|HW|DEV|DSP|PER|CON|FX|COM)-\d{3}$", a.asset_id):
        sys.exit("asset id must look like HW-017 (prefixes ENV CAB HW DEV DSP PER CON FX COM)")
    reg_path = mp.REG / "asset_registry.json"
    reg = mp.read_json(reg_path)
    existing = next((x for x in reg["assets"] if x["asset_id"] == a.asset_id), None)
    w = mp.Writer()
    if a.repair:
        if not existing:
            sys.exit(f"{a.asset_id} is not registered")
        w.tree(mp.ROOT / existing["path"], mp.ASSET_DIRS, mp.asset_files(existing))
        print(f"repaired {existing['path']}: +{w.dirs} dirs, +{w.files} files")
        return
    if existing:
        sys.exit(f"{a.asset_id} already registered at {existing['path']}")
    if not (a.name and a.category_dir) or not re.match(r"^[A-Za-z0-9_]+$", a.name):
        sys.exit("give Name_With_Underscores and --category-dir")
    cat_dir = mp.ASSET_LIB / a.category_dir
    if not cat_dir.is_dir():
        sys.exit(f"unknown category dir {a.category_dir}")
    entry = {"asset_id": a.asset_id, "name": a.name.replace("_", " "), "category": a.category_dir[3:].replace("_", " "),
             "status": "PLANNED", "version": None, "dimensions": None, "source_references": [], "geometry_source": None,
             "blender_file": None, "materials": [], "dependencies": [], "connection_points": [], "approved": False,
             "confirmation": "PENDING_WORKSTATION_DESIGN", "assigned_lcgs": [], "proposed_parent": a.parent,
             "path": f"03_Asset_Library/{a.category_dir}/{a.asset_id}_{a.name}"}
    w.tree(mp.ROOT / entry["path"], mp.ASSET_DIRS, mp.asset_files(entry))
    reg["assets"].append(entry)
    mp.write_json(reg_path, reg)
    deps = mp.read_json(mp.DEPS / "asset_dependencies.json")
    deps["assets"][a.asset_id] = {"depends_on": [], "proposed_parent": a.parent}
    mp.write_json(mp.DEPS / "asset_dependencies.json", deps)
    mp.log_production(f"create_asset {a.asset_id} {a.name}")
    print(f"created {entry['path']} (+{w.dirs} dirs, +{w.files} files)")


if __name__ == "__main__":
    main()
