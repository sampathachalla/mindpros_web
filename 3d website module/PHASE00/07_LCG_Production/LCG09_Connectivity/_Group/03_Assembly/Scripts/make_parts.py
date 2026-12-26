"""LCG09: writes the Sculta source of all scene parts and builds it (.sculta -> .glb).  python make_parts.py [v001]
Units: 1 = one key pitch (19.05 mm). x right, y away from the typist, z up. Every part stands on z = 0 at its own origin,
hinged parts have their hinge at the origin. One part per material: the name before "__" is the object, after it the surface."""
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


def box(x, y, z, w, d, h, b=.006):
    b = min(b, w / 3, d / 3, h / 3)
    return f"box({n(w)},{n(d)},{n(h)})|bevel(all,{n(b)})|move({n(x)},{n(y)},{n(z + h / 2)})"


def cyl(x, y, z, r, h, segs=40):
    return f"cyl({n(r)},{n(h)},segs={segs})|move({n(x)},{n(y)},{n(z + h / 2)})"


def lying(x, y, z, r, h, segs=48):
    """Disc facing the typist: axis along y, front face at y."""
    return f"cyl({n(r)},{n(h)},segs={segs})|rot(90,0,0)|move({n(x)},{n(y + h / 2)},{n(z)})"


def ball(x, y, z, r, segs=28):
    return f"sphere({n(r)},segs={segs})|move({n(x)},{n(y)},{n(z)})"


def lathe(points, x=0, y=0, z=0, segs=48):
    return f"revolve([{','.join(f'({n(r)},{n(h)})' for r, h in points)}],segs={segs})|move({n(x)},{n(y)},{n(z)})"


def front(loop, y0, depth, holes=()):
    """Flat outline drawn as seen by the typist (x right, second value up), front face at y0."""
    p = lambda q: "[" + ",".join(f"({n(a)},{n(b)})" for a, b in q) + "]"
    h = f",holes=[{','.join(p(q) for q in holes)}]" if holes else ""
    return f"extrude2d({p(loop)},{n(-y0 - depth)},{n(-y0)}{h})|rot(90,0,0)"


def shell(x, y, z, w, d, h, t):
    """Open box."""
    return f"({box(x, y, z, w, d, h, .012)})|cut(box({n(w - 2 * t)},{n(d - 2 * t)},{n(h)})|move({n(x)},{n(y)},{n(z + h / 2 + t)}))"


def ring(r, t):
    return f"torus({n(r)},{n(t)},segs=96,rings=10)"


def arc(cx, cy, r, a0, a1, k=16):
    return [(cx + r * cos((a0 + (a1 - a0) * i / k) * pi / 180), cy + r * sin((a0 + (a1 - a0) * i / k) * pi / 180)) for i in range(k + 1)]


def add(name, *items):
    P.setdefault(name, []).extend(items)


def gear(R, teeth, t):
    out = []
    for i in range(teeth):
        a = 2 * pi * i / teeth
        for da, r in ((-.34, R * .8), (-.2, R), (.2, R), (.34, R * .8)):
            out.append((r * cos(a + da * 2 * pi / teeth * 1.4), r * sin(a + da * 2 * pi / teeth * 1.4)))
    return front(out, 0, t, [arc(0, 0, R * .34, 0, 342, 19)])


