"""LCG09 film: the hard parts of the scene guide of 2026-12-25, written as Sculta source and built.  python make_film_parts.py [v001]
Millimetres, x right, y away from the typist, z up. One part per material: "name__surface". Shape helpers come from make_parts.py."""
import subprocess
import sys
from math import cos, pi, sin

import make_parts as Q
from make_parts import HOME, SCULTA, V, add, arc, cyl, front, gear, lathe, lying, n

P = Q.P
P.clear()


def box(x, y, z, w, d, h, b=.25):
    return Q.box(x, y, z, w, d, h, b)


def cut(a, *bs):
    return f"({a})" + "".join(f"|cut({b})" for b in bs)


# ---- KEY-03: one switch, cut open towards the typist (z = 0 is the top of the plate)
FRONT = box(0, -9.2, -9, 20, 10, 20, .01)
add("sw_base__black", cut(box(0, 0, -5, 13.9, 13.9, 5, .3), box(0, 0, -3.9, 11.6, 11.6, 6, .1), FRONT), cyl(0, 0, -4.2, 2.6, .8), cyl(0, 0, -4.2, 1.0, 2.6, 24), cyl(0, 0, -8.2, 1.95, 3.4, 32))
add("sw_lip__black", cut(box(0, 0, 0, 15.6, 15.6, 1, .25), box(0, 0, -1, 11.6, 11.6, 4, .1), FRONT))
add("sw_top__clear", cut(box(0, 0, 1, 13.2, 12.8, 5.4, 1.1), box(0, 0, 0, 11.2, 10.8, 5.4, .6), box(0, 0, 3, 7.6, 6.0, 6, .1), FRONT))
add("sw_stem__red", box(0, .2, 1.0, 7.0, 5.4, 4.4, .35), box(0, .2, 5, 4.1, 1.3, 3.7, .12), box(0, .2, 5, 1.3, 4.1, 3.7, .12), box(-3.9, .2, -1.6, 1.0, 2.2, 6.4, .15), box(3.9, .2, -1.6, 1.0, 2.2, 6.4, .15), cyl(0, .2, -.6, 1.7, 1.9, 32))
leaf = lambda x: [(x, -3.6), (x + .22, -3.6), (x + .22, .4), (x + 1.0, 2.0), (x + .22, 3.8), (x, 3.8), (x + .74, 2.0), (x, .5)]
add("sw_leaf_a__copper", front(leaf(-5.4), -1.1, 2.4), cyl(-3.8, 2.5, -8.4, .55, 4.6, 20))
add("sw_leaf_b__copper", front([(-a, b) for a, b in reversed(leaf(-5.4))], -1.1, 2.4), cyl(3.8, 2.5, -8.4, .55, 4.6, 20))
add("stab_house__black", cut(box(0, 0, -5, 6.6, 12, 11, .5), box(0, -3.2, -4, 4.2, 7, 8, .2)))
add("stab_stem__red", box(0, -1.5, -1, 3.6, 4.4, 7, .3), box(0, -1.5, 5, 4.1, 1.3, 3.6, .1), box(0, -1.5, 5, 1.3, 4.1, 3.6, .1))
# ---- KEY-04: the map
add("office__metal", lathe([(0, 0), (1.05, 0), (1.05, .5), (.62, .8), (.62, 3.0), (.86, 3.2), (.86, 3.7), (.6, 4.0), (0, 4.0)], segs=40))
add("office__light", lathe([(0, 3.9), (.52, 3.9), (.52, 4.35), (.3, 4.6), (0, 4.62)], segs=36), f"torus(1.35,.09,segs=64,rings=10)|move(0,0,.1)")
add("frame__metal", cut(box(0, 0, -7, 236, 128, 7.6, 1.2), box(0, 0, -5, 224, 116, 9, .6)))
# ---- KEY-05: on the function keys
add("collar__metal", cut(box(0, 0, 0, 13.4, 10.6, .5, .15), box(0, 0, -1, 12.4, 9.6, 3, .1)))
add("diaphragm__metal", lathe([(2.3, -.5), (3.0, -.5), (3.0, .5), (2.3, .5)], segs=64) + "|rot(90,0,0)|move(0,0,5)", box(0, 0, 0, 1.0, .8, 2.1, .15), box(0, 0, 0, 3.4, 2.2, .5, .15))
add("diaphragm__skin", lathe([(0, -.15), (.8, -.3), (2.35, .1), (2.35, .25), (.8, -.1), (0, .05)], segs=64) + "|rot(90,0,0)|move(0,0,5)")
add("arm__metal", cut(front(arc(0, 0, .9, 90, 270) + arc(7.5, 0, .7, -90, 90), -.25, .5), lying(0, -.6, 0, .4, 2, 24), lying(7.5, -.6, 0, .3, 2, 24)), lying(0, -.5, 0, .38, 1.0, 24))
add("post__metal", cyl(0, 0, 0, .55, 3.4, 24), cyl(0, 0, 0, 1.2, .4, 32))
add("archive__metal", cut(box(0, 0, 0, 12, 7.4, 6.4, .4), box(0, 0, .5, 11.2, 6.6, 8, .2)), box(0, -3.85, 2.4, 4.6, .5, 1.8, .12), *[box(x, -3.9, 1.2, .5, .5, .5, .1) for x in (-5, 5)])
add("folders__paper", *[box(-.6 + .3 * i, -2.1 + 1.15 * i, .6, 10.2, .28, 6.6 + .25 * (i % 2), .05) for i in range(4)])
# ---- KEY-06: the number pad mechanisms
add("track__metal", cut(box(0, 0, 0, 46, 10, 3.4, .5), box(0, 0, 1.6, 42, 3.2, 4, .1)), *[cyl(x, 3.4, 3, .9, .7, 24) for x in (-20, -10, 0, 10, 20)], *[cyl(x, -3.4, 3, .9, .7, 24) for x in (-20, 20)])
add("track__scale", *[box(-18 + 2 * i, -3.6, 3.35, .22, 1.8 if i % 5 == 0 else 1.0, .12, .02) for i in range(19)])
add("slider__metal", box(0, 0, 1.7, 6.4, 3.0, 2.6, .3), box(0, 0, 3.7, 7.6, 7.6, 1.6, .4), cyl(0, 0, 5, 2.4, 1.2, 40), cyl(0, 0, 6, 1.4, 5.4, 32))
add("slider__light", lathe([(0, 11), (2.0, 11.3), (2.7, 13.2), (2.0, 15.1), (0, 15.8)], segs=48))
add("goal__metal", lathe([(4.6, 0), (6.4, 0), (6.4, 4.4), (5.8, 5.0), (4.6, 5.0)], segs=72), *[box(5.6 * cos(a * pi / 2 + .785), 5.6 * sin(a * pi / 2 + .785), 0, 2.4, 2.4, 6.2, .3) for a in range(4)])
add("goal__light", f"torus(5.4,.34,segs=96,rings=12)|move(0,0,5.3)")
add("carousel__metal", cut(cyl(0, 0, 0, 17, 2.4, 96), *[cyl(11.5 * cos(2 * pi * i / 5 + pi / 2 * 3), 11.5 * sin(2 * pi * i / 5 + pi / 2 * 3), -1, 3.2, 6, 40) for i in range(5)]), cyl(0, 0, 2, 5, 2, 64), cyl(0, 0, 3.6, 3.0, 2.2, 48), *[cyl(8 * cos(2 * pi * i / 10), 8 * sin(2 * pi * i / 10), 2.2, .5, .5, 16) for i in range(10)])
add("carousel_teeth__metal", f"({gear(18.6, 48, 1.4)})|rot(-90,0,0)|move(0,0,.2)")
add("socket__metal", cut(box(0, 0, 0, 13, 13, 5, .6), cyl(0, 0, 1.2, 3.3, 8, 48)), *[cyl(x, y, 4.6, .8, .7, 20) for x in (-5, 5) for y in (-5, 5)])
add("socket__light", f"torus(3.9,.28,segs=72,rings=10)|move(0,0,5.05)")
add("tool_shank__metal", cyl(0, 0, -6, 3.0, 9, 40), cyl(0, 0, 3, 3.9, 1.0, 40))
add("tool_code__metal", *[f"({front([(-3.4, 0), (-2.2, 0), (-.2, 3), (-2.2, 6), (-3.4, 6), (-1.4, 3)], -.6, 1.2)})|move({x},0,5)" for x in (-1.2,)], *[f"({front([(3.4, 0), (1.4, 3), (3.4, 6), (2.2, 6), (.2, 3), (2.2, 0)], -.6, 1.2)})|move(1.2,0,5)"], cyl(0, 0, 3.5, .8, 2, 20), box(0, 0, 4.4, 8.4, 1.0, .7, .1))
add("tool_shield__metal", front([(0, 0), (3.2, 2.2), (3.4, 6.6), (0, 8), (-3.4, 6.6), (-3.2, 2.2)], -.7, 1.4) + "|move(0,0,3.6)")
add("tool_gear__metal", gear(4.2, 12, 1.4) + "|move(0,-.7,8.2)", cyl(0, 0, 3.6, .9, 1.6, 20))
add("tool_person__metal", lathe([(0, 3.8), (2.6, 3.8), (2.6, 5.4), (1.6, 7.4), (0, 7.8)], segs=40), Q.ball(0, 0, 9.6, 1.7))
add("tool_stack__metal", *[box(0, 0, 3.9 + 1.9 * i, 6.4, 4.4, 1.4, .25) for i in range(4)])
ticks = lambda r, m, l: [f"({box(0, r - l / 2, 0, .3, l, .16, .03)})|rot(0,0,{n(360 / m * i)})|move(0,0,0)" for i in range(m)]
for nm, r0, r1, m in (("dial_a", 13.2, 17.6, 31), ("dial_b", 8.4, 12.8, 24), ("dial_c", 3.6, 8.0, 12)):
    add(nm + "__metal", lathe([(r0, 0), (r1, 0), (r1, 2.2), (r1 - .4, 2.6), (r0 + .4, 2.6), (r0, 2.2)], segs=128))
    add(nm + "__ink", *[f"({box(0, r1 - 1.5, 2.56, .26, 1.5 if i % 3 else 2.4, .12, .02)})|rot(0,0,{n(360 / m * i)})" for i in range(m)])
    add(nm + "__light", f"({box(0, (r0 + r1) / 2, 2.5, 1.1, r1 - r0 - 1.2, .36, .1)})")
