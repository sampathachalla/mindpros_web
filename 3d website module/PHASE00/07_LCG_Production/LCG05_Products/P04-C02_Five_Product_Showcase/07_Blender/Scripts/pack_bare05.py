"""Web pictures of the bare LCG05 films: RGBA PNG -> WebP with transparency.
  python pack_bare05.py STORY_DIR GROUP_DIR WEB_LCG05_DIR
Stories: product k, story picture n (33..156) -> P04-C02/film_v002/f_{k*124 + n-33}.webp
Sections: GROUP_DIR/NAME/f_i.png -> _group/film_v002/NAME/f_i.webp. Existing web pictures are kept."""
import sys
from pathlib import Path

from PIL import Image

N0, N1, PER = 33, 156, 198
COUNT = N1 - N0 + 1


def pack(src, dst):
    if dst.exists():
        return 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".part.webp")
    Image.open(src).convert("RGBA").save(tmp, "WEBP", quality=82, alpha_quality=90, method=5, exact=False)
    tmp.replace(dst)
    return 1


def main():
    story, group, web = map(Path, sys.argv[1:4])
    done = 0
    for k in range(5):
        for n in range(N0, N1 + 1):
            src = story / f"f_{k * PER + n:05}.png"
            if not src.exists():
                raise SystemExit(f"missing {src}")
            done += pack(src, web / "P04-C02" / "film_v002" / f"f_{k * COUNT + n - N0:05}.webp")
    for folder in sorted(p for p in group.iterdir() if p.is_dir()):
        for src in sorted(folder.glob("f_*.png")):
            done += pack(src, web / "_group" / "film_v002" / folder.name / f"{src.stem}.webp")
    print("PACKED", done)


main()
