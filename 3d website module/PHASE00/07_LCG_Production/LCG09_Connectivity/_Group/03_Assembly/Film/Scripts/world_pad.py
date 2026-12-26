"""Under the number pad: four mechanisms, each stamps one plate; the addition key brings the plates together (S04)."""
from base import *

STEP = 66
X = [i * STEP for i in range(4)]
START = [41, 43, 45, 47]
WORDS = ("OUTCOME", "CAPABILITY", "TIMING", "CONSTRAINTS")
DOC = (99, 40)
P = lambda i, dx=0: (X[i] + dx, 5, 8)
KEYS = [cam(40.5, (4, 6, 26), 120, -20, 46, 22, 9, -.05, 0)]
for i in range(4):
    KEYS += [cam(START[i] + (.0 if i else .15), P(i, -3), 156, -13, 30, 21, 9, -.17, .005), cam(START[i] + 1.62, P(i, 1), 148, -8, 31, 21, 9, -.17, .005)]
KEYS += [cam(49.7, (DOC[0], DOC[1], 40), 260, -8, 20, 21, 11, -.2, 0), cam(51.1, (DOC[0], DOC[1], 41), 252, -5, 19, 21, 11, -.2, 0), cam(52, (DOC[0], DOC[1] - 6, 70), 230, 0, 44, 21, 9, -.05, 0)]


def plate(i):
    e = empty(f"plate{i}")
    part("plate", e)
    obj("in", prism_me(rr(36.6, 10.6, .5), .3, M("graphite"), .05, z0=1.6), None, e)
    n = text(f"{i + 1:02}", 4.6, tint_glow(), e, (-13.6, 0, 1.95), thick=.1)
    w = text(WORDS[i], 3.7 if len(WORDS[i]) < 9 else 3.3, tint_glow(), e, (3.4, 0, 1.95), thick=.1)
    return e, n, w


def tint_glow():
    return glow("F9_print", 2.4)


