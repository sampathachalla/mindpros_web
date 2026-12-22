"""Combine preview PNGs into one labelled contact sheet so a single image can be inspected.

usage: python contact_sheet.py OUT.png IMG [IMG ...] [--cols 3] [--width 480]
Labels are the file stems. Missing inputs are drawn as a labelled grey tile.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("images", nargs="+")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--width", type=int, default=480, help="tile width in pixels")
    a = ap.parse_args()

    tiles = []
    for p in map(Path, a.images):
        if p.is_file():
            im = Image.open(p).convert("RGB")
            im = im.resize((a.width, max(1, round(im.height * a.width / im.width))))
        else:
            im = Image.new("RGB", (a.width, a.width * 9 // 16), (60, 60, 60))
        tiles.append((p.stem if p.is_file() else f"{p.stem} (missing)", im))

    label_h = 18
    tile_h = max(im.height for _, im in tiles) + label_h
    cols = min(a.cols, len(tiles))
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * a.width, rows * tile_h), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * a.width, (i // cols) * tile_h
        sheet.paste(im, (x, y + label_h))
        draw.text((x + 4, y + 3), label, fill=(230, 230, 230))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, optimize=True)
    print(f"{a.out} {sheet.width}x{sheet.height} tiles={len(tiles)}")


if __name__ == "__main__":
    main()
