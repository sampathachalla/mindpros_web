"""Phase 00: the camera follows a signal through the desk's own wires, from one LCG's object to the next.
All wires meet in the tray under the desk: the signal goes down the wire of the first object, along the tray
and up the wire of the next one. The .blend is never saved; finished pictures are kept.
Usage: blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P wire_ride.py -- ROUTE OUT_DIR WIDTH HEIGHT SAMPLES all|N,N|A-B|none
(none: only the way of the camera and where something stands before it)
Writes OUT_DIR/f_00000.png and so on, 24 a second.
"""
import math
import os
import sys
import time

import bpy
from mathutils import Vector

FPS = 24
TRAY = .64  # below this height a wire lies in the tray
# route: (wire, its end at the first object), (wire, its end at the next object), seconds
ROUTES = {
    "pc-codex": (("C03", "A"), ("C01", "A"), 8),
    "codex-spark": (("C01", "A"), ("C01", "B"), 8),
    "spark-products": (("C02", "A"), ("C04", "B"), 8),
    "products-router": (("C04", "B"), ("C02", "B"), 8),
    "router-government": (("C02", "B"), ("C05", "B"), 8),
    "government-webcam": (("C05", "B"), ("C06", "A"), 8),
    "webcam-pc": (("C06", "A"), ("C06", "B"), 8),
}
BLUE = (.03, .30, 1)
STEP = .004  # metres between two points of the way

route, out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:6]
S, O = bpy.context.scene, bpy.data.objects
first, second, seconds = ROUTES[route]
os.makedirs(out, exist_ok=True)


def clamp(x, a=0., b=1.):
    return min(b, max(a, x))


def ss(a, b, x):
    v = clamp((x - a) / (b - a))
    return v * v * (3 - 2 * v)


def wire(name, end):
    """The wire's points, from the given end on."""
    o = O["CABLE_" + name]
    p = [o.matrix_world @ Vector(q.co[:3]) for q in o.data.splines[0].points]
    return p if end == "A" else p[::-1]


def even(points, step=STEP):
    """The same line with points at equal distances."""
    line, rest = [points[0]], step
    for a, b in zip(points, points[1:]):
        far = (b - a).length
        at = rest
        while at <= far:
            line.append(a.lerp(b, at / far))
            at += step
        rest = at - far
    return line


def smooth(line, metres):
    n = max(1, round(metres / STEP))
    weights = [math.exp(-2 * (k / n) ** 2) for k in range(-n, n + 1)]
    total = sum(weights)
    last = len(line) - 1
    return [sum((line[min(last, max(0, i + k - n))] * v for k, v in enumerate(weights)), Vector()) / total for i in range(last + 1)]


if first[0] == second[0]:
    way = wire(*first)
else:
    a, b = wire(*first), wire(*second)
    a = a[:next(i for i, p in enumerate(a) if p.z < TRAY) + 1]
    b = b[:next(i for i, p in enumerate(b) if p.z < TRAY) + 1][::-1]
    way = a + b
way = even(way)
LONG = (len(way) - 1) * STEP
thick = max(O["CABLE_" + n].data.bevel_depth for n, _ in (first, second))
print(f"WAY {route} {LONG:.2f} m")


def at(line, metres):
    x = clamp(metres / STEP, 0, len(line) - 1)
    i = min(len(line) - 2, int(x))
    return line[i].lerp(line[i + 1], x - i)


# Where the camera is, seen from the wire: above it on the desk and in the tray, on the wall's side behind the desk.
free = []
for i, p in enumerate(way):
    d = way[min(len(way) - 1, i + 3)] - way[max(0, i - 3)]
    steep = abs(d.normalized().z)
    free.append(Vector((0, 0, 1)).lerp(Vector((0, .75, .1)) if p.y > .4 else Vector((0, -1, .3)), ss(.45, .85, steep)))
free = smooth(free, .09)
soft = smooth(way, .05)


def glow(name, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*BLUE, 1), strength
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def tube(name, radius, strength):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", radius, 4
    s = c.splines.new("POLY")
    s.points.add(len(way) - 1)
    for q, p in zip(s.points, way):
        q.co = (*p, 1)
    c.materials.append(glow(name, strength))
    c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = "SPLINE"
    o = O.new(name, c)
    S.collection.objects.link(o)
    return c


core, trail = tube("SIGNAL_core", thick * 1.12, 9), tube("SIGNAL_trail", thick * 1.06, 1.1)
lamps = []
for name, back, watt in (("head", 0, .22), ("tail", .09, .07)):
    d = bpy.data.lights.new("SIGNAL_" + name, "POINT")
    d.color, d.shadow_soft_size = (.25, .58, 1), .012
    o = O.new("SIGNAL_" + name, d)
    S.collection.objects.link(o)
    lamps.append((o, back, watt))
cam = O.new("RIDE", bpy.data.cameras.new("RIDE"))
S.collection.objects.link(cam)
S.camera = cam
cam.data.clip_start, cam.data.sensor_width, cam.data.dof.use_dof = .002, 36, True


COUNT = seconds * FPS


