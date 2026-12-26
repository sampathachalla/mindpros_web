"""LCG07: the detailed parts, WLD-05_detailed.  python make_detailed.py [v001]
Same names, places and outer sizes as in WLD-02, 03 and 04, so the scenes stay as they are. build_v004.py puts them into the world.
Metres. x right, y into the picture (front = -y), z up. Kept light: the city shows hundreds of copies of the roof and street parts."""
import subprocess
import sys
from math import cos, pi, sin

from make_parts import HOME, SCULTA, box, cyl, frame, n, part

V = sys.argv[1] if len(sys.argv) > 1 else "v001"


def turn(shape, deg, at=(0, 0, 0), axis="z"):
    r = {"x": f"{n(deg)},0,0", "y": f"0,{n(deg)},0", "z": f"0,0,{n(deg)}"}[axis]
    return f"({shape})|rot({r})|move({n(at[0])},{n(at[1])},{n(at[2])})"


def round_(k, shape, at=(0, 0, 0), a0=0.):
    return [turn(shape, a0 + 360 / k * i, at) for i in range(k)]


def lie(x, y, z, r, h, axis="x", segs=16):
    return f"cyl({n(r)},{n(h)},segs={segs},axis={axis})|move({n(x)},{n(y)},{n(z)})"


def hoop(x, y, z, r, t, segs=28, rings=6):
    return f"torus({n(r)},{n(t)},segs={segs},rings={rings})|move({n(x)},{n(y)},{n(z)})"


def lathe(pts, segs=48, at=(0, 0, 0)):
    return f"revolve([{','.join(f'({n(r)},{n(z)})' for r, z in pts)}],segs={segs})|move({n(at[0])},{n(at[1])},{n(at[2])})"


def cut(a, *bs):
    return f"({a})" + "".join(f"|cut({b})" for b in bs)


def bar(a, b, r, segs=8):
    p = lambda v: "(" + ",".join(n(q) for q in v) + ")"
    return f"tube([{p(a)},{p(b)}],r={n(r)},segs={segs})"


def bolt(x, y, z, r, h=.02):
    return cyl(x, y, z, r, h, 6)


def boltf(x, y, z, r, h=.02):
    """Bolt head on a front face."""
    return lie(x, y - h / 2, z, r, h + .004, "y", 6)


S = {}                                                              # part -> (surface, shapes)


def add(name, mat, *items):
    S.setdefault(name, (mat, []))[1].extend(items)


