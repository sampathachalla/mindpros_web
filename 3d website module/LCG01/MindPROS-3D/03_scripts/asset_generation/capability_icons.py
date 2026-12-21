"""Outlines of the MindPROS capability icons. Talent follows NB-07; the others follow the Step 04 brief.

Same format, size and centering as module_icons.py. Plain Python, no Blender needed.
As a script (system Python with Pillow) it draws all eight icons: python capability_icons.py <new .png>
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from module_icons import ICONS as REQUIREMENT_ICONS
from module_icons import RECESS, arc, circle, fitted


def stroke(points, width):
    """Closed outline of a line with mitered bends and flat ends."""
    left, right = [], []
    for i, (x, y) in enumerate(points):
        sides = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(points):
                dx, dy = points[b][0] - points[a][0], points[b][1] - points[a][1]
                n = math.hypot(dx, dy)
                sides.append((-dy / n, dx / n))
        mx, my = sum(s[0] for s in sides) / len(sides), sum(s[1] for s in sides) / len(sides)
        k = width / 2 / (mx * mx + my * my)
        left.append((x + mx * k, y + my * k))
        right.append((x - mx * k, y - my * k))
    return left + right[::-1]


def inside(p, outline):
    hit = False
    for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def without_circle(outline, cx, cy, r):
    """Cut a round bite out of an outline, so a badge can sit beside it with an even gap."""
    dense = []
    for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]):
        n = max(1, int(math.dist((x1, y1), (x2, y2)) / 0.004))
        dense += [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n)]
    outer = [math.dist(p, (cx, cy)) >= r for p in dense]
    if all(outer):
        return outline
    start = next(i for i in range(len(dense)) if outer[i] and not outer[i - 1])
    dense, outer = dense[start:] + dense[:start], outer[start:] + outer[:start]
    result, i = [], 0
    while i < len(dense):
        if outer[i]:
            result.append(dense[i])
            i += 1
            continue
        while i < len(dense) and not outer[i]:
            i += 1
        a = math.degrees(math.atan2(result[-1][1] - cy, result[-1][0] - cx))
        b = math.degrees(math.atan2(dense[i % len(dense)][1] - cy, dense[i % len(dense)][0] - cx))
        for end in ((b - a) % 360 + a, a - (a - b) % 360):
            middle = math.radians((a + end) / 2)
            if inside((cx + r * math.cos(middle), cy + r * math.sin(middle)), outline):
                result += arc(cx, cy, r, a, end, 30)[1:-1]
                break
    return result


def check_badge(x, y, r):
    tick = [(x - 0.47 * r, y + 0.02 * r), (x - 0.12 * r, y - 0.34 * r), (x + 0.48 * r, y + 0.34 * r)]
    return [circle(x, y, r), stroke(tick, 0.25 * r)]


def talent():
    """A professional with an open collar and tie, beside a check mark badge."""
    base, w, h = -0.52, 0.50, 0.55

    def top(x):
        return base + h * math.sqrt(1 - (x / w) ** 2)

    left = [(-w * math.cos(math.radians(a)), base + h * math.sin(math.radians(a))) for a in range(0, 67, 3)]
    collar = [(-0.20, top(0.20)), (-0.065, -0.22), (-0.04, -0.10), (-0.085, -0.02), (-0.05, 0.04),
              (0.05, 0.04), (0.085, -0.02), (0.04, -0.10), (0.065, -0.22), (0.20, top(0.20))]
    body = left + collar + [(-x, y) for x, y in left[::-1]]
    bx, by, r = 0.37, -0.40, 0.23
    return [[circle(-0.0, 0.35, 0.235)], [without_circle(body, bx, by, r + 0.05)], check_badge(bx, by, r)]


def product_engineering():
    """Four building blocks, each locked into the next by a dovetail."""
    half, gap, deep, neck, wide = 0.29, 0.05, 0.12, 0.075, 0.115
    c = half + gap / 2
    block = [
        (half, half), (-half, half), (-half, -half),
        (-neck - gap, -half), (-wide - gap, -half + deep + gap / 2), (wide + gap, -half + deep + gap / 2), (neck + gap, -half),
        (half, -half), (half, -neck), (half + gap + deep - gap / 2, -wide), (half + gap + deep - gap / 2, wide), (half, neck),
    ]
    pieces = []
    x0, y0 = -c, c
    for turn in range(4):
        a = -math.pi / 2 * turn
        pieces.append([[((x + x0) * math.cos(a) - (y + y0) * math.sin(a), (x + x0) * math.sin(a) + (y + y0) * math.cos(a))
                        for x, y in block]])
    return pieces


def ai_program_delivery():
    """Half brain, half circuit. One pathway ends in a completed check mark."""
    lobes = [(-0.19, 0.36, 0.19), (-0.40, 0.20, 0.20), (-0.49, -0.06, 0.19), (-0.38, -0.29, 0.19), (-0.17, -0.40, 0.17), (-0.2, 0, 0.3)]
    ox, oy, edge = -0.2, 0.0, -0.035
    half = []
    for i in range(360):
        dx, dy = math.cos(math.radians(i)), math.sin(math.radians(i))
        reach = 0.0
        for x, y, r in lobes:
            along = (x - ox) * dx + (y - oy) * dy
            d = r * r - ((x - ox) ** 2 + (y - oy) ** 2 - along ** 2)
            if d > 0:
                reach = max(reach, along + math.sqrt(d))
        if dx > 0:
            reach = min(reach, (edge - ox) / dx)
        half.append((ox + reach * dx, oy + reach * dy))
    folds = [stroke([(-0.50, 0.13), (-0.34, 0.13), (-0.22, 0.25)], 0.06), stroke([(-0.52, -0.16), (-0.35, -0.16), (-0.22, -0.04)], 0.06)]
    bx, by, r = 0.37, -0.30, 0.23
    return [[half, *folds],
            [stroke([(0.07, -0.50), (0.07, 0.50)], 0.075)],
            [stroke([(0.07, 0.22), (0.20, 0.38), (0.37, 0.38)], 0.065)], [circle(0.40, 0.38, 0.095)],
            [stroke([(0.07, 0.08), (0.50, 0.08)], 0.065)], [circle(0.52, 0.08, 0.095)],
            [stroke([(0.07, -0.10), (0.20, -0.17)], 0.065)], check_badge(bx, by, r)]


def data_center_operations():
    """A database stack with a live activity signal, so it can't be mistaken for the server rack."""
    rx, ry, x = 0.43, 0.13, -0.06
    bx, by, r = 0.34, -0.36, 0.26
    pieces = [[[(x + rx * math.cos(math.radians(a)), 0.42 + ry * math.sin(math.radians(a))) for a in range(0, 360, 6)]]]
    for high in (0.35, 0.07, -0.21):
        low = high - 0.22
        band = [(x + rx * math.cos(math.radians(a)), high + ry * math.sin(math.radians(a))) for a in range(180, 361, 6)]
        band += [(x + rx * math.cos(math.radians(a)), low + ry * math.sin(math.radians(a))) for a in range(360, 179, -6)]
        pieces.append([without_circle(band, bx, by, r + 0.05)])
    pulse = [(-0.19, 0), (-0.09, 0), (-0.035, 0.13), (0.045, -0.13), (0.10, 0), (0.19, 0)]
    pieces.append([circle(bx, by, r), stroke([(bx + px, by + py) for px, py in pulse], 0.05)])
    return pieces


ICONS = {name: fitted(draw()) for name, draw in (
    ("TALENT", talent), ("PRODUCT_ENGINEERING", product_engineering),
    ("AI_PROGRAM_DELIVERY", ai_program_delivery), ("DATA_CENTER_OPERATIONS", data_center_operations))}


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    if Path(sys.argv[1]).exists():
        raise SystemExit(f"Refusing to overwrite {sys.argv[1]}")
    size, scale, dark = 1000, 1000 / RECESS, "#17181b"
    page = Image.new("RGB", (1600, 880), dark)
    for row, icons in enumerate((REQUIREMENT_ICONS, ICONS)):
        for i, pieces in enumerate(icons.values()):
            tile = Image.new("RGB", (size, size), dark)
            for piece in pieces:
                for k, outline in enumerate(piece):
                    ImageDraw.Draw(tile).polygon([(size / 2 + x * scale, size / 2 - y * scale) for x, y in outline],
                                                 fill=dark if k else "#c9cacc")
            page.paste(tile.resize((380, 380), Image.LANCZOS), (i * 400 + 10, row * 400 + 10))
            page.paste(tile.resize((60, 60), Image.LANCZOS), ((row * 4 + i) * 80 + 20, 810))
    page.save(sys.argv[1])
