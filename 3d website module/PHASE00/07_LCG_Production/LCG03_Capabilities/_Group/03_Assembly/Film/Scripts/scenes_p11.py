"""P11-C01, C02, C03: AI services. Papers people know go in, a checked result comes out, and a person stays in charge."""
from scenes_p07 import *


def s08():
    studio()
    docs = [upright(f, 116, 150, at=(x, y, 0), tz=a) for f, x, y, a in (("policy", -260, -60, 14), ("ticket", -60, -110, 4), ("form", 140, -120, -6))]
    r, slot, H = rack(5)
    put(r, (-60, 190, 0))
    sv = filled(r, slot, ("LOGS", "CONTROLS", "SOURCES", "AI MODEL", "AI SERVER"), (-60, 190, 0))
    p, pic = panel("result", 280, 185, 2.6)
    put(p, (270, 150, 0), (0, 0, -14))
    lines = [tube("l", pts, 1.5, glow()) for pts in ([(-260, -20, 3), (-250, 80, 3), (-160, 140, 3), (-130, 176, 3)], [(-60, -66, 3), (-60, 40, 3), (-60, 120, 3), (-60, 176, 3)], [(140, -76, 3), (120, 60, 3), (40, 140, 3), (10, 176, 3)])]
    back = tube("b", [(80, 200, 3), (150, 190, 3), (220, 176, 3), (262, 162, 3)], 1.5, glow())
    three((0, 60, 100), 760, 1.5)
    K.ANCHORS = [(-260, -60, 180), (-60, -110, 180), (140, -120, 180)]
    cam = view((0, (-140, -40, 90), 900, -28, 20), (4, (0, 40, 100), 1300, -10, 22), (7.5, (20, 40, 95), 1450, 4, 20), (10, (20, 40, 95), 1470, 6, 20), k=1.0, dx=20)

    def pose(t):
        cam(t)
        for i, l in enumerate(lines):
            run(l, ss(1.4 + i * .5, 2.6 + i * .5, t), 0, .9)
        wake(sv, t, 3.6)
        run(back, ss(4.6, 5.4, t), 0, .9, MINT)
        show(pic, ss(5.3, 5.9, t))
    return pose


def s09A():
    """The answer comes from an approved file and says which one. A closed file stays closed."""
    studio()
    archive((-180, 60, 0))
    label("APPROVED SOURCES", 17, 218, None, (-180, -64.6, 56), 30)
    names = ("PAYROLL", "SAFETY", "IT GUIDE", "LEAVE", "TRAVEL", "HR FILES")
    folders = []
    for i, n in enumerate(names):
        e = folder(n, i, n == "HR FILES")
        put(e, (-180, 150 - i * 36, 12))
        folders.append(e)
    sheet = empty("sheet", folders[3])
    obj("sb", box_me(150, 1, 194, M("white"), .2), None, sheet, (0, 0, -97))
    obj("sp", sheet_me(148, 192, picture("policy", 0, .6)), None, sheet, (0, -.7, 0), (90, 0, 0))
    lk, sk = lock(None, (-180 + 88, -38.6, 96))
    lk.scale = (.7,) * 3
    p, pic = panel("ask", 330, 220, 2.6)
    put(p, (200, 0, 0), (0, 0, -10))
    ans = tint(obj("pic", sheet_me(330, 220, picture("answer", 2.6)), None, pic.parent, (0, 0, .2)), WHITE, 0)
    line = tube("l", [(-110, 34, 240), (-40, 0, 262), (20, -10, 230), (44, -6, 200)], 1.5, glow())
    three((20, 40, 130), 720, 1.45)
    cam = view((0, (60, 20, 140), 1250, -16, 22), (4.5, (-20, 20, 150), 1180, -10, 24), (8, (50, 10, 150), 1150, 6, 16), (12, (70, 10, 150), 1120, 10, 15), k=1.18, dx=10)

    def pose(t):
        cam(t)
        up = key(t, (3, 0), (4.8, 1), (9.6, 1), (11, .55))
        put(sheet, (0, 6.2, 70 + 145 * up))
        run(line, ss(4.9, 6, t), 0, .9, MINT)
        show(pic, 1 if t < 6 else 0)
        show(ans, 1 if t >= 6 else 0)
    return pose


