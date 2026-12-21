"""MindPROS logo, hand traced from 01_references/original_branding/mindpros_logo_v001.png.

Shapes use SVG-style M, L, C and Z commands with y pointing down. One unit is one pixel of the original,
offset by (44.5, 2.5). The tagline and its line are left out because they are unreadable at processor size.

As a script (system Python with Pillow) it writes the SVG and a comparison image:
python mindpros_logo.py <new .svg> <new comparison .png>
"""
import re

OFFSET = (44.5, 2.5)
BOUNDS = (6.4, 6.5, 168.4, 66.4)  # left, top, right, bottom
WHITE, BLUE = "#FFFFFF", "#00ABEC"
SHAPES = {
    "M": (WHITE, "M 7.5 28.6 L 13.4 28.6 L 19.5 43.4 L 25.8 28.6 L 31.3 28.6 L 32.6 55.5 L 27.1 55.5 L 26.3 37.6 "
                 "L 21.7 48.6 C 21.2 49.9 20.2 50.3 19.1 50.3 C 18 50.3 17 49.9 16.6 48.8 L 12 37.5 L 11.1 55.5 L 6.4 55.5 Z"),
    "TIE": (WHITE, "M 41.5 15.6 L 47.2 23.2 L 43.3 28.9 C 43.8 36 45.6 46 48 57 C 47.6 59.4 46 61.8 41.5 66.4 "
                   "C 37 61.8 35.4 59.4 34.9 57 C 37.2 46 39.2 36 39.7 28.9 L 35.8 23.2 Z"),
    "HORN_LEFT": (BLUE, "M 23.9 6.5 C 26 12.5 30.5 15.9 38.3 15.9 L 30.7 25.3 C 26 23.5 23.4 19.5 23.4 14.5 "
                        "C 23.4 11.5 23.5 9 23.9 6.5 Z"),
    "HORN_RIGHT": (BLUE, "M 59.2 6.5 C 57 12 52.5 15.6 44.7 15.9 L 52.4 25.1 C 57 23.6 59.9 19.5 59.9 14.5 "
                         "C 59.9 11.5 59.6 9 59.2 6.5 Z"),
    "N": (WHITE, "M 50.6 36.2 L 54.6 36.2 C 55.3 36.2 55.6 37 55.8 38.2 C 57.3 36.5 59.2 35.7 61.5 35.7 "
                 "C 65.8 35.7 67.9 38.3 67.9 43 L 67.9 55.5 L 62.5 55.5 L 62.5 43.8 C 62.5 41.3 61.5 40.1 59.6 40.1 "
                 "C 57.5 40.1 56 41.3 56 43.5 L 56 55.5 L 50.6 55.5 Z"),
    "D": (WHITE, "M 81.4 27.7 L 86.6 27.7 L 86.6 54.8 C 84 55.6 81.5 56 78.5 56 C 72 56 68.7 52.3 68.7 46 "
                 "C 68.7 39.5 72 35.7 77.3 35.7 C 79 35.7 80.4 36 81.4 36.5 Z "
                 "M 81.4 40.7 C 80.5 40 79.5 39.8 78.5 39.8 C 75.6 39.8 74.1 42 74.1 46 C 74.1 49.8 75.7 51.5 79 51.5 "
                 "C 80 51.5 80.8 51.4 81.4 51.2 Z"),
    "P": (BLUE, "M 89 29 C 91.5 28.4 94 28.1 96.5 28.1 C 103 28.1 106.7 31.2 106.7 37.3 C 106.7 43.5 103 46.6 96.5 46.6 "
                "L 94.4 46.6 L 94.4 55.5 L 89 55.5 Z "
                "M 94.4 32.7 C 95 32.6 95.8 32.6 96.5 32.6 C 99.8 32.6 101.3 34.2 101.3 37.3 C 101.3 40.6 99.8 42.1 96.5 42.1 "
                "L 94.4 42.1 Z"),
    "R": (BLUE, "M 108.4 29 C 111 28.4 113.3 28.1 115.6 28.1 C 122 28.1 125.5 30.9 125.5 35.7 C 125.5 39.5 123.6 42 121.2 43.9 "
                "L 127.6 55.5 L 121.6 55.5 L 115 43.3 C 118.5 41.5 120.1 39.2 120.1 36.3 C 120.1 33.8 118.5 32.6 115.6 32.6 "
                "C 114.9 32.6 114.3 32.6 113.7 32.7 L 113.7 55.5 L 108.4 55.5 Z"),
    "O": (BLUE, "M 138.4 28.1 C 145.8 28.1 150.1 33.4 150.1 42 C 150.1 50.6 145.8 56 138.4 56 C 131 56 126.9 50.6 126.9 42 "
                "C 126.9 33.4 131 28.1 138.4 28.1 Z "
                "M 138.4 32.6 C 134.8 32.6 132.6 36 132.6 42 C 132.6 48 134.8 51.4 138.4 51.4 C 142.1 51.4 144.4 48 144.4 42 "
                "C 144.4 36 142.1 32.6 138.4 32.6 Z"),
    "S": (BLUE, "M 167.4 29.4 L 165.9 33.6 C 163.8 32.8 162 32.5 160.2 32.5 C 157.8 32.5 156.6 33.5 156.6 35.2 "
                "C 156.6 37.3 158.5 38.3 161.5 39.6 C 166 41.5 168.4 43.5 168.4 47.5 C 168.4 52.8 164.8 56 158.7 56 "
                "C 155.3 56 152.6 55.4 150.5 54.4 L 151.9 49.7 C 154 50.8 156.3 51.4 158.6 51.4 C 161.5 51.4 162.9 50.2 162.9 48 "
                "C 162.9 46 161.3 44.9 158 43.5 C 153.6 41.7 151.2 39.5 151.2 35.5 C 151.2 31 154.5 28.1 160.2 28.1 "
                "C 163 28.1 165.3 28.5 167.4 29.4 Z"),
}


