"""P03-C02, the six capabilities. Every thing in them is known, and says what it stands for."""
from props import *


def arrive(p0, aim, far, mids, end=None, dur=10.7, fov=26, stop=7):
    """Comes in from above, makes its moves, and leaves upwards again (the camera's way in and out of a key)."""
    x, y, z = aim
    top = lambda k=1: (x + 6 * k, y - far * .42, z + far * .95)
    return camera([(0, top(), aim, fov + 2, stop + 2)] + [(t, p, a, fov, stop, *f) for t, p, a, *f in mids] + [(dur, top(-1), aim, fov + 2, stop + 2)])


def s02A():
    """A team in one cabinet with one open role. The wrong specialist is turned away, the matching one slides in and the team works."""
    studio()
    r, slot, H = rack(4)
    team = []
    for i, role in ((0, "DATA ENGINEER"), (1, "QA LEAD"), (3, "PROJECT MANAGER")):
        b, led, bar = blade(role)
        put(b, (0, 0, slot[i]))
        team.append(bar)
    zo = slot[2]
    open_ = label("OPEN: CLOUD ENGINEER", 15, 236, None, (0, 2, H + 15), 30)
    done = label("ROLE FILLED", 15, 236, None, (0, 2, H + 15), 30)
    no, noled, nobar = blade("SECURITY ENGINEER")
    yes, yesled, yesbar = blade("CLOUD ENGINEER")
    edge = [lamp(2, 1.4, 40, None, (s * 133, -11, zo + 2), AMBER, 1) for s in (-1, 1)]
    c = (0, 20, 110)
    three(c, 520, 1.5)
    card((-160, -560, 300), (0, -60, 110), (160, 420), 2.6)
    cam = arrive(None, (0, 60, 110), 1000, [(2.2, (-260, -790, 270), (0, -20, 112)), (6.5, (-170, -820, 240), (0, -40, 112)), (9, (190, -730, 220), (0, -10, 112)), (11, (240, -760, 230), (0, 0, 112))], dur=12.5)

    def pose(t):
        cam(t)
        put(no, key(t, (.6, (-420, -330, 60)), (2.3, (0, -260, zo)), (3.1, (0, -60, zo)), (3.7, (0, -60, zo)), (5.2, (-470, -200, 20))), (0, 0, key(t, (.6, -30), (2.3, 0), (3.9, 0), (5.2, -35))))
        put(yes, key(t, (3.6, (470, -330, 60)), (5.6, (0, -270, zo)), (6.1, (0, -250, zo)), (7.7, (0, 0, zo))), (0, 0, key(t, (3.6, 30), (5.6, 0))))
        hide(no, t > 5.3)
        hide(open_, t > 7.7)
        hide(done, t <= 7.7)
        ok = ss(7.6, 7.9, t)
        bad = ss(3, 3.15, t) * (1 - ss(3.7, 4, t))
        for e in edge:
            show(e, (.7 + .3 * math.sin(t * 5)) * (1 - ok) + ok, (1, mix(mix(.42, .05, bad), 1, ok), mix(.06, .03, bad)) if ok < .5 else MINT)
        show(yesled, .15 + .85 * ok, MINT)
        for i, b in enumerate([yesbar] + team):
            show(b, ss(7.8 + i * .18, 8.2 + i * .18, t) * .9)
        show(nobar, 0)
    return pose


def s02B():
    """Wireframe, then the board that is built from it, then the finished product with its app running, in one place."""
    studio()
    deck(446, 326, 3, 10, None)
    sheet = obj("blueprint", sheet_me(400, 275, picture("blueprint", 0, .7)), None, None, (0, 0, 3.3))
    board = empty("board")
    obj("pcb", piece("PCB_product"), None, board)
    chips = [(package(52, "CORE", board), (0, 8)), (package(34, "DATA", board), (-78, 20)), (package(34, "UI", board), (78, 20)), (package(28, "TEST", board), (-62, -42)), (package(28, "API", board), (62, -42))]
    paths = [((-26, 14), (-44, 14), (-44, 20), (-61, 20)), ((26, 14), (44, 14), (44, 20), (61, 20)), ((-12, -18), (-12, -42), (-48, -42)), ((12, -18), (12, -42), (48, -42)), ((-78, 3), (-78, -20), (-62, -28)), ((78, 3), (78, -20), (62, -28))]
    tr = [wire("t", [(x, y + d, 2) for x, y in p], .45, glow(), board) for p in paths for d in (-2, 0, 2)]
    lap, lid, pic = laptop()
    three((0, 0, 40), 460, 1.5)
    over = card((0, 250, 520), (0, 0, 0), (420, 160), 1.6)
    cam = arrive(None, (0, 25, 20), 1300, [(2.2, (-230, -560, 520), (0, 0, 10)), (4.8, (-120, -520, 380), (0, 0, 16)), (7.6, (190, -720, 300), (0, 10, 70)), (9.2, (230, -740, 290), (0, 20, 80))])

    def pose(t):
        cam(t)
        put(board, (0, 0, key(t, (2, 330), (3.3, 5))))
        hide(board, t < 2 or t > 7)
        for i, (c, (x, y)) in enumerate(chips):
            put(c, (x, y, key(t, (2.6 + i * .16, 170), (3.8 + i * .16, 1.8))))
        for i, w in enumerate(tr):
            if 2 <= t <= 7:
                run(w, ss(3.9 + i * .04, 4.9 + i * .04, t), 0, .9)
        put(lap, (0, 0, key(t, (5, 420), (6.7, 3.4))))
        hide(lap, t < 5)
        put(lid, turn=(-key(t, (6.6, 0), (8, 108)), 0, 0))
        if t >= 5:
            show(pic, ss(7.6, 8.4, t))
        over.data.energy = mix(1.6, 1.2, ss(6, 8, t))
    return pose


