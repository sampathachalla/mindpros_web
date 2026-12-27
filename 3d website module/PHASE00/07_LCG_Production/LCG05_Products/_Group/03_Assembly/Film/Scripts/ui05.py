"""LCG05: the screens of the devices in the section films (film05c.py), as Pillow pictures. python ui05.py -> ../Art/ui/*.png
Each screen comes in states that the film shows one after another. Screens seen from a metre away:
shapes, bars, ticks and charts, no readable words. 1280 x 720; phone screens use the middle strip
(the phone's glass shows the middle 26 percent of the picture)."""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "Art" / "ui"
W, H = 1280, 720
BG, PANEL, CARD, LINE = (8, 14, 28), (14, 22, 40), (24, 35, 60), (60, 76, 108)
BLUE, PALE, GREEN, AMBER, WHITE = (66, 155, 255), (207, 228, 255), (70, 214, 140), (255, 188, 76), (232, 238, 250)
PX0, PX1 = 478, 802          # the phone strip


def new():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    return im, d


def box(d, b, fill, r=14, outline=None, width=2):
    d.rounded_rectangle(b, r, fill=fill, outline=outline, width=width)


def bars(d, x, y, widths, h=12, gap=26, fill=LINE):
    for i, w in enumerate(widths):
        box(d, (x, y + i * gap, x + w, y + i * gap + h), fill, h // 2)


def tick(d, cx, cy, r, ring=GREEN, mark=BG, solid=True):
    if solid:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ring)
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ring, width=max(3, r // 6))
        mark = ring
    k = r / 22
    d.line([(cx - 10 * k, cy + 1 * k), (cx - 3 * k, cy + 8 * k), (cx + 11 * k, cy - 8 * k)], fill=mark, width=max(3, int(5 * k)), joint="curve")


def clock(d, cx, cy, r, c=AMBER):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=max(3, r // 6))
    d.line([(cx, cy), (cx, cy - r * .55)], fill=c, width=max(3, r // 6))
    d.line([(cx, cy), (cx + r * .45, cy)], fill=c, width=max(3, r // 6))


def doc_icon(d, x, y, s=1., c=PALE):
    box(d, (x, y, x + 34 * s, y + 44 * s), c, int(5 * s))
    for i in range(3):
        d.rectangle((x + 7 * s, y + (11 + 9 * i) * s, x + (27 - 6 * (i == 2)) * s, y + (14 + 9 * i) * s), fill=CARD)


def chrome(d):
    """Window of a desktop application: side bar with icons and a top bar."""
    d.rectangle((0, 0, W, 64), fill=PANEL)
    for i, c in enumerate(((255, 96, 86), (255, 189, 46), (40, 200, 64))):
        d.ellipse((24 + i * 30, 24, 40 + i * 30, 40), fill=c)
    box(d, (420, 18, 860, 46), CARD, 14)
    d.rectangle((0, 64, 96, H), fill=PANEL)
    for i in range(5):
        box(d, (30, 100 + i * 70, 66, 136 + i * 70), BLUE if i == 0 else CARD, 9)


# ---------------------------------------------------------------- laptop: the assistant
def assistant(name, src=0, ans=0, chip=None, ask=True):
    """src: source cards (0-3), ans: answer lines (0-5), chip: None, 'review' or 'ok'."""
    im, d = new()
    chrome(d)
    if ask:
        box(d, (520, 100, 860, 160), (40, 70, 120), 18)
        bars(d, 548, 116, (240, 160), 10, 22, PALE)
    if ans:
        d.ellipse((130, 190, 170, 230), fill=BLUE)
        box(d, (190, 186, 860, 210 + 34 * max(ans, 1) + 30), CARD, 18)
        bars(d, 220, 212, (560, 600, 520, 590, 380)[:ans], 13, 34, PALE if ans >= 1 else LINE)
    if chip == "review":
        box(d, (190, 470, 470, 524), (70, 52, 20), 27, AMBER, 3)
        clock(d, 222, 497, 15)
        bars(d, 252, 491, (180,), 12, 0, AMBER)
    elif chip == "ok":
        box(d, (190, 470, 470, 524), (16, 60, 44), 27, GREEN, 3)
        tick(d, 222, 497, 15)
        bars(d, 252, 491, (180,), 12, 0, GREEN)
    d.rectangle((900, 64, W, H), fill=PANEL)
    for i in range(src):
        y = 100 + i * 150
        box(d, (930, y, 1250, y + 126), CARD, 14)
        doc_icon(d, 952, y + 22, 1.4)
        bars(d, 1018, y + 30, (190, 140), 11, 26, PALE)
        tick(d, 1220, y + 100, 14)
    box(d, (190, 620, 860, 676), CARD, 28)
    d.ellipse((812, 630, 848, 666), fill=BLUE)
    im.save(OUT / f"{name}.png")


def steps(name, done=0):
    """A defined workflow: four steps ticked in order; the current one is lit."""
    im, d = new()
    chrome(d)
    for i in range(4):
        y = 120 + i * 140
        on = i < done
        now = i == done
        box(d, (200, y, 1180, y + 110), CARD if not now else (30, 52, 92), 18, BLUE if now else None, 3)
        if on:
            tick(d, 262, y + 55, 28)
        else:
            d.ellipse((234, y + 27, 290, y + 83), outline=BLUE if now else LINE, width=5)
        bars(d, 330, y + 34, (360 + 40 * (i % 2), 240), 13, 30, PALE if on or now else LINE)
        if i < 3:
            d.line([(262, y + 110), (262, y + 140)], fill=GREEN if on else LINE, width=5)
    im.save(OUT / f"{name}.png")


def dashboard(name, p=1., up=False):
    """Reporting: three figures, a bar chart and a trend, grown to share p."""
    im, d = new()
    chrome(d)
    for i in range(3):
        x = 140 + i * 370
        box(d, (x, 100, x + 340, 230), CARD, 16)
        bars(d, x + 28, 128, (140,), 11, 0, LINE)
        box(d, (x + 28, 160, x + 28 + (120 + 60 * i) * p, 196), (BLUE, PALE, GREEN)[i], 8)
    box(d, (140, 260, 1220, 680), CARD, 18)
    hs = (.32, .48, .41, .62, .7, .86)
    pts = []
    for i, h in enumerate(hs):
        x = 220 + i * 160
        top = 640 - 330 * h * p
        box(d, (x, top, x + 90, 640), BLUE if i == 5 else (52, 74, 116), 8)
        pts.append((x + 45, top - 30))
    if p > .05:
        d.line(pts, fill=PALE, width=6, joint="curve")
        for q in pts:
            d.ellipse((q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9), fill=PALE)
    if up:
        box(d, (1030, 284, 1196, 334), (16, 60, 44), 25, GREEN, 3)
        d.polygon([(1056, 320), (1072, 298), (1088, 320)], fill=GREEN)
        bars(d, 1100, 303, (70,), 12, 0, GREEN)
    im.save(OUT / f"{name}.png")


# ---------------------------------------------------------------- kiosk: a public service
def form(name, fields=0, sent=False):
    im, d = new()
    d.rectangle((0, 0, W, 90), fill=PANEL)
    # the emblem of a public office: a small building
    d.polygon([(60, 58), (100, 26), (140, 58)], fill=PALE)
    for i in range(4):
        d.rectangle((66 + i * 20, 60, 76 + i * 20, 78), fill=PALE)
    bars(d, 170, 36, (260,), 16, 0, PALE)
    if sent:
        tick(d, W // 2, 330, 110)
        bars(d, W // 2 - 220, 480, (440, 300), 16, 34, PALE)
    else:
        for i in range(3):
            y = 140 + i * 130
            bars(d, 160, y, (200,), 12, 0, LINE)
            box(d, (160, y + 28, 1120, y + 96), CARD, 14, BLUE if i == fields else None, 3)
            if i < fields:
                bars(d, 190, y + 54, (380 - 70 * i,), 16, 0, PALE)
                tick(d, 1080, y + 62, 18)
        box(d, (820, 560, 1120, 640), BLUE if fields >= 3 else CARD, 40)
    im.save(OUT / f"{name}.png")


def welcome(name):
    im, d = new()
    d.rectangle((0, 0, W, 90), fill=PANEL)
    d.polygon([(60, 58), (100, 26), (140, 58)], fill=PALE)
    for i in range(4):
        d.rectangle((66 + i * 20, 60, 76 + i * 20, 78), fill=PALE)
    for i in range(6):
        x, y = 160 + (i % 3) * 330, 150 + (i // 3) * 230
        box(d, (x, y, x + 290, y + 190), CARD, 18)
        box(d, (x + 30, y + 30, x + 90, y + 90), BLUE if i == 1 else (52, 74, 116), 12)
        bars(d, x + 30, y + 120, (200, 140), 11, 24, LINE)
    im.save(OUT / f"{name}.png")


# ---------------------------------------------------------------- phone (middle strip)
def phone(name, kind, k=0):
    im, d = new()
    x0, x1 = PX0 + 18, PX1 - 18
    d.rectangle((PX0, 0, PX1, 70), fill=PANEL)
    box(d, (PX0 + 120, 26, PX1 - 120, 40), CARD, 7)
    if kind == "review":           # a request for review: the draft, and approve
        if k >= 1:
            box(d, (x0, 110, x1, 420), CARD, 18)
            doc_icon(d, x0 + 22, 132, 1.3)
            bars(d, x0 + 22, 210, (220, 240, 180, 230, 140), 11, 34, PALE)
            if k == 1:
                box(d, (x0, 460, x0 + 135, 530), (40, 50, 72), 35)
                box(d, (x1 - 135, 460, x1, 530), GREEN, 35)
            else:
                box(d, (x0, 460, x1, 530), (16, 60, 44), 35, GREEN, 3)
                tick(d, (x0 + x1) // 2, 495, 22)
            if k == 1:
                clock(d, x1 - 40, 150, 20)
    elif kind == "chat":            # support: messages back and forth
        for i in range(k):
            y = 100 + i * 120
            right = i % 2 == 0
            bx = (x1 - 210, y, x1, y + 90) if right else (x0, y, x0 + 230, y + 90)
            box(d, bx, (40, 70, 120) if right else CARD, 20)
            bars(d, bx[0] + 20, y + 24, (150, 100), 11, 26, PALE)
        box(d, (x0, 640, x1, 690), CARD, 25)
    elif kind == "request":         # a request is sent
        box(d, (x1 - 230, 120, x1, 230), (40, 70, 120), 20)
        bars(d, x1 - 210, 146, (170, 120), 11, 28, PALE)
        if k >= 1:
            tick(d, x1 - 20, 250, 16)
        if k >= 2:
            box(d, (x0, 290, x0 + 240, 420), CARD, 20)
            bars(d, x0 + 20, 316, (180, 200, 120), 11, 28, PALE)
        box(d, (x0, 640, x1, 690), CARD, 25)
    elif kind == "kpi":
        box(d, (x0, 110, x1, 330), CARD, 18)
        box(d, (x0 + 22, 140, x0 + 22 + 220 * k, 190), GREEN, 10)
        bars(d, x0 + 22, 220, (200, 150), 11, 30, PALE)
    im.save(OUT / f"{name}.png")


def access(name, ok=False):
    """Access at a reception kiosk: a staff badge is read, then access is given."""
    im, d = new()
    d.rectangle((0, 0, W, 90), fill=PANEL)
    bars(d, 60, 36, (260,), 16, 0, PALE)
    box(d, (440, 150, 840, 560), CARD, 26, GREEN if ok else BLUE, 4)
    box(d, (560, 190, 720, 230), (40, 50, 72), 12)
    d.ellipse((585, 260, 695, 370), fill=(52, 74, 116))
    bars(d, 520, 400, (240, 170), 16, 36, PALE)
    if ok:
        tick(d, 840, 560, 56)
    else:
        for r in (40, 64, 88):
            d.arc((640 - r, 610 - r, 640 + r, 610 + r), 200, 340, fill=BLUE, width=6)
    im.save(OUT / f"{name}.png")


def blank(name):
    new()[0].save(OUT / f"{name}.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    blank("off")
    access("access_0")
    access("access_1", True)
    for s, a, c in ((0, 0, None), (1, 0, None), (2, 0, None), (3, 0, None), (3, 1, None), (3, 2, None), (3, 3, None), (3, 4, None), (3, 5, None), (3, 5, "review"), (3, 5, "ok")):
        assistant(f"asst_s{s}_a{a}_{c or 'none'}", s, a, c)
    for a, c in ((0, None), (1, None), (2, None), (3, None), (4, None), (5, None), (5, "review"), (5, "ok")):
        assistant(f"draft_a{a}_{c or 'none'}", 0, a, c)
    for n in range(5):
        steps(f"steps_{n}", n)
    for i in range(9):
        dashboard(f"dash_{i}", i / 8, i == 8)
    welcome("form_welcome")
    for n in range(4):
        form(f"form_{n}", n)
    form("form_sent", 3, True)
    for k in range(3):
        phone(f"phone_review_{k}", "review", k)
    for k in range(5):
        phone(f"phone_chat_{k}", "chat", k)
    for k in range(3):
        phone(f"phone_request_{k}", "request", k)
    for k in range(5):
        phone(f"phone_kpi_{k}", "kpi", k / 4)
    print("screens done", len(list(OUT.glob("*.png"))))


main()
