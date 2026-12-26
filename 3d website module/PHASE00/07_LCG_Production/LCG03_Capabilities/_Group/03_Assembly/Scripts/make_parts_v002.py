"""LCG03 + LCG04: writes the Sculta source of every new part of the three interiors and builds it (.sculta -> .glb).
python make_parts.py [v001]
x right, y away from the viewer, z up. A part stands on z = 0 at its own origin; turning parts turn about their origin.
Named object__surface__n: pieces that overlap stay separate solids here and are joined in Blender (build_world.py)."""
import subprocess
import sys
from math import cos, pi, sin
from pathlib import Path

HOME = Path(__file__).resolve().parents[1] / "Sculta"
SCULTA = r"F:\3d-stack\sculta\target\release\sculta.exe"
V = sys.argv[1] if len(sys.argv) > 1 else "v001"
P = {}


def n(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) > .00005 else "0"


def box(x, y, z, w, d, h, b=.02):
    b = min(b, w / 4, d / 4, h / 4)
    return f"box({n(w)},{n(d)},{n(h)})|bevel(all,{n(b)},segs=2)|move({n(x)},{n(y)},{n(z + h / 2)})"


def cyl(x, y, z, r, h, segs=40, b=0):
    e = f"|bevel(sharp,{n(b)},segs=2)" if b else ""
    return f"cyl({n(r)},{n(h)},segs={segs}){e}|move({n(x)},{n(y)},{n(z + h / 2)})"


def rod(axis, x, y, z, r, h, segs=28):
    """Cylinder along x or y, centred."""
    return f"cyl({n(r)},{n(h)},segs={segs},axis={axis})|move({n(x)},{n(y)},{n(z)})"


def ball(x, y, z, r, segs=24):
    return f"sphere({n(r)},segs={segs})|move({n(x)},{n(y)},{n(z)})"


def pts(q):
    return "[" + ",".join("(" + ",".join(n(c) for c in p) + ")" for p in q) + "]"


def lathe(points, x=0, y=0, z=0, segs=48):
    return f"revolve({pts(points)},segs={segs})|move({n(x)},{n(y)},{n(z)})"


def ring(x, y, z, ro, ri, h, b=.012, segs=48):
    return lathe([(ri + b, 0), (ro - b, 0), (ro, b), (ro, h - b), (ro - b, h), (ri + b, h), (ri, h - b), (ri, b), (ri + b, 0)], x, y, z, segs)


def flat(loop, z, h, holes=()):
    """Outline seen from above."""
    hs = f",holes=[{','.join(pts(q) for q in holes)}]" if holes else ""
    return f"extrude2d({pts(loop)},{n(z)},{n(z + h)}{hs})"


def front(loop, y0, depth, holes=()):
    """Outline seen by the viewer (x right, second value up), front face at y0."""
    hs = f",holes=[{','.join(pts(q) for q in holes)}]" if holes else ""
    return f"extrude2d({pts(loop)},{n(-y0 - depth)},{n(-y0)}{hs})|rot(90,0,0)"


def tube(points, r):
    return f"tube({pts(points)},r={n(r)})"


def arc(cx, cy, r, a0, a1, k=16):
    return [(cx + r * cos((a0 + (a1 - a0) * i / k) * pi / 180), cy + r * sin((a0 + (a1 - a0) * i / k) * pi / 180)) for i in range(k + 1)]


def circ(cx, cy, r, k=28):
    return arc(cx, cy, r, 0, 360 - 360 / k, k - 1)


def rr(w, d, r, x=0, y=0, k=6):
    """Rounded rectangle."""
    out = []
    for cx, cy, a in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        out += arc(x + cx, y + cy, r, a, a + 90, k)
    return out


def bolt(x, y, z, r=.045):
    return [cyl(x, y, z, r * 1.5, r * .4, 24), cyl(x, y, z + r * .3, r, r * 1.1, 6)]


def bolts(z, spots, r=.045):
    return [b for x, y in spots for b in bolt(x, y, z, r)]


def corners(w, d):
    return [(s * w / 2, t * d / 2) for s in (-1, 1) for t in (-1, 1)]


def add(name, *items):
    flatter = []
    for i in items:
        flatter += i if isinstance(i, list) else [i]
    P.setdefault(name, []).extend(flatter)


def helix(r, h, turns, w, k=16):
    m = int(turns * k)
    p = []
    for i in range(m + 1):
        t = i / m
        # closed end coils, like a real compression spring
        e = 1.1 / turns
        z = t * .56 if t < e else 1 - (1 - t) * .56 if t > 1 - e else e * .56 + (t - e) / (1 - 2 * e) * (1 - 1.12 * e)
        p.append((r * cos(2 * pi * turns * t), r * sin(2 * pi * turns * t), z * h))
    return tube(p, w)


# ------------------------------------------------------------------ used everywhere
add("lamp__dark", cyl(0, 0, 0, .1, .05, 32, .01), ring(0, 0, .04, .085, .062, .04, .006))
add("lamp__lens", lathe([(0, 0), (.06, 0), (.06, .04), (.045, .085), (.02, .1), (0, .102)], z=.04, segs=28))
add("spring__steel", helix(.3, 1, 7, .035))
add("spring_s__steel", helix(.085, .5, 6, .014, 12))
for name, z, surf in (("gear_l", 32, "brass"), ("gear_m", 20, "steel"), ("gear_s", 12, "brass")):
    R = z * .04
    add(f"{name}__{surf}", f"gear({z},module=.08,h=.18,bore=.1)" + (f"|cut(cyl({n(R * .2)},1,segs=28)|move({n(R * .57)},0,0)|radial({6 if z > 20 else 5},axis=z))" + "".join(f"|cut({ring(0, 0, h, R * .84, R * .3, .06, .01)})" for h in (.055, -.115)) if z > 12 else "") + "|move(0,0,.09)")
    add(f"{name}__dark", ring(0, 0, -.05, .17, .085, .28), cyl(0, 0, -.12, .085, .44, 24, .01))