def s02C():
    """Requests go through the AI chip and come out answered. The one outside its limits goes to a person."""
    studio()
    al, ds = M("alu"), M("dark_steel")
    base = join("base", deck_me(716, 156, 8, 12) + [(box_me(690, 4, 4, al, .8), (0, s * 71, 7.6)) for s in (-1, 1)] + [(box_me(7, 9, 8, ds, .8), (x, s * 71, 7.6)) for x in range(-330, 331, 110) for s in (-1, 1)]
                + [(m, (a, b, c), *t) for m, (a, b, c), *t in socket_me(110, 5.6)])
    chip = package(110, "AI", base)
    put(chip, (0, 0, 8))
    ring = [lamp(116, 1.6, 1.6, None, (0, s * 60, 9)) for s in (-1, 1)] + [lamp(1.6, 116, 1.6, None, (s * 60, 0, 9)) for s in (-1, 1)]
    lab = [label("REQUEST", 13, 104, None, (-240, -77, 14)), label("ANSWERED", 13, 112, None, (240, -77, 14))]
    join("stand", deck_me(170, 120, 8) + [(box_me(140, 6, 9, M("alu"), 1.4), (0, -34, 7.6)), (box_me(136, 3, 4, M("rubber"), .6), (0, -29.4, 7.6))] + [(box_me(9, 5, 62, M("dark_steel"), 1.2), (x, 14, 7.6)) for x in (-44, 44)], None, (-70, 220, 0))
    lr = label("HUMAN REVIEW", 14, 156, None, (-70, 163, 15))
    rl = lamp(150, 1.6, 1.6, None, (-70, 163, 2), AMBER)
    cards = [printed(f"req{i}", 118, 73, f"ans{i}") for i in (1, 2, 3)]
    lines = [wire("p", [(-60 - 280, y, 8.6), (-60, y, 8.6)], .6, glow()) for y in (-30, 0, 30)]
    three((0, 40, 60), 560, 1.4)
    up = card((0, 0, 20), (0, 0, 100), (70, 70), 0, COOL)
    cam = arrive(None, (20, 40, 40), 1150, [(2.2, (-300, -760, 430), (-30, 0, 60)), (5, (-20, -800, 420), (70, 20, 60)), (7.6, (190, -760, 440), (110, 70, 62)), (9.2, (220, -770, 440), (115, 80, 62))])

    def pose(t):
        cam(t)
        heat = 0
        for i, c in enumerate(cards):
            a = .5 + i * 1.75
            if i < 2:
                e = 245 + (i - .5) * 2 * 0
                x, y, z = key(t, (a, (-420, 0, 74)), (a + 1.3, (0, 0, 74)), (a + 2.1, (0, 0, 74)), (a + 3.3, ((262, 0, 66), (134, 0, 66))[i]))
            else:
                x, y, z = key(t, (a, (-420, 0, 74)), (a + 1.3, (0, 0, 74)), (a + 2.3, (0, 0, 80)), (a + 3.7, (-70, 222, 92)))
            flip = 180 * ss(a + 1.35, a + 2.05, t)
            put(c, (x, y, z), (52 + flip, 0, 0))
            heat = max(heat, ss(a + 1.0, a + 1.3, t) * (1 - ss(a + 2.1, a + 2.6, t)))
        for r in ring:
            show(r, .15 + heat, COOL)
        up.data.energy = .5 * heat
        show(rl, ss(7, 7.5, t))
        for i, l in enumerate(lines):
            u = (t * .9 + i * .33) % 1.4
            run(l, u, u - .25, .7)
    return pose


