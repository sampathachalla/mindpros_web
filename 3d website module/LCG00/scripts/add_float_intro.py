"""LCG00 v003: a new start in front of LCG00.
The parts of all eight items float mixed above the table, sort themselves into the layout of the table in the air, and are laid down on it.

  blender -b LCG00_desk_parts_v002.blend --factory-startup -P add_float_intro.py -- OUT.blend
v002 is only read. Nothing is rendered.

Everything of v002 moves back by N frames and is not changed: picture f of v002 = picture N + f of v003.
Only pictures 1 to N are new, and picture N is the same as picture 1 of v002."""
import math
import random
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

OUT = sys.argv[-1]
D, S = bpy.data, bpy.context.scene
N, STEP = 510, 3
SORT, SORTED, LAY, LAID = 130, 380, 396, 504                # floats till SORT, stands in order at SORTED, first part goes down at LAY
RISE = Vector((0, -.06, .50))                               # the layout in the air, from the table: over the monitor arms

# ---------------------------------------------------------------- 1. all that is there moves back by N
S.frame_set(1)
bpy.context.view_layer.update()
moved = 0
for a in D.actions:
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    n = len(fc.keyframe_points)
                    for k in ("co", "handle_left", "handle_right"):
                        v = np.empty(n * 2, np.float32)
                        fc.keyframe_points.foreach_get(k, v)
                        v[::2] += N
                        fc.keyframe_points.foreach_set(k, v)
                    fc.update()
                    moved += n
for m in S.timeline_markers:
    m.frame += N
S.frame_end += N
S.frame_set(N + 1)
bpy.context.view_layer.update()
print("MOVED", moved, "keys")