def roof_and_street():
    # air handler: framed case, two fans under guards, duct with flanges, service doors
    add("d_unit_steel", "STEEL", box(0, 0, .08, 1.04, .56, .36, .012), *[box(a * .52, b * .28, .07, .05, .05, .39, 0) for a in (-1, 1) for b in (-1, 1)], box(0, 0, .43, 1.1, .62, .025, 0),
        box(.72, 0, .12, .34, .28, .2, .01), *[box(x, 0, .1, .022, .33, .25, 0) for x in (.58, .74, .885)],
        *[cut(cyl(a * .27, 0, .45, .235, .075, 22), cyl(a * .27, 0, .3, .21, .4, 22)) for a in (-1, 1)], *[hoop(a * .27, 0, .527, r, .005, 18, 3) for a in (-1, 1) for r in (.075, .14, .205)],
        *[turn(box(0, 0, 0, .45, .009, .009, 0), 90 * k + 45, (a * .27, 0, .522)) for a in (-1, 1) for k in (0, 1)],
        *[box(x, -.283, .12, .2, .012, .27, 0) for x in (.14, .38)], *[box(x, -.296, .24, .012, .02, .06, 0) for x in (.065, .305)], bar((-.2, .3, .02), (-.2, .3, .3), .014), bar((-.26, .3, .02), (-.26, .3, .24), .014))
    add("d_unit_graphite", "GRAPHITE", *[turn(box(0, 0, 0, .4, .03, .008, 0), 35, (-.25, -.288, .125 + i * .027), "x") for i in range(10)],
        *[turn(f"box(.17,.075,.008)|rot(24,0,0)|move(.115,0,0)", 72 * k, (a * .27, 0, .485)) for a in (-1, 1) for k in range(5)], *[cyl(a * .27, 0, .45, .045, .065, 14) for a in (-1, 1)],
        *[box(a * .42, b * .22, 0, .16, .07, .085, 0) for a in (-1, 1) for b in (-1, 1)], box(-.44, .3, .16, .12, .04, .16, 0))
    add("d_vent_steel", "STEEL", box(.14, .04, 0, .64, .38, .025, 0), cyl(0, 0, .02, .125, .03, 20), cyl(0, 0, 0, .08, .33, 20), hoop(0, 0, .2, .084, .008, 18, 3), lathe([(0, .43), (.05, .425), (.155, .375), (.155, .36), (0, .36)], 24),
        *round_(4, box(.085, 0, .3, .012, .012, .07, 0)), cyl(.3, .08, .02, .09, .025, 16), cyl(.3, .08, 0, .055, .23, 16), lathe([(0, .3), (.03, .295), (.105, .262), (.105, .25), (0, .25)], 20, (.3, .08, 0)),
        *[turn(box(.06, 0, .2, .01, .01, .06, 0), 90 * k, (.3, .08, 0)) for k in range(4)], *[bolt(.14 + a * .28, .04 + b * .15, .022, .012, .014) for a in (-1, 1) for b in (-1, 1)], cyl(.16, -.06, 0, .03, .15, 12), lie(.16, -.09, .15, .03, .09, "y", 12))
    add("d_tank_steel", "STEEL", cyl(0, 0, .22, .35, .54, 32), lathe([(0, .93), (.04, .925), (.38, .775), (.385, .755), (0, .755)], 32), *[hoop(0, 0, .28 + i * .11, .352, .008, 28, 3) for i in range(5)], cyl(0, 0, .19, .37, .03, 32),
        cyl(.14, -.1, .85, .07, .05, 16), *[box(a * .045, -.375, .2, .009, .009, .66, 0) for a in (-1, 1)], *[box(0, -.375, .24 + i * .07, .09, .009, .009, 0) for i in range(9)], *[box(0, -.362, z, .11, .03, .01, 0) for z in (.35, .65)],
        cyl(.2, .2, 0, .025, .22, 12), cyl(.2, .2, .08, .045, .02, 12))
    add("d_tank_graphite", "GRAPHITE", *[box(a * .22, b * .22, 0, .04, .04, .2, 0) for a in (-1, 1) for b in (-1, 1)], *[box(a * .22, b * .22, 0, .1, .1, .015, 0) for a in (-1, 1) for b in (-1, 1)],
        *[bar((s * .22, b * .22, .02), (-s * .22, b * .22, .18), .008, 6) for s in (-1, 1) for b in (-1, 1)], *[bar((a * .22, s * .22, .02), (a * .22, -s * .22, .18), .008, 6) for s in (-1, 1) for a in (-1, 1)], frame(0, 0, .17, .5, .5, .04, .025))
    # lattice mast with sector antennas, a dish and a beacon
    c = [(.085 * cos(2 * pi * k / 3 + pi / 2), .085 * sin(2 * pi * k / 3 + pi / 2)) for k in range(3)]
    q = lambda k, z: (c[k % 3][0] * (1 - .35 * z / 1.25), c[k % 3][1] * (1 - .35 * z / 1.25), z)
    add("d_mast_steel", "STEEL", cyl(0, 0, 0, .14, .025, 20), *[bolt(.115 * cos(k * pi / 3), .115 * sin(k * pi / 3), .022, .012, .014) for k in range(6)], *[bar(q(k, 0), q(k, 1.25), .009, 6) for k in range(3)],
        *[bar(q(k, .02 + .205 * j), q(k + 1, .02 + .205 * (j + 1)), .005, 4) for j in range(6) for k in range(3)], cyl(0, 0, 1.24, .07, .015, 16), cyl(0, 0, 1.25, .014, .72, 10), cyl(0, 0, 1.97, .024, .03, 10),
        *[turn(f"box(.07,.035,.3)|bevel(all,.008)|move(0,-.2,0)", 120 * k + 20, (0, 0, .92)) for k in range(3)], *[turn(f"box(.012,.14,.012)|move(0,-.12,0)", 120 * k + 20, (0, 0, z)) for k in range(3) for z in (.84, 1.0)],
        turn(lathe([(0, 0), (.05, 0), (.1, .035), (.105, .035), (.055, -.004), (0, -.014)], 20), 90, (.12, -.1, .6), "x"), bar((.12, -.1, .6), (.12, -.17, .6), .005, 6), bar((0, 0, .6), (.12, -.1, .6), .009, 6), box(0, 0, 1.4, .3, .012, .012, 0), box(0, 0, 1.55, .22, .012, .012, 0))
    # stair house
    add("d_house_stone", "STONE", cut(box(0, 0, 0, 1, .72, .46, 0), box(-.25, -.36, -.02, .19, .05, .4, 0), box(.2, -.36, .1, .4, .05, .27, 0)), box(0, 0, .46, 1.06, .78, .03, 0), frame(0, 0, .49, 1.02, .74, .05, .035), box(-.25, -.43, 0, .3, .16, .02, 0), box(0, .02, .03, 1.02, .74, .03, 0))
    add("d_house_graphite", "GRAPHITE", box(-.25, -.352, .01, .17, .02, .36, 0), frame(-.25, -.352, .372, .19, .03, .004, .012), box(-.19, -.368, .17, .012, .018, .04, 0), box(-.25, -.364, .2, .07, .008, .12, 0), *[turn(box(0, 0, 0, .385, .03, .006, 0), 35, (.2, -.355, .115 + i * .027), "x") for i in range(9)],
        box(-.25, -.39, .4, .26, .08, .012, 0), box(-.05, -.372, .33, .05, .03, .03, 0), bar((.46, -.375, 0), (.46, -.375, .46), .012), *[box(.505, y, .02, .01, .012, .5, 0) for y in (.08, .2)], *[box(.508, .14, .06 + i * .06, .01, .12, .01, 0) for i in range(8)], cyl(.25, .1, .49, .06, .09, 14), cyl(-.2, .1, .49, .04, .14, 12))
    # cooling tower
    add("d_cooler_steel", "STEEL", box(0, 0, .08, .56, .56, .42, .01), *[box(a * .29, b * .29, .06, .045, .045, .46, .005) for a in (-1, 1) for b in (-1, 1)], *[frame(0, 0, z, .63, .63, .05, .025) for z in (.07, .49)], cut(cyl(0, 0, .5, .27, .12, 24), cyl(0, 0, .4, .24, .4, 24)), hoop(0, 0, .62, .262, .01, 18, 3),
        *[hoop(0, 0, .612, r, .004, 18, 3) for r in (.08, .16)], *[turn(box(0, 0, 0, .5, .008, .008, 0), 60 * k, (0, 0, .608)) for k in range(3)], *[f"tube([(.3,{y},{z}),(.4,{y},{z}),(.4,{y},{n(z - .05)}),(.4,{y},0)],r=.03,segs=12)" for y, z in ((.16, .4), (-.16, .22))],
        *[lie(.33, y, z, .045, .015, "x", 12) for y, z in ((.16, .4), (-.16, .22))], *[cyl(.4, y, .1, .045, .015, 12) for y in (-.16, .16)], *[box(a * .06 - .1, .33, .06, .008, .008, .52, 0) for a in (-1, 1)], *[box(-.1, .33, .1 + i * .06, .12, .008, .008, 0) for i in range(8)])
    add("d_cooler_graphite", "GRAPHITE", *[turn("box(.19,.09,.008)|rot(28,0,0)|move(.13,0,0)", 60 * k, (0, 0, .55)) for k in range(6)], cyl(0, 0, .5, .055, .1, 16), *[turn(box(0, 0, 0, .5, .03, .006, 0), b * 35, (0, -b * .288, .115 + i * .038), "x") for b in (-1, 1) for i in range(10)],
        *[turn(box(0, 0, 0, .03, .5, .006, 0), 35, (-.288, 0, .115 + i * .038), "y") for i in range(10)], *[box(a * .26, b * .26, 0, .12, .12, .07, 0) for a in (-1, 1) for b in (-1, 1)])
    # roof light: low glass gable on a kerb
    add("d_skylight_steel", "STEEL", frame(0, 0, 0, 1.14, .54, .05, .07), frame(0, 0, .07, 1.1, .5, .03, .015), box(0, 0, .175, 1.08, .025, .018, 0), *[bar((-.5 + i * .2, b * .23, .085), (-.5 + i * .2, 0, .18), .008, 6) for i in range(6) for b in (-1, 1)], *[box(-.3, -.12, .135, .19, .02, .012, 0), box(-.3, -.14, .15, .03, .03, .012, 0)])
    add("d_skylight_glass", "GLASS", "extrude2d([(-.225,.08),(.225,.08),(0,.17)],-.52,.52)|rot(90,0,90)")
    # entrance: canopy with ribs, revolving door between two wings, name band, bollards
    add("d_entrance_steel", "STEEL", box(0, -.18, .5, 1.02, .42, .022, 0), *[box(-.48 + i * .12, -.18, .485, .014, .4, .018, 0) for i in range(9)], box(0, -.392, .482, 1.04, .016, .055, 0), *[bar((a * .44, -.34, .03), (a * .44, -.34, .49), .012, 10) for a in (-1, 1)], *[cyl(a * .44, -.34, .03, .028, .012, 12) for a in (-1, 1)],
        *[bar((a * .44, -.02, .66), (a * .44, -.34, .515), .006, 6) for a in (-1, 1)], cut(cyl(0, -.06, .04, .15, .43, 28), cyl(0, -.06, .06, .14, .36, 28), box(0, -.2, .05, .16, .2, .37, 0)), *[turn(box(0, 0, 0, .26, .008, .36, 0), 45 + 90 * k, (0, -.06, .05)) for k in (0, 1)],
        *[box(a * x, -.025, .04, .014, .03, .44, 0) for a in (-1, 1) for x in (.17, .3, .44)], *[box(a * .305, -.03, .3, .27, .014, .012, 0) for a in (-1, 1)], *[box(a * x, -.05, .18, .008, .014, .12, 0) for a in (-1, 1) for x in (.285, .315)], box(0, -.03, .56, .62, .02, .07, 0), *[bar((a * .56, -.42, .02), (a * .56, -.42, .13), .014, 8) for a in (-1, 1)])
    add("d_entrance_stone", "STONE", box(0, -.2, 0, 1.24, .54, .018, 0), box(0, -.17, .018, 1.1, .42, .018, 0), box(0, -.13, .036, .98, .3, .01, 0), *[box(a * .53, -.06, .03, .13, .13, .1, .012) for a in (-1, 1)])
    add("d_entrance_light", "LAMP", *[box(-.42 + i * .12, -.2, .492, .06, .16, .004, 0) for i in range(8)], *[box(-.24 + i * .06, -.043, .58, .035, .004, .03, 0) for i in range(9)])
    # street lamp: door in the base, collars, curved bracket, finned head
    add("d_lamp_graphite", "GRAPHITE", cyl(0, 0, 0, .06, .02, 14), cyl(0, 0, .02, .038, .16, 14), box(0, -.037, .05, .03, .006, .09, 0), cyl(0, 0, .175, .032, .015, 14), "cone(.024,.014,1.02,segs=12)|move(0,0,.69)", cyl(0, 0, .8, .024, .02, 12), cyl(0, 0, 1.15, .02, .03, 12),
        "tube([(0,0,1.12),(.03,0,1.19),(.1,0,1.21),(.2,0,1.2)],r=.009,segs=8)", box(.25, 0, 1.178, .17, .062, .018, .005), *[box(.2 + i * .02, 0, 1.195, .006, .05, .014, 0) for i in range(6)], box(.17, 0, 1.18, .03, .035, .035, .005), cyl(.31, 0, 1.195, .01, .02, 8), *[bolt(.047 * cos(k * pi / 2 + .7), .047 * sin(k * pi / 2 + .7), .018, .007, .01) for k in range(4)],
        bar((0, 0, .72), (-.13, 0, .72), .005, 6), box(-.075, 0, .47, .1, .004, .24, 0), bar((0, 0, .47), (-.13, 0, .47), .004, 6))
    add("d_lamp_light", "LAMP", *[box(.2 + i * .033, 0, 1.17, .024, .046, .009, 0) for i in range(4)])
    add("d_planter_stone", "STONE", cut(box(0, 0, .015, .5, .5, .105, .012), box(0, 0, .07, .36, .36, .1, 0), *[box(0, s * .25, .05, .6, .02, .012, 0) for s in (-1, 1)]), box(0, 0, 0, .44, .44, .03, 0), *[box(0, s * (.2 + .032 * k), .12, .5, .022, .012, 0) for s in (-1, 1) for k in (0, 1)], *[box(s * (.2 + .032 * k), 0, .12, .022, .34, .012, 0) for s in (-1, 1) for k in (0, 1)],
        *[f"sphere({n(r)},segs=10)|scale(1,1,.6)|move({n(x)},{n(y)},.09)" for x, y, r in ((.1, .1, .03), (-.11, .06, .025), (.05, -.12, .028), (-.08, -.1, .02))])


