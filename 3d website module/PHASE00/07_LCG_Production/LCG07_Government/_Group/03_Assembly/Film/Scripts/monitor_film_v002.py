"""LCG07 film, the world within is the inside of the upright monitor. v002 (owner, 2026-12-27): a plain zoom in while
a light uncovers the parts, the map of Texas is drawn when the light reaches the chip, and the last step shows the
whole monitor coming apart. Same story times and text (story.json). 1 unit = 1 mm.
Opens World/LCG07_monitor_world_v001.blend (made by monitor_film_v001.py build) and never saves it.
  blender -b --factory-startup --python-exit-code 3 -P monitor_film_v002.py -- reveal OUT FRAMES H SAMPLES     T 0 to 5, what the monitor shows on the desk (wall_#####)
  ... -- wall    OUT out H SAMPLES              the picture on the monitor at the end
  ... -- world   OUT FRAMES W H SAMPLES         T 5 to 71.8, board, chip, ports, delivery
  ... -- explode OUT FRAMES W H SAMPLES         T 71.8 to 80.4, back from the power board, apart, together, screen on
FRAMES: all/STEP, all/STEP/FROM/TO (story seconds), story seconds 9,14.5,30, or i:120,123. Pictures already there are kept.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from monitor_zoom import JOIN, Zoom
A = sys.argv[sys.argv.index("--") + 1:]
MODE = A[0]
WORLD = HERE.parent / "World/LCG07_monitor_world_v001.blend"
SITE = Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG07-Government\story\story.json")
STORY = json.loads(SITE.read_text(encoding="utf-8"))
FPS, TOTAL, STACK = 15, 1320, 71.8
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


T_CUT, T_DESK = when(29.8), when(44.3)
CLOSE = STORY["wall"]["closeFov"]
# T, camera x y z, looks at x y z, vertical angle, size of the light rig
CAM1 = [
    (JOIN - 1, 0, -139, 199, 0, 60, 0, CLOSE, 3.2), (JOIN, 0, -130, 190, 0, 60, 0, CLOSE, 3.2), (9.6, 6, -44, 84, 6, 46, 0, 27, 1.9), (12.6, 20, -10, 23, 0, 31, 0, 36, 1.1), (15.4, -14, -5, 15, -18, 32, 0, 38, 1),
    (18.2, -35, 4, 17, -19, 45, 1, 38, 1), (20.8, -30, 9, 20, -12, 54, 1, 37, 1), (23, -25, 13, 21, -9, 58, 1, 36, 1), (26.2, -23.5, 14.5, 21, -8, 58.4, 1, 36, 1),
    (28.6, 9, 11, 27, 15, 60, 0, 37, 1), (36.2, 11, 14.5, 26, 15.6, 61, 0, 37, 1), (38.6, 34, 62, 32, 24, 122, 2, 42, 1.2), (40.2, 78, 118, 38, 38, 137, 2, 44, 1.4),
    (41.6, 86, 196, 34, 24, 143, 0, 42, 1.6), (43.4, 10, 264, 24, 7.5, 143, -7, 37, 1.8), (52.6, 6, 258, 22, 7.5, 143, -7, 37, 1.8), (54.6, 5, 256, 22, 7.5, 143, -7, 37, 1.8)]
CAM2 = [
    (52.8, -26, -250, 330, -44, 66, 0, 43, 4.6), (56.8, -100, -150, 235, -92, 78, 0, 42, 3.4), (60, -212, 24, 50, -190, 97, 0, 37, 1.3), (63.4, -203, 34, 45, -190, 101, 0, 37, 1.3),
    (64.7, -232, 205, 25, -164, 190, -9, 40, 1.1), (66.3, 0, 205, 25, 70, 190, -9, 40, 1.1), (67.5, 88, 128, 56, 160, 98, -2, 41, 1.5),
    (68.7, 104, 4, 62, 166, 62, 3, 40, 1.6), (71.8, 118, -18, 54, 172, 55, 3, 40, 1.6)]
cam1, cam2 = track(CAM1), track(CAM2)
PORTS = [(55, 5.7, 13.4, 12.0), (20, 1.8, 15.0, 4.6), (-10, 1.8, 14.0, 4.6), (-40, 1.8, 14.0, 4.6)]     # x, height, width, height of the mouth; left to right as the camera sees them
HT = STORY["ht"]


def frames(spec, a, b):
    if spec.startswith("all/"):
        n, *part = [float(v) for v in spec[4:].split("/")]
        a, b = (max(a, part[0]), min(b, part[1])) if part else (a, b)
        return [i for i in range(0, TOTAL, int(n)) if a <= i / FPS < b]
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


def open_at(name, T):                                            # the parts come out of the dark, their edges first
    return mix(.4, 1, ss(1.5, 6.5, T)) if name == "rig_rim" else mix(.17, 1, ss(2.6, 8, T))


def maths(m):                                                    # short way to write a formula in a material
    N, L = m.node_tree.nodes, m.node_tree.links

    def op(kind, x, y=None):
        n = N.new("ShaderNodeMath")
        n.operation = kind
        for k, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            elif v is not None:
                L.new(v, n.inputs[k])
        return n.outputs[0]
    return op


def scanner():                                                   # the light that passes over the parts during the zoom
    li = bpy.data.lights.new("scan", "AREA")
    li.shape, li.size, li.size_y, li.color, li.spread = "RECTANGLE", 520, 16, (.86, .93, 1), math.radians(95)
    o = bpy.data.objects.new("scan", li)
    bpy.context.scene.collection.objects.link(o)
    o.visible_camera = False

    def at(T):
        o.location = (0, mix(-190, 175, ss(.3, 5.4, T)), 85)
        li.energy = 95000 * ss(.3, 1.6, T) * (1 - ss(4.4, 7, T))
    return at


def cover():                                                     # a plain lid on the chip: the light crosses it and leaves the map of Texas behind
    top = next(o for o in bpy.data.objects if o.name.startswith("lid_top"))
    a, cu = top.data, bpy.data.curves.new("cover", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = "2D", "BOTH", a.extrude, a.bevel_depth, 2, a.offset
    s = cu.splines.new("POLY")
    s.points.add(len(a.splines[0].points) - 1)
    for p, q in zip(s.points, a.splines[0].points):
        p.co = q.co
    s.use_cyclic_u = True
    o = bpy.data.objects.new("cover", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = top.location + Vector((0, 0, .004))
    m = bpy.data.materials["LK_Lid"].copy()
    cu.materials.append(m)
    N, L, op = m.node_tree.nodes, m.node_tree.links, maths(m)
    new = lambda k: N.new("ShaderNode" + k)
    geo, sep, head, noise = new("NewGeometry"), new("SeparateXYZ"), new("Value"), new("TexNoise")
    noise.inputs["Scale"].default_value = .8
    L.new(geo.outputs["Position"], sep.inputs[0]), L.new(geo.outputs["Position"], noise.inputs["Vector"])
    d = op("SUBTRACT", op("ADD", sep.outputs[1], op("MULTIPLY", noise.outputs[0], 1.6)), head.outputs[0])     # > 0: not reached yet
    wait = op("GREATER_THAN", d, 0.)
    bsdf, out = N["Principled BSDF"], next(n for n in N if n.type == "OUTPUT_MATERIAL")
    bsdf.inputs["Emission Color"].default_value = (1, .27, .02, 1)
    L.new(op("MULTIPLY", op("MULTIPLY", op("EXPONENT", op("MULTIPLY", d, -2.6)), wait), 5.), bsdf.inputs["Emission Strength"])
    clear, blend = new("BsdfTransparent"), new("MixShader")
    L.new(wait, blend.inputs[0]), L.new(clear.outputs[0], blend.inputs[1]), L.new(bsdf.outputs[0], blend.inputs[2]), L.new(blend.outputs[0], out.inputs[0])

    def at(T):
        o.hide_render = T > 22.4
        head.outputs[0].default_value = mix(46, 77, clamp((T - 20.7) / 1.5))
    return at


def poser():
    S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
    paths = json.loads(S["paths"])
    for n, p in paths.items():
        p["name"] = n
    glows = [m for m in M if m.name.startswith("LK_G_")]
    rig = O["RIG"]
    texas, line = M["LK_Recess"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], None
    calm(M)
    lid, scan = cover(), scanner()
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
        here = ss(20.9, 22.1, s)
        texas.default_value = .012 + .023 * here + .10 * here * math.exp(-max(0, s - 22.1) * 1.2)
        line.default_value = 1. + 1.6 * here + 5 * here * math.exp(-max(0, s - 22.1) * 1.2)
        lid(s), scan(s)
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
            o.data.energy = o["watts"] * size ** 2 * dim * open_at(o.name, s) * (mix(1, 15, front) if o.name == "rig_fill" else mix(1, .25, front) if o.name == "rig_key" else 1)
        return p, q, fov
    return pose


def render(out, todo, view, exr=False):
    S = bpy.context.scene
    for i in todo:
        a = time.time()
        aim(*view(i / FPS))
        bpy.ops.render.render()
        save(out / f"f_{i:05}", exr)
        print(f"PICTURE {i} T={i / FPS:.2f} {time.time() - a:.1f}s", flush=True)


# ================================================================ the whole monitor comes apart
# where each layer stands when apart, mm behind the board plane
APART = dict(L01_glass=-430, L02_panel=-330, L05_frame=-225, L03_graphite=-120, L04_heat=0, L06_source=95, L07_main=190, L08_ports=190, L09_tcon=190, L10_power=190, L11_sound=95,
             L12_mount=390, L13_light=490, L14_shell=640, L15_ring=780)
REAR = ("L12", "L13", "L14", "L15")
GONE = ("soc_", "main_heatsink", "heatsink", "main_small", "main_leads", "traces_", "print_", "tcon_small", "power_small", "source_small", "cable_light", "cable_joystick")
flat = lambda X, Y, Z: Vector((-Z, -X, Y))                       # monitor standing upright (X right, Y back, Z up) -> this set


def screen(out, layer):                                          # the picture on the glass, written row by row
    me = bpy.data.meshes.new("screen")
    a, b, z = 393.75 / 2, 350, -14.16
    me.from_pydata([flat(-a, z, -b), flat(a, z, -b), flat(a, z, b), flat(-a, z, b)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for d, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        d.uv = c
    m = bpy.data.materials.new("screen")
    m.use_nodes = True
    N, L, op = m.node_tree.nodes, m.node_tree.links, maths(m)
    N.clear()
    new = lambda k: N.new("ShaderNode" + k)
    img, e, o_, sep, tc, row, line, gold, both = (new(k) for k in ("TexImage", "Emission", "OutputMaterial", "SeparateXYZ", "TexCoord", "Value", "Value", "Emission", "AddShader"))
    img.image, img.extension = bpy.data.images.load(str(out / "wall_out.exr")), "EXTEND"
    L.new(tc.outputs["UV"], sep.inputs[0])
    y = sep.outputs[1]
    lit = op("GREATER_THAN", y, row.outputs[0])
    edge = op("EXPONENT", op("MULTIPLY", op("SUBTRACT", y, row.outputs[0]), -45.))
    L.new(img.outputs[0], e.inputs[0]), L.new(op("MULTIPLY", lit, op("ADD", op("MULTIPLY", edge, 5.), 1.)), e.inputs[1])
    gold.inputs[0].default_value = (1, .3, .03, 1)
    L.new(op("MULTIPLY", op("MULTIPLY", lit, edge), line.outputs[0]), gold.inputs[1])
    L.new(e.outputs[0], both.inputs[0]), L.new(gold.outputs[0], both.inputs[1]), L.new(both.outputs[0], o_.inputs[0])
    me.materials.append(m)
    o = bpy.data.objects.new("screen", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.matrix_parent_inverse = layer, layer.matrix_world.inverted()
    return row.outputs[0], line.outputs[0]


def explode(out, todo):
    S, O = bpy.context.scene, bpy.data.objects
    pose = poser()
    layers = {n: O["DSP-002__" + n] for n in APART}
    for e in layers.values():
        e.animation_data_clear()
    bpy.context.view_layer.update()
    for o in list(O):                                            # the added detail belongs to the board it stands on
        if o.parent or o.type in ("EMPTY", "LIGHT", "CAMERA") or o.name == "ledge":
            continue
        c = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
        n = "L08_ports" if o.name.startswith(("glow_p", "plate_screws")) else "L06_source" if c.y > 165 else "L09_tcon" if c.x < -108 else "L10_power" if c.x > 108 else "L07_main"
        w = o.matrix_world.copy()
        o.parent, o.matrix_parent_inverse, o.matrix_basis = layers[n], layers[n].matrix_world.inverted(), w
    spill = {o.name: "L06_source" if o.name[6] == "d" else "L07_main" for o in O if o.name.startswith("spill_")}
    rear = []
    for o in O:
        if o.name.startswith("DSP-002__") and o.type == "MESH" and not o.name[9:].startswith(GONE):
            o.hide_render = o.hide_viewport = False
            if o.parent and o.parent.name[9:12] in REAR:
                rear.append(o)
    row, line = screen(out, layers["L02_panel"])
    lamps = []
    for name, at, sx, sy, watts, col in (("key", (500, 1700, 1100), 900, 500, 4.2e7, (.92, .96, 1)), ("side", (1500, -300, 200), 400, 1100, 1.5e7, (.55, .74, 1)), ("rim", (-1100, 500, 300), 250, 1100, 2.2e7, (.16, .42, 1)),
                                          ("front", (900, -1300, 500), 700, 900, 1.3e7, (.7, .82, 1)), ("low", (500, 700, -950), 900, 300, 5e6, (1, .62, .30))):
        li = bpy.data.lights.new("x_" + name, "AREA")
        li.shape, li.size, li.size_y, li.color = "RECTANGLE", sx, sy, col
        o = O.new("x_" + name, li)
        S.collection.objects.link(o)
        o.location = flat(*at)
        o.rotation_euler, o.visible_camera = (-o.location).to_track_quat("-Z", "Y").to_euler(), False
        lamps.append((o, watts))
    p0, q0, fov0 = pose(STACK)
    # T, turn round the upright axis (0 = from behind, 180 = in front), height, distance, looks at (mm behind the plane), lens, place in the picture
    orbit = track([(71.8, 34, 300, 1700, 120, 33, -.15), (74.2, 40, 290, 1980, 120, 33, -.185), (75.6, 44, 280, 1980, 120, 33, -.185), (78, 122, 140, 1450, 0, 32, -.05), (T_DESK, 180, 0, 413.4, -14.6, 30, 0)])

    def view(T):
        pose(T, min(T, 75.5))
        go = ss(71.9, 73.9, T) * (1 - ss(75.6, 78.2, T))
        come = ss(72.3, 74.2, T)
        shift = {n: z * go if T > 75 or not n.startswith(REAR) else mix(z + 1500, z * go, come) for n, z in APART.items()}
        for n, z in shift.items():
            layers[n].location.y = z / 1000
        for n, l in spill.items():
            O[n].location.z += shift[l]
            O[n].data.energy *= 1 - .6 * ss(75.6, 78, T)
        for o in rear:
            o.hide_render = T < 72.3
        O["DSP-002__cable_panel_right"].hide_render = go > .02   # it joins two layers
        big = ss(71.8, 73.2, T)
        for o in O["RIG"].children:
            o.data.energy *= 1 - big
        for o, w in lamps:
            o.data.energy = w * big * (1 - ss(77.6, 80, T))
        row.default_value = 1 - 1.12 * ss(76.4, 79.4, T)
        line.default_value = 6 * (1 - ss(78.8, 79.8, T))
        a, up, far, mid, fov, side = orbit(T)
        a, q = math.radians(a), flat(0, mid, 0)
        p, k = q + flat(math.sin(a) * far, math.cos(a) * far, up), ss(71.8, 74, T)
        return p0.lerp(p, k), q0.lerp(q, k), mix(fov0, fov, k), mix(1, .3, k), Vector((0, 0, 1)).slerp(Vector((-1, 0, 0)), k), side * k
    for i in todo:
        t = time.time()
        p, q, fov, sharp, head, side = view(i / FPS)
        aim(p, q, fov, sharp)
        f = (q - p).normalized()
        r = f.cross(head).normalized()
        S.camera.rotation_euler = Matrix((r, r.cross(f), -f)).transposed().to_euler()
        S.camera.data.shift_x = side
        bpy.ops.render.render()
        save(out / f"f_{i:05}")
        print(f"PICTURE {i} T={i / FPS:.2f} {time.time() - t:.1f}s", flush=True)


# ================================================================
OUT = Path(A[1])
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(WORLD))
if MODE == "wall":
    h = int(A[3])
    setup(round(h * 9 / 16), h, int(A[4]))
    aim(*poser()(JOIN, 71)[:2], STORY["wall"]["fov"], .3)
    bpy.ops.render.render()
    save(OUT / "wall_out", True)
elif MODE == "reveal":
    zoom, h = Zoom(STORY), int(A[3])
    S = setup(100, 100, int(A[4]))
    pose = poser()
    tall = math.tan(math.radians(STORY["wall"]["fov"]) / 2)
    for i in frames(A[2], 0, JOIN):
        if (OUT / f"wall_{i:05}.png").exists():
            continue
        t, (v, u) = time.time(), zoom.part(i / FPS)
        S.render.resolution_x, S.render.resolution_y = round(h * 9 / 16 * u / v), h
        p, q, _ = pose(JOIN, i / FPS)
        aim(p, q, math.degrees(2 * math.atan(tall * v)), .3)
        bpy.ops.render.render()
        save(OUT / f"wall_{i:05}")
        print(f"PICTURE wall {i} {time.time() - t:.1f}s", flush=True)
else:
    a, b = dict(world=(JOIN, STACK), explode=(STACK, T_DESK))[MODE]
    todo = [i for i in frames(A[2], a, b) if not (OUT / f"f_{i:05}.png").exists()]
    setup(*map(int, A[3:6]))
    explode(OUT, todo) if MODE == "explode" else render(OUT, todo, poser())
print("DONE", flush=True)
