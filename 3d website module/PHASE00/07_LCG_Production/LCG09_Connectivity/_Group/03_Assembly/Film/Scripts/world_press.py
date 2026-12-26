"""Under the main Enter key: the message press (S05). The left half of the picture; the form stands on the right.
The five answers to the form are drawn as separate little clips: pose.clip(field, k)."""
from base import *

AIM = (0, 2, 9)
VIEW = (AIM, 440, -9, 36, 21, 13, .235, .105)
KEYS = [cam(55, (0, 6, 12), 320, -18, 46, 21, 11, .15, .05), cam(56.2, *VIEW), cam(59, *VIEW), cam(59.7, (0, 10, 22), 320, -6, 46, 21, 11, .15, .02)]
HOMES = {"name": 0, "email": 0, "phone": 0, "service": 0, "message": 0}


def build():
    studio(floor=False)
    board(620, 420, 33, (60, 20, -8), 330, lambda x, y: abs(x) < 78 and abs(y) < 60, 240)
    obj("base", prism_me(rr(140, 104, 6), 8, M("graphite"), 1.2, z0=-8), None, None, (0, 4, 0))
    obj("deck", prism_me(rr(130, 94, 4), 1.2, M("shell"), .4), None, None, (0, 4, 0))
    for x in (-65.5, 65.5):
        for y in (-44, 52):
            obj("screw", cyl_me(1.7, .8, M("steel"), 32, .2), None, None, (x, y, 0))
            obj("hex", cyl_me(.8, .1, M("black"), 6, 0), None, None, (x, y, .8))
    for a, b, w, d in ((0, -10.6, 122, .35), (0, -44.5, 122, .35), (31, 18, .35, 50), (-64.5, 4, .35, 86), (64.5, 4, .35, 86)):         # inlaid copper between the four places
        obj("inlay", box_me(w, d, .14, M("copper"), 0), None, None, (a, b, 1.15))
    for x in range(7):                  # cooling slots and the plug of the press at the back edge
        obj("slot", box_me(1.2, 5, .1, M("black"), 0), None, None, (36 + 2.4 * x, 46, 1.2))
    obj("plug", box_me(22, 9, 6, M("black"), .8), None, None, (-46, 60, -5))
    for x in range(14):
        obj("pin", box_me(.8, 6, .3, M("gold"), .05), None, None, (-54.5 + 1.3 * x, 60, 1))
    for x in range(6):
        tube("cable", [(-54 + 3 * x, 63, -3), (-54 + 3 * x, 78, -4), (-60 + 5 * x, 100, -6), (-70 + 9 * x, 150, -7), (-74 + 10 * x, 260, -7)], 1.1, M("cable"))
    for x in (-150, -84, -18, 48, 114, 180):
        part("key_under", at=(x, 150, 70), skin={"WHITE": mat("F9_capt", (.004, .2, .205), .48, 0, .05, .08) if x in (-18, 48) else mat("F9_capw", (.36, .37, .39), .5, 0, .05, .08)}, size=1.07)
        part("switch_top", at=(x, 150, 60), size=1.07)
    Z = 1.2
    # the document platform, its paper and rollers
    lift = empty("lift", None, (-17, 16, Z))
    obj("table", prism_me(rr(84, 50, 2.4), 3, M("alu"), .5), None, lift)
    obj("bedp", prism_me(rr(78, 44, 1.5), .5, M("graphite"), .15, z0=2.8), None, lift)
    for s in (-1, 1):
        obj("side", box_me(3, 50, 7, M("alu"), .6), None, lift, (s * 41.5, 0, 1))
        part("side", lift, (s * 43, 0, 1), (0, 0, 0 if s > 0 else 180))
    r1 = [part("roller", lift, (0, y, 7.2)) for y in (-17, 17)]
    paper = empty("paper", lift, (0, 0, 3.6))
    ink = M("ink_dark")
    W_, H_ = 58, 40
    mid = obj("mid", box_me(W_, H_ / 3, .22, M("paper"), 0), None, paper)
    lo = empty("lo", paper, (0, -H_ / 6, .1))
    obj("lo_", box_me(W_, H_ / 3, .22, M("paper"), 0, at=(0, -H_ / 6)), None, lo, (0, 0, -.1))
    hi = empty("hi", paper, (0, H_ / 6, .1))
    obj("hi_", box_me(W_, H_ / 3, .22, M("paper"), 0, at=(0, H_ / 6)), None, hi, (0, 0, -.1))
    R = random.Random(2)
    lines = []
    for i in range(10):
        y = H_ / 2 - 4 - i * 3.5
        L = 50 * (.92 if i % 3 else .55 + .3 * R.random())
        g, yy = (hi, y - H_ / 6) if y > H_ / 6 else (lo, y + H_ / 6) if y < -H_ / 6 else (paper, y)
        lines.append(obj("ln", box_me(L, .75 if i else 1.3, .05, ink, 0, at=(L / 2 - 25, 0)), None, g, (0, yy, .14 if g is not paper else .24)))
    # the envelope
    env = empty("env", None, (-17, 16, 5))
    obj("back", box_me(62, 1.0, 38, M("paper"), .3), None, env)

    def flap(loop, at_, th=.4):
        me = prism_me(loop, th, M("paper"), .12, z0=-th / 2)
        me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        return obj("fl", me, None, env, at_)
    flap([(-31, 0), (31, 0), (2.5, 21), (-2.5, 21)], (0, -1.0, .2))
    flap([(-31, 0), (-31, 38), (-6, 17), (-6, 14)], (0, -.75, 0))
    flap([(31, 0), (31, 38), (6, 17), (6, 14)][::-1], (0, -.75, 0))
    top = flap([(-31, 0), (-2.5, 21), (2.5, 21), (31, 0)], (0, -.6, 37.8))
    seal = tint(obj("seal", cyl_me(2.7, .8, glow("F9_glow", 5), 48, .2, axis="y"), None, env, (0, -2.0, 17.4)), ICE, 0)
    # name plate, e-mail strip, telephone rollers along the front; service dial at the right
    hold = part("holder", at=(-43, -29, Z))
    np_ = part("nameplate", at=(-43, -29, Z + 1.5))
    obj("n", box_me(17, 1.7, .2, ink, .05), None, np_, (3, 1.4, 1.55))
    obj("n", box_me(11, 1.0, .2, ink, .05), None, np_, (0, -2, 1.55))
    obj("n", cyl_me(2.9, .2, mat("F9_blueprint", (.03, .12, .4), .5), 40, .05), None, np_, (-11.5, 0, 1.55))
    gate = part("gate", at=(0, -29, Z))
    obj("lane", box_me(40, 7, 1.6, M("graphite"), .3), None, None, (0, -29, Z))
    strip = part("strip", at=(0, -29, Z + 1.7))
    o_ = K.bmesh.new()
    o_.free()
    obj("a", cyl_me(1.5, .16, ink, 40, 0), None, strip, (0, 0, 1.15))
    for s in (-1, 1):
        obj("n", box_me(10, .9, .16, ink, .04), None, strip, (s * 8, 0, 1.15))
    part("digits_box", at=(43, -29, Z))
    dg = [part("digit", at=(43 + (i - 2.5) * 5.2, -29, Z + 5.8), skin=None) for i in range(6)]
    for q in dg:                         # the digits stand on the drum, between its notches
        for v in range(10):
            a = 2 * math.pi * v / 10
            text(str(v), 2.7, M("ink"), q, (0, -5.1 * math.cos(a), 5.1 * math.sin(a)), (90 - math.degrees(a), 0, 0), thick=.03)
    dial = empty("dial", None, (49, 17, Z))
    part("knob_ring", dial)
    kn = part("knob", dial)
    dial.scale = (1.35, 1.35, 1.35)
    lamps = {k: tint(obj("lamp", box_me(w, 1.2, .8, glow("F9_glow", 5), .3), None, None, at), ICE, 0) for k, w, at in (
        ("name", 30, (-43, -40, Z)), ("email", 26, (0, -40, Z)), ("phone", 30, (43, -40, Z)), ("service", 20, (49, -4.5, Z)), ("message", 60, (-17, -12.4, Z)))}
    dust = Dust("d")
    K.three((0, 6, 10), 150, .62)
    move = camera(KEYS)

    def state(T, f):
        """f: how far each answer has come, 0 to 1."""
        np_.location.x = (-43 - 44 * (1 - key(f["name"], (0, 0), (1, 1)))) * MM
        hide(np_, f["name"] <= 0)
        strip.location.x = (-46 * (1 - key(f["email"], (0, 0), (1, 1)))) * MM
        hide(strip, f["email"] <= 0)
        for i, q in enumerate(dg):
            q.rotation_euler.x = math.radians((36 * (3 + (i * 7) % 5)) * key(f["phone"], (.06 * i, 0), (.55 + .08 * i, 1)))
        kn.rotation_euler.z = math.radians(-120 + 160 * key(f["service"], (0, 0), (1, 1)))
        lamp_of(kn, .25 + .9 * f["service"])
        m = f["message"]
        for q in r1:
            q.rotation_euler.x = math.radians(300 * m)
        for i, l in enumerate(lines):
            a = key(m, (.09 * i, .002), (min(1, .09 * i + .19), 1))
            l.scale.x = a
            l.hide_render = a < .01
        for k, l in lamps.items():
            show(l, .9 * ss(.6, 1, f[k]) + .05)

    def pose(T, f=None):
        move(min(T, 59) if f else T)
        r = key(T, (55.1, 0), (56.3, 1))
        lift.location.z = (Z - 16 * (1 - r)) * MM
        fold = T - 57
        done = 1 if fold > .05 else 0
        state(T, f or dict.fromkeys(HOMES, 0))
        if fold > 0 and not f:            # every line is there, then the sheet is folded in three
            a = ss(0, .28, fold)
            for l in lines:
                l.scale.x, l.hide_render = max(a, .002), a < .01
        a, b = key(fold, (.3, 0), (.62, 1)), key(fold, (.5, 0), (.84, 1))
        up = key(fold, (.28, 0), (.6, 1))
        lo.rotation_euler.x = math.radians(176 * a) * -1
        hi.rotation_euler.x = math.radians(173 * b)
        paper.location.z = (3.6 + 9 * up) * MM
        hide(paper, fold > .98 or r < .02)
        if fold <= .98 and r >= .02:
            for l in lines:
                l.hide_render = l.scale.x < .01
        e = key(fold, (.86, 0), (1.3, 1))
        hide(env, fold < .86)
        out = key(T, (59.05, 0), (59.7, 1))
        env.location = Vector((-17, 16, mix(5, 7.2, e))) * MM
        env.rotation_euler.x = math.radians(mix(-90, -16, e))
        env.scale = [mix(.9, .96, e)] * 3
        top.rotation_euler.x = math.radians(mix(0, 178, key(fold, (1.3, 0), (1.62, 1))))
        top.location.y = mix(-.6, -1.5, key(fold, (1.3, 0), (1.62, 1))) * MM
        show(seal, 1.0 * ss(1.6, 1.75, fold) + 1.2 * flash(57 + 1.66, T, .5))
        pts = burst(T, 57 + 1.66, (-17, 10, 26), 8, 4, 4, 90, .22, 1) if fold > 1.6 else []
        dust.set(pts)

    def clip(field, k, d=9):
        f = dict.fromkeys(HOMES, 0)
        f[field] = k
        pose(57, f)

    def skip(T):
        """The way out for a visitor who leaves the form as it is: no envelope."""
        pose(57)
        move(T)
    pose.clip, pose.skip = clip, skip
    return pose
