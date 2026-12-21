"""Outlines of the customer requirement icons, from references NB-03 to NB-06. Units are centimeters, y points up.

Each icon is a list of pieces, and each piece is an outline followed by its holes. Plain Python, no Blender needed.
As a script (system Python with Pillow) it draws a flat overview: python module_icons.py <new .png>
"""
import math

RECESS = 1.98  # width of the recessed area the icons sit in
ICON_SIZE = 1.74  # longest side of every finished icon


def arc(x, y, r, start, end, steps=40):
    return [(x + r * math.cos(math.radians(start + (end - start) * i / steps)),
             y + r * math.sin(math.radians(start + (end - start) * i / steps))) for i in range(steps + 1)]


def circle(x, y, r, steps=48):
    return arc(x, y, r, 0, 360, steps)[:-1]


def box(x, y, w, h, r, steps=6):
    points = []
    for cx, cy, start in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        points += arc(x + cx, y + cy, r, start, start + 90, steps)
    return points


def team():
    """One larger person in front of two smaller ones, with an even gap between the shoulders."""
    base, gap = -0.36, 0.05

    def half(y, w, h):
        return w * math.sqrt(max(0.0, 1 - ((y - base) / h) ** 2))

    pieces = [[circle(0, 0.21, 0.165)], [[(0.28 * math.cos(math.pi * i / 40), base + 0.36 * math.sin(math.pi * i / 40)) for i in range(41)]]]
    inner, outer = [], []
    for i in range(61):
        y = base + 0.27 * i / 60
        left = max(half(y, 0.28, 0.36) + gap, 0.39 - half(y, 0.23, 0.27))
        right = 0.39 + half(y, 0.23, 0.27)
        if right - left < 0.004:
            break
        inner.append((left, y))
        outer.append((right, y))
    shoulder = outer + inner[::-1]
    for side in (1, -1):
        pieces += [[circle(side * 0.40, 0.085, 0.115)], [[(side * x, y) for x, y in shoulder]]]
    return pieces


def system():
    """A center node joined to five outer nodes, drawn as one continuous outline."""
    reach, center, node, bar = 0.47, 0.19, 0.12, 0.05
    a, b = math.degrees(math.asin(bar / center)), math.degrees(math.asin(bar / node))
    outline = []
    for k in range(5):
        angle = 90 + 72 * k
        x, y = reach * math.cos(math.radians(angle)), reach * math.sin(math.radians(angle))
        outline += arc(x, y, node, angle - 180 + b, angle + 180 - b, 36)
        outline += arc(0, 0, center, angle + a, angle + 72 - a, 10)
    return [[outline]]


def infrastructure():
    """Three rack units. The lowest one stands on a centered post and base bar."""
    pieces = []
    for y in (0.42, 0.155, -0.11):
        w, h, r = 1.04, 0.215, 0.04
        outline = box(0, y, w, h, r)
        if y < 0:
            low = y - h / 2
            foot = [(-0.055, low), (-0.055, -0.40), (-0.42, -0.40), (-0.42, -0.49), (0.42, -0.49), (0.42, -0.40), (0.055, -0.40), (0.055, low)]
            outline = outline[:21] + foot + outline[21:]
        pieces.append([outline, circle(-0.41, y, 0.036, 24), circle(-0.28, y, 0.036, 24), box(0.29, y, 0.27, 0.07, 0.015, 3)])
    return pieces


def mission():
    """Two rings around a solid center, crossed by an arrow from the upper right."""
    gap = 0.085

    def ring(outside, inside):
        a, b = (math.degrees(math.asin(gap / r)) for r in (outside, inside))
        return [arc(0, 0, outside, 45 + a, 405 - a, 80) + arc(0, 0, inside, 405 - b, 45 + b, 80)]

    edge = math.degrees(math.asin(0.038 / 0.10))
    arrow = arc(0, 0, 0.10, edge, 360 - edge, 36) + [
        (0.53, -0.038), (0.59, -0.115), (0.77, -0.115), (0.71, 0), (0.77, 0.115), (0.59, 0.115), (0.53, 0.038)]
    c = math.sqrt(0.5)
    pieces = [ring(0.52, 0.41), ring(0.30, 0.20), [[((x - y) * c, (x + y) * c) for x, y in arrow]]]
    return [[[(x - 0.04, y - 0.04) for x, y in outline] for outline in piece] for piece in pieces]


def fitted(pieces):
    """Center the icon and scale its longest side to ICON_SIZE."""
    xs, ys = zip(*[p for piece in pieces for outline in piece for p in outline])
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    k = ICON_SIZE / max(max(xs) - min(xs), max(ys) - min(ys))
    return [[[((x - cx) * k, (y - cy) * k) for x, y in outline] for outline in piece] for piece in pieces]


ICONS = {name: fitted(draw()) for name, draw in (
    ("TEAM", team), ("SYSTEM", system), ("INFRASTRUCTURE", infrastructure), ("MISSION", mission))}


if __name__ == "__main__":
    import sys
    from pathlib import Path
    from PIL import Image, ImageDraw
    if Path(sys.argv[1]).exists():
        raise SystemExit(f"Refusing to overwrite {sys.argv[1]}")
    size, scale = 1200, 1200 / RECESS
    sheet = Image.new("RGB", (size * 4, size), "#17181b")
    for i, pieces in enumerate(ICONS.values()):
        for piece in pieces:
            for k, outline in enumerate(piece):
                ImageDraw.Draw(sheet).polygon([(i * size + size / 2 + x * scale, size / 2 - y * scale) for x, y in outline],
                                              fill="#17181b" if k else "#c9cacc")
        ImageDraw.Draw(sheet).rectangle((i * size + 4, 4, (i + 1) * size - 4, size - 4), outline="#55585e", width=4)
    small = sheet.resize((4 * 60, 60), Image.LANCZOS)
    sheet = sheet.resize((1600, 400), Image.LANCZOS)
    page = Image.new("RGB", (1600, 480), "#17181b")
    page.paste(sheet, (0, 0))
    page.paste(small, (20, 410))
    page.save(sys.argv[1])
