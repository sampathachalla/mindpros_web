"""P10-C01, C02, C03: staff augmentation. A team is a cabinet, a person is a blade with their role on it."""
from props import *
import kit as K


def orb(aim, dist, az, el):
    a, e = math.radians(az), math.radians(el)
    return (aim[0] + dist * math.cos(e) * math.sin(a), aim[1] - dist * math.cos(e) * math.cos(a), aim[2] + dist * math.sin(e))


def view(*keys, fov=26, stop=7, k=1, dx=0):
    """keys: (t, aim, distance, degrees to the right, degrees up)"""
    return camera([(t, orb((a[0] + dx, a[1], a[2]), d * k, az, el), (a[0] + dx, a[1], a[2]), fov, stop) for t, a, d, az, el in keys])


def filled(r, slot, roles, at=(0, 0, 0)):
    out = []
    put(r, at)
    for z, role in zip(slot, roles):
        if role is not None:
            b, led, bar = blade(role)
            put(b, (at[0], at[1], at[2] + z))
            out.append((b, led, bar))
    return out


def wake(items, t, a, step=.15, k=.9):
    for i, (_, led, bar) in enumerate(items):
        v = ss(a + i * step, a + .4 + i * step, t)
        show(led, .1 + .9 * v)
        show(bar, v * k, COOL)


def s03():
    studio()
    r, slot, H = rack(4)
    team = filled(r, slot, ("DATA ENGINEER", None, "QA LEAD", "PROJECT MANAGER"), (0, 0, 0))
    new = blade("CLOUD ENGINEER")
    one = blade("SPECIALIST")
    put(one[0], (-330, -40, 20), (0, 0, 14))
    join("stand", [(box_me(200, 240, 18, M("shell"), 2), (0, 110, 0))], None, (-330, -40, 0), (0, 0, 14))
    big, bs, BH = rack(8)
    prog = filled(big, bs, ("CLOUD", "DATA", "SECURITY", "QA", "PMO", "CLOUD", "DATA", "SECURITY"), (350, 160, 0))
    lab = [label(s, 21, w, None, p) for s, w, p in (("INDIVIDUAL", 180, (-330, -120, 20)), ("TEAM", 100, (0, -60, 20)), ("PROGRAM", 160, (350, 100, 20)))]
    three((20, 60, 150), 760, 1.7)
    K.ANCHORS = [(-330, -60, 80), (0, 0, 240), (350, 160, 420)]
    cam = view((0, (0, 0, 120), 1050, -34, 16), (4.5, (0, -20, 115), 980, -14, 13), (7.4, (20, 0, 150), 1720, 6, 15), (10, (20, 0, 150), 1760, 9, 15))

    def pose(t):
        cam(t)
        put(new[0], key(t, (.8, (-40, -420, slot[1] + 60)), (2.6, (0, -260, slot[1])), (4.4, (0, 0, slot[1]))))
        wake(team[:1] + [new] + team[1:], t, 4.4)
        wake([one], t, 6.4)
        wake(prog, t, 6.4, .1)
    return pose


def s04A():
    studio()
    dock = join("dock", [(prism_me(rr(290, 380, 8), 16, M("shell"), 2), (0, 165, 0)), (box_me(8, 340, 30, M("alu"), 1.4), (-128, 165, 14)), (box_me(8, 340, 30, M("alu"), 1.4), (128, 165, 14)), (box_me(256, 16, 44, M("shell"), 2), (0, 345, 14))])
    b = blade("CLOUD SPECIALIST", size=13)
    checks = []
    for i, n in enumerate(("ROLE", "TOOLS", "TEAM")):
        e = label(n, 13, 74, None, (-86 + i * 86, -34, 14))
        checks.append(lamp(74, 1.6, 2, None, (-86 + i * 86, -34, 0), MINT))
    three((0, 100, 40), 520, 1.5)
    card((0, 160, 560), (0, 160, 0), (300, 300), 3)
    cam = view((0, (0, 120, 70), 1000, -42, 34), (3.4, (0, 110, 50), 900, -30, 28), (7.5, (0, 90, 40), 840, -4, 22), (12, (0, 90, 40), 860, 18, 22))

    def pose(t):
        cam(t)
        put(b[0], key(t, (.4, (0, -60, 250)), (3.2, (0, -40, 150)), (4.4, (0, -40, 60)), (5.6, (0, -40, 18)), (6.8, (0, 0, 18))), (0, 0, key(t, (.4, -24), (3.2, 0))))
        for i, c in enumerate(checks):
            show(c, ss(6.9 + i * .6, 7.2 + i * .6, t))
        show(b[1], ss(6.8, 7.1, t))
        show(b[2], ss(7, 7.6, t) * .9)
    return pose