add("post__dark", cyl(0, 0, 0, .16, .06, 32, .012), cyl(0, 0, .05, .08, .5, 24))
add("rail__steel", front([(-.05, 0), (.05, 0), (.05, .02), (.018, .035), (.018, .1), (.04, .115), (.04, .15), (-.04, .15), (-.04, .115), (-.018, .1), (-.018, .035), (-.05, .02)], -2, 4) + "|rot(0,0,90)")
add("strip__copper", box(0, 0, 0, 1, .09, .025, .005))
add("plate__grey", box(0, 0, 0, 1, 1, .1, .02))
add("bench__dark", box(0, 0, .78, 3, 1.7, .12, .025), *[box(x, y, 0, .16, .16, .8) for x, y in corners(2.6, 1.3)], box(0, 0, .22, 2.5, .08, .08), box(0, .6, .62, 2.6, .06, .16))
add("bench__steel", box(0, 0, .895, 2.86, 1.56, .025, .006), bolts(.915, corners(2.7, 1.4), .03), *[cyl(x, y, 0, .13, .04, 28, .01) for x, y in corners(2.6, 1.3)])
add("bench__copper", box(0, -.79, .7, 2.6, .03, .05, .006))
# overhead gantry: beam, trolley, long rod that slides through it, gripper with separate fingers
add("beam__grey", box(0, 0, 0, 5, .2, .3, .02), *[box(x, 0, -3.1, .2, .22, 3.2, .025) for x in (-2.4, 2.4)], *[box(x, 0, -3.13, .5, .5, .06) for x in (-2.4, 2.4)])
add("beam__steel", box(0, -.12, .05, 4.6, .05, .05, .008), box(0, -.12, .2, 4.6, .05, .05, .008), *[b for x in (-2.4, 2.4) for b in bolts(-3.07, [(x + a, c) for a, c in corners(.36, .36)], .03)])
add("trolley__dark", box(0, -.26, -.06, .46, .24, .42, .03))
add("trolley__steel", *[rod("y", x, -.4, z, .05, .06) for x in (-.15, .15) for z in (.05, .25)])
add("trolley__copper", box(0, -.385, .12, .12, .02, .06, .005))
add("rod__steel", cyl(0, 0, 0, .05, 2.6, 24, .008))
add("grip__dark", box(0, 0, 0, .3, .2, .16), cyl(0, 0, .15, .09, .1, 28, .01))
add("grip__steel", box(0, 0, -.03, 1.1, .1, .04, .008))
add("finger__steel", front([(-.03, 0), (.03, 0), (.03, -.2), (-.02, -.34), (-.05, -.34), (-.05, -.28), (-.03, -.2)], -.05, .1))
add("finger__rubber", box(-.055, 0, -.35, .02, .11, .09, .005))
add("stylus__steel", lathe([(0, 0), (.012, .03), (.05, .22), (.05, .5), (.075, .52), (.075, .9), (.05, .93), (0, .93)], segs=32))
add("stylus__copper", ring(0, 0, .56, .08, .06, .05, .005))
# arch that things pass under: gate, reader, scanner
add("arch__grey", *[box(s * .62, 0, 0, .16, .4, 1.0, .03) for s in (-1, 1)], box(0, 0, .95, 1.4, .42, .2, .035))
add("arch__dark", box(0, 0, .93, .96, .3, .04, .008), *[box(s * .535, 0, .3, .02, .28, .5, .005) for s in (-1, 1)])
add("archbar__lens", box(0, 0, 0, .86, .2, .02, .004))
add("arch__steel", *[b for s in (-1, 1) for b in bolts(1.14, [(s * .6, -.13), (s * .6, .13)], .025)])
add("arch__copper", box(0, -.215, 1.02, .7, .012, .04, .004))
# lever with a ball, turning about its foot; dial and needle; readiness contact
add("lever__dark", cyl(0, 0, -.06, .11, .12, 28, .012))
add("lever__steel", cyl(0, 0, 0, .03, .6, 20, .005))
add("lever__rubber", ball(0, 0, .64, .085))
add("dial__dark", "cyl(.42,.16,segs=64,axis=y)|bevel(sharp,.02,segs=2)", box(0, .02, -.62, .14, .1, .34))
add("dial__white", rod("y", 0, -.086, 0, .355, .012, 64))
add("dial__ink", *[f"({box(0, -.095, .26, .02 if i % 2 else .03, .008, .05 if i % 2 else .08, .002)})|rot(0,{-120 + i * 24},0)" for i in range(11)])
add("dial__steel", f"revolve([(.36,0),(.42,0),(.42,.05),(.37,.03),(.36,0)],segs=64)|rot(90,0,0)|move(0,-.075,0)", rod("y", 0, -.11, 0, .035, .05))
add("needle__signal", front([(-.018, -.07), (.018, -.07), (.006, .29), (-.006, .29)], -.108, .012))
add("contact__dark", box(0, 0, 0, .3, .24, .14))
add("contact__copper", f"({box(0, 0, .13, .1, .2, .03, .006)})", f"({box(0, 0, 0, .1, .03, .24, .006)})|rot(-18,0,0)|move(0,.09,.12)")
add("arrow__copper", flat([(-.2, -.05), (.05, -.05), (.05, -.13), (.24, 0), (.05, .13), (.05, .05), (-.2, .05)], 0, .02))

