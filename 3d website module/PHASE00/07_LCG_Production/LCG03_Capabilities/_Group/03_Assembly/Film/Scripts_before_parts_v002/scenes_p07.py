"""P07-C01, C02: technology insights. Four perspectives as four small working models, then each one close up."""
from scenes_p10 import *


def flow(names, step=118, w=100, chip=1):
    """Stations on one rail. Returns the root, the lamps and the chip that belongs in the AI station."""
    e = empty("flow")
    n = len(names)
    L = step * n + 20
    join("rail", [(prism_me(rr(L, 120, 10), 10, M("shell"), 1.6), (0, 0, 0)), (box_me(L - 20, 3, 2.4, M("alu"), .5), (0, 46, 10))], e)
    ls = []
    for i, s in enumerate(names):
        x = (i - (n - 1) / 2) * step
        join("st", [(prism_me(rr(w, 72, 5), 8, M("graphite"), 1.2), (0, 6, 10))] + ([(prism_me(rr(66, 66, 3), 1.2, M("black"), .2), (0, 6, 18))] if i == chip else []), e, (x, 0, 0))
        size = min(13, w * 1.2 / max(6, len(s)))
        lb = empty("lb", e, (x, -74, 1), (62, 0, 0))
        obj("p", box_me(w, 22, 1.4, M("black"), .3), None, lb, (0, 11, 0))
        text(s, size, M("ink"), lb, (0, 11, 1.5))
        ls.append(lamp(w, 1.6, 1.6, e, (x, -34, 18), COOL))
    return e, ls, [(i - (n - 1) / 2) * step for i in range(n)]


def mini(o, at, k):
    o.scale = (k, k, k)
    put(o, at)


