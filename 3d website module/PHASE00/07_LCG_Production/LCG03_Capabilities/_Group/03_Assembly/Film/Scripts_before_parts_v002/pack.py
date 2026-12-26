"""Turns finished pictures into WebP for the site. Only new or changed ones.
python pack.py [first last]   -> app/public/cinematic/LCG03/_group/film_v002/f_00000.webp"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

SRC = Path(__file__).resolve().parents[1] / "Frames24"
DST = Path(r"F:\3Dassetgenerator\mindpros_web_lcg0304\app\public\cinematic\LCG03\_group\film_v002")
DST.mkdir(parents=True, exist_ok=True)
a, b = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else (0, 10 ** 6)


def one(p):
    out = DST / f"{p.stem}.webp"
    if out.exists() and out.stat().st_mtime >= p.stat().st_mtime:
        return 0
    Image.open(p).convert("RGB").save(out, quality=80, method=5)
    return 1


files = [p for p in SRC.glob("f_*.png") if a <= int(p.stem[2:]) < b]
with ThreadPoolExecutor(4) as pool:
    n = sum(pool.map(one, files))
have = {int(p.stem[2:]) for p in DST.glob("*.webp")}
gaps = [i for i in range(312 * 24) if i not in have]
print(f"{n} packed, {len(have)} there, {len(gaps)} missing{' from ' + str(gaps[0]) if gaps else ''}, {sum(p.stat().st_size for p in DST.glob('*.webp')) / 1e6:.1f} MB")