def s04B():
    studio()
    r, slot, H = rack(4)
    pod = [blade(n) for n in ("ENGINEERING", "DATA", "QA", "PROJECT LEAD")]
    label("ONE PROJECT POD", 14, 176, None, (0, -40, 14))
    three((0, 60, 110), 560, 1.6)
    cam = view((0, (0, 40, 120), 1250, -30, 24), (4, (0, 0, 115), 1150, -14, 18), (9, (0, 0, 110), 980, 16, 13))
    start = ((-330, -240, 30), (300, -300, 40), (-280, -260, 220), (300, -230, 230))

    def pose(t):
        cam(t)
        for i, (b, led, bar) in enumerate(pod):
            a = .3 + i * .45
            z = slot[i]
            put(b, key(t, (a, start[i]), (a + 1.6, (0, -270 - i * 12, z)), (a + 1.8, (0, -262, z)), (a + 3.3, (0, 0, z))), (0, 0, key(t, (a, -26 if i % 2 == 0 else 26), (a + 1.6, 0))))
        wake(pod, t, 5, .2)
    return pose


def s04C():
    studio()
    rows = []
    for i, n in enumerate(("CLOUD", "DATA", "SECURITY", "QA", "PMO")):
        r, slot, H = rack(7)
        x = -620 + i * 310
        rows.append(filled(r, slot, (n,) * 7, (x, 0, 0)))
        label(n, 22, 170, None, (x, -34, 21))
    lead = [lamp(270, 2, 2.4, None, (-620 + i * 310, -34, 2), COOL) for i in range(5)]
    three((0, 60, 170), 1300, 1.5)
    cam = view((0, (-420, 0, 170), 1350, -38, 9), (4.5, (-80, 0, 175), 1900, -20, 12), (9, (20, 0, 170), 2450, 4, 13), fov=27, k=1.1, dx=60)

    def pose(t):
        cam(t)
        for i, g in enumerate(rows):
            wake(g, t, .8 + i * .9, .08)
            show(lead[i], ss(.8 + i * .9, 1.3 + i * .9, t))
    return pose


def s05A():
    studio()
    r, slot, H = rack(3)
    filled(r, slot, ("DATA ENGINEER", None, "QA LEAD"), (-150, 60, 0))
    edge = [lamp(2, 1.4, 40, None, (-150 + s * 133, 49, slot[1] + 2), AMBER, 1) for s in (-1, 1)]
    label("OPEN ROLE", 14, 120, None, (-150, 74, slot[1] + 22))
    p, pic = panel("role", 300, 200, 2.6)
    put(p, (190, 0, 0), (0, 0, -10))
    line = tube("l", [(-22, 40, slot[1] + 10), (4, 0, slot[1] + 4), (24, -10, 130), (44, 4, 160)], 1.2, glow())
    wipe = obj("cover", box_me(296, .5, 172, M("black"), 0), None, p, (0, -1.6, 58))
    three((20, 20, 120), 640, 1.5)
    cam = view((0, (-150, 40, 90), 820, -26, 16), (3.4, (-80, 30, 100), 900, -10, 14), (6.5, (40, 20, 125), 1000, 10, 11), (11, (50, 20, 128), 960, 14, 11), k=1.2, dx=20)

    def pose(t):
        cam(t)
        for e in edge:
            show(e, .65 + .35 * math.sin(t * 4))
        run(line, ss(1.6, 3, t), 0, .9)
        show(pic, ss(2.4, 3, t))
        # the rows are filled in one after another
        n = sum(ss(3 + i * .8, 3.35 + i * .8, t) for i in range(6)) / 6
        wipe.scale.z = max(.001, 1 - n)
    return pose


