"""Inside the key: housing, spring, stabilizer wire, the two copper contacts and the circuit board (S02 and S05, way in and out)."""
from base import *

KEYS = [
    cam(12.6, (22, -4, 4), 62, -30, 14, 24, 14, .03, 0), cam(13.25, (2, 0, 2.6), 60, -20, 11, 24, 16, 0, 0), cam(13.85, (-1.6, -2, 1.4), 42, -10, 9, 24, 16, 0, 0),
    cam(14.2, (-2.2, -3, .4), 38, -7, 9, 24, 16, 0, 0), cam(15, (46, -17, -4), 40, 30, 20, 24, 14, 0, 0),
    cam(23.0, (0, -1, 0), 42, 14, 7, 24, 16, 0, 0), cam(23.6, (4, 0, 8), 66, -14, 26, 24, 14, 0, 0),
    cam(54.5, (10, -3, 4), 58, 24, 13, 24, 14, 0, 0), cam(55.0, (0, -2, -1.6), 32, 4, 7, 24, 16, 0, 0),
    cam(59.7, (0, -2, -1.6), 32, 4, 7, 24, 16, 0, 0), cam(60.1, (4, 0, 8), 66, -14, 26, 24, 14, 0, 0)]


def shell(w, m):
    e = empty("cap")
    bm = K.bmesh.new()
    K.bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        s = 1 if v.co.z < 0 else .8
        v.co = Vector((v.co.x * (w - (0 if s == 1 else 5)), v.co.y * 18.2 * s + (0 if s == 1 else .6), v.co.z * 10.4 + 9.8)) * MM
    K.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.5 or f.normal.y < -.5], context="FACES")
    o = obj("walls", mesh(bm, m), None, e)
    q = o.modifiers.new("s", "SOLIDIFY")
    q.thickness, q.offset = 1.5 * MM, -1
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 1.1 * MM, 4
    obj("post", cyl_me(2.75, 8.6, m, 48, .2, z0=5.2), None, e)
    for x in (-24, 24):
        obj("post", cyl_me(2.75, 8.6, m, 48, .2, z0=5.2), None, e, (x, -1.5, 0))
    for x in range(-48, 49, 12):
        if abs(x) < w / 2 - 6 and x not in (0, -24, 24):
            obj("rib", box_me(1, 14, 3, m, .2, z0=11), None, e, (x, 0, 0))
    return e


def build():
    studio(floor=False)
    board(190, 110, 5, (20, 0, -5.1), 120, lambda x, y: abs(x + 20) < 12 and abs(y) < 12 or -23 < y < -9, 90)
    plate = M("graphite")
    obj("plate", box_me(190, 60, 1.5, plate, .3, z0=-1.5), None, None, (0, 38.2, 0))
    for x in (-62.6, 57.6):
        obj("plate", box_me(90 if x < 0 else 80, 15, 1.5, plate, .3, z0=-1.5), None, None, (x - 6 * (x < 0) + 11 * (x > 0), .7, 0))
    for x in (-13.6, 13.6):
        obj("plate", box_me(12, 15, 1.5, plate, .3, z0=-1.5), None, None, (x, .7, 0))
    for nm in ("sw_base", "sw_lip", "sw_top"):
        part(nm)
    stem = part("sw_stem")
    la, lb = part("sw_leaf_a", at=(0, -3.1, 0)), part("sw_leaf_b", at=(-8.8, -3.1, 0))
    houses = [part("stab_house", at=(x, 1.7, 0)) for x in (-24, 24)]
    stabs = [part("stab_stem", at=(x, 0, 0)) for x in (-24, 24)]
    wr = mat("F9_wire", (.7, .72, .76), .16, 1, .05, .02)
    wire_ = tube("wire", [(-24, 3, 2.2), (-24, -4, 1.7), (-23.2, -5.6, 1.6), (-21, -6, 1.6), (21, -6, 1.6), (23.2, -5.6, 1.6), (24, -4, 1.7), (24, 3, 2.2)], .8, wr)
    turns, pts = 7, []
    for i in range(turns * 24 + 1):
        a = i / 24 * 2 * math.pi
        pts.append((2.15 * math.cos(a), .2 + 2.15 * math.sin(a), 5.2 * i / (turns * 24)))
    spring = wire("spring", pts, .24, mat("F9_spring", (.8, .66, .4), .2, 1, .04, .02))
    caps = {"space": shell(118, mat("F9_capw", (.36, .37, .39), .5, 0, .05, .08, trans=0)), "enter": shell(62, mat("F9_capt", (.004, .2, .205), .48, 0, .05, .08))}
    path = [(-9.4, -4.4, -5.0), (-9.4, -11, -5.0), (-5, -15.4, -5.0), (20, -15.4, -5.0), (26, -18, -5.0), (90, -18, -5.0)]
    wire("lane", path, .2, M("copper")).scale.z = 1
    pulse = tint(wire("pulse", path, .26, glow("F9_pulse", 7)), ICE, 0)
    spark = Dust("spark", strength=30)
    seam = tint(obj("seam", box_me(100, .6, .5, glow("F9_glow", 5), .1), None, None, (0, 10, 15.6)), BLUE, 0)
    three = K.three((0, -2, 0), 46, 1.7)
    card((-30, -40, -3), (0, 0, 0), (40, 10), .05, ICE)
    back = card((0, 26, 7), (0, 0, 2), (90, 5), .09, (.35, .6, 1))
    tip = bpy.data.lights.new("tip", "POINT")
    tip.color, tip.shadow_soft_size = ICE, .001
    tl = bpy.data.objects.new("tip", tip)
    bpy.context.scene.collection.objects.link(tl)
    move = camera(KEYS)

    def pose(T):
        move(T)
        space = T < 30
        for k, e in caps.items():
            hide(e, (k == "space") != space)
        d = 3.2 * (key(T, (13.2, 0), (14.0, 1), (23.2, 1), (23.5, 0)) if space else key(T, (54.4, .1), (54.8, 1), (59.8, 1), (60.05, 0)))
        for e in (*caps.values(), stem, *stabs):
            e.location.z = -d * MM
        spring.location.z = -3.6 * MM
        spring.scale.z = (4.4 - d) / 5.2 + .18
        wire_.rotation_euler.x = math.radians(d * 1.6)
        shut = ss(1.6, 3.0, d)
        lb.location.x = (-8.1 - .45 * shut) * MM
        t0 = 13.98 if space else 54.78
        f = flash(t0, T, .8)
        on = ss(t0 - .02, t0 + .05, T) * (1 - ss(23.2, 23.4, T) if space else 1 - ss(59.8, 60, T))
        tip.energy = .012 * f + .0025 * on
        tl.location = Vector((-4.4, -4.6, 2)) * MM
        spark.set(burst(T, t0, (-4.4, -3.4, 2), .6, .6, 5, 60, .05, 1) + ([(-4.4, -4.35, 2, .16, f + .25 * on)] if on else []))
        u = (T - 14.08) / .85
        run(pulse, u, u - .3, 1 if space and 0 < u < 1.3 else 0)
        if space and 0 < u < 1:
            L = [0]
            for a, b in zip(path, path[1:]):
                L.append(L[-1] + (Vector(b) - Vector(a)).length)
            s = u * L[-1]
            i = max(j for j in range(len(path) - 1) if L[j] <= s)
            tl.location = (Vector(path[i]).lerp(Vector(path[i + 1]), (s - L[i]) / (L[i + 1] - L[i])) + Vector((0, 0, 1.6))) * MM
            tip.energy = .01
        show(seam, .7 * (1 - shut))
    return pose
