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
add("post__dark", cyl(0, 0, 0, .16, .06, 32, .012), cyl(0, 0, .05, .08, .5, 24))
add("strip__copper", box(0, 0, 0, 1, .09, .025, .005))
add("plate__grey", box(0, 0, 0, 1, 1, .1, .02))
# overhead gantry: beam, trolley, long rod that slides through it, gripper with separate fingers
add("rod__steel", cyl(0, 0, 0, .05, 2.6, 24, .008))
# arch that things pass under: gate, reader, scanner
add("arch__grey", *[box(s * .62, 0, 0, .16, .4, 1.0, .03) for s in (-1, 1)], box(0, 0, .95, 1.4, .42, .2, .035))
add("arch__dark", box(0, 0, .93, .96, .3, .04, .008), *[box(s * .535, 0, .3, .02, .28, .5, .005) for s in (-1, 1)])
add("archbar__lens", box(0, 0, 0, .86, .2, .02, .004))
add("arch__steel", *[b for s in (-1, 1) for b in bolts(1.14, [(s * .6, -.13), (s * .6, .13)], .025)])
add("arch__copper", box(0, -.215, 1.02, .7, .012, .04, .004))
# lever with a ball, turning about its foot; dial and needle; readiness contact
add("contact__dark", box(0, 0, 0, .3, .24, .14))
add("contact__copper", f"({box(0, 0, .13, .1, .2, .03, .006)})", f"({box(0, 0, 0, .1, .03, .24, .006)})|rot(-18,0,0)|move(0,.09,.12)")

# ------------------------------------------------------------------ inside the Codex Micro
q = rr(2.3, 2.3, .16)
add("sw_base__dark", flat(q, 0, .5, [rr(1.9, 1.9, .1)]), flat(q, 0, .08), *[box(s * 1.17, t * .55, .12, .12, .3, .5, .02) for s in (-1, 1) for t in (-1, 1)])
add("sw_base__steel", *[box(s * .3, -1.17, .1, .12, .06, .5, .01) for s in (-1, 1)])
add("sw_top__clear", flat(rr(2.05, 2.05, .16), .5, .82, [rr(1.88, 1.88, .1)]), flat(rr(2.05, 2.05, .16), 1.3, .07, [rr(.98, .98, .12)]))
add("stem__blue", flat(rr(.84, .84, .1), 0, .5), cyl(0, 0, -.42, .13, .44, 28), box(0, 0, .48, .52, .16, .36, .02), box(0, 0, .48, .16, .52, .36, .02), flat(rr(1.2, 1.2, .08), -.02, .1))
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
add("sleeve__brass", ring(0, 0, 0, .3, .17, .75, .02), ring(0, 0, 0, .42, .17, .07, .01))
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
for k, sx, y0 in (("a", 1, .3), ("b", -1, .62)):
    add(f"feed_{k}__rubber", *[f"tube(bezier([({n(x + sx * .28)},-1.55,{y0 + .12}),({n(x + sx * .28)},-1.6,{y0 + .7}),({n(x + sx * .22)},-.8,{1.1 if k == 'a' else 1.5}),({n(x + sx * .22)},-.08,{.75 if k == 'a' else 1.02})],segs=28),r=.045)" for x in (-1.25, 0, 1.25)])
    add(f"feed_{k}__copper", *[cyl(x + sx * .28, -1.55, y0 + .06, .07, .09, 24, .01) for x in (-1.25, 0, 1.25)], *[box(x + sx * .22, -.1, (.75 if k == 'a' else 1.02) - .05, .13, .08, .1, .01) for x in (-1.25, 0, 1.25)])
add("relay__grey", box(0, 0, 0, 1.3, .9, .16, .03), box(0, .3, .14, 1.1, .16, .4, .025))
add("relay__copper", *[box(x, -.1, .14, .16, .3, .2, .012) for x in (-.5, .5)], cyl(0, .02, .15, .07, .3, 28, .01))
add("relay__steel", bolts(.16, corners(1.14, .74), .03))
add("relay_arm__copper", box(0, 0, 0, .09, .05, .62, .012), ball(0, 0, .6, .07))
add("relay_arm__rubber", cyl(0, 0, .62, .06, .22, 24, .012))
# key 06: cartridge under four pins, lock barrel
tri = [(-.09, -.07), (.09, -.07), (0, .1)]
for i, shape in enumerate((circ(0, 0, .09, 24), rr(.16, .16, .02), tri, [(0, -.11), (.1, 0), (0, .11), (-.1, 0)])):
    add(f"mark_{i}__brass", front(shape, 0, .02))

