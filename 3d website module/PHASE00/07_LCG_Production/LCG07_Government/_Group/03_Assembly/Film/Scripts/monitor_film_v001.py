"""LCG07 film, new world (owner, 2026-12-27): no city, the world within is the inside of the upright monitor.
Same story times and text as before (story.json). Look: monitor_look_v001.py (approved test picture). 1 unit = 1 mm.
  blender -b --factory-startup --python-exit-code 3 -P monitor_film_v001.py -- build                          the set, saved once as World/LCG07_monitor_world_v001.blend
  ... -- wall   OUT in,out H SAMPLES            the picture the monitor shows on the desk (upright, EXR and PNG)
  ... -- world  OUT FRAMES W H SAMPLES          T 7.3 to 71.8, board, chip, ports, delivery
  ... -- stack  OUT FRAMES W H SAMPLES          T 71.8 to 80.4, the layers close and the screen lights row by row
  ... -- pixels OUT FRAMES W H SAMPLES          T 5.6 to 7.3, between the screen's pixels
  ... -- anchors FILE                           where the four ports stand in every picture (for the live text)
FRAMES: all/STEP, or story seconds 9,14.5,30, or i:120,123. Pictures already there are kept. DSP-002 is only read.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
A = sys.argv[sys.argv.index("--") + 1:]
MODE = A[0]
WORLD = HERE.parent / "World/LCG07_monitor_world_v001.blend"
SITE = Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG07-Government\story\story.json")
STORY = json.loads(SITE.read_text(encoding="utf-8"))
FPS, TOTAL, STACK = 15, 1320, 71.8
CUT = dict(pixels=5.55, city=6.8, desk=44.3)
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
mix = lambda a, b, k: a + (b - a) * k


def ss(a, b, x):
    v = clamp((x - a) / (b - a))
    return v * v * (3 - 2 * v)


def track(keys):                                                # smooth path that never overshoots, as in clock.js
    last, dim, tan = len(keys) - 1, len(keys[0]) - 1, []
    for i, k in enumerate(keys):
        if i in (0, last):
            tan.append([0] * dim)
            continue
        a, b, row = keys[i - 1], keys[i + 1], []
        d0, d1 = k[0] - a[0], b[0] - k[0]
        for j in range(1, dim + 1):
            p, q = (k[j] - a[j]) / d0, (b[j] - k[j]) / d1
            m = (p * d1 + q * d0) / (d0 + d1)
            row.append(0 if p * q <= 0 else math.copysign(min(abs(m), 2.6 * min(abs(p), abs(q))), m))
        tan.append(row)

    def at(t):
        t = clamp(t, keys[0][0], keys[last][0])
        i = 0
        while i < last - 1 and t > keys[i + 1][0]:
            i += 1
        a, b = keys[i], keys[i + 1]
        h = b[0] - a[0]
        s = (t - a[0]) / h
        q, c = s * s, s * s * s
        return [(2 * c - 3 * q + 1) * a[j + 1] + (c - 2 * q + s) * h * tan[i][j] + (3 * q - 2 * c) * b[j + 1] + (c - q) * h * tan[i + 1][j] for j in range(dim)]
    return at


warp0 = track(STORY["w0"])
warp = lambda T: warp0(T)[0]


def when(t):                                                    # story time at which the scene clock shows t
    a, b = 0., 88.
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if warp(m) < t else (a, m)
    return b


T_PIX, T_IN, T_CUT, T_DESK = when(5.55), when(6.8), when(29.8), when(44.3)
CLOSE = STORY["wall"]["closeFov"]
# T, camera x y z, looks at x y z, vertical angle, size of the light rig
CAM1 = [
    (7.0, 0, -130, 190, 0, 60, 0, CLOSE, 3.2), (9.6, 6, -44, 84, 6, 46, 0, 27, 1.9), (12.6, 20, -10, 23, 0, 31, 0, 36, 1.1), (15.4, -14, -5, 15, -18, 32, 0, 38, 1),
    (18.2, -35, 4, 17, -19, 45, 1, 38, 1), (20.8, -30, 9, 20, -12, 54, 1, 37, 1), (23, -25, 13, 21, -9, 58, 1, 36, 1), (26.2, -23.5, 14.5, 21, -8, 58.4, 1, 36, 1),
    (28.6, 9, 11, 27, 15, 60, 0, 37, 1), (36.2, 11, 14.5, 26, 15.6, 61, 0, 37, 1), (38.6, 34, 62, 32, 24, 122, 2, 42, 1.2), (40.2, 78, 118, 38, 38, 137, 2, 44, 1.4),
    (41.6, 86, 196, 34, 24, 143, 0, 42, 1.6), (43.4, 10, 264, 24, 7.5, 143, -7, 37, 1.8), (52.6, 6, 258, 22, 7.5, 143, -7, 37, 1.8), (54.6, 5, 256, 22, 7.5, 143, -7, 37, 1.8)]
CAM2 = [
    (52.8, -26, -250, 330, -44, 66, 0, 43, 4.6), (56.8, -100, -150, 235, -92, 78, 0, 42, 3.4), (60, -212, 24, 50, -190, 97, 0, 37, 1.3), (63.4, -203, 34, 45, -190, 101, 0, 37, 1.3),
    (64.7, -232, 205, 25, -164, 190, -9, 40, 1.1), (66.3, 0, 205, 25, 70, 190, -9, 40, 1.1), (67.5, 88, 128, 56, 160, 98, -2, 41, 1.5),
    (68.7, 104, 4, 62, 166, 62, 3, 40, 1.6), (71.8, 118, -18, 54, 172, 55, 3, 40, 1.6)]
cam1, cam2 = track(CAM1), track(CAM2)
CAM3 = track([  # the monitor itself, upright; screen towards -Y
    (71.8, -1220, -900, 300, -190, -30, 0, 35), (74.6, -820, -1180, 170, -170, -40, 0, 33), (77.2, -160, -1330, 20, -70, -20, 0, 33), (T_DESK, 0, -14.6 - 413.4, 0, 0, 0, 0, 30)])
PORTS = [(55, 5.7, 13.4, 12.0), (20, 1.8, 15.0, 4.6), (-10, 1.8, 14.0, 4.6), (-40, 1.8, 14.0, 4.6)]     # x, height, width, height of the mouth; left to right as the camera sees them
HT = STORY["ht"]


def frames(spec, a, b):
    if spec.startswith("all/"):
        n = int(spec[4:])
        return [i for i in range(0, TOTAL, n) if a <= i / FPS < b]
    if spec.startswith("i:"):
        return [int(v) for v in spec[2:].split(",")]
    return [round(float(v) * FPS) for v in spec.split(",")]


def setup(w, h, samples):
    S = bpy.context.scene
    R, C = S.render, S.cycles
    R.engine, R.resolution_x, R.resolution_y, R.resolution_percentage, R.use_persistent_data = "CYCLES", w, h, 100, True
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for d in pr.devices:
        d.use = d.type == "OPTIX"
    C.device, C.samples, C.use_adaptive_sampling, C.adaptive_threshold = "GPU", samples, True, .02 if samples < 100 else .01
    C.use_denoising, C.denoiser, C.max_bounces, C.glossy_bounces, C.sample_clamp_indirect = True, "OPENIMAGEDENOISE", 6, 4, 6
    S.view_settings.view_transform, S.view_settings.look, S.view_settings.exposure = "AgX", "AgX - Medium High Contrast", 0
    return S


def save(path, exr=False):
    S = bpy.context.scene
    st, r = S.render.image_settings, bpy.data.images["Render Result"]
    if exr:
        st.file_format, st.color_mode, st.color_depth = "OPEN_EXR", "RGB", "16"
        r.save_render(str(path.with_suffix(".exr")), scene=S)
    st.file_format, st.color_mode, st.color_depth, st.compression = "PNG", "RGB", "8", 20
    tmp = path.with_suffix(".part.png")
    r.save_render(str(tmp), scene=S)
    tmp.replace(path.with_suffix(".png"))


def aim(p, q, fov, sharp=1.):
    S = bpy.context.scene
    c, p, q = S.camera, Vector(p), Vector(q)
    c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    d, far = c.data, (q - p).length
    d.sensor_fit, d.angle_y, d.clip_start, d.clip_end = "VERTICAL", math.radians(fov), .2, 6000
    d.dof.use_dof, d.dof.focus_distance = True, far
    d.dof.aperture_fstop = d.sensor_height / 2 / math.tan(d.angle_y / 2) / 1000 / (.0145 * far * sharp)


def look_source(end):
    s = (HERE / "monitor_look_v001.py").read_text(encoding="utf-8")
    for a, b in ((", (4 + k * 2.1, 19)", ", (4 + k * 2.1, 22.5)"), (", (-32 + k * 1.0, 19)", ", (-28 + k * 1.0, 22.5)"),
                 ("SIG = [(-34, 10), (-34, 24),", "SIG = [(62, 19.5), (-29.5, 19.5), (-34, 24),")):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    i = s.index(end)
    return s[:s.rindex("\n#", 0, i + 1) if s[i - 1] != "\n" else i]


# ================================================================ the set
def build():
    if WORLD.exists():
        sys.exit(f"ERROR refusing to overwrite {WORLD}")
    WORLD.parent.mkdir(exist_ok=True)
    t0 = time.time()
    G = {"__name__": "look", "__file__": str(HERE / "monitor_look_v001.py")}
    keep = sys.argv[:]
    sys.argv = ["x", "--", "unused.png", "10", "10", "1", "maxroute=9999"]
    exec(compile(look_source("# ------------------------------------------------------------------ light: near black"), "look", "exec"), G)
    sys.argv = keep
    print(f"main board {time.time() - t0:.0f}s", flush=True)
    import bmesh
    import random
    S, O, M, add, mesh, strip, box, text, Mat = (G[k] for k in ("S", "O", "M", "add", "mesh", "strip", "box", "text", "Mat"))
    rnd = random.Random(21)
    for n in ("signal", "spark"):
        if n in O:
            O.remove(O[n])
    for n in ("traces_panel_controller", "traces_power", "print_panel_controller", "print_power", "print_chips", "tcon_small", "power_small", "source_small"):
        o = O["DSP-002__" + n]
        o.hide_render = o.hide_viewport = True
    for old, new in (("Board_Power", G["BOARD"]), ("Capacitor_Sleeve", Mat("Sleeve", (.008, .012, .026), .32, coat=.3).worn(.6, .24, .42)), ("Copper", Mat("Copper", (.70, .30, .14), .28, metal=1).worn(.7, .2, .42).bump(3, .01)),
                     ("Yellow_Tape", Mat("Tape", (.36, .20, .022), .38, coat=.3).worn(.8, .28, .5).bump(2, .03, (1, 12, 1))), ("Flex_Film", Mat("Flex", (.20, .075, .014), .3, coat=.4).worn(.5, .22, .4)),
                     ("Ribbon_White", Mat("Ribbon", (.36, .37, .38), .42).bump(1.6, .03, (6, .1, 1), 1)), ("Nylon_White", Mat("Nylon", (.42, .41, .37), .46).worn(.8, .36, .56)), ("Film_Part", Mat("FilmPart", (.26, .09, .014), .38, coat=.3).worn(.8, .3, .5))):
        m = M.get("MP_Mon_" + old)
        if m:
            m.user_remap(new.m)

    paths = {}

    def signal(name, pts, w=.34, z=-1., off=0.):               # a line that lights up behind a running pulse
        bm = bmesh.new()
        strip(bm, pts, w, z, z + .06)
        me = mesh("signal_" + name, bm, [], 20)
        acc = [0.]
        for p, q in zip(pts, pts[1:]):
            acc.append(acc[-1] + math.dist(p, q))
        at = me.attributes.new("along", "FLOAT", "POINT")
        n = len(me.vertices) // len(pts)
        for i, v in enumerate(me.vertices):                    # nearest point of the line
            best = min(((Vector((v.co.x, v.co.y)) - (a := Vector(pts[k])).lerp(b := Vector(pts[k + 1]), u := clamp((Vector((v.co.x, v.co.y)) - a).dot(b - a) / (b - a).length_squared))).length, acc[k] + u * (acc[k + 1] - acc[k])) for k in range(len(pts) - 1))
            at.data[i].value = best[1]
        # subdivide by hand is not needed: the attribute runs linearly along each straight piece
        m = Mat("P_" + name, (.8, .45, .12), .28, metal=1, emit=(1., .27, .02), power=0)
        a, h = m.n("Attribute"), m.n("Value")
        a.attribute_name, h.name = "along", "head"
        h.outputs[0].default_value = -1

        def op(kind, x, y=None):
            o = m.t.nodes.new("ShaderNodeMath")
            o.operation = kind
            for k, v in ((0, x), (1, y)):
                if isinstance(v, (int, float)):
                    o.inputs[k].default_value = v
                elif v is not None:
                    m.l(v, o.inputs[k])
            return o.outputs[0]
        d = op("SUBTRACT", h.outputs[0], a.outputs["Fac"])
        lit = op("MULTIPLY", op("GREATER_THAN", d, 0.), op("ADD", 1.5, op("MULTIPLY", 9., op("EXPONENT", op("MULTIPLY", d, -.28)))))
        m.l(lit, m.p["Emission Strength"])
        me.materials.append(m.m)
        add("signal_" + name, me)
        paths[name] = dict(pts=pts, acc=acc, z=z)

    def glow(name, loops, z, w=.3, closed=True):               # thin light line round a part; its strength is set per picture
        bm = bmesh.new()
        for lp in loops:
            pts = lp + lp[:1] if closed else lp
            for p, q in zip(pts, pts[1:]):
                d = (Vector(q) - Vector(p)).normalized() * w / 2 if closed else Vector((0, 0))
                strip(bm, [tuple(Vector(p) - d), tuple(Vector(q) + d)], w, z, z + .05)
        m = Mat("G_" + name, (.5, .3, .1), .4, emit=(1., .27, .02), power=0)
        add("glow_" + name, mesh("glow_" + name, bm, [m], 20))

    rect = lambda x, y, a, b: [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]
    disc = lambda x, y, r: [(x + r * math.cos(k * math.pi / 24), y + r * math.sin(k * math.pi / 24)) for k in range(48)]
    signal("main", G["SIG"])

    # chip to the four ports: real free routes over the back half of the board
    X0, Y0, STEP = G["X0"], G["Y0"], G["STEP"]
    wire = [r[:] for r in G["wire"]]
    for j in range(G["NY"]):                                     # lit lines lie on top of the quiet copper: only parts are in the way
        for i in range(G["NX"]):
            G["wire"][j][i] = G["busy"][j][i]
    for k, (px, *_ ) in enumerate(PORTS):
        r = G["route"](G["cell"](6 - 4 * k, 79.5), G["cell"](px, 124.5), 90000)
        if not r:
            print("NO ROUTE to port", px)
            r = [G["cell"](6 - 4 * k, 79.5), G["cell"](px, 124.5)]
        pts = [r[0]] + [r[i] for i in range(1, len(r) - 1) if (r[i][0] - r[i - 1][0], r[i][1] - r[i - 1][1]) != (r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1])] + [r[-1]]
        signal(f"port{k}", [(X0 + i * STEP, Y0 + j * STEP) for i, j in pts], .3, -.985)

    # ---------------- the other boards get the same detail
    def dress(x0, y0, nx, ny, top, families, bundles, seed):
        G["X0"], G["Y0"], G["NX"], G["NY"], G["TOP"] = x0, y0, nx, ny, top
        G["rnd"] = r_ = random.Random(seed)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        busy = [[False] * nx for _ in range(ny)]
        for j in range(ny):
            for i in range(nx):
                hit, p, *_ = S.ray_cast(dg, Vector((x0 + i * .5, y0 + j * .5, 60)), Vector((0, 0, -1)))
                busy[j][i] = not hit or p.z > top + .1 or p.z < top - .1
        G["busy"], G["wire"], G["bm_copper"], G["ends"], G["done"] = busy, [r[:] for r in busy], bmesh.new(), [], 0
        x1, y1 = x0 + nx * .5, y0 + ny * .5
        size = {k: v for k, v in ((G["CAP2"], (.74, .3)), (G["RES2"], (.74, .3)), (G["CAP3"], (1.2, .48)), (G["RES3"], (1.2, .48)), (G["CAP5"], (1.5, .75)))}
        pads, ref = [], 200
        for _ in range(families):
            me, n, rot = r_.choice(list(size) + [G["CAP2"]] * 2), r_.randint(2, 7), r_.randint(0, 1)
            hx, hy = size[me]
            x, y, pit = round(r_.uniform(x0 + 2, x1 - 2) / 1.3) * 1.3, round(r_.uniform(y0 + 2, y1 - 2) / 1.3) * 1.3, hy * 2 + r_.choice((.45, .8))
            ok = 0
            for k in range(n):
                px, py = (x, y + k * pit) if rot == 0 else (x + k * pit, y)
                if G["put"](me, px, py, rot, hx, hy, z=top, gap=.3):
                    ok += 1
                    ux, uy = (hx + .5, 0) if rot == 0 else (0, hx + .5)
                    pads.append((px + ux, py + uy) if k % 2 else (px - ux, py - uy))
            if ok > 1 and r_.random() < .6:
                ref += 1
                lx, ly = (x - .2, y - hy - .95) if rot == 0 else (x + (n - 1) * pit / 2, y - hx - .95)
                if G["free"](lx - 1.2, lx + 1.2, ly - .4, ly + .4, busy):
                    text(f"C{ref}", .75, (lx, ly, top), G["INK"])
                    G["take"](lx - 1.2, lx + 1.2, ly - .4, ly + .4, busy)
        nets = []
        for p in pads:
            near = [q for q in r_.sample(pads, min(60, len(pads))) if 4 < math.dist(p, q) < 30]
            if near:
                nets.append((p, min(near, key=lambda q: math.dist(p, q))))
        for _ in range(bundles):
            x, y, dx, dy, sx, sy = r_.uniform(x0 + 2, x1 - 2), r_.uniform(y0 + 2, y1 - 2), r_.uniform(-14, 14), r_.uniform(-12, 12), *r_.choice(((1, 0), (0, 1)))
            if G["free"](x - 1, x + 1, y - 1, y + 1, G["wire"]):
                nets += [((x + sx * k, y + sy * k), (x + dx + sx * k, y + dy + sy * k)) for k in range(r_.randint(2, 8))]
        G["copper"](nets)
        add("traces", mesh("traces", G["bm_copper"], [G["TRACE"]], 25))
        ends = G["ends"]
        for _ in range(nx * ny // 90):
            x, y = x0 + r_.randrange(nx) * .5, y0 + r_.randrange(ny) * .5
            if G["free"](x - .5, x + .5, y - .5, y + .5, G["wire"]):
                ends.append((x, y))
                G["take"](x - .3, x + .3, y - .3, y + .3, G["wire"])
        bm = bmesh.new()
        for x, y in ends:
            r = [[bm.verts.new((x + q * math.cos(k * math.pi / 8), y + q * math.sin(k * math.pi / 8), z)) for k in range(16)] for q, z in ((.31, top + .02), (.28, top + .055), (.15, top + .055), (.14, top + .01))]
            for a, b in zip(r, r[1:]):
                for k in range(16):
                    bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k])).material_index = 0
            bm.faces.new(r[-1]).material_index = 1
        add("vias", mesh("vias", bm, [G["GOLD"], G["DARK"]], 40))
        print(f"board at {x0},{y0}: traces {G['done']}, {time.time() - t0:.0f}s", flush=True)

    LZ = G["LASER"]
    # timing board: the light runs from the ribbon socket to the timing chip and on to its neighbours, then to both ribbons
    z = -1.4
    signal("t0", [(-122, 100), (-150, 100), (-154, 96), (-171, 96)], .34, z)
    signal("t1", [(-171, 92), (-167, 88), (-163.5, 88)], .28, z)
    signal("t2", [(-171, 102), (-167, 106), (-163.5, 106)], .28, z)
    signal("t3", [(-193, 92), (-197, 88), (-200.5, 88)], .28, z)
    signal("t4", [(-193, 100), (-200, 107), (-201.5, 107)], .28, z)
    signal("t5", [(-210.5, 107), (-222.5, 108)], .28, z)
    signal("t6", [(-178, 107), (-165, 120), (-165, 128.5)], .34, z)
    for k, (x, y, a, b) in enumerate(((-182, 96, 11.4, 11.4), (-158, 88, 5.9, 7.9), (-158, 106, 5.9, 7.9), (-206, 88, 5.9, 7.9), (-206, 107, 4.9, 4.9), (-226, 108, 3.4, 2.9))):
        glow(f"t{k}", [rect(x, y, a, b)], z)
    text("MindPROS", 2.3, (-182, 98, .4), LZ, font="b")
    text("TIMING", 1.6, (-182, 93.5, .4), LZ)
    text("MindPROS", 3, (-140, 73, z), G["INK"], font="b")
    text("DSP-002 PANEL", 1.4, (-140, 70, z), G["INK"])
    for x, y in ((-158, 88), (-158, 106), (-206, 88)):
        text("MEM  4 Gb", .95, (x, y, -.3), LZ, rot=math.pi / 2)
    dress(-244.5, 65.5, 258, 138, z, 420, 260, 31)

    # driver boards behind the edge of the screen: one line runs past every driver
    z = -9.35
    signal("d0", [(-165, 179.4), (-12, 179.4)], .34, z)
    signal("d1", [(12, 179.4), (168, 179.4)], .34, z)
    signal("d2", [(-165, 179.4), (-318, 179.4)], .34, z)
    xs = [-290 + 50 * i for i in range(6)] + [40 + 50 * i for i in range(6)]
    for k, x in enumerate(xs):
        glow(f"d{k}", [[(x - 6.5, 189.4), (x + 6.5, 189.4)]], z, .45, False)
    for k, x in enumerate((-165, 165)):
        glow(f"s{k}", [rect(x, 175.5, 21.8, 2.9)], z, .3)
    for x in (-250, -80, 80, 250):
        text("MindPROS", .85, (x, 176.4, -8.35), LZ, font="b")
        text("DRV", .8, (x, 175, -8.35), LZ)
    dress(-320, 172.5, 621, 36, z, 330, 160, 32)
    dress(9.5, 172.5, 621, 36, z, 330, 160, 33)

    # power board
    z = -1.
    signal("w0", [(120.5, 60), (143, 60), (147, 64), (153, 64)], 1.1, z)
    signal("w1", [(190.5, 60), (199, 51.5), (240, 51.5)], 1.1, z)
    signal("w2", [(150, 44.5), (150, 39.4), (138, 39.4)], .8, z)
    glow("w0", [rect(172, 64, 19.4, 21)], z, .45)
    for k in range(3):
        glow(f"w{k + 1}", [rect(206 + 14 * k, 34, 6.8, 15.8)], z, .4)
    for k in range(6):
        glow(f"w{k + 4}", [disc(142 + 9 * (k % 3), 34 - 10 * (k // 3), 3.75)], z, .35)
    glow("w10", [disc(224, 94, 10.6)], z, .45)
    # copper winding on the transformer
    bm = bmesh.new()
    for k in range(17):
        y = 64 - 16.8 + 2.1 * k
        prof = [(math.copysign(abs(math.cos(a)) ** .45, math.cos(a)) * 11.3, math.copysign(abs(math.sin(a)) ** .45, math.sin(a)) * 3.35 + 5.7) for a in [i * math.pi / 20 for i in range(40)]]
        ring = []
        for i, (px, pz) in enumerate(prof):
            qx, qz = prof[(i + 1) % 40]
            t = Vector((qx - px, qz - pz)).normalized()
            n = Vector((-t.y, t.x))
            ring.append([bm.verts.new((172 + px + n.x * .95 * math.cos(c), y + .95 * math.sin(c), pz + n.y * .95 * math.cos(c))) for c in [j * math.pi / 4 for j in range(8)]])
        for i in range(40):
            for j in range(8):
                bm.faces.new((ring[i][j], ring[(i + 1) % 40][j], ring[(i + 1) % 40][(j + 1) % 8], ring[i][(j + 1) % 8]))
    add("winding", mesh("winding", bm, [Mat("Winding", (.72, .27, .10), .2, metal=1, coat=.5).worn(.8, .14, .32)], 60))
    for k in range(3):
        text("450V 47uF", 2.6, (206 + 14 * k, 33, 11.62), G["INK"], rot=math.pi / 2)
    text("MindPROS", 4, (133, 10, z), G["INK"], font="b")
    text("DSP-002 POWER", 1.7, (133, 6, z), G["INK"])
    for x, y in ((130, 60),):
        pass
    dress(112.5, -3.5, 266, 266, z, 520, 260, 34)
    G["X0"], G["Y0"] = X0, Y0

    # ---------------- ports, seen from outside: a lit frame inside every mouth, screws and a dark ledge below
    for k, (x, zc, w, h) in enumerate(PORTS):
        bm = bmesh.new()
        a, b, t = w / 2 - .35, h / 2 - .3, .16
        for u0, u1, v0, v1 in ((-a, a, b - t, b), (-a, a, -b, -b + t), (-a, -a + t, -b, b), (a - t, a, -b, b)):
            box(bm, x + u0, x + u1, 141.2, 141.6, zc + v0, zc + v1)
        m = Mat(f"G_p{k}", (.3, .3, .3), .4, emit=(1., .27, .02), power=0)
        add(f"glow_p{k}", mesh(f"glow_p{k}", bm, [m]))
    plate = Mat("PlateDark", (.035, .037, .041), .34, metal=.9).worn(.7, .26, .46).bump(2.2, .01, (1, 1, 22))
    bpy.data.objects["DSP-002__port_plate"].data.materials[0] = plate.m
    bm = bmesh.new()
    box(bm, -108, 108, 143.7, 420, -8.2, -5.2, 0, .5)
    add("ledge", mesh("ledge", bm, [Mat("Ledge", (.007, .008, .010), .22, coat=.4).worn(.12, .16, .36).bump(2.5, .008)]))
    bm = bmesh.new()
    for x in (-88, 82):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=2.7, radius2=2.4, depth=1.1, matrix=Matrix.Translation((x, 144, 5.5)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    add("plate_screws", mesh("plate_screws", bm, [G["TIN"]]))

    # ---------------- lights ride with the camera's subject
    rig = O.new("RIG", None)
    G["COL"].objects.link(rig)
    turn = math.atan2(16, 45)
    for name, at, to, sx, sy, w, col, spread in (("key", (22, 88, 78), (2, 0, 0), 70, 26, 11000, (.92, .96, 1), 110), ("rim", (-95, 38, 34), (0, 0, 0), 60, 10, 13000, (.16, .42, 1.), 120),
                                                 ("fill", (60, -82, 70), (5, -2, 0), 60, 60, 1500, (.70, .82, 1), 120), ("far", (110, 108, 40), (60, 58, 0), 50, 14, 6000, (.30, .55, 1.), 120)):
        li = bpy.data.lights.new(name, "AREA")
        li.shape, li.size, li.size_y, li.color, li.spread = "RECTANGLE", sx, sy, col, math.radians(spread)
        o = add("rig_" + name, li, Matrix.Rotation(turn, 4, "Z") @ Vector(at))
        o.rotation_euler = (Matrix.Rotation(turn, 4, "Z") @ (Vector(to) - Vector(at))).to_track_quat("-Z", "Y").to_euler()
        o.parent, o.visible_camera, o["watts"] = rig, False, w
    for n in list(paths) + [f"p{k}" for k in range(4)] + ["power", "caps"]:
        li = bpy.data.lights.new("spill_" + n, "POINT")
        li.energy, li.color, li.shadow_soft_size = 0, (1, .48, .12), .8
        add("spill_" + n, li).visible_camera = False
    W_ = S.world = bpy.data.worlds.new("LK")
    W_.use_nodes = True
    b = W_.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (.010, .014, .022, 1), .35
    cam = bpy.data.cameras.new("CAM")
    cam.dof.aperture_blades = 9
    S.camera = add("CAM", cam)
    S["paths"] = json.dumps(paths)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORLD), compress=True)
    print(f"BUILT {time.time() - t0:.0f}s, {len(O)} objects")


# ================================================================ what lights up when
def head_of(path, T):
    L = path["acc"][-1]
    n = path["name"]
    if n == "main":
        return track([(8.4, -1, 0), (14.6, 91.5, 0), (21.2, L + 14, 0)])(T)[0]
    if n.startswith("port"):
        a = 37.2 + .35 * int(n[4])
        return mix(-1, L + 12, ss(a, a + 3.6, T))
    a, b = dict(t0=(58.4, 60.1), t1=(60.5, 61.1), t2=(60.9, 61.5), t3=(61.3, 61.9), t4=(61.7, 62.3), t5=(62.2, 62.8), t6=(62.8, 64.3),
                d2=(64.3, 66.3), d0=(64.3, 65.6), d1=(65.6, 66.9), w0=(67.2, 68.3), w1=(68.9, 70), w2=(68.8, 69.6))[n]
    return mix(-1, L + 10, clamp((T - a) / (b - a)))


def glow_at(n, T):
    pop = lambda t: ss(t, t + .25, T) * (1 + 1.6 * math.exp(-max(0, T - t - .25) * 2.2))
    k = int(n[1:])
    if n[0] == "p":
        return .12 * ss(38, 40, T) + pop(HT[k]) * 1.25
    if n[0] == "t":
        return pop((60.1, 61.1, 61.5, 61.9, 62.3, 62.8)[k])
    if n[0] == "s":
        return pop((64.2, 66.7)[k])
    if n[0] == "d":
        x = -290 + 50 * k if k < 6 else 40 + 50 * (k - 6)
        return pop(64.3 + abs(x + 165) / 153 * 1.3 if x < 0 else 65.6 + (x - 12) / 156 * 1.3)
    if n[0] == "w":
        return pop(68.3 if k == 0 else 69 + .3 * k if k < 4 else 69.3 + .16 * (k - 4) if k < 10 else 70.2)
    return 0


def calm(M):
    """Large metal faces shine evenly; the plate behind the boards is dark, so the boards stand out."""
    for n, lo, hi in (("Can", .22, .30), ("Alu", .30, .38), ("Steel", .26, .34), ("Ferrite", .44, .54), ("Ledge", .20, .25), ("PlateDark", .32, .40)):
        m = M.get("LK_" + n)
        if m:
            for x in m.node_tree.nodes:
                if x.type == "MAP_RANGE":
                    x.inputs[3].default_value, x.inputs[4].default_value = lo, hi
    p = M["LK_PlateDark"].node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value, p["Metallic"].default_value = (.075, .08, .09, 1), .15
    o = bpy.data.objects["DSP-002__heat_plate"]
    d = M.new("LK_BackPlate")
    d.use_nodes = True
    p = d.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value, p["Metallic"].default_value, p["Roughness"].default_value = (.028, .031, .036, 1), .85, .42
    o.data.materials[0] = d


def poser():
    S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
    paths = json.loads(S["paths"])
    for n, p in paths.items():
        p["name"] = n
    glows = [m for m in M if m.name.startswith("LK_G_")]
    rig = O["RIG"]
    texas, line = M["LK_Recess"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], None
    calm(M)
    line = M["LK_Signal"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]

    def pose(T, state=None):
        s = T if state is None else state
        for n, p in paths.items():
            h = head_of(p, s)
            M["LK_P_" + n].node_tree.nodes["head"].outputs[0].default_value = h
            L, li = p["acc"][-1], O["spill_" + n]
            on = 0 < h
            i = max(0, next((k for k, a in enumerate(p["acc"]) if a >= min(h, L)), 1) - 1)
            a, b = p["pts"][i], p["pts"][i + 1]
            u = clamp((min(h, L) - p["acc"][i]) / (p["acc"][i + 1] - p["acc"][i]))
            li.location = (mix(a[0], b[0], u), mix(a[1], b[1], u), p["z"] + 3)
            li.data.energy = (170 if h < L else 170 * (.25 + .75 * math.exp(-(h - L) * .3))) if on else 0
        for m in glows:
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2 * glow_at(m.name[5:], s)
        for k, (x, z, w, h) in enumerate(PORTS):
            li = O[f"spill_p{k}"]
            li.location, li.data.energy = (x, 139.6, z + (0 if k == 0 else 1.45)), 190 * glow_at(f"p{k}", s)
        for n, at, k in (("power", (172, 40, 9), 0), ("caps", (222, 60, 9), 3)):
            O["spill_" + n].location, O["spill_" + n].data.energy = at, 900 * glow_at(f"w{k}", s)
        here = ss(20.6, 21.6, s)
        texas.default_value = .012 + .023 * here + .10 * here * math.exp(-max(0, s - 21.6) * 1.2)
        line.default_value = 1. + 1.6 * here + 5 * here * math.exp(-max(0, s - 21.6) * 1.2)
        O["ledge"].hide_render = not 39.6 < T < T_CUT
        O["DSP-002__cable_panel_right"].hide_render = T > 39.6      # its long run would hide the ports and the driver boards
        for n in ("stick_body", "stick_shaft", "stick_board"):
            O["DSP-002__" + n].hide_render = 39.6 < T < T_CUT
        front = ss(40.4, 42.6, T) * (T < T_CUT)                          # the ports are lit from the camera's side
        *v, fov, size = (cam1 if T < T_CUT else cam2)(T)
        p, q = Vector(v[:3]), Vector(v[3:])
        rig.location = (q.x, q.y, 0)
        rig.rotation_euler = (0, 0, math.atan2(q.y - p.y, q.x - p.x) - math.pi / 2)
        rig.scale = (size,) * 3
        dim = mix(.72, 1, ss(7.6, 11, T)) * mix(1, .62, ss(27, 28.6, T) * (1 - ss(36.2, 38, T)))       # the contract is read beside the chip
        for o in rig.children:
            o.data.energy = o["watts"] * size ** 2 * dim * (mix(1, 15, front) if o.name == "rig_fill" else mix(1, .25, front) if o.name == "rig_key" else 1)
        return p, q, fov
    return pose


def port_places(T, aspect=16 / 9):
    *v, fov, _ = cam1(T)
    p, q = Vector(v[:3]), Vector(v[3:])
    f = (q - p).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u, k = r.cross(f), math.tan(math.radians(fov) / 2)
    out = []
    for x, *_ in PORTS:
        d = Vector((x, 143.5, -9.5)) - p
        out += [round(.5 + d.dot(r) / d.dot(f) / k / aspect / 2, 4), round(.5 - d.dot(u) / d.dot(f) / k / 2, 4)]
    return out


def render(out, todo, view, exr=False):
    S = bpy.context.scene
    for i in todo:
        a = time.time()
        aim(*view(i / FPS))
        bpy.ops.render.render()
        save(out / f"f_{i:05}", exr)
        print(f"PICTURE {i} T={i / FPS:.2f} {time.time() - a:.1f}s", flush=True)


# ================================================================ the monitor's layers close, its screen lights up
def stack(out, todo, w, h, samples):
    G = {"__name__": "look", "__file__": str(HERE / "monitor_look_v001.py")}
    keep = sys.argv[:]
    sys.argv = ["x", "--", "unused.png", "10", "10", "1"]
    exec(compile(look_source("# ------------------------------------------------------------------ mesh helpers"), "look", "exec"), G)
    sys.argv = keep
    O, M = bpy.data.objects, bpy.data.materials
    root = O["DSP-002__root"]
    root.rotation_euler = (0, math.pi / 2, 0)
    for o in O:
        o.hide_render = o.hide_viewport = False
    O["DSP-002__glass_border"].hide_render = False
    me = bpy.data.meshes.new("screen")
    a, b = 393.75 / 2, 350
    me.from_pydata([(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for d, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        d.uv = c
    m = M.new("screen")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    new = lambda k: N.new("ShaderNode" + k)
    img, e, o_, sep, tc, less, val, mul = new("TexImage"), new("Emission"), new("OutputMaterial"), new("SeparateXYZ"), new("TexCoord"), new("Math"), new("Value"), new("Math")
    img.image, img.extension = bpy.data.images.load(str(out / "wall_out.exr")), "EXTEND"
    val.name = "row"
    less.operation, mul.operation = "GREATER_THAN", "MULTIPLY"
    L.new(tc.outputs["UV"], sep.inputs[0]), L.new(sep.outputs[1], less.inputs[0]), L.new(val.outputs[0], less.inputs[1])
    edge, sub, ex, k = new("Math"), new("Math"), new("Math"), new("Math")                 # the row being written is bright
    sub.operation, k.operation, ex.operation, edge.operation = "SUBTRACT", "MULTIPLY", "EXPONENT", "MULTIPLY_ADD"
    L.new(sep.outputs[1], sub.inputs[0]), L.new(val.outputs[0], sub.inputs[1]), L.new(sub.outputs[0], k.inputs[0])
    k.inputs[1].default_value = -45
    L.new(k.outputs[0], ex.inputs[0]), L.new(ex.outputs[0], edge.inputs[0])
    edge.inputs[1].default_value, edge.inputs[2].default_value = 5, 1
    L.new(less.outputs[0], mul.inputs[0]), L.new(edge.outputs[0], mul.inputs[1])
    L.new(img.outputs[0], e.inputs[0]), L.new(mul.outputs[0], e.inputs[1])
    add_, line, mul2 = new("AddShader"), new("Emission"), new("Math")
    line.inputs[0].default_value, mul2.operation, mul2.inputs[1].default_value = (1, .3, .03, 1), "MULTIPLY", 0
    mul2.name = "line"
    far = new("Math")
    far.operation = "MULTIPLY"
    L.new(less.outputs[0], far.inputs[0]), L.new(ex.outputs[0], far.inputs[1]), L.new(far.outputs[0], mul2.inputs[0]), L.new(mul2.outputs[0], line.inputs[1])
    L.new(e.outputs[0], add_.inputs[0]), L.new(line.outputs[0], add_.inputs[1]), L.new(add_.outputs[0], o_.inputs[0])
    me.materials.append(m)
    scr = O.new("screen", me)
    G["COL"].objects.link(scr)
    for name, at, sx, sy, watts, col in (("key", (-900, -300, 1100), 900, 500, 2.2e7, (.92, .96, 1)), ("side", (-1500, 100, 100), 500, 900, 1.5e7, (.55, .74, 1)), ("rim", (1000, 300, 500), 200, 1100, 2.4e7, (.16, .42, 1)),
                                          ("rim2", (-700, 1100, 200), 300, 1100, 2.6e7, (.3, .55, 1)), ("low", (-600, -700, -900), 900, 300, 8e6, (1, .62, .30))):
        li = bpy.data.lights.new(name, "AREA")
        li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx, sy, watts, col
        o = O.new(name, li)
        G["COL"].objects.link(o)
        o.location, o.rotation_euler, o.visible_camera = at, (-Vector(at)).to_track_quat("-Z", "Y").to_euler(), False
    S = bpy.context.scene
    W_ = S.world = bpy.data.worlds.new("LK")
    W_.use_nodes = True
    W_.node_tree.nodes["Background"].inputs[0].default_value, W_.node_tree.nodes["Background"].inputs[1].default_value = (.010, .014, .022, 1), .3
    S.camera = O.new("CAM", bpy.data.cameras.new("CAM"))
    G["COL"].objects.link(S.camera)
    setup(w, h, samples)

    watts_ = {n: O[n].data.energy for n in ("key", "side", "low")}

    def view(T):
        root["apart"] = 1 - ss(72.1, 75.6, T)
        root.update_tag()
        scr.location.y = -14.16 - 200 * root["apart"]
        r = 1 - 1.12 * ss(73, 76.4, T)
        N["row"].outputs[0].default_value = r
        N["line"].inputs[1].default_value = 6 * (1 - ss(75.6, 76.6, T))
        for n in ("key", "side", "low"):                                 # they show the layers, then leave the picture to the screen
            O[n].hide_render = T > 78.6
            O[n].data.energy = watts_[n] * (1 - ss(76, 78.6, T))
        *v, fov = CAM3(T)
        return v[:3], v[3:], fov, .35
    render(out, todo, view)


# ================================================================ between the pixels: the field of the first film, now with the board's picture
def pixels(out, todo, w, h, samples):
    F = {"__name__": "film07", "__file__": str(HERE / "film07_v002.py")}
    s = (HERE / "film07_v002.py").read_text(encoding="utf-8")
    s = s[:s.rindex("\nmain()")]
    exec(compile(s, "film07_v002", "exec"), F)
    F["studio"]("pixels")
    field = F["pixel_field"](out / "wall_in.exr")
    WP, FWD, w3 = F["WP"], F["FWD"], F["w3"]
    far = 100.
    half = far * math.tan(math.radians(STORY["wall"]["fov"]) / 2)
    m = bpy.data.materials.new("back")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    img, e, o_ = N.new("ShaderNodeTexImage"), N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    img.image = bpy.data.images.load(str(out / "wall_in.exr"), check_existing=True)
    L.new(img.outputs[0], e.inputs[0]), L.new(e.outputs[0], o_.inputs[0])
    me = bpy.data.meshes.new("back")
    a = half * 9 / 16
    me.from_pydata([(-a, -half, 0), (a, -half, 0), (a, half, 0), (-a, half, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for d, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        d.uv = c
    me.materials.append(m)
    o = bpy.data.objects.new("back", me)
    bpy.context.scene.collection.objects.link(o)
    q = w3(WP + FWD * far) - w3(WP)
    o.matrix_world = Matrix.Translation(w3(WP) + q) @ q.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    F["K"].setup(w, h, samples)
    F["bloom"]()
    S = bpy.context.scene
    S.view_settings.look = "AgX - Medium High Contrast"
    S.cycles.transparent_max_bounces, S.cycles.sample_clamp_indirect = 24, .6
    for i in todo:
        a = time.time()
        T = i / FPS
        view, *cam = F["view_at"](T, warp(T))
        F["aim"](view, *cam)
        bpy.ops.render.render()
        save(out / f"f_{i:05}")
        print(f"PICTURE {i} T={T:.2f} {view} {time.time() - a:.1f}s", flush=True)


# ================================================================
if MODE == "build":
    build()
elif MODE == "anchors":
    step = 1
    Path(A[1]).write_text(json.dumps({str(i): port_places(i / FPS) for i in range(math.ceil(42 * FPS), math.floor(T_CUT * FPS) + 1, step)}, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print("ANCHORS", port_places(47))
else:
    OUT = Path(A[1])
    OUT.mkdir(parents=True, exist_ok=True)
    if MODE == "wall":
        bpy.ops.wm.open_mainfile(filepath=str(WORLD))
        h = int(A[3])
        setup(round(h * 9 / 16), h, int(A[4]))
        pose = poser()
        for name in A[2].split(","):
            p, q, _ = pose(7.0, None if name == "in" else 71)
            aim(p, q, STORY["wall"]["fov"], .3)
            bpy.ops.render.render()
            save(OUT / f"wall_{name}", True)
            print("WALL", name, flush=True)
    else:
        a, b = dict(world=(T_IN, STACK), stack=(STACK, T_DESK), pixels=(T_PIX, T_IN))[MODE]
        W, H, N_ = map(int, A[3:6])
        todo = [i for i in frames(A[2], a, b) if not (OUT / f"f_{i:05}.png").exists()]
        if MODE == "world":
            bpy.ops.wm.open_mainfile(filepath=str(WORLD))
            setup(W, H, N_)
            pose = poser()
            render(OUT, todo, pose)
        else:
            dict(stack=stack, pixels=pixels)[MODE](OUT, todo, W, H, N_)
    print("DONE", flush=True)
