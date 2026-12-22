"""Goal Planner behaviour check (TEST 05 + TEST 07): ordering, reuse, selective rebuild,
failure/rollback and reconnect. Writes a JSON report; prints a short summary.

usage: python gp_selftest.py [REPORT.json]
"""
import json
import sys
import time
from pathlib import Path

from gp_client import Planner

DEVICE = Path(r"F:\3d-stack\_integration-test\assets\test_device.sculta").read_text(encoding="utf-8")


def products(az=32, btn_r=5):
    code = DEVICE.replace("cyl(5, 1.5", f"cyl({btn_r}, 1.5")
    return {
        "device": {"engine": "sculta", "output": "device.glb",
                   "calls": [{"tool": "eval", "args": {"code": code, "scene": True, "out": ["device.glb"]}}]},
        "preview": {"engine": "jolteon", "output": "preview.png", "png_size": [480, 270],
                    "code": ("import(\"${device}\")\ncamera(fov=36) | frame(fill=0.6,az=%d,el=25)\n"
                             "env(\"studio_3point\")\nrender(engine=\"fast\",res=(480,270),tone=\"agx\")") % az},
    }


def step(gp, log, name, req):
    t = time.perf_counter()
    ok, body = gp.achieve(req)
    ms = round((time.perf_counter() - t) * 1000)
    rec = {"step": name, "ok": ok, "ms": ms}
    if isinstance(body, dict):
        rec.update({k: body.get(k) for k in ("revision", "ran", "plan", "order") if k in body})
        rec["receipts"] = {k: {kk: v.get(kk) for kk in ("sha256", "path", "png") if kk in v}
                           for k, v in (body.get("products") or {}).items() if isinstance(v, dict)}
    else:
        rec["text"] = str(body)[:400]
    log.append(rec)
    print(f"{name:<22} ok={ok} {ms}ms ran={rec.get('ran')}")
    return ok, body


def main():
    report = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"F:\mindpros\production\logs\gp_selftest.json")
    log = []
    with Planner() as gp:
        step(gp, log, "plan_only", {"goals": ["preview"], "products": products(), "plan_only": True})
        step(gp, log, "build", {"goals": ["device", "preview"], "products": products()})
        step(gp, log, "repeat_unchanged", {"goals": ["device", "preview"], "products": products()})
        step(gp, log, "camera_only", {"goals": ["device", "preview"], "products": products(az=140)})
        step(gp, log, "component_only", {"goals": ["device", "preview"], "products": products(az=140, btn_r=6)})
        bad = products(az=140, btn_r=6)
        bad["device"]["calls"][0]["args"]["code"] += "\nbroken = box(1,2"
        step(gp, log, "failure", {"goals": ["device", "preview"], "products": bad})
        step(gp, log, "after_failure", {"goals": ["device", "preview"], "products": products(az=140, btn_r=6)})
        step(gp, log, "receipt_changed", {"goals": ["device", "preview"], "products": products(az=200, btn_r=6),
                                          "receipt": "changed"})
        step(gp, log, "preview_only_goal", {"goals": ["device"], "products": products(az=10, btn_r=6)})
    with Planner() as gp2:  # TEST 07: new connection = new session
        step(gp2, log, "reconnect_same_defs", {"goals": ["device", "preview"], "products": products(az=200, btn_r=6)})
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(log, indent=1), encoding="utf-8")
    print(f"report: {report}")


if __name__ == "__main__":
    main()