# ------------------------------------------------------------------ the workshop
add("column__copper", lathe([(0, 0), (.3, 0), (.3, .1), (.24, .16), (.19, .2), (.19, 6.6), (.26, 6.7), (.3, 6.9), (0, 6.9)], segs=40), *[ring(0, 0, z, .215, .17, .06) for z in (.9, 1.0, 3.4, 5.9)])
add("column__dark", box(0, 0, 0, .9, .9, .08), *[b for b in bolts(.08, corners(.7, .7), .05)])
add("finwall__dark", box(0, .3, 0, 3.2, .16, 5, .03), *[box(-1.5 + i * .2, -.02, .15, .05, .56, 4.7, .012) for i in range(16)])
add("finwall__copper", *[rod("x", 0, -.02, z, .06, 3.1) for z in (.8, 2.0, 3.2, 4.4)])
add("leafwall__copper", f"sheet([[(-.35,0,0),(.35,0,0)],[(-.35,.1,1.4),(.35,.1,1.4)],[(-.3,-.12,2.7),(.3,-.12,2.7)],[(-.2,-.75,3.4),(.2,-.75,3.4)],[(-.12,-1.15,3.2),(.12,-1.15,3.2)]],t=.07)")
add("leafwall__dark", box(0, 0, 0, .95, .5, .3))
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
add("top_blank__steel", box(0, 0, .42, .44, .44, .06, .02))
add("collar__steel", flat(rr(.98, .98, .12), 0, .1, [rr(.8, .8, .06)]))
add("collar__copper", *[box(s * .47, 0, .02, .08, .22, .12, .012) for s in (-1, 1)], *[box(0, s * .47, .02, .22, .08, .12, .012) for s in (-1, 1)])
add("socket__dark", flat(rr(1.12, 1.12, .1), 0, .16, [rr(.8, .8, .06)]), flat(rr(1.12, 1.12, .1), 0, .05))
add("socket__copper", *[ring(x, y, .05, .06, .038, .05, .006, 20) for x in (-.24, -.08, .08, .24) for y in (-.24, .24)])
add("socket__steel", bolts(.16, corners(.96, .96), .025))
add("probe__grey", box(0, 0, .5, .3, .3, .3, .03), cyl(0, 0, .3, .1, .22, 32, .015))
add("probe__lens", cyl(0, 0, .28, .07, .03, 28))
add("mount__dark", box(0, 0, 0, 1.8, 1.4, .14, .03), *[box(s * .72, 0, .1, .14, 1.1, .5, .025) for s in (-1, 1)])
add("mount__steel", cyl(0, 0, .12, .2, .3, 40, .015), cyl(0, 0, .4, .1, .16, 6), bolts(.14, corners(1.1, 1.2), .03))
add("knob__brass", cyl(0, 0, 0, .1, .12, 24, .015), box(0, 0, .11, .16, .03, .03, .005))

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
add("regpin__brass", lathe([(0, 0), (.1, 0), (.1, .06), (.052, .08), (.052, .4), (.03, .48), (0, .49)], segs=28))
add("bundle__rubber", *[f"tube(bezier([(-2.6,{n(1.1 + i * .02)},{n(.12 + .02 * (i % 2))}),(-1.4,{n(1.25 - i * .13)},{n(.16 + .05 * (i % 3))}),(1.0,{n(1.2 - i * .1)},{n(.14 + .06 * (i % 2))}),(2.6,{n(1.5 - i * .16)},.12)],segs=40),r=.055)" for i in range(5)])
add("bundle__dark", *[box(x, 1.02, .02, .09, .74, .34, .02) for x in (-1.5, .1, 1.5)])
add("bundle__white", *[box(-.7 + i * .35, .72 + .02 * i, .3, .18, .012, .1, .003) for i in range(4)])
add("authslot__dark", flat([(-1.8, -.6), (1.8, -.6), (1.8, .6), (-1.8, .6)], 0, .12), *[box(0, s * .52, .1, 3.6, .14, .5, .02) for s in (-1, 1)], box(1.72, 0, .1, .16, 1.1, .5, .02))
add("authslot__copper", box(1.6, 0, .2, .08, .5, .16, .01))
add("ram__pcb", box(0, 0, 0, 2.2, .05, .5, .006))
add("ram__dark", *[box(-.9 + i * .26, -.035, .12, .2, .03, .3, .006) for i in range(8)])
add("ram__copper", *[box(-1.02 + i * .062, -.027, .01, .035, .006, .06, .001) for i in range(34)])

# ------------------------------------------------------------------ the AI side of the workshop
add("archive__dark", *[box(x, 0, 0, .06, .8, 2.7, .012) for x in (-1.45, -.725, 0, .725, 1.45)], *[box(0, 0, z, 2.96, .8, .05, .012) for z in (.0, .68, 1.34, 2.0, 2.66)])
add("archive__copper", *[box(0, -.405, z + .01, 2.9, .012, .025, .003) for z in (.68, 1.34, 2.0)])
add("source__steel", *[box(-.24 + i * .08, 0, 0, .045, .62, .46, .008) for i in range(7)])
add("source__copper", *[box(-.24 + i * .08, -.314, .3, .024, .008, .08, .002) for i in range(7)])
add("lockbar__brass", box(0, 0, 0, .7, .05, .07, .012), cyl(0, -.02, -.03, .05, .13, 24, .008))
add("card__white", box(0, 0, 0, .5, .03, .36, .008))
add("card__ink", *[box(-.05 + .03 * (i % 2), -.017, .06 + i * .06, .3 - .06 * (i % 2), .005, .018, .002) for i in range(4)])
add("card__copper", box(-.19, -.018, .28, .06, .006, .05, .002))
add("frame__brass", front(rr(1.9, 1.0, .06), 0, .08, [rr(1.76, .86, .04)]), box(0, .04, -.62, .1, .1, .14), box(0, .04, -.68, 1, .5, .06))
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
add("target__steel", f"revolve([(.2,-.02),(.25,-.02),(.25,.02),(.2,.02),(.2,-.02)],segs=48)|rot(90,0,0)|move(0,0,.55)", *[f"box(.14,.02,.02)|move(.2,0,0)|rot(0,{a},0)|move(0,0,.55)" for a in (0, 90, 180, 270)], cyl(0, 0, 0, .03, .3, 20), cyl(0, 0, 0, .16, .04, 32, .01))
add("cover__dark", box(0, 0, 0, .7, .08, .42, .02))
add("cover__signal", f"box(.5,.012,.05)|rot(0,40,0)|move(0,-.045,.21)")
add("dock__grey", box(0, .5, 0, 2.6, .2, 1.3, .03), box(0, 0, 0, 2.6, 1.1, .14, .03))
add("dock__steel", bolts(.14, [(-1.2, -.42), (1.2, -.42)], .03), *[box(x, -.05, .13, .06, .9, .04, .008) for x in (-.4, .4)])

# ================================================================== semiconductor set (owner's list, 2026-12-24)
# Replaces every mechanical part: no gears, cams, drums, rollers under load, levers or wheels.
# Extra surfaces: ice = cool LED, path = lit copper, silicon = polished wafer, wafer = clear data wafer.


