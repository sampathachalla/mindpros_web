"""Film pictures (PNG) to WebP for the site. Used by LCG05 and LCG07; only new or changed pictures are written.
python pack_film.py SRC DST TOTAL"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

src, dst, total = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
dst.mkdir(parents=True, exist_ok=True)


def one(i):
    p, out = src / f"f_{i:05}.png", dst / f"f_{i:05}.webp"
    if p.exists() and not (out.exists() and out.stat().st_mtime >= p.stat().st_mtime):
        Image.open(p).convert("RGB").save(out, quality=82, method=5)


with ThreadPoolExecutor(3) as pool:
    list(pool.map(one, range(total)))
have = {int(p.stem[2:]) for p in dst.glob("f_*.webp")}
miss = [i for i in range(total) if i not in have]
print(len(have), "of", total, "there;", len(miss), "missing", miss[:12], round(sum(p.stat().st_size for p in dst.glob("*.webp")) / 1e6, 1), "MB")
