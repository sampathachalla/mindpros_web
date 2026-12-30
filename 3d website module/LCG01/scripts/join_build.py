"""Puts the PC build on the website as the end of LCG01. The last picture of the film before it (P02-C02) dissolves into
the first picture of the build. That picture is placed as the page shows it: 'middle' [AT, SIZE] of IN_THE_PC in
app/src/experiences/build/story.js, with the same soft black edges (build.module.css). Change both together.
A BUILD_DIR later in the list gives the pictures the ones before it do not have, or that are asked from it (FROM).

  python join_build.py BUILD_DIR END_DIR PUBLIC_CINEMATIC_LCG01_DIR VERSION
"""
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops

AT, SIZE = .69, .84
JOIN = 14                # pictures of the dissolve, before picture 0 of the build
LAST, FROM = 269, 263    # the build ends on the finished PC; from FROM on without the move into the PC (END_DIR)
W, H = 1920, 1080
PLACE = (round((.5 - AT * SIZE) * W), round((1 - SIZE) / 2 * H))


def ramp(length, start, end):
    """0..255 along a side of the film: black to full until start, black again from end."""
    return [round(255 * min(1, u / start, (1 - u) / (1 - end))) for u in ((i + .5) / length for i in range(length))]


def on_the_page(picture):
    w, h = round(W * SIZE), round(H * SIZE)
    across, down = Image.new("L", (w, 1)), Image.new("L", (1, h))
    across.putdata(ramp(w, .14, .88))
    down.putdata(ramp(h, .12, .86))
    mask = ImageChops.multiply(across.resize((w, h)), down.resize((w, h)))
    page = Image.new("RGB", (W, H))
    page.paste(picture.resize((w, h), Image.LANCZOS), PLACE, mask)
    return page


def main():
    build, end, public, version = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out = public / "P01-C01-BUILD" / version / "desktop" / "frames"
    out.mkdir(parents=True, exist_ok=True)
    before = on_the_page(Image.open(public / "P02-C02/v002/desktop/frames/frame_0209.webp").convert("RGB"))
    first = Image.open(build / "frame_0000.png").convert("RGB").resize((W, H), Image.LANCZOS)
    for i in range(JOIN):
        x = i / JOIN
        Image.blend(before, first, x * x * (3 - 2 * x)).save(out / f"frame_{i:04}.png")
    for i in range(LAST + 1):
        shutil.copyfile((end if i >= FROM else build) / f"frame_{i:04}.png", out / f"frame_{JOIN + i:04}.png")
    print("pictures", len(list(out.glob("frame_*.png"))))


main()