def bar(x, y, z, w, d, h):
    """Plain box without bevel, for thin prints and tracks."""
    return f"box({n(w)},{n(d)},{n(h)})|move({n(x)},{n(y)},{n(z + h / 2)})"


def ringf(ro, ri, a, b, segs=56, e=.012):
    """Ring that faces the viewer, from depth a to b towards them."""
    return f"revolve({pts([(ri + e, a), (ro - e, a), (ro, a + e), (ro, b - e), (ro - e, b), (ri + e, b), (ri, b - e), (ri, a + e), (ri + e, a)])},segs={segs})|rot(90,0,0)"


def turned(item, deg):
    return f"({item})|rot(0,{n(deg)},0)"


def pads(count, x0, step, y, z, w, d, h):
    return [bar(x0 + i * step, y, z, w, d, h) for i in range(count)]


# ---- machine parts
# electromagnetic actuator, radius 1, faces the viewer: stator with twelve wound coils, moving core
add("actuator__dark", ringf(1, .86, -.02, .2, 72), "cyl(.95,.05,segs=72,axis=y)|move(0,.0,0)", ringf(.4, .34, 0, .2), *[turned(box(0, -.11, .4, .1, .16, .46, .01), i * 30) for i in range(12)])
add("actuator__copper", *[turned(bar(0, -.11, .47 + j * .062, .2, .2, .045), i * 30) for i in range(12) for j in range(6)])
add("actuator__steel", *[turned(b, i * 90 + 45) for i in range(4) for b in (rod("y", 0, -.2, .93, .035, .03, 6),)])
add("armature__steel", "cyl(.3,.3,segs=56,axis=y)|bevel(sharp,.02,segs=2)|move(0,-.1,0)", rod("y", 0, -.27, 0, .1, .06, 32))
add("armature__ice", ringf(.24, .205, .245, .262, 48, .003))
add("drivebay__dark", "cyl(.36,.1,segs=56,axis=y)|bevel(sharp,.012)", ringf(.72, .6, -.04, .05))
add("drivebay__copper", *[turned(bar(0, -.06, .46, .07, .03, .11), i * 45) for i in range(8)])
# assembly platform: a machine base with a wafer chuck in its top, 0.92 high like everything that stands on it expects
add("platform__dark", box(0, .04, .1, 2.86, 1.5, .66, .04), box(0, .04, 0, 2.6, 1.24, .12), box(0, 0, .76, 3, 1.7, .13, .025), *[bar(-1.12 + i * .1, -.72, .24, .05, .02, .3) for i in range(8)])
add("platform__grey", box(.55, -.715, .2, 1.3, .03, .42, .012), box(-.75, -.715, .2, .98, .012, .42, .004))
add("platform__steel", box(0, 0, .885, 2.9, 1.6, .035, .008), bolts(.918, corners(2.76, 1.46), .018))
add("platform__copper", *pads(22, -1.26, .12, -.835, .9, .05, .03, .022), bar(0, -.852, .8, 2.8, .006, .03))
add("platform__ice", bar(0, -.732, .67, 2.7, .01, .022), bar(1.05, -.732, .3, .1, .01, .02))
# robot portal: slim posts with a light line, and the SCARA pick-and-place arm that hangs from it
add("beam__dark", box(0, 0, 0, 5, .24, .22, .03), *[box(x, 0, -4.3, .16, .18, 4.32, .03) for x in (-2.4, 2.4)])
add("beam__copper", bar(0, -.123, .15, 4.6, .008, .025), bar(0, -.123, .1, 4.6, .008, .012))
add("beam__ice", bar(0, -.05, -.008, 4.5, .03, .01), *[bar(x, -.093, -3.4, .018, .008, 3.2) for x in (-2.4, 2.4)])
add("scara_base__dark", cyl(0, 0, -.2, .27, .2, 56, .02), cyl(0, 0, -.12, .32, .08, 56, .015))
add("scara_base__ice", ring(0, 0, -.19, .278, .262, .02, .002, 56))


def stadium(length, r0, r1, k=18):
    return arc(0, 0, r0, 90, 270, k) + arc(length, 0, r1, -90, 90, k)


