"""LCG05 Scene00000: the five rooms behind the products on the main desk monitor.

Drawn, not rendered: simple rooms in true perspective, out of focus like the background of a
photograph, with their reflection in a polished floor. Nothing in them is a brand or a real place.
Usage: python scene00000_rooms.py OUT_DIR      (then copy to app/public/cinematic/LCG05/P04-C02/rooms_v###)
"""
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H, S = 1280, 720, 2
CX, HORIZON, F, EYE = 640, 214, 640, 1.75     # the products are seen slightly from above


class Room:
    def __init__(self, color):
        self.color, self.quads = color, []

    def quad(self, pts, light, tint=1.0):
        """pts: corners (x, height, depth) in metres; light 0 to 1; tint 0 white to 1 the room's colour."""
        self.quads.append((sum(p[2] for p in pts) / len(pts), pts, light, tint))

    def wall_x(self, x, h0, h1, z0, z1, light, tint=1.0):
        self.quad([(x, h0, z0), (x, h1, z0), (x, h1, z1), (x, h0, z1)], light, tint)

    def wall_z(self, x0, x1, h0, h1, z, light, tint=1.0):
        self.quad([(x0, h0, z), (x0, h1, z), (x1, h1, z), (x1, h0, z)], light, tint)

    def flat(self, x0, x1, z0, z1, h, light, tint=1.0):
        self.quad([(x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)], light, tint)

    def draw(self, mirror):
        im = Image.new("RGB", (W * S, H * S))
        d = ImageDraw.Draw(im)
        for z, pts, light, tint in sorted(self.quads, key=lambda q: -q[0]):
            k = light * min(1, 7.5 / z) ** 0.4
            c = tuple(int(255 * k * ((1 - tint) + tint * v / 255)) for v in self.color)
            m = -1 if mirror else 1
            d.polygon([((CX + F * x / zz) * S, (HORIZON + F * (EYE - m * h) / zz) * S) for x, h, zz in pts], fill=c)
        return im.resize((W, H), Image.LANCZOS)

    def picture(self):
        up, down = self.draw(False), self.draw(True)
        base = Image.new("RGB", (W, H))
        px = ImageDraw.Draw(base)
        far = HORIZON + F * EYE / 11
        for y in range(H):                      # night blue wall, a floor that gets darker towards us
            t = y / far if y < far else 1 - (y - far) / (H - far)
            k = 0.35 + 0.65 * max(0, t)
            px.line([(0, y), (W, y)], fill=(int(10 * k), int(17 * k), int(32 * k)))
        soft = ImageChops.add(up.filter(ImageFilter.GaussianBlur(3.2)), up.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.55)))
        shine = down.resize((W, H // 5)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.42))
        fade = Image.new("L", (W, H))
        px = ImageDraw.Draw(fade)
        for y in range(H):
            px.line([(0, y), (W, y)], fill=0 if y < far else int(255 * (1 - (y - far) / (H - far)) ** 1.2))
        out = ImageChops.add(base, soft)
        out = Image.composite(ImageChops.add(out, shine), out, fade)
        # a calm, darker middle for the product, a pool of its colour on the floor, dark corners
        pool = Image.new("L", (W, H))
        ImageDraw.Draw(pool).ellipse((250, 330, 1030, 590), fill=46)
        pool = pool.filter(ImageFilter.GaussianBlur(70))
        out = ImageChops.add(out, Image.composite(Image.new("RGB", (W, H), self.color), Image.new("RGB", (W, H)), pool))
        dark = Image.new("L", (W, H), 90)
        ImageDraw.Draw(dark).ellipse((-140, -160, W + 140, H + 60), fill=255)
        dark = dark.filter(ImageFilter.GaussianBlur(130))
        calm = Image.new("L", (W, H), 255)
        ImageDraw.Draw(calm).ellipse((300, 90, 980, 470), fill=150)
        dark = ImageChops.multiply(dark, calm.filter(ImageFilter.GaussianBlur(90)))
        return ImageChops.multiply(out, Image.merge("RGB", (dark,) * 3))


def lamps(r, xs, light, z0=3.2, n=4):
    for x in xs:
        for i in range(n):
            r.flat(x - 0.12, x + 0.12, z0 + i * 2, z0 + 1.4 + i * 2, 3.25, light, 0.35)


def operations(r, rnd):                         # a control room: a wall of screens, desks along the sides
    for i in range(7):
        for j in range(3):
            x, h = -4.55 + i * 1.3, 0.75 + j * 0.82
            r.wall_z(x, x + 1.2, h, h + 0.72, 11, rnd.uniform(0.1, 0.26))
            for n in range(rnd.randint(2, 4)):
                r.wall_z(x + 0.1, x + rnd.uniform(0.4, 1.1), h + 0.12 + n * 0.14, h + 0.17 + n * 0.14, 10.95, 0.55, 0.6)
    for s in (-1, 1):
        for z in (4.2, 6.2, 8.2):
            r.wall_x(s * 4.4, 0.95, 1.6, z, z + 1.3, 0.34, 0.8)
            r.flat(s * 4.4, s * 3.5, z - 0.2, z + 1.5, 0.85, 0.07)
    lamps(r, (-3, 3), 0.5)


def reception(r, rnd):                          # a lobby: tall windows, columns, a lit desk far back
    for i in range(9):
        x = -5.2 + i * 1.18
        r.wall_z(x, x + 1.02, 0.1, 3.3, 11, 0.15 + 0.1 * (i % 2), 0.8)
        r.wall_z(x + 1.05, x + 1.12, 0, 3.4, 10.9, 0.5, 0.6)
    for s in (-1, 1):
        for z in (4, 6.2, 8.4):
            r.wall_x(s * 4.1, 0, 3.4, z, z + 0.35, 0.3, 0.7)
            r.wall_x(s * 4.6, 0, 3.4, z + 0.5, z + 1.9, 0.1)
    r.wall_z(-1.8, 1.8, 0, 1.05, 9.6, 0.2)
    r.wall_z(-1.8, 1.8, 0.98, 1.05, 9.5, 0.85, 0.5)
    lamps(r, (-2.2, 0, 2.2), 0.5)


def clinic(r, rnd):                             # a corridor: doors with lit glass, a rail of light
    for s in (-1, 1):
        for z in (3.6, 5.6, 7.6, 9.6):
            r.wall_x(s * 3.9, 0, 2.3, z, z + 1.0, 0.12)
            r.wall_x(s * 3.88, 1.1, 2.0, z + 0.25, z + 0.75, 0.5, 0.6)
        r.wall_x(s * 3.86, 0.86, 0.93, 3, 11, 0.6, 0.7)
        r.wall_x(s * 3.9, 2.75, 2.8, 3, 11, 0.45, 0.6)
    r.wall_z(-3.8, 3.8, 0, 3.2, 11, 0.09)
    r.wall_z(-1.25, -0.06, 0.05, 2.5, 10.9, 0.34, 0.6)
    r.wall_z(0.06, 1.25, 0.05, 2.5, 10.9, 0.34, 0.6)
    lamps(r, (0,), 0.75)
    lamps(r, (-2.6, 2.6), 0.32)


def data_centre(r, rnd):                        # rows of racks with small lights
    for s in (-1, 1):
        for n in range(9):
            z = 3.2 + n * 0.95
            r.wall_x(s * 3.4, 0, 2.7, z, z + 0.86, 0.055)
            for h in range(12):
                for q in range(3):
                    if rnd.random() < 0.6:
                        zz = z + 0.12 + q * 0.24
                        r.wall_x(s * 3.38, 0.25 + h * 0.2, 0.31 + h * 0.2, zz, zz + rnd.uniform(0.06, 0.2), rnd.uniform(0.4, 1), 0.85)
        r.wall_x(s * 3.4, 2.78, 2.84, 3, 11.6, 0.75, 0.7)
    r.wall_z(-3.4, 3.4, 0, 3, 11.8, 0.06)
    for i in range(7):
        r.wall_z(-3 + i * 0.88, -2.3 + i * 0.88, 0.2, 2.5, 11.7, 0.08)
        for h in range(9):
            r.wall_z(-2.9 + i * 0.88, -2.9 + i * 0.88 + rnd.uniform(0.1, 0.45), 0.4 + h * 0.22, 0.46 + h * 0.22, 11.6, rnd.uniform(0.3, 0.8), 0.85)
    lamps(r, (0,), 0.4)


def library(r, rnd):                            # a school library: shelves of books, windows at the back
    for s in (-1, 1):
        for h in range(5):
            z = 3.1
            while z < 10.6:
                w = rnd.uniform(0.06, 0.16)
                if rnd.random() < 0.86:
                    r.wall_x(s * 3.9, 0.3 + h * 0.52, 0.3 + h * 0.52 + rnd.uniform(0.28, 0.42), z, z + w, rnd.uniform(0.08, 0.42), rnd.uniform(0.55, 1))
                z += w + 0.015
            r.wall_x(s * 3.88, 0.24 + h * 0.52, 0.28 + h * 0.52, 3, 10.8, 0.3, 0.8)
    for i in range(4):
        x = -3.3 + i * 1.72
        for a in range(2):
            for b in range(3):
                r.wall_z(x + a * 0.72, x + a * 0.72 + 0.66, 0.7 + b * 0.82, 1.46 + b * 0.82, 11, 0.3, 0.6)
    lamps(r, (-1.6, 1.6), 0.55)


ROOMS = [
    ("partner-dashboard", (66, 155, 255), operations),
    ("visitorpros", (168, 121, 255), reception),
    ("ehealthpros", (84, 226, 178), clinic),
    ("edatapros", (255, 138, 72), data_centre),
    ("eschoolpros", (255, 204, 112), library),
]
if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, color, build in ROOMS:
        room = Room(color)
        build(room, random.Random(5))
        room.picture().save(os.path.join(out, name + ".webp"), quality=86, method=6)
        print(name, os.path.getsize(os.path.join(out, name + ".webp")) // 1024, "KB")
