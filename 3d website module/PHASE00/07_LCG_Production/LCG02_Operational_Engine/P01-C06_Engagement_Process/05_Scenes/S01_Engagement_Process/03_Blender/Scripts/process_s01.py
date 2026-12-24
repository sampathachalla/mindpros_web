"""LCG02_P01-C06_S01 Engagement process (story approved by the owner from the moving sketch, 2026-12-23).
The cooling loop is put together. Discover: the pump stands alone, warm, with two open fittings; the radiator slides in behind it. Design: three
fans are set on the radiator one by one and screwed on. Deliver: two hoses click in, one after the other, warm coolant runs behind the first
click. Improve: the coolant completes the loop, the fans start one after another and the warm light turns blue.
  blender -b --factory-startup -P process_s01.py -- --check            clearance, movement per picture, framing and light (loads only this scene's parts)
  blender -b --factory-startup -P process_s01.py -- --points DIR [N]   point drawings (no rendering); --all-points also loads the scene before
  blender -b --factory-startup -P process_s01.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P process_s01.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of Engagement model (engagement_s01_v002.py at t = 1). All distances in mm from the processor seat.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG02_Operational_Engine"
sys.path[:0] = [L + r"\P01-C02_Connected_Delivery_System\05_Scenes\S01_Connected_Delivery_System\03_Blender\Scripts",
                L + r"\P03-C03_Engagement_Model\05_Scenes\S01_Engagement_Model\03_Blender\Scripts"]
import delivery_s01_v002 as D
import engagement_s01_v002 as E

V1, K, H, B, ease, mix, core_points = D.V1, D.K, D.H, D.B, D.ease, D.mix, D.core_points
COUNT = 240
RC = Vector((-90, 140, 122))                # middle of the radiator: behind the pump, clear above the hoses
END = RC.x + 196                            # its right end; the two fittings stand on top, 11 mm inside
FIT_X, FIT_Z = RC.x + 185, RC.z + 67
FITTING = {"HOSE1": (-17, RC.y + 2.0), "HOSE2": (17, RC.y - 11.5)}      # x at the pump (1 = out, 2 = back in), y at the radiator
FAN_X = [RC.x + y for y in (-113.5, 8.5, 130.5)]
FAN_Y = RC.y - 29.9
HOLE = 52.5
FAN_IN = (.395, .452, .505)                 # the moment each fan is screwed tight
FAN_ENTER = ((.293, .368), (.347, .425), (.402, .478))
HOSE_IN = {"HOSE1": .612, "HOSE2": .702}
HOSE_ENTER = {"HOSE1": (.538, .597), "HOSE2": (.630, .687)}
FLOW = {"HOSE1": (.622, .685), "HOSE2": (.760, .822)}
RAD_ENTER, RAD_LOCK = (.136, .280), .302
START = (.770, .805, .840)                  # the fans start
COOL = (.77, .90)
AMBER = (1, .26, .02)
PHONE_UP = -.17                             # phones: the picture sits this much higher, the text is below; .03 more once the board is gone
OFF = 26                                    # a hose end stands this far off its fitting before it is pushed on
SIDES = 20
# t, aim, distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *E.KEYS[-1][1:]),
    (0.13, (14, 14, 20), 830, 24, 57, 72, -.18, (0, 10, 36), 14, .66),         # Discover: the pump alone, its fittings open
    (0.19, (-10, 34, 40), 1040, 17, 53, 72, -.187, (0, 20, 36), 14, .68),
    (0.31, (-55, 90, 92), 1710, 11, 31, 72, -.197, (-60, 100, 100), 16, .74),
    (0.44, (-57, 92, 98), 1750, 6, 28, 72, -.197, (-60, 98, 110), 16, .74),    # Design: the fans
    (0.53, (-56, 94, 100), 1740, 3, 28, 72, -.197, (-40, 98, 110), 16, .74),
    (0.63, (-54, 96, 104), 1715, 0, 29, 72, -.197, (40, 110, 110), 16, .73),   # Deliver: the hoses
    (0.74, (-54, 96, 104), 1720, -3, 28, 72, -.197, (40, 110, 110), 16, .73),
    (0.90, (-56, 94, 102), 1760, -7, 25, 72, -.197, (-50, 98, 110), 16, .74),  # Improve: the loop runs
    (1.00, (-56, 94, 102), 1780, -8, 24, 72, -.197, (-50, 98, 110), 16, .74),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
RADIATOR = K.HW + r"\HW-008_Liquid_Cooling\04_Blender\HW-008_radiator_v008.blend"
FAN = K.HW + r"\HW-007_Cooling_Fans\04_Blender\HW-007_v002.blend"
PUMP = "HW-008_pump"
NEW = {}                                    # every part of this scene: name -> (object, rest matrix)


# ---- the parts ----
def bring(file, names, place_at, P):
    with bpy.data.libraries.load(file, link=True) as (_s, dst):
        dst.objects = list(names)
    col = bpy.context.scene.collection
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()
    base = [(o, o.matrix_world.copy()) for o in dst.objects]
    for o, m in base:
        col.objects.unlink(o)
        for key, w in place_at.items():
            c = o.copy()
            c.parent = None
            c.matrix_world = w @ m
            col.objects.link(c)
            P[key + "__" + o.name.split("__")[1]] = (c, c.matrix_world.copy())


def frame(x, y, z, at):
    """Matrix that lays the part's own x, y, z along the given directions, with its middle at a place in mm."""
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = K.SEAT + Vector(at) / 1000
    return m