def head_at(f):
    """How far the light is. It starts slowly, is fastest in the tray, and slows down before it goes in."""
    k = f / FPS / seconds
    return LONG * clamp(.10 * k + .90 * ss(-.05, 1.0, k))


def open_to(p, q, near=.012):
    """Whether nothing stands between two points; the wires themselves do not count."""
    d = q - p
    far = d.length - near
    d.normalize()
    p = p.copy()
    while far > 0:
        hit, at_, _, _, o, _ = S.ray_cast(DEPS, p, d, distance=far)
        if not hit:
            return True
        if not (o.hide_render or o.name.startswith(("CABLE_", "SIGNAL_"))):
            return False
        step = (at_ - p).length + .001
        p, far = p + d * step, far - step
    return True


AROUND = [Vector(v).normalized() for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def camera_way():
    """The clearest way for the camera: for every second picture many places round the wire are
    tried, and the row of places is taken that is free, close to the wanted one and without jumps."""
    marks = list(range(0, COUNT, 2)) + [COUNT - 1]
    rows = []
    for f in marks:
        head = head_at(f)
        spots = []
        for behind in (.20, .15, .10, .06):
            base = at(way, head - behind)
            along = (at(way, head - behind + .02) - at(way, head - behind - .02)).normalized()
            if head < behind:  # at the start the camera stands back from the object
                base = way[0] - (at(way, .06) - way[0]).normalized() * (behind - head) * .55 + Vector((0, 0, (behind - head) * .35))
            want = at(free, head - behind)
            side = along.cross(Vector((0, 0, 1)) if abs(along.z) < .9 else Vector((0, 1, 0))).normalized()
            up = side.cross(along).normalized()
            for k in range(12):
                turn = side * math.cos(k * math.pi / 6) + up * math.sin(k * math.pi / 6)
                for far in (.052, .034, .018):
                    p = base + turn * far
                    cost = (.20 - behind) * 6 + (.052 - far) * 14 + (1 - turn.dot(want.normalized())) * .5
                    if not open_to(base, p, 0):
                        cost += 30
                    if not open_to(p, at(way, head)):
                        cost += 8
                    if not open_to(p, at(way, head - behind * .4)):
                        cost += 4
                    cost += sum(.35 for d in AROUND if not open_to(p, p + d * .014, 0))
                    spots.append((p, cost))
        rows.append(spots)
    best = [[c for _, c in rows[0]]]
    came = []
    for before, now in zip(rows, rows[1:]):
        row, back = [], []
        for p, c in now:
            i, v = min(((i, best[-1][i] + (p - q).length_squared * 900) for i, (q, _) in enumerate(before)), key=lambda x: x[1])
            row.append(v + c)
            back.append(i)
        best.append(row)
        came.append(back)
    i = min(range(len(best[-1])), key=best[-1].__getitem__)
    line = [i]
    for back in reversed(came):
        i = back[i]
        line.append(i)
    line.reverse()
    places = [rows[n][i][0] for n, i in enumerate(line)]
    full = []
    for f in range(COUNT):
        n = min(len(marks) - 2, f // 2)
        full.append(places[n].lerp(places[n + 1], clamp((f - marks[n]) / (marks[n + 1] - marks[n]))))
    weights = [math.exp(-2 * (k / 9) ** 2) for k in range(-9, 10)]
    full = [sum((full[min(COUNT - 1, max(0, f + k - 9))] * w_ for k, w_ in enumerate(weights)), Vector()) / sum(weights) for f in range(COUNT)]
    shut = [f for f in range(COUNT) if not open_to(full[f], at(way, head_at(f)))]
    print("SHUT", len(shut), "of", COUNT, shut)
    return full


DEPS = bpy.context.evaluated_depsgraph_get()
EYES = camera_way()


def pose(f):
    t = f / FPS
    head = head_at(f)
    core.bevel_factor_start, core.bevel_factor_end = clamp((head - .05) / LONG), clamp(head / LONG)
    trail.bevel_factor_start, trail.bevel_factor_end = clamp((head - .42) / LONG), clamp((head - .045) / LONG)
    for o, back, watt in lamps:
        o.location = at(way, head - back) + at(free, head - back) * .012
        o.data.energy = watt * (1 + .12 * math.sin(t * 9))
    p, q = EYES[f], at(soft, head + .02)
    cam.location, cam.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 24
    cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = (at(way, head) - p).length, 11
    bpy.context.view_layer.update()


r = S.render
r.resolution_x, r.resolution_y, r.resolution_percentage = int(w), int(h), 100
r.image_settings.file_format, r.use_compositing, r.use_sequencer = "PNG", False, False
r.engine = "BLENDER_EEVEE"
S.eevee.taa_render_samples = int(samples)
if todo == "all":
    frames = range(COUNT)
elif todo == "none":
    frames = []
elif "-" in todo:
    a, b = map(int, todo.split("-"))
    frames = range(a, b)
else:
    frames = [int(x) for x in todo.split(",")]
for f in frames:
    path = os.path.join(out, f"f_{f:05d}.png")
    if os.path.exists(path):
        continue
    t0 = time.time()
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s cam {tuple(round(v, 3) for v in cam.location)}", flush=True)
print("DONE", route)
