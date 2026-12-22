"""MindPros asset CLI: versioned, cache-aware asset builds on the verified engines.

  python asset.py new ID --name "Name" [--lcg SH] [--deps ID,ID]   create assets/ID/{def.json,ID.sculta}
  python asset.py build ID          Sculta -> versions/vNNN/model.glb + L1 quad preview (skips if unchanged)
  python asset.py condition ID      Hullyeah pipe from def.json -> versions/vNNN/conditioned.glb
  python asset.py preview ID L      L2 realtime / L3 fast (Jolteon CPU) or L4 (Blender Cycles OptiX) PNG
  python asset.py approve ID STAGE  record approval (geometry|material|scene|camera|animation|final)
  python asset.py status [ID]       compact table / one asset
  python asset.py checkpoint LABEL [--file X.blend]   zip definitions+registry (+ copy a .blend)
Every build writes a new version directory; earlier versions are never overwritten.
Detailed engine output goes to logs/; stdout stays one line per action.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(os.environ.get("MINDPROS_PRODUCTION", Path(__file__).resolve().parents[1]))  # F:\mindpros\production
ASSETS, LOGS, CKPT = ROOT / "assets", ROOT / "logs", ROOT / "checkpoints"
REGISTRY = ASSETS / "registry.json"
STACK = Path(r"F:\3d-stack")
BIN = {e: STACK / e / "target" / "release" / f"{e}.exe" for e in ("sculta", "hullyeah", "jolteon", "bonedry")}
BLENDER = Path.home() / r"AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe"
STAGES = ("geometry", "material", "scene", "camera", "animation", "final")
DEFAULT_CONDITION = "weld(eps=1e-5, preserve_parts=true) | fix_normals() | audit() | uv_pack(angle=45, margin=0.01) | assert watertight"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def load_def(aid):
    p = ASSETS / aid / "def.json"
    if not p.is_file():
        sys.exit(f"unknown asset {aid}")
    return json.loads(p.read_text(encoding="utf-8"))


def save_def(d):
    (ASSETS / d["id"] / "def.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
    reg = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.is_file() else {}
    reg[d["id"]] = {k: d.get(k) for k in ("name", "lcg", "current_version", "status", "depends_on", "dimensions_m")}
    REGISTRY.write_text(json.dumps(dict(sorted(reg.items())), indent=1), encoding="utf-8")


def run(cmd, log_name):
    LOGS.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    (LOGS / f"{log_name}.log").write_text(f"$ {' '.join(map(str, cmd))}\n{r.stdout}\n{r.stderr}", encoding="utf-8")
    if r.returncode:
        tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
        sys.exit(f"FAILED ({r.returncode}) {log_name}: " + " | ".join(tail) + f"  [log: {LOGS / (log_name + '.log')}]")
    return r.stdout


def vdir(d, v=None):
    return ASSETS / d["id"] / "versions" / f"v{(v or d['current_version']):03d}"


def cmd_new(a):
    folder = ASSETS / a.id
    if folder.exists():
        sys.exit(f"{a.id} exists")
    folder.mkdir(parents=True)
    src = folder / f"{a.id}.sculta"
    src.write_text(f"# {a.id} — {a.name}\nunits(\"mm\")\npart = box(10, 10, 10)\n", encoding="utf-8")
    save_def({"id": a.id, "name": a.name, "lcg": a.lcg, "engine": "sculta", "source": src.name,
              "depends_on": [x for x in a.deps.split(",") if x], "condition": DEFAULT_CONDITION,
              "materials": [], "dimensions_m": None, "current_version": 0, "versions": [],
              "status": {s: None for s in STAGES}, "created": now()})
    print(f"created {folder}")


def cmd_build(a):
    d = load_def(a.id)
    src = ASSETS / d["id"] / d["source"]
    h = sha(src)
    if d["versions"] and d["versions"][-1]["source_sha256"] == h and not a.force:
        print(f"{d['id']} unchanged (v{d['current_version']:03d}) — reused")
        return
    v = d["current_version"] + 1
    out = vdir(d, v)
    out.mkdir(parents=True)
    shutil.copy2(src, out / d["source"])
    report = run([BIN["sculta"], "eval", "--strict", "--critique", "--scene", "--out", out / "model.glb",
                  "--render", out / "preview_L1_quad.png", src], f"{d['id']}_v{v:03d}_build")
    first = next((l for l in report.splitlines() if l.startswith("OK")), "")
    d["versions"].append({"v": v, "built": now(), "source_sha256": h, "model_sha256": sha(out / "model.glb"),
                          "summary": first})
    d["current_version"] = v
    d["status"]["geometry"] = None  # a new version needs fresh approval
    save_def(d)
    print(f"{d['id']} v{v:03d} {first} -> {out}")


def cmd_condition(a):
    d = load_def(a.id)
    out = vdir(d)
    rep = run([BIN["hullyeah"], "eval", "--in", out / "model.glb", "-e", d["condition"],
               "--glb", out / "conditioned.glb"], f"{d['id']}_v{d['current_version']:03d}_condition")
    print(f"{d['id']} v{d['current_version']:03d} conditioned: " + " ".join(l for l in rep.splitlines()[:2]))


def cmd_preview(a):
    d = load_def(a.id)
    out = vdir(d)
    glb = out / ("conditioned.glb" if (out / "conditioned.glb").is_file() else "model.glb")
    tag = f"{d['id']}_v{d['current_version']:03d}_L{a.level}"
    if a.level in (2, 3):
        mode, res = ("realtime", "960x540") if a.level == 2 else ("fast", "1280x720")
        png = out / f"preview_L{a.level}_{mode}.png"
        run([BIN["jolteon"], "render", glb, "--mode", mode, "--backend", "cpu", "--res", res,
             "--env", "studio_3point", "--no-strict", "--out", png], tag)
    elif a.level == 4:
        run([BLENDER, "-b", "--factory-startup", "--python", Path(__file__).with_name("blender_preview.py"), "--",
             "--glb", glb, "--out", out, "--engine", "cycles", "--res", "1280x720", "--samples", "32",
             "--orbit-seconds", "0", "--tag", "preview_L4_cycles"], tag)
        png = out / "preview_L4_cycles_f0001.png"
    else:
        sys.exit("levels: 2, 3, 4 (L1 is made by build; L5/L6 run in the Blender master scene)")
    print(f"{tag} -> {png}")


def cmd_approve(a):
    d = load_def(a.id)
    if a.stage not in STAGES:
        sys.exit(f"stage must be one of {STAGES}")
    d["status"][a.stage] = {"version": d["current_version"], "at": now()}
    if d["versions"]:  # history survives later builds, which reset the current status
        d["versions"][-1].setdefault("approved", {})[a.stage] = now()
    save_def(d)
    print(f"{d['id']} {a.stage} approved at v{d['current_version']:03d}")


def cmd_status(a):
    reg = json.loads(REGISTRY.read_text(encoding="utf-8")) if REGISTRY.is_file() else {}
    if a.id:
        print(json.dumps(load_def(a.id), indent=1))
        return
    for k, v in reg.items():
        approved = ",".join(s for s, x in (v.get("status") or {}).items() if x) or "-"
        print(f"{k:<20} v{v['current_version']:03d} {v['name'][:32]:<32} approved:{approved}")
    if not reg:
        print("no assets registered")


def cmd_checkpoint(a):
    CKPT.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    z = CKPT / f"{stamp}_{a.label}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in ASSETS.rglob("*"):
            if p.is_file() and (p.suffix in (".json", ".sculta", ".hull", ".bd", ".jolt") or "versions" not in p.parts):
                zf.write(p, p.relative_to(ROOT))
    print(f"checkpoint {z}")
    if a.file:
        f = Path(a.file)
        dst = CKPT / f"{stamp}_{a.label}_{f.name}"
        shutil.copy2(f, dst)
        print(f"blend copy {dst}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("new"); p.add_argument("id"); p.add_argument("--name", required=True)
    p.add_argument("--lcg", default="SH"); p.add_argument("--deps", default="")
    p = sp.add_parser("build"); p.add_argument("id"); p.add_argument("--force", action="store_true")
    p = sp.add_parser("condition"); p.add_argument("id")
    p = sp.add_parser("preview"); p.add_argument("id"); p.add_argument("level", type=int)
    p = sp.add_parser("approve"); p.add_argument("id"); p.add_argument("stage")
    p = sp.add_parser("status"); p.add_argument("id", nargs="?")
    p = sp.add_parser("checkpoint"); p.add_argument("label"); p.add_argument("--file")
    a = ap.parse_args()
    {"new": cmd_new, "build": cmd_build, "condition": cmd_condition, "preview": cmd_preview,
     "approve": cmd_approve, "status": cmd_status, "checkpoint": cmd_checkpoint}[a.cmd](a)


if __name__ == "__main__":
    main()