def s02D():
    """Three workstreams run on one plan. The late one is found, gets help, and all arrive at launch together."""
    studio()
    deck(584, 300, 10, 12)
    names, ys = ("DESIGN", "BUILD", "VENDOR"), (78, 0, -78)
    X0, X1 = -170, 205
    cars, fill, pins = [], [], []
    for n, y in zip(names, ys):
        track_rail(X0, X1, y)
        text(n, 19, M("ink"), None, (-240, y, 10.1))
        fill.append(wire("f", [(X0, y, 12.6), (X1, y, 12.6)], 1.6, glow()))
        ps = []
        for k in range(1, 4):
            x = X0 + (X1 - X0) * k / 4
            obj("pin", piece("CAR_pin"), None, None, (x, y + 21, 10))
            text(f"M{k}", 11, M("ink"), None, (x, y + 33, 10.1))
            ps.append(tint(obj("pl", cyl_me(3.4, 1.4, glow(), 24, .2), None, None, (x, y + 21, 14.6)), MINT, 0))
        pins.append(ps)
        c = obj("car", piece("CAR_unit"))
        cars.append((c, lamp(24, 1.2, 3, c, (0, -12.9, 19.2), COOL, 1)))
    gate_unit(X1 + 22)
    g2 = empty("gt", None, (X1 + 16.2, 0, 95), (90, 0, -90))
    obj("lp", box_me(150, 22, .8, M("black"), .2), None, g2)
    text("LAUNCH", 20, M("ink"), g2, (0, 0, .9), thick=.2)
    beam = lamp(2.4, 236, 1.6, None, (X1 + 22, 0, 10), MINT)
    three((20, 0, 40), 560, 1.4)
    cam = arrive(None, (0, 0, 30), 1080, [(2.2, (-520, -560, 400), (-10, 0, 30)), (5.4, (-460, -590, 390), (0, 0, 30)), (7.8, (-480, -560, 340), (40, 0, 40)), (9.2, (-470, -580, 340), (45, 0, 40))], fov=27)

    def pose(t):
        cam(t)
        pr = [key(t, (.9, 0), (3.2, .5), (4.2, .56), (7.6, 1)), key(t, (.9, 0), (3.2, .46), (4.2, .54), (7.6, 1)), key(t, (.9, 0), (2.6, .2), (4.3, .24), (6.4, .74), (7.6, 1))]
        late = ss(2.8, 3.2, t) * (1 - ss(5.2, 5.9, t))
        for i, p in enumerate(pr):
            x = X0 + (X1 - X0) * p
            put(cars[i][0], (x, ys[i], 0))
            rgb = tuple(mix(a, b, late if i == 2 else 0) for a, b in zip(COOL, AMBER))
            done = ss(7.6, 7.9, t)
            rgb = tuple(mix(a, b, done) for a, b in zip(rgb, MINT))
            show(cars[i][1], 1, rgb)
            run(fill[i], p, 0, .8, rgb)
            for k, l in enumerate(pins[i]):
                show(l, ss(0, .03, p - (k + 1) / 4))
        show(beam, .1 + .9 * ss(7.4, 7.8, t))
    return pose


def s02E():
    """Two cabinets of running servers, cooled, cabled in order, and fed twice. One feed goes and nothing stops."""
    studio()
    leds, bars, fans = [], [], []
    for q, X in enumerate((-160, 160)):
        r, slot, H = rack(6)
        put(r, (X, 0, 0))
        for i, z in enumerate(slot):
            if i in (2, 5):
                fans += fan_panel(None, (X, 0, z))[1]
            else:
                b, led, bar = blade(("COMPUTE", "STORAGE", "", "NETWORK", "BACKUP")[i])
                put(b, (X, 0, z))
                leds.append(led), bars.append(bar)
    pl = [power_unit("POWER " + n, (s * 90, -80, 0))[1] for s, n in ((-1, "A"), (1, "B"))]
    for s, m in ((-1, "cable_blue"), (1, "cable_amber")):
        for X in (-160, 160):
            a, b = s * 90 + (X > 0) * 20 - 10, X + s * 131
            obj("plug", piece("PLUG_power"), None, None, (a, -52.6, 14))
            obj("plug", piece("PLUG_power"), None, None, (b, -17.6, 74), (90, 0, 180))
            join("inlet", [(box_me(19, 9, 34, M("dark_steel"), 1.4), (0, 0, 0)), (box_me(15, 1, 4, M("ink"), .1), (0, -4.6, 26))], None, (b, -14.6, 66))
            tube("pw", [(a, -32, 14), (a + s * 4, -26, 12), (a + (b - a) * .5, -27, 4), (b, -26, 16), (b, -18.4, 40), (b, -17.6, 54)], 3, M(m))
    data = []
    for i, z in enumerate((0, 1, 3, 4)):
        zz = slot[z] + 12
        data.append(network([(-60, -4, zz), (-30, -50 - i * 3, zz - 9), (0, -52 - i * 3, zz - 13), (30, -50 - i * 3, zz - 9), (60, -4, zz)]))
    three((0, 60, 140), 720, 1.7)
    card((0, -700, 330), (0, 0, 140), (560, 180), 3)
    cam = arrive(None, (0, 40, 140), 1500, [(2.2, (-560, -900, 300), (0, 0, 135)), (5.4, (-330, -1080, 250), (0, -10, 130)), (7.8, (-80, -1080, 220), (0, -30, 115)), (9.2, (-40, -1120, 230), (0, -20, 118))], fov=27, stop=8)

    def pose(t):
        cam(t)
        for i, r in enumerate(fans):
            put(r, turn=(0, (t * 700 + i * 23) % 360, 0))
        for i, l in enumerate(leds):
            show(l, .35 + .65 * (math.sin(t * (7 + i % 4 * 2.3) + i * 2) > -.2), MINT)
        for i, b in enumerate(bars):
            show(b, ss(1 + i * .14, 1.5 + i * .14, t) * .8)
        for i, (d, plugs) in enumerate(data):
            d.data.bevel_factor_end = max(.001, ss(2.0 + i * .3, 3.2 + i * .3, t))
            d.hide_render = plugs[0].hide_render = t < 2 + i * .3
            plugs[1].hide_render = t < 3.1 + i * .3
        off = ss(5.6, 5.8, t) * (1 - ss(8.1, 8.4, t))
        show(pl[0], 1, tuple(mix(a, b, off) for a, b in zip(MINT, (1, .05, .02))))
        show(pl[1], 1 + .4 * off, MINT)
    return pose


