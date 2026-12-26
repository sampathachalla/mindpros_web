"""Turns the draft pictures (every second film picture) into WebP for the site.
python pack08.py   -> app/public/cinematic/LCG08/_group/draft_v002/f_00000.webp"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

SRC = Path(__file__).resolve().parents[1] / "Draft" / "v002"
DST = Path(r"F:\3Dassetgenerator\mindpros_web_lcg08\app\public\cinematic\LCG08\_group\draft_v002")
DST.mkdir(parents=True, exist_ok=True)


def one(p):
    out = DST / f"f_{int(p.stem[2:]) // 2:05}.webp"
    if not (out.exists() and out.stat().st_mtime >= p.stat().st_mtime):
        Image.open(p).convert("RGB").save(out, quality=80, method=5)


with ThreadPoolExecutor(4) as pool:
    list(pool.map(one, SRC.glob("f_*.png")))
have = {int(p.stem[2:]) for p in DST.glob("*.webp")}
print(len(have), "there, missing", [i for i in range(285) if i not in have], round(sum(p.stat().st_size for p in DST.glob("*.webp")) / 1e6, 1), "MB")
