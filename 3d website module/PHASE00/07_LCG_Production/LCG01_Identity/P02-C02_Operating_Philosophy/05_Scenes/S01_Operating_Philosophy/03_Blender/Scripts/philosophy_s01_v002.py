"""LCG01_P02-C02_S01 Operating philosophy, version 2 (story approved by the owner from the moving sketch, 2026-12-23).
One blue light carries the scene. Clarity: scattered dots line up and draw the outline of the processor's place. Fit: one contact, a
group, then all light up; the processor arrives turned, matches the corner marks and drops into the outline. Continuity: plate and
lever lock, the light runs along the board into the memory, the pump lands and runs.
  blender -b --factory-startup -P philosophy_s01_v002.py -- --check            clearance of every moving part
  blender -b --factory-startup -P philosophy_s01_v002.py -- --points DIR       point drawings of the framing (no rendering)
  blender -b --factory-startup -P philosophy_s01_v002.py -- --save FILE        keyframed .blend (no rendering)
  blender -b --factory-startup -P philosophy_s01_v002.py -- OUT desktop|mobile SCALE% SAMPLES FRAMES     pictures, only on the owner's word
Starts on the last picture of the Company introduction (company_s01.py at t = 1).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

L = r"F:\mindpros\07_LCG_Production\LCG01_Identity"
sys.path[:0] = [L + r"\_Group\03_Assembly\Scripts", L + r"\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts",
                L + r"\P02-C01_Company_Introduction\05_Scenes\S01_Company_Introduction\03_Blender\Scripts"]
import core_set as K
import hero_s01 as H
import company_s01 as C

COUNT = 210
ease = H.ease
mix = lambda a, b, k: a + (b - a) * k
# t, aim (mm from the seat), distance, azimuth, elevation, lens, shift x, focus point, f-stop, lens factor on phones
KEYS = [
    (0.00, *C.KEYS[-1][1:]),
    (0.18, (0, 4, 9), 372, -27, 36, 74, -.19, (0, -6, 1), 11, .95),
    (0.40, (0, 4, 8), 352, -23, 39, 74, -.19, (0, -6, 1), 11, .95),      # Clarity: the outline is complete
    (0.52, (0, 4, 11), 366, -25, 37, 74, -.19, (0, -8, 4), 14, .95),
    (0.65, (0, 3, 9), 350, -28, 36, 74, -.19, (0, -10, 4), 14, .95),     # Fit: in its place
    (0.79, (25, 0, 4), 400, -25, 47, 72, -.175, (44, -6, -2), 14, .92),   # Continuity: the light runs
    (0.83, (26, 0, 5), 408, -24, 46, 72, -.175, (46, -6, 0), 14, .92),
    (0.92, (12, 0, 16), 610, -19, 32, 72, -.14, (16, -28, 26), 14, .92),
    (1.00, (14, 0, 18), 635, -17, 31, 72, -.14, (16, -28, 26), 14, .92),
]
FLAT = [(k[0], *k[1], *k[2:7], *k[7], k[8], k[9]) for k in KEYS]
CPU = ("HW-001__lid", "HW-001__tim", "HW-001__die", "HW-001__substrate")
MOVING = CPU + ("HW-002__load_plate", "HW-002__lever")
BLUE = (.10, .42, 1)                        # light falling on the parts
CORE = (.03, .28, 1)                        # the glowing parts themselves; deeper, so they stay blue when bright
AWAY, HOVER = 150, 24                       # processor: out of the picture (below the lifted pump), waiting above the socket
EDGE, RIM = 21.0, 2.5                       # outline: half side and height, mm, on the inner rim of the socket
PIN = (-8.86, -6.16)                        # the contact that lights first
SLOTS = (59.0, 76.0)                        # memory slots one and three
RAM_IN = (.13, .21)                         # the sticks fade in while that corner is dark (the scene before shows empty slots)
CARDS = [c for c in H.CARDS if c[1] == "rise"] + [
    ("sock_back", "sock", (60, 330, 190), (0, 0, 20), (300, 40), 1.3, (.75, .87, 1), .07),
    ("sock_low", "sock", (-230, -60, 26), (0, 0, 30), (30, 240), .9, (1, .97, .93), .05),
    ("sock_right", "sock", (260, -90, 90), (0, 0, 20), (24, 260), .8, (.5, .72, 1), .06),
    ("gold_front", "gold", (40, -210, 120), (0, -8, 0), (120, 40), .2, (1, .95, .88), 0),
    ("gold_top", "gold", (35, 90, 170), (0, -10, 0), (70, 50), .45, (1, .93, .84), 0),
    ("mem_side", "mem", (-120, -170, 130), (66, 0, 22), (30, 220), 1.4, (.8, .9, 1), 0),
    ("mem_back", "mem", (70, 260, 170), (68, 0, 30), (200, 30), .12, (.75, .87, 1), 0),
]


def level(group, t):
    if group == "rise":
        return .78 * (1 - ease(0, .13, t)) + .7 * ease(.83, .91, t)
    if group == "gold":                     # lower while the blue dots tell the story
        return ease(.12, .19, t) * (1 - .45 * ease(.20, .25, t)) * (1 - .6 * ease(.485, .515, t)) * (1 - ease(.64, .70, t))
    if group == "mem":
        return ease(.70, .80, t)
    return ease(0, .13, t) * (1 - .45 * ease(.68, .74, t)) * (1 - .8 * ease(.84, .91, t))


def lever(t):
    return ease(.01, .07, t) * (1 - ease(.72, .77, t))


def plate(t):
    return ease(.045, .12, t) * (1 - ease(.665, .725, t))


def cpu(t):
    """height mm, turn degrees"""
    if t < .4:
        return AWAY * ease(.10, .20, t), 0
    return mix(AWAY, HOVER, ease(.50, .56, t)) * (1 - ease(.612, .65, t)), 38 * (1 - ease(.565, .605, t))


def pump(t):
    return 200 * (1 - ease(.83, .905, t))


def moved(n, r, t):
    if n in CPU:
        z, a = cpu(t)
        c = Matrix.Translation(K.SEAT)
        return Matrix.Translation((0, 0, z / 1000)) @ c @ Matrix.Rotation(math.radians(a), 4, "Z") @ c.inverted() @ r
    if n == "HW-002__load_plate":
        return r @ Matrix.Rotation(math.radians(-112 * plate(t)), 4, "X")
    if n == "HW-002__lever":              # pushed out from under its hook, then turned
        out = 2.2 * min(1, lever(t) / .06)
        return Matrix.Translation((out / 1000, 0, 0)) @ r @ Matrix.Rotation(math.radians(-118 * max(0, (lever(t) - .06) / .94)), 4, "X")
    if n.startswith("HW-008_pump"):
        return Matrix.Translation((0, 0, pump(t) / 1000)) @ r
    return r


def memory(P):
    """Two approved sticks (HW-004 close-up) in slots one and three of the board."""
    f = K.HW + r"\HW-004_RAM\04_Blender\HW-004_closeup_v001.blend"
    with bpy.data.libraries.load(f, link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("HW-004_closeup__") and not n.endswith(("__slot", "__root"))]
    col = bpy.context.scene.collection
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()
    base = [(o, o.matrix_world.copy()) for o in dst.objects]
    for o, _m in base:
        col.objects.unlink(o)
    for i, x in enumerate(SLOTS):
        for o, m in base:
            c = o.copy()
            c.parent = None
            c.matrix_world = Matrix.Translation(K.SEAT + Vector((x, -3.6, -2.6)) / 1000) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ m
            col.objects.link(c)
            P[f"RAM{i + 1}{o.name[14:]}"] = (c, c.matrix_world.copy())


def fade_in(objects):
    """Local copies of the materials that mix in from nothing with mp_fade."""
    done = {}
    for o in objects:
        o["mp_fade"] = 0.0
        for sl in o.material_slots:
            src = sl.material
            if src.name not in done:
                m = done[src.name] = src.copy()
                N, k = m.node_tree.nodes, m.node_tree.links
                if src.name == "HW_RAM_LED":              # nearly white in the part file; blue here, like the rest of the light
                    N["Principled BSDF"].inputs["Emission Color"].default_value = (*BLUE, 1)
                out = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
                full, a, t, x = out.inputs["Surface"].links[0].from_socket, N.new("ShaderNodeAttribute"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
                a.attribute_type, a.attribute_name = "OBJECT", "mp_fade"
                k.new(a.outputs["Fac"], x.inputs[0])
                k.new(t.outputs[0], x.inputs[1])
                k.new(full, x.inputs[2])
                k.new(x.outputs[0], out.inputs["Surface"])
            m = done[src.name]
            sl.link, sl.material = "OBJECT", m


def light_material(name, strength):
    """Glowing glass; the brightness is the object's colour alpha, so one material serves every light."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, k = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.02, .05, .09, 1), .12
    info, mul = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    k.new(info.outputs["Alpha"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (*CORE, 1)
    k.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


def light_contacts(o):
    """Local copy of the gold with blue light inside a circle round PIN: mp_reach is its radius in mm, mp_light its strength."""
    for sl in o.material_slots:
        if sl.material.name != "HW_Gold":
            continue
        m = sl.material.copy()
        sl.link, sl.material = "OBJECT", m
        N, k = m.node_tree.nodes, m.node_tree.links
        b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
        geo, sub, flat, ln = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeVectorMath")
        sub.operation, flat.operation, ln.operation = "SUBTRACT", "MULTIPLY", "LENGTH"
        sub.inputs[1].default_value = K.SEAT + Vector((*PIN, 0)) / 1000
        flat.inputs[1].default_value = (1000, 1000, 0)
        k.new(geo.outputs["Position"], sub.inputs[0])
        k.new(sub.outputs[0], flat.inputs[0])
        k.new(flat.outputs[0], ln.inputs[0])
        at = []
        for prop in ("mp_reach", "mp_light"):
            a = N.new("ShaderNodeAttribute")
            a.attribute_type, a.attribute_name = "OBJECT", prop
            at.append(a.outputs["Fac"])
        d, s, e = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
        d.operation, s.operation, e.operation = "SUBTRACT", "MULTIPLY", "MULTIPLY"
        s.use_clamp, s.inputs[1].default_value = True, 4
        k.new(at[0], d.inputs[0])
        k.new(ln.outputs["Value"], d.inputs[1])
        k.new(d.outputs[0], s.inputs[0])
        k.new(s.outputs[0], e.inputs[0])
        k.new(at[1], e.inputs[1])
        b.inputs["Emission Color"].default_value = (*CORE, 1)
        k.new(e.outputs[0], b.inputs["Emission Strength"])
    o["mp_reach"], o["mp_light"] = 0.0, 0.0


def wire(name, pts, radius, mat):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", radius / 1000, 3, True
    c.bevel_factor_mapping_end = "SPLINE"
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        q.co = (*(K.SEAT + Vector(p) / 1000), 1)
    o = bpy.data.objects.new(name, c)
    c.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def dots():
    """80 lights: a scattered start, a place in the rows, a place on the outline."""
    R, out = random.Random(3), []
    for i in range(80):
        side, f = divmod(i / 20, 1)
        f = f * 2 * EDGE - EDGE
        to = [(f, -EDGE), (EDGE, f), (-f, EDGE), (-EDGE, -f)][int(side)]
        out.append(dict(start=(R.uniform(-34, 34), R.uniform(-34, 26), R.uniform(5, 26)), row=((i % 10 - 4.5) * 3.7, (i // 10 - 3.5) * 4.4, 1.6),
                        to=(*to, RIM), late=(R.random() * .012, R.random() * .012), phase=R.random() * 6.3))
    return out


def tracks():
    """Fine lines from the socket frame to the memory, in the gaps between the capacitors (they stand at y = 5, 15, 25 ...)."""
    out = []
    for g in range(-2, 4):
        for j in (-1, 0, 1):
            y = 10 * g + j * .75
            y0 = 8.4 * g + j * .75
            out.append(([(33.7, y0, -2.47), (38, y0, -2.47), (38 + abs(y - y0), y, -2.47), (55.7, y, -2.47)], abs(g - .5) * .05 + abs(j) * .015))
    return out


def build(P):
    """Everything on top of the approved parts. Returns pose(t, kind) and the objects to keyframe."""
    S = bpy.context.scene
    K.world()
    hero, rest = K.light_groups(P)
    col = {"gold": bpy.data.collections.new("LL_Contacts"), "mem": bpy.data.collections.new("LL_Memory")}
    col["gold"].objects.link(P["HW-002__contacts"][0])
    for n in P:
        if n.startswith("RAM"):
            hero.objects.unlink(P[n][0])
            col["mem"].objects.link(P[n][0])
    col["mem"].objects.link(P["HW-002__memory_slots"][0])
    lights = []
    for n, grp, pos, aim, size, w, c, share in CARDS:
        a = K.card(n, col.get(grp, hero), pos, aim, size, c)
        if grp == "gold":
            a.light_linking.blocker_collection = col["gold"]
        lights.append((a, grp, w))
        if share:
            lights.append((K.card(n + "_rest", rest, pos, aim, size, c), grp, w * share))
    light_contacts(P["HW-002__contacts"][0])
    fade_in([o for n, (o, _r) in P.items() if n.startswith("RAM")])
    glow, strong = light_material("MP_Light_Dot", 16), light_material("MP_Light_Line", 11)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.00026)
    ball = bpy.context.object
    ball.data.materials.append(glow)
    bpy.ops.object.shade_smooth()
    D = dots()
    for i, d in enumerate(D):
        d["o"] = ball if i == 0 else ball.copy()
        d["o"].name = f"dot_{i + 1:02}"
        if i:
            S.collection.objects.link(d["o"])
    e = EDGE
    outline = wire("outline", [(-e, -e, RIM), (e, -e, RIM), (e, e, RIM), (-e, e, RIM), (-e, -e, RIM)], .16, strong)
    lines = [(wire(f"track_{i + 1:02}", p, .11, strong), late) for i, (p, late) in enumerate(tracks())]
    marks = []
    for name in ("mark_socket", "mark_processor", "first_contact"):
        d = bpy.data.lights.new(name, "POINT")
        d.color, d.shadow_soft_size = BLUE, .0004
        o = bpy.data.objects.new(name, d)
        S.collection.objects.link(o)
        marks.append(o)
    lock = K.card("lock_pulse", hero, (0, 0, 60), (0, 0, 4), (44, 44), BLUE)
    cam = bpy.data.objects.new("CAM_PHILOSOPHY", bpy.data.cameras.new("CAM_PHILOSOPHY"))
    S.collection.objects.link(cam)
    S.camera = cam

    def show(o, k):
        o.color = (1, 1, 1, k)
        o.hide_render = o.hide_viewport = k < .004

    def pose(t, kind="desktop"):
        v = [H.curve([k[0] for k in FLAT], [k[i] for k in FLAT], t) for i in range(1, len(FLAT[0]))]
        d = cam.data
        cam.matrix_world = K.orbit(v[0:3], *v[3:6])
        d.lens, d.shift_x, d.shift_y = (v[6], v[7], 0) if kind == "desktop" else (v[6] * v[12], 0, -.17)
        d.clip_start, d.clip_end, d.dof.use_dof = .002, 20, True
        d.dof.focus_distance = max(.02, -(cam.matrix_world.inverted() @ (K.SEAT + Vector(v[8:11]) / 1000)).z)
        d.dof.aperture_fstop = v[11]
        ring = .15 + .85 * ease(.895, .92, t)
        for n, (o, r) in P.items():
            if n in MOVING or n.startswith("HW-008_pump"):
                o.matrix_world = moved(n, r, t)
            if n.startswith("RAM"):
                o.hide_render = o.hide_viewport = t < RAM_IN[0]
                o["mp_fade"] = ease(*RAM_IN, t)
            if "mp_glow" in o:
                if n.startswith("HW-008_pump"):
                    o["mp_glow"] = ring
                elif n.startswith("RAM"):
                    late = .012 * (n[3] == "2")
                    o["mp_glow"] = ease(.848 + late, .875 + late, t) * .8
                o.update_tag()
        for a, grp, w in lights:
            a.data.energy = w * level(grp, t)
            a.hide_render = a.data.energy < .0005
        # 01 Clarity: scattered, in rows, one outline
        for q in D:
            r = ease(.235, .275, t - q["late"][0])
            o = ease(.318, .358, t - q["late"][1])
            p = [mix(mix(a, b, r), c, o) for a, b, c in zip(q["start"], q["row"], q["to"])]
            p[2] += 2.2 * math.sin(math.pi * o)               # a small arc, clear of the contacts
            q["o"].location = K.SEAT + Vector(p) / 1000
            flicker = mix(.3 + .7 * abs(math.sin(t * 150 + q["phase"])), 1, r)
            show(q["o"], ease(.195, .22, t) * (1 - ease(.365, .395, t)) * flicker)
        outline.data.bevel_factor_end = max(.001, ease(.345, .385, t))
        show(outline, ease(.345, .35, t) * (1 - .55 * ease(.40, .44, t)) * (1 + .9 * ease(.642, .652, t)) * (1 - ease(.66, .69, t)))
        # 02 Fit: one, a group, all; then the marks match
        c = P["HW-002__contacts"][0]
        c["mp_reach"] = .5 * ease(.425, .435, t) + 4 * ease(.455, .475, t) + 34 * ease(.485, .515, t)
        c["mp_light"] = mix(6, 1.1, ease(.455, .515, t)) * ease(.425, .44, t) * (1 - ease(.63, .655, t))
        c.update_tag()
        z, a = cpu(t)
        on = ease(.575, .602, t) * (1 - ease(.655, .68, t))
        a = math.radians(a)
        x = -18.4 * (math.cos(a) - math.sin(a)), -18.4 * (math.sin(a) + math.cos(a))
        for o, p, w in ((marks[0], (-23.6, -23.6, 5), .012 * on), (marks[1], (*x, z + 5), .008 * on),
                        (marks[2], (*PIN, 1.6), .006 * ease(.425, .44, t) * (1 - ease(.47, .50, t)))):
            o.location, o.data.energy, o.hide_render = K.SEAT + Vector(p) / 1000, w, w < 1e-5
        # 03 Continuity: locked, the light leaves for the memory
        lock.data.energy = .10 * ease(.755, .775, t) * (1 - ease(.79, .84, t))
        lock.hide_render = lock.data.energy < .0005
        for o, late in lines:
            k = ease(.77 + late * .2, .84 + late * .2, t)
            o.data.bevel_factor_end = max(.001, k)
            show(o, ease(.77, .775, t) * (1 - .35 * ease(.90, .97, t)))
    keyed = dict(parts=[(n, o) for n, (o, _r) in P.items() if n in MOVING or n.startswith("HW-008_pump")], ram=[o for n, (o, _r) in P.items() if n.startswith("RAM")],
                 lights=[x[0] for x in lights] + [lock], marks=marks, dots=[q["o"] for q in D], wires=[outline] + [o for o, _l in lines], cam=cam, contacts=P["HW-002__contacts"][0])
    return pose, keyed


def mesh_mm(o, m, dg):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    out = [((m @ v.co) - K.SEAT) * 1000 for v in me.vertices], [p.vertices[:] for p in me.polygons]
    e.to_mesh_clear()
    return out


def check(P):
    dg = bpy.context.evaluated_depsgraph_get()
    skip = ("HW-002__vias", "HW-002__silkscreen", "HW-002__pads", "HW-002__traces")
    mesh = {n: v for n, v in P.items() if v[0].type == "MESH" and n not in skip}
    move = [n for n in mesh if n in MOVING or n.startswith("HW-008_pump")]

    def tree(o, m):
        v, f = mesh_mm(o, m, dg)
        return BVHTree.FromPolygons(v, f) if f else None
    still = {n: tree(*v) for n, v in mesh.items() if n not in move}
    hit = sorted(f"{n}x{m}" for n in still if n.startswith("RAM") for m in still if not m.startswith("RAM") and still[n] and still[m] and still[n].overlap(still[m]))
    print("CHECK memory against the board:", hit or "clear")
    body = still["HW-002__socket_body"]
    print("CHECK socket inside, x: height", [(x / 4, round(h[0].z, 1) if (h := body.ray_cast(Vector((x / 4, 5, 9)), Vector((0, 0, -1))))[0] else None) for x in range(78, 98, 2)])
    last = None
    same = lambda a, b: (a in CPU and b in CPU) or (a.startswith("HW-008") and b.startswith("HW-008"))
    for f in range(COUNT):
        t = f / (COUNT - 1)
        T = {n: tree(mesh[n][0], moved(n, mesh[n][1], t)) for n in move}
        hits = sorted({f"{n[8:]}x{m[-16:]}" for n in move for m, b in [*still.items(), *((m, b) for m, b in T.items() if m > n and not same(n, m))]
                       if T[n] and b and T[n].overlap(b)})
        if hits != last:
            z, a = cpu(t)
            print("CHECK", f, f"t {t:.3f} lever {lever(t):.2f} plate {plate(t):.2f} cpu {z:.1f} turn {a:.0f} pump {pump(t):.0f}", hits or "clear")
            last = hits


def points(P, pose, keyed, folder):
    """Point drawings with depth: enough to judge framing and order, without any renderer."""
    import numpy as np
    os.makedirs(folder, exist_ok=True)
    R = random.Random(1)
    dg = bpy.context.evaluated_depsgraph_get()
    cloud = {}
    for n, (o, r) in P.items():
        if o.type != "MESH" or n in ("HW-002__small_parts", "HW-002__vias", "HW-002__pads", "HW-002__chips", "HW-002__silkscreen"):
            continue
        me = o.evaluated_get(dg).to_mesh()
        tri = [(p.area, [me.vertices[i].co.copy() for i in p.vertices]) for p in me.polygons]
        if not tri:
            continue
        total, want = sum(a for a, _ in tri), 60000 if n.startswith(("HW-001", "HW-008", "HW-002__load", "HW-002__board", "HW-002__ret", "HW-002__sock", "RAM")) else 25000
        pts = []
        for a, c in tri:
            for _ in range(int(a / total * want + R.random())):
                w = [R.random() ** .8 + 1e-6 for _ in c]
                q = sum(w)
                pts.append(sum((k / q * x for k, x in zip(w, c)), Vector()))
        cloud[n] = np.array([(*p, 1) for p in pts])
    grey = {"HW-001__lid": 235, "HW-001__substrate": 90, "HW-002__load_plate": 170, "HW-002__lever": 200, "HW-002__retention": 120, "HW-002__socket_body": 70, "HW-002__board": 26}
    for kind, (w, h) in (("desktop", (960, 540)), ("mobile", (360, 540))):
        for t in (0, .06, .15, .19, .24, .30, .40, .47, .56, .605, .655, .70, .79, .82, .86, .93):
            pose(t, kind)
            bpy.context.view_layer.update()
            cam = keyed["cam"]
            S = bpy.context.scene
            M = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=w, y=h) @ cam.matrix_world.inverted())
            img, dep = np.zeros((h, w, 3)), np.full((h, w), 1e9)

            def splat(xyz1, colour, size):
                c = xyz1 @ M.T
                x, y = ((c[:, 0] / c[:, 3] + 1) * w / 2).astype(int), ((1 - c[:, 1] / c[:, 3]) * h / 2).astype(int)
                for dx in range(size):
                    for dy in range(size):
                        X, Y = x + dx, y + dy
                        ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h) & (c[:, 3] > 0)
                        order = np.argsort(-c[ok, 3])
                        X, Y, z = X[ok][order], Y[ok][order], c[ok, 3][order]
                        near = z < dep[Y, X] + .0004
                        img[Y[near], X[near]], dep[Y[near], X[near]] = colour, z[near]
            for n, p in cloud.items():
                if not P[n][0].hide_render:
                    g = grey.get(n, 60)
                    c = (g, g * .8, g * .35) if n == "HW-002__contacts" else (g, g, g * 1.1)
                    if n == "HW-002__contacts" and P[n][0]["mp_light"] > .01:
                        q = (p @ np.array(moved(n, P[n][1], t)).T)[:, :3] * 1000 - np.array(K.SEAT) * 1000
                        lit = np.hypot(q[:, 0] - PIN[0], q[:, 1] - PIN[1]) < P[n][0]["mp_reach"]
                        splat((p @ np.array(moved(n, P[n][1], t)).T)[lit], (90, 190, 255), 2)
                        p = p[~lit]
                    if "mp_glow" in P[n][0] and P[n][0]["mp_glow"] > .3:
                        c = (90, 190, 255)
                    if len(p):
                        splat(p @ np.array(moved(n, P[n][1], t)).T, c, 2)
            dg = bpy.context.evaluated_depsgraph_get()
            for o in keyed["dots"] + keyed["wires"]:
                if not o.hide_render:
                    e = o.evaluated_get(dg)
                    me = e.to_mesh()
                    splat(np.array([(*(o.matrix_world @ v.co), 1) for v in me.vertices] + [(*(o.matrix_world @ me.vertices[a.vertices[0]].co.lerp(me.vertices[a.vertices[1]].co, k / 60)), 1)
                                   for a in me.edges for k in range(0, 60, 2)] if len(me.vertices) < 200 else [(*(o.matrix_world @ v.co), 1) for v in me.vertices]), (90, 190, 255), 2)
                    e.to_mesh_clear()
            im = bpy.data.images.new("p", w, h)
            px = np.ones((h, w, 4), dtype=np.float32)
            px[:, :, :3] = np.clip(img[::-1] / 255, 0, 1)
            im.pixels.foreach_set(px.ravel())
            im.filepath_raw, im.file_format = os.path.join(folder, f"{kind}_{int(t * 1000):04}.png"), "PNG"
            im.save()
            bpy.data.images.remove(im)
            if kind == "desktop" and t in (.19, .24, .30, .40, .47):       # what is in the picture that should not be
                for n, p in cloud.items():
                    if n in CPU[:1] or n == "HW-002__memory_slots":
                        c = (p @ np.array(moved(n, P[n][1], t)).T) @ M.T
                        x, y = c[:, 0] / c[:, 3], c[:, 1] / c[:, 3]
                        print("SEEN", t, n, f"{((abs(x) < 1) & (abs(y) < 1)).mean():.3f}", f"x {x.min():.2f}..{x.max():.2f} y {y.min():.2f}..{y.max():.2f}")