add("dial_hub__metal", cyl(0, 0, 0, 3.2, 4.4, 64), cyl(0, 0, 4, 2.2, .8, 48), lathe([(18.2, -.6), (20.4, -.6), (20.4, 1.8), (18.2, 1.8)], segs=128))
add("dial_index__light", front([(-1.2, 0), (1.2, 0), (0, -2.2)], -.4, .8) + "|rot(-90,0,0)|move(0,20.6,2.6)")
add("bed__metal", box(0, 0, 0, 48, 16, 2.2, .5), *[box(0, y, 2, 46, 1.6, 1.6, .3) for y in (-5.4, 5.4)], *[box(x, 0, 2, 2, 15, 7, .4) for x in (-23, 23)])
add("stop__metal", cut(box(0, 0, 3.4, 3.2, 14.4, 7.4, .5), box(0, 0, 5.6, 5, 7, 8, .3)), *[box(0, y, 2.4, 5.4, 3.4, 1.6, .3) for y in (-5.4, 5.4)], *[cyl(0, y, 10.6, 1.2, .6, 24) for y in (-5.4, 5.4)])
add("stop__light", *[box(0, y, 10.7, 1.0, 1.0, .5, .1) for y in (-5.4, 5.4)])
add("carriage__metal", box(0, 0, 4.2, 9, 9.4, 3.2, .5), box(0, 0, 7.2, 6.2, 6.2, 2.2, .4), *[lying(x, y, 3.9, 1.1, 1.4, 28) for x in (-3.4, 3.4) for y in (-5.4, 5.4)])
add("carriage__light", box(0, 0, 9.3, 4.4, 4.4, .4, .12))
add("plate__metal", cut(box(0, 0, 0, 40, 14, 2.0, .45), box(0, 0, 1.6, 37, 11, 2, .12), *[cyl(x, 0, -1, .9, 5, 24) for x in (-18.9, 18.9)]))
add("press__metal", box(0, 0, 0, 38, 12, 5, .8), cyl(-11, 0, 4.6, 2.2, 22, 40), cyl(11, 0, 4.6, 2.2, 22, 40), box(0, 0, 4.4, 9, 8, 6, .8))
add("rail__metal", box(0, 0, 0, 2.2, 62, 1.6, .3), box(0, 0, 1.4, 1.0, 62, 1.2, .15))
# ---- KEY-07: the message press
add("bench__metal", cut(box(0, 0, 0, 176, 62, 6, 1.2), box(0, 4, 4.6, 74, 46, 4, .4)), *[cyl(x, y, 5.8, 1.5, .7, 28) for x in (-84, 84) for y in (-27, 27)], *[box(s * 40.5, 4, 5.5, 3, 48, 3.6, .5) for s in (-1, 1)])
add("roller__rubber", *[f"cyl(2.6,{w},segs=48)|rot(0,90,0)|move({n(x)},0,0)" for x, w in ((-24, 14), (0, 14), (24, 14))])
add("roller__metal", "cyl(1.1,82,segs=32)|rot(0,90,0)", *[f"cyl(3.4,2.2,segs=48)|rot(0,90,0)|move({x},0,0)" for x in (-39.5, 39.5)])
add("holder__metal", cut(box(0, 0, 0, 38, 15, 3.4, .5), box(0, 0, 1.4, 34.6, 11.4, 4, .15), box(-18, 0, 1.4, 8, 11.4, 4, .1)))
add("nameplate__metal", box(0, 0, 0, 34, 10.8, 1.6, .35))
add("strip__metal", box(0, 0, 0, 34, 5.2, 1.2, .25))
add("gate__metal", *[box(x, 0, 0, 2.4, 9, 7, .4) for x in (-16, 16)], box(0, 0, 6.2, 34.4, 5, 1.8, .4))
add("digit__metal", "cyl(5.2,4.4,segs=60)|rot(0,90,0)", *[f"({box(0, 0, 4.9, 3.4, .5, .5, .1)})|rot({36 * i},0,0)" for i in range(10)])
add("digits_box__metal", cut(box(0, 0, 0, 38, 13, 8.6, .8), box(0, 0, 1, 33, 10.9, 9, .2)))
add("knob__metal", lathe([(0, 0), (7.6, 0), (7.6, 1.4), (6.6, 1.8), (6.4, 5.2), (5.8, 5.8), (0, 5.8)], segs=96), *[f"({box(0, 6.3, 1.9, .7, .7, 3.4, .1)})|rot(0,0,{12 * i})" for i in range(30)])
add("knob__light", box(0, 4.2, 5.75, .9, 3.0, .3, .08))
add("knob_ring__metal", lathe([(8.4, 0), (11.4, 0), (11.4, 2.2), (10.9, 2.6), (8.4, 2.6)], segs=128))
add("knob_ring__ink", *[f"({box(0, 9.9, 2.55, .32, 1.5, .14, .02)})|rot(0,0,{n(-120 + 40 * i)})" for i in range(7)])

if __name__ == "__main__":
    src, glb = HOME / "Scripts" / f"KEY-03_film_{V}.sculta", HOME / "Exports" / f"KEY-03_film_{V}.glb"
    if glb.exists():
        sys.exit(f"{glb.name} exists: use a new version")
    s = f'units("mm")\n# LCG09 KEY-03 {V}: parts of the film (switch, map, function keys, number pad, message press). Written by make_film_parts.py\n'
    for name, items in P.items():
        s += f'{name} = [{", ".join(items)}] | mat("{name.split("__")[1].upper()}") | group("LCG09/{name.split("__")[0]}")\n'
    src.write_text(s, encoding="utf-8")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "mm", "--smooth", "32", "-o", str(glb), str(src)], capture_output=True, text=True)
    log = r.stdout + r.stderr
    glb.with_suffix(".log").write_text(log, encoding="utf-8")
    rows = [x for x in log.splitlines() if x.startswith("- ")]
    print(log.splitlines()[0][:300] if log else "", "| parts", len(P), "listed", len(rows), "| not watertight:", [x[:90] for x in rows if "WT=ok" not in x])
    if r.returncode:
        print(log[-1800:])
    sys.exit(r.returncode)
