"""Movement draft of process_s01.py for the website: the real parts drawn as shaded points. No renderer, no graphics card; not the final look.
  blender -b --factory-startup -P draft_process_s01.py -- OUT desktop|mobile WIDTH HEIGHT FRAMES
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_s01 as X

OUT, KIND, W, H, FRAMES = (sys.argv[sys.argv.index("--") + 1:] + [""])[:5]
W, H = int(W), int(H)
SEAT = np.array(X.K.SEAT)
BLUE, WARM = np.array((.30, .68, 1.0)), np.array((1.0, .55, .18))
LAMPS = [(np.array(v) / np.linalg.norm(v), k) for v, k in (((-.5, -.55, .75), .62), ((.75, -.2, .35), .30), ((-.1, .7, .75), .28))]
P = X.pump_only()
pose, keyed = X.build(P, False)
R, parts = np.random.default_rng(1), []
dg = bpy.context.evaluated_depsgraph_get()
for n, (o, _r) in X.NEW.items():
    me = o.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    tri = np.array([t.vertices[:] for t in me.loop_triangles])
    mat = np.array([t.material_index for t in me.loop_triangles])
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    e1, e2 = v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]
    nor = np.cross(e1, e2)
    area = np.linalg.norm(nor, axis=1)
    nor /= np.maximum(area, 1e-20)[:, None]
    total = area.sum() / 2 * 1e6                              # mm2
    count = int(min(420000, max(4000, total * (9 if "screw" not in n and "display" not in n else 60))))
    i = R.choice(len(tri), count, p=area / area.sum())
    a, b = R.random(count, np.float32), R.random(count, np.float32)
    f = a + b > 1
    a[f], b[f] = 1 - a[f], 1 - b[f]
    tone = []
    for s in o.material_slots:
        node = next((q for q in s.material.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None) if s.material else None
        tone.append(.13 + .62 * np.sqrt(np.array(node.inputs["Base Color"].default_value[:3])) if node else np.full(3, .3))
    c = np.array(tone or [np.full(3, .3)], np.float32)[np.minimum(mat[i], max(0, len(tone) - 1))]
    d = {"n": n, "o": o, "tri": tri[i], "a": a[:, None], "b": b[:, None], "nor": nor[i].astype(np.float32), "c": c}
    d["p"] = v[d["tri"][:, 0]] * (1 - d["a"] - d["b"]) + v[d["tri"][:, 1]] * d["a"] + v[d["tri"][:, 2]] * d["b"]
    if n.startswith("HOSE"):
        run = np.array(X.hose_mesh(*X.hose_line(n[:5]))[2])
        d["run"] = run[d["tri"][:, 0]] if n.startswith("HOSE1") else 1 - run[d["tri"][:, 0]]
    parts.append(d)


def step(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def colour(d, t, p, nor):
    n, o = d["n"], d["o"]
    light = .16 + sum(1.4 * k * np.clip(nor @ v, 0, 1) for v, k in LAMPS)
    c = d["c"] * light[:, None]
    level = X.ease(.05, .12, t) if n.startswith(X.PUMP) else 1
    c = c * level
    if "mp_warm" in o:
        w = float(o["mp_warm"])
        glow = (BLUE * (1 - w) + WARM * w) * float(o["mp_glow"])
        if n.startswith("HOSE"):
            k = np.clip((o["mp_run"] * 1.06 - d["run"]) * 18, 0, 1) * (1 - o["mp_wave"] * (.5 + .5 * np.sin(d["run"] * 6 * math.pi - o["mp_phase"])))
            c = c + glow * (k * .75)[:, None]
        elif n.startswith("RAD"):
            along = (X.END - (p[:, 0] - SEAT[0]) * 1000) / 380
            c = c + glow * np.clip((o["mp_run"] * 1.1 - along) * 14, 0, 1)[:, None] * 1.3
        else:
            c = c * .3 + glow
    for i, s in enumerate(X.FAN_IN):
        if n.startswith(f"FAN{i + 1}"):
            c = c + BLUE * .30 * X.D.flash(s, t) + d["c"] * light[:, None] * .5 * X.ease(X.START[i], X.START[i] + .03, t)
    return c


for f in X.H.frames(FRAMES or "0-239"):
    path = os.path.join(OUT, f"f_{f:04}.png")
    if os.path.exists(path):
        continue
    t = f / (X.COUNT - 1)
    pose(t, KIND)
    bpy.context.view_layer.update()
    M = X.core_points.project(keyed["cam"], W, H)
    img, dep = np.zeros((H * W, 3), np.float32), np.full(H * W, 1e9, np.float32)
    layers = []
    for d in parts:
        o = d["o"]
        if o.hide_render:
            continue
        p = d["p"]
        if d["n"].startswith("HOSE") and sum(X.ends(d["n"][:5], t)) > 0:
            v = (X.hose_mesh(*X.hose_line(d["n"][:5], *X.ends(d["n"][:5], t)))[0] / 1000 + SEAT).astype(np.float32)
            p = v[d["tri"][:, 0]] * (1 - d["a"] - d["b"]) + v[d["tri"][:, 1]] * d["a"] + v[d["tri"][:, 2]] * d["b"]
        m = np.array(o.matrix_world, np.float32)
        q, nor = p @ m[:3, :3].T + m[:3, 3], d["nor"] @ m[:3, :3].T
        layers.append((q, colour(d, t, q, nor)))
    for o in keyed["glow"]:
        if not o.hide_render:
            q = (X.core_points.edge_points(o, 60) @ np.array(o.matrix_world).T)[:, :3]
            layers.append((q, np.tile(BLUE * min(1, o.color[3] * 3.4), (len(q), 1))))
    for q, c in layers:
        s = np.c_[q, np.ones(len(q))] @ M.T
        x, y = (s[:, 0] / s[:, 3] + 1) * W / 2, (1 - s[:, 1] / s[:, 3]) * H / 2
        for dx, dy in ((0, 0), (.7, 0), (0, .7), (.7, .7)):
            u, v = (x + dx).astype(int), (y + dy).astype(int)
            ok = (u >= 0) & (u < W) & (v >= 0) & (v < H)
            i, z, cc = v[ok] * W + u[ok], s[ok, 3], c[ok]
            k = np.argsort(-z)
            i, z, cc = i[k], z[k], cc[k]
            near = z < dep[i] + .00003
            img[i[near]], dep[i[near]] = cc[near], z[near]
    px = np.ones((H, W, 4), np.float32)
    px[:, :, :3] = np.clip(img.reshape(H, W, 3)[::-1], 0, 1)
    im = bpy.data.images.new("draft", W, H)
    im.pixels.foreach_set(px.ravel())
    os.makedirs(OUT, exist_ok=True)
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)
print("DRAFT done")