def save(path, pose, k):
    S = bpy.context.scene
    for f in range(COUNT):
        pose(f / (COUNT - 1))
        for _n, o in k["parts"]:
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
        for o in [o for _n, o in k["parts"]] + k["ram"]:
            for q in ("mp_glow", "mp_fade"):
                if q in o:
                    o.keyframe_insert(f'["{q}"]', frame=f)
        for q in ("mp_reach", "mp_light"):
            k["contacts"].keyframe_insert(f'["{q}"]', frame=f)
        for o in k["lights"] + k["marks"]:
            o.data.keyframe_insert("energy", frame=f)
        for o in k["ram"] + k["lights"] + k["marks"] + k["dots"] + k["wires"]:
            o.keyframe_insert("hide_render", frame=f)
        for o in k["ram"] + k["dots"] + k["wires"]:
            o.keyframe_insert("hide_viewport", frame=f)
        for o in k["dots"] + k["wires"]:
            o.keyframe_insert("color", frame=f)
        for o in k["dots"] + k["marks"] + [k["cam"]]:
            o.keyframe_insert("location", frame=f)
        k["cam"].keyframe_insert("rotation_euler", frame=f)
        for o in k["wires"]:
            o.data.keyframe_insert("bevel_factor_end", frame=f)
        for q in ("lens", "shift_x", "shift_y", "dof.focus_distance", "dof.aperture_fstop"):
            k["cam"].data.keyframe_insert(q, frame=f)
    S.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("SAVED", path)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    P = K.parts()
    memory(P)
    if A[0] == "--check":
        return check(P)
    pose, keyed = build(P)
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = 30, 0, COUNT - 1
    if A[0] == "--points":
        return points(P, pose, keyed, A[1])
    kind, scale, samples = (A[1], int(A[2]), int(A[3])) if A[0] != "--save" else ("desktop", 100, 128)
    w, h = H.SIZE[kind]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    if A[0] == "--save":
        return save(A[1], pose, keyed)
    os.makedirs(A[0], exist_ok=True)
    for f in H.frames(A[4]):
        S.render.filepath = os.path.join(A[0], f"f_{f:04}.png")
        if not os.path.exists(S.render.filepath):
            pose(f / (COUNT - 1), kind)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
