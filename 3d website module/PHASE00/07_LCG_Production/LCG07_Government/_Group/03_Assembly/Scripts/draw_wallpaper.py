"""LCG07: draws the city as the still picture of the vertical monitor. 2D drawing with Pillow, not a render.
Same lots, buildings, windows, streets and wallpaper camera as the live city, so the desk picture matches the first view.
Also puts that picture on the last zoom picture of the monitor: the poster shown while the live world loads.
python draw_wallpaper.py <site public/cinematic folder> [PICTURE]   with PICTURE (9:16, taken from the live city) that one is used, not drawn"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

import make_parts
import story as Y

SITE = Path(sys.argv[1])
W, H, S = 720, 1280, 2                      # final size, and how many times larger it is drawn
CAM, LOOK, FOV = (0, -112, 40), (0, -26, 0), 50
SKY, SKY_LOW = (2, 4, 9), (13, 34, 60)
KEY = (125, 211, 252)


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


F = unit([b - a for a, b in zip(CAM, LOOK)])
R = unit((F[1], -F[0], 0))
U = (R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0])
K = H * S / 2 / math.tan(math.radians(FOV / 2))


def depth(p):
    return sum((a - b) * f for a, b, f in zip(p, CAM, F))


def at(p):
    q = [a - b for a, b in zip(p, CAM)]
    z = sum(a * b for a, b in zip(q, F))
    return W * S / 2 + K * sum(a * b for a, b in zip(q, R)) / z, H * S / 2 - K * sum(a * b for a, b in zip(q, U)) / z


def fog(colour, d):
    k = math.exp(-(max(0, d - 45) * .0085) ** 2)
    return tuple(round(c * k + b * (1 - k)) for c, b in zip(colour, (6, 15, 28)))


def main():
    if len(sys.argv) > 2:
        publish(Image.open(sys.argv[2]).convert("RGB").resize((W, H), Image.LANCZOS))
        return
    make_parts.city()
    towers = list(make_parts.TOWERS)
    glass = {(round(t[0], 3), round(t[1], 3)) for t in towers}
    boxes = [(x, y, z, w, d, h, (13, 24, 38), True) for x, y, z, w, d, h in towers]
    boxes += [(x, y, .3, w, d, h, (20, 26, 34), False) for x, y, w, d, h, _, _ in Y.city() if (round(x, 3), round(y, 3)) not in glass]
    hall = [(-8.6, 17, 0, 9.2, 11.6, 8), (8.6, 17, 0, 9.2, 11.6, 8), (0, 17, 0, 12.8, 9, 12)]
    boxes += [(*b, (66, 82, 100), True) for b in hall]

    img = Image.new("RGB", (W * S, H * S))
    draw = ImageDraw.Draw(img)
    horizon = at((0, 4000, 0))[1]
    for row in range(H * S):
        k = max(0, 1 - abs(row - horizon) / (H * S * .34)) ** 2
        draw.line([(0, row), (W * S, row)], fill=tuple(round(a + (b - a) * k) for a, b in zip(SKY, SKY_LOW)))
    light = Image.new("RGB", img.size)      # everything that glows, blurred and added at the end
    glow = ImageDraw.Draw(light)

    for x0, y0, x1, y1, _, width in Y.streets():
        n = 40
        for i in range(n):
            a, b = [(Y.mix(x0, x1, k / n), Y.mix(y0, y1, k / n), .05) for k in (i, i + 1)]
            d = depth(a)
            colour = fog((46, 128, 188), d)
            for canvas in (draw, glow):
                canvas.line([at(a), at(b)], fill=colour, width=max(1, round(width * K / d)))

    # the waiting plot: a cyan outline (gold comes only with the requirement)
    px, py, half = 16, -14, 8
    plot = [at((px + a * half, py + b * half, .1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    draw.polygon(plot[:4], fill=(8, 18, 30))
    for canvas in (draw, glow):
        canvas.line(plot, fill=KEY, width=3 * S)

    r = Y.rng(23)
    lit = 0
    for x, y, z, w, d, h, colour, windows in sorted(boxes, key=lambda b: (-b[1], abs(b[0]) * -1, b[2])):
        far = depth((x, y - d / 2, z))
        side = -1 if x > 0 else 1           # the side that faces the middle
        sx, front, back = x + side * w / 2, y - d / 2, y + d / 2
        faces = (([(sx, front, z), (sx, back, z), (sx, back, z + h), (sx, front, z + h)], .55),
                 ([(x - w / 2, front, z), (x + w / 2, front, z), (x + w / 2, front, z + h), (x - w / 2, front, z + h)], 1),
                 ([(x - w / 2, front, z + h), (x + w / 2, front, z + h), (x + w / 2, back, z + h), (x - w / 2, back, z + h)], 1.7))
        for corners, shade in faces:
            shape = [at(c) for c in corners]
            draw.polygon(shape, fill=fog(tuple(min(255, c * shade) for c in colour), far))
            glow.polygon(shape, fill=(0, 0, 0))
        edge = [at((x - w / 2, front, z + h)), at((x + w / 2, front, z + h))]
        draw.line(edge, fill=fog((84, 128, 166), far), width=S)
        base = [at((x - w / 2, front, z + .05)), at((x + w / 2, front, z + .05))]
        for canvas in (draw, glow):
            canvas.line(base, fill=fog((40, 110, 165), far), width=S)
        if not windows:
            continue
        for face in (0, 1):
            nx, nz = int(((w if face == 0 else d) - .35) / .56), int((h - .25) / .62)
            for i in range(nx):
                for j in range(nz):
                    if r() > .34:
                        continue
                    u, v, b = (i - (nx - 1) / 2) * .56, z + .32 + j * .62, .25 + .75 * r() ** 2
                    if face == 0:
                        pane = [(x + u + a * .15, front, v + c * .17) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    else:
                        pane = [(sx, y + u + a * .15, v + c * .17) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    tone = fog(tuple(c * b for c in (150, 214, 255)), far)
                    for canvas in (draw, glow):
                        canvas.polygon([at(p) for p in pane], fill=tone)
                    lit += 1

    for radius, strength in ((5 * S, .9), (20 * S, .8)):
        soft = ImageEnhance.Brightness(light.filter(ImageFilter.GaussianBlur(radius))).enhance(strength)
        img = ImageChops.add(img, soft)
    img = img.resize((W, H), Image.LANCZOS)
    print("windows", lit)
    publish(img)


def publish(img):
    out = SITE / "phase00/screens/left-government.webp"
    img.save(out, quality=88, method=6)
    grey = img.convert("L")
    print("PICTURE", out, out.stat().st_size // 1024, "KB,",
          "mean brightness by third", [round(sum(i * n for i, n in enumerate(c.histogram())) / (c.width * c.height), 1)
                                       for c in (grey.crop((0, i * H // 3, W, (i + 1) * H // 3)) for i in range(3))])

    # the poster: added to the dark glass the way the site's workstation.css does it
    glass_picture = Image.open(SITE / "phase00/v011/zoom/monitor-left/frame_0030.webp").convert("RGB")
    c = json.loads((SITE / "phase00/v012/screens.json").read_text())["zoom"]["monitor-left"]["30"]["left"]
    to = [(c[i] * glass_picture.width, c[i + 1] * glass_picture.height) for i in range(0, 8, 2)]
    bright = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.35)).enhance(1.1)
    laid = bright.transform(glass_picture.size, Image.PERSPECTIVE, homography(to, [(0, 0), (W, 0), (W, H), (0, H)]), Image.BICUBIC)
    poster = SITE / "LCG07/_group/v001/poster.webp"
    ImageChops.screen(glass_picture, laid).save(poster, quality=84, method=6)
    print("POSTER", poster, poster.stat().st_size // 1024, "KB")


def homography(src, dst):
    """The 8 numbers Pillow needs to look up each output point (src) in the picture (dst)."""
    m = []
    for (x, y), (u, v) in zip(src, dst):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y, u])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y, v])
    for i in range(8):
        p = max(range(i, 8), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        m[i] = [a / m[i][i] for a in m[i]]
        for k in range(8):
            if k != i:
                m[k] = [a - m[k][i] * b for a, b in zip(m[k], m[i])]
    return [row[8] for row in m]


main()
