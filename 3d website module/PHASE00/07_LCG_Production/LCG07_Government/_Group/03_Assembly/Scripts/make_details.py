"""LCG07: Sculta source and build of the small city parts, WLD-03_details.  python make_details.py [v001]
One floor of the city is .62 m, so these stand at about 1 : 5.6. Each part at the origin, standing on z = 0; cars face +y.
Names: d_<item>_<surface>, read by build_detail.py and world/Details.jsx."""
import subprocess
import sys

from make_parts import HOME, SCULTA, box, cyl, frame, part

V = sys.argv[1] if len(sys.argv) > 1 else "v001"
G = "LCG07/details"


def rcyl(x, y, z, r, h, axis, segs=28):
    return f"cyl({r},{h},segs={segs},axis={axis})|move({x},{y},{z})"


def source():
    s = "units(\"m\")\n# LCG07 WLD-03 rooftop and street parts. Written by make_details.py; do not edit by hand.\n"
    # rooftop air handler: feet, louvred case, two fan housings with blades, duct
    s += part("d_unit_steel", [box(0, 0, .06, 1.1, .62, .4, .02), box(.72, 0, .1, .34, .3, .22, .02)]
              + [box(a * .42, b * .22, 0, .08, .08, .07, .01) for a in (-1, 1) for b in (-1, 1)]
              + [f"(cyl(.23,.07,segs=36)|cut(cyl(.2,.2,segs=36)))|move({a * .27},0,.49)" for a in (-1, 1)], "STEEL", G)
    s += part("d_unit_graphite", [box(-.42 + i * .12, -.315, .12, .07, .02, .28, 0) for i in range(8)]
              + [f"box(.38,.05,.015)|rot(0,0,{k * 60})|move({a * .27},0,.475)" for a in (-1, 1) for k in range(3)] + [cyl(a * .27, 0, .46, .045, .05, 16) for a in (-1, 1)], "GRAPHITE", G)
    # vent stack, water tank, mast with cross arms, dish
    s += part("d_vent_steel", [cyl(0, 0, 0, .09, .34, 24), cyl(0, 0, .36, .15, .05, 24), cyl(.3, .08, 0, .06, .24, 20), cyl(.3, .08, .25, .1, .04, 20), box(.14, .04, 0, .62, .36, .04, .01)], "STEEL", G)
    s += part("d_tank_steel", [cyl(0, 0, .2, .36, .56, 40), "cone(.38,.06,.16,segs=40)|move(0,0,.84)"] + [cyl(0, 0, .3 + i * .17, .372, .02, 40) for i in range(3)], "STEEL", G)
    s += part("d_tank_graphite", [box(a * .22, b * .22, 0, .05, .05, .22, 0) for a in (-1, 1) for b in (-1, 1)], "GRAPHITE", G)
    s += part("d_mast_steel", [cyl(0, 0, 0, .1, .06, 20), cyl(0, 0, 0, .035, 1.1, 14), cyl(0, 0, 1.1, .018, .9, 10), box(0, 0, .8, .5, .025, .025, 0), box(0, 0, 1.05, .34, .025, .025, 0)]
              + [box(a * .22, 0, .66, .06, .04, .3, .01) for a in (-1, 1)], "STEEL", G)
    # street lamp: base, tapered pole, arm, head; the lit glass is its own part
    s += part("d_lamp_graphite", [cyl(0, 0, 0, .05, .08, 18), "cone(.028,.016,1.2,segs=14)|move(0,0,.62)", box(.13, 0, 1.2, .3, .022, .022, 0), box(.25, 0, 1.175, .16, .06, .025, .005)], "GRAPHITE", G)
    s += part("d_lamp_light", [box(.25, 0, 1.168, .13, .045, .008, 0)], "LAMP", G)
    # car: sill, body, glasshouse, roof, wheels with rims, lights
    s += part("d_car_paint", ["extrude2d([(-.4,.07),(.4,.07),(.41,.13),(.385,.165),(.2,.185),(-.34,.19),(-.405,.165),(-.41,.1)],-.165,.165)|rot(90,0,90)|bevel(all,.012)",
                              "extrude2d([(-.2,.262),(.03,.262),(.045,.272),(-.19,.275)],-.118,.118)|rot(90,0,90)"], "PAINT", G)
    s += part("d_car_glass", ["extrude2d([(-.32,.185),(.18,.185),(.045,.265),(-.2,.268)],-.135,.135)|rot(90,0,90)"], "GLASS", G)
    s += part("d_car_dark", [rcyl(a * .15, b * .25, .065, .065, .05, "x") for a in (-1, 1) for b in (-1, 1)] + [box(0, 0, .045, .3, .74, .03, 0)], "RUBBER", G)
    s += part("d_car_front", [box(a * .115, .4, .125, .07, .02, .022, 0) for a in (-1, 1)], "LAMP", G)
    s += part("d_car_rear", [box(a * .115, -.408, .135, .08, .016, .018, 0) for a in (-1, 1)], "TAIL", G)
    # planter bench for the avenue
    s += part("d_planter_stone", [box(0, 0, 0, .5, .5, .1, .02), frame(0, 0, .1, .5, .5, .05, .03)], "STONE", G)
    return s


if __name__ == "__main__":
    src, out = HOME / f"Scripts/WLD-03_details_{V}.sculta", HOME / f"Exports/WLD-03_details_{V}.glb"
    src.write_text(source(), encoding="ascii")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "m", "--smooth", "32", "-o", out, src], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    log = r.stdout + r.stderr
    out.with_suffix(".log").write_text(log, encoding="utf-8")
    parts = [x for x in log.splitlines() if x.startswith("- ")]
    wrong = [x[:160] for x in parts if "WT=ok" not in x]
    print("WLD-03 exit", r.returncode, "parts", len(parts), "not watertight", wrong)
    if r.returncode:
        print(log[:1800])
    sys.exit(bool(r.returncode or wrong))