def s09B():
    """Tickets are read, sorted into the right team's tray, and a person approves."""
    studio()
    join("base", [(m, (a - 150, b, c), *t) for m, (a, b, c), *t in deck_me(330, 150, 8, 10)] + [(m, (a - 70, b, c), *t) for m, (a, b, c), *t in socket_me(100, 5.6)])
    chip = package(100, "AI")
    put(chip, (-70, 0, 8))
    trays, lamps = [], []
    for i, n in enumerate(("IT", "BILLING", "FACILITIES")):
        y = 170 - i * 170
        letter_tray(176, 130, 20, at=(220, y, 0))
        label(n, 15, 130, None, (220, y - 70, 17))
        trays.append((220, y, 0))
        lamps.append(lamp(130, 1.6, 2, None, (220, y - 72, 0), MINT))
    cards = [printed(f"tk{i}", 126, 78) for i in (1, 2, 3)]
    ways = [wire("w", [(-20, (1 - i) * 14, 9), (50, (1 - i) * 14, 1.4), (90, (1 - i) * 90, 1.4), (134, (1 - i) * 170, 1.4)], 1.2, glow()) for i in range(3)]
    cap, ring = approve_button(-150, -166)
    label("SERVICE MANAGER", 13, 170, None, (-150, -220, 14))
    three((40, 0, 40), 760, 1.4)
    cam = view((0, (-60, 0, 30), 1250, -20, 40), (4, (40, 0, 30), 1300, -8, 40), (9, (50, -20, 30), 1280, 8, 38))

    def pose(t):
        cam(t)
        for i, c in enumerate(cards):
            a = .3 + i * 1.5
            tx, ty, _ = trays[i]
            put(c, key(t, (a, (-420, 0, 80)), (a + 1.1, (-70, 0, 70)), (a + 1.7, (-70, 0, 70)), (a + 2.9, (tx, ty, 44))), (46, 0, 0))
            run(ways[i], ss(a + 1.4, a + 2.2, t), 0, .9)
            show(lamps[i], ss(7.1, 7.4, t) * .9 + .3 * ss(a + 2.9, a + 3.1, t) * (1 - ss(7.1, 7.4, t)))
        d = key(t, (6.3, 0), (6.8, 1), (7, 1), (7.4, 0))
        put(cap, (-150, -166, 9 - 5 * d))
        show(ring, 1, MINT if t > 6.8 else AMBER)
    return pose


def s09C():
    """A paper form is scanned, its fields appear, a person settles the doubtful one."""
    studio()
    _, lid = scanner((-190, 20, 0))
    pg = obj("page", sheet_me(212, 274, picture("form", 0, .6), .5), None, None, (-190, 20, 44.7))
    bar = tint(obj("bar", box_me(226, 5, 1, glow("F_scan", 9), .3)), (.85, .95, 1), 1)
    p, pic = panel("fields0", 320, 227, 2.6)
    put(p, (190, 40, 0), (0, 0, -10))
    st = [pic] + [tint(obj("pic", sheet_me(320, 227, picture(f"fields{i}", 2.6)), None, pic.parent, (0, 0, .15 + i * .05)), WHITE, 0) for i in (1, 2)]
    line = tube("l", [(-54, 40, 24), (0, 20, 6), (90, 60, 4), (180, 52, 6)], 2.4, M("cable"))
    k = lamp(100, 5, 1.6, None, (0, 0, 0), COOL)
    k.hide_render = True
    three((0, 20, 90), 720, 1.4)
    cam = view((0, (-120, 20, 60), 1050, -24, 40), (4, (10, 20, 90), 1180, -10, 32), (9, (60, 20, 110), 1080, 8, 22), k=1.16, dx=25)

    def pose(t):
        cam(t)
        put(lid, turn=(-key(t, (.2, 100), (.6, 100)), 0, 0))
        y = key(t, (1, 150), (3.6, -110))
        put(bar, (-190, y, 46))
        show(bar, ss(.8, 1, t) * (1 - ss(3.6, 3.9, t)))
        n = 0 if t < 3.8 else 1 if t < 6.6 else 2
        for i, s in enumerate(st):
            show(s, 1 if i == n else 0)
    return pose


def s10A():
    """The decision is written down in five parts before anything is built."""
    studio()
    decision_board()
    rows = (("USER", "Claims analyst"), ("TASK", "Check one claim"), ("SOURCE", "Policy library"), ("RISK", "A person approves"), ("OUTCOME", "Shorter cycle time"))
    tiles = []
    for i, (a, b) in enumerate(rows):
        tiles.append(decision_tile(a, b))
    three((0, 0, 20), 660, 1.2)
    cam = view((0, (0, 0, 20), 1300, -22, 44), (5, (0, 0, 20), 1080, -8, 46), (11, (0, 0, 15), 1000, 10, 46))

    def pose(t):
        cam(t)
        for i, (e, l) in enumerate(tiles):
            a = .7 + i * 1.1
            y = 122 - i * 61
            put(e, key(t, (a, (460, y - 60, 190)), (a + 1, (0, y, 60)), (a + 1.4, (0, y, 8.5))), (0, key(t, (a, 24), (a + 1, 0)), 0))
            hide(e, t < a)
            if t >= a:
                show(l, ss(a + 1.4, a + 1.7, t))
    return pose


