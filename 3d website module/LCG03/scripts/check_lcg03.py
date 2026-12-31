"""Measures the saved LCG03 scene against LCG00. Reads only, renders nothing.
blender -b LCG03.blend --factory-startup -P check_lcg03.py -- LCG00.blend"""
import json
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

LCG00 = sys.argv[-1]
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print(("OK   " if ok else "BAD  ") + text)


def at(f):
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()


def state():
    S = bpy.context.scene
    own = {o.name: np.array(o.matrix_world) for o in S.objects if o.type == "MESH" and o.name.startswith(("AST_003_", "CODEX_board")) and not o.hide_render}
    cam = S.camera
    return own, np.array(cam.matrix_world), cam.data.lens, cam.data.dof.aperture_fstop, {o.name: o.data.energy for o in S.objects if o.type == "LIGHT" and not o.hide_render}, {o.name for o in S.objects if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render}


S = bpy.context.scene
marks = {m.name: m.frame for m in S.timeline_markers}
END = S.frame_end
at(1)
here = state()
parts = {o.name[11:].replace("Keycap_", ""): o for o in S.objects if o.name.startswith("PART_CODEX_")}
CAPS = [n for n in parts if n.startswith("K_")]
say(len(parts) == 19 and len(CAPS) == 12, f"{len(parts)} parts (18 and the deck under the switches)")
local, tree = {}, {}
for n, h in parts.items():
    v, p = [], []
    inv = h.matrix_world.inverted()
    for o in h.children_recursive:
        if o.type != "MESH" or o.name.startswith(("LCG03_contact", "LCG03_icon", "LCG03_window")) or "Stem" in o.name:         # stems go into the switches on purpose
            continue
        m = inv @ o.matrix_world
        if o.name == "CODEX_board":
            c = [m @ Vector(b) for b in o.bound_box]
            k = len(v)
            v += c
            p += [[k + i for i in q] for q in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7))]
        else:
            k = len(v)
            v += [m @ x.co for x in o.data.vertices]
            p += [[k + i for i in q.vertices] for q in o.data.polygons]
    local[n] = (np.array(v), p, max(x.length for x in v))
at(END)
item = S.objects["ITEM_CODEX"]
final = {n: item.matrix_world.inverted() @ h.matrix_world for n, h in parts.items()}


def bvh(n, m):
    a = np.array(m)
    return BVHTree.FromPolygons((local[n][0] @ a[:3, :3].T + a[:3, 3]).tolist(), local[n][1])


hits, near, close, jumps, before = {}, (9, 0, ""), {}, {}, None
card = []
names = list(parts)
for f in range(1, END + 1, 3):
    at(f)
    now = {n: parts[n].matrix_world.copy() for n in names}
    inv = item.matrix_world.inverted()
    home = {n: max(abs(a - b) for r, q in zip(inv @ now[n], final[n]) for a, b in zip(r, q)) < 2.2e-3 for n in names}
    trees = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if home[a] and home[b] or {a, b} == {"deck", "switches"} and f > 158 or {a, b} == {"deck", "cover"} and f <= 62:
                continue
            if (now[a].translation - now[b].translation).length > local[a][2] + local[b][2]:
                continue
            for n in (a, b):
                if n not in trees:
                    trees[n] = bvh(n, now[n])
            if trees[a].overlap(trees[b]):
                hits.setdefault((a, b), []).append(f)
    c = S.camera.matrix_world.translation
    for n in names:
        if (c - now[n].translation).length < local[n][2] + .12:
            if n not in trees:
                trees[n] = bvh(n, now[n])
            d = trees[n].find_nearest(c)[3]
            if d < near[0]:
                near = (d, f, n)
    if f <= 86:
        card.append(max(-(S.camera.matrix_world.inverted() @ now[n].translation).z + local[n][2] for n in names))
    if before:
        for n in names:
            jumps[n] = max(jumps.get(n, (0, 0)), ((now[n].translation - before[0][n].translation).length / 3, f))
        jumps["camera"] = max(jumps.get("camera", (0, 0)), ((c - before[1]).length / 3, f))
    before = (now, c.copy())
for k, v in hits.items():
    say(False, f"touch {k} frames {v[0]}-{v[-1]} ({len(v)})")
say(not hits, "no part goes through another")
say(near[0] > .06, f"camera stays {near[0] * 1000:.0f} mm from every part (nearest: {near[2]}, frame {near[1]})")
say(max(card) < 1.0, f"parts lie before the dark card (farthest {max(card):.2f} m of 1.0)")
fast = sorted(((v[0] * 30, k, v[1]) for k, v in jumps.items()), reverse=True)[:4]
say(fast[0][0] < .75, "fastest: " + ", ".join(f"{k} {v:.2f} m/s at {f}" for v, k, f in fast))


