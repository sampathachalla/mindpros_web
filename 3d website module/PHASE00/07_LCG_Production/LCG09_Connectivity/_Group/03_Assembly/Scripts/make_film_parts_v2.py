"""LCG09 film: the detailed set, KEY-03_film_v002.  python make_film_parts_v2.py
Starts from make_film_parts.py (same names, origins and sizes, so every scene keeps its places) and adds what a real part has:
screws, seams, threads, bearings, springs, contacts, knurls and prints. New: phone, gov_*, plinth, key_under, switch_top, side."""
import subprocess
import sys

sys.argv = [sys.argv[0], "v002"]
import make_film_parts as F                                            # noqa: E402  (fills the list of parts, builds nothing)
from make_film_parts import HOME, P, SCULTA, add, arc, box, cos, cut, cyl, front, gear, lathe, lying, n, pi, sin   # noqa: E402
import make_parts as Q                                                 # noqa: E402


def bolt(x, y, z, r=.8, h=.7):
    """Socket head screw standing on z."""
    return cut(cyl(x, y, z, r, h, 28) + f"", f"cyl({n(r * .52)},{n(h)},segs=6)|move({n(x)},{n(y)},{n(z + h * .95)})")


def boltf(x, y, z, r=.4, h=.35):
    """Socket head screw on a face towards the typist; y is the face."""
    return cut(lying(x, y - h, z, r, h + .05, 24), f"cyl({n(r * .52)},{n(h)},segs=6)|rot(90,0,0)|move({n(x)},{n(y - h)},{n(z)})")


def along(x, y, z, r, w, segs=40):
    """Round bar with its axis along x, middle at x."""
    return f"cyl({n(r)},{n(w)},segs={segs})|rot(0,90,0)|move({n(x)},{n(y)},{n(z)})"


def hoop(x, y, z, r, t, axis="z", segs=48):
    turn = {"z": "", "x": "|rot(0,90,0)", "y": "|rot(90,0,0)"}[axis]
    return f"torus({n(r)},{n(t)},segs={segs},rings=8){turn}|move({n(x)},{n(y)},{n(z)})"


def round_(k, shape, a0=0.):
    """k copies of a shape about z."""
    return [f"({shape})|rot(0,0,{n(a0 + 360 / k * i)})" for i in range(k)]


def ring(r0, r1, z, h, segs=96, b=.12):
    return lathe([(r0, z), (r1, z), (r1, z + h - b), (r1 - b, z + h), (r0 + b, z + h), (r0, z + h - b)], segs=segs)


# ---------------------------------------------------------------- the switch, cut open
CLEARF = F.FRONT
add("sw_base__black", *[box(s * 7.0, 1.6 + 2.2 * k, -4.6, .5, .7, 3.8, .1) for s in (-1, 1) for k in (0, 1, 2)], *[box(s * 4.6, 5.2, -4.2, .7, 1.2, 3.4, .1) for s in (-1, 1)],
    cyl(-5.1, 0, -6.6, .85, 1.8, 24), cyl(5.1, 0, -6.6, .85, 1.8, 24), box(0, 5.7, -3.9, 5, .5, 2.6, .1))
P.pop("sw_top__clear")
add("sw_top__clear", cut(box(0, 0, 1, 13.2, 12.8, 5.4, 1.1).replace("bevel(all,1.1)", "bevel(all,1.1,segs=5)"), box(0, 0, 0, 11.2, 10.8, 5.4, .6), box(0, 0, 3, 7.6, 6.0, 6, .1), CLEARF))
add("sw_base__metal", *[box(s * 7.0, .6, -1.9, .35, 3.6, 1.5, .08) for s in (-1, 1)])                    # spring clips that hold it in the plate
add("sw_base__copper", hoop(0, 0, -4.05, 2.9, .12), *[cyl(s * 3.8, 2.5, -5.35, .95, .28, 24) for s in (-1, 1)])
add("sw_lip__metal", *[bolt(s * 7.0, 7.0, 1.0, .42, .3) for s in (-1, 1)])
add("sw_stem__red", *[box(s * 2.6, -2.45, 1.4, .5, .4, 3.2, .08) for s in (-1, 1)], box(0, -2.5, 1.9, 1.4, .3, 1.6, .08))
add("sw_leaf_a__gold", lying(-4.42, -.55, 2.0, .42, .5, 24).replace("rot(90,0,0)", "rot(0,90,0)"))
add("sw_leaf_b__gold", lying(4.42, -.55, 2.0, .42, .5, 24).replace("rot(90,0,0)", "rot(0,90,0)"))
add("sw_leaf_a__metal", box(-5.3, .1, -3.9, .5, 3.2, .7, .1), bolt(-5.3, .1, -3.2, .34, .25))
add("sw_leaf_b__metal", box(5.3, .1, -3.9, .5, 3.2, .7, .1), bolt(5.3, .1, -3.2, .34, .25))
add("stab_house__black", *[box(s * 3.5, 1, -3.4 + 2.6 * k, .5, 7, .8, .1) for s in (-1, 1) for k in range(3)], box(0, 5.4, 5.8, 4.4, 2.0, .7, .15))
add("stab_house__metal", bolt(0, 4.6, 6.0, 1.1, .8), hoop(0, 4.6, 6.0, 1.35, .16))
add("stab_stem__red", *[box(s * 1.6, -3.75, .2, .35, .3, 4.6, .06) for s in (-1, 1)])