REACH = 1.65
add("arm1__white", flat(stadium(REACH, .25, .2), -.36, .16) + "|bevel(sharp,.025,segs=2)")
add("arm1__dark", cyl(0, 0, -.4, .17, .06, 48, .01), cyl(REACH, 0, -.4, .15, .28, 48, .012), bar(.82, 0, -.202, 1.0, .14, .006))
add("arm1__copper", bar(.82, 0, -.198, .8, .02, .006))
add("arm2__white", flat(stadium(REACH, .19, .15), -.54, .14) + "|bevel(sharp,.022,segs=2)")
add("arm2__dark", cyl(REACH, 0, -.62, .11, .34, 40, .012), cyl(0, 0, -.56, .12, .04, 40, .008), bar(.8, -.172, -.49, .9, .02, .04))
add("arm2__ice", bar(.8, -.184, -.476, .7, .006, .012))
add("grip__dark", box(0, 0, 0, .26, .24, .15, .03), cyl(0, 0, .14, .1, .11, 36, .012), box(0, 0, -.05, .7, .12, .06, .012))
add("grip__steel", bar(0, -.064, -.034, .62, .012, .02), cyl(0, 0, .245, .07, .02, 32))
add("grip__ice", ring(0, 0, .15, .106, .09, .014, .002, 36))
add("finger__steel", front([(-.022, 0), (.022, 0), (.022, -.22), (-.03, -.32), (-.05, -.32), (-.05, -.27), (-.022, -.19)], -.04, .08))
add("finger__rubber", box(-.055, 0, -.34, .016, .1, .08, .004))
# laser etching pen: point at the origin
add("stylus__dark", lathe([(0, .2), (.03, .2), (.055, .3), (.075, .34), (.075, .9), (.055, .94), (0, .94)], segs=36))
add("stylus__steel", ring(0, 0, .32, .084, .07, .04, .006), ring(0, 0, .8, .084, .07, .025, .005))
add("stylus__ice", ring(0, 0, .5, .079, .07, .02, .002), lathe([(0, 0), (.004, .02), (.008, .2), (0, .2)], segs=12))
# LED indicator: black glass in a frame; the scale lights up behind the segment mask
add("meter__dark", front(rr(.88, .88, .1), -.075, .13), box(0, .02, -.66, .12, .08, .26), front(rr(.8, .8, .07), .0, .012) + "|move(0,-.082,0)")
add("meter__steel", front(rr(.9, .9, .11), -.06, .03, [rr(.84, .84, .085)]) + "|move(0,-.03,0)")
add("meter__ink", *[turned(bar(0, -.112, .2, .013, .004, .15), -120 + i * 12) for i in range(21)])
add("meter__copper", *[turned(bar(0, -.097, .365, .012, .004, .03), -120 + i * 60) for i in range(5)], bar(0, -.097, -.3, .2, .004, .02))
# touch switch: pad that sinks, light ring round it
add("switch__dark", box(0, 0, 0, .34, .34, .09, .02), ring(0, 0, .085, .15, .115, .03, .006))
add("switch__copper", *pads(4, -.105, .07, -.178, .012, .035, .02, .035))
add("switch_pad__steel", cyl(0, 0, 0, .1, .05, 40, .01))
add("switch_ring__lens", ring(0, 0, 0, .112, .098, .012, .002, 40))
# verification gate: two emitters with a light field between them (made in React), across y
add("gate__dark", *[box(0, s * .8, 0, .16, .12, 1.0, .025) for s in (-1, 1)], *[box(0, s * .8, 0, .26, .2, .06, .015) for s in (-1, 1)])
add("gate__copper", *[bar(-.083, s * .8, .12 + i * .16, .008, .05, .05) for s in (-1, 1) for i in range(5)])
add("gate__lens", *[bar(0, s * .738, .1, .05, .006, .82) for s in (-1, 1)])
# magnetic transport track: things float over the coil row
add("maglev__dark", box(0, 0, -.2, 5.2, 1.3, .16, .03), *[box(0, s * .62, -.08, 5.2, .06, .08, .012) for s in (-1, 1)], *[box(x, 0, -.95, .5, .8, .78, .05) for x in (-1.9, 1.9)])
add("maglev__copper", *[f"revolve([(.06,0),(.115,0),(.115,.03),(.06,.03),(.06,0)],segs=20)|move({n(-2.4 + i * .3)},{n(y)},-.045)" for i in range(17) for y in (-.26, .26)])
add("maglev__steel", *[cyl(-2.4 + i * .3, y, -.045, .05, .035, 20) for i in range(17) for y in (-.26, .26)])
add("maglev__ice", *[bar(0, s * .655, -.03, 5.1, .008, .016) for s in (-1, 1)])

# ---- inside the Codex Micro
# etched blueprint of the switch, and the two small robot arms that set the guide
add("plan__pcb", flat(rr(3.2, 2.5, .12), 0, .1))
add("plan__copper", *[bar(x, y, .1, .09, .09, .004) for x in (-1.45, -1.3, 1.3, 1.45) for y in (-1.1, -.9, .9, 1.1)], *[bar(0, s * 1.12, .1, 2.3, .025, .004) for s in (-1, 1)],
    *[bar(-1.45, y, .1, .03, .3, .004) for y in (-.6, 0, .6)], *[bar(-.6 + i * .15, s * 1.02, .1, .07, .05, .004) for i in range(9) for s in (-1, 1)])
