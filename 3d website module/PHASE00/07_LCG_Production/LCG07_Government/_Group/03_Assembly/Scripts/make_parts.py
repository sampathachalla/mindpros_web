"""LCG07: writes the Sculta sources from story.py and builds them (.sculta -> .glb).  python make_parts.py [v001]
WLD-01_city   the district as a machined miniature: graphite towers, heatsink blocks, chip-lid roofs, silver civic hall
WLD-02_kit    single parts, placed by world.py: column, beams, credential objects, person, Texas block, rings, table, sheet
Metres. x right, y into the picture, z up. One part name per material."""
import subprocess
import sys
from pathlib import Path

import story as Y

HOME = Path(__file__).resolve().parents[1] / "Sculta"
SCULTA = r"F:\3d-stack\sculta\target\release\sculta.exe"
V = sys.argv[1] if len(sys.argv) > 1 else "v001"


def n(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) > .0005 else "0"


def box(x, y, z, w, d, h, b=.05):
    """Standing on z, centred on x, y, edges rounded by b."""
    bev = f"|bevel(all,{n(b)})" if b else ""
    return f"box({n(w)},{n(d)},{n(h)}){bev}|move({n(x)},{n(y)},{n(z + h / 2)})"


def cyl(x, y, z, r, h, segs=40):
    return f"cyl({n(r)},{n(h)},segs={segs})|move({n(x)},{n(y)},{n(z + h / 2)})"


def frame(x, y, z, w, d, t=.07, h=.05):
    return f"(box({n(w)},{n(d)},{n(h)})|cut(box({n(w - 2 * t)},{n(d - 2 * t)},1))|move({n(x)},{n(y)},{n(z + h / 2)}))"


def part(name, items, mat, group):
    return "%s = [%s] | mat(\"%s\") | group(\"%s\")\n" % (name, ",\n  ".join(items), mat, group)


TOWERS = []                    # glass bodies (x, y, z, w, d, h), read by build_world.py for the windows


def city():
    TOWERS.clear()
    P = {k: [] for k in ("glass", "body", "fins", "lid", "slab", "rim", "silver", "dark", "column")}

    def tower(x, y, z, w, d, h, rim):
        P["glass"].append(box(x, y, z, w, d, h, .06))
        TOWERS.append((x, y, z, w, d, h))
        P["body"].append(box(x, y, z + h, w + .12, d + .12, .16, .04))             # roof plate
        if h > 3:                                                                  # corner posts, so the glass sits in a frame
            for sx in (-1, 1):
                for sy in (-1, 1):
                    P["body"].append(box(x + sx * w / 2, y + sy * d / 2, z, .2, .2, h, .04))
        if rim:
            P["rim"].append(frame(x, y, z + h + .16, w - .25, d - .25))

    for x, y, w, d, h, k, s in Y.city():
        P["slab"].append(box(x, y, 0, w + .7, d + .7, .3, .06))
        if k < .35:                                                                # stepped tower
            tower(x, y, .3, w, d, h, s < .35)
            tower(x, y, .46 + h, w * .66, d * .66, h * .4 + .4, s > .6)
        elif k < .6:                                                               # twin
            tower(x - w * .24, y, .3, w * .48, d, h * 1.15, s < .4)
            tower(x + w * .27, y, .3, w * .42, d * .8, h * .7, s > .7)
        elif k < .82:                                                              # heatsink: fins on a core
            P["body"].append(box(x, y, .3, w * .9, d * .5, h * .72, .05))
            m = max(5, int(w / .5))
            P["fins"] += [box(x - w / 2 + w * (i + .5) / m, y, .3, .13, d, h * .8, .03) for i in range(m)]
        else:                                                                      # chip package: carrier, silver lid, small parts
            hh = min(h * .5, 1.6)
            P["body"].append(box(x, y, .3, w * .94, d * .94, hh * .55, .05))
            P["lid"].append(box(x, y, .3 + hh * .55, w * .62, d * .62, hh * .45, .07))
            P["rim"].append(frame(x, y, .3 + hh * .55, w * .8, d * .8, .05, .04))
            P["lid"] += [box(x + a * w * .4, y + b * d * .22, .3 + hh * .55, .22, .5, .22, .03) for a in (-1, 1) for b in (-1, 0, 1)]
    # central civic hall: an invented building, the avenue runs straight through it
    C = 17
    for i, (w, h, d) in enumerate(((34, .5, 22), (31, .5, 19.5), (28.5, .5, 17.5))):
        P["silver"] += [box(a * (w / 4 + 1.1), C, i * .5, w / 2 - 2.2, d, h, .06) for a in (-1, 1)]
    for a in (-1, 1):
        for i in range(6):
            for yy in (C - 7.4, C + 7.4):
                x = a * (3 + i * 2.05)
                P["column"].append(f"_col|move({n(x)},{n(yy)},1.5)")
                P["silver"] += [box(x, yy, 1.5, 1.24, 1.24, .22, .04), box(x, yy, 7.64, 1.3, 1.3, .26, .04)]
        P["glass"].append(box(a * 8.6, C, 1.5, 9.2, 11.6, 6.4, .06))
        P["dark"] += [box(a * 8.6 + (i - 3) * 1.45, C - 5.86, 1.5, .1, .14, 6.4, .02) for i in range(7)]
    P["silver"] += [box(0, C, 7.9, 29, 18, .7, .08), box(0, C, 8.95, 27.4, 16.4, .18, .05), box(0, C, 12.1, 17, 11.4, .5, .08), box(0, C, 12.6, 9, 6, 1.3, .08),
                    box(0, C, 13.9, 9.6, 6.6, .25, .06), f"cone(.16,.05,7,segs=24)|move(0,{C},17.6)"]
    P["dark"].append(box(0, C, 8.6, 28, 17, .35, .06))
    P["glass"].append(box(0, C, 9.13, 12.8, 6.8, 2.97, .05))
    P["rim"] += [frame(0, C, 8.6, 28.3, 17.3, .12, .06), frame(0, C, 12.6, 16.6, 11, .09, .05)]
    for i in range(9):
        P["silver"] += [cyl(-7.2 + i * 1.8, yy, 9.13, .24, 2.97, 32) for yy in (C - 4.6, C + 4.6)]
    src = "units(\"m\")\n# LCG07 WLD-01 the district. Written by make_parts.py from story.py; do not edit by hand.\n"
    src += "_col = cyl(0.46,6.4,segs=48) | cut(cyl(0.075,6.0,segs=10), at=[(0.485*cos(i*22.5),0.485*sin(i*22.5),0) for i in range(16)]) | move(0,0,3.2)\n"
    mats = dict(glass="GLASS", body="GRAPHITE", fins="GRAPHITE", lid="SILVER", slab="SLAB", rim="RIM", silver="SILVER", dark="GRAPHITE", column="SILVER")
    for k, items in P.items():
        for i in range(0, len(items), 150):
            src += part(f"city_{k}_{i // 150}", items[i:i + 150], mats[k], "LCG07/city")
    return src