# ---------------------------------------------------------------- the map
add("office__gold", ring(.7, .98, .5, .18, 40, .04), hoop(0, 0, 3.86, .7, .07))
add("office__black", *round_(12, box(0, .63, 1.0, .12, .1, 1.7, .02)), ring(.55, .66, 2.95, .2, 40, .04))
add("office__metal", *round_(6, bolt(0, .88, .5, .09, .1)))
W, D = 236, 128
deg = [(x, 1.9 if i % 6 == 0 else 1.0) for i, x in enumerate([-108 + 6 * k for k in range(37)])]
add("frame__ink", *[box(x, s * (D / 2 - 1.1 - l / 2), .56, .3, l, .12, .02) for x, l in deg for s in (-1, 1)], *[box(s * (W / 2 - 1.1 - l / 2), y, .56, l, .3, .12, .02) for y, l in ((-48 + 6 * k, 1.9 if k % 4 == 0 else 1.0) for k in range(17)) for s in (-1, 1)])
add("frame__copper", *[box(0, s * 57.6, -.9, 222, .7, .5, .1) for s in (-1, 1)], *[box(s * 111.5, 0, -.9, .7, 114, .5, .1) for s in (-1, 1)])
add("frame__steel", *[bolt(sx * (W / 2 - 3), sy * (D / 2 - 3), .5, 1.5, .8) for sx in (-1, 1) for sy in (-1, 1)], *[bolt(x, s * (D / 2 - 3), .5, .9, .5) for x in (-60, 0, 60) for s in (-1, 1)])
add("frame__dark", *[box(sx * (W / 2 + 1), sy * (D / 2 - 14), -6.5, 5, 14, 5, .6) for sx in (-1, 1) for sy in (-1, 1)])
add("frame__steel", *[bolt(sx * (W / 2 + 1.8), sy * (D / 2 - 14) + dy, -1.6, .9, .6) for sx in (-1, 1) for sy in (-1, 1) for dy in (-4, 4)])

# ---------------------------------------------------------------- on the function keys
add("collar__steel", *[bolt(sx * 6.45, sy * 5.05, .42, .2, .2) for sx in (-1, 1) for sy in (-1, 1)])
spk = "|rot(90,0,0)|move(0,0,5)"
add("diaphragm__steel", *[f"({boltf(2.65 * sin(a * pi / 4), -.5, 5 + 2.65 * cos(a * pi / 4), .2, .14)})" for a in range(8)], *[f"({boltf(2.65 * sin(a * pi / 4), -.5, -5 + 2.65 * cos(a * pi / 4), .2, .14)})|rot(0,0,180)|rot(180,0,0)|rot(0,0,180)" for a in range(0)])
add("diaphragm__black", lathe([(0, .55), (1.5, .55), (1.5, 1.25), (1.35, 1.4), (0, 1.4)], segs=48) + spk, *[f"({box(0, .75, 0, .28, .4, 2.1, .05)})|rot(0,{45 + 90 * i},0)|move(0,0,5)" for i in range(4)])
add("diaphragm__copper", *[lathe([(1.2, .4 + .12 * i), (1.62, .4 + .12 * i), (1.62, .5 + .12 * i), (1.2, .5 + .12 * i)], segs=48) + spk for i in range(5)])
add("diaphragm__skin", *[hoop(0, 5, 0, r, .06, "z", 64).replace("move(0,5,0)", f"rot(90,0,0)|move(0,{y},5)") for r, y in ((1.2, .22), (1.6, .14), (2.0, .05))])
add("diaphragm__metal", box(0, .2, .3, 2.0, .5, 1.7, .1), *[bolt(s * 1.35, -.5, .45, .22, .2) for s in (-1, 1)])
add("arm__steel", boltf(0, -.6, 0, .26, .2), boltf(7.5, -.25, 0, .3, .2), lying(3.8, -.32, 0, .2, .1, 20))
add("arm__black", *[f"({lying(x, -.3, 0, .16, .08, 16)})" for x in (2, 5.6)])
add("post__steel", *[bolt(.85 * cos(i * pi / 2 + .7), .85 * sin(i * pi / 2 + .7), .36, .17, .15) for i in range(4)], ring(.3, .66, 3.1, .5, 32, .08))
add("post__black", *[hoop(0, 0, z, .55, .06) for z in (1.0, 1.4, 1.8)])

