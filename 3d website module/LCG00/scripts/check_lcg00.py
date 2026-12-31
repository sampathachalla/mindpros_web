"""Measures the saved LCG00 scene. Reads only, renders nothing.
blender -b LCG00.blend --factory-startup -P check_lcg00.py -- DESK.json"""
import json
import re
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

desk = json.load(open(sys.argv[-1]))
S, D = bpy.context.scene, bpy.data
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print(("OK   " if ok else "BAD  ") + text)


marks = {m.name: m.frame for m in S.timeline_markers}
ORDER = [m.name for m in sorted(S.timeline_markers, key=lambda m: m.frame) if "_OPEN_" in m.name and not m.name.endswith("_END")]
ITEMS = [n.split("_", 2)[2] for n in ORDER]
LCG = {n.split("_", 2)[2]: n[:5] for n in ORDER}
dg = bpy.context.evaluated_depsgraph_get()
pts, parts = {}, {}
for h in [o for o in S.objects if o.name.startswith("PART_")]:
    item = next(i for i in ITEMS if h.name.startswith(f"PART_{i}_"))
    parts[h.name] = (item, [o for o in h.children_recursive if o.type in ("MESH", "CURVE")])
    for o in parts[h.name][1]:
        me = o.data if o.type == "MESH" and not o.name.startswith("HW-008T") else o.evaluated_get(dg).to_mesh()
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        a = a.reshape(-1, 3)
        keep = np.unique(np.concatenate([np.linspace(0, len(a) - 1, min(len(a), 1500)).astype(int)] + [[f(a @ np.array(d))] for f in (np.argmin, np.argmax) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.7, .7, 0), (.7, -.7, 0), (0, .7, .7), (0, .7, -.7), (.7, 0, .7), (.7, 0, -.7))]))
        pts[o.name] = a[keep]