def hose_line(n, pump_out=0.0, rad_out=0.0):
    """Centre line of a hose, mm: out of the pump, under the radiator, round its right end and down onto its fitting."""
    x0, y1 = FITTING[n]
    z0, far, top = 23.2, (167 if n == "HOSE1" else 160), (254 if n == "HOSE1" else 249)
    a, b = Vector((x0, 46.6, z0)), Vector((FIT_X, y1, FIT_Z + .1))
    pts = [a, Vector((x0, y1, z0)), Vector((far, y1, z0)), Vector((far, y1, top)), Vector((FIT_X, y1, top)), b]
    line = [a]
    for i in range(1, len(pts) - 1):                          # round corners
        p, u, v = pts[i], (pts[i - 1] - pts[i]).normalized(), (pts[i + 1] - pts[i]).normalized()
        r = (far - FIT_X) / 2 - .5 if i > 2 else 46.0
        s, e, c = p + u * r, p + v * r, p + (u + v) * r
        line += [c + (e - c) * math.sin(k * math.pi / 32) + (s - c) * math.cos(k * math.pi / 32) for k in range(17)]
    line.append(b)
    q = np.array([v[:] for v in line])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, d[-1], int(d[-1] / 2.5))
    q = np.stack([np.interp(u, d, q[:, i]) for i in range(3)], axis=1)
    w = np.clip((np.minimum(u, d[-1] - u) - 14) / 20, 0, 1)[:, None]
    for _ in range(60):                                       # evens out the change of curvature; the first and last 14 mm stay straight
        s = q.copy()
        s[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        q = q * (1 - w) + s * w

    def fall(x, reach):
        x = np.clip(x / reach, 0, 1)
        return (1 - x) ** 2 * (1 + 2 * x)
    q[:, 1] += pump_out * fall(u, 85)
    q[:, 2] += rad_out * fall(d[-1] - u, 130)
    return q, u


def hose_mesh(q, u, radius=5.6, collar=10.0):
    """Vertices in mm, faces, share of the way along the hose for every vertex, number of faces of the hose itself (the collars follow)."""
    t = np.gradient(q, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n, rows, V, F, run = np.cross(t[0], (0, 0, 1.0)), [], [], [], []
    a = np.linspace(0, 2 * math.pi, SIDES, endpoint=False)
    for i in range(len(q)):                                   # a frame that does not twist
        n = n - t[i] * n.dot(t[i])
        n /= np.linalg.norm(n)
        rows.append((q[i], t[i], n.copy()))

    def tube(rs, close):
        base = len(run)
        for c, tt, nn, r, k in rs:
            V.append(c + r * (np.outer(np.cos(a), nn) + np.outer(np.sin(a), np.cross(tt, nn))))
            run.extend([k] * SIDES)
        for i in range(len(rs) - 1):
            for j in range(SIDES):
                j2, p, r = (j + 1) % SIDES, base + i * SIDES, base + (i + 1) * SIDES
                F.append((p + j, p + j2, r + j2, r + j))
        if close:
            F.append(tuple(base + j for j in reversed(range(SIDES))))
            F.append(tuple(base + (len(rs) - 1) * SIDES + j for j in range(SIDES)))
    tube([(*r, radius, k / u[-1]) for r, k in zip(rows, u)], False)
    hose_faces = len(F)
    for end, r, s in ((0, rows[0], 1), (1, rows[-1], -1)):     # a collar at each end, slightly wider, with a rounded edge
        rs = [(r[0] + r[1] * s * k, r[1], r[2], w, float(end)) for k, w in ((0, 6.0), (.5, 6.6), (collar - .6, 6.6), (collar, 5.7))]
        tube(rs if end == 0 else rs[::-1], True)
    return np.vstack(V), F, run, hose_faces


def ends(n, t):
    """How far the two ends of a hose stand off: first the pump end is pushed on, then the radiator end clicks."""
    c = HOSE_IN[n]
    return OFF * (1 - ease(c - .032, c - .012, t)), OFF * (1 - ease(c - .018, c, t))


def metal(name, colour, rough):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"].inputs
        b["Base Color"].default_value, b["Metallic"].default_value, b["Roughness"].default_value = (*colour, 1), .85, rough
    return m


def tone(N, k, blue):
    """Blue or warm, by mp_warm of the object."""
    m = N.new("ShaderNodeMix")
    m.data_type = "RGBA"
    k.new(V1.prop(N, "mp_warm"), m.inputs[0])
    c = [i for i in m.inputs if i.type == "RGBA"]
    c[0].default_value, c[1].default_value = tuple(blue), (*AMBER, 1)
    return next(o for o in m.outputs if o.type == "RGBA")


def braid():
    """The approved black braid (colour, gloss, crossing threads of MP_Rad_Hose) laid along these hoses; the coolant light shows between the threads."""
    m = bpy.data.materials.get("MP_Process_Braid")
    if m:
        return m
    m = bpy.data.materials.new("MP_Process_Braid")
    m.use_nodes = True
    N, k, f = m.node_tree.nodes, m.node_tree.links, V1.math_node
    b = N["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (.016, .016, .018, 1), .5
    uv, x = N.new("ShaderNodeUVMap"), N.new("ShaderNodeSeparateXYZ")
    uv.uv_map = "hose"
    k.new(uv.outputs[0], x.inputs[0])
    thread = []
    for s in (1, -1):                                         # 14 threads each way, crossing at 45 degrees
        a = f(N, k, "ADD", f(N, k, "MULTIPLY", x.outputs["Y"], s * 14 * 2 * math.pi), f(N, k, "MULTIPLY", x.outputs["X"], 14 / 35.2 * 2 * math.pi))
        thread.append(f(N, k, "ADD", f(N, k, "MULTIPLY", f(N, k, "SINE", a), .5), .5))
    h = f(N, k, "MULTIPLY", *thread)
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .35, .0002
    k.new(h, bump.inputs["Height"])
    k.new(bump.outputs[0], b["Normal"])
    a = N.new("ShaderNodeAttribute")
    a.attribute_name = "mp_along"
    s = a.outputs["Fac"]
    front = f(N, k, "MULTIPLY", f(N, k, "SUBTRACT", f(N, k, "MULTIPLY", V1.prop(N, "mp_run"), 1.06), s), 18, True)
    wave = f(N, k, "SINE", f(N, k, "SUBTRACT", f(N, k, "MULTIPLY", s, 3 * 2 * math.pi), V1.prop(N, "mp_phase")))
    wave = f(N, k, "SUBTRACT", 1, f(N, k, "MULTIPLY", V1.prop(N, "mp_wave"), f(N, k, "ADD", f(N, k, "MULTIPLY", wave, .5), .5)))
    gap = f(N, k, "ADD", .12, f(N, k, "POWER", f(N, k, "SUBTRACT", 1, h), 6))
    k.new(f(N, k, "MULTIPLY", f(N, k, "MULTIPLY", front, wave), f(N, k, "MULTIPLY", gap, V1.prop(N, "mp_glow"))), b["Emission Strength"])
    k.new(tone(N, k, (*B.CORE, 1)), b["Emission Color"])
    return m


def hose_object(n, P):
    shapes = [hose_mesh(*hose_line(n, *k)) for k in ((0, 0), (OFF, 0), (0, OFF))]
    V, F, run, split = shapes[0]
    _q, u = hose_line(n)
    me = bpy.data.meshes.new("PROCESS_" + n)
    me.from_pydata([K.SEAT + Vector(v) / 1000 for v in V], [], F)
    me.polygons.foreach_set("use_smooth", [len(f) == 4 for f in F])
    me.attributes.new("mp_along", "FLOAT", "POINT").data.foreach_set("value", [r if n == "HOSE1" else 1 - r for r in run])     # hose 2 leads back to the pump
    uv = me.uv_layers.new(name="hose")
    for p in me.polygons:
        seam = p.index < split and p.vertices[1] % SIDES == 0
        for li, vi in zip(p.loop_indices, p.vertices):
            j = vi % SIDES
            uv.data[li].uv = (run[vi] * u[-1], (SIDES if seam and j == 0 else j) / SIDES)
    me.materials.append(braid())
    me.materials.append(metal("MP_Process_Collar", (.02, .02, .022), .32))                 # the values of MP_Rad_Fitting
    for p in me.polygons[split:]:
        p.material_index = 1
    o = bpy.data.objects.new("PROCESS_" + n, me)
    bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name="Basis")
    for name, s in zip(("pump_out", "rad_out"), shapes[1:]):
        b = o.shape_key_add(name=name)
        b.data.foreach_set("co", np.array([(K.SEAT + Vector(v) / 1000)[:] for v in s[0]]).ravel())
        b.value = 0
    o["mp_run"], o["mp_glow"], o["mp_warm"], o["mp_phase"], o["mp_wave"] = 0.0, 0.0, 1.0, 0.0, 0.0
    P[n + "__tube"] = (o, Matrix())


def own(o, change):
    """Own copy of every material of one object, changed."""
    for sl in o.material_slots:
        m = sl.material.copy()
        sl.link, sl.material = "OBJECT", m
        N, k = m.node_tree.nodes, m.node_tree.links
        change(N, k, next(n for n in N if n.type == "BSDF_PRINCIPLED").inputs)


def warmable(N, k, b):
    k.new(tone(N, k, b["Emission Color"].default_value), b["Emission Color"])


def channel_light(N, k, b):
    """Light running through the flat water channels, away from the fittings (right to left)."""
    f = V1.math_node
    d = f(N, k, "DIVIDE", f(N, k, "SUBTRACT", END, V1.place_xyz(N, k)["X"]), 380)
    front = f(N, k, "MULTIPLY", f(N, k, "SUBTRACT", f(N, k, "MULTIPLY", V1.prop(N, "mp_run"), 1.1), d), 14, True)
    k.new(f(N, k, "MULTIPLY", front, V1.prop(N, "mp_glow")), b["Emission Strength"])
    k.new(tone(N, k, (*B.CORE, 1)), b["Emission Color"])


def screw_mesh():
    """M3.5 socket head screw for the 4.2 mm holes of the fan: head at z 0 to 2.4 mm, shaft down to just in front of the radiator tank."""
    bm, n = bmesh.new(), 36
    at = lambda r, a, z: bm.verts.new((r / 1000 * math.cos(a), r / 1000 * math.sin(a), z / 1000))
    v = [at(r, 2 * math.pi * i / n, z) for r, z in ((1.7, -26), (1.7, 0), (3.1, 0), (3.3, .2), (3.3, 2.0), (2.9, 2.4)) for i in range(n)]
    for r in range(5):
        for i in range(n):
            bm.faces.new((v[r * n + i], v[r * n + (i + 1) % n], v[(r + 1) * n + (i + 1) % n], v[(r + 1) * n + i]))
    bm.faces.new(list(reversed(v[:n])))
    x, top = [at(1.45, math.pi / 3 * i, z) for z in (2.4, .8) for i in range(6)], v[-n:]
    for i in range(6):
        i2 = (i + 1) % 6
        bm.faces.new((*[top[(i * 6 + j) % n] for j in range(7)], x[i2], x[i]))
        bm.faces.new((x[i], x[i2], x[6 + i2], x[6 + i]))
    bm.faces.new(x[6:])
    me = bpy.data.meshes.new("PROCESS_screw")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(metal("MP_Process_Screw", (.32, .33, .35), .3))
    return me


def new_parts(P):
    rad = frame((0, 0, 1), (1, 0, 0), (0, 1, 0), RC)          # standing on its long side, fans to the front, fittings on top at the right
    bring(RADIATOR, ["HW-008R__" + n for n in ("end_cap", "fins", "fittings", "rails", "tank", "tubes")], {"RAD": rad}, P)
    fans = {f"FAN{i + 1}": frame((1, 0, 0), (0, 0, 1), (0, -1, 0), (x, FAN_Y, RC.z)) for i, x in enumerate(FAN_X)}
    bring(FAN, ["HW-007__" + n for n in ("frame", "label", "pads", "rotor")], fans, P)
    me = screw_mesh()
    for key, w in fans.items():
        for j in range(4):
            o = bpy.data.objects.new(f"PROCESS_{key}_screw_{j + 1}", me)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = w @ Matrix.Translation(Vector((HOLE * (1 if j % 2 else -1), HOLE * (1 if j > 1 else -1), 12.9)) / 1000)
            P[f"{key}__screw_{j + 1}"] = (o, o.matrix_world.copy())
    for n in FITTING:
        hose_object(n, P)
    return P


# ---- where every part is; each starts just outside the picture and takes its time ----
def rad_offset(t):
    a, b = RAD_ENTER
    return 470 * (1 - max(0, min(1, (t - a) / (b - a)))) ** 1.35, 34 * (1 - ease(.278, RAD_LOCK, t)), 0


def fan_offset(i, t):
    c = FAN_IN[i]
    return 0, -36 * (1 - ease(c - .030, c - .012, t)), D.arrive(t, *FAN_ENTER[i], 420, 0)


def screw_out(i, t):
    return 1 - ease(FAN_IN[i] - .014, FAN_IN[i] + .004, t)


def hose_offset(n, t):
    return D.arrive(t, *HOSE_ENTER[n], 375, 0), 0, 0


def spin(i, t):
    """Degrees turned: slow start, then 13 a picture (blades stand 40 apart, so the direction stays readable)."""
    u = max(0, t - START[i])
    return -(13 * 239) * (u - .05 * (1 - math.exp(-u / .05)))


def moved(n, t):
    up = lambda x, y, z: Matrix.Translation(Vector((x, y, z)) / 1000)
    if n.startswith("RAD"):
        return up(*rad_offset(t))
    if n.startswith("FAN"):
        i = int(n[3]) - 1
        m = up(*fan_offset(i, t))
        if "__screw" in n:
            s, c = screw_out(i, t), NEW[n][1].translation
            return m @ up(0, -15 * s, 0) @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(-720 * s), 4, "Y") @ Matrix.Translation(-c)
        return m
    if n.startswith("HOSE"):
        return up(*hose_offset(n[:5], t))
    return Matrix()


def away(n, t):
    """Not in the picture yet."""
    if n.startswith("RAD"):
        return t < RAD_ENTER[0]
    if n.startswith("FAN"):
        return t < FAN_ENTER[int(n[3]) - 1][0]
    return n.startswith("HOSE") and t < HOSE_ENTER[n[:5]][0]


def place(n, t):
    m = moved(n, t) @ NEW[n][1]
    if n.endswith("__rotor"):
        m = m @ Matrix.Rotation(math.radians(spin(int(n[3]) - 1, t)), 4, "Z")
    return m


def camera(cam, t, kind):
    v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
    d = cam.data
    cam.matrix_world = K.orbit(v[0:3], *v[3:6])
    d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, PHONE_UP - .03 * ease(0, .13, t))
    d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
    d.dof.aperture_fstop = v[11]