add("plan__steel", *[ring(x, y, .098, .09, .05, .012, .003, 28) for x, y in corners(2.9, 2.2)])
add("jaw__steel", box(.09, 0, .04, .14, .34, .14, .015), box(.26, 0, .06, .3, .1, .1, .015))
add("jaw__white", flat([(p[0] + .42, p[1]) for p in stadium(.86, .15, .13)], .02, .18) + "|bevel(sharp,.02,segs=2)")
add("jaw__dark", cyl(.42, 0, -.02, .1, .26, 36, .01), cyl(1.28, 0, -.6, .13, .86, 40, .015))
add("jaw__ice", bar(.85, -.143, .1, .5, .006, .014))
# 02D: timing controller with its clock face, three lanes with solid state switches, the merge chip
add("tray__pcb", box(0, 0, 0, 4.9, 2.9, .5, .04))
add("tray__copper", *[bar(0, s * 1.36, .5, 4.6, .03, .004) for s in (-1, 1)], *[bar(-2.3 + i * .2, s * 1.28, .5, .07, .05, .004) for i in range(24) for s in (-1, 1)], *[bar(x, 0, .5, .03, 2.0, .004) for x in (-.62, 1.62)])
add("tray__steel", *[ring(x, y, .495, .08, .045, .014, .003, 28) for x, y in corners(4.65, 2.65)])
add("timer__dark", box(0, 0, .05, 1.3, 1.6, .22, .03), cyl(0, 0, .26, .5, .03, 64, .006))
add("timer__copper", *[bar(-.55 + i * .1, s * .85, 0, .045, .14, .09) for i in range(12) for s in (-1, 1)], *[bar(s * .7, -.65 + i * .1, 0, .14, .045, .09) for i in range(14) for s in (-1, 1)])
add("timer__steel", ring(0, 0, .28, .54, .49, .03, .006, 64), cyl(0, 0, .285, .09, .03, 32, .006))
add("timer__ink", *[f"box(.02,.09,.004)|move(0,.43,.292)|rot(0,0,{i * 30})" for i in range(12)])
add("cell__dark", box(0, 0, 0, .9, .46, .16, .02), *[box(s * .32, 0, .15, .2, .4, .1, .015) for s in (-1, 1)])
add("cell__copper", *[bar(s * .32, 0, .25, .12, .3, .012) for s in (-1, 1)], *[bar(s * .52, -.15 + i * .1, 0, .16, .045, .06) for s in (-1, 1) for i in range(4)])
add("cell_link__copper", box(0, 0, 0, .8, .22, .035, .008))
add("cell_link__dark", box(0, 0, .03, .34, .28, .12, .02))
add("cell_link__ice", bar(0, 0, .15, .2, .03, .006))
add("merge__dark", box(0, 0, .04, .8, 2.3, .2, .025), box(0, 0, .22, .6, .8, .05, .012))
add("merge__copper", *[bar(-.45, y + j * .08, 0, .14, .04, .08) for y in (-.8, 0, .8) for j in (-1.5, -.5, .5, 1.5)], bar(.46, 0, 0, .16, .5, .06))
add("merge__steel", flat(rr(.44, .6, .04), .27, .025))
# 02F: secure chip, verification socket with four optical heads, output port
add("securechip__dark", box(0, 0, .04, 3.0, .8, .26, .025), box(.0, 0, .29, 2.8, .62, .02, .006))
add("securechip__gold", *pads(27, -1.3, .1, -.33, 0, .06, .12, .045), *pads(27, -1.3, .1, .33, 0, .06, .12, .045), bar(1.5, 0, .09, .02, .5, .12))
add("securechip__copper", bar(-1.32, 0, .31, .08, .3, .004), *[bar(x, .18, .31, .5, .012, .004) for x in (-.9, -.2, .5, 1.1)])
add("verifier__dark", box(0, .56, 0, 3.6, .16, 1.42, .03), box(0, .08, 1.3, 3.6, 1.1, .16, .03), box(0, 0, -.04, 3.7, 1.1, .07, .012))
add("verifier__gold", *pads(27, -1.3, .1, -.33, .03, .05, .1, .012), *pads(27, -1.3, .1, .33, .03, .05, .1, .012))
add("verifier__copper", *[bar(x, .478, z, .03, .006, .5) for x in (-1.4, -.7, 0, .7, 1.4) for z in (.7,)], bar(0, .478, 1.18, 3.2, .006, .025))
add("verifier__ice", bar(0, -.475, 1.36, 3.2, .008, .016))
add("eye__dark", cyl(0, 0, .12, .15, .4, 44, .02), cyl(0, 0, .02, .115, .12, 44, .01))
add("eye__steel", ring(0, 0, 0, .125, .085, .04, .008, 44), ring(0, 0, .3, .158, .14, .03, .005, 44))
add("eye__clear", lathe([(0, .0), (.05, .008), (.085, .035), (.085, .05), (0, .05)], segs=36))
add("port__dark", box(.1, 0, -.36, .5, .9, .72, .04), f"revolve([(.2,-.04),(.32,-.04),(.32,.12),(.2,.12),(.2,-.04)],segs=56)|rot(0,90,0)|move(.36,0,0)")
add("port__copper", *[bar(-.16, -.2 + i * .1, -.05, .04, .05, .1) for i in range(5)])
add("port_ring__lens", "revolve([(.15,0),(.19,0),(.19,.03),(.15,.03),(.15,0)],segs=56)|rot(0,90,0)")

# ---- the shared world
add("overhead__dark", box(0, 0, .06, 13.6, 1.5, .08, .02), *[box(x, 0, .13, .1, 1.7, .16, .02) for x in (-6, -2, 2, 6)])
add("overhead__copper", *[bar(-6.6 + 6.6, -.6 + i * .15, .045, 13.2 - abs(i - 4) * .7, .05, .016) for i in range(9)])
add("overhead__lens", *[bar(x, s * .72, .03, 3.4, .05, .03) for x in (-4, 0, 4) for s in (-1, 1)])
add("pathway__copper", *[bar(0, y, -.012, 4.0, .05, .018) for y in (-.22, -.11, .11, .22)], *[bar(-1.5 + i, 0, -.012, .12, .5, .017) for i in range(4)])
add("pathway__path", bar(0, 0, -.01, 4.0, .07, .018))
# control board: vertical, the actuators sit on it
add("panel__pcb", box(0, 0, 0, 6.4, .12, 3.6, .03))
add("panel__dark", *[box(x, .16, -.4, .2, .22, 4.1, .03) for x in (-2.7, 2.7)], *[box(x, -.09, z, w, .08, h, .01) for x, z, w, h in ((-2.7, 3.1, .6, .3), (-1.9, 3.12, .4, .26), (2.75, 2.2, .4, .7), (2.75, .5, .36, .5), (-2.85, .4, .3, .6), (-.3, .2, .9, .22), (1.2, .18, .5, .24), (0, 3.2, .7, .22))])
trk = []
for i in range(14):
    z = .32 + i * .23
    trk += [bar(-3.0 + (i % 3) * .1 + 1.0, -.064, z, 2.0 - (i % 4) * .25, .008, .022), bar(3.0 - (i % 3) * .1 - .95, -.064, z + .05, 1.9 - (i % 5) * .2, .008, .022)]
