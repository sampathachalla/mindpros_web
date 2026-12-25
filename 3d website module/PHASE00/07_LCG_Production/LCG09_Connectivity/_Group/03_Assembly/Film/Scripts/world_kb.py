"""The keyboard from outside: arrival, introduction, the four function keys, every way in and out (S00, S01, S03, S06)."""
from base import *

LETTERS = json.loads((HERE / "letters.json").read_text(encoding="utf-8"))
FL = {"F1": 27, "F2": 29, "F3": 31, "F4": 33}
FROW = (-152.4, 47.4, 44)
SP, PAD, ENT = (-52, -50, 32), (166.7, -24, 33), (50, -14.3, 33)

KEYS = [
    home(0), home(11), cam(11.9, (-72, -52, 31), 210, -14, 27, 18, 7, -.06, 0), cam(12.65, (-33, -56, 27), 34, -20, 13, 26, 5, 0, 0),
    cam(23.55, (-33, -56, 27), 34, -20, 13, 26, 5, 0, 0), cam(24.1, (-60, -52, 31), 260, -15, 30, 19, 7, -.03, .04), home(24.95), home(25.02),
    cam(26.7, FROW, 262, -10, 27, 19.5, 6.3, -.15, .03),
    cam(27.4, (-181, 48, 48.5), 96, -13, 21, 19.5, 5.6, -.17, .02), cam(28.9, (-181, 48, 48.5), 90, -11, 20, 19.5, 5.6, -.17, .02),
    cam(29.4, (-161.9, 48, 48.5), 96, -10, 21, 19.5, 5.6, -.17, .02), cam(30.9, (-161.9, 48, 48.5), 90, -8, 20, 19.5, 5.6, -.17, .02),
    cam(31.4, (-142.9, 48, 48.5), 96, -9, 21, 19.5, 5.6, -.17, .02), cam(32.9, (-142.9, 48, 48.5), 90, -7, 20, 19.5, 5.6, -.17, .02),
    cam(33.4, (-123.8, 48, 48.5), 96, -8, 21, 19.5, 5.6, -.17, .02), cam(34.9, (-123.8, 48, 48.5), 90, -6, 20, 19.5, 5.6, -.17, .02),
    cam(36, (-152.4, 47.4, 46), 214, -8, 23, 19.5, 6.3, -.16, .02), cam(37.1, (-152.4, 47.4, 46), 212, -8, 23, 19.5, 6.3, -.16, .02),
    home(38.95), home(39.02),
    cam(39.95, (165, -30, 33), 190, 8, 34, 19, 7, -.05, 0), cam(40.6, (157.2, -26, 28), 30, 6, 24, 26, 5, 0, 0),
    cam(51.9, (157.2, -26, 28), 30, 6, 24, 26, 5, 0, 0), cam(52.35, (140, -30, 33), 270, 6, 36, 20, 7, 0, .05), home(52.95), home(53.02),
    cam(53.9, (52, -15, 33), 150, -8, 33, 19, 6, 0, 0), cam(54.6, (66, -22, 27), 30, -14, 15, 26, 5, 0, 0),
    cam(60.05, (66, -22, 27), 30, -14, 15, 26, 5, 0, 0), cam(60.45, (50, -16, 32), 260, -12, 36, 20, 7, 0, .05), home(60.95), home(66),
]


def at_picture(u, v, depth=880.):
    """The place in space that stands at (u, v) in K-CAM-00."""
    p, q = Vector(HOME[:3]), Vector(HOME[3:6])
    m = (q - p).to_track_quat("-Z", "Y").to_matrix()
    w = 2 * math.tan(math.radians(HOME[6]) / 2) * 16 / 9
    return p + m @ Vector((((u - .5) + HOME[8]) * w, ((.5 - v) * 9 / 16 + HOME[9]) * w, -1)) * depth


# ---------------------------------------------------------------- the four small objects. Each returns do(s): s seconds since its key was struck
SEAT = {}


def seat(k):
    x, y = CAPS[k]
    e = empty("seat_" + k, None, (x, y + 2.7, 40.0), (5, 0, 0))
    SEAT[k] = e
    return e