# ---- light ----
def cards(col):
    """name, what it lights, place, aim, size, colour, watts, when. No light reaches the pump's display: it would mirror it."""
    white, sky = (1, .97, .93), (.75, .87, 1)
    rad_on = lambda t: ease(.10, .136, t)
    fan = lambda i: lambda t: ease(FAN_ENTER[i][0] - .03, FAN_ENTER[i][0], t) * (1 + .3 * ease(START[i], START[i] + .03, t))
    hose = lambda n: lambda t: ease(HOSE_ENTER[n][0] - .03, HOSE_ENTER[n][0], t)
    pump = lambda t: ease(.05, .12, t)
    out = [("pump_top", col["PUMP"], (-240, 130, 300), (0, 0, 25), (60, 260), sky, 2.6, pump),
           ("pump_front", col["PUMP"], (190, -330, 210), (0, 0, 20), (200, 50), white, 1.8, pump),
           ("rad_top", col["RAD"], (-90, 60, 560), (-90, 130, 150), (460, 70), sky, 6.5, rad_on),
           ("rad_front", col["RAD"], (-420, -420, 330), (-90, 120, 120), (80, 420), white, 5.5, rad_on),
           ("rad_end", col["RAD"], (420, 40, 260), (90, 140, 130), (60, 260), sky, 2.4, rad_on)]
    for i, x in enumerate(FAN_X):
        out += [(f"fan_top_{i + 1}", col[f"FAN{i + 1}"], (x + 40, -120, 470), (x, FAN_Y - 12, 120), (260, 60), sky, 5.5, fan(i)),
                (f"fan_side_{i + 1}", col[f"FAN{i + 1}"], (x - 300, -190, 170), (x, FAN_Y - 12, 120), (50, 260), white, 3.4, fan(i))]
    for n, (_x, y) in FITTING.items():
        out += [(f"{n}_top", col[n], (130, y - 160, 430), (140, y, 130), (240, 70), sky, 3.0, hose(n)),
                (f"{n}_side", col[n], (430, y - 200, 150), (165, y, 120), (60, 300), white, 2.4, hose(n)),
                (f"{n}_low", col[n], (60, y - 260, 170), (60, y, 23), (300, 40), sky, 1.7, hose(n))]
    return out