# ------------------------------------------------------------------ inside the Codex Micro
q = rr(2.3, 2.3, .16)
add("sw_base__dark", flat(q, 0, .5, [rr(1.9, 1.9, .1)]), flat(q, 0, .08), *[box(s * 1.17, t * .55, .12, .12, .3, .5, .02) for s in (-1, 1) for t in (-1, 1)])
add("sw_base__steel", *[box(s * .3, -1.17, .1, .12, .06, .5, .01) for s in (-1, 1)])
add("sw_top__clear", flat(rr(2.05, 2.05, .16), .5, .82, [rr(1.88, 1.88, .1)]), flat(rr(2.05, 2.05, .16), 1.3, .07, [rr(.98, .98, .12)]))
add("stem__blue", flat(rr(.84, .84, .1), 0, .5), cyl(0, 0, -.42, .13, .44, 28), box(0, 0, .48, .52, .16, .36, .02), box(0, 0, .48, .16, .52, .36, .02), flat(rr(1.2, 1.2, .08), -.02, .1))
add("foot__steel", ring(0, 0, 0, .42, .15, .08))
# key 01: carrier with keyed recess, leads, three notched leaves on rods, the slide that brings them
add("carrier__grey", front([(-.9, 0), (.9, 0), (.9, .55), (.42, .55), (.42, .22), (.16, .22), (.16, .36), (-.06, .36), (-.06, .22), (-.42, .22), (-.42, .55), (-.9, .55)], -.42, .84))
add("carrier__dark", *[box(s * .66, 0, .54, .34, .62, .05, .01) for s in (-1, 1)])
add("carrier__steel", *[b for s in (-1, 1) for b in bolts(.58, [(s * .66, -.2), (s * .66, .2)], .035)])
add("lead__copper", box(.8, 0, .59, .62, .5, .05, .012), box(1.09, 0, 0, .05, .5, .64, .012), box(1.4, 0, 0, .66, .5, .05, .012), box(2.4, 0, 0, 1.6, .16, .03, .006))
notch = {"a": [(.08, 0), (.08, .14), (-.02, .14), (-.02, 0)], "b": [(.17, 0), (.17, .15), (-.07, .15), (-.07, 0)], "c": [(.02, 0), (-.13, .2), (-.28, 0)]}
for k, cut in notch.items():
    add(f"leaf_{k}__copper", front([(-.4, 0)] + [(-.4, .47), (.4, .47), (.4, 0)] + cut, -.36, .72), *[box(s * .55, 0, .42, .4, .5, .05, .012) for s in (-1, 1)])
    add(f"leaf_{k}__dark", box(0, 0, .465, .42, .4, .1))
    add(f"leaf_{k}__steel", cyl(0, 0, .55, .055, 1.07, 24, .008), cyl(0, 0, 1.6, .13, .06, 28, .012))
add("feeder__steel", box(0, .13, 0, 5.4, .08, .22), box(0, -.13, 0, 5.4, .08, .22), *[box(x, 0, 0, .1, .22, .22) for x in (-2.65, -.75, .75, 2.65)])
add("feeder__dark", *[box(x, 0, -.03, .34, .36, .28, .03) for x in (-1.5, 0, 1.5)])
add("tower__grey", box(0, 0, 0, .3, .3, 2.0, .03), box(0, 0, 0, .6, .6, .1, .02))
add("tower__steel", bolts(.1, corners(.44, .44), .035), box(0, -.16, .3, .08, .02, 1.5, .004))
# key 02: plan, guide sleeve, jaws
add("plan__dark", flat(rr(3.2, 2.5, .12), 0, .1))
add("plan__steel", bolts(.1, corners(2.9, 2.2), .035))
add("sleeve__brass", ring(0, 0, 0, .3, .17, .75, .02), ring(0, 0, 0, .42, .17, .07, .01))
add("jaw__steel", box(.35, 0, 0, .5, .5, .24, .02), box(.08, 0, .05, .12, .34, .14, .01))
add("jaw__dark", rod("x", .95, 0, .12, .06, .9), box(1.3, 0, 0, .3, .4, .3))
# key 03: three ways
A = 32 * pi / 180
add("junction__dark", flat([(-3.3, -.55), (.4, -.55), (2.55, -1.95), (3.1, -1.12), (1.35, 0), (3.3, 0), (3.3, .55), (-3.3, .55)], 0, .12))


def wall(x0, y0, x1, y1):
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
    from math import atan2
    return f"box({n(L)},.07,.24)|bevel(all,.012,segs=2)|rot(0,0,{n(atan2(y1 - y0, x1 - x0) * 180 / pi)})|move({n((x0 + x1) / 2)},{n((y0 + y1) / 2)},.22)"