trk += [bar(-1.0 + i * .16, -.064, .3 + (i % 3) * .15, .022, .008, 2.6 + (i % 2) * .25) for i in range(13)]
add("panel__copper", *trk, *[bar(-2.96 + i * .06, -.13, 3.04, .03, .008, .06) for i in range(10)])
add("panel__steel", *[f"{b}|rot(90,0,0)|move(0,-.06,1.8)" for b in bolts(0, corners(6.1, 3.3), .03)])
add("panel__ice", *[bar(-.5 + i * .12, -.066, 3.48, .05, .008, .025) for i in range(9)])
# storage bank: closed cabinet, four levels where the modules stand
add("shelf__dark", *[box(s * 1.58, 0, 0, .08, 1.0, 3.05, .015) for s in (-1, 1)], box(0, .47, 0, 3.2, .05, 3.05, .01), *[box(0, 0, z, 3.12, .96, .05, .01) for z in (.2, 1.1, 2.0, 2.98)], box(0, 0, 0, 3.24, 1.02, .16, .02))
add("shelf__copper", *[bar(-1.4 + i * .14, .438, z, .05, .008, .5) for i in range(21) for z in (.4, 1.3, 2.2)])
add("shelf__ice", *[bar(0, -.485, z + .015, 3.0, .008, .016) for z in (.2, 1.1, 2.0)])
# background: chip assembly station and data chamber, both stand in the row behind the columns
add("station__dark", box(0, 0, 0, 2.3, 1.1, .85, .04), box(0, .42, .85, 2.3, .2, 1.5, .03), cyl(-.6, .1, .85, .13, .8, 40, .02))
add("station__white", box(-.32, .0, 1.62, .9, .18, .13, .03), box(.05, 0, 1.28, .14, .14, .5, .02))
add("station__silicon", cyl(.35, -.1, .88, .36, .012, 64), cyl(-.45, .3, 2.0, .0101, .01, 8))
add("station__copper", ring(.35, -.1, .85, .44, .39, .03, .006, 56), *[bar(-.9 + i * .15, .315, 1.9, .06, .008, .2) for i in range(13)])
add("station__ice", bar(0, .315, 2.24, 2.1, .008, .02), bar(0, -.555, .76, 2.1, .008, .018))
add("chamber__dark", cyl(0, 0, 0, .75, .35, 64, .03), cyl(0, 0, 2.35, .75, .3, 64, .03), *[box(.68 * cos(a * pi / 180), .68 * sin(a * pi / 180), .3, .07, .07, 2.1, .01) for a in (45, 135, 225, 315)])
add("chamber__copper", *[f"revolve([(.36,0),(.41,0),(.42,.01),(.42,.05),(.36,.05),(.36,0)],segs=28)|move(0,0,{n(.55 + i * .3)})" for i in range(6)], cyl(0, 0, .3, .05, 2.1, 20))
add("chamber__ice", *[f"revolve([(.27,0),(.3,0),(.3,.03),(.27,.03),(.27,0)],segs=28)|move(0,0,{n(.7 + i * .3)})" for i in range(5)], ring(0, 0, .35, .7, .67, .015, .003, 40))
# connection bridge between the Codex side and the DGX side
span = lambda y, h, r: f"tube(bezier([(-4.6,{n(y)},.6),(-3.4,{n(y)},{n(h)}),(3.4,{n(y)},{n(h)}),(4.6,{n(y)},.6)],segs=60),r={n(r)})"
add("link__dark", *[box(s * 4.6, 0, 0, 1.0, 1.3, .6, .05) for s in (-1, 1)], *[box(s * 4.6, 0, .55, .7, 1.0, .16, .03) for s in (-1, 1)], span(0, 5.2, .12))
add("link__copper", span(-.3, 5.2, .05), span(.3, 5.2, .05))
add("link__clear", span(-.16, 5.35, .035), span(.16, 5.35, .035))
add("link__mint", bar(-4.6, -.655, .3, .8, .01, .04))
add("link__path", bar(4.6, -.655, .3, .8, .01, .04))

