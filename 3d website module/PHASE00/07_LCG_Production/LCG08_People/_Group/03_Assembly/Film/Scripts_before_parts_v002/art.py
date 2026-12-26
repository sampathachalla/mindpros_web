"""LCG08 film: printed artwork. python art.py -> ../Art/*.png
The phone layout is drawn by ONE function, so the blueprint (S01), the archive plates (S02) and the app on the phone (S05) always match."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "Art"
OUT.mkdir(exist_ok=True)
LINE, FAINT, GOLD = (170, 208, 240), (60, 104, 150), (232, 176, 84)


def font(size, bold=True):
    return ImageFont.truetype(rf"C:\Windows\Fonts\{'seguisb' if bold else 'segoeui'}.ttf", size)


def mark(d, x, y, r, c=GOLD, w=None):
    """The project mark: a ring with a gap and a dot. Invented; no client's sign."""
    w = w or max(2, round(r * .26))
    d.arc((x - r, y - r, x + r, y + r), -20, 290, fill=c, width=w)
    q = r * .34
    d.ellipse((x - q, y - q, x + q, y + q), fill=c)


def app(d, x, y, w, h, lit=False, lw=3, pen=True):
    """The application inside a screen area. lit: colours; otherwise drawing lines."""
    u = w / 20
    R = d.rounded_rectangle

    def box(a, b, c, e, r, fill, line=LINE):
        R((x + a * u, y + b * u, x + c * u, y + e * u), r * u, fill=fill if lit else None, outline=None if lit else line, width=lw)

    def bar(a, b, c, t=.7, fill=(200, 218, 236)):
        if lit:
            R((x + a * u, y + b * u, x + c * u, y + (b + t) * u), t * u / 2, fill=fill)
        else:
            d.line((x + a * u, y + (b + t / 2) * u, x + c * u, y + (b + t / 2) * u), fill=LINE, width=lw)
    # pen=False leaves out what the drawing arm draws in S01: the card, its curve and the main control
    mark(d, x + 3 * u, y + 4 * u, 1.15 * u)
    bar(5.4, 3.6, 12, .8)
    if pen:
        box(1.6, 7, 18.4, 16.5, 1.1, (22, 74, 138))
    pts = [(3, 14), (6, 12.2), (9, 13), (12, 10), (16.6, 8.8)]
    if pen:
        d.line([(x + a * u, y + b * u) for a, b in pts], fill=GOLD if lit else LINE, width=round(lw * 1.7), joint="curve")
    for i in range(2):
        box(1.6 + 8.7 * i, 18, 9.7 + 8.7 * i, 24, 1, (16, 48, 88))
        bar(3 + 8.7 * i, 20, 7 + 8.7 * i)
        bar(3 + 8.7 * i, 21.8, 8.2 + 8.7 * i, .5, (110, 146, 184))
    for i in range(3):
        d.ellipse((x + 2 * u, y + (26 + 2.7 * i) * u, x + 3.7 * u, y + (27.7 + 2.7 * i) * u), fill=(46, 112, 184) if lit else None, outline=None if lit else LINE, width=lw)
        bar(5, 26.5 + 2.7 * i, 14 - i, .7)
    if pen:
        box(1.6, 35, 18.4, 39, 1.9, GOLD, GOLD)                                            # the main control, tapped by the probe in S05A


def blueprint(pen=True):
    s = 18                                                                             # pixels per mm; sheet 150 x 105
    W, H = 150 * s, 105 * s
    im = Image.new("RGB", (W, H), (9, 34, 68))
    d = ImageDraw.Draw(im)
    for i in range(0, 151, 5):
        d.line((i * s, 0, i * s, H), fill=(14, 46, 86) if i % 25 else (20, 58, 102), width=2)
    for j in range(0, 106, 5):
        d.line((0, j * s, W, j * s), fill=(14, 46, 86) if j % 25 else (20, 58, 102), width=2)
    d.rectangle((3 * s, 3 * s, W - 3 * s, H - 3 * s), outline=LINE, width=5)
    X = lambda mm: (mm + 75) * s
    Y = lambda mm: (52.5 - mm) * s
    # the phone, front, with sizes; then its screen layers from the side
    if pen:
        d.rounded_rectangle((X(-60), Y(44), X(-20), Y(-42)), 5 * s, outline=LINE, width=7)
    d.rounded_rectangle((X(-58), Y(42), X(-22), Y(-40)), 3.6 * s, outline=FAINT, width=3)
    app(d, X(-57.5), Y(41.5), 35 * s, 81 * s, lw=5, pen=pen)
    for a, b in (((-64, 44), (-64, -42)),):
        d.line((X(a[0]), Y(a[1]), X(b[0]), Y(b[1])), fill=FAINT, width=3)
        for q in (a, b):
            d.line((X(q[0] - 1.4), Y(q[1]), X(q[0] + 1.4), Y(q[1])), fill=FAINT, width=3)
    for i in range(4):
        o = i * 5.2
        d.polygon([(X(-8 + o), Y(38 - o * .4)), (X(-2 + o), Y(42 - o * .4)), (X(-2 + o), Y(4 - o * .4)), (X(-8 + o), Y(0 - o * .4))], outline=LINE if i else GOLD, width=4)
    for i, w in enumerate((22, 18, 20, 13)):
        d.line((X(-10), Y(-14 - 4 * i), X(-10 + w), Y(-14 - 4 * i)), fill=FAINT, width=4)
    # fields on the right
    f, small = font(round(3.5 * s)), font(round(2.2 * s), False)
    for name, top, bottom in (("PROJECT", 46, 30), ("REQUIREMENTS", 27, 9), ("DELIVERABLES", 6, -12), ("OWNER", -15, -44)):
        d.rectangle((X(20), Y(top), X(70), Y(bottom)), outline=LINE, width=5)
        d.text((X(22.2), Y(top - 1.6)), name, font=f, fill=LINE)
        if name in ("REQUIREMENTS", "DELIVERABLES"):
            for k in range(3):
                d.line((X(22.4), Y(top - 8.6 - 3.0 * k), X(38 - 3 * k), Y(top - 8.6 - 3.0 * k)), fill=FAINT, width=4)
    mark(d, X(61), Y(38), 4.6 * s)
    d.text((X(22.2), Y(37)), "Phone application", font=small, fill=(130, 170, 208))
    d.line((X(23), Y(-38), X(67), Y(-38)), fill=LINE, width=4)
    im.save(OUT / ("blueprint.png" if pen else "blueprint_open.png"))