add("junction__steel", wall(-3.2, .27, 3.2, .27), wall(-3.2, -.27, -.05, -.27), wall(1.02, -.27, 3.2, -.27), wall(.06, -.27, 2.42, -1.75), wall(1.02, -.27, 2.72, -1.33))
add("junction__copper", box(-1.6, 0, .12, 3.2, .1, .02, .004), box(1.7, 0, .12, 3, .1, .02, .004), f"box(3,.1,.02)|rot(0,0,{n(-A * 180 / pi)})|move(1.35,-.84,.13)")
add("diverter__brass", flat([(-.06, .05), (0, .07), (1.0, .03), (1.0, -.03), (0, -.07), (-.06, -.05)], .14, .2))
add("diverter__dark", cyl(0, 0, .1, .1, .32, 28, .012))
add("bead_round__copper", lathe([(0, -.17), (.09, -.15), (.15, -.09), (.17, 0), (.15, .09), (.09, .15), (0, .17)], segs=36), ring(0, 0, -.03, .185, .15, .06, .01))
add("bead_odd__steel", "cyl(.2,.26,segs=6)|bevel(all,.025,segs=2)", "cyl(.13,.34,segs=3)|bevel(all,.015)")
add("review__grey", box(0, 0, 0, .9, .8, .14), box(.38, 0, .1, .12, .8, .4), *[box(0, s * .36, .1, .7, .08, .2) for s in (-1, 1)])
add("review__copper", *[box(.3, s * .16, .16, .05, .1, .22, .01) for s in (-1, 1)])
# key 04: sliders on lanes, timing wheel, latch
add("lane__dark", box(0, 0, 0, 3.4, .5, .1), *[box(0, s * .21, .08, 3.4, .06, .16, .012) for s in (-1, 1)])
add("slider__steel", box(-.2, 0, 0, 1.7, .24, .16), cyl(-.75, 0, .14, .075, .24, 28, .01), box(.72, 0, .03, .2, .1, .1, .015))
add("slider__copper", box(.1, 0, .155, .7, .1, .015, .004))
add("wheel__brass", flat(circ(0, 0, 1.0, 72), 0, .12, [circ(0, 0, .16, 28)] + [arc(0, 0, .82, a, a + s, 14) + arc(0, 0, .66, a + s, a, 14) for a, s in ((10, 62), (110, 95), (240, 62))]))
add("wheel__steel", *[cyl(1.0 * cos(i * pi / 24), 1.0 * sin(i * pi / 24), 0, .035, .12, 14) for i in range(48)], ring(0, 0, .1, .26, .1, .08))
add("wheel__dark", cyl(0, 0, -.2, .1, .5, 28, .012))
add("plinth__dark", box(0, 0, 0, 4.7, 2.9, .75, .05), box(0, 0, .1, 4.74, 2.94, .04, .01))
add("plinth__steel", bolts(.75, corners(4.4, 2.6), .035))
add("cam__brass", "cyl(.45,.2,segs=64,axis=y)|cut(cyl(.09,1,segs=24,axis=y)|move(-.2,0,.12))|cut(cyl(.09,1,segs=24,axis=y)|move(-.2,0,-.12))|bevel(sharp,.012)|move(.28,0,0)")
add("shaft__steel", rod("y", 0, -.1, 0, .09, 3.0, 32), *[rod("y", 0, y, 0, .15, .06, 32) for y in (-1.3, -.4, .4, 1.25)])
add("shaft__grey", *[box(0, y, -.68, .34, .14, .9, .03) for y in (-1.22, 1.22)])
add("latch__grey", box(0, 0, 0, .4, 2.6, .36, .03), box(.26, 0, 0, .3, 1.1, .2))
add("latch__copper", *[box(-.2, y, .06, .03, .26, .18, .008) for y in (-.8, 0, .8)])
add("bar__copper", box(0, 0, 0, .16, 2.3, .1, .02), *[cyl(0, y, .08, .05, .06, 24, .008) for y in (-.8, 0, .8)])
# key 05: racks, fan, busbars, changeover relay
add("rack__dark", *[box(x, y, 0, .07, .07, 2.3, .01) for x, y in corners(.93, .83)], box(0, 0, 2.23, 1, .9, .07), box(0, 0, 0, 1, .9, .09), *[box(s * .485, 0, .1, .012, .74, 2.1, .003) for s in (-1, 1)])
add("rack__steel", *[box(s * .42, -.4, .1, .03, .02, 2.1, .004) for s in (-1, 1)])
add("unit__grey", box(0, .02, 0, .8, .8, .17, .012))
add("unit__dark", *[box(-.1 + i * .045, -.385, .035, .022, .01, .1, .003) for i in range(9)], *[box(s * .43, -.385, .02, .05, .02, .13, .005) for s in (-1, 1)])
add("unit__copper", box(-.27, -.386, .05, .08, .01, .07, .003))
add("led__lens", box(0, 0, 0, .035, .012, .02, .003))
add("fan__dark", f"revolve([(.4,-.07),(.46,-.07),(.46,.07),(.4,.07),(.4,-.07)],segs=64)|rot(90,0,0)", *[f"box(.8,.02,.03)|rot(0,{a},0)|move(0,.06,0)" for a in (0, 60, 120)], *[box(s * .42, 0, t * .42 - .05, .1, .14, .1, .01) for s in (-1, 1) for t in (-1, 1)])
add("rotor__grey", "cyl(.13,.12,segs=36,axis=y)|bevel(sharp,.02,segs=2)", *[f"sheet([[(.11,-.045,-.05),(.11,.03,.06)],[(.24,-.05,-.04),(.24,.025,.1)],[(.385,-.045,.0),(.385,.015,.15)]],t=.012)|rot(0,{i * 360 / 9},0)" for i in range(9)])
add("rotor__copper", rod("y", 0, -.062, 0, .06, .01))
add("busbar__copper", box(0, 0, 0, 6.2, .06, .2, .012), *[cyl(x, 0, .19, .045, .05, 6) for x in (-2.8, -1.4, 0, 1.4, 2.8)])
add("busbar__dark", *[box(x, .08, -.06, .14, .18, .32) for x in (-2.1, -.7, .7, 2.1)])
add("comb__dark", box(0, 0, 0, .9, .1, .08, .012), *[box(-.4 + i * .1, 0, .07, .03, .1, .12, .008) for i in range(9)])
for k, sx, y0 in (("a", 1, .3), ("b", -1, .62)):
    add(f"feed_{k}__rubber", *[f"tube(bezier([({n(x + sx * .28)},-1.55,{y0 + .12}),({n(x + sx * .28)},-1.6,{y0 + .7}),({n(x + sx * .22)},-.8,{1.1 if k == 'a' else 1.5}),({n(x + sx * .22)},-.08,{.75 if k == 'a' else 1.02})],segs=28),r=.045)" for x in (-1.25, 0, 1.25)])
    add(f"feed_{k}__copper", *[cyl(x + sx * .28, -1.55, y0 + .06, .07, .09, 24, .01) for x in (-1.25, 0, 1.25)], *[box(x + sx * .22, -.1, (.75 if k == 'a' else 1.02) - .05, .13, .08, .1, .01) for x in (-1.25, 0, 1.25)])
add("relay__grey", box(0, 0, 0, 1.3, .9, .16, .03), box(0, .3, .14, 1.1, .16, .4, .025))
add("relay__copper", *[box(x, -.1, .14, .16, .3, .2, .012) for x in (-.5, .5)], cyl(0, .02, .15, .07, .3, 28, .01))
add("relay__steel", bolts(.16, corners(1.14, .74), .03))
add("relay_arm__copper", box(0, 0, 0, .09, .05, .62, .012), ball(0, 0, .6, .07))
add("relay_arm__rubber", cyl(0, 0, .62, .06, .22, 24, .012))
# key 06: cartridge under four pins, lock barrel
add("cartridge__grey", front([(-1.5, 0), (1.5, 0), (1.5, .5)] + [p for x in (1.05, .35, -.35, -1.05) for p in ((x + .12, .5), (x + .12, .3), (x - .12, .3), (x - .12, .5))] + [(-1.5, .5)], -.4, .8))
add("cartridge__dark", box(-1.62, 0, .06, .26, .6, .38, .04), box(0, -.405, .1, 2.5, .015, .12, .004))
add("cartridge__copper", box(1.42, 0, .1, .2, .5, .1, .012))
tri = [(-.09, -.07), (.09, -.07), (0, .1)]
for i, shape in enumerate((circ(0, 0, .09, 24), rr(.16, .16, .02), tri, [(0, -.11), (.1, 0), (0, .11), (-.1, 0)])):
    add(f"mark_{i}__brass", front(shape, 0, .02))
    add(f"pin_{i}__brass", cyl(0, 0, 0, .085, .5, 28, .02), cyl(0, 0, .46, .13, .08, 28, .012), front(shape, -.12, .02) + "|move(0,0,.72)")
    add(f"pin_{i}__steel", cyl(0, 0, .5, .045, .5, 24, .006))
