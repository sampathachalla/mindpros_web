"""Save a versioned copy of the open .blend (never overwrites; the working file stays open and unchanged).

usage: blender -b FILE.blend --python save_checkpoint.py -- --dir CHECKPOINT_DIR --name LCG03_P03-C02_S01 --label CP04 [--note TEXT]
Writes <dir>/<name>_<label>_vNNN.blend (+ .json sidecar with source path, frame range and camera).
For full checkpoints (sources, state, dependencies) use 09_Automation/06_Checkpoint_Manager/create_checkpoint.py;
it stores large .blend files once in the content-addressed checkpoint store.
"""
import argparse
import json
import re
import sys
import datetime as dt
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--note", default="")
    a = ap.parse_args(pp.script_args())
    if not re.match(r"^[A-Za-z0-9_\-]+$", a.name + a.label):
        sys.exit("name/label: letters, digits, '_' and '-' only (no spaces)")
    d = Path(a.dir).resolve()
    d.mkdir(parents=True, exist_ok=True)
    n = 1
    while (d / f"{a.name}_{a.label}_v{n:03d}.blend").exists():
        n += 1
    out = d / f"{a.name}_{a.label}_v{n:03d}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out), copy=True, relative_remap=True)
    sc = bpy.context.scene
    side = {"checkpoint": out.name, "source": bpy.data.filepath or None, "label": a.label, "version": f"v{n:03d}",
            "created": dt.datetime.now().isoformat(timespec="seconds"), "frames": [sc.frame_start, sc.frame_end],
            "camera": sc.camera.name if sc.camera else None, "note": a.note}
    out.with_suffix(".json").write_text(json.dumps(side, indent=1), encoding="utf-8")
    print(f"MP_CHECKPOINT {out}")


main()