# the handset of a desk telephone: grip with a seam, two round cups with their holes, strain relief
g = arc(0, -6.75, 6.9, 40, 140, 30)
add("phone__stone", front(g + arc(0, -6.75, 5.35, 140, 40, 30), -.95, 1.9) + "|bevel(all,.28)|move(0,0,6.75)")
add("phone__dark", front(arc(0, 0, 7.02, 58, 122, 24) + arc(0, 0, 6.7, 122, 58, 24), -.5, 1.0))
cup = lambda s, it: f"({it})|rot(0,{s * 42},0)|move({n(s * 4.35)},0,3.7)"
add("phone__stone", *[cup(s, lathe([(0, 1.6), (1.1, 1.6), (1.75, 1.1), (2.05, .3), (2.05, -.5), (1.85, -.8), (0, -.8)], segs=64)) for s in (-1, 1)])
add("phone__metal", *[cup(s, ring(1.78, 2.12, -.62, .3, 64, .06)) for s in (-1, 1)])
add("phone__dark", *[cup(s, cut(cyl(0, 0, -1.02, 1.62, .3, 48), *[cyl(r * cos(2 * pi * i / k), r * sin(2 * pi * i / k), -1.2, .13, .4, 12) for r, k in ((.45, 6), (.85, 10), (1.25, 16)) for i in range(k)], cyl(0, 0, -1.2, .13, .4, 12))) for s in (-1, 1)])
add("phone__light", *[cup(s, hoop(0, 0, -.86, 1.72, .09)) for s in (-1, 1)])
add("phone__rubber", *[along(6.35 + .42 * i, 0, 4.4 - .3 * i, .42 - .03 * i, .28, 24) for i in range(4)], f"({along(0, 0, 0, .2, 3.4, 20)})|rot(0,35,0)|move(6.9,0,4.0)")

# the public building, 12 x 8 x 10.6 mm: steps, fluted columns with bases and capitals, doors, windows, gable with teeth, ribbed dome
S = 14
k_ = lambda *v: [q * S for q in v]
add("gov_steps__stone", *[box(*k_(0, 0, i * .02), *k_(.86 - i * .03, .56 - i * .03, .021), .06) for i in range(6)], *[box(s * 5.3, -3.0, 0, .9, 1.6, 1.75, .1) for s in (-1, 1)])
add("gov_steps__gold", *[Q.ball(s * 5.3, -3.0, 2.1, .32) for s in (-1, 1)])
cols = [q * S for q in (-.3, -.18, -.06, .06, .18, .3)]
flute = lambda x, y: cut(cyl(x, y, 2.0, .36, 3.6, 36), *[cyl(x + .39 * cos(2 * pi * i / 12), y + .39 * sin(2 * pi * i / 12), 1.9, .065, 3.9, 10) for i in range(12)])
for y in (-.17 * S,):
    add("gov_columns__stone", *[c for x in cols for c in (flute(x, y), box(x, y, 1.68, 1.0, 1.0, .16, .03), hoop(x, y, 1.92, .37, .09, segs=28), hoop(x, y, 5.5, .36, .06, segs=28), ring(0, .5, 5.52, .14, 28, .03).replace("move(0,0,0)", f"move({n(x)},{n(y)},0)"), box(x, y, 5.66, 1.0, 1.0, .2, .03))])
wall = cut(box(0, .42, 1.68, 7.84, 3.92, 4.2, .05), *[box(x, -1.55, 2.4, .78, .5, 2.5, .03) for x in (-3.36, -1.68, 1.68, 3.36)], box(0, -1.55, 1.7, 1.4, .5, 3.2, .03), *[box(s * 3.95, .2 + 1.5 * (i - .5), 2.4, .5, .7, 2.4, .03) for s in (-1, 1) for i in (0, 1)])
add("gov_columns__stone", wall, *[box(x, -1.58, 2.28, 1.05, .24, .14, .03) for x in (-3.36, -1.68, 1.68, 3.36)], *[box(x, -1.58, 4.92, 1.05, .24, .16, .03) for x in (-3.36, -1.68, 1.68, 3.36)], box(0, -1.62, 4.95, 1.8, .32, .22, .04))
add("gov_columns__dark", *[box(s * .34, -1.4, 1.72, .62, .12, 3.1, .02) for s in (-1, 1)], *[box(x, -1.46, 2.4, .05, .08, 2.5, .01) for x in (-3.36, -1.68, 1.68, 3.36)], *[box(x, -1.46, z, .78, .08, .05, .01) for x in (-3.36, -1.68, 1.68, 3.36) for z in (3.2, 4.0)])
add("gov_columns__gold", *[lying(s * .12, -1.52, 3.2, .07, .1, 12) for s in (-1, 1)])
add("gov_columns__light", *[box(x, -1.38, 2.4, .76, .06, 2.48, .01) for x in (-3.36, -1.68, 1.68, 3.36)], box(0, -1.28, 1.72, 1.36, .05, 3.15, .01))
add("gov_roof__stone", box(0, 0, 0, 10.64, 6.44, .3, .05), box(0, 0, .3, 10.3, 6.1, .34, .04), cut(front([(-5.4, .62), (5.4, .62), (0, 2.45)], -3.25, 6.5), front([(-4.2, .86), (4.2, .86), (0, 2.12)], -3.6, .6)), *[box(-4.9 + .49 * i, -3.12, .36, .24, .2, .24, .02) for i in range(21)],
    cyl(0, 0, 1.4, 1.95, 1.2, 64), ring(1.7, 2.1, 2.55, .16, 64, .04), *round_(12, box(0, 1.78, 2.66, .16, .16, .8, .02)), cyl(0, 0, 2.66, 1.5, .85, 48), ring(0, 1.95, 3.42, .16, 64, .04))
