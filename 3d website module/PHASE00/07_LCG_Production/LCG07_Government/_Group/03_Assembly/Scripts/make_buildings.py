"""LCG07: Sculta source and build for the realistic buildings, WLD-04_buildings.  python make_buildings.py [v001]
The civic hall by itself (from make_parts.py, without the old city blocks) and the parts every building shares: entrance, stair house,
cooling tower, roof light. One floor is .46 m. Each shared part at the origin, standing on z = 0; an entrance faces -y."""
import subprocess
import sys

import make_parts as M
from make_parts import HOME, SCULTA, box, cyl, frame, part

V = sys.argv[1] if len(sys.argv) > 1 else "v001"
G = "LCG07/details"


def source():
    M.Y.city = lambda: []                                                   # no lots: only the hall is left
    s = M.city()
    # entrance: two steps, slim posts, glass-edged canopy, door frames; the strip of light under the canopy is its own part
    s += part("d_entrance_steel", [box(0, -.17, .5, 1.02, .4, .035, .008), box(0, -.365, .485, 1.02, .02, .065, .005)] + [cyl(a * .44, -.32, .03, .014, .47, 14) for a in (-1, 1)]
              + [frame(0, 0, .485, .9, .06, .02, .02)] + [box(a * .15, -.03, .04, .016, .03, .45, .003) for a in (-3, -2, -1, 0, 1, 2, 3)] + [box(a * .03, -.05, .2, .008, .015, .14, 0) for a in (-1, 1)], "STEEL", G)
    s += part("d_entrance_stone", [box(0, -.2, 0, 1.2, .5, .02, .004), box(0, -.15, .02, 1.06, .36, .02, .004)], "STONE", G)
    s += part("d_entrance_light", [box(a * .3, -.2, .492, .2, .03, .006, 0) for a in (-1, 0, 1)], "LAMP", G)
    # stair and lift house on the roof: walls, coping, door, louvre
    s += part("d_house_stone", [box(0, 0, 0, 1, .72, .46, .01), box(0, 0, .46, 1.06, .78, .035, .008)], "STONE", G)
    s += part("d_house_graphite", [box(-.25, -.365, .01, .17, .02, .34, .004)] + [box(.2, -.365, .12 + i * .04, .36, .02, .022, 0) for i in range(6)], "GRAPHITE", G)
    # cooling tower: louvred case, fan ring with blades, pipes
    s += part("d_cooler_steel", [box(0, 0, .08, .62, .62, .42, .015), f"(cyl(.26,.12,segs=40)|cut(cyl(.235,.3,segs=40)))|move(0,0,.56)", cyl(.4, .18, 0, .035, .4, 16), cyl(.4, -.18, 0, .035, .3, 16)]
              + [box(a * .26, b * .26, 0, .05, .05, .09, 0) for a in (-1, 1) for b in (-1, 1)], "STEEL", G)
    s += part("d_cooler_graphite", [f"box(.44,.07,.012)|rot(0,0,{k * 45})|move(0,0,.56)" for k in range(4)] + [cyl(0, 0, .52, .05, .07, 18)]
              + [box(0, b * .315, .13 + i * .055, .52, .012, .03, 0) for b in (-1, 1) for i in range(6)], "GRAPHITE", G)
    # glazed roof light for the low buildings
    s += part("d_skylight_steel", [frame(0, 0, 0, 1.1, .5, .035, .08)] + [box(-.55 + i * .22, 0, .07, .014, .46, .02, 0) for i in range(1, 5)], "STEEL", G)
    s += part("d_skylight_glass", [box(0, 0, .05, 1.04, .44, .025, .004)], "GLASS", G)
    return s


if __name__ == "__main__":
    src, out = HOME / f"Scripts/WLD-04_buildings_{V}.sculta", HOME / f"Exports/WLD-04_buildings_{V}.glb"
    src.write_text(source(), encoding="ascii")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "m", "--smooth", "32", "-o", out, src], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    log = r.stdout + r.stderr
    out.with_suffix(".log").write_text(log, encoding="utf-8")
    parts = [x for x in log.splitlines() if x.startswith("- ")]
    wrong = [x[:160] for x in parts if "WT=ok" not in x]
    print("WLD-04 exit", r.returncode, "parts", [x[2:26] for x in parts], "not watertight", wrong)
    if r.returncode:
        print(log[:1800])
    sys.exit(bool(r.returncode or wrong))