def tick(parent, at, size=9):
    a = wire("tick", [(at[0] - size * .5, at[1], at[2]), (at[0] - size * .1, at[1] - size * .42, at[2]), (at[0] + size * .6, at[1] + size * .5, at[2])], size * .1, glow("F_glow_soft", 2.2), parent)
    return tint(a, MINT, 0)


def s02F():
    """One contract passes its four checks in order, then gets its seal."""
    studio()
    clipboard()
    paper = obj("paper", sheet_me(217, 280, picture("contract", 0, .75), 1.2), None, None, (-20, 0, 8.5))
    boxes = [(-20 - 108.5 + 217 * 1045 / 1240, 140 - 280 * (389 + i * 235) / 1600, 10) for i in range(4)]
    ticks = [tick(None, b, 17) for b in boxes]
    tabs = []
    for i, (n, b) in enumerate(zip(("SOLICITATION", "QUALIFICATIONS", "COMPLIANCE", "DELIVERY"), boxes)):
        e = empty("tab", None, (145, b[1], 5))
        join("tp", [(prism_me(rr(80, 24, 4), 6, M("dark_steel"), .9), (0, 0, 0)), (prism_me(rr(76, 20, 2.6), .7, M("matte"), .2), (0, 0, 5.8)), (box_me(14, 3, 2, M("alu"), .4), (-42, 0, 3))], e)
        text(n, 8, M("ink"), e, (0, 1.6, 6.55))
        tabs.append(lamp(66, 1.4, 1, e, (0, -7.4, 6.1), MINT))
    bar = lamp(228, 2, 2, None, (0, 0, 0), COOL, 1)
    scan = scan_bar()
    bar.parent = scan
    sx, sy = 38, -112
    seal = seal_unit(22, "APPROVED", 5)
    put(seal, (sx, sy, 9))
    stamp = stamp_unit()
    three((0, 0, 20), 460, 1.25)
    cam = arrive(None, (15, 0, 10), 900, [(2, (-150, -480, 560), (15, 0, 10)), (5.2, (-60, -500, 500), (15, -10, 12)), (7, (90, -470, 370), (25, -45, 18)), (8.3, (70, -480, 400), (25, -40, 14))], dur=9.7)

    def pose(t):
        cam(t)
        y = key(t, (.8, 150), (1.6, boxes[0][1]), (1.9, boxes[0][1]), (2.6, boxes[1][1]), (2.9, boxes[1][1]), (3.6, boxes[2][1]), (3.9, boxes[2][1]), (4.6, boxes[3][1]), (4.9, boxes[3][1]), (5.9, 160))
        put(scan, (-20, y, 19))
        for i in range(4):
            a = 1.65 + i
            run(ticks[i], ss(a, a + .35, t), 0, 1, MINT)
            show(tabs[i], ss(a + .1, a + .4, t))
        show(bar, 1 - ss(5.2, 5.8, t))
        put(stamp, key(t, (5, (150, -210, 170)), (6, (sx, sy, 90)), (6.45, (sx, sy, 10.4)), (6.65, (sx, sy, 10.4)), (7.6, (190, -190, 210))))
        hide(seal, t < 6.5)
        hide(stamp, t < 5)
    return pose