add("gov_roof__metal", lathe([(0, 5.1), (.35, 5.06), (.85, 4.86), (1.28, 4.5), (1.55, 4.05), (1.62, 3.56), (0, 3.56)], segs=72), *round_(12, front([(1.24, 4.5), (1.52, 4.05), (1.6, 3.58), (1.7, 3.58), (1.62, 4.08), (1.33, 4.58), (.9, 4.95), (.4, 5.14), (.36, 5.04), (.85, 4.84)], -.05, .1)), cyl(0, 0, 5.0, .3, .5, 24), lathe([(0, 5.95), (.2, 5.75), (.36, 5.48), (0, 5.48)], segs=24), cyl(0, 0, 5.8, .05, 1.0, 10))
add("gov_roof__gold", lying(0, -3.02, 1.42, .38, .12, 32), Q.ball(0, 0, 6.85, .1))
add("gov_roof__blue", box(.52, 0, 6.3, .95, .05, .5, .01))

# file drawer
add("archive__steel", *[boltf(x, -3.68, z, .22, .16) for x in (-5.4, 5.4) for z in (.7, 5.6)], *[box(s * 6.08, .2, 3.0, .3, 6.2, .5, .08) for s in (-1, 1)], *[boltf(x, -4.08, 3.3, .18, .12) for x in (-1.9, 1.9)])
add("archive__dark", box(0, -3.78, 2.7, 3.9, .22, 1.2, .05), *[box(s * 6.02, .2 + .7 * i - 1.4, 1.0, .12, .35, 1.4, .04) for s in (-1, 1) for i in range(5)], *[cyl(x, y, -.3, .7, .35, 24) for x in (-4.8, 4.8) for y in (-2.6, 2.6)], box(0, -3.76, 5.0, 10.4, .12, .16, .03))
add("archive__metal", *[cut(lying(s * 1.5, -4.3, 1.45, .3, .7, 20)) for s in (-1, 1)], along(0, -4.4, 1.45, .2, 3.6, 20))
add("archive__paper", box(0, -3.86, 2.85, 3.4, .1, .85, .02))
add("archive__gold", lying(4.3, -3.98, 3.3, .42, .3, 28))
add("folders__blue", *[box(-3.6 + 2.3 * i, -2.1 + 1.15 * i, 7.1, 1.9, .3, .85, .06) for i in range(4)])
add("folders__paper", *[box(-.5 + .3 * i, -1.74 + 1.15 * i, .7, 9.7, .16, 6.2 + .2 * ((i + 1) % 2), .03) for i in range(4)], *[box(-.5 + .3 * i, -1.5 + 1.15 * i, .7, 9.5, .12, 6.0 + .3 * (i % 2), .02) for i in range(3)])

# ---------------------------------------------------------------- number pad: 1 the slider on its lead screw
add("track__steel", along(0, 0, 2.55, .62, 41.8, 32), *[hoop(-20 + .85 * i, 0, 2.55, .66, .16, "x", 24) for i in range(48)])
add("track__black", *[box(s * 21.6, 0, 1.2, 2.2, 5.0, 3.3, .3) for s in (-1, 1)], box(0, -5.05, .5, 40, .3, 1.0, .08))
add("track__gold", *[along(s * 22.85, 0, 2.7, 1.15, .5, 32) for s in (-1, 1)], *[box(-16 + 4 * i, 5.0, .7, 1.4, .4, 1.4, .08) for i in range(9)])
add("track__steel", *[bolt(x, 3.4, 3.35, .8, .6) for x in (-15, -5, 5, 15)], *[bolt(s * 21.6, y, 4.4, .5, .35) for s in (-1, 1) for y in (-1.7, 1.7)], *[along(s * 23.1, 0, 2.7, .55, .7, 6) for s in (-1, 1)])
add("slider__black", *[box(s * 3.95, 0, 3.5, .5, 7.2, 1.5, .1) for s in (-1, 1)], *[hoop(0, 0, z, 1.42, .13) for z in (7.2, 7.8, 8.4)])
add("slider__steel", *[bolt(sx * 2.9, sy * 2.9, 5.2, .5, .4) for sx in (-1, 1) for sy in (-1, 1)], ring(1.3, 1.9, 10.4, .8, 48, .15))
add("slider__copper", front([(-.55, 0), (.55, 0), (0, -1.3)], -.2, .4) + "|rot(-90,0,0)|move(0,-3.8,3.95)")
add("slider__metal", *round_(24, box(0, 2.35, 5.1, .28, .3, 1.0, .05)))
add("goal__steel", *round_(8, bolt(0, 5.2, 4.95, .42, .35), 22.5))
add("goal__dark", cyl(0, 0, 0, 4.5, .9, 64))
add("goal__gold", *round_(3, box(0, 2.6, .8, .7, 1.8, .35, .08)), hoop(0, 0, .95, 1.1, .16))
add("goal__black", *round_(36, box(0, 6.32, .8, .3, .4, 2.6, .05)))

