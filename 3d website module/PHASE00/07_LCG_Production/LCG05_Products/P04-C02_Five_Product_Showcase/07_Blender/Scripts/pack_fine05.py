"""Web pictures of the fine LCG05 product films: RGBA PNG -> WebP, shadows at half strength.
  python pack_fine05.py RENDER_DIR WEB_DIR
Product k, story picture n (33..156) -> WEB_DIR/f_{k*124 + n-33}.webp. Existing web pictures are kept.
The shadow catcher leaves shadows as see-through black; the parts themselves are solid (alpha 1), so only
pixels that are both see-through and dark are lightened."""
import sys
from pathlib import Path

from PIL import Image, ImageChops

N0, N1, PER = 33, 156, 198
SHADOW = .5


def pack(src, dst):
    if dst.exists():
        return 0
    im = Image.open(src).convert("RGBA")
    r, g, b, a = im.split()
    dark = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 10 else 0)   # the shadow is black
    seen = ImageChops.multiply(dark, a.point(lambda v: 255 if v < 255 else 0))                    # ... and see-through
    a = Image.composite(a.point(lambda v: int(v * SHADOW)), a, seen)
    im.putalpha(a)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".part.webp")
    im.save(tmp, "WEBP", quality=84, alpha_quality=90, method=5)
    tmp.replace(dst)
    return 1


def main():
    src, web = map(Path, sys.argv[1:3])
    done = 0
    for k in range(5):
        for n in range(N0, N1 + 1):
            f = src / f"f_{k * PER + n:05}.png"
            if f.exists():
                done += pack(f, web / f"f_{k * (N1 - N0 + 1) + n - N0:05}.webp")
    print("PACKED", done)


main()