# ---------------------------------------------------------------- 2. the parts, each with a tight box
cam, look = S.camera, D.objects["CAM_LCG00_LOOK"]
wide_at, target = cam.matrix_world.translation.copy(), look.matrix_world.translation.copy()
dg = bpy.context.evaluated_depsgraph_get()
parts = {}
for h in [o for o in S.objects if o.name.startswith("PART_")]:
    pts = []
    for o in h.children_recursive:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        ev.to_mesh_clear()
        m = np.array(o.matrix_world)
        pts.append(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    if not pts:
        continue
    pts = np.concatenate(pts)
    lo, hi = pts.min(0), pts.max(0)                         # lies flat on the table: its box there is tight
    item = h.name[5:].split("_")[0]
    table = h.matrix_world.copy()
    box = Matrix.Translation(Vector(((lo + hi) / 2).tolist()))
    parts[h.name[5:]] = {"ob": h, "item": item, "table": table, "box": box, "to_part": box.inverted() @ table, "half": (hi - lo) / 2, "low": float(lo[2])}
names = list(parts)
items = ["PC", "CODEX", "SPARK", "PRODUCTS", "ROUTER", "GOVERNMENT", "WEBCAM", "KEYBOARD"]
assert {p["item"] for p in parts.values()} == set(items)
half = np.array([parts[n]["half"] for n in names])
print("PARTS", len(names))
fixed = []                                                  # the arms and the table: nothing passes through them
for o in S.objects:
    if o.type == "MESH" and o.name.startswith("AST_011_arm") and not o.hide_render:
        c = np.array([o.matrix_world @ Vector(b) for b in o.bound_box])
        b = np.array(o.bound_box)
        s = np.array(o.matrix_world.to_scale())
        fixed.append((Matrix.Translation(Vector(c.mean(0).tolist())) @ o.matrix_world.to_quaternion().to_matrix().to_4x4(), (b.max(0) - b.min(0)) / 2 * s))
fixed.append((Matrix.Translation((0, 0, .60)), np.array((1.3, .55, .14))))
fixed.append((Matrix.Translation((0, .72, 1.5)), np.array((2.0, .18, 1.0))))


def apart(ca, ra, ea, cb, rb, eb):
    """How far boxes are from each other along the best of 15 axes; below 0 they overlap. Arrays of pairs."""
    r = np.einsum("nki,nkj->nij", ra, rb)
    q = np.abs(r) + 1e-9
    d = np.einsum("nki,nk->ni", ra, cb - ca)
    out = [np.abs(d) - ea - np.einsum("nij,nj->ni", q, eb), np.abs(np.einsum("nki,nk->ni", rb, cb - ca)) - eb - np.einsum("nij,ni->nj", q, ea)]
    for i in range(3):
        for j in range(3):
            axis = np.cross(ra[:, :, i], rb[:, :, j])
            size = np.linalg.norm(axis, axis=1)
            ok = size > 1e-3
            axis = axis / np.where(ok, size, 1)[:, None]
            v = np.abs(np.einsum("nk,nk->n", axis, cb - ca)) - np.einsum("ni,ni->n", np.abs(np.einsum("nk,nki->ni", axis, ra)), ea) - np.einsum("ni,ni->n", np.abs(np.einsum("nk,nki->ni", axis, rb)), eb)
            out.append(np.where(ok, v, -9)[:, None])
    return np.concatenate(out, 1).max(1)


def arrays(ms):
    a = np.array([[list(r) for r in m] for m in ms])
    return a[:, :3, 3], a[:, :3, :3]


fix_c, fix_r = arrays([m for m, _e in fixed])
fix_e = np.array([e for _m, e in fixed])

# ---------------------------------------------------------------- 3. mixed in the air
rnd = random.Random(12)
place = lambda p, q: Matrix.Translation(p) @ q.to_matrix().to_4x4()
order = sorted(names, key=lambda n: -float(np.linalg.norm(parts[n]["half"])))
eye, eye_target = Vector((.34, -2.22, 2.16)), Vector((.0, -.06, 1.17))                       # camera at the start
S.frame_set(N + 1)
cam.location, look.location = eye, eye_target


def in_view(m, e):
    lens = cam.data.lens / cam.data.sensor_width * 2
    for p, t in ((eye, eye_target), (wide_at, target)):
        q = (p - t).to_track_quat("Z", "Y").to_matrix().inverted()
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    v = q @ (m @ Vector((sx * e[0], sy * e[1], sz * e[2])) - p)
                    if v.z > -.9 or abs(v.x / -v.z) * lens > .97 or abs(v.y / -v.z) * lens * 16 / 9 > .96:
                        return False
    return True


sway = {n: (Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(0, math.tau), rnd.uniform(95, 150)) for n in names}


def drift(n, base, f):
    """It hangs in the air: turns slowly to and fro and goes up and down a little."""
    axis, phase, slow = sway[n]
    small = min(1.6, .12 / float(max(parts[n]["half"])))
    k = f / slow * math.tau + phase
    return Matrix.Translation((.006 * math.sin(k * .7), .006 * math.cos(k * .6), .010 * math.sin(k))) @ base @ Quaternion(axis, math.radians(9) * small * math.sin(k * .8)).to_matrix().to_4x4()


cloud, put_c, put_r, put_e = {}, [], [], []
tight = 0
for n in order:
    e = parts[n]["half"]
    size = float(np.linalg.norm(e))
    for t in range(9000):
        gap = .018 if t < 5000 else .008 if t < 7500 else .001
        tilt = 38 if size > .2 else 75
        # the height goes up to the edge of the picture; the parts of one item are not kept together
        near_x, reach = parts[n]["box"].translation.x, (.60 if size > .2 else .85) + t / 9000      # mixed with its neighbours, but not across the whole table
        p = Vector((rnd.uniform(max(-1.35, near_x - reach), min(1.35, near_x + reach)), rnd.uniform(-.55, .42) if size > .2 else rnd.uniform(-1.0, .42), rnd.uniform(.93, 2.05)))
        q = Quaternion((0, 0, 1), rnd.uniform(-math.pi, math.pi)) @ Quaternion(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized(), math.radians(rnd.uniform(-tilt, tilt)))
        m = place(p, q)
        if min(q.angle, math.tau - q.angle) > math.radians(140) or not in_view(m, e):       # so its way back into line is clear
            continue
        ok = True
        for f in (0, 60, 120):
            c, r = arrays([drift(n, m, f)])
            k = len(put_e)
            for cc, rr, ee in ((fix_c, fix_r, fix_e),) + (((np.array(put_c), np.array(put_r), np.array(put_e)),) if k else ()):
                near = np.linalg.norm(cc - c, axis=1) < np.linalg.norm(ee, axis=1) + size + gap
                if near.any():
                    z = int(near.sum())
                    if apart(np.repeat(c, z, 0), np.repeat(r, z, 0), np.repeat(e[None], z, 0), cc[near], rr[near], ee[near]).min() < gap:
                        ok = False
                        break
            if not ok:
                break
        if ok:
            break
    else:
        raise AssertionError(f"no room for {n}")
    tight += t >= 5000
    cloud[n] = m
    c, r = arrays([m])
    put_c.append(c[0]), put_r.append(r[0]), put_e.append(e + .010)      # with room for its own drift
print("CLOUD", len(cloud), "parts, placed close:", tight)

# ---------------------------------------------------------------- 4. in order in the air, then down
ways = {}
for item in items:
    mine = sorted([n for n in names if parts[n]["item"] == item], key=lambda n: (round(parts[n]["low"], 4), n))      # what lies below goes down first
    for i, n in enumerate(mine):
        late = items.index(item)
        go = LAY + late * 5                                   # an item goes down together; late <= 7: the last one lies at LAID
        ways[n] = (SORT + rnd.randint(0, 32), go)


def smooth(a, b, f):
    x = min(1, max(0, (f - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def between(a, b, u):
    return a if u <= 0 else b if u >= 1 else place(a.translation.lerp(b.translation, u), a.to_quaternion().slerp(b.to_quaternion(), u))


pivot = Matrix.Translation((0, .2535, .80))
# in the air the layers of an item stand apart, one above the other, and close as they come down
level = {}
for n in sorted(names, key=lambda n: (parts[n]["low"], parts[n]["low"] + 2 * float(parts[n]["half"][2]))):
    p, e = parts[n]["box"].translation, parts[n]["half"]
    under = [level[o] + (.034 if length_ > .2 else .020) for o in level for q, g, length_ in [(parts[o]["box"].translation, parts[o]["half"], float(np.linalg.norm(parts[o]["half"])))]
             if parts[o]["item"] == parts[n]["item"] and abs(p.x - q.x) < e[0] + g[0] - .002 and abs(p.y - q.y) < e[1] + g[1] - .002]
    level[n] = max(under, default=0.0)
print("LAYERS highest", {i: round(max(level[n] for n in names if parts[n]["item"] == i), 3) for i in items})
GOWAY = {n: (ways[n][0], 112, Vector((0, 0, .05))) for n in names}           # into line: from frame, frames, arc


def plan(n, f, way=None):
    """Place of the box of a part."""
    p, go = parts[n], ways[n][1]
    table = p["box"]
    ready = Matrix.Translation(RISE) @ table @ Matrix.Translation((0, 0, level[n]))
    if f <= go:
        a, took, arc = way or GOWAY[n]
        u = smooth(a, a + took, f)
        m = between(drift(n, cloud[n], f), ready, u)
        return Matrix.Translation(arc * (math.sin(math.pi * u) ** 2)) @ m if 0 < u < 1 else m
    table = table @ Matrix.Translation((0, 0, level[n] * (smooth(34, 66, go + 72 - f) if p["item"] == "GOVERNMENT" else smooth(0, 46, go + 72 - f))))
    u = go + 72 - f                                         # frames until it lies on the table: the way LCG00 lifts it off, backwards
    if p["item"] == "GOVERNMENT":
        first = Matrix.Translation((0, -.10, .30)) @ pivot @ Matrix.Rotation(math.radians(-70), 4, "X") @ pivot.inverted() @ table
        second = Matrix.Translation((0, -.02, .17)) @ first
        return between(between(between(table, first, smooth(0, 24, u)), second, smooth(16, 38, u)), ready, smooth(32, 72, u))
    clear = Matrix.Translation((-.10, -.40, .30) if p["item"] == "PRODUCTS" else (0, 0, .14)) @ table
    m = between(table, clear, smooth(0, 26, u))
    if p["item"] == "SPARK":                                # in front of the arm on its way down
        return between(m, between(Matrix.Translation((0, -.27, .30)) @ table, ready, smooth(38, 72, u)), smooth(8, 50, u))
    return between(m, ready, smooth(16 if p["item"] == "PRODUCTS" else 8, 72, u))


pose = plan
I, J = np.triu_indices(len(names), 1)
length = np.linalg.norm(half, axis=1)


def meets(f, gap=0.0):
    c, r = arrays([pose(n, f) for n in names])
    near = np.linalg.norm(c[I] - c[J], axis=1) < length[I] + length[J]
    i, j = I[near], J[near]
    d = apart(c[i], r[i], half[i], c[j], r[j], half[j])
    pairs = [(int(a), int(b), float(x)) for a, b, x in zip(i[d < gap], j[d < gap], d[d < gap])]
    hit = []
    for k in range(len(fix_e)):
        near = np.nonzero(np.linalg.norm(c - fix_c[k], axis=1) < length + np.linalg.norm(fix_e[k]))[0]
        if len(near):
            z = len(near)
            d = apart(c[near], r[near], half[near], np.repeat(fix_c[k][None], z, 0), np.repeat(fix_r[k][None], z, 0), np.repeat(fix_e[k][None], z, 0))
            hit += [(int(a), k) for a in near[d < 0]]
    return pairs, hit, c


together = {(a, b) for a, b, _d in meets(SORTED + 2, .002)[0]}          # lie in each other or on each other on the table: that is how they are
print("LIE TOGETHER", len(together))

# each part looks for its own time and arc, so that it meets nothing on its way
grid = list(range(SORT - 30, SORTED + 1, 4))
at_c = np.zeros((len(grid), len(names), 3))
at_r = np.zeros((len(grid), len(names), 3, 3))
for k in range(len(names)):
    at_c[:, k], at_r[:, k] = arrays([plan(names[k], f) for f in grid])
free = np.ones((len(names), len(names)), bool)
np.fill_diagonal(free, False)
nested = np.zeros_like(free)
for a, b in together:
    nested[a, b] = nested[b, a] = True
late = np.array([f > SORTED - 45 for f in grid])            # what lies together may close up at the end


def cost(k, c, r):
    dist = np.linalg.norm(at_c - c[:, None], axis=2)
    near = (dist < length + length[k]) & free[k] & ~(nested[k] & late[:, None])
    g, o = np.nonzero(near)
    out = 0.0
    if len(g):
        d = apart(c[g], r[g], np.repeat(half[k][None], len(g), 0), at_c[g, o], at_r[g, o], half[o])
        out += float(np.maximum(0, .004 - d).sum())
    dist = np.linalg.norm(fix_c[None] - c[:, None], axis=2)
    g, o = np.nonzero(dist < np.linalg.norm(fix_e, axis=1) + length[k])
    if len(g):
        d = apart(c[g], r[g], np.repeat(half[k][None], len(g), 0), fix_c[o], fix_r[o], fix_e[o])
        out += float(np.maximum(0, .004 - d).sum())
    return out


score = {}
for turn in range(7):
    for n in order:
        k = names.index(n)
        now = cost(k, at_c[:, k], at_r[:, k])
        if now > 1e-6:
            best = (now, GOWAY[n], at_c[:, k].copy(), at_r[:, k].copy())
            for _ in range(60):
                took = rnd.randint(75, 135)
                way = (rnd.randint(SORT - 28, SORTED - took - 2), took, Vector((rnd.uniform(-.25, .25), rnd.uniform(-.40, .12), rnd.uniform(-.05, .38))))
                c, r = arrays([plan(n, f, way) for f in grid])
                x = cost(k, c, r)
                if x < best[0] - 1e-6:
                    best = (x, way, c, r)
                    if x <= 1e-6:
                        break
            now, GOWAY[n], at_c[:, k], at_r[:, k] = best
        score[n] = now
    print("SEARCH", turn, "parts that still meet something:", sum(v > 1e-6 for v in score.values()), "sum", round(sum(score.values()), 3), flush=True)
    if sum(v > 1e-6 for v in score.values()) == 0:
        break
left = {}
for f in range(1, SORTED + 1, 3):
    pairs, hit, c = meets(f)
    for a, b, x in pairs:
        if (a, b) not in together or f < SORTED - 45:
            left.setdefault((names[a], names[b]), []).append((f, round(-x * 1000)))
    for a, k in hit:
        left.setdefault((names[a], "fixed"), []).append((f, 0))
print("LEFT", len(left), "deeper than 25 mm:", sum(max(x[1] for x in v) > 25 for v in left.values()), "against what stands there:", sum(k[1] == "fixed" for k in left), [(k, v[0][0], v[-1][0], max(x[1] for x in v)) for k, v in left.items()][:14])
down = {}
for f in range(SORTED, LAID + 1, 3):
    pairs, hit, c = meets(f)
    for a, b, x in pairs:
        if (a, b) not in together:
            down.setdefault((names[a], names[b]), []).append((f, round(-x * 1000)))
    for a, k in hit:
        if k < len(fix_e) - 2:
            down.setdefault((names[a], "arm"), []).append((f, 0))
print("DOWN", len(down), "deeper than 25 mm:", sum(max(x[1] for x in v) > 25 for v in down.values()), [(k, v[0][0], v[-1][0], max(x[1] for x in v)) for k, v in down.items()][:26])

# ---------------------------------------------------------------- 5. keys: from the first picture of v002 back to the start
count = 0
for n in names:
    h, to_part = parts[n]["ob"], parts[n]["to_part"]
    back = h.parent.matrix_world.inverted()
    last = h.rotation_quaternion.copy()
    for f in [N] + list(range(LAID, 0, -STEP)):
        m = back @ ((parts[n]["table"] if f >= LAID else pose(n, f) @ to_part))
        loc, q, _s = m.decompose()
        if q.dot(last) < 0:
            q.negate()
        last = q.copy()
        h.location, h.rotation_quaternion = loc, q
        h.keyframe_insert("location", frame=f)
        h.keyframe_insert("rotation_quaternion", frame=f)
        count += 1
    # the start frame itself
print("KEYS", count)
for f, p, t in ((1, eye, eye_target), (SORT, eye.lerp(wide_at, .12), eye_target.lerp(target, .06)), (SORTED - 5, target + (wide_at - target) * 1.15, target + Vector((0, 0, .10))), (LAY + 15, target + (wide_at - target) * 1.15, target + Vector((0, 0, .10))), (LAID - 20, wide_at, target), (N, wide_at, target)):
    cam.location, look.location = p, t
    cam.keyframe_insert("location", frame=f)
    look.keyframe_insert("location", frame=f)

# ---------------------------------------------------------------- 6. marks, save
for n, f in (("LCG00_FLOAT", 1), ("LCG00_SORT", SORT), ("LCG00_IN_ORDER", SORTED), ("LCG00_LAY_DOWN", LAY), ("LCG00_ON_TABLE", N + 1)):
    S.timeline_markers.new(n, frame=f)
t = D.texts.get("LCG00_README") or D.texts.new("LCG00_README")
t.clear()
t.write(__doc__ + "\n\n" + "\n".join(f"{m.frame:5}  {m.name}" for m in sorted(S.timeline_markers, key=lambda m: m.frame)))
S.frame_start = 1
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, "frames", S.frame_end)