# 2 the tool wheel
hole = [(11.5 * cos(2 * pi * i / 5 + pi * 1.5), 11.5 * sin(2 * pi * i / 5 + pi * 1.5)) for i in range(5)]
add("carousel__dark", cut(ring(5.4, 16.2, 2.36, .16, 128, .05), *[cyl(x, y, 2, 4.0, 2, 48) for x, y in hole]))
add("carousel__copper", *[ring(3.2, 3.75, 2.3, .55, 48, .1).replace("move(0,0,0)", f"move({n(x)},{n(y)},0)") for x, y in hole])
add("carousel__steel", *[bolt(8.2 * cos(2 * pi * (i + .5) / 5 + pi * 1.5), 8.2 * sin(2 * pi * (i + .5) / 5 + pi * 1.5), 2.45, .7, .6) for i in range(5)], *round_(6, bolt(0, 4.0, 3.95, .45, .4)), *[bolt(14.6 * cos(2 * pi * (i + .5) / 5 + pi * 1.5), 14.6 * sin(2 * pi * (i + .5) / 5 + pi * 1.5), 2.45, .5, .4) for i in range(5)])
add("carousel__ink", *[f"({box(0, 15.7, 2.5, .22, .8 if i % 5 else 1.5, .08, .01)})|rot(0,0,{n(7.2 * i)})" for i in range(50)])
add("carousel__black", *round_(30, box(0, 3.0, 4.2, .3, .3, 1.3, .05)), cyl(0, 0, -.9, 9, 1, 64))
add("carousel__gold", cyl(0, 0, 5.75, 1.6, .5, 40))
add("socket__gold", *[cyl(2.55 * cos(2 * pi * i / 10), 2.55 * sin(2 * pi * i / 10), 1.1, .3, .9, 16) for i in range(10)], *[box(-4.5 + 1.0 * i, -6.55, 1.0, .5, .5, 1.6, .08) for i in range(10)])
add("socket__black", box(0, -6.6, .5, 11.4, .5, 2.6, .1), ring(3.3, 4.6, 4.7, .28, 64, .08))
add("socket__steel", *[bolt(x, y, 5.2, .55, .35) for x in (-5, 5) for y in (-5, 5)], *[along(s * 6.6, 0, 2.6, .9, .7, 6) for s in (-1, 1)])
add("tool_shank__gold", *[hoop(0, 0, z, 3.0, .16) for z in (-5.0, -4.3, -3.6)])
add("tool_shank__black", *round_(28, box(0, 3.82, 3.15, .3, .35, .7, .05)), ring(2.9, 3.12, -2.4, .9, 48, .05))
add("tool_shank__steel", *round_(4, bolt(0, 3.05, 3.95, .36, .3)))
P.pop("tool_code__metal")
add("tool_code__metal", cut(box(0, 0, 4.6, 9.6, 1.6, 7.4, .5), box(0, -.8, 5.3, 8.4, 1.0, 6.0, .15)), box(0, 0, 3.6, 3.2, 1.4, 1.4, .2))
add("tool_code__black", box(0, -.32, 5.3, 8.3, .3, 5.9, .05))
ch = lambda q: front(q, -.62, .24)
add("tool_code__ink", ch([(-3.3, 8.25), (-1.7, 9.9), (-1.2, 9.4), (-2.3, 8.25), (-1.2, 7.1), (-1.7, 6.6)][::-1]), ch([(3.3, 8.25), (1.7, 9.9), (1.2, 9.4), (2.3, 8.25), (1.2, 7.1), (1.7, 6.6)]), ch([(-.75, 6.4), (-.15, 6.4), (.75, 10.1), (.15, 10.1)]))
add("tool_code__steel", *[boltf(s * 4.45, -.78, z, .2, .12) for s in (-1, 1) for z in (4.95, 11.6)])
P.pop("tool_shield__metal")
sh = lambda k, d=0: [(x * k, 3.6 + 4.3 + (z - 4.3) * k) for x, z in ((0, 0), (2.1, 1.2), (3.2, 3.0), (3.4, 6.6), (1.7, 7.0), (0, 8), (-1.7, 7.0), (-3.4, 6.6), (-3.2, 3.0), (-2.1, 1.2))]
add("tool_shield__metal", front(sh(1), -.8, 1.6, [sh(.84)]), cyl(0, 0, 3.4, 1.2, .8, 28))
add("tool_shield__dark", front(sh(.85), -.45, .9))
add("tool_shield__gold", cut(box(0, -.55, 6.3, 2.9, .5, 2.4, .2), box(0, -.7, 6.95, .4, .5, 1.1, .05)), front(arc(0, 8.6, 1.05, 0, 180, 16) + arc(0, 8.6, .7, 180, 0, 16), -.72, .34))
P.pop("tool_gear__metal")
add("tool_gear__metal", cut(gear(4.2, 16, 1.2), *[lying(2.55 * cos(2 * pi * i / 6), -.3, 2.55 * sin(2 * pi * i / 6), .62, 2, 24) for i in range(6)]) + "|move(0,-.6,8.2)", cyl(0, 0, 3.6, .9, 1.6, 20), box(0, .75, 3.8, 1.6, .5, 5.4, .15))
add("tool_gear__copper", gear(2.0, 10, .9) + "|move(4.75,-.45,5.1)", cyl(4.75, 0, 3.4, .3, .8, 14))
add("tool_gear__steel", boltf(0, -.6, 8.2, .95, .4), lying(0, -.62, 8.2, 1.45, 1.6, 40), boltf(4.75, -.45, 5.1, .4, .25))
add("tool_person__gold", hoop(0, 0, 5.4, 2.62, .16), hoop(0, 0, 7.75, .95, .14))
add("tool_person__dark", lathe([(2.62, 3.9), (2.8, 3.9), (2.8, 5.1), (2.62, 5.1)], segs=48))
add("tool_stack__black", *[box(0, -2.2, 4.15 + 1.9 * i, 5.9, .3, .9, .06) for i in range(4)])
add("tool_stack__ink", *[box(-2.3 + .55 * k, -2.38, 4.5 + 1.9 * i, .28, .08, .2, .02) for i in range(4) for k in range(3)])
add("tool_stack__gold", *[boltf(2.4, -2.33, 4.6 + 1.9 * i, .2, .1) for i in range(4)])
add("tool_stack__steel", *[box(sx * 2.6, sy * 1.6, 3.9, .5, .5, 7.2, .08) for sx in (-1, 1) for sy in (-1, 1)])