add("lockbody__dark", box(0, .52, 0, 3.5, .16, 1.5, .03), box(0, 0, 1.38, 3.5, 1.1, .14, .03), box(-1.72, .3, 0, .14, .5, 1.5, .025))
add("lockbody__steel", *[ring(x, 0, 1.5, .16, .06, .06) for x in (-1.05, -.35, .35, 1.05)], bolts(1.52, corners(3.2, .8), .035), box(0, 0, -.02, 3.6, .9, .05, .01))
add("barrel__brass", "cyl(.36,.7,segs=64,axis=x)|cut(box(.3,.12,.56)|move(.3,0,0))|bevel(sharp,.012)")
add("barrel__dark", f"revolve([(.38,-.24),(.52,-.24),(.52,.2),(.38,.2),(.38,-.24)],segs=64)|rot(0,90,0)", box(0, 0, -.62, .4, .7, .2))

# ------------------------------------------------------------------ the workshop
add("column__copper", lathe([(0, 0), (.3, 0), (.3, .1), (.24, .16), (.19, .2), (.19, 6.6), (.26, 6.7), (.3, 6.9), (0, 6.9)], segs=40), *[ring(0, 0, z, .215, .17, .06) for z in (.9, 1.0, 3.4, 5.9)])
add("column__dark", box(0, 0, 0, .9, .9, .08), *[b for b in bolts(.08, corners(.7, .7), .05)])
add("finwall__dark", box(0, .3, 0, 3.2, .16, 5, .03), *[box(-1.5 + i * .2, -.02, .15, .05, .56, 4.7, .012) for i in range(16)])
add("finwall__copper", *[rod("x", 0, -.02, z, .06, 3.1) for z in (.8, 2.0, 3.2, 4.4)])
add("truss__dark", *[box(0, s * .2, z, 14, .07, .07, .012) for s in (-1, 1) for z in (0, .5)], *[f"box(.7,.04,.04)|rot(0,{45 * (-1) ** i},0)|move({n(-6.75 + i * .5)},{s * .2},.28)" for i in range(28) for s in (-1, 1)])
add("ceiling_lamp__dark", box(0, 0, .03, 2.6, .34, .1))
add("ceiling_lamp__lens", box(0, 0, 0, 2.5, .24, .04, .008))
add("leafwall__copper", f"sheet([[(-.35,0,0),(.35,0,0)],[(-.35,.1,1.4),(.35,.1,1.4)],[(-.3,-.12,2.7),(.3,-.12,2.7)],[(-.2,-.75,3.4),(.2,-.75,3.4)],[(-.12,-1.15,3.2),(.12,-1.15,3.2)]],t=.07)")
add("leafwall__dark", box(0, 0, 0, .95, .5, .3))
add("panel__grey", box(0, 0, 0, 6.4, .14, 3.6, .04), *[box(x, .1, -.5, .22, .2, 4.2, .03) for x in (-2.7, 2.7)])
add("panel__steel", *[f"{b}|rot(90,0,0)|move(0,-.07,1.8)" for b in bolts(0, corners(6.1, 3.3), .04)])
add("panel__dark", *[box(0, -.075, z, 5.6, .02, .03, .004) for z in (.35, 3.25)])
add("axle__steel", rod("y", 0, -.2, 0, .085, .56, 28), rod("y", 0, -.02, 0, .2, .1, 36))
# modules: one base, three pin keys, four tops
add("mod_base__grey", box(0, 0, .12, .76, .76, .3, .04))
add("mod_base__copper", *[cyl(x, y, 0, .035, .14, 20, .006) for x in (-.24, -.08, .08, .24) for y in (-.24, .24)], box(0, -.385, .24, .5, .012, .03, .003))
add("mod_base__dark", box(0, 0, .3, .77, .77, .03, .008))
for k, s in (("a", rr(.2, .2, .02)), ("b", tri), ("c", circ(0, 0, .1, 24))):
    add(f"key_{k}__brass", flat(s, 0, .13))