def clicks(col):
    """The short blue light where something locks: name, what it lights, place, aim, size, watts, moment."""
    out = [("lock_rad", col["RAD"], (20, 20, 210), (-20, 126, 100), (320, 30), 1.1, RAD_LOCK)]
    out += [(f"lock_fan_{i + 1}", col[f"FAN{i + 1}"], (x, -10, 122), (x, FAN_Y - 12, 122), (120, 120), .5, FAN_IN[i]) for i, x in enumerate(FAN_X)]
    out += [(f"lock_{n}", col[n], (FIT_X - 20, y - 70, FIT_Z + 60), (FIT_X, y, FIT_Z + 8), (60, 30), .28, HOSE_IN[n]) for n, (_x, y) in FITTING.items()]
    return out


def build(P, full=True):
    S = bpy.context.scene
    if full:
        before, keyed = E.build(P)
        cam = keyed["cam"]
    else:                                                     # only this scene's parts, for checks beside a running render
        cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
        cam.data.clip_start, cam.data.dof.use_dof = .002, True
        S.collection.objects.link(cam)
        S.camera = cam
        before, keyed = (lambda t, kind: None), {"cam": cam, "lights": [], "new_lights": [], "wires": [], "glow": [], "moving": []}
    old_lights, old_lines = keyed["lights"] + keyed["new_lights"], keyed["wires"] + keyed["glow"]
    old_parts = [n for n in P if not n.startswith(PUMP)]
    NEW.update({n: v for n, v in P.items() if n.startswith(PUMP)})
    fresh = new_parts({})
    P.update(fresh)
    NEW.update(fresh)
    col = {}
    for n, (o, _r) in NEW.items():
        if "__display" not in n:
            g = n.split("__")[0]
            if g not in col:
                col[g] = bpy.data.collections.new("LL_Process_" + g)
            col[g].objects.link(o)
    col["PUMP"] = col.pop(PUMP)
    lamps = [(K.card(n, c, p, a, s, tint), w, f) for n, c, p, a, s, tint, w, f in cards(col)]
    snaps = [(K.card(n, c, p, a, s, B.BLUE), w, m) for n, c, p, a, s, w, m in clicks(col)]
    glowing = [NEW[f"{PUMP}__{n}"][0] for n in ("light_ring", "light_side", "display")]
    for o in glowing:
        own(o, warmable)
        o["mp_warm"] = 0.0
    water = NEW["RAD__tubes"][0]
    own(water, channel_light)
    water["mp_run"], water["mp_glow"], water["mp_warm"] = 0.0, 0.0, 0.0
    strong = bpy.data.materials.get("MP_Light_Line") or B.light_material("MP_Light_Line", 6)
    rings = [B.wire("open_" + n, [(x + 8.3 * math.cos(i * math.pi / 20), 45.9, 23.2 + 8.3 * math.sin(i * math.pi / 20)) for i in range(41)], .45, strong)
             for n, (x, _y) in FITTING.items()]               # marks round the two open fittings of the pump
    begin = {}

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def pose(t, kind="desktop"):
        if begin.get("kind") != kind:
            before(1.0, kind)
            begin.update(kind=kind, lights=[o.data.energy for o in old_lights], lines=[o.color[3] for o in old_lines],
                         hidden={n: P[n][0].hide_render for n in old_parts}, glow={n: P[n][0]["mp_glow"] for n in old_parts if "mp_glow" in P[n][0]})
        camera(cam, t, kind)
        dark = 1 - ease(.005, .095, t)                        # the board goes dark, only the pump stays
        for o, e in zip(old_lights, begin["lights"]):
            o.data.energy = e * dark
            o.hide_render = o.data.energy < .0005
        for o, e in zip(old_lines, begin["lines"]):
            show(o, e * (1 - ease(0, .07, t)))
        for n in old_parts:
            o = P[n][0]
            o.hide_render = o.hide_viewport = begin["hidden"][n] or t > .10
            if n in begin["glow"]:
                o["mp_glow"] = begin["glow"][n] * (1 - ease(.005, .08, t))
                o.update_tag()
        for o, w, f in lamps:
            o.data.energy = w * f(t)
            o.hide_render = o.data.energy < .0005
        for o, w, m in snaps:
            o.data.energy = w * D.flash(m, t)
            o.hide_render = o.data.energy < .0005
        beat = 1 if t < .94 else .86 + .14 * math.cos((t - .94) * 105)
        for n, (o, _r) in fresh.items():
            o.matrix_world = place(n, t)
            o.hide_render = o.hide_viewport = away(n, t)
        h = 1 - ease(*COOL, t)                                # 1 warm .. 0 blue
        for o in glowing:
            o["mp_warm"], o["mp_glow"] = h, ease(.05, .12, t) * beat * mix(1, .8, h)
            if "mp_arcs" in o:
                o["mp_arcs"], o["mp_spin"] = ease(.80, .90, t), -110 * max(0, t - .80)
            o.update_tag()
        for n in FITTING:
            o = P[n + "__tube"][0]
            a, b = ends(n, t)
            o.data.shape_keys.key_blocks["pump_out"].value, o.data.shape_keys.key_blocks["rad_out"].value = a / OFF, b / OFF
            o["mp_run"], o["mp_glow"] = ease(*FLOW[n], t), .9 * beat * (t > FLOW[n][0])
            o["mp_warm"] = h if n == "HOSE1" else 0.0          # it comes back cool
            o["mp_wave"], o["mp_phase"] = .65 * ease(.83, .87, t), 2 * math.pi * 12 * max(0, t - .83)
            o.update_tag()
        still_open = ease(.095, .13, t) * (1 - ease(.31, .34, t))
        for o in rings:
            show(o, D.LINE * still_open * (.72 + .28 * math.sin((t - .1) * 100)))
        water["mp_run"], water["mp_glow"], water["mp_warm"] = ease(.675, .765, t), .5 * beat * (t > .675), h * (1 - ease(.70, .78, t))
        water.update_tag()
    known = {n for n, _o in keyed["moving"]}
    keyed.update(new_lights=keyed["new_lights"] + [c[0] for c in lamps + snaps], glow=keyed["glow"] + rings,
                 moving=keyed["moving"] + [(n, v[0]) for n, v in fresh.items()] + [(n, P[n][0]) for n in old_parts if n not in known])
    return pose, keyed


