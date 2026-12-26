"""The desk shots: the approved master, only read, seen with the story's own cameras.
blender -b MASTER.blend --factory-startup --python-exit-code 3 -P desk.py -- OUT_DIR T1,T2|all WIDTH HEIGHT SAMPLES   (story seconds)"""
import json
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit as K

out, times, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:5]
S = K.S = bpy.context.scene
O = bpy.data.objects
ORG = O["AST_003_Codex_Micro"].matrix_world.translation.copy()
P = lambda x, y, z: ORG + Vector((x, -z, y)) * .1
SETS = [s for s in STORY["sets"] if s["set"] == "desk"]
SHOTS = STORY["shots"]
KEYS = [("team", -.324, .068, "K_R3C1"), ("laptop", -.108, .068, "K_R3C2"), ("robot", .108, .068, "K_R3C3"), ("links", .324, .068, "K_R3C4"), ("servers", 0, .277, "K_R4C23"), ("building", .324, .277, "K_R4C4")]
HOPS = [(SHOTS[f"H{i + 1}"]["from"], SHOTS[f"H{i + 1}"]["to"], i, (i + 1) % 6) for i in range(6)]
IN, OUT_ = SHOTS["IN"], SHOTS["OUT"]

world = r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\LCG0304_world_v006.blend"
with bpy.data.libraries.load(world) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("sign_")]
    print("SIGNS", dst.objects)
caps, pads = [], []
for sign, x, z, k in KEYS:
    s = next(o for o in dst.objects if o.name.startswith("sign_" + sign))
    S.collection.objects.link(s)
    s.data.materials.clear()
    s.data.materials.append(M("ink_dark"))
    s.matrix_world = Matrix.Translation(P(x, .27 + .0756, z)) @ Matrix.Scale(.1, 4)
    ic = O.get("AST_003_Icon_" + k)
    if ic:
        ic.hide_render = True
    cap = O["AST_003_Keycap_" + k]
    caps.append((cap, cap.matrix_world.copy(), s, s.matrix_world.copy()))
    pad = tint(obj("pad", box_me(38 if sign == "servers" else 16.5, 16.5, .8, glow("F_pad", 5), .1)), (.25, 1, .62), 0)
    pad.matrix_world = Matrix.Translation(P(x, .238, z))
    pads.append(pad)
for o in O:     # the tower's inside is never in these pictures
    if o.library is None and o.name.startswith(("AST_002", "HW-")) and o.type == "MESH":
        o.hide_render = False
arc = [tube("arc", [0, 0], 1, M("black")) for _ in ()]
leap = []
for a, b, i, j in HOPS:
    pts = [P(KEYS[i][1] + (KEYS[j][1] - KEYS[i][1]) * f, .37 + .16 * math.sin(f * math.pi), KEYS[i][2] + (KEYS[j][2] - KEYS[i][2]) * f) / MM for f in [k / 8 for k in range(9)]]
    leap.append(tint(tube("leap", pts, .9, glow("F_leap", 7)), (.25, 1, .62), 0))
cu = O["CABLE_C01"].data.copy()
wide_ = max(cu.bevel_depth, .0018) * 1.12
cu.bevel_mode, cu.bevel_object, cu.bevel_depth = "ROUND", None, wide_
cu.materials.clear()
cu.materials.append(glow("F_leap", 7))
signal = bpy.data.objects.new("signal", cu)
S.collection.objects.link(signal)
signal.matrix_world = O["CABLE_C01"].matrix_world.copy()
tint(signal, (.25, 1, .62), 0)
cam = bpy.data.objects.new("FILM", bpy.data.cameras.new("FILM"))
S.collection.objects.link(cam)
S.camera = cam
cam.data.dof.use_dof = True
cam.data.sensor_width, cam.data.clip_start = 36, .004
first = lambda x: math.ceil(x * FPS - 1e-6)     # first picture at or after a time
PATHS = [(s["from"], s["to"], track(s["camera"])) for s in SETS]


def glow_at(T, i):
    if T < 10:
        return .25 + 1.6 * max(0, math.sin((T - 1.4) * 2.6 - i * .75)) * ss(1.2, 2, T) * (1 - ss(4.6, 5.4, T)) + 1.1 * ss(5.4 + i * .12, 5.9 + i * .12, T)
    for a, b, o, n in HOPS:
        if a <= T < b:
            t = T - a
            return .7 + (1.3 * (1 - ss(1.8, 2.8, t)) if i == o else 0) + (1.5 * ss(2.5, 2.9, t) if i == n else 0)
    return .8 + .5 * math.sin(T * 2 - i * .6)


def lift(T, i):
    if T < 10:
        return .05 * key(T, (4.6 + i * .16, 0), (5.5 + i * .16, 1), (8.8, 1), (9.4, 0)) - (.02 * ss(9.4, 9.7, T) if i == 0 else 0)
    for a, b, o, n in HOPS:
        if a <= T < b:
            t = T - a
            if i == o:
                return key(t, (.15, -.02), (.8, 0))
            if i == n:
                return key(t, (2.4, 0), (3., .05), (3.9, .05), (4.65, -.02))
    return 0


def pose(T):
    path = next(p for a, b, p in PATHS if a <= T < b + 1e-6)
    v = path(T)
    p, q = P(*v[0:3]), P(*v[3:6])
    far = (q - p).length
    sway = lambda a, b: (math.sin(T * a) + math.sin(T * a * 1.7 + b)) * .0012 * far
    p = p + Vector((sway(.7, 1), 0, sway(.9, 2)))
    cam.location, cam.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = 2 * math.atan(math.tan(math.radians(v[6]) / 2) * 16 / 9)
    cam.data.shift_x = -.2
    cam.data.dof.focus_distance = far
    cam.data.dof.aperture_fstop = mix(9, 4, clamp(v[7] / 2.5))
    for i, (c, r, s, rs) in enumerate(caps):
        d = Matrix.Translation((0, 0, lift(T, i) * .1))
        c.matrix_world, s.matrix_world = d @ r, d @ rs
        show(pads[i], glow_at(T, i))
    u = (T - IN["from"] - .1) / 2.9
    run(signal, u, u - .12, 1 if 0 < u < 1.12 else 0)
    for (a, b, i, j), l in zip(HOPS, leap):
        u = (T - a - 1.8) / .8
        run(l, u, u - .3, 1 if 0 < u < 1.3 else 0)


setup(int(w), int(h), int(samples))
S.use_nodes = False
S.render.use_compositing = False
ranges = [(s["from"], s["to"]) for s in SETS]
frames = [round(float(t) * FPS) for t in times.split(",")] if times not in ("all", "anchors") else [f for a, b in ranges for f in range(first(a), first(b))]
os.makedirs(out, exist_ok=True)
if times == "anchors":
    data = {}
    for a, b in ranges[:-1]:
        for f in range(first(a), first(b)):
            pose(f / FPS)
            data[f] = K.seen([P(x, .37, z) for _, x, z, _ in KEYS])
    with open(os.path.join(out, "anchors_desk.json"), "w") as o:
        json.dump(data, o)
    sys.exit()
for f in frames:
    path = os.path.join(out, f"f_{f:05}.png")
    if times == "all" and os.path.exists(path):
        continue
    t0 = time.time()
    pose(f / FPS)
    S.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