# people (scenes 01, 03, 04, 05): the guide's turned figure
add("person__figure", lathe([(0, 0), (.095, 0), (.105, .015), (.09, .05), (.075, .16), (.085, .27), (.125, .37), (.122, .4), (.09, .425), (.035, .44), (.03, .475), (0, .48)]), ball(0, 0, .525, .068))
# phone: a handset in the picture plane, its middle at the origin
add("phone__stone", front(arc(0, -.24, .54, 38, 142, 28) + arc(0, -.24, .42, 142, 38, 28), -.055, .11), *[f"box(.22,.17,.2)|bevel(all,.03)|rot(0,{s * 40},0)|move({n(s * .36)},0,.07)" for s in (-1, 1)])
add("phone__light", *[f"cyl(.062,.02,segs=32)|move(0,0,-.102)|rot(0,{s * 40},0)|move({n(s * .36)},0,.07)" for s in (-1, 1)])
# mail: envelope standing in the picture plane, flap hinged at its top edge, letter
add("envelope__paper", box(0, 0, 0, .74, .02, .48))
add("envelope__ink", front([(-.36, .015), (-.345, .015), (0, .235), (.345, .015), (.36, .015), (0, .255)], -.0135, .004))
add("flap__paper", front([(-.365, 0), (.365, 0), (.03, -.27), (0, -.285), (-.03, -.27)], -.018, .012))
add("letter__paper", box(0, 0, 0, .64, .008, .44))
add("letter__ink", *[box(-.06 if i % 3 else 0, -.005, .07 + i * .07, .38 if i % 3 else .5, .004, .02, .001) for i in range(5)])
# government: an invented civic building in three liftable parts
add("gov_steps__stone", *[box(0, 0, i * .04, .86 - i * .06, .56 - i * .06, .042) for i in range(3)])
add("gov_columns__stone", box(0, .03, .12, .56, .28, .3), *[c for x in (-.3, -.18, -.06, .06, .18, .3) for c in (cyl(x, -.17, .12, .024, .3, 20), box(x, -.17, .12, .07, .07, .018), box(x, -.17, .402, .07, .07, .018))])
add("gov_columns__light", box(0, -.112, .13, .09, .01, .2, .002), *[box(x, -.112, .17, .05, .01, .16, .002) for x in (-.24, -.12, .12, .24)])
add("gov_roof__stone", box(0, 0, 0, .76, .46, .045), front([(-.38, .04), (.38, .04), (0, .17)], -.23, .46), cyl(0, 0, .1, .13, .1), lathe([(0, .3), (.03, .298), (.07, .275), (.1, .24), (.115, .19), (0, .19)]), cyl(0, 0, .29, .012, .07, 12))
add("ring__line", ring(1, .018))
add("wave__line", ring(1, .012))
# documents
add("sheet__paper", box(0, 0, 0, .5, .012, .66))
add("sheet__ink", box(-.1, -.007, .54, .2, .004, .03, .001), *[box(-.05 if i % 3 == 2 else 0, -.007, .08 + i * .055, .28 if i % 3 == 2 else .38, .004, .014, .001) for i in range(7)])
# up: a landscape with a path and a flag (hills are made in Blender)
add("tree__leaf", lathe([(0, .3), (.045, .16), (.03, .16), (.075, .05), (0, .05)], segs=16), cyl(0, 0, 0, .014, .06, 10))
add("flag__metal", cyl(0, 0, 0, .012, .62, 16), ball(0, 0, .63, .022, 16), cyl(0, 0, 0, .06, .02, 28))
add("flag__signal", front([(.012, .36), (.34, .4), (.27, .48), (.34, .57), (.012, .6)], -.006, .012))
# left: toolbox key, tools, gears
add("tray__metal", shell(0, 0, 0, 1.0, .8, .2, .05))
add("tray__signal", *[box(0, s * .395, .19, 1.0, .02, .02, .004) for s in (-1, 1)], *[box(s * .495, 0, .19, .02, .8, .02, .004) for s in (-1, 1)])
add("wrench__metal", front([(-.028, .1), (.028, .1), (.028, .42), (.09, .47), (.1, .57), (.045, .62), (.045, .53), (0, .5), (-.045, .53), (-.045, .62), (-.1, .57), (-.09, .47), (-.028, .42)], 0, .035), lying(0, 0, .08, .065, .035))
add("driver__metal", cyl(0, 0, .26, .014, .3, 14), box(0, 0, .55, .035, .01, .05, .002))
add("driver__signal", lathe([(0, 0), (.04, .01), (.045, .06), (.036, .14), (.044, .22), (.03, .27), (0, .275)], segs=10))
add("gear_a__metal", gear(.2, 12, .06))
add("gear_b__signal", gear(.13, 9, .06))
add("laptop__metal", box(0, 0, 0, .4, .27, .018), f"({box(0, 0, 0, .4, .014, .26)})|rot(-14,0,0)|move(0,.13,.014)")
add("laptop__screen", f"({box(0, -.008, .02, .36, .004, .215, .001)})|rot(-14,0,0)|move(0,.13,.014)")
# right: calendar, clock, marker, office, home
add("calendar__paper", box(0, 0, 0, .7, .05, .56, .012))
add("calendar__signal", box(0, 0, .56, .7, .052, .14, .012), box(.0875, -.03, .2, .1, .012, .09, .004))
add("calendar__metal", *[cyl(x, -.01, .64, .02, .13, 16) for x in (-.2, .2)])
add("calendar__ink", *[box(-.2625 + .0875 * (i % 7), -.0265, .07 + .13 * (i // 7) - (.0 if i % 7 else 0), .055, .004, .06, .002) for i in range(28) if i not in (11,)])
add("clock__metal", f"({lying(0, 0, 0, .28, .06, 72)})|cut({lying(0, -.01, 0, .25, .03, 72)})")
add("clock__paper", lying(0, .012, 0, .252, .01, 72))
add("clock__ink", *[f"({box(0, .008, .19, .018 if i % 3 else .03, .008, .045, .002)})|rot(0,{30 * i},0)" for i in range(12)])
add("hand_long__ink", box(0, 0, -.03, .018, .008, .22, .002))
add("hand_short__signal", box(0, -.004, -.03, .026, .008, .16, .002), lying(0, -.008, 0, .022, .012, 20))
add("marker__signal", lathe([(0, 0), (.03, .06), (.1, .2), (.125, .29), (.11, .37), (.06, .42), (0, .435)]))
add("marker__paper", lying(0, -.135, .29, .05, .03, 28))
add("office__stone", box(0, 0, 0, .3, .26, .7, .01), box(0, 0, .7, .22, .18, .04), cyl(.06, .03, .74, .006, .14, 8))
add("office__light", *[box(-.09 + .06 * (i % 4), -.131, .08 + .1 * (i // 4), .035, .006, .06, .001) for i in range(24) if i % 5 != 3])
add("home__stone", box(0, 0, 0, .36, .3, .22, .008), box(.1, .06, .3, .05, .05, .14))
add("home__signal", front([(-.22, .21), (.22, .21), (0, .4)], -.18, .36))
add("home__light", box(-.08, -.151, .07, .08, .006, .09, .001), box(.08, -.151, .0, .07, .006, .16, .001))
# down: a clear case around a server, with lock and documents
E = .5
add("case__glass", box(-E, 0, .02, .02, 1.0, .9, .004), box(0, E, .02, 1.0, .02, .9, .004))
add("case_front__glass", box(0, 0, 0, 1.0, .02, .9, .004))
add("case_side__glass", box(0, 0, 0, .02, 1.0, .9, .004))
add("case_lid__glass", box(0, 0, 0, 1.04, 1.04, .02, .004))
add("case__signal", *[box(0, s * E, 0, 1.04, .03, .03) for s in (-1, 1)], *[box(s * E, 0, 0, .03, 1.04, .03) for s in (-1, 1)], *[box(s * E, r * E, 0, .026, .026, .92) for s in (-1, 1) for r in (-1, 1)])
add("server__dark", box(0, 0, 0, .46, .42, .66, .012))
add("server__metal", *[box(0, -.212, .05 + .115 * i, .41, .02, .09, .006) for i in range(5)])
add("server__light", *[box(-.16 + .05 * j, -.2235, .085 + .115 * i, .022, .006, .018, .002) for i in range(5) for j in range(3 + i % 2)])
add("lock__signal", box(0, 0, 0, .26, .1, .2, .02))
add("shackle__metal", "arc_tube(center=(0,0,0),rx=.08,rz=.11,start=0,end=180,r=.022)", cyl(-.08, 0, -.1, .022, .1, 16), cyl(.08, 0, -.02, .022, .02, 16))
add("lock__dark", lying(0, -.056, .11, .026, .02, 20), box(0, -.053, .045, .018, .012, .06, .002))
# Enter opens: base, light plate, frame
add("enter_base__metal", box(0, 0, 0, 2.0, .86, .07, .02))
add("enter_plate__light", box(0, 0, 0, 1.94, .82, .05, .02))
add("enter_frame__signal", *[box(0, s * .4, 0, 2.06, .07, .06, .015) for s in (-1, 1)], *[box(s * .995, 0, 0, .07, .86, .06, .015) for s in (-1, 1)])
# signs beside the form
add("wavebar__signal", box(0, 0, -.2, .036, .036, .4, .01))
SP = [(0, 0), (.2, .14), (-.2, .13), (.17, -.17), (-.18, -.16)]
add("service__signal", ball(0, 0, 0, .075))
add("service__metal", *[ball(x, 0, z, .045, 20) for x, z in SP[1:]], *[f"tube([(0,0,0),({n(x / 2)},0,{n(z / 2)}),({n(x)},0,{n(z)})],r=.011)" for x, z in SP[1:]])
# one tower of the city (scaled per key in Blender) is made there; offices on the globe
add("globe_office__stone", box(0, 0, 0, .28, .28, 1, .01), box(.25, -.06, 0, .2, .2, .62, .01))
add("globe_office__light", *[box(-.09 + .06 * (i % 4), -.142, .06 + .115 * (i // 4), .034, .006, .06, .001) for i in range(32) if i % 7 != 3], *[box(.21 + .07 * (i % 2), -.162, .06 + .115 * (i // 2), .034, .006, .06, .001) for i in range(10)])
add("globe_office__signal", f"({ring(.45, .022)})")

if __name__ == "__main__":
    src, glb = HOME / "Scripts" / f"KEY-02_parts_{V}.sculta", HOME / "Exports" / f"KEY-02_parts_{V}.glb"
    if glb.exists():
        sys.exit(f"{glb.name} exists: use a new version")
    s = f'units("m")\n# LCG09 KEY-02 {V}: scene parts, 1 = one key pitch. Written by make_parts.py\n'
    for name, items in P.items():
        s += f'{name} = [{", ".join(items)}] | mat("{name.split("__")[1].upper()}") | group("LCG09/{name.split("__")[0]}")\n'
    src.write_text(s, encoding="utf-8")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "m", "--smooth", "32", "-o", str(glb), str(src)], capture_output=True, text=True)
    log = r.stdout + r.stderr
    glb.with_suffix(".log").write_text(log, encoding="utf-8")
    rows = [x for x in log.splitlines() if x.startswith("- ")]
    print(log.splitlines()[0][:300] if log else "", "| parts", len(P), "listed", len(rows), "| not watertight:", [x[:70] for x in rows if "WT=ok" not in x])
    if r.returncode:
        print(log[-1500:])
    sys.exit(r.returncode)