def build():
    studio(floor=False)
    board(560, 420, 21, (90, 20, 0), 330, lambda x, y: -110 < x < 135 and -45 < y < 60, 260)
    for i, x in enumerate(X):         # each mechanism has its own machined bed
        part("plinth", at=(x, 8, 0))
        text(f"{i + 1:02}", 2.6, M("ink"), None, (x - 21.5, 38.2, 3.02), thick=.02)
    for x in (-40, 26, 92, 158, 236):          # the underside of the keys overhead
        part("key_under", at=(x + 8, 116, 52), skin={"WHITE": mat("F9_capw", (.36, .37, .39), .5, 0, .05, .08)})
        part("switch_top", at=(x + 8, 116, 44))
    three = [K.three((x, 4, 8), 74, .8) for x in X]
    doc_l = K.three((*DOC, 34), 110, .75)
    base_l = [[(o, o.data.energy) for o in l] for l in (*three, doc_l)]
    z0 = 3
    # 1 outcome
    part("track", at=(X[0], -8, z0))
    sl = part("slider", at=(X[0], -8, z0))
    for c in sl.children:                # a round lamp instead of the turned one
        if "light" in c.name:
            bm = K.bmesh.new()
            K.bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=2.5 * MM)
            K.bmesh.ops.translate(bm, vec=(0, 0, 13.2 * MM), verts=bm.verts)
            c.data, c.modifiers[0].show_render = mesh(bm, glow("F9_glow", 5)), False
    goal = part("goal", at=(X[0] + 17, -8, z0 + 3.4))
    goal.scale = (.8, .8, .5)
    # 2 capability
    car = part("carousel", at=(X[1], -6, z0 + 9))
    part("carousel_teeth", car)
    obj("axle", cyl_me(4, 9, M("steel"), 48), None, None, (X[1], -6, z0))
    sock = part("socket", at=(X[1], -17.5, z0))
    tools = []
    for i, k in enumerate(("tool_gear", "tool_code", "tool_shield", "tool_person", "tool_stack")):
        a = 2 * math.pi * i / 5 + math.pi * 1.5
        t = empty("tool", car, (11.5 * math.cos(a), 11.5 * math.sin(a), 0))
        part("tool_shank", t, (0, 0, 2.2))
        part(k, t, (0, 0, 2.2))
        tools.append(t)
    # 3 timing
    dials = [part(k, at=(X[2], -8, z0 + 2 + .0 * i)) for i, k in enumerate(("dial_a", "dial_b", "dial_c"))]
    part("dial_hub", at=(X[2], -8, z0 + .8))
    for q, r, m, step in zip(dials, (14.9, 10.1, 5.4), (31, 24, 12), (5, 4, 3)):         # days, hours, months
        for v in range(step, m, step):
            a = 2 * math.pi * v / m
            text(str(v), 1.5, M("ink"), q, (r * math.sin(a), r * math.cos(a), 2.6), (0, 0, -math.degrees(a)), thick=.03)
    idx = part("dial_index", at=(X[2], -8, z0 + 1))
    # 4 constraints
    part("bed", at=(X[3], -8, z0))
    st = [part("stop", at=(X[3], -8, z0), turn=(0, 0, 0)) for _ in (0, 1)]
    cr = part("carriage", at=(X[3], -8, z0))
    plates = [plate(i) for i in range(4)]
    heads = [part("press", at=(x, 24, 40)) for x in X]
    rails = [part("rail", at=(DOC[0] + s * 18.9, 56, 0)) for s in (-1, 1)]
    frame = obj("doc", prism_me(rr(50, 74, 3), 2, M("graphite"), .5, holes=[rr(43, 67, 2)]), None, None, (0, 0, 0))
    back = obj("docb", prism_me(rr(47, 71, 2), 1, M("black"), .2), None, None, (0, 0, 0))
    edge = tint(wire("edge", [(x, y, 1.2) for x, y in rr(47, 71, 2.4) + rr(47, 71, 2.4)[:1]], .35, glow("F9_edge", 6)), ICE, 0)
    lanes = [tint(wire("lane", [(x, 24, 3.6), (x, 44, 3.6), (DOC[0], 52, 3.6)], .35, glow("F9_edge", 6)), ICE, 0) for x in X]
    dust = Dust("d")
    move = camera(KEYS)

    def pose(T):
        move(T)
        far = ss(48.7, 49.6, T)
        for i, l in enumerate(base_l):
            k = far if i == 4 else max(.16, 1 - abs(T - START[i] - .8) / 2.0) * (1 - .6 * far)
            for o, e in l:
                o.data.energy = e * max(k, .02)
        pts = []
        # 1: the marker travels to its destination
        s = T - 41
        u = key(s, (.1, 0), (1.05, 1))
        sl.location.x = (X[0] + mix(-18, 17, u)) * MM
        lamp_of(sl, .3 + .5 * ss(.95, 1.15, s))
        lamp_of(goal, .12 + 1.2 * ss(.95, 1.1, s))
        pts += burst(T, 42.0, (X[0] + 17, -8, 9), 9, 9, 1, 60, .16, 1)
        # 2: the carousel turns until the right tool stands over the socket, then it drops in
        s = T - 43
        a = key(s, (.05, 0), (.9, 1))
        car.rotation_euler.z = math.radians(-144 * a)
        t = tools[2]
        t.location.z = -6.6 * MM * key(s, (.92, 0), (1.15, 1))
        lamp_of(sock, .12 + 1.3 * ss(1.1, 1.2, s))
        pts += burst(T, 44.13, (X[1], -17.5, 9), 9, 9, 2, 60, .16, 1)
        # 3: three dials turn against each other and line up
        s = T - 45
        for d, turn, end in zip(dials, (230, -310, 200), (.8, .95, 1.1)):
            k = key(s, (.05, 0), (end, 1))
            d.rotation_euler.z = math.radians(turn * (1 - k))
            lamp_of(d, .1 + 1.0 * ss(end - .03, end + .1, s))
        lamp_of(idx, .3 + 1.1 * ss(1.1, 1.2, s))
        # 4: the stops close in, the carriage slows its travel to what is left
        s = T - 47
        k = key(s, (.1, 0), (.95, 1))
        w = mix(17.5, 8.6, k)
        for q, sg in zip(st, (-1, 1)):
            q.location.x = (X[3] + sg * (w + (0 if s > 0 else 0))) * MM
            lamp_of(q, .2 + 1.1 * ss(.9, 1.05, s))
        cr.location.x = (X[3] + (w - 7.2) * math.sin(clamp(s, 0, 1.15) * 7.5) * (1 - ss(.9, 1.15, s))) * MM
        lamp_of(cr, .25 + 1.0 * ss(1.0, 1.15, s))
        # the stamp, and the plate that tips up to be read
        g = key(T, (48.95, 0), (50.0, 1), (51.1, 1), (51.9, 0) if T > 51 else (52, 1))
        up = key(T, (49.0, 0), (49.9, 1))
        low = -70 * key(T, (51.1, 0), (52, 1))
        for i, (e, n, wd) in enumerate(plates):
            s = T - START[i]
            hit = 1.28
            h = key(s, (.75, 1), (hit, 0), (hit + .05, 0), (hit + .4, 1))
            heads[i].location.z = mix(z0 + 4.6, 46, h) * MM
            hide(heads[i], T > 49.4 or s < .5 or s > 1.9)
            lit = ss(hit, hit + .06, s)
            for q in (n, wd):
                show(q, lit * (.8 + 1.2 * flash(hit, s, .4)), ICE if q is n else (.9, .95, 1))
            pts += burst(T, START[i] + hit, (X[i], 24, 6), 40, 14, 10 + i, 90, .15, 1)
            tip = key(s, (hit + .1, 0), (hit + .5, 1))
            a0, y0, zz = math.radians(52 * tip), 24, z0 + 1.6 + 6 * tip
            m0 = Matrix.Translation(Vector((X[i], y0, zz)) * MM) @ Matrix.Rotation(a0, 4, "X")
            row = 24 - i * 16
            m1 = Matrix.Translation(Vector((DOC[0], DOC[1], 42 + row + low)) * MM) @ Matrix.Rotation(math.radians(86), 4, "X")
            v = key(T, (48.95 + .1 * i, 0), (49.75 + .1 * i, 1))
            p0, q0, _ = m0.decompose()
            p1, q1, _ = m1.decompose()
            pos = p0.lerp(p1, v) + Vector((0, -14 * MM * math.sin(math.pi * v), 0))
            e.matrix_world = Matrix.LocRotScale(pos, q0.slerp(q1, v), None)
        for q in (frame, back, edge):
            q.location = Vector((DOC[0], DOC[1] + (1.6 if q is back else .4), 42 + low - 92 * (1 - up))) * MM
            q.rotation_euler.x = math.radians(86)
            q.hide_render = up < .01
        show(edge, 1.1 * ss(49.95, 50.2, T) * (1 - ss(51.4, 51.9, T)) + 1.4 * flash(50.0, T, .5))
        for i, l in enumerate(lanes):
            run(l, key(T, (48.75, 0), (49.3, 1)), 0, .9 * ss(48.75, 48.9, T) * (1 - ss(50, 50.5, T)))
        dust.set(pts)
    return pose