# 3 the dials: month, day and hour rings with an inlaid scale
for nm, r0, r1, m in (("dial_a", 13.2, 17.6, 31), ("dial_b", 8.4, 12.8, 24), ("dial_c", 3.6, 8.0, 12)):
    add(nm + "__rubber", ring(r0 + .55, r1 - .55, 2.4, .2, 128, .04))
    add(nm + "__ink", *[f"({box(0, r1 - .95, 2.58, .14, .6, .07, .01)})|rot(0,0,{n(360 / m * (i + .5))})" for i in range(m)])
    add(nm + "__steel", *[f"({bolt(0, r0 + .95, 2.56, .3, .22)})|rot(0,0,{n(45 + 90 * i)})" for i in range(4)])
add("dial_hub__gold", cyl(0, 0, 4.7, 1.35, .5, 40))
add("dial_hub__steel", *round_(6, bolt(0, 2.65, 4.3, .34, .3)), *round_(12, bolt(0, 19.3, 1.7, .5, .4), 15))
add("dial_hub__black", *round_(90, box(0, 20.35, -.3, .5, .4, 1.5, .05)))
add("dial_index__metal", box(0, 22.6, .2, 3.6, 3.4, 2.2, .4), bolt(0, 23.2, 2.3, .6, .4))
# 4 the stops on their rack
add("bed__steel", *[along(0, y, 5.4, .9, 45.5, 32) for y in (-5.4, 5.4)], *[bolt(x, y, 8.9, .8, .6) for x in (-23, 23) for y in (-5.4, 0, 5.4)])
add("bed__black", box(0, 0, 2.0, 44, 4.2, .7, .1), *[box(-21 + 1.2 * i, 0, 2.6, .55, 3.8, .7, .08) for i in range(36)])
add("bed__ink", *[box(-20 + 2 * i, -7.3, 2.15, .22, 1.0 if i % 5 else 1.9, .1, .01) for i in range(21)])
add("bed__gold", *[along(s * 24.2, y, 5.4, 1.2, .5, 32) for s in (-1, 1) for y in (-5.4, 5.4)])
add("stop__steel", *[bolt(0, y, 11.1, .62, .4) for y in (-3.1, 3.1)], *[along(0, y, 5.4, 1.5, 4.4, 40) for y in (-5.4, 5.4)])
add("stop__rubber", *[along(s * 2.0, y, 9.2, 1.0, .9, 32) for s in (-1, 1) for y in (-5.0, 5.0)])
add("stop__dark", *[box(s * 1.65, 0, 4.0, .2, 11.4, 1.0, .05) for s in (-1, 1)])
add("carriage__black", *[hoop(x, y + .7 * (1 if y > 0 else -1) * 0 + (0), 3.9, 1.12, .2, "y", 32) for x in (-3.4, 3.4) for y in (-4.7, 6.1)], box(0, 0, 7.15, 7.0, 7.4, .3, .08))
add("carriage__steel", *[bolt(sx * 3.7, sy * 3.9, 7.3, .5, .4) for sx in (-1, 1) for sy in (-1, 1)], *[boltf(x, -5.4, 3.9, .5, .3) for x in (-3.4, 3.4)])
add("carriage__copper", *[along(s * 4.75, 0, 5.8, 1.4, .8, 32) for s in (-1, 1)])
add("plate__steel", *[bolt(sx * 19.25, sy * 6.2, 1.95, .34, .2) for sx in (-1, 1) for sy in (-1, 1)])
add("press__steel", *[ring(2.3, 3.1, 4.7, 1.2, 40, .2).replace("move(0,0,0)", f"move({x},0,0)") for x in (-11, 11)], *[bolt(sx * 16.8, sy * 4.2, 4.9, .9, .7) for sx in (-1, 1) for sy in (-1, 1)], cyl(0, 0, 10, 1.7, 14, 40))
add("press__copper", *[hoop(x, 0, 6.5 + 1.15 * i, 2.75, .32) for x in (-11, 11) for i in range(10)])
add("press__dark", box(0, -5.98, 1.1, 33, .4, 2.4, .1), cyl(0, 0, 13, 3.6, 12, 56), *[hoop(0, 0, z, 3.6, .3) for z in (13.8, 24)])
add("press__gold", *[boltf(x, -4.0, 7.4, .5, .4) for x in (-3.2, 3.2)], lying(0, -5.2, 18, .9, 1.8, 6))
add("press__ink", *[box(-14 + 2 * i, -6.2, 2.0, .2, .06, 1.1 if i % 5 else 1.6, .01) for i in range(15)])
P.pop("rail__metal")                                                 # short rails behind the beds; the long ones cut through dial and plate
add("rail__metal", box(0, 0, 0, 3.4, 20, 1.6, .3), box(0, 0, 1.4, 1.4, 20, 1.2, .15))
add("rail__black", *[box(0, -9.5 + 1.0 * i, 2.45, 1.2, .5, .5, .06) for i in range(20)])
add("rail__steel", *[bolt(s * 1.2, -7 + 7 * i, 1.5, .32, .25) for s in (-1, 1) for i in range(3)])