def outlines(path):
    """Closed outlines as [(point, handle_in, handle_out), ...]. Straight sides use the point itself as handle."""
    result, current = [], None
    for command, text in re.findall(r"([MLCZ])([^MLCZ]*)", path):
        n = [float(v) for v in text.split()]
        points = list(zip(n[::2], n[1::2]))
        if command == "M":
            current = [[points[0]] * 3]
        elif command == "L":
            current.append([points[0]] * 3)
        elif command == "C":
            current[-1][2] = points[0]
            current.append([points[2], points[1], points[2]])
        else:
            if current[-1][0] == current[0][0]:
                current[0][1] = current.pop()[1]
            result.append(current)
    return result


def flatten(outline, steps=16):
    points = []
    for (a, _, b), (d, c, _) in zip(outline, outline[1:] + outline[:1]):
        for i in range(steps):
            t = i / steps
            points.append(tuple((1-t)**3*p + 3*(1-t)**2*t*q + 3*(1-t)*t*t*r + t**3*s for p, q, r, s in zip(a, b, c, d)))
    return points


def main(svg, png):
    from PIL import Image, ImageChops, ImageDraw
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    original = Image.open(root / "01_references/original_branding/mindpros_logo_v001.png").convert("RGB")
    size, scale = original.size, 16
    cover = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    color = Image.new("RGB", cover.size, "#0A122B")
    for fill, path in SHAPES.values():
        for i, outline in enumerate(outlines(path)):
            points = [((x + OFFSET[0]) * scale, (y + OFFSET[1]) * scale) for x, y in flatten(outline)]
            ImageDraw.Draw(cover).polygon(points, fill=0 if i else 255)
            ImageDraw.Draw(color).polygon(points, fill="#0A122B" if i else fill)
    # Coverage of the original: distance from the background color, using green, which both logo colors share.
    levels = original.split()[1]
    blue_side = original.split()[0]
    wanted = Image.new("L", size)
    wanted.putdata([min(255, max(0, round(255 * (g - 18) / ((255 if r > 100 else 171) - 18))))
                    for g, r in zip(levels.getdata(), blue_side.getdata())])
    got = cover.resize(size, Image.BOX)
    keep = (44, 2, 216, 60)
    tagline = (94, 60, 216, 72)
    for image in (wanted, got):
        image.paste(0, tagline)
    a, b = wanted.crop(keep), got.crop(keep)
    both, either = (sum(f(a, b).getdata()) for f in (ImageChops.darker, ImageChops.lighter))
    print(f"OVERLAP {both / either:.3f}")
    w, h = size[0] * 5, size[1] * 5
    sheet = Image.new("RGB", (w, h * 2 + 10), "#808080")
    sheet.paste(original.resize((w, h), Image.LANCZOS), (0, 0))
    sheet.paste(color.resize((w, h), Image.LANCZOS), (0, h + 10))
    for path in (svg, png):
        if Path(path).exists():
            raise SystemExit(f"Refusing to overwrite {path}")
    sheet.save(png)
    left, top, right, bottom = BOUNDS
    body = "\n".join(f'  <path id="{name}" fill="{fill}" fill-rule="evenodd" d="{path}"/>' for name, (fill, path) in SHAPES.items())
    Path(svg).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} {top} {right - left:.1f} {bottom - top:.1f}">\n{body}\n</svg>\n',
                         encoding="utf-8")


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:3])