def pump_only():
    """The pump alone in its place, without the board and the processor."""
    P, col, obs = {}, bpy.context.scene.collection, K.link(PUMP)
    for o in obs:
        if o.type != "EMPTY":
            c = o.copy()
            c.parent = None
            c.matrix_world = Matrix.Translation(K.OFFSET.get(PUMP, Vector())) @ o.matrix_world
            col.objects.link(c)
            P[o.name] = (c, c.matrix_world.copy())
    for o in obs:
        col.objects.unlink(o)
    return P


# ---- checks without pictures ----
def check(pose, keyed):
    dg = bpy.context.evaluated_depsgraph_get()
    group = lambda n: n.split("__")[0]
    # 1. nothing passes through anything
    solid = {n: B.mesh_mm(o, Matrix(), dg) for n, (o, _r) in NEW.items() if not n.startswith("HOSE") and not n.endswith(("fins", "rotor", "tubes", "label", "display", "display_glass"))}
    solid = {n: ([Vector(p) / 1000 + K.SEAT for p in v], f) for n, (v, f) in solid.items() if f}
    tree = lambda n, m: BVHTree.FromPolygons([((m @ p) - K.SEAT) * 1000 for p in solid[n][0]], solid[n][1])
    last, kept = None, {}
    for f in range(COUNT):
        t, T = f / (COUNT - 1), {}
        for n in solid:
            if not away(n, t):
                m = place(n, t)
                key = tuple(round(x, 7) for r in m for x in r)
                if kept.get(n, (None,))[0] != key:
                    kept[n] = (key, tree(n, m))
                T[n] = kept[n][1]
        for n in FITTING:
            if not away(n, t):
                V, F, _r, _s = hose_mesh(*hose_line(n, *ends(n, t)))
                T[n] = BVHTree.FromPolygons([tuple(v) for v in V + np.array(hose_offset(n, t))], F)
        N = sorted(T)
        h = sorted({f"{a} x {b}" for i, a in enumerate(N) for b in N[i + 1:] if group(a) != group(b) and T[a].overlap(T[b])})
        if h != last:
            print("CHECK", f, f"t {t:.3f}", h or "clear")
            last = h
    # 2. movement per picture, entry from outside, room for the text
    G = {"PUMP": [n for n in NEW if n.startswith(PUMP)], "HOSE1": ["HOSE1__tube"], "HOSE2": ["HOSE2__tube"], "RAD": ["RAD__rails", "RAD__tank", "RAD__end_cap"],
         **{f"FAN{i}": [f"FAN{i}__frame"] for i in (1, 2, 3)}}
    for kind, (w, h) in H.SIZE.items():
        prev, peak, enter, boxes = {}, {}, {}, {}
        for f in range(COUNT):
            t = f / (COUNT - 1)
            pose(t, kind)
            bpy.context.view_layer.update()
            M = core_points.project(keyed["cam"], w, h)
            for g, ns in G.items():
                if away(ns[0], t):
                    continue
                p = np.array([(*(NEW[n][0].matrix_world @ Vector(b)), 1) for n in ns for b in NEW[n][0].bound_box]) @ M.T
                s = np.c_[(p[:, 0] / p[:, 3] + 1) * w / 2, (1 - p[:, 1] / p[:, 3]) * h / 2]
                box = s[:, 0].min() / w, s[:, 0].max() / w, s[:, 1].min() / h, s[:, 1].max() / h
                seen = box[0] < 1 and box[1] > 0 and box[2] < 1 and box[3] > 0
                enter.setdefault(g, (f, "INSIDE" if seen else "outside"))
                if g in prev and seen:
                    peak[g] = max(peak.get(g, (0, 0)), (round(float(np.abs(s - prev[g]).max())), f))
                prev[g] = s
                if f in (31, 60, 100, 127, 150, 170, 200, 239):
                    boxes.setdefault(g, []).append((f, *(round(float(x), 2) for x in box)))
        print("MOVE", kind, (w, h), peak)
        print("ENTER", kind, enter)
        for g, v in boxes.items():
            print("BOX", kind, g, v)
    # 3. light arriving at each part, W/m2 (the graphics card of scene 04, which looked right, gets about 13)
    for t in (.13, .28, .52, .73, .93):
        pose(t)
        bpy.context.view_layer.update()
        E_in = {}
        for o in keyed["new_lights"]:
            if o.data.energy > .01 and not o.name.startswith("lock"):
                for q in o.light_linking.receiver_collection.objects:
                    if not q.hide_render:
                        c = sum((q.matrix_world @ Vector(b) for b in q.bound_box), Vector()) / 8
                        d = c - o.matrix_world.translation
                        E_in[q] = E_in.get(q, 0) + o.data.energy / (math.pi * d.length_squared)
        by = {}
        for n, (o, _r) in NEW.items():
            if o in E_in:
                by[group(n)] = round(max(by.get(group(n), 0), E_in[o]), 1)
        print("LIGHT", t, by)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    small = A[0] in ("--check", "--points")
    P = pump_only() if small else D.parts()
    pose, keyed = build(P, not small)
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    if A[0] == "--check":
        return check(pose, keyed)
    if A[0] in ("--points", "--all-points"):
        return D.points(P, pose, keyed, *A[1:2], *map(int, A[2:3]),
                        times=(0, .03, .06, .09, .13, .17, .20, .24, .29, .34, .37, .40, .44, .50, .55, .58, .605, .65, .69, .73, .79, .85, .92, 1))
    kind, scale, samples = (A[1], int(A[2]), int(A[3])) if A[0] != "--save" else ("desktop", 100, 128)
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if A[0] == "--save":
        extra = [(P[n + "__tube"][0], ("mp_run", "mp_warm", "mp_wave", "mp_phase")) for n in FITTING] + [(P["RAD__tubes"][0], ("mp_run", "mp_warm"))]
        extra += [(P[f"{PUMP}__{n}"][0], ("mp_warm",)) for n in ("light_ring", "light_side", "display")]

        def keyed_pose(t):
            pose(t)
            f = round(t * (COUNT - 1))
            for o, names in extra:
                for q in names:
                    o.keyframe_insert(f'["{q}"]', frame=f)
            for n in FITTING:
                for b in P[n + "__tube"][0].data.shape_keys.key_blocks[1:]:
                    b.keyframe_insert("value", frame=f)
        return D.save(A[1], keyed_pose, keyed, P)
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
