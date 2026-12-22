"""Create a configured Blender production file (settings + collection hierarchy). Never overwrites.

usage: blender -b --factory-startup --python initialize_project.py -- --out PATH.blend [--collections master_collections] [--no-gpu]
       blender -b --factory-startup --python initialize_project.py -- --check     (configure in memory, report, save nothing)
Used later to create files such as 06_Master_Workstation/Workstation_Master.blend when assembly is authorised.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import collection_manager, configure_blender, project_paths as pp  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--collections", default="master_collections")
    ap.add_argument("--no-gpu", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(pp.script_args())
    if not a.check and not a.out:
        sys.exit("give --out PATH.blend or --check")
    out = Path(a.out).resolve() if a.out else None
    if out and out.exists():
        sys.exit(f"REFUSED: {out} exists (initialize_project never overwrites; use a new version number)")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    settings = configure_blender.apply(scene, gpu=not a.no_gpu)
    root, created = collection_manager.ensure_hierarchy(a.collections, scene)
    report = {"settings": settings, "collections_created": len(created), "tree": collection_manager.tree_lines(root)}
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
        report["saved"] = str(out)
    print("MP_INIT " + json.dumps({k: v for k, v in report.items() if k != "tree"}))
    print("\n".join(report["tree"]))


main()