def kit():
    g = "LCG07/kit"
    s = "units(\"m\")\n# LCG07 WLD-02 single parts, each at the origin. Written by make_parts.py; do not edit by hand.\n"
    s += "k_column = cyl(0.56,8.0,segs=64) | cut(cyl(0.085,7.4,segs=12), at=[(0.59*cos(i*18),0.59*sin(i*18),0) for i in range(20)]) | move(0,0,4) | mat(\"SILVER\") | group(\"%s\")\n" % g
    s += part("k_base", [box(0, 0, 0, 1.9, 1.9, .34, .05), cyl(0, 0, .34, .78, .16, 64)], "GRAPHITE", g)
    s += part("k_capital", [cyl(0, 0, 0, .7, .2, 64), box(0, 0, .2, 1.8, 1.8, .3, .05)], "GRAPHITE", g)
    s += part("k_beam", [box(0, 0, 0, 1.5, 4.66, .8, .06)], "GRAPHITE", g)
    s += part("k_beam_line", [box(a * .765, 0, .36, .03, 4.5, .06, 0) for a in (-1, 1)], "RIM", g)
    s += part("k_cross", [box(0, 0, 0, 13.4, .9, .5, .06)], "GRAPHITE", g)
    s += part("k_pilaster", [box(0, 0, 0, 1.6, 1.6, 12.4, .08)] + [box(a * .82, b * .4, .8, .06, .12, 11, .02) for a in (-1, 1) for b in (-1, 0, 1)], "GRAPHITE", g)
    s += part("k_platform", [box(0, 0, 0, 4, 3.6, .3, .06), box(0, 0, .34, 3, 2.6, .86, .08)], "GRAPHITE", g)
    s += part("k_platform_line", [frame(0, 0, .3, 3.3, 2.9, .06, .04), frame(0, 0, 1.2, 2.7, 2.3, .05, .03)], "RIM", g)
    # four credential objects, centred on their own middle: body, and inlay that lights up
    s += part("k_doc_body", ["box(2.1,.12,2.8)|bevel(all,.03)"], "SILVER_DARK", g)
    s += part("k_doc_inlay", [f"box({w},.04,.09)|move({n(-.75 + w / 2)},-.075,{n(.95 - i * .33)})" for i, w in enumerate((1.2, 1.5, 1.5, 1.05))]
              + ["tube([(-.7,-.09,-.78),(-.52,-.09,-.6),(-.4,-.09,-.86),(-.24,-.09,-.62),(-.1,-.09,-.84),(.08,-.09,-.68),(.24,-.09,-.8),(.55,-.09,-.72)],r=.03)"], "INLAY", g)
    s += part("k_hall_body", [f"box(2.9,1.7,.22)|bevel(all,.03)|move(0,0,-1.15)", "box(2.6,1.5,.2)|bevel(all,.03)|move(0,0,-.94)", "box(2,.7,1.35)|bevel(all,.03)|move(0,.2,-.17)",
                              "box(2.7,1.5,.2)|bevel(all,.03)|move(0,0,.6)", "extrude2d([(-1.4,0),(1.4,0),(0,.72)],-.7,.7)|rot(90,0,0)|move(0,0,.72)"]
              + [f"cyl(.14,1.35,segs=32)|move({n(-1 + i * .5)},-.5,-.17)" for i in range(5)], "SILVER_DARK", g)
    s += part("k_hall_inlay", ["box(2.4,.04,.05)|move(0,-.77,.6)", "box(1.7,.04,.06)|move(0,-.17,-.5)"], "INLAY", g)
    s += part("k_card_body", ["box(3.1,2,.14)|bevel(vertical,.16,segs=6)|bevel(all,.02)|rot(90,0,0)"], "SILVER_DARK", g)
    s += part("k_card_inlay", ["sphere(.27,segs=40)|scale(1,.3,1)|move(-.85,-.08,.28)", "cyl(.46,.09,segs=48,axis=y)|cut(box(2,1,1)|move(0,0,-.5))|move(-.85,-.09,-.5)"]
              + [f"box({w},.05,.1)|move({n(.1 + w / 2)},-.085,{n(.38 - i * .36)})" for i, w in enumerate((1.25, 1.25, .8))], "INLAY", g)
    s += "k_person = revolve([(0,0),(.46,0),(.48,.05),(.45,.1),(.3,.55),(.21,1.1),(.2,1.3),(.24,1.38),(.12,1.44),(.14,1.5),(.26,1.58),(.33,1.72),(.34,1.8),(.31,1.95),(.2,2.09),(0,2.14)],segs=48) | mat(\"SILVER_DARK\") | group(\"%s\")\n" % g
    s += part("k_block", ["box(1,1,1)|bevel(all,.07,segs=2)"], "GRAPHITE", g)
    s += part("k_plaza", [cyl(0, 0, i * .3, 11 - i * 1.6, .3, 128) for i in range(3)], "SLAB", g)
    s += part("k_plaza_line", [f"torus({n(11 - i * 1.6 - .05)},.035,segs=96,rings=8)|move(0,0,{n(.3 + i * .3)})" for i in range(2)], "RIM", g)
    s += part("k_plaza_gold", ["torus(7.75,.035,segs=96,rings=8)|move(0,0,.9)"], "GOLDLINE", g)
    s += part("k_table", ["revolve([(63,0),(74,0),(74,-1.2),(70,-2),(62,-14),(60,-14),(60,-.4),(63,-.4),(63,0)],segs=128)"], "GRAPHITE", g)
    s += part("k_table_line", ["revolve([(63.1,.02),(63.35,.02),(63.35,.1),(63.1,.1),(63.1,.02)],segs=128)"], "RIM", g)
    s += part("k_sheet", ["box(4.5,.08,6)|bevel(all,.02)"], "SHEET", g)
    s += part("k_sheet_line", ["(box(4.36,.03,5.86)|cut(box(4.3,1,5.8))|move(0,-.05,0))"], "RIM", g)
    s += part("k_sheet_mark", ["box(.55,.03,.06)|move(-1.6,-.05,2.4)"], "GOLDLINE", g)
    return s


if __name__ == "__main__":
    bad = 0
    for name, text in (("WLD-01_city", city()), ("WLD-02_kit", kit())):
        src, out = HOME / f"Scripts/{name}_{V}.sculta", HOME / f"Exports/{name}_{V}.glb"
        src.write_text(text, encoding="ascii")
        r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "m", "--smooth", "32", "-o", out, src], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        log = r.stdout + r.stderr
        out.with_suffix(".log").write_text(log, encoding="utf-8")
        parts = [x for x in log.splitlines() if x.startswith("- ")]
        wrong = [x[:150] for x in parts if "WT=ok" not in x]
        bad |= r.returncode or bool(wrong)
        print(name, "exit", r.returncode, "parts", len(parts), "not watertight", wrong, "MB", round(out.stat().st_size / 1e6, 1) if out.exists() else None)
        if r.returncode:
            print(log[:1500])
    sys.exit(bad)
