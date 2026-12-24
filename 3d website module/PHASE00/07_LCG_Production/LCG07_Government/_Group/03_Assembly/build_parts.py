"""LCG07 · builds the left monitor's parts (MON-02 to MON-06) with Sculta, all at once.

usage: python build_parts.py [v001]
Each .sculta file gives a .glb of the same name in the neighbouring Exports folder and a
.log beside it. An export that is newer than its source is kept, never rebuilt.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCULTA = Path(r"F:\3d-stack\sculta\target\release\sculta.exe")
LCG07 = Path(__file__).resolve().parents[2]


def build(source):
    out = source.parent.parent / "Exports" / f"{source.stem}.glb"
    if out.exists() and out.stat().st_mtime > source.stat().st_mtime:
        return source.stem, 0, "up to date"
    out.parent.mkdir(exist_ok=True)
    run = subprocess.run([SCULTA, "eval", "--scene", "--unit", "mm", "--smooth", "32", "-o", out, source],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=100)
    text = run.stdout + run.stderr
    out.with_suffix(".log").write_text(text, encoding="utf-8")
    return source.stem, run.returncode, text


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "v001"
    sources = sorted(LCG07.glob(f"**/Sculta/Scripts/MON-*_{version}.sculta"))
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(build, sources))
    for name, code, text in results:
        print(f"=== {name} exit {code}\n{text.strip()[-3500:]}")
    sys.exit(any(code for _, code, _ in results) or not sources)