def stamp():
    im = Image.new("RGBA", (960, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, 946, 386), 40, outline=(214, 232, 246, 235), width=18)
    d.text((480, 196), "COMPLETE", font=font(168), fill=(214, 232, 246, 235), anchor="mm")
    im.save(OUT / "stamp.png")


def screen():
    im = Image.new("RGB", (910, 2000), (7, 22, 44))
    app(ImageDraw.Draw(im), 0, 50, 910, 1900, lit=True, lw=8)
    im.save(OUT / "screen.png")


def plate():
    im = Image.new("RGB", (800, 800), (9, 34, 68))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 40, 430, 760), 40, outline=LINE, width=9)
    app(d, 105, 55, 310, 690, lw=5)
    mark(d, 610, 190, 90)
    for i, w in enumerate((230, 190, 210, 150)):
        d.line((500, 400 + 70 * i, 500 + w, 400 + 70 * i), fill=FAINT, width=10)
    im.save(OUT / "plate.png")


def plate_b():
    """The second plate in S02: the same project, now its numbers."""
    im = Image.new("RGB", (800, 800), (9, 34, 68))
    d = ImageDraw.Draw(im)
    mark(d, 660, 130, 62)
    d.line((90, 80, 90, 710, 720, 710), fill=LINE, width=9, joint="curve")
    for i, h in enumerate((150, 240, 205, 330, 420)):
        d.rounded_rectangle((140 + 112 * i, 690 - h, 212 + 112 * i, 690), 12, outline=LINE, width=7)
    d.line([(176 + 112 * i, 640 - h) for i, h in enumerate((150, 240, 205, 330, 420))], fill=GOLD, width=12, joint="curve")
    im.save(OUT / "plate_b.png")


def sheets():
    """Three clear sheets of S04A. Each is only a part; on top of each other they are one plan."""
    n = 1360
    blue, white, gold = (120, 186, 240, 255), (226, 238, 248, 255), (*GOLD, 255)
    A, B, C = (Image.new("RGBA", (n, n), (0, 0, 0, 0)) for _ in range(3))
    a, b, c = (ImageDraw.Draw(i) for i in (A, B, C))
    f = font(92)
    a.rounded_rectangle((110, 130, 600, 520), 40, outline=white, width=14)
    a.text((355, 325), "ROLE", font=f, fill=white, anchor="mm")
    b.rounded_rectangle((760, 130, 1250, 520), 40, outline=blue, width=14)
    b.multiline_text((1005, 325), "CLIENT\nCONTEXT", font=font(80), fill=blue, anchor="mm", align="center")
    b.line((600, 325, 760, 325), fill=blue, width=14)
    c.line((355, 520, 355, 700, 680, 700, 680, 840), fill=gold, width=14, joint="curve")
    c.line((1005, 520, 1005, 700, 680, 700), fill=gold, width=14, joint="curve")
    c.rounded_rectangle((330, 840, 1030, 1220), 40, outline=gold, width=14)
    c.multiline_text((680, 1030), "EXPECTED\nRESULT", font=f, fill=gold, anchor="mm", align="center")
    for k, i in (("a", A), ("b", B), ("c", C)):
        i.save(OUT / f"sheet_{k}.png")


for fn in (blueprint, stamp, screen, plate, plate_b, sheets):
    fn()
blueprint(pen=False)
print("art", sorted(p.name for p in OUT.glob("*.png")))