def halls():
    # the row of columns: pedestal, fluted shaft with collars, capital, beam, cross beam
    add("k_base", "GRAPHITE", box(0, 0, 0, 1.9, 1.9, .16, .03), cut(box(0, 0, .16, 1.72, 1.72, .16, .02), *[box(0, s * .86, .2, 1.3, .05, .08, 0) for s in (-1, 1)], *[box(s * .86, 0, .2, .05, 1.3, .08, 0) for s in (-1, 1)]), lathe([(0, .5), (.6, .5), (.62, .47), (.66, .46), (.72, .43), (.72, .4), (.67, .37), (.67, .35), (.78, .33), (.8, .3), (0, .3)], 56), *[bolt(a * .83, b * .83, .16, .05, .05) for a in (-1, 1) for b in (-1, 1)], *[bolt(.74 * cos(k * pi / 4 + .39), .74 * sin(k * pi / 4 + .39), .31, .025, .03) for k in range(8)])
    flutes = "[(0.59*cos(i*15),0.59*sin(i*15),0) for i in range(24)]"
    add("k_column", "SILVER", f"cyl(.555,7.7,segs=72)|cut(cyl(.062,7.1,segs=10),at={flutes})|move(0,0,4)", *[lathe([(.5, z), (.6, z), (.62, z + .03), (.62, z + .09), (.6, z + .12), (.5, z + .12)], 56) for z in (.0, .14, 7.74, 7.88)], lathe([(.5, 2.55), (.6, 2.55), (.6, 2.75), (.5, 2.75)], 56), *[f"cyl(.028,.03,segs=6)|rot(0,90,0)|move(.61,0,2.65)|rot(0,0,{45 * k})" for k in range(8)])
    add("k_capital", "GRAPHITE", lathe([(0, 0), (.58, 0), (.6, .03), (.6, .06), (.57, .08), (.66, .15), (.76, .2), (.8, .24), (0, .24)], 56), box(0, 0, .22, 1.62, 1.62, .1, .02), box(0, 0, .32, 1.8, 1.8, .18, .03), *[box(-.7 + .2 * i, s * .84, .25, .09, .06, .07, 0) for i in range(8) for s in (-1, 1)], *[box(s * .84, -.7 + .2 * i, .25, .06, .09, .07, 0) for i in range(8) for s in (-1, 1)],
        *[turn("extrude2d([(.55,.02),(.62,.02),(.78,.2),(.55,.2)],-.05,.05)|rot(90,0,0)", 45 * k) for k in range(8)])
    add("k_beam", "GRAPHITE", cut(box(0, 0, 0, 1.4, 4.66, .8, .03), *[box(s * .7, 0, .12, .08, 4.3, .16, .01) for s in (-1, 1)], *[box(0, -1.54 + 1.54 * i, -.1, .9, 1.2, .22, .02) for i in range(3)]), *[box(s * .72, 0, .62, .1, 4.66, .18, .015) for s in (-1, 1)], *[box(s * .73, -2.2 + .22 * i, .5, .07, .11, .1, 0) for s in (-1, 1) for i in range(21)],
        *[f"cyl(.035,.04,segs=6)|rot(0,90,0)|move({n(s * .71)},{n(y)},.38)" for s in (-1, 1) for y in (-2.2, -1.9, 1.9, 2.2)], *[box(0, s * 2.28, -.02, 1.3, .1, .06, .01) for s in (-1, 1)])
    add("k_beam_line", "RIM", *[box(a * .765, 0, .36, .03, 4.5, .06, 0) for a in (-1, 1)])
    add("k_cross", "GRAPHITE", cut(box(0, 0, .06, 13.4, .5, .38, .02), *[box(-5.5 + 1.1 * i, 0, .13, .8, 1, .24, .06) for i in range(11)]), box(0, 0, 0, 13.4, .9, .08, .02), box(0, 0, .42, 13.4, .9, .08, .02), *[box(-6.05 + 1.1 * i, 0, .07, .06, .84, .36, .01) for i in range(12)], *[bolt(-6.05 + 1.1 * i + .16, s * .33, .5, .035, .035) for i in range(11) for s in (-1, 1)])
    add("k_pilaster", "GRAPHITE", cut(box(0, 0, .8, 1.5, 1.5, 10.9, .04), *[box(0, -.75, 1.4 + 3.3 * i, 1.0, .12, 2.9, .03) for i in range(3)], *[box(s * .75, 0, 1.4 + 3.3 * i, .12, 1.0, 2.9, .03) for i in range(3) for s in (-1, 1)]), box(0, 0, 0, 1.7, 1.7, .5, .05), box(0, 0, .5, 1.6, 1.6, .32, .04), box(0, 0, 11.7, 1.6, 1.6, .3, .04), box(0, 0, 12, 1.7, 1.7, .4, .05),
        *[box(-.3 + .2 * k, -.7, 1.5 + 3.3 * i, .05, .08, 2.7, .01) for i in range(3) for k in range(4)], *[box(s * .7, -.3 + .2 * k, 1.5 + 3.3 * i, .08, .05, 2.7, .01) for s in (-1, 1) for i in range(3) for k in range(4)], *[boltf(a * .66, -.75, z, .045, .04) for a in (-1, 1) for z in (1.15, 4.55, 7.85, 11.4)])
    # platform: two steps, panels with cooling slots, corner posts, glands
    add("k_platform", "GRAPHITE", box(0, 0, 0, 4, 3.6, .16, .03), box(0, 0, .16, 3.7, 3.3, .14, .03), cut(box(0, 0, .34, 3, 2.6, .8, .04), box(0, -1.3, .46, 1.7, .1, .52, .02), *[box(s * 1.5, -.72 + .16 * i, .5, .12, .08, .46, .02) for s in (-1, 1) for i in range(10)]), box(0, 0, .3, 2.8, 2.4, .06, .01), box(0, 0, 1.12, 3.06, 2.66, .08, .02),
        *[box(a * 1.46, b * 1.26, .34, .16, .16, .8, .02) for a in (-1, 1) for b in (-1, 1)], *[bolt(a * 1.42, b * 1.22, 1.2, .045, .04) for a in (-1, 1) for b in (-1, 1)], *[bolt(a * 1.9, b * 1.7, .16, .05, .04) for a in (-1, 1) for b in (-1, 1)], *[boltf(a * .95, -1.3, z, .035, .03) for a in (-1, 1) for z in (.44, 1.0)],
        *[box(-.68 + .17 * i, -1.262, .5, .09, .04, .44, .01) for i in range(9)], *[lie(a * 1.2, -1.33, .72, .07, .08, "y", 16) for a in (-1, 1)], lathe([(0, 1.2), (.82, 1.2), (.86, 1.215), (.86, 1.23), (0, 1.23)], 48))
    add("k_platform_line", "RIM", frame(0, 0, .3, 3.3, 2.9, .06, .04), frame(0, 0, 1.2, 2.7, 2.3, .05, .03))


