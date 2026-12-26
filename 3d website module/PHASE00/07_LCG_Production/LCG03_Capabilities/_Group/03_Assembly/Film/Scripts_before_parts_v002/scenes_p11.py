"""P11-C01, C02, C03: AI services. Papers people know go in, a checked result comes out, and a person stays in charge."""
from scenes_p07 import *


def upright(file, w=150, h=194, at=(0, 0, 0), tz=0):
    """A sheet on a small stand, leaning back."""
    e = empty("up", None, at, (0, 0, tz))
    join("foot", [(prism_me(rr(w * .8, 70, 5), 6, M("shell"), 1.2), (0, 10, 0)), (box_me(w * .8, 5, 12, M("alu"), 1.2), (0, -14, 5))], e)
    s = empty("lean", e, (0, -8, 8 + h / 2 * .97), (76, 0, 0))
    obj("b", prism_me(rr(w + 4, h + 4, 3), 2, M("white"), .5, -2.1), None, s)
    obj("p", sheet_me(w, h, picture(file, 0, .6)), None, s, (0, 0, .1))
    return e


def lock(parent=None, at=(0, 0, 0)):
    e = empty("lock", parent, at)
    join("body", [(box_me(44, 16, 36, M("gold"), 4), (0, 0, 0)), (cyl_me(4.5, 17, M("black"), 24, .3, axis="y", at=(0, 0)), (0, 0, 20))], e)
    sh = tube("sh", [(-13, 0, 32), (-13, 0, 50), (-9, 0, 60), (0, 0, 64), (9, 0, 60), (13, 0, 50), (13, 0, 32)], 3.6, M("steel"), e)
    return e, sh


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
    box = join("archive", [(box_me(300, 250, 8, M("shell"), 1.6), (0, 0, 0)), (box_me(8, 250, 120, M("shell"), 1.6), (-146, 0, 0)), (box_me(8, 250, 120, M("shell"), 1.6), (146, 0, 0)), (box_me(300, 8, 96, M("shell"), 1.6), (0, -121, 0)), (box_me(300, 8, 130, M("shell"), 1.6), (0, 121, 0))], None, (-180, 60, 0))
    label("APPROVED SOURCES", 17, 220, None, (-180, -66, 50))
    names = ("PAYROLL", "SAFETY", "IT GUIDE", "LEAVE", "TRAVEL", "HR FILES")
    folders = []
    for i, n in enumerate(names):
        e = empty("folder", None, (-180, 150 - i * 36, 12))
        obj("f", box_me(270, 5, 140, M("paper") if n != "HR FILES" else M("graphite"), .8), None, e)
        tx = -88 + (i % 3) * 88
        obj("tab", box_me(82, 5, 22, M("paper") if n != "HR FILES" else M("graphite"), .8), None, e, (tx, 0, 138))
        text(n, 13, M("ink_dark") if n != "HR FILES" else M("ink"), e, (tx, -2.6, 149), (90, 0, 0))
        folders.append(e)
    sheet = empty("sheet", folders[3])
    obj("sb", box_me(150, 1, 194, M("white"), .2), None, sheet, (0, 0, -97))
    obj("sp", sheet_me(148, 192, picture("policy", 0, .6)), None, sheet, (0, -.7, 0), (90, 0, 0))
    lk, sk = lock(None, (-180 + 88, -26, 140))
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
        put(sheet, (0, 5, 70 + 145 * up))
        run(line, ss(4.9, 6, t), 0, .9, MINT)
        show(pic, 1 if t < 6 else 0)
        show(ans, 1 if t >= 6 else 0)
    return pose


def s09B():
    """Tickets are read, sorted into the right team's tray, and a person approves."""
    studio()
    obj("base", prism_me(rr(330, 150, 10), 8, M("shell"), 1.6), None, None, (-150, 0, 0))
    chip = package(100, "AI")
    put(chip, (-70, 0, 8))
    trays, lamps = [], []
    for i, n in enumerate(("IT", "BILLING", "FACILITIES")):
        y = 170 - i * 170
        join("tray", [(prism_me(rr(170, 130, 8), 6, M("shell"), 1.4), (0, 0, 0)), (box_me(170, 5, 16, M("alu"), 1.2), (0, 62, 4)), (box_me(5, 126, 16, M("alu"), 1.2), (83, 0, 4))], None, (220, y, 0))
        label(n, 15, 130, None, (220, y - 68, 15))
        trays.append((220, y, 0))
        lamps.append(lamp(130, 1.6, 2, None, (220, y - 68, 0), MINT))
    cards = [printed(f"tk{i}", 126, 78) for i in (1, 2, 3)]
    ways = [wire("w", [(-20, (1 - i) * 14, 9), (50, (1 - i) * 14, 1.4), (90, (1 - i) * 90, 1.4), (134, (1 - i) * 170, 1.4)], 1.2, glow()) for i in range(3)]
    btn = join("button", [(cyl_me(34, 10, M("shell"), 64, 2), (0, 0, 0))], None, (-150, -170, 0))
    cap = join("cap", [(cyl_me(25, 9, M("alu"), 64, 2), (0, 0, 0))])
    text("APPROVE", 9, M("ink_dark"), cap, (0, 0, 9.1), thick=.2)
    ring = tint(obj("ring", cyl_me(29, 1.4, glow(), 64, .3), None, None, (-150, -170, 9.6)), AMBER, 1)
    label("SERVICE MANAGER", 13, 170, None, (-150, -216, 13))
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
        put(cap, (-150, -170, 11 - 5 * d))
        show(ring, 1, MINT if t > 6.8 else AMBER)
    return pose