def cloud(name):
    out = []
    for o in parts[name][1]:
        m = np.array(o.matrix_world)
        out.append(pts[o.name] @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(out)


def at(frame):
    S.frame_set(frame)
    bpy.context.view_layer.update()
    return {n: cloud(n) for n, (i, obs) in parts.items() if any(not o.hide_viewport for o in obs)}


def seen(clouds):
    b = np.concatenate([np.array([[*c.min(0)], [*c.max(0)]]) if False else c[:: max(1, len(c) // 200)] for c in clouds])
    v = [world_to_camera_view(S, S.camera, Vector(p)) for p in b]
    return min(p.x for p in v), max(p.x for p in v), min(p.y for p in v), max(p.y for p in v), min(p.z for p in v)


shapes = {}


def tree(o):
    """The real surface of an object where it is now; very dense objects as their own turned box."""
    if o.name not in shapes:
        if len(o.data.polygons) > 20000 or o.type != "MESH":
            v = [Vector(c) for c in o.bound_box]
            shapes[o.name] = v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5)]
        else:
            shapes[o.name] = [v.co.copy() for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]
    v, f = shapes[o.name]
    return BVHTree.FromPolygons([o.matrix_world @ c for c in v], f)


def really(n, other):
    """Do the surfaces of two parts cut each other?"""
    a = parts[n][1]
    b = parts[other][1] if other in parts else [D.objects[other]]
    b = [(tree(o), o) for o in b if not o.hide_viewport]
    return any(ta.overlap(tb) for ta in (tree(o) for o in a if not o.hide_viewport) for tb, _o in b)


def hit(a, b, gap=.0005):
    """How deep two boxes are in each other, 0 if they are apart."""
    d = np.minimum(a.max(0), b.max(0)) - np.maximum(a.min(0), b.min(0))
    return float(d.min()) if d.min() > gap else 0


# 1. at the end every object stands where it stands on the approved desk
at(S.frame_end)
off = []
for o in S.objects:
    if o.name in desk["world"] and o.type != "EMPTY" and o.name != "LGT_Router_Card":
        w = Matrix(desk["world"][o.name])
        e = max(abs(w[i][j] - o.matrix_world[i][j]) for i in range(4) for j in range(4))
        if e > 2e-4:
            off.append((o.name, round(e, 5)))
gone = [n for n in desk["world"] if n not in S.objects]
hidden = [o.name for o in S.objects if o.name in desk["world"] and o.type in ("MESH", "CURVE") and o.hide_render != (o.name in desk["hidden"]) and not re.search("concept|codex_controller", o.name)]
off = [x for x in off if not re.search("concept|codex_controller", x[0])]
say(not off, f"end: {len(off)} objects off their approved place {off[:6]}")
say(not gone, f"end: missing {gone[:8]}")
say(not hidden, f"end: wrongly hidden or shown {hidden[:8]}")
energy = [(o.name, round(o.data.energy, 3), round(desk["energy"][o.name], 3)) for o in S.objects if o.type == "LIGHT" and o.name in desk["energy"] and o.name != "LGT_Router_Card" and abs(o.data.energy - desk["energy"][o.name]) > .001]
say(not energy, f"end: light strengths that differ {energy}")

LEANS = {f"PART_PC_{n}" for n in ("case_side", "glass_front", "case_tray", "case_front", "glass_left", "case_screen", "glass_corner")}
STACKED = [{"case", "radiator", "fans_front"}, {"case_roof", "case_rear", "cables", "hoses"}]
tilt = np.array(Matrix.Rotation(np.radians(12), 3, "X"))
arms = {o.name: np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in S.objects if o.name.startswith("AST_011_arm") and o.type == "MESH"}

for k, item in enumerate([*ITEMS, "ALL"]):
    f = marks[f"{LCG[item]}_OPEN_{item}"] if item != "ALL" else marks["ALL_BUILT"]
    c = at(f)
    done = ITEMS[:k]
    x0, x1, y0, y1, z0 = seen(list(c.values()))
    say(x0 > 0 and x1 < 1 and y0 > 0 and y1 < 1, f"frame {f}: all parts in the picture, x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}")
    low = [(n, round(float(a.min(0)[2]), 4)) for n, a in c.items() if a.min(0)[2] < .7492]
    say(not low, f"frame {f}: in the desk {low[:8]}")
    out = [(n, a.min(0)[:2].round(3).tolist(), a.max(0)[:2].round(3).tolist()) for n, a in c.items()
           if parts[n][0] not in done and (a.min(0)[0] < -1.2 or a.max(0)[0] > 1.2 or a.min(0)[1] < -.475 or a.max(0)[1] > (.526 if n in LEANS else .475))]
    say(not out, f"frame {f}: over the edge or in the wall {out[:6]}")
    clash = []
    n_ = sorted(c)
    whole = {i: np.concatenate([c[n] for n in n_ if parts[n][0] == i]) for i in done}
    for a in n_:
        ia = parts[a][0]
        if ia in done:
            continue
        for i in done:
            if hit(c[a], whole[i]) and any(hit(c[a], c[b]) for b in n_ if parts[b][0] == i):
                clash.append((a, "finished " + i, round(hit(c[a], whole[i]), 4)))
        for b in n_:
            ib = parts[b][0]
            if ib in done or b <= a:
                continue
            sa, sb = a.split(f"PART_{ia}_")[1], b.split(f"PART_{ib}_")[1]
            if ia == ib and (ia in ("PRODUCTS", "GOVERNMENT") or ia == "PC" and any({sa, sb} <= s for s in STACKED)
                             or ia == "CODEX" and "Keycap" in sa and "Keycap" in sb or ia == "KEYBOARD" and (sa.startswith(("key", "knob")) and sb.startswith(("key", "knob")) or {sa, sb} <= {"case", "board", "plate"})
                             or ia == "ROUTER" and {sa, sb} in ({"board", "pins"}, {"antennas", "cables"}) or ia == "WEBCAM" and {sa, sb} in ({"microphones", "lens_stack"}, {"ring_outer", "barrel"})):
                continue
            d = hit(c[a] @ tilt.T, c[b] @ tilt.T) if a in LEANS and b in LEANS else hit(c[a], c[b])
            if d:
                clash.append((a, b, round(d, 4)))
        for n, b in arms.items():
            if hit(c[a], b):
                clash.append((a, n, round(hit(c[a], b), 4)))
    say(not clash, f"frame {f}: parts in each other {len(clash)} {clash[:14]}")

# 2. opening and closing scene: in the picture, and what touches what (boxes) on the way
STRUCT = ("case", "case_rear", "case_tray", "case_front", "case_roof")
for k, item in enumerate(ITEMS):
    s, end, built, landed = (marks[f"{LCG[item]}_{n}"] for n in ("OPEN_" + item, "OPEN_END", "BUILT", "ON_DESK"))
    for name, f, (x_, y_) in (("circle, opening ends", end, (.1, .03)), ("circle, closing", end + 25, (.1, .03)), ("whole", built, (.24, .08)), ("half turned", built + 35, (.24, .08))):
        c = at(f)
        x0, x1, y0, y1, z0 = seen([a for n, a in c.items() if parts[n][0] == item])
        say(x0 > x_ and x1 < 1 - x_ and y0 > y_ and y1 < 1 - y_ and z0 > .05, f"{item} {name}: x {x0:.2f} to {x1:.2f}, y {y0:.2f} to {y1:.2f}, nearest {z0:.2f} m")
    c = at(end)
    own = sorted(n for n in c if parts[n][0] == item)
    deep = []
    for i_, a in enumerate(own):
        for b in own[i_ + 1:]:
            if hit(c[a], c[b], .01):                # boxes meet: look at the points themselves
                pa, pb = c[a][:: max(1, len(c[a]) // 500)], c[b][:: max(1, len(c[b]) // 500)]
                dist = np.sqrt(((pa[:, None] - pb[None]) ** 2).sum(2)).min()
                if dist < .002:
                    deep.append((a[5:], b[5:], round(float(dist), 4)))
    say(not deep, f"{item} circle: parts that meet {deep[:8]}")
    touch = set()
    for g in [*range(s, end, 4), *range(built, landed - 3, 4)]:
        c = at(g)
        own = [n for n in c if parts[n][0] == item]
        for other, b in [*((n, a) for n, a in c.items() if parts[n][0] != item), *arms.items()]:
            if g > landed - 24 and (item in ("PRODUCTS", "GOVERNMENT") and other in arms or item == "WEBCAM" and other.startswith("PART_PRODUCTS")):
                continue                            # the monitor comes onto its arm, the webcam onto the monitor
            for n in own:
                if hit(c[n], b, .003) and really(n, other):
                    touch.add((n[5:], other.replace("PART_", ""), g))
    show = sorted({(a, b) for a, b, _g in touch})
    say(not touch, f"{item} on its way touches {len(show)} {show[:8]} frames {sorted({g - s for *_x, g in touch})[:14]} after its start")
print("RESULT", "all good" if not bad else f"{bad} to look at", "| frames", S.frame_start, S.frame_end, "| objects", len(S.objects), "| parts", len(parts))
print("FILES missing", [i.filepath for i in D.images if i.source == "FILE" and not i.packed_file and not __import__("os").path.exists(bpy.path.abspath(i.filepath, library=i.library))],
      "libraries", sorted({bpy.path.abspath(x.filepath)[:60] for x in D.libraries})[:12])