def credentials():
    # signed contract: board with a raised edge, stacked pages, spring clip, seal
    add("k_doc_body", "SILVER_DARK", "box(2.1,.07,2.8)|bevel(all,.025)|move(0,.03,0)", "box(1.86,.03,2.5)|bevel(all,.008)|move(0,-.02,-.04)", "box(1.84,.03,2.48)|move(.012,-.012,-.052)", *[f"box(.05,.13,2.8)|bevel(all,.015)|move({s * 1.03},0,0)" for s in (-1, 1)], *[f"box(2.1,.13,.05)|bevel(all,.015)|move(0,0,{s * 1.38})" for s in (-1, 1)],
        "box(.9,.12,.2)|bevel(all,.03,segs=2)|move(0,-.07,1.3)", "cyl(.045,.8,segs=20,axis=x)|move(0,-.13,1.33)", *[f"torus(.06,.014,segs=20,rings=8)|rot(0,90,0)|move({n(x)},-.12,1.33)" for x in (-.3, -.24, .24, .3)], *[boltf(a * .97, -.065, z, .028, .02) for a in (-1, 1) for z in (-1.32, 1.32)],
        "cyl(.27,.05,segs=40,axis=y)|move(.56,-.05,-.72)", *[f"box(.05,.045,.09)|move(0,0,.275)|rot(0,{15 * k},0)|move(.56,-.05,-.72)" for k in range(24)], *[f"extrude2d([(0,0),(.13,0),(.1,-.42),(.05,-.34),(-.02,-.4)],.045,.06)|rot(90,0,{0})|move({n(.56 + s)},0,-.92)" for s in (-.14, .02)])
    add("k_doc_inlay", "INLAY", *[f"box({w},.04,.07)|move({n(-.75 + w / 2)},-.04,{n(1.0 - i * .2)})" for i, w in enumerate((.9, 1.5, 1.42, 1.5, 1.2, 1.5, 1.34, .8))], "tube([(-.7,-.06,-.78),(-.52,-.06,-.6),(-.4,-.06,-.86),(-.24,-.06,-.62),(-.1,-.06,-.84),(.08,-.06,-.68),(.2,-.06,-.76)],r=.022)", "box(.95,.03,.018)|move(-.27,-.035,-.95)", "torus(.2,.016,segs=36,rings=8)|rot(90,0,0)|move(.56,-.08,-.72)",
        "extrude2d([(-.1,0),(-.06,.045),(-.02,-.0),(.09,.12),(.13,.08),(-.02,-.09)],.078,.09)|rot(90,0,0)|move(.55,0,-.74)")
    # public hall: steps, fluted columns with bases and capitals, doors, windows, gable with teeth, roof ribs
    col = lambda x, y: [cut(f"cyl(.115,1.2,segs=24)|move({n(x)},{n(y)},-.17)", *[f"cyl(.02,1.3,segs=6)|move({n(x + .122 * cos(k * pi / 5))},{n(y + .122 * sin(k * pi / 5))},-.17)" for k in range(10)]), f"box(.34,.34,.05)|move({n(x)},{n(y)},-.82)", f"cyl(.15,.05,segs=20)|move({n(x)},{n(y)},-.775)", f"cyl(.145,.04,segs=20)|move({n(x)},{n(y)},.44)", f"box(.33,.33,.05)|move({n(x)},{n(y)},.475)"]
    add("k_hall_body", "SILVER_DARK", *[f"box({n(2.9 - .1 * i)},{n(1.7 - .1 * i)},.085)|bevel(all,.008)|move(0,{n(.03 * i)},{n(-1.22 + .083 * i)})" for i in range(5)], cut("box(2.1,.75,1.36)|bevel(all,.01)|move(0,.25,-.17)", "box(.34,.12,.86)|move(0,-.12,-.42)", *[f"box(.22,.12,.62)|move({n(x)},-.12,-.2)" for x in (-.8, -.45, .45, .8)]),
        *[p for i in range(6) for p in col(-1.1 + i * .44, -.5)], *[p for s in (-1, 1) for p in col(s * 1.1, .12)], "box(2.62,1.46,.13)|bevel(all,.01)|move(0,0,.56)", "box(2.72,1.56,.06)|bevel(all,.008)|move(0,0,.67)", *[f"box(.05,.06,.05)|move({n(-1.26 + .12 * i)},-.75,.64)" for i in range(22)],
        cut("extrude2d([(-1.4,0),(1.4,0),(0,.66)],-.76,.76)|rot(90,0,0)|move(0,0,.7)", "extrude2d([(-1.08,.07),(1.08,.07),(0,.56)],.72,.9)|rot(90,0,0)|move(0,0,.7)"), "cyl(.13,.05,segs=28,axis=y)|move(0,-.72,.9)", *[f"box(.02,.02,.8)|move({s * .02},-.13,-.44)" for s in (-1, 1)], *[f"box(.27,.05,.03)|move({n(x)},-.14,-.53)" for x in (-.8, -.45, .45, .8)],
        *[turn(f"box(1.5,.03,.02)", s * 25.2, (s * .69, -.7 + .2 * k, 1.05), "y") for s in (-1, 1) for k in range(8)], *[f"box(.16,.34,.2)|bevel(all,.01)|move({s * 1.28},-.72,-1.0)" for s in (-1, 1)], "cyl(.012,.3,segs=8)|move(0,-.1,1.48)")
    add("k_hall_inlay", "INLAY", "box(2.4,.03,.03)|move(0,-.735,.56)", *[f"box(.2,.02,.6)|move({n(x)},-.1,-.2)" for x in (-.8, -.45, .45, .8)], *[f"box(.14,.02,.8)|move({s * .085},-.1,-.43)" for s in (-1, 1)], "box(.16,.012,.09)|move(.085,-.1,1.58)")
    # identity card: raised rim, slot with a clip, chip, photo frame
    add("k_card_body", "SILVER_DARK", "box(3.1,2,.1)|bevel(vertical,.16,segs=6)|bevel(all,.015)|cut(box(.5,.12,1)|bevel(vertical,.05,segs=4)|move(0,.84,0))|rot(90,0,0)", "(box(3.1,2,.16)|bevel(vertical,.16,segs=6)|cut(box(2.94,1.84,1)|bevel(vertical,.1,segs=6)))|rot(90,0,0)", "(box(1.02,1.36,.1)|bevel(vertical,.06,segs=4)|cut(box(.94,1.28,1)|bevel(vertical,.04,segs=4)))|rot(90,0,0)|move(-.86,-.05,-.08)",
        "box(.34,.04,.62)|bevel(all,.012)|move(0,-.02,1.1)", "cyl(.1,.09,segs=24,axis=y)|move(0,-.05,1.32)", "torus(.13,.025,segs=28,rings=8)|rot(90,0,0)|move(0,0,1.5)", "box(.46,.06,.34)|bevel(all,.03)|move(1.1,-.04,-.52)", *[f"box(.018,.03,.3)|move({n(1.1 + x)},-.078,-.52)" for x in (-.12, 0, .12)], *[f"box(.42,.03,.016)|move(1.1,-.078,{n(-.52 + z)})" for z in (-.06, .06)])
    add("k_card_inlay", "INLAY", "sphere(.2,segs=36)|scale(1,.3,1.15)|move(-.86,-.07,.2)", "extrude2d([(-.38,0),(-.36,.2),(-.24,.32),(-.1,.38),(.1,.38),(.24,.32),(.36,.2),(.38,0)],.055,.12)|rot(90,0,0)|move(-.86,0,-.64)", *[f"box({w},.05,{h})|move({n(-.12 + w / 2)},-.06,{z})" for w, h, z in ((1.3, .11, .46), (.86, .06, .26), (1.3, .045, .08), (1.12, .045, -.04), (1.24, .045, -.16))],
        *[f"box({n(w)},.05,.3)|move({n(-.12 + x)},-.06,-.52)" for x, w in ((.02, .03), (.08, .015), (.13, .04), (.2, .015), (.25, .03), (.31, .015), (.36, .045), (.44, .015), (.49, .03), (.56, .015), (.61, .04), (.69, .02), (.74, .03))])