def s06():
    """The computer seen from above: one processor in the middle, four subjects round it."""
    studio()
    obj("board", prism_me(rr(900, 640, 16), 6, M("pcb"), 1.2))
    chip = package(150, "AI")
    put(chip, (0, 10, 6))
    mem = [(box_me(34, 46, 4, M("black"), .6), (s * 112, -58 + i * 56, 6)) for s in (-1, 1) for i in range(3)]
    join("mem", mem + [(cyl_me(5, 11, M("alu"), 24), (-60 + i * 15, y, 6)) for i in range(9) for y in (-118, 138)] + [(box_me(11, 6, 3, M("black"), .3), (-420 + i * 22, y, 6)) for i in range(39) for y in (-306, 306)])
    spots = ((-290, 190), (290, 190), (290, -170), (-290, -170))
    f, fl, fx = flow(("INPUT", "AI", "REVIEW", "OUTPUT"), 112, 98)
    mini(f, (*spots[0], 6), .56)
    c = package(60, "AI", f)
    put(c, (fx[1], 6, 19))
    r, slot, H = rack(3)
    r2 = empty("r2")
    r.parent = r2
    g = filled(r, slot, ("CLOUD", None, "DATA"))
    b = blade("QA LEAD")
    for q in [x[0] for x in g] + [b[0]]:
        q.parent = r2
    put(b[0], (0, -110, slot[1]))
    mini(r2, (spots[1][0], spots[1][1] - 70, 6), .62)
    r3 = empty("r3")
    r, slot, H = rack(4)
    r.parent = r3
    g3 = filled(r, slot, ("COMPUTE", "STORAGE", "NETWORK", "BACKUP"))
    for q in g3:
        q[0].parent = r3
    p, pic = panel("map2", 260, 186, 2.4)
    p.parent = r3
    put(p, (290, 20, 0), (0, 0, -12))
    mini(r3, (spots[2][0] - 70, spots[2][1] - 50, 6), .5)
    tray = empty("tray")
    for i in range(4):
        obj("s", sheet_me(110, 142, picture(f"plan{i}", 0, .7)), None, tray, (-105 + i * 70, (i % 2) * 12, 4 + i * .8), (0, 0, 6 - i * 4))
    obj("tp", prism_me(rr(400, 190, 8), 3, M("shell"), .8), None, tray)
    mini(tray, (*spots[3], 6), .75)
    ways = []
    for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        for k in range(4):
            y0 = 10 + sy * (30 + k * 7)
            ways.append(wire("w", [(sx * 76, y0, 6.6), (sx * (150 + k * 6), y0, 6.6), (sx * (150 + k * 6), sy * (96 + k * 6), 6.6), (sx * 200, sy * (96 + k * 6), 6.6)], .9, glow()))
    three((0, 0, 40), 1000, 1.4)
    K.ANCHORS = [(x, y, 90) for x, y in spots]
    cam = view((0, (0, 10, 10), 700, -30, 38), (4.5, (0, 0, 20), 1500, -14, 42), (7.4, (0, -20, 30), 1880, 0, 37), (10, (0, -20, 30), 1900, 4, 37))

    def pose(t):
        cam(t)
        for i, w in enumerate(ways):
            a = 1.4 + (i // 4) * .7 + (i % 4) * .08
            run(w, ss(a, a + 1, t), 0, .9)
        for i, l in enumerate(fl):
            show(l, ss(2 + i * .2, 2.4 + i * .2, t))
        wake(g + g3, t, 2.4, .1)
    return pose


def s07A():
    """The workflow is laid out first. Only then does the model take its place in it."""
    studio()
    names = ("INPUT", "AI", "DECISION", "HUMAN REVIEW", "OUTPUT")
    e, ls, xs = flow(names, 128, 114)
    chip = package(62, "AI")
    c = printed("req2", 84, 52, "ans2")
    ask = printed("sample3", 84, 52)
    ring = lamp(114, 1.6, 1.6, e, (xs[3], 43, 18), AMBER)
    three((0, 0, 40), 620, 1.5)
    cam = view((0, (0, 0, 20), 1150, -26, 34), (4, (-40, 0, 30), 900, -14, 28), (8, (60, 0, 35), 960, 8, 25), (12, (60, 0, 35), 980, 14, 25), k=1.15, dx=20)

    def pose(t):
        cam(t)
        for i, l in enumerate(ls):
            on = ss(.8 + i * .35, 1.1 + i * .35, t)
            show(l, on if i != 1 else on * (.4 + .3 * math.sin(t * 6)) * (1 - ss(5, 5.2, t)) + ss(5, 5.3, t), AMBER if i == 1 and t < 5 else COOL)
        put(chip, (xs[1], 6, key(t, (3.2, 260), (5, 19.2))))
        hide(chip, t < 3.2)
        x = key(t, (5.4, xs[0]), (6.4, xs[1]), (6.9, xs[1]), (7.7, xs[2]), (8.1, xs[2]), (8.9, xs[3]), (9.7, xs[3]), (10.5, xs[4]))
        put(c, (x, 6, 62), (56 + 180 * ss(6.5, 7.2, t), 0, 0))
        hide(c, t < 1.8)
        hide(ask)
        show(ring, ss(8.8, 9.1, t), MINT if t > 9.5 else AMBER)
    return pose


def s07B():
    """The specialist waits until the four points of the role are defined, and then fits."""
    studio()
    r, slot, H = rack(3)
    team = filled(r, slot, ("DATA ENGINEER", None, "QA LEAD"), (-150, 60, 0))
    b = blade("CONSULTANT")
    p, pic = panel("spec0", 300, 210, 2.6)
    put(p, (190, 0, 0), (0, 0, -8))
    s = [pic] + [tint(obj("pic", sheet_me(300, 210, picture(f"spec{i}", 2.6)), None, pic.parent, (0, 0, .15 + i * .05)), WHITE, 0) for i in range(1, 5)]
    edge = [lamp(2, 1.4, 40, None, (-150 + q * 133, 49, slot[1] + 2), AMBER, 1) for q in (-1, 1)]
    three((20, 20, 110), 640, 1.5)
    cam = view((0, (20, 0, 110), 1180, -20, 18), (4, (20, 0, 115), 1080, -8, 14), (9, (0, 10, 110), 1050, 12, 13), k=1.2, dx=25)

    def pose(t):
        cam(t)
        n = sum(t > a for a in (1.6, 2.5, 3.4, 4.3))
        for i, q in enumerate(s):
            show(q, 1 if i == n else 0)
        put(b[0], key(t, (.2, (-150, -260, slot[1])), (1.2, (-150, -180, slot[1])), (4.6, (-150, -180, slot[1])), (6.3, (-150, 60, slot[1]))))
        ok = t > 4.4
        for e in edge:
            show(e, 1, MINT if ok else AMBER)
        wake(team[:1] + [b] + team[1:], t, 6.3)
    return pose


def s07C():
    """A unit is replaced and the map is brought up to date with it."""
    studio()
    r, slot, H = rack(4)
    team = filled(r, slot, ("COMPUTE", None, "NETWORK", "BACKUP"), (-160, 60, 0))
    old, new = blade("STORAGE"), blade("STORAGE 2")
    p, pic = panel("map1", 320, 229, 2.6)
    put(p, (200, 0, 0), (0, 0, -8))
    up = tint(obj("pic", sheet_me(320, 229, picture("map2", 2.6)), None, pic.parent, (0, 0, .2)), WHITE, 0)
    line = tube("l", [(-34, 40, slot[1] + 10), (0, 0, slot[1] + 10), (20, -10, 130), (40, 4, 160)], 1.2, glow())
    three((20, 20, 120), 660, 1.5)
    cam = view((0, (-60, 20, 115), 1050, -24, 16), (4.5, (0, 10, 125), 1120, -6, 14), (9, (50, 10, 135), 1060, 10, 12), k=1.2, dx=30)

    def pose(t):
        cam(t)
        z = slot[1]
        put(old[0], key(t, (.6, (-160, 60, z)), (1.9, (-160, -210, z)), (3.2, (-1100, -260, 10))))
        hide(old[0], t > 3.2)
        put(new[0], key(t, (2.2, (-160, -330, 620)), (3.4, (-160, -220, z)), (4.9, (-160, 60, z))))
        hide(new[0], t < 2.2)
        wake(team, t, -1)
        show(old[1], 1 if t <= 3.2 else 0, AMBER)
        show(new[1], ss(4.9, 5.1, t))
        show(new[2], ss(4.9, 5.3, t) * .9)
        run(line, ss(5, 5.9, t), 0, .9, MINT)
        show(pic, 1 if t < 5.9 else 0)
        show(up, 1 if t >= 5.9 else 0)
    return pose


def s07D():
    """Four plans become one file before the award arrives."""
    studio()
    obj("tray", prism_me(rr(270, 350, 10), 6, M("shell"), 1.6))
    join("rims", [(box_me(5, 350, 20, M("alu"), 1.4), (s * 134, 0, 0)) for s in (-1, 1)] + [(box_me(270, 5, 20, M("alu"), 1.4), (0, 174, 0))])
    sh = [obj("s", sheet_me(232, 300, picture(f"plan{i}", 0, .7), 1.5)) for i in range(4)]
    label("BEFORE AWARD", 15, 160, None, (0, -190, 15))
    home = [(-330, 120, 30), (330, 150, 34), (-330, -130, 30), (330, -120, 34)]
    seal = empty("seal")
    teeth = [((34 + 2 * (i % 2)) * math.cos(i * math.pi / 40), (34 + 2 * (i % 2)) * math.sin(i * math.pi / 40)) for i in range(80)]
    obj("wafer", prism_me(teeth, 3, M("gold"), .5), None, seal)
    text("AWARD", 14, M("ink_dark"), seal, (0, 0, 3.1), thick=.3)
    three((0, 0, 20), 640, 1.2)
    cam = view((0, (0, 0, 10), 1350, -18, 50), (4.5, (0, 0, 10), 1050, -8, 44), (9, (10, -10, 10), 900, 14, 40))

    def pose(t):
        cam(t)
        for i, s in enumerate(sh):
            a = .9 + i * .8
            y = 42 - i * 28
            put(s, key(t, (a, home[i]), (a + .9, (0, y, 60)), (a + 1.4, (0, y * .7, 8 + i * 1.7))), (0, 0, key(t, (a, (-14, 12, 10, -12)[i]), (a + .9, 0))))
        put(seal, key(t, (5.4, (240, -200, 260)), (6.7, (66, -100, 60)), (7.2, (66, -100, 17))))
        hide(seal, t < 5.4)
    return pose