# the bed below each mechanism: 58 x 72, top at z = 3
add("plinth__dark", cut(box(0, 0, 0, 58, 72, 3, .55), *[box(s * 26.6, 0, 2.55, .5, 46, 1, .05) for s in (-1, 1)], *[box(0, s * 33.4, 2.55, 46, .5, 1, .05) for s in (-1, 1)], *[cyl(sx * 25, sy * 32, 2.3, 2.1, 2, 32) for sx in (-1, 1) for sy in (-1, 1)], *[box(-11 + 2.2 * i, 26.4 + 4, 2.2, 1.1, 3.4, 2, .3) for i in range(6)], box(13, 30.4, 2.2, 12, 4, 2, .3)))
add("plinth__copper", *[box(s * 26.6, 0, 2.5, .3, 45.6, .3, .03) for s in (-1, 1)], *[box(0, s * 33.4, 2.5, 45.6, .3, .3, .03) for s in (-1, 1)])
add("plinth__steel", *[bolt(sx * 25, sy * 32, 2.3, 1.55, 1.2) for sx in (-1, 1) for sy in (-1, 1)], *[bolt(sx * 27.4, sy * 12, 2.95, .55, .35) for sx in (-1, 1) for sy in (-1, 1)])
add("plinth__black", box(13, 30.4, 2.1, 11.4, 3.4, .7, .1), box(0, -36.2, .5, 34, 1.2, 1.9, .2))
add("plinth__gold", *[box(8.2 + .8 * i, 30.4, 2.7, .4, 2.6, .35, .05) for i in range(13)], *[box(-15.5 + 1.0 * i, -36.7, .8, .5, .5, 1.2, .06) for i in range(32)])

# the keys overhead, seen from below: hollow cap with ribs and a cross socket; the switch it stands on
add("key_under__white", cut(box(0, 0, 0, 56, 56, 26, 4).replace("bevel(all,4)", "bevel(all,4,segs=6)"), box(0, 0, -2, 49, 49, 22, 2)), cut(cyl(0, 0, 0, 8.4, 21, 48), box(0, 0, -1, 12.6, 4, 14, .1), box(0, 0, -1, 4, 12.6, 14, .1)), *[box(s * 16.4, 0, 9, 16, 1.6, 13, .3) for s in (-1, 1)], *[box(0, s * 16.4, 9, 1.6, 16, 13, .3) for s in (-1, 1)])
add("switch_top__red", box(0, 0, 0, 12.2, 3.8, 14, .4), box(0, 0, 0, 3.8, 12.2, 14, .4), box(0, 0, -9, 21, 16, 10, 1))
add("switch_top__clear", cut(box(0, 0, -20, 39, 38, 17, 3).replace("bevel(all,3)", "bevel(all,3,segs=5)"), box(0, 0, -22, 35, 34, 16, 2), box(0, 0, -8, 23, 18, 9, .3)))
add("switch_top__black", cut(box(0, 0, -23, 46, 46, 3.4, .6), box(0, 0, -24, 35, 34, 6, .3)), box(0, 0, -30, 41, 41, 8, .8))
add("switch_top__metal", *[bolt(sx * 20.6, sy * 20.6, -19.6, 1.3, .8) for sx in (-1, 1) for sy in (-1, 1)])