# ---- staffing
add("top_test__dark", cyl(0, 0, .42, .28, .14, 48, .02), cyl(0, 0, .55, .17, .06, 40, .01))
add("top_test__steel", ring(0, 0, .55, .23, .19, .03, .006, 48))
add("top_test__clear", lathe([(0, .68), (.07, .665), (.13, .62), (.13, .6), (0, .6)], segs=36))
add("top_plan__dark", box(0, 0, .42, .6, .6, .07, .012))
add("top_plan__gold", *[bar(-.2 + i * .1, -.2 + j * .1, .49, .06, .06, .03) for i in range(5) for j in range(5) if (i, j) != (2, 2)], ring(0, 0, .49, .05, .03, .05, .004, 24))
# magnetic carriers: a floating plate, coils under it, light in the gap
add("sled__dark", box(0, 0, .16, 2.3, 2.1, .12, .04), box(0, 0, .1, 2.0, 1.8, .07, .02))
add("sled__copper", bar(0, 0, .28, 2.0, .05, .008), bar(0, 0, .28, .05, 1.8, .008), *[ring(x, y, .07, .3, .16, .04, .01, 40) for x in (-.6, .6) for y in (-.5, .5)])
add("sled__ice", *[bar(0, s * 1.052, .2, 2.1, .008, .018) for s in (-1, 1)], *[bar(s * 1.152, 0, .2, .008, 1.9, .018) for s in (-1, 1)])
add("cart__dark", box(0, 0, .14, .98, .92, .09, .03), box(0, 0, .09, .8, .74, .06, .015))
add("cart__copper", *[ring(x, 0, .06, .17, .09, .035, .008, 32) for x in (-.2, .2)])
add("cart__ice", *[bar(0, s * .462, .17, .86, .008, .014) for s in (-1, 1)])
add("part__grey", box(0, 0, 0, .56, .56, .08, .012), box(0, 0, .08, .36, .36, .05, .008), *pads(9, -.24, .06, -.29, .01, .03, .04, .03), *pads(9, -.24, .06, .29, .01, .03, .04, .03))
add("part__brass", box(0, 0, .13, .46, .46, .05, .012), bar(-.15, -.15, .18, .05, .05, .004))
# silicon plate, plain and engraved, and the laser head
add("blank__silicon", flat(rr(1.2, .9, .05), 0, .08))
add("template__silicon", flat(rr(1.2, .9, .05), 0, .08))
add("template__path", flat(rr(.44, .44, .03, 0, 0, 3), .08, .004, [rr(.41, .41, .02, 0, 0, 3)]), *[ring(x, 0, .079, .1, .085, .005, .001, 40) for x in (-.42, .42)], *[bar(s * .27, 0, .08, .12, .012, .004) for s in (-1, 1)])
add("cutter__dark", cyl(0, 0, .5, .15, .5, 40, .02), cyl(0, 0, .3, .1, .22, 40, .015))
add("cutter__steel", ring(0, 0, .28, .11, .06, .05, .01, 40), ring(0, 0, .72, .158, .14, .04, .006, 40))
add("cutter__ice", ring(0, 0, .272, .06, .045, .012, .002, 32))
# test head: a probe card on a body, pins down; stands .54 above what it touches
add("tester__dark", box(0, 0, -.12, .86, .7, .5, .04), box(0, 0, -.3, .7, .58, .2, .02))
add("tester__pcb", box(0, 0, -.35, .8, .66, .05, .008))
add("tester__gold", *[cyl(-.24 + i * .08, -.16 + j * .08, -.54, .008, .2, 8) for i in range(7) for j in range(5)])
add("tester__ice", bar(0, -.353, .2, .6, .008, .025), *[bar(-.25 + i * .125, -.353, .08, .05, .008, .05) for i in range(5)])
add("levitator__dark", cyl(0, 0, 0, .56, .09, 72, .02))
add("levitator__copper", *[f"{ring(.33, 0, .085, .12, .06, .018, .004, 28)}|rot(0,0,{i * 45})" for i in range(8)], cyl(0, 0, .085, .1, .014, 32))
add("levitator__ice", ring(0, 0, .086, .535, .515, .01, .002, 72))
add("teststrip__dark", box(0, 0, .1, .52, .05, .56, .012), box(0, .04, 0, .4, .22, .1, .015))
add("teststrip__gold", *pads(9, -.2, .05, -.012, .06, .03, .05, .06), bar(0, -.028, .56, .4, .004, .012), *[bar(-.12 + .05 * (i % 3), -.028, .2 + i * .065, .2 + .06 * (i % 3), .004, .02) for i in range(5)])
# optical inspection head on its linear stage
add("carriage__dark", box(0, 0, 0, .44, .34, .12, .02), box(0, .03, .1, .34, .26, .36, .03))
add("carriage__steel", ringf(.13, .1, .13, .2, 44, .008) + "|move(0,.03,.28)")
add("carriage__lens", ringf(.098, .06, .13, .19, 40, .004) + "|move(0,.03,.28)")
add("carriage__copper", bar(0, -.142, .13, .24, .006, .015))

# ---- inside the DGX Spark
# diagram: three clear layers in one frame, 0.08 apart
add("mapframe__steel", flat(rr(3.6, 2.5, .1), 0, .24, [rr(3.46, 2.36, .06)]), *[ring(x, y, 0, .12, .06, .26, .01, 28) for x, y in corners(3.6, 2.5)])
add("mapframe__copper", *[bar(-1.6 + i * .2, s * 1.215, .24, .08, .03, .006) for i in range(17) for s in (-1, 1)])
add("map__film", *[flat(rr(3.46, 2.36, .06), z, .014) for z in (.02, .1, .18)])
# neural core: stacked dies on a carrier, a ring of input fibres
add("neural__dark", box(0, 0, 0, 2.3, 2.3, .1, .015), *[box(0, 0, .1 + i * .1, 1.5 - i * .26, 1.5 - i * .26, .06, .012) for i in range(4)])
add("neural__ice", *[bar(0, 0, .16 + i * .1, 1.4 - i * .26, 1.4 - i * .26, .04) for i in range(4)])
add("neural__gold", *[bar(s * 1.05, -.96 + i * .16, .1, .1, .07, .02) for i in range(13) for s in (-1, 1)], *[bar(-.96 + i * .16, s * 1.05, .1, .07, .1, .02) for i in range(13) for s in (-1, 1)])
add("neural__silicon", flat(rr(.5, .5, .04), .5, .03))
add("fiber__clear", *[f"tube(bezier([(0,{n((i - 2.5) * .09)},.12),(.7,{n((i - 2.5) * .16)},{n(.7 + .06 * (i % 3))}),(1.9,{n((i - 2.5) * .2)},{n(.62 + .05 * (i % 2))}),(2.6,{n((i - 2.5) * .11)},.1)],segs=26),r=.02)" for i in range(6)])
add("fiber__dark", *[box(x, 0, 0, .16, .66, .18, .02) for x in (0, 2.6)])

# ---- AI services
add("terminal__dark", box(0, .3, .16, 1.5, .5, 1.5, .04), box(0, -.12, .5, 1.5, .5, .7, .04), *[box(s * .68, .1, -.68, .12, .7, .9, .02) for s in (-1, 1)])
add("terminal__grey", box(0, -.38, .62, 1.24, .02, .46, .008), box(0, -.12, .42, 1.1, .4, .1, .02))
add("terminal__copper", *pads(12, -.55, .1, -.1, 1.655, .05, .2, .02), bar(0, -.392, .56, 1.0, .006, .012))
add("terminal__ice", *[bar(-.45 + i * .1, -.393, .68, .05, .006, .06 + .05 * ((i * 7) % 5)) for i in range(10)], bar(0, -.33, .405, .9, .02, .012))
# clear data wafer in five pieces, and its round tray
WR = .46
angles = [0, 62, 150, 214, 291, 360]
for i in range(5):
    a, b = angles[i] + 1.2, angles[i + 1] - 1.2
    mid = (a + b) / 2 * pi / 180
    tip = (.05 * cos(mid) + .06, .05 * sin(mid) - .03)
    add(f"frag_{i}__wafer", flat([tip] + arc(0, 0, WR, a, b, 14), 0, .035))
    add(f"frag_{i}__gold", *[f"box(.07,.05,.004)|rot(0,0,{n(mid * 180 / pi)})|move({n(r * cos(mid + d))},{n(r * sin(mid + d))},.037)" for r, d in ((.2, 0), (.3, -.24), (.3, .24), (.4, -.3), (.4, 0), (.4, .3))])