def s09C():
    """A paper form is scanned, its fields appear, a person settles the doubtful one."""
    studio()
    join("scanner", [(prism_me(rr(270, 350, 14), 44, M("shell"), 4), (0, 0, 0)), (prism_me(rr(236, 308, 4), 1, M("black"), .3), (0, 0, 44)), (box_me(60, 3, 6, M("alu"), 1), (0, -175, 20))], None, (-190, 20, 0))
    lid = join("lid", [(prism_me(rr(270, 350, 14), 14, M("shell"), 3), (0, -175, 0)), (prism_me(rr(236, 308, 4), 1.4, M("white"), .3), (0, -175, -1.2))], None, (-190, 195, 47))
    pg = obj("page", sheet_me(212, 274, picture("form", 0, .6), .5), None, None, (-190, 20, 45.6))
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
        put(bar, (-190, y, 47))
        show(bar, ss(.8, 1, t) * (1 - ss(3.6, 3.9, t)))
        n = 0 if t < 3.8 else 1 if t < 6.6 else 2
        for i, s in enumerate(st):
            show(s, 1 if i == n else 0)
    return pose


def s10A():
    """The decision is written down in five parts before anything is built."""
    studio()
    frame = join("frame", [(prism_me(rr(470, 330, 12), 8, M("shell"), 2), (0, 0, 0)), (box_me(470, 6, 16, M("alu"), 1.6), (0, 162, 0)), (box_me(470, 6, 16, M("alu"), 1.6), (0, -162, 0)), (box_me(6, 318, 16, M("alu"), 1.6), (-232, 0, 0)), (box_me(6, 318, 16, M("alu"), 1.6), (232, 0, 0))])
    rows = (("USER", "Claims analyst"), ("TASK", "Check one claim"), ("SOURCE", "Policy library"), ("RISK", "A person approves"), ("OUTCOME", "Shorter cycle time"))
    tiles = []
    for i, (a, b) in enumerate(rows):
        e = empty("tile")
        obj("t", prism_me(rr(440, 52, 5), 9, M("matte"), 1.4), None, e)
        obj("k", prism_me(rr(120, 44, 4), 1.2, M("black"), .3), None, e, (-156, 0, 8.8))
        text(a, 17, M("ink"), e, (-156, 0, 10.1))
        text(b, 21, M("ink"), e, (62, 0, 9.1), bold=False)
        l = lamp(4, 40, 1.6, e, (212, 0, 9), MINT)
        tiles.append((e, l))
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
    obj("base", prism_me(rr(760, 330, 12), 8, M("shell"), 2))
    chip = package(110, "TEST")
    put(chip, (0, -80, 8))
    lamps, ways = [], []
    for i in range(4):
        x = -270 + i * 180
        c = printed(f"sample{i}", 150, 93)
        put(c, (x, 92, 62), (68, 0, 0))
        join("st", [(box_me(120, 16, 14, M("alu"), 2), (0, 0, 0))], None, (x, 78, 8))
        lamps.append(lamp(130, 5, 5, None, (x, 44, 8), MINT))
        ways.append(wire("w", [(x, 40, 8.8), (x, 2 + 0 * i, 8.8), ((-24 + i * 16), 2, 8.8), ((-24 + i * 16), -26, 8.8)], 1.2, glow()))
    label("REPRESENTATIVE SAMPLES", 14, 250, None, (0, -168, 14))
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
        join("sys", [(prism_me(rr(190, 150, 10), 70, M("shell"), 3), (0, 0, 0)), (vent_me(150, 20, 34, 5, M("graphite")), (0, -75, 17))], None, (x, -110, 0))
        label(n, 28, 110, None, (x, -190, 44), 36)
        text(n, 40, M("ink"), None, (x, -112 if i < 2 else -156, 70.2))
        lamps.append(lamp(150, 2, 2.4, None, (x, -190, 6), MINT))
        join("sock", [(box_me(34, 10, 20, M("black"), 2), (0, 0, 0)), (box_me(24, 26, 13, M("alu"), 2), (0, 12, 3.5))], None, (x, -36, 14))
        cables.append(tube("c", [(-60 + i * 60, 160, 30), (-60 + i * 60, 120, 16), (x * .7, 60, 7), (x, 20, 14), (x, -14, 24)], 5, M("cable_blue")))
        boxes.append(tube("g", [(-60 + i * 60, 160, 36), (-60 + i * 60, 120, 22), (x * .7, 60, 13), (x, 20, 20), (x, -14, 30)], 1.3, glow()))
    e, sh = lock(None, (270, -85, 70))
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
        put(sh, (0, 0, 14 * ss(3.8, 4.3, t)), (0, 0, 50 * ss(4.2, 4.7, t)))
    return pose


def s10D():
    studio()
    p, pic = panel("dash1", 460, 264, 2.6)
    up = tint(obj("pic", sheet_me(460, 264, picture("dash2", 2.6)), None, pic.parent, (0, 0, .2)), WHITE, 0)
    r, slot, H = rack(4)
    g = filled(r, slot, ("AI SERVICE", "SOURCES", "CONTROLS", "LOGS"), (-420, 170, 0))
    knob = join("puck", [(cyl_me(32, 16, M("alu"), 72, 3), (0, 0, 0)), (box_me(2, 20, .6, M("black"), .1), (0, 16, 16))], None, (210, -120, 0))
    label("REVIEW AND IMPROVE", 13, 200, None, (210, -170, 13))
    ring = tint(obj("ring", cyl_me(36, 1.6, glow(), 72, .3), None, None, (210, -120, 0)), COOL, 1)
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
