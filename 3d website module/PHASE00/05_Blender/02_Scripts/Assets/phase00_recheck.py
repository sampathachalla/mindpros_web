"""Re-run a single corrected check on a saved master without modifying it (read-only; never saves).

blender -b <master.blend> --python phase00_recheck.py -- --check codex_rays --report <json to update>
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_devices as dev  # noqa: E402


def codex_rays():
    scene = bpy.context.scene
    codex = bpy.data.objects["AST_003_Codex_Micro"]
    cm = dev.meshes(codex)
    pts = [codex.matrix_world @ Vector((x, y, 0.030)) for x, y in ((0, 0), (-0.03, -0.03), (0.03, -0.03))]
    v = dev.visible_from_camera(scene, scene.camera, {o.name for o in cm}, pts)
    return "CAM_MASTER: Codex top unobstructed (3 rays)", all(x is True for x in v), v


def landmarks_11():
    """00.11 landmark comparison; the first run gathered only meshes, so the curve-built sign letters were missed."""
    import phase00_lighting as lit
    scene = bpy.context.scene
    rows, proj = lit.landmarks(scene)
    tag = Path(bpy.data.filepath).stem.split("_")[-1]
    p = lit.SCALE / f"P00-11_camera_match_{tag}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["superseded_landmarks"] = d.get("brief_landmarks")
    d["brief_landmarks"], d["projected_bounds_pct"] = rows, proj
    d["basis"] = "bounding boxes of the built, render-visible meshes, curves and text (screen content not compared)"
    p.write_text(json.dumps(d, indent=1), encoding="utf-8")
    return ("built silhouettes match the brief landmarks (<= 3 % of the frame)", all(r.get("status") == "PASS" for r in rows),
            {r["landmark"]: r.get("max_err_pct") for r in rows})


CHECKS = {"codex_rays": codex_rays, "landmarks_11": landmarks_11}
REASONS = {"codex_rays": "ray stopped 10 mm past the target; extended to 100 mm",
           "landmarks_11": "first run measured meshes only; the sign letters are curves (now included)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", required=True, choices=sorted(CHECKS))
    ap.add_argument("--report", required=True)
    a = ap.parse_args(pp.script_args())
    name, ok, val = CHECKS[a.check]()
    rp = Path(a.report)
    rep = json.loads(rp.read_text(encoding="utf-8"))
    for c in rep["checks"]:
        if c["check"] == name:
            c["superseded_result"] = {"pass": c["pass"], "value": c["value"], "reason": REASONS[a.check]}
            c["pass"], c["value"] = bool(ok), val
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    rep.setdefault("rechecks", []).append({"check": name, "pass": bool(ok), "value": val, "blend": bpy.data.filepath})
    rp.write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print("RECHECK", "PASS" if ok else "FAIL", name, val, "| ALL", rep["all_pass"])


if __name__ == "__main__":
    main()