def s05B():
    studio()
    obj("bench", prism_me(rr(980, 420, 12), 18, M("shell"), 2), None, None, (0, 130, 0))
    names = ("EXPERIENCE", "PROBLEM SOLVING", "COMMUNICATION", "AVAILABILITY")
    cand, lamps = [], []
    for i in range(3):
        x = -320 + i * 320
        b = blade("CANDIDATE " + "ABC"[i])
        put(b[0], (x, 10, 24))
        cand.append(b)
        plate = empty("pl", None, (x, -34, 18.2))
        obj("p", box_me(274, 66, 2, M("matte"), .5), None, plate)
        ls = []
        for k, n in enumerate(names):
            text(n, 11.5, M("ink"), plate, (-60 + (k % 2) * 132 + 6, 12 - (k // 2) * 26, 2.1))
            ls.append(lamp(6, 6, 2, plate, (-129 + (k % 2) * 131, 12 - (k // 2) * 26, 2), MINT))
        lamps.append(ls)
    head = join("head", [(box_me(290, 14, 14, M("alu"), 2), (0, 0, 96)), (box_me(12, 14, 96, M("alu"), 2), (-139, 0, 0)), (box_me(12, 14, 96, M("alu"), 2), (139, 0, 0))])
    beam = lamp(250, 3, 2, head, (0, 0, 93.6), COOL, 1)
    three((0, 60, 50), 960, 1.6)
    cam = view((0, (-240, 20, 45), 950, -18, 26), (4, (0, 10, 45), 1350, 0, 27), (8, (60, 10, 45), 1420, 10, 26), k=1.12, dx=40)

    def pose(t):
        cam(t)
        put(head, (key(t, (.2, -320), (1.9, -320), (2.7, 0), (3.9, 0), (4.7, 320), (6, 320)), key(t, (.2, -10), (1.6, 290), (2.7, 290), (3.8, -10), (4.7, -10), (5.9, 290)), 18))
        for i, ls in enumerate(lamps):
            a = 1 + i * 2
            for k, l in enumerate(ls):
                bad = i == 1 and k in (1, 3)
                show(l, ss(a + k * .2, a + .2 + k * .2, t), AMBER if bad else MINT)
            good = ss(a + 1, a + 1.3, t)
            show(cand[i][1], good, AMBER if i == 1 else MINT)
            show(cand[i][2], good * (0 if i == 1 else .9), COOL)
            put(cand[i][0], (-320 + i * 320, 10, 24 + (26 * ss(6.1, 7, t) if i != 1 else 0)))
    return pose


def s05C():
    studio()
    pics = []
    for s, n in ((-1, 1), (1, 2)):
        b = blade("CANDIDATE " + "AB"[n - 1])
        x = s * 180
        join("st", [(box_me(260, 330, 14, M("shell"), 2), (0, 160, 0))], None, (x, 0, 0))
        put(b[0], (x, 0, 15))
        show(b[2], .9)
        p, pic = panel(f"profile{n}", 230, 194, 2.6, foot=False)
        put(p, (x, 130, 70))
        join("leg", [(box_me(12, 8, 80, M("alu"), 1.5), (q, 140, 14)) for q in (-90, 90)], None, (x, 0, 0))
        pics.append(pic)
    three((0, 80, 120), 700, 1.5)
    cam = view((0, (-180, 60, 120), 900, -16, 15), (3, (-60, 60, 130), 1050, -8, 15), (8, (10, 60, 130), 1180, 8, 14))

    def pose(t):
        cam(t)
        for i, p in enumerate(pics):
            show(p, ss(.4 + i * 1.6, 1.2 + i * 1.6, t))
    return pose


def s05D():
    studio()
    r, slot, H = rack(4)
    team = filled(r, slot, ("DATA ENGINEER", "CLOUD ENGINEER", "QA LEAD", "PROJECT MANAGER"), (-160, 60, 0))
    screens = []
    p, pic = panel("days0", 300, 216, 2.6)
    put(p, (190, 0, 0), (0, 0, -8))
    screens.append(pic)
    for i in (1, 2, 3):
        screens.append(tint(obj("pic", sheet_me(300, 216, picture(f"days{i}", 2.6)), None, pic.parent, (0, 0, .15 + i * .05)), WHITE, 0))
    line = tube("l", [(-34, 40, slot[1] + 10), (0, 0, slot[1] + 10), (20, -10, 130), (40, 4, 160)], 1.2, glow())
    three((20, 20, 120), 640, 1.5)
    cam = view((0, (-100, 40, 110), 960, -22, 13), (3, (10, 30, 120), 1080, -4, 12), (8, (30, 30, 125), 1030, 12, 11), k=1.2, dx=20)

    def pose(t):
        cam(t)
        wake(team, t, -1)
        n = sum(t > a for a in (1.8, 3.4, 5))
        for i, s in enumerate(screens):
            show(s, 1 if i == n else 0)
        u = (t * .8) % 1.3
        run(line, u, u - .3, .9, MINT)
    return pose
