"""The 54 pictures of the way in (enter06.py) for the site: the last ones melt from the board of the desk router into the first room of the film, inside the ring.
world06.py -- enter Draft/enter_v001_parts 0..53, world06.py -- through Draft/enter_v001_parts 50,51,52,53, then: python pack_enter06.py; then pack08.py copies them."""
from pathlib import Path

from PIL import Image

FILM = Path(__file__).resolve().parents[1]
SRC, OUT = FILM / "Draft/enter_v001_parts", FILM / "Draft/enter_v001"
MELT = {50: .18, 51: .42, 52: .68, 53: .88}
OUT.mkdir(exist_ok=True)
for i in range(54):
    im = Image.open(SRC / f"r_{i:04d}.png").convert("RGB")
    if i in MELT:
        im = Image.blend(im, Image.open(SRC / f"w_{i:04d}.png").convert("RGB"), MELT[i])
    im.save(OUT / f"f_{i:05d}.webp", quality=82, method=6)
print("54 pictures", round(sum(p.stat().st_size for p in OUT.glob("*.webp")) / 1e6, 1), "MB")