# ---------------------------------------------------------------- the message press
P.pop("bench__metal")
add("roller__rubber", *[hoop(x + d, 0, 0, 2.6, .12, "x", 36) for x in (-24, 0, 24) for d in (-6.4, -3.2, 0, 3.2, 6.4)])
add("roller__steel", *[along(s * 40.6, 0, 0, 1.6, .8, 6) for s in (-1, 1)], *[along(x, 0, 0, 1.75, 1.1, 32) for x in (-32.2, -15.8, -8.2, 8.2, 15.8, 32.2)])
add("roller__black", *[f"({box(0, 3.35, -.9, .5, .5, 1.8, .06)})|rot(0,0,{n(360 / 26 * i)})|rot(0,90,0)|move({s * 39.5},0,0)" for s in (-1, 1) for i in range(26)])
# what sits on the outside of the platform's two walls: bearings, belt wheels, belt, small motor (x = outer face, points to +x)
add("side__metal", *[along(.9, y, 6.2, 3.6, 1.8, 48) for y in (-17, 17)], box(1.2, 0, .6, 2.4, 11, 4.2, .4))
add("side__steel", *[along(2.1, y, 6.2, 1.5, 1.0, 6) for y in (-17, 17)], *[along(1.9, y + 2.6 * cos(i * pi / 2 + .785), 6.2 + 2.6 * sin(i * pi / 2 + .785), .42, .4, 20) for y in (-17, 17) for i in range(4)], *[bolt(1.4, y, 4.7, .6, .5) for y in (-4, 4)])
add("side__black", box(.6, 0, 8.6, .9, 34, .55, .1), box(.6, 0, 3.0, .9, 34, .55, .1), *[box(.6, -16 + 1.25 * i, 8.25, .8, .5, .45, .05) for i in range(26)])
add("holder__steel", *[bolt(sx * 18.1, sy * 6.6, 3.3, .5, .35) for sx in (-1, 1) for sy in (-1, 1)], *[box(-4 + 12 * i, 6.3, 3.3, 3.4, 1.8, .5, .12) for i in range(2)])
add("holder__gold", *[box(12.6 + .9 * i, 0, 1.36, .45, 7.4, .2, .04) for i in range(5)])
add("holder__dark", box(0, -7.52, .8, 30, .3, 1.7, .06))
add("nameplate__steel", *[bolt(sx * 16.1, sy * 4.5, 1.52, .42, .25) for sx in (-1, 1) for sy in (-1, 1)])
add("nameplate__gold", *[box(sx * 16.95, 0, .4, .3, 5, .7, .05) for sx in (-1, 1)])
add("strip__steel", *[bolt(s * 16.1, 0, 1.12, .45, .25) for s in (-1, 1)])
add("strip__dark", *[box(-13 + 26 / 25 * i, 2.35, 1.0, .5, .5, .3, .04) for i in range(26)])
add("gate__steel", *[bolt(x, y, 7.9, .7, .5) for x in (-15.6, 15.6) for y in (-1.4, 1.4)], *[bolt(x, s * 3.4, 6.9, .5, .4) for x in (-16, 16) for s in (-1, 1)], along(0, 0, 4.9, .7, 30, 28))
add("gate__black", box(0, -.0, 7.95, 22, 3.6, 1.2, .25), *[along(x, 0, 4.9, 1.25, 5.6, 40) for x in (-9, 0, 9)])
add("gate__gold", *[box(-9 + 1.5 * i, -2.0, 8.2, .7, .6, .7, .08) for i in range(13)])
add("gate__copper", *[lying(x, -4.7, 3.4, 1.0, .5, 32) for x in (-16, 16)])
P.pop("digit__metal")
add("digit__black", along(0, 0, 0, 5.1, 3.5, 80))
add("digit__metal", *[f"({cut(along(s * 2.0, 0, 0, 5.35, .55, 80))})" for s in (-1, 1)], along(0, 0, 0, 1.2, 5.1, 24))
add("digit__steel", *[f"({box(s * 2.0, 0, 5.2, .5, .5, .35, .05)})|rot({36 * i + 18},0,0)" for s in (-1, 1) for i in range(10)])
add("digits_box__steel", *[bolt(sx * 17.8, sy * 5.6, 8.5, .5, .35) for sx in (-1, 1) for sy in (-1, 1)], *[along(s * 19.2, 0, 5.8, 1.7, .8, 6) for s in (-1, 1)])
add("digits_box__dark", box(0, -6.6, 1.2, 32, .35, 5.6, .08))
add("digits_box__ink", *[box(-13 + 5.2 * i, -6.8, 6.0, 2.6, .1, .28, .02) for i in range(6)])
add("digits_box__gold", *[boltf(-13 + 5.2 * i, -6.76, 3.4, .7, .4) for i in range(6)])
add("knob__dark", ring(0, 5.1, 5.7, .2, 96, .06))
add("knob__steel", cyl(0, 0, 5.8, 1.5, .35, 40), *round_(3, bolt(0, 2.9, 5.85, .32, .2), 60))
add("knob_ring__black", ring(8.8, 10.9, 2.45, .2, 128, .04))
add("knob_ring__steel", *[f"({bolt(0, 9.9, 2.6, .5, .35)})|rot(0,0,{n(160 + 13.4 * i)})" for i in range(4)])
add("knob_ring__ink", *[f"({box(0, 10.4, 2.6, .16, .6, .08, .01)})|rot(0,0,{n(-120 + 10 * i)})" for i in range(25)])

if __name__ == "__main__":
    src, glb = HOME / "Scripts" / "KEY-03_film_v002.sculta", HOME / "Exports" / "KEY-03_film_v002.glb"
    s = 'units("mm")\n# LCG09 KEY-03 v002: the detailed parts of the film. Written by make_film_parts_v2.py\n'
    for name, items in P.items():
        s += f'{name} = [{", ".join(items)}] | mat("{name.split("__")[1].upper()}") | group("LCG09/{name.split("__")[0]}")\n'
    src.write_text(s, encoding="utf-8")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "mm", "--smooth", "32", "-o", str(glb), str(src)], capture_output=True, text=True)
    log = r.stdout + r.stderr
    glb.with_suffix(".log").write_text(log, encoding="utf-8")
    rows = [x for x in log.splitlines() if x.startswith("- ")]
    print(log.splitlines()[0][:300] if log else "", "| parts", len(P), "listed", len(rows), "| not watertight:", [x[:90] for x in rows if "WT=ok" not in x])
    print("longest list", max((len(v), k) for k, v in P.items()))
    if r.returncode:
        print(log[-1800:])
    sys.exit(r.returncode)