add("top_process__steel", box(0, 0, .42, .5, .5, .1, .02))
add("top_process__dark", *[box(-.2 + i * .1, 0, .51, .035, .46, .16, .006) for i in range(5)])
add("top_comms__copper", *[ring(0, 0, .44 + i * .05, .24, .2, .035, .008) for i in range(5)])
add("top_comms__dark", cyl(0, 0, .42, .12, .32, 32, .02))
add("top_test__dark", cyl(0, 0, .42, .28, .16, 48, .02))
add("top_test__white", cyl(0, 0, .575, .23, .012, 48))
add("top_test__signal", box(.04, 0, .59, .2, .02, .012, .003))
add("top_plan__brass", "gear(16,module=.03,h=.1,bore=.07)|move(-.06,0,.5)", "gear(10,module=.03,h=.1,bore=.05)|move(.33,0,.5)|move(-.06,0,0)")
add("top_plan__dark", cyl(-.06, 0, .42, .06, .2, 20, .008), cyl(.27, 0, .42, .045, .2, 20, .008), box(0, 0, .42, .6, .56, .03, .008))
add("top_blank__steel", box(0, 0, .42, .44, .44, .06, .02))
add("collar__steel", flat(rr(.98, .98, .12), 0, .1, [rr(.8, .8, .06)]))
add("collar__copper", *[box(s * .47, 0, .02, .08, .22, .12, .012) for s in (-1, 1)], *[box(0, s * .47, .02, .22, .08, .12, .012) for s in (-1, 1)])
add("socket__dark", flat(rr(1.12, 1.12, .1), 0, .16, [rr(.8, .8, .06)]), flat(rr(1.12, 1.12, .1), 0, .05))
add("socket__copper", *[ring(x, y, .05, .06, .038, .05, .006, 20) for x in (-.24, -.08, .08, .24) for y in (-.24, .24)])
add("socket__steel", bolts(.16, corners(.96, .96), .025))
add("sled__dark", box(0, 0, .16, 2.3, 2.1, .12, .03))
add("sled__steel", *[rod("y", x, y, .1, .1, .1) for x in (-.8, .8) for y in (-.95, .95)], bolts(.28, corners(2.1, 1.9), .03))
add("sled__copper", box(0, 0, .275, 2.0, .06, .02, .004), box(0, 0, .275, .06, 1.8, .02, .004))
add("cart__dark", box(0, 0, .14, .98, .92, .1, .025))
add("cart__steel", *[rod("y", x, y, .09, .09, .07) for x in (-.33, .33) for y in (-.42, .42)])
add("part__grey", cyl(0, 0, 0, .3, .22, 48, .02), cyl(0, 0, .2, .18, .2, 40, .015))
add("part__brass", ring(0, 0, .215, .29, .19, .08), *[cyl(.24 * cos(i * pi / 3), .24 * sin(i * pi / 3), .29, .025, .03, 14) for i in range(6)])
add("shelf__dark", *[box(x, y, 0, .08, .08, 3, .012) for x, y in corners(3.1, .9)], *[box(0, 0, z, 3.2, 1, .06, .015) for z in (.2, 1.1, 2.0, 2.9)])
add("probe__grey", box(0, 0, .5, .3, .3, .3, .03), cyl(0, 0, .3, .1, .22, 32, .015))
add("probe__lens", cyl(0, 0, .28, .07, .03, 28))
add("mount__dark", box(0, 0, 0, 1.8, 1.4, .14, .03), *[box(s * .72, 0, .1, .14, 1.1, .5, .025) for s in (-1, 1)])
add("mount__steel", cyl(0, 0, .12, .2, .3, 40, .015), cyl(0, 0, .4, .1, .16, 6), bolts(.14, corners(1.1, 1.2), .03))
add("blank__steel", box(0, 0, 0, 1.2, .9, .08, .015))
add("template__steel", flat(rr(1.2, .9, .03), 0, .08, [rr(.42, .42, .03, 0, 0, 3), circ(-.42, 0, .09, 20), circ(.42, 0, .09, 20)]))
add("cutter__dark", cyl(0, 0, .3, .13, .4, 36, .02))
add("cutter__steel", lathe([(0, 0), (.02, 0), (.03, .03), (.03, .18), (.08, .2), (.08, .32), (0, .32)], segs=24))
add("load__rubber", "revolve([(.36,-.09),(.5,-.09),(.54,-.05),(.54,.05),(.5,.09),(.36,.09),(.36,-.09)],segs=64)|rot(90,0,0)")
add("load__steel", "cyl(.1,.3,segs=32,axis=y)|bevel(sharp,.015)", *[f"box(.7,.08,.09)|bevel(all,.015)|rot(0,{a},0)" for a in (0, 60, 120)])
add("turntable__dark", cyl(0, 0, 0, .56, .1, 64, .02))
add("turntable__copper", ring(0, 0, .09, .54, .5, .02, .004, 64))
add("teststrip__steel", box(0, 0, 0, .5, .03, .7, .01), box(0, .08, 0, .3, .2, .04, .01))
add("teststrip__ink", *[box(-.12 + .05 * (i % 3), -.017, .1 + i * .08, .22 + .06 * (i % 3), .006, .022, .002) for i in range(6)])
add("knob__brass", cyl(0, 0, 0, .1, .12, 24, .015), box(0, 0, .11, .16, .03, .03, .005))
add("carriage__grey", box(0, 0, 0, .4, .34, .3, .03))
add("carriage__lens", rod("y", 0, -.18, .16, .08, .03, 32))
add("carriage__dark", "revolve([(.08,-.02),(.115,-.02),(.115,.05),(.08,.05),(.08,-.02)],segs=40)|rot(90,0,0)|move(0,-.17,.16)")

# ------------------------------------------------------------------ inside the DGX Spark
row = lambda r, y: front([(-4.4, y - .225), (4.4, y - .225), (4.4, y + .225), (-4.4, y + .225)], 0, .09, [circ(x * .52 + (.13 if r % 2 else -.13) - 3.9, y, .2, 14) for x in range(16)])
add("mesh__gold", *[row(r, r * .45 - 1.8) for r in range(9)])
add("fins__dark", *[box(-1.9 + i * .2, 0, 0, .05, 2.2, 1.5, .01) for i in range(20)], box(0, 0, 0, 4, 2.2, .1, .015))
add("fins__copper", *[rod("x", 0, y, .8, .08, 3.95) for y in (-.6, 0, .6)])
add("proc__dark", box(0, 0, 0, 2.4, 2.4, .1, .015))
add("proc__steel", flat(rr(1.9, 1.9, .16), .1, .14), flat(rr(1.7, 1.7, .12), .235, .03))
add("proc__copper", *[box(-1.08 + i * .144, s * 1.12, .1, .07, .1, .03, .006) for i in range(16) for s in (-1, 1)])
add("chip__dark", box(0, 0, .03, .8, .6, .1, .012))
add("chip__steel", *[box(-.33 + i * .11, s * .33, 0, .05, .12, .05, .008) for i in range(7) for s in (-1, 1)])
add("can__steel", cyl(0, 0, .06, .16, .42, 36, .03))
add("can__dark", box(0, 0, 0, .36, .36, .07, .01), front(arc(0, 0, .13, 200, 340, 12), 0, .01) + "|rot(-90,0,0)|move(0,0,.485)")
add("coil__dark", box(0, 0, 0, .44, .44, .3, .03))
add("coil__copper", *[box(s * .2, 0, 0, .06, .3, .1, .01) for s in (-1, 1)])
add("bank__dark", front([(-1.9, 0), (1.9, 0), (1.9, .5), (-1.9, .5)], -.4, .8, [[(x - .3, .14), (x - .3, .42), (x + .3, .42), (x + .3, .14)] for x in (-1.35, -.45, .45, 1.35)]), box(0, .36, .02, 3.7, .06, .46))
add("bank__copper", *[box(x - .2 + i * .1, .1, .14, .04, .5, .03, .006) for x in (-1.35, -.45, .45, 1.35) for i in range(5)])
add("plug__dark", box(0, 0, 0, .56, .5, .24, .02))
add("plug__steel", box(0, .3, .02, .5, .18, .2, .01))
add("plug__copper", *[box(-.2 + i * .1, .36, .08, .04, .16, .03, .004) for i in range(5)])
add("bridge__brass", box(.45, 0, -.02, .9, .34, .04, .01), rod("y", 0, 0, 0, .05, .36), box(.86, 0, -.06, .06, .3, .06, .01))
add("node__dark", flat(rr(.95, .95, .12), 0, .14))
add("node__copper", *[box(s * .5, 0, .06, .12, .36, .06, .01) for s in (-1, 1)], ring(0, 0, .14, .32, .27, .025, .006))
for i, items in enumerate(([front([(-.1, -.14), (.14, 0), (-.1, .14)], 0, .03)], [front([(0, -.17), (.17, 0), (0, .17), (-.17, 0)], 0, .03)],
                           [front(arc(0, .06, .075, 0, 340, 16), 0, .03), front(arc(0, -.16, .15, 10, 170, 14), 0, .03)], [front([(-.15, 0), (-.1, .05), (-.04, -.02), (.1, .13), (.15, .08), (-.04, -.12)], 0, .03)])):
    add(f"sign_{i}__copper", *[f"{x}|rot(-90,0,0)|move(0,0,.16)" for x in items])