def ring_wave(parent, rgb):
    bm = K.bmesh.new()
    me = bpy.data.meshes.new("w")
    a = 72
    for i in range(a):
        for j in range(8):
            t, p = 2 * math.pi * i / a, 2 * math.pi * j / 8
            bm.verts.new(Vector((.16 * math.sin(p) * .6, (1 + .05 * math.cos(p)) * math.cos(t), (1 + .05 * math.cos(p)) * math.sin(t))) * MM)
    bm.verts.ensure_lookup_table()
    for i in range(a):
        for j in range(8):
            bm.faces.new([bm.verts[(q % a) * 8 + r % 8] for q, r in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    bm.to_mesh(me)
    bm.free()
    return tint(obj("wave", me, glow("F9_wave", 9), parent), rgb, 0)


def phone():
    e = seat("F1")
    d = [part("diaphragm", e, (s * 4.4, 0, 0), (0, 0, 90 * s)) for s in (-1, 1)]
    w = [ring_wave(e, ICE) for _ in range(5)]
    r = part("phone", e, (0, 0, 0), old=True, size=12.5, skin={"STONE": M("shell")})
    lamp_of(r, 0, ICE)
    base = r.location.copy()

    def do(s, out):
        k = key(s, (.1, 0), (.5, 1), (1.25, 1), (1.6, 0))
        for i, q in enumerate(d):
            grow(q, k * (s < 1.62), 9)
        for i, o in enumerate(w):
            u = (s - .42 - i * .07) / .36 if s < .92 else (s - .88 - i * .07) / .36
            on = 0 < u < 1 and s < 1.45
            x = mix(-3.6, 3.6, u) * (1 if s < .92 else -1)
            o.location = Vector((x, 0, 5)) * MM
            z = 1.2 + 1.5 * math.sin(math.pi * clamp(u))
            o.scale = (1, z, z)
            show(o, 1.0 * math.sin(math.pi * clamp(u)) if on else 0)
        k = key(s, (1.2, 0), (1.85, 1)) * (1 - out)
        hide(r, k < .01)
        r.location = Vector((0, 0, mix(-7, 5.6, k))) * MM
        r.rotation_euler = (0, 0, math.radians(mix(-50, 0, k)))
        lamp_of(r, .9 * ss(1.5, 1.9, s) + 1.6 * flash(1.8, s))
    return do


def paper_flap(loop, parent, at, m, t=.16):
    """Flat piece standing in the x-z plane with its hinge along x at the origin."""
    me = prism_me(loop, t, m, .03, z0=-t / 2)
    me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return obj("flap", me, None, parent, at)


def mail():
    e = seat("F2")
    m = M("paper")
    body = empty("env", e)
    W, H = 11.2, 7.4
    paper_flap(rr(W, H, .3, 0, H / 2), body, (0, .1, 0), m)
    low = paper_flap([(-W / 2, 0), (W / 2, 0), (.5, 4.5), (-.5, 4.5)], body, (0, 0, .05), m)
    top = paper_flap([(-W / 2, 0), (-.5, 4.4), (.5, 4.4), (W / 2, 0)], body, (0, 0, H - .05), m)
    seal = tint(obj("seal", cyl_me(.75, .25, glow("F9_glow", 5), 32, .05, axis="y"), None, body, (0, -.62, 3.4)), ICE, 0)
    arms = [part("arm", e, (s * 6.0, -1.6, 1.0)) for s in (-1, 1)]
    posts = [part("post", e, (s * 6.0, -.9, 0)) for s in (-1, 1)]

    def do(s, out):
        k = key(s, (.1, 0), (.6, 1)) * (1 - out)
        for q in [body] + posts:
            hide(q, k < .01)
        body.location.z = mix(-13, .5, k) * MM
        a, b = key(s, (.7, 0), (1.05, 1)), key(s, (1.1, 0), (1.5, 1))
        low.rotation_euler.x = math.radians(mix(176, 3.0, a))
        low.location.y = mix(0, -.12, a) * MM
        top.rotation_euler.x = math.radians(mix(0, 176, b))
        top.location.y = mix(0, -.34, b) * MM
        for i, q in enumerate(arms):
            side = (1, -1)[i]
            up = key(s, (.35, 0), (.65, .25), (1.05, .62), (1.5, 1), (1.62, 1), (1.95, 0)) * (1 - out)
            hide(q, k < .5)
            q.rotation_euler = (0, math.radians(-90 * (1 - 0) + side * mix(0, 58, math.sin(math.pi * clamp(up)))), 0)
            q.rotation_euler.y = math.radians(mix(-92, -28, up) if side > 0 else mix(-88, -152, up))
        for q in posts:
            grow(q, k, 5)
        show(seal, 1.1 * ss(1.5, 1.8, s) * (1 - out))
    return do


def printed(parent, w, h, photo=True, rows=6):
    """A sheet standing in the x-z plane with printed lines, bottom at the origin."""
    e = empty("sheet", parent)
    paper_flap(rr(w, h, .35, 0, h / 2), e, (0, 0, 0), M("paper"), .18)
    ink = M("ink_dark")
    if photo:
        obj("ph", cyl_me(1.15, .06, mat("F9_blueprint", (.03, .12, .4), .5), 40, 0, axis="y"), None, e, (-w * .27, -.12, h - 1.9))
        obj("ph", cyl_me(.42, .06, M("paper"), 24, 0, axis="y"), None, e, (-w * .27, -.17, h - 1.55))
        obj("ph", box_me(1.2, .06, .62, M("paper"), .02), None, e, (-w * .27, -.15, h - 2.75))
    for i in range(rows):
        x0 = -w * .04 if photo and i < 2 else -w * .4
        L = (w * .44 if photo and i < 2 else w * .8) * (1, .72, .94, .86, .97, .6)[i % 6]
        obj("ln", box_me(L, .06, .3 if i else .5, ink, 0), None, e, (x0 + L / 2, -.11, h - 1.4 - i * 1.15))
    return e


def government():
    e = seat("F3")
    st, co, ro = (part(k, e, old=True, size=14) for k in ("gov_steps", "gov_columns", "gov_roof"))
    doc = printed(e, 2.6, 3.5, False, 3)
    for q in doc.children:
        q.scale.z = 1
    seal = tint(obj("seal", cyl_me(.42, .1, glow("F9_glow", 5), 24, .02, axis="y"), None, doc, (.7, -.16, .6)), ICE, 0)

    def do(s, out):
        a, b, c = key(s, (.1, 0), (.45, 1)) * (1 - out), key(s, (.3, 0), (.85, 1)) * (1 - out), key(s, (.7, 0), (1.15, 1)) * (1 - out)
        grow(st, a, 3)
        grow(co, b, 7)
        hide(ro, c < .01)
        ro.location.z = (mix(14, 5.86, c) if out <= 0 else mix(-6, 5.86, 1 - out)) * MM
        lamp_of(co, .8 * ss(1.0, 1.5, s) * (1 - out))
        u = key(s, (1.1, 0), (1.7, 1))
        hide(doc, s < 1.1 or out > .4)
        doc.location = Vector((0, mix(-9, -2.6, u), 1.75)) * MM
        doc.scale = (1, 1, 1)
        show(seal, 1.2 * ss(1.65, 1.85, s) * (1 - out))
    return do


def talent():
    e = seat("F4")
    a = part("archive", e)
    f = part("folders", e)
    cv = printed(e, 8.2, 10.4)
    tab = obj("tab", box_me(2.6, .22, 1.2, mat("F9_blueprint", (.03, .12, .4), .5), .1), None, cv, (2.4, 0, 10.2))
    ln = tint(obj("slot", box_me(10.6, .25, .25, glow("F9_glow", 5), .05), None, e, (0, -3.72, 6.35)), ICE, 0)

    def do(s, out):
        k = key(s, (.1, 0), (.6, 1)) * (1 - out)
        grow(a, k, 8)
        grow(f, k, 8)
        u = key(s, (.75, 0), (1.55, 1))
        hide(cv, s < .72 or out > .7)
        cv.location = Vector((0, -2.75, mix(17, 1.0, u) - 12 * out)) * MM
        cv.scale = (1, 1, 1)
        ln.location.z = (6.35 - 8 * (1 - k)) * MM
        show(ln, 1.3 * ss(1.35, 1.6, s) * (1 - out))
    return do


def build():
    studio()
    rest, lit = keyboard()
    no_floor(K.three((0, 0, 30), 446, .42))
    o = bpy.data.materials["F_floor"].node_tree.nodes["Principled BSDF"]
    o.inputs["Base Color"].default_value = (.004, .005, .007, 1)
    spots = {k: no_floor(v) for k, v in {"F": K.three((-140, 50, 48), 86, .5), "N": K.three((166, -24, 34), 90, .4), "S": K.three((-60, -52, 32), 130, .4), "E": K.three((50, -14, 33), 80, .4)}.items()}
    power = {k: [(o, o.data.energy) for o in v] for k, v in spots.items()}
    todo = {"F1": phone(), "F2": mail(), "F3": government(), "F4": talent()}
    dust, fine = Dust("dust"), Dust("fine", strength=20)
    cap_at = {k: tuple((O["AST_006_Keycap_" + k].matrix_world.translation / MM)[:]) for k in rest}
    strikes = [(c["at"] - .32, c["key"], line, i, c) for line, l in enumerate(LETTERS) for i, c in enumerate(l["letters"]) if c["key"] in rest]
    move = camera(KEYS)
    way = json.loads((HERE / "desk_path.json").read_text())
    R = random.Random(4)

    def leave(T):
        """After 63 s the camera takes the desk's own way, picture for picture."""
        v = way[min(44, int(round((T - 63) * FPS)))]
        c = bpy.context.scene.camera
        c.location, c.rotation_euler = Vector(v[0:3]), Quaternion(v[3:7]).to_euler()
        c.data.lens, c.data.shift_x, c.data.shift_y = 36 / v[7], v[8], v[9]
        c.data.dof.focus_distance, c.data.dof.aperture_fstop = v[10], math.exp(v[11])

    def pose(T):
        move(T)
        if T >= 63:
            leave(T)
        # the four sections of the keyboard: dark until the introduction lights them, dark again when the visitor leaves
        base = ss(10.35, 10.75, T) * (1 - ss(62.2, 62.9, T))
        v = {k: .62 * base for k in lit}
        for k, t0 in (("SPACE", 10.4), ("F1", 10.45), ("F2", 10.5), ("F3", 10.55), ("F4", 10.6), ("NUM1", 10.5), ("NUM2", 10.5), ("NUM3", 10.55), ("NUM4", 10.55), ("NUMPLUS", 10.6), ("ENTER", 10.6)):
            v[k] = max(v[k], 0) + 1.1 * flash(t0, T, .5)
        near = {"F": ss(25.2, 26.5, T) * (1 - ss(37.6, 38.8, T)), "N": max(ss(39.1, 39.9, T) * (1 - ss(41, 42, T)), ss(51, 51.5, T) * (1 - ss(52.2, 52.9, T))),
                "S": max(ss(11.1, 11.9, T) * (1 - ss(14, 15, T)), ss(23, 23.4, T) * (1 - ss(24.1, 24.9, T))), "E": max(ss(53.1, 53.8, T) * (1 - ss(55, 56, T)), ss(59, 60, T) * (1 - ss(60.4, 60.9, T)))}
        for k, l in power.items():
            for o, e in l:
                o.data.energy, o.hide_render = e * near[k], near[k] < .003
        quiet = max(near.values())
        for k in v:
            mine = k[0] if k[0] in "FNSE" else ""
            v[k] = mix(v[k], v[k] * (1.5 if near.get(mine, 0) > .5 else .25), quiet)
        pts, hot = [], []
        down = {}
        for t0, k, line, i, c in strikes:
            x = T - t0
            if -.02 <= x < .3:
                down[k] = max(down.get(k, 0), 3.2 * ss(-.02, .05, x) * (1 - ss(.1, .28, x)))
            if x < 0 or x > 1.1 or c["c"] == " ":
                continue
            q = cap_at[k]
            a = (q[0], q[1], q[2] + 5)
            small = line in (0, 3, 4, 5)
            if small and line and i % 3:
                continue
            b = at_picture(c["u"], LETTERS[line]["v"])
            sd = line * 100 + i
            hot += burst(T, t0 + .03, a, 18.6, 18.6, sd, 26 if i == 0 and line == 0 else 12, .34, .9 if line < 3 else .4)
            pts += stream(T, t0 + .04, .62 if line == 0 and i == 0 else .46, a, b, sd, (170 if i == 0 and line == 0 else 110) if line in (1, 2) or i == 0 else 26, .4 if not small else .3, 34, 9, 1 if line < 3 else .5)
        # four streams from the text to the four sections
        o = at_picture(.5, .5)
        for n, (k, t0) in enumerate((("SPACE", 9.75), ("F2", 9.8), ("F3", 9.85), ("NUM2", 9.85), ("NUMPLUS", 9.95), ("ENTER", 9.95))):
            q = cap_at[k]
            pts += stream(T, t0, .7, o, (q[0], q[1], q[2] + 10), 900 + n, 240, .42, 26, 11, .9)
        # the way in: the spacebar and Enter go down, light leaves the seams
        for k, a, b in (("SPACE", 11.95, 23.75), ("ENTER", 53.75, 60.25)):
            d = 3.2 * ss(a, a + .3, T) * (1 - ss(b, b + .3, T))
            if d:
                down[k] = d
            v[k] += 1.3 * ss(a, a + .25, T) * (1 - ss(b, b + .5, T))
            q = cap_at[k]
            hot += burst(T, a + .12, (q[0], q[1], q[2] + 2), 118 if k == "SPACE" else 42, 18.6, 77, 90, .3, 1)
        u = (T - 53.12) / .6         # particles along the arrow of Enter
        if 0 < u < 1.3:
            for i in range(46):
                w = clamp(u - .3 * (i / 46))
                x = 58 - 16 * w
                hot.append((x + R.random() * .4, -14.3 + (6 * (1 - ss(0, .3, w)) if w < .3 else 0) + (i % 5 - 2) * .22, 35.4 + (i % 3) * .3, .22, (1 - i / 46) * (1 - ss(1, 1.3, u))))
        for k, t0 in (("NUMPLUS", 39.6), ("NUM1", 39.3), ("NUM2", 39.37), ("NUM3", 39.44), ("NUM4", 39.51)):
            v[k] += 1.2 * flash(t0, T, .6)
        for k, t0 in FL.items():
            s = T - t0
            down[k] = max(down.get(k, 0), 1.6 * ss(-.1, .02, s) * (1 - ss(.05, .25, s))) if -.1 < s < .3 else down.get(k, 0)
            v[k] += 1.4 * flash(t0, T, .8) + .5 * ss(t0, t0 + .3, T) * (1 - ss(37.4, 38.4, T))
            out = ss(37.1 + .08 * "F1F2F3F4".index(k) / 2, 37.75 + .08 * "F1F2F3F4".index(k) / 2, T)
            todo[k](s if out < 1 else -1, out if out < 1 else 0)
            q = cap_at[k]
            hot += burst(T, t0 + .02, (q[0], q[1], q[2] + 4), 18.6, 18.6, 300 + int(k[1]), 40, .26, .9)
        for k in rest:                # one quiet wave across the letters before the visitor leaves
            if len(k) == 1 and k.isalpha():
                x = T - 62.05 - (cap_at[k][0] + 180) / 420
                if 0 < x < .4:
                    down[k] = 2.2 * math.sin(math.pi * x / .4)
                    hot += burst(T, 62.15 + (cap_at[k][0] + 180) / 420, (*cap_at[k][:2], cap_at[k][2] + 5), 18.6, 18.6, ord(k), 5, .3, .5)
        for k in rest:
            press(rest, k, down.get(k, 0))
        for k in lit:
            shine(lit, k, v[k])
        dust.set(pts)
        fine.set(hot)
    def clip(n, u):
        """The short way from K-CAM-00 straight to one function key."""
        T0 = FL[f"F{n}"]
        pose(T0 - .02)
        camera([home(0), (1, *move.path(T0))])(u)
    pose.clip = clip
    pose.spots = lambda: [[k, (CAPS[k][0], CAPS[k][1], 38 if k[0] == "F" else 32)] for k in CAPS] + [["LETTERS", (-95, -10, 33)]]
    return pose
