"""Phase 00: the pictures of a ride through the wires (wire_ride.py) as webp for the site, numbered from 0.
Usage: python wire_ride_pack.py IN_DIR OUT_DIR [QUALITY]"""
import sys
from pathlib import Path

from PIL import Image

source, target = Path(sys.argv[1]), Path(sys.argv[2])
quality = int(sys.argv[3]) if len(sys.argv) > 3 else 80
target.mkdir(parents=True, exist_ok=True)
files = sorted(source.glob("f_*.png"))
for i, f in enumerate(files):
    Image.open(f).convert("RGB").save(target / f"f_{i:05d}.webp", quality=quality, method=5)
print(len(files), "pictures,", round(sum(f.stat().st_size for f in target.glob("f_*.webp")) / 1e6, 1), "MB")