add("mapframe__brass", flat(rr(3.6, 2.5, .1), 0, .07, [rr(3.4, 2.3, .06)]), *[ring(x, y, 0, .12, .06, .09, .01, 28) for x, y in corners(3.6, 2.5)])
add("map__clear", flat(rr(3.44, 2.34, .06), .02, .03))
add("regpin__brass", lathe([(0, 0), (.1, 0), (.1, .06), (.052, .08), (.052, .4), (.03, .48), (0, .49)], segs=28))
add("tag__white", box(0, 0, 0, .22, .015, .13, .004))
add("cable_end__dark", box(0, 0, 0, .2, .3, .2, .02))
add("bundle__rubber", *[f"tube(bezier([(-2.6,{n(1.1 + i * .02)},{n(.12 + .02 * (i % 2))}),(-1.4,{n(1.25 - i * .13)},{n(.16 + .05 * (i % 3))}),(1.0,{n(1.2 - i * .1)},{n(.14 + .06 * (i % 2))}),(2.6,{n(1.5 - i * .16)},.12)],segs=40),r=.055)" for i in range(5)])
add("bundle__dark", *[box(x, 1.02, .02, .09, .74, .34, .02) for x in (-1.5, .1, 1.5)])
add("bundle__white", *[box(-.7 + i * .35, .72 + .02 * i, .3, .18, .012, .1, .003) for i in range(4)])
add("authslot__dark", flat([(-1.8, -.6), (1.8, -.6), (1.8, .6), (-1.8, .6)], 0, .12), *[box(0, s * .52, .1, 3.6, .14, .5, .02) for s in (-1, 1)], box(1.72, 0, .1, .16, 1.1, .5, .02))
add("authslot__copper", box(1.6, 0, .2, .08, .5, .16, .01))
add("ram__pcb", box(0, 0, 0, 2.2, .05, .5, .006))
add("ram__dark", *[box(-.9 + i * .26, -.035, .12, .2, .03, .3, .006) for i in range(8)])
add("ram__copper", *[box(-1.02 + i * .062, -.027, .01, .035, .006, .06, .001) for i in range(34)])

# ------------------------------------------------------------------ the AI side of the workshop
add("hopper__grey", "revolve([(.42,.5),(.95,1.5),(1.0,1.5),(1.0,1.42),(.5,.46),(.5,0),(.42,0),(.42,.5)],segs=4)|rot(0,0,45)")
add("hopper__steel", *[box(x, y, -1.2, .08, .08, 1.9, .01) for x, y in corners(1.1, 1.1)])
W, H = 1.2, .8
cuts = [[(-.6, -.4), (-.05, -.4), (-.15, -.05), (-.6, .06)], [(-.05, -.4), (.6, -.4), (.6, -.12), (.2, .02), (-.15, -.05)], [(.6, -.12), (.6, .4), (.28, .4), (.2, .02)],
        [(.28, .4), (-.24, .4), (-.15, -.05), (.2, .02)], [(-.24, .4), (-.6, .4), (-.6, .06), (-.15, -.05)]]
for i, c in enumerate(cuts):
    mx, my = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
    shrink = [(mx + (x - mx) * .975, my + (y - my) * .975) for x, y in c]
    add(f"frag_{i}__white", flat(shrink, 0, .06))
    add(f"frag_{i}__copper", *[box(mx + (j - 1) * .02, my - .06 + j * .06, .055, .2 - .04 * j, .018, .012, .003) for j in range(3)])