def places():
    # machined block for the map of Texas: hundreds of copies, front face towards -y
    add("k_block", "GRAPHITE", "(box(1,1,1)|bevel(all,.06,segs=2)|cut(box(.74,.1,.74)|move(0,-.5,0)))", "box(.5,.05,.5)|bevel(all,.015)|move(0,-.465,0)")
    for i, r in enumerate((11, 9.4, 7.8)):
        k = 36 - 6 * i
        add("k_plaza", "SLAB", cut(cyl(0, 0, i * .3, r, .3, 128), *[turn(f"box(1.7,.05,.1)|move({n(r - .8)},0,0)", 360 / k * j, (0, 0, i * .3 + .3)) for j in range(k)]))
    add("k_plaza", "SLAB", *[turn(f"box(.5,.16,.08)|bevel(all,.01)|move(10.2,0,0)", 30 * j + 15, (0, 0, .32)) for j in range(12)], *[turn(f"cyl(.09,.5,segs=14)|bevel(all,.02)|move(10.62,0,0)", 15 * j + 7.5, (0, 0, .55)) for j in range(24)], *[turn("box(.9,.5,.36)|bevel(all,.03)|move(8.6,0,0)", 60 * j, (0, 0, .78)) for j in range(6)],
        f"(cyl(6.6,.05,segs=96)|cut(cyl(6.3,.2,segs=96)))|move(0,0,.915)", *[turn("box(1.4,.07,.04)|move(5.4,0,0)", 15 * j, (0, 0, .915)) for j in range(24)])
    add("k_plaza_line", "RIM", *[f"torus({n(11 - i * 1.6 - .05)},.035,segs=96,rings=8)|move(0,0,{n(.3 + i * .3)})" for i in range(2)])
    add("k_plaza_gold", "GOLDLINE", "torus(7.75,.035,segs=96,rings=8)|move(0,0,.9)")
    # operations table: machined ring with panels, screws, scale and hand wheels
    add("k_table", "GRAPHITE", "revolve([(63,0),(66,0),(66,-.18),(66.6,-.18),(66.6,0),(72.6,0),(72.6,-.18),(73.1,-.18),(73.1,0),(74,0),(74,-1.2),(70,-2),(68,-5),(66,-5),(66,-6),(62,-14),(60,-14),(60,-.4),(63,-.4),(63,0)],segs=128)",
        *[turn(f"box({n(1.4 if j % 5 else 2.4)},.14,.08)|move({n(65.4 - (1.4 if j % 5 else 2.4) / 2)},0,0)", 3.6 * j, (0, 0, .02)) for j in range(100)], *[turn("cyl(.35,.3,segs=6)|move(73.5,0,0)", 7.5 * j, (0, 0, .1)) for j in range(48)],
        *[turn("box(4.2,5.4,.3)|bevel(all,.12)|move(69.6,0,0)", 22.5 * j + 11.25, (0, 0, .1)) for j in range(16)], *[turn(f"box(.5,.5,.3)|bevel(all,.06)|move({n(68.4 + .8 * a)},{n(-1.6 + .8 * b)},0)", 22.5 * j + 11.25, (0, 0, .32)) for j in range(16) for a in range(4) for b in range(5)], *[turn("cyl(1.1,.8,segs=32)|bevel(all,.12)|move(69.6,0,0)", 22.5 * j, (0, 0, .35)) for j in range(16)])
    add("k_table_line", "RIM", "revolve([(63.1,.02),(63.35,.02),(63.35,.1),(63.1,.1),(63.1,.02)],segs=128)")
    add("k_sheet", "SHEET", "box(4.5,.08,6)|bevel(all,.02)", *[f"box(.46,.12,.07)|bevel(all,.015)|move({n(a * 2.04)},0,{n(b * 2.99)})" for a in (-1, 1) for b in (-1, 1)], *[f"box(.07,.12,.46)|bevel(all,.015)|move({n(a * 2.24)},0,{n(b * 2.8)})" for a in (-1, 1) for b in (-1, 1)], *[boltf(a * 2.24, -.06, b * 2.99, .028, .02) for a in (-1, 1) for b in (-1, 1)])
    # more for the civic hall in the middle of the district: centre y = 17, front y = 17 - 9
    C = 17
    for a in (-1, 1):
        for yy, s in ((C - 9, -1), (C + 9, 1)):
            add("hall_more_silver", "SILVER", *[box(a * (.9 + .62 * i), yy + s * .12, 7.98, .32, .3, .3, 0) for i in range(22)])
        add("hall_more_silver", "SILVER", *[box(a * 14.62, C - 8.4 + .62 * i, 7.98, .3, .32, .3, 0) for i in range(28)])
        add("hall_more_silver", "SILVER", box(a * 16.2, C - 10.2, .5, 1.1, 1.1, 1.5, .06), box(a * 2.9, C - 10.2, .5, 1.1, 1.1, 1.5, .06), *[cyl(a * x, C - 10.2, 2.0, .09, 2.2, 12) for x in (2.9, 16.2)], *[f"sphere(.3,segs=16)|move({n(a * x)},{C - 10.2},4.35)" for x in (2.9, 16.2)],
            cyl(a * 13, C - 6, 9.1, .05, 4.2, 10), box(a * 13 + .8, C - 6, 12.2, 1.5, .03, .9, 0), *[box(a * (3.4 + .85 * i), C - 7.9, 9.1, .12, .12, .82, 0) for i in range(12)], box(a * 8.2, C - 7.9, 9.9, 10, .2, .12, .02), *[box(a * (3.2 + 10 * k), C - 7.9, 9.1, .4, .4, 1.1, .03) for k in (0, 1)])
        add("hall_more_graphite", "GRAPHITE", *[box(a * 8.6, C - 5.9, z, 9.3, .1, .12, 0) for z in (3.4, 5.2, 7.0)], frame(a * 8.6, C - 5.95, 1.5, 2.2, .3, .1, 3.0))
    add("hall_more_silver", "SILVER", *[turn("box(.34,.34,.5)|move(4.4,0,0)", 0, (dx, C + dy, 14.35)) for dx in (-8.6, -6.4, -4.4, -2.4, -.2) for dy in (-3, 3)], cyl(0, C, 14.15, 2.3, .5, 40), *[turn(cyl(1.9, 0, 0, .12, 1.4, 10), 30 * k, (0, C, 14.6)) for k in range(12)], cyl(0, C, 16, 2.2, .2, 40), lathe([(0, 17.7), (.6, 17.55), (1.3, 17.1), (1.75, 16.5), (1.85, 16.15), (0, 16.15)], 40, (0, C, 0)), *[box(s * 7.9, C + yy, 12.6, .4, .4, .7, .03) for s in (-1, 1) for yy in (-5, 5)])


if __name__ == "__main__":
    roof_and_street(), halls(), credentials(), places()
    src, out = HOME / f"Scripts/WLD-05_detailed_{V}.sculta", HOME / f"Exports/WLD-05_detailed_{V}.glb"
    text = "units(\"m\")\n# LCG07 WLD-05 the detailed parts. Written by make_detailed.py; do not edit by hand.\n"
    text += "".join(part(k, items, mat, "LCG07/detailed") for k, (mat, items) in S.items())
    src.write_text(text, encoding="ascii")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "m", "--smooth", "32", "-o", out, src], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    log = r.stdout + r.stderr
    out.with_suffix(".log").write_text(log, encoding="utf-8")
    rows = [x for x in log.splitlines() if x.startswith("- ")]
    print("WLD-05 exit", r.returncode, "parts", len(S), "listed", len(rows), "not watertight", [x[:160] for x in rows if "WT=ok" not in x])
    for x in rows:
        print(x[:120])
    if r.returncode:
        print(log[:1800])
    sys.exit(bool(r.returncode))