add("bed__dark", flat(rr(1.16, 1.1, .1), 0, .1, [circ(0, 0, .5, 56)]), flat(rr(1.16, 1.1, .1), 0, .04))
add("bed__copper", ring(0, 0, .098, .54, .515, .008, .002, 56), *[bar(x, y, .1, .06, .06, .006) for x, y in corners(1.0, .94)])
# authorization chip, stands upright and faces the viewer
add("query__dark", box(.16, 0, -.17, .5, .05, .34, .014))
add("query__gold", *[bar(-.02 + i * .06, -.027, -.155, .035, .006, .07) for i in range(7)], front(rr(.14, .14, .02, .28, .06), .026, .005, [rr(.09, .09, .01, .28, .06, 3)]))
add("query__ice", bar(.06, -.027, .02, .16, .006, .016), bar(.06, -.027, .07, .1, .006, .016))
# data cartridge with a lit core
add("capsule__clear", flat(rr(.7, .38, .07), -.19, .38) + "|bevel(sharp,.015)")
add("capsule__dark", *[box(s * .33, 0, -.205, .1, .41, .41, .03) for s in (-1, 1)])
add("capsule__gold", *[bar(s * .33, -.12 + i * .08, -.21, .07, .04, .008) for s in (-1, 1) for i in range(4)], *[bar(-.18 + i * .09, 0, -.12, .02, .24, .24) for i in range(5)])
add("capsule__ice", *[bar(-.135 + i * .09, 0, -.1, .03, .18, .2) for i in range(4)])
# logic controller: a row of i/o cards on a carrier
add("plc__dark", box(0, 0, -.13, .92, .72, .12, .02), *[box(-.33 + i * .165, .02, -.02, .15, .6, .62, .015) for i in range(5)])
add("plc__grey", *[box(-.33 + i * .165, -.285, .02, .125, .02, .5, .006) for i in range(5)])
add("plc__copper", *[bar(-.375 + i * .165 + j * .045, -.3, .04 + k * .05, .025, .01, .025) for i in range(5) for j in range(3) for k in range(3)])
# reference chip, and the one that is off
add("sample__dark", box(0, 0, 0, .36, .36, .09, .012), box(0, 0, .09, .22, .22, .05, .008))
add("sample__gold", *[bar(-.14 + i * .056, s * .185, .0, .03, .05, .035) for i in range(6) for s in (-1, 1)], *[bar(s * .185, -.14 + i * .056, 0, .05, .03, .035) for i in range(6) for s in (-1, 1)], bar(0, 0, .14, .12, .12, .006))
add("sample_x__dark", box(0, 0, 0, .36, .36, .09, .012), box(0, 0, .09, .22, .22, .05, .008))
add("sample_x__gold", *[bar(-.14 + i * .056, s * .185, .0, .03, .05, .035) for i in (0, 1, 3, 5) for s in (-1, 1)])
add("sample_x__signal", bar(0, 0, .14, .16, .03, .006))
# memory bank
add("membank__dark", box(0, 0, 0, 1.1, .6, .12, .02), *[box(-.45 + i * .1, 0, .1, .035, .52, .6, .006) for i in range(10)], *[box(s * .53, 0, .1, .04, .58, .68, .01) for s in (-1, 1)])
add("membank__gold", *[bar(-.45 + i * .1, -.24 + j * .08, .11, .04, .04, .05) for i in range(10) for j in range(7)])
add("membank__ice", *[bar(-.45 + i * .1, -.262, .3 + .07 * ((i * 3) % 5), .02, .006, .1) for i in range(10)])
# the feedback loop of 10D as a raised copper track with two coils
loop = [(.4, 0), (.9, .35), (.9, .95), (-1.5, .95), (-1.9, .5), (-1.5, 0)]
seg = []
from math import atan2  # noqa: E402
for (x0, y0), (x1, y1) in zip(loop, loop[1:]):
    seg.append(f"box({n(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 + .03)},.09,.018)|rot(0,0,{n(atan2(y1 - y0, x1 - x0) * 180 / pi)})|move({n((x0 + x1) / 2)},{n((y0 + y1) / 2)},.009)")
add("loop__copper", *seg, *[ring(x, .95, .01, .13, .07, .05, .01, 32) for x in (-.8, .3)])
add("loop__dark", *[cyl(x, .95, .01, .06, .08, 24, .008) for x in (-.8, .3)])
# scanning lens over the document track
add("optic__dark", cyl(0, 0, .1, .22, .34, 56, .02), cyl(0, 0, .42, .15, .16, 48, .015))
add("optic__steel", ring(0, 0, .06, .235, .17, .06, .01, 56), ring(0, 0, .26, .228, .2, .03, .005, 56))
add("optic__clear", lathe([(0, .02), (.09, .035), (.17, .08), (.17, .1), (0, .1)], segs=48))
add("optic__ice", ring(0, 0, .052, .215, .195, .01, .002, 56))
# a case of silicon wafers
add("wafers__dark", *[box(s * .42, 0, 0, .06, .6, .8, .015) for s in (-1, 1)], box(0, 0, 0, .9, .6, .06, .012))
add("wafers__silicon", *[f"cyl(.38,.012,segs=56,axis=y)|move(0,{n(-.24 + i * .08)},.45)" for i in range(7)])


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