add("bed__dark", flat(rr(1.44, 1.04, .06), 0, .12, [rr(1.24, .84, .03)]), flat(rr(1.44, 1.04, .06), 0, .05))
add("bed__steel", bolts(.12, corners(1.34, .94), .022))
add("barrier__steel", box(.62, 0, -.04, 1.3, .06, .08, .015))
add("barrier__signal", *[box(.35 + i * .3, -.032, -.03, .12, .01, .06, .003) for i in range(4)])
add("barrier__dark", cyl(0, 0, -.6, .12, .8, 32, .02))
add("archive__dark", *[box(x, 0, 0, .06, .8, 2.7, .012) for x in (-1.45, -.725, 0, .725, 1.45)], *[box(0, 0, z, 2.96, .8, .05, .012) for z in (.0, .68, 1.34, 2.0, 2.66)])
add("archive__copper", *[box(0, -.405, z + .01, 2.9, .012, .025, .003) for z in (.68, 1.34, 2.0)])
add("source__steel", *[box(-.24 + i * .08, 0, 0, .045, .62, .46, .008) for i in range(7)])
add("source__copper", *[box(-.24 + i * .08, -.314, .3, .024, .008, .08, .002) for i in range(7)])
add("lockbar__brass", box(0, 0, 0, .7, .05, .07, .012), cyl(0, -.02, -.03, .05, .13, 24, .008))
add("card__white", box(0, 0, 0, .5, .03, .36, .008))
add("card__ink", *[box(-.05 + .03 * (i % 2), -.017, .06 + i * .06, .3 - .06 * (i % 2), .005, .018, .002) for i in range(4)])
add("card__copper", box(-.19, -.018, .28, .06, .006, .05, .002))
add("frame__brass", front(rr(1.9, 1.0, .06), 0, .08, [rr(1.76, .86, .04)]), box(0, .04, -.62, .1, .1, .14), box(0, .04, -.68, 1, .5, .06))
add("query__brass", "cyl(.13,.06,segs=36,axis=y)|cut(cyl(.06,.2,segs=24,axis=y))", box(.3, 0, -.025, .4, .05, .05, .008), *[box(x, 0, -.11, .05, .05, .1, .008) for x in (.3, .4, .47)])
add("capsule__clear", "cyl(.2,.7,segs=40,axis=x)")
add("capsule__brass", *[f"cyl(.215,.1,segs=40,axis=x)|bevel(sharp,.015,segs=2)|move({s * .36},0,0)" for s in (-1, 1)])
add("capsule__copper", "cyl(.07,.5,segs=24,axis=x)", *[f"cyl(.12,.03,segs=28,axis=x)|move({x},0,0)" for x in (-.15, 0, .15)])
add("context__white", box(0, 0, 0, .5, .16, .02, .005))
add("magazine__dark", box(0, 0, 0, .66, .3, .7, .03))
add("magazine__copper", *[box(0, -.155, .1 + i * .1, .5, .01, .04, .003) for i in range(5)])
add("roller__rubber", rod("y", 0, 0, 0, .07, 1.1))
add("roller__steel", rod("y", 0, 0, 0, .03, 1.3))
add("conveyor__dark", *[box(0, s * .66, -.12, 5.2, .08, .24, .02) for s in (-1, 1)], *[box(x, y, -.95, .1, .1, .86) for x in (-2.3, 0, 2.3) for y in (-.66, .66)])
add("sheet__white", box(0, 0, 0, .74, .96, .012, .003))
for k in range(3):
    add(f"form_{k}__ink", box(-.16, .38, .012, .32, .04, .004, .001), *[box(-.04 * (i % 3) - (.1 if k == 1 else 0), .26 - i * .085, .012, (.5 if k != 1 else .3) - .08 * (i % 3), .02, .004, .001) for i in range(8)], *([box(.2, -.1, .012, .22, .4, .004, .001)] if k == 1 else []))
add("tile__brass", box(0, 0, 0, .26, .16, .04, .01))
add("tile__ink", box(0, 0, .038, .16, .03, .006, .001))
add("tile_b__copper", box(0, 0, 0, .26, .16, .04, .01))
add("tile_b__ink", box(-.04, .02, .038, .1, .03, .006, .001), box(.03, -.03, .038, .1, .02, .006, .001))
add("jig__dark", flat(rr(1.7, 1.0, .06), 0, .1, [rr(.3, .2, .02, x, y, 2) for x in (-.5, 0, .5) for y in (-.22, .22)]), flat(rr(1.7, 1.0, .06), 0, .04))
add("drum__brass", *[ring(0, 0, i * .16, .34, .1, .13, .015) for i in range(4)])
add("drum__dark", cyl(0, 0, -.08, .1, .86, 28, .012), cyl(0, 0, -.12, .42, .08, 48, .015))
add("drum__ink", *[f"box(.012,.07,.05)|rot(0,0,{j * 45 + i * 20})|move({n(.34 * cos((j * 45 + i * 20) * pi / 180))},{n(.34 * sin((j * 45 + i * 20) * pi / 180))},{n(.065 + i * .16)})" for i in range(4) for j in range(8)])
add("shutter__steel", *[box(0, 0, i * .16, .9, .035, .15, .012) for i in range(5)])
add("shutter__dark", *[box(s * .49, 0, 0, .08, .12, .95, .015) for s in (-1, 1)], box(0, 0, .9, 1.06, .16, .12, .02))
add("target__steel", f"revolve([(.2,-.02),(.25,-.02),(.25,.02),(.2,.02),(.2,-.02)],segs=48)|rot(90,0,0)|move(0,0,.55)", *[f"box(.14,.02,.02)|move(.2,0,0)|rot(0,{a},0)|move(0,0,.55)" for a in (0, 90, 180, 270)], cyl(0, 0, 0, .03, .3, 20), cyl(0, 0, 0, .16, .04, 32, .01))
add("sample__brass", lathe([(0, 0), (.13, 0), (.15, .02), (.15, .14), (.1, .18), (.1, .28), (.06, .32), (0, .32)], segs=36))
add("sample_x__copper", lathe([(0, 0), (.13, 0), (.15, .02), (.15, .14), (.05, .2), (.05, .38), (.09, .4), (.09, .46), (0, .46)], segs=36))
add("cover__dark", box(0, 0, 0, .7, .08, .42, .02))
add("cover__signal", f"box(.5,.012,.05)|rot(0,40,0)|move(0,-.045,.21)")
add("dock__grey", box(0, .5, 0, 2.6, .2, 1.3, .03), box(0, 0, 0, 2.6, 1.1, .14, .03))
add("dock__steel", bolts(.14, [(-1.2, -.42), (1.2, -.42)], .03), *[box(x, -.05, .13, .06, .9, .04, .008) for x in (-.4, .4)])
add("spool__dark", *[f"cyl(.44,.03,segs=56,axis=y)|cut(cyl(.1,1,segs=24,axis=y)|move(.25,0,0)|radial(3,axis=y))|move(0,{s * .13},0)" for s in (-1, 1)], "cyl(.07,.4,segs=24,axis=y)")
add("spool__white", "cyl(.3,.22,segs=56,axis=y)")


def main():
    (HOME / "Scripts").mkdir(parents=True, exist_ok=True)
    (HOME / "Exports").mkdir(parents=True, exist_ok=True)
    src = HOME / "Scripts" / f"LCG0304_parts_{V}.sculta"
    out = HOME / "Exports" / f"LCG0304_parts_{V}.glb"
    lines = [f"{name}__{i} = {item}" for name, items in P.items() for i, item in enumerate(items)]
    src.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # one bad solid stops Sculta: list them all in one go
    r = subprocess.run([SCULTA, "eval", "--scene", "--out", str(out), str(src)], capture_output=True, text=True, encoding="utf-8")
    print((r.stdout + r.stderr)[-1500:] if r.returncode else f"OK {len({k.split('__')[0] for k in P})} parts, {len(lines)} solids, {out.stat().st_size} bytes")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