def frame_of(n, f):
    at(f)
    m = np.array(parts[n].matrix_world)
    v = local[n][0][:: max(1, len(local[n][0]) // 300)] @ m[:3, :3].T + m[:3, 3]
    q = [world_to_camera_view(S, S.camera, Vector(p)) for p in v]
    return min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q)


def inside(label, f, which, right=1.0, m=.01):
    b = [frame_of(n, f) for n in which]
    x0, x1, y0, y1 = min(q[0] for q in b), max(q[1] for q in b), min(q[2] for q in b), max(q[3] for q in b)
    say(x0 > m and x1 < right and y0 > m and y1 < 1 - m, f"{label}, frame {f}: x {x0:.2f}-{x1:.2f}, y {y0:.2f}-{y1:.2f} (room for text from {right})")


FRO, WHI = ["K_R1C2", "K_R1C3", "K_R2C1", "K_R2C2", "K_R2C3", "K_R2C4"], ["K_R3C1", "K_R3C2", "K_R3C3", "K_R3C4", "K_R4C4", "K_R4C23"]
body = ["base", "board", "switches", "knob", "joystick"]
inside("in parts", 322, names, .72)
inside("body with open switches", 534, body, .72)
for i, n in enumerate(FRO):
    s = marks[f"LCG03_P03-C02_KEY{i + 1:02}"]
    inside(f"key {i + 1} in focus", s + 38, [n], .6)
    inside(f"key {i + 1} in place", s + 100, [n], .6)
s = marks["LCG03_P10-C01_COVER"]
inside("cover seated", s + 236, body + ["cover"] + FRO, .78)
inside("three keys arrive", marks["LCG03_P10-C02_B"] + 50, WHI[1:4], .98)
inside("two keys arrive", marks["LCG03_P10-C02_C"] + 50, WHI[4:], .98)
inside("complete", marks["LCG03_P10-C02_COMPLETE"] + 120, names)
inside("large key pressed", END, ["K_R4C23"])
at(marks["LCG03_P10-C01_SEATED"] + 4)
ready = [n for n in CAPS if max(abs(a - b) for r, q in zip(item.matrix_world.inverted() @ parts[n].matrix_world, final[n]) for a, b in zip(r, q)) < 3e-4]
say(sorted(ready) == FRO, f"after the cover: {len(ready)} keys in place, {12 - len(ready)} places empty")
at(END)
icons = [o for o in S.objects if o.name.startswith("LCG03_icon_")]
over = []
for o in icons:
    cap = S.objects["AST_003_Keycap_" + o.name[11:]]
    q = [cap.matrix_world.inverted() @ o.matrix_world @ v.co for v in o.data.vertices]
    c = [Vector(b) for b in cap.bound_box]
    if any(not (min(k[a] for k in c) <= p[a] <= max(k[a] for k in c)) for p in q for a in range(3)) or o.hide_render:
        over.append(o.name)
say(len(icons) == 12 and not over, f"{len(icons)} icons, each shown and inside the outline of its key {over}")
old = [o.name for o in S.objects if o.name.startswith("AST_003_Icon_") and not o.hide_render]
say(not old, f"old marks are gone {old}")
print("PARTS with children", {n: len(h.children_recursive) for n, h in parts.items() if n in ("cover", "deck", "switches")})

# the first picture against LCG00
bpy.ops.wm.open_mainfile(filepath=LCG00)
at(next(m.frame for m in bpy.context.scene.timeline_markers if m.name == "LCG03_OPEN_END"))
there = state()
both = set(here[0]) & set(there[0])
say(set(there[0]) - set(here[0]) == {"AST_003_codex_plate"}, f"same Codex objects at the start, but for the plate: {set(there[0]) ^ set(here[0])}")
off = max(np.abs(here[0][n] - there[0][n])[:3, 3].max() for n in both)
turn = max(np.abs(here[0][n] - there[0][n])[:3, :3].max() for n in both)
say(off < 2e-5 and turn < 1e-3, f"every part starts where LCG00 left it (off by {off * 1000:.4f} mm, {turn:.5f})")
say(np.abs(here[1] - there[1]).max() < 1e-4 and here[2] == there[2] and abs(here[3] - there[3]) < 1e-4, "same camera")
wrong = {n: (here[4].get(n), e) for n, e in there[4].items() if abs((here[4].get(n) or 0) - e) > 1e-3}
say(not wrong, f"same lights {wrong}")
gone = {n for n in there[5] - here[5] if n != "AST_003_codex_plate"}
say(not gone, f"same room, {len(there[5])} objects {sorted(gone)[:5]}")
print("RESULT", "all good" if not bad else f"{bad} bad")