def s10B():
    """Real samples run through the prototype twice: one result is wrong, it is corrected, and all pass."""
    studio()
    test_bench()
    chip = package(110, "TEST")
    put(chip, (0, -80, 8))
    lamps, ways = [], []
    for i in range(4):
        x = -270 + i * 180
        c = printed(f"sample{i}", 150, 93)
        put(c, (x, 92, 62), (68, 0, 0))
        lamps.append(lamp(130, 5, 3, None, (x, 46, 9), MINT))
        ways.append(wire("w", [(x, 40, 8.8), (x, 2 + 0 * i, 8.8), ((-24 + i * 16), 2, 8.8), ((-24 + i * 16), -26, 8.8)], 1.2, glow()))
    label("REPRESENTATIVE SAMPLES", 14, 250, None, (0, -171, 14))
    three((0, 20, 50), 760, 1.4)
    cam = view((0, (-60, 20, 45), 1200, -20, 30), (4, (0, 20, 45), 1120, -4, 28), (8, (20, 20, 45), 1080, 10, 27), k=1.12, dx=30)

    def pose(t):
        cam(t)
        for i in range(4):
            a, b = .8 + i * .45, 4.7 + i * .3
            run(ways[i], ss(a, a + .5, t) if t < 4.4 else ss(b, b + .4, t), 0, .9)
            bad = i == 1
            if t < 4.4:
                show(lamps[i], ss(a + .5, a + .7, t), AMBER if bad else MINT)
            else:
                show(lamps[i], ss(b + .4, b + .6, t), MINT)
    return pose


def s10C():
    """Cables join the AI to approved systems. The protected one opens only with permission."""
    studio()
    r, slot, H = rack(1)
    put(r, (0, 170, 0))
    hub = filled(r, slot, ("AI SERVICE",), (0, 170, 0))
    boxes, cables, lamps = [], [], []
    for i, n in enumerate(("CRM", "ERP", "HR")):
        x = -270 + i * 270
        system_box(n, (x, -110, 0), i == 2)
        lamps.append(lamp(150, 2, 2.4, None, (x, -186.4, 6), MINT))
        cables.append(tube("c", [(-60 + i * 60, 160, 30), (-60 + i * 60, 120, 16), (x * .7, 74, 7), (x, 40, 12), (x, -5, 24)], 4.6, M("cable_blue")))
        boxes.append(tube("g", [(-60 + i * 60, 160, 36), (-60 + i * 60, 120, 22), (x * .7, 74, 12.4), (x, 40, 17.4), (x, -5, 29.4)], 1.3, glow()))
    e, sh = lock(None, (270, -82, 70))
    e.scale = (1.5,) * 3
    three((0, 0, 60), 820, 1.5)
    cam = view((0, (-60, 20, 40), 1350, -20, 34), (4, (0, 0, 45), 1350, -6, 34), (8, (40, -10, 50), 1280, 10, 32), k=1.12, dx=30)

    def pose(t):
        cam(t)
        wake(hub, t, .2)
        for i in range(3):
            a = (.7, 1.6, 4.6)[i]
            cables[i].data.bevel_factor_end = max(.001, ss(a, a + 1.1, t))
            cables[i].hide_render = t < a
            run(boxes[i], ss(a + 1.1, a + 1.8, t), 0, .9)
            v = ss(a + 1.6, a + 1.9, t)
            show(lamps[i], v if i < 2 else max(v, .8), MINT if i < 2 or v > .5 else AMBER)
        a = math.radians(65 * ss(4.2, 4.7, t))
        put(sh, (13 * math.cos(a) - 13, 13 * math.sin(a), 13 * ss(3.8, 4.3, t)), (0, 0, math.degrees(a)))
    return pose


def s10D():
    studio()
    p, pic = panel("dash1", 460, 264, 2.6)
    up = tint(obj("pic", sheet_me(460, 264, picture("dash2", 2.6)), None, pic.parent, (0, 0, .2)), WHITE, 0)
    r, slot, H = rack(4)
    g = filled(r, slot, ("AI SERVICE", "SOURCES", "CONTROLS", "LOGS"), (-420, 170, 0))
    knob, ring = dial(210, -112)
    put(label("REVIEW AND IMPROVE", 13, 200, None, feet=False), (210, -178, 7.6), (28, 0, 0))
    three((-20, 60, 160), 820, 1.4)
    cam = view((0, (-60, 20, 160), 1350, -22, 14), (4, (0, 10, 165), 1250, -8, 13), (8, (10, 0, 165), 1180, 8, 13), (12, (0, 0, 165), 2300, 14, 20), k=1.05, dx=0)

    def pose(t):
        cam(t)
        wake(g, t, -1)
        put(knob, turn=(0, 0, -key(t, (2.2, 0), (4, 120))))
        show(pic, 1 if t < 3.9 else 0)
        show(up, 1 if t >= 3.9 else 0)
        show(ring, 1, MINT if t > 3.9 else COOL)
    return pose
