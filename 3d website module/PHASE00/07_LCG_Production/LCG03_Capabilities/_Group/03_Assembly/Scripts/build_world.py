"""LCG03 + LCG04 world for the browser: the approved pad, Spark, cable and desk, the Sculta parts, and what Blender
makes (circuit boards, the giant circuit floor, cap symbols, scan frames). Sets every material. No render; the master is only read.
blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P build_world.py -- v001 PARTS_VERSION OUT_DIR
Writes LCG0304_world_<v>.blend, OUT_DIR/desk.glb, OUT_DIR/parts.glb and OUT_DIR/cable.json.
Desk units: 1 = 100 mm, origin at the bottom centre of the Codex Micro. Nodes are named object__surface."""
import json
import random
import sys
from math import cos, hypot, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parents[1]
V, PV, OUT, *MORE = sys.argv[sys.argv.index("--") + 1:]
ONLY_PARTS = "parts" in MORE      # quick build from an empty file: blender -b --factory-startup ... parts
OUT = Path(OUT)
BLEND = HERE / f"LCG0304_world_{V}.blend"
if BLEND.exists():
    sys.exit(f"{BLEND.name} exists: use a new version")
O, D, sc = bpy.data.objects, bpy.data, bpy.context.scene

# colour (linear), roughness, metal, coat, alpha, glow
LOOK = {
    "steel": ((.42, .44, .47), .32, 1, 0, 1, 0), "dark": ((.022, .024, .028), .42, .35, .15, 1, 0), "grey": ((.17, .185, .205), .48, .25, .1, 1, 0),
    "copper": ((.78, .31, .13), .27, 1, 0, 1, 0), "brass": ((.85, .6, .28), .28, 1, 0, 1, 0), "gold": ((.62, .44, .25), .33, 1, 0, 1, 0),
    "rubber": ((.012, .012, .013), .78, 0, 0, 1, 0), "white": ((.62, .64, .66), .5, 0, .1, 1, 0), "ink": ((.02, .024, .03), .6, 0, 0, 1, 0),
    "blue": ((.09, .12, .42), .38, 0, .3, 1, 0), "clear": ((.62, .72, .76), .07, 0, 1, .2, 0), "signal": ((.85, .33, .05), .45, 0, .2, 1, 0),
    "lens": ((.5, .55, .6), .15, 0, .6, 1, 0), "pcb": ((.008, .026, .022), .36, .1, .5, 1, 0), "black": ((.007, .0085, .012), .34, .15, .5, 1, 0),
    "track": ((.36, .15, .07), .38, 1, 0, 1, 0), "pad": ((.68, .47, .24), .3, 1, 0, 1, 0), "chip": ((.013, .014, .016), .5, 0, .1, 1, 0),
    "floor": ((.009, .017, .02), .34, .15, .4, 1, 0), "print": ((.4, .43, .46), .7, 0, 0, 1, 0),
    # the desk set, after the approved look
    "rim": ((.17, .25, .22), .34, 0, .3, 1, 1.0), "deck": ((.3, .31, .325), .4, .1, 0, 1, 0), "cap": ((.6, .615, .63), .44, 0, .15, 1, 0),
    "frost": ((.38, .4, .45), .3, 0, .4, .82, 0), "mat": ((.018, .018, .019), .85, 0, 0, 1, 0), "oak": ((.032, .032, .035), .5, 0, .1, 1, 0),
    "shell": ((.56, .42, .27), .34, 1, 0, 1, 0), "weave": ((.6, .44, .27), .38, 1, 0, 1, 0), "scoop": ((.02, .017, .013), .5, .3, 0, 1, 0),
    # the semiconductor set: cool LED, lit copper, green rim light, polished silicon, clear data wafer
    "ice": ((.03, .04, .05), .3, 0, 0, 1, 2.4), "path": ((.5, .2, .08), .35, .6, 0, 1, 1.1), "mint": ((.02, .06, .04), .3, 0, 0, 1, 1.6),
    "silicon": ((.23, .25, .36), .1, 1, .7, 1, 0), "film": ((.5, .7, .8), .06, 0, 1, .07, 0), "wafer": ((.45, .68, .8), .06, 0, 1, .42, 0),
}
GLOW = {"rim": (.012, .19, .095), "ice": (.42, .7, 1), "path": (1, .3, .08), "mint": (.1, 1, .5)}


def mat(kind):
    m = D.materials.get("L34_" + kind)
    if m:
        return m
    rgb, rough, metal, coat, alpha, glow = LOOK[kind]
    m = D.materials.new("L34_" + kind)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for key, value in (("Base Color", (*rgb, 1)), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Coat Roughness", .15), ("Alpha", alpha), ("Emission Strength", glow), ("Emission Color", (*GLOW.get(kind, (0, 0, 0)), 1))):
        b.inputs[key].default_value = value
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def coll(name):
    c = D.collections.new(name)
    sc.collection.children.link(c)
    return c


def finish(name, meshes, c, angle=34, weld=True):
    """Joins meshes into one object with one material, welded, with clean smooth shading."""
    bm = bmesh.new()
    for me in meshes:
        bm.from_mesh(me)
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    for a in [a.name for a in me.color_attributes]:
        me.color_attributes.remove(me.color_attributes[a])
    if "custom_normal" in me.attributes:      # old imported normals would streak the flat faces
        me.attributes.remove(me.attributes["custom_normal"])
    me.materials.clear()
    me.materials.append(mat(name.split("__")[1]))
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=angle * pi / 180)
    o = O.new(name, me)
    c.objects.link(o)
    return o


def disc(x, y, r, k=28):
    return [(x + r * cos(2 * pi * i / k), y + r * sin(2 * pi * i / k)) for i in range(k)]


DESK, PARTS = coll("LCG0304_WEB_DESK"), coll("LCG0304_WEB_PARTS")

if not ONLY_PARTS:
    # ---------------------------------------------------------------- desk: read from the approved master
    dg = bpy.context.evaluated_depsgraph_get()
    ORIGIN = O["AST_003_Codex_Micro"].matrix_world.translation.copy()
    TO = Matrix.Scale(10, 4) @ Matrix.Translation(-ORIGIN)


    def real(name, own=False):
        o = O[name]
        me = D.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        if own:
            m = o.matrix_world.copy()
            m.translation = (0, 0, 0)
            me.transform(Matrix.Scale(10, 4) @ m)
        else:
            me.transform(TO @ o.matrix_world)
        return me


    def split(me, pick):
        """Only the faces whose material passes."""
        keep = [i for i, m in enumerate(me.materials) if pick(m.name)]
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in keep], context="FACES")
        out = D.meshes.new("s")
        bm.to_mesh(out)
        bm.free()
        return out


    def lighter(o, ratio):
        d = o.modifiers.new("d", "DECIMATE")
        d.ratio = ratio
        me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        o.data = me


    A = "AST_003_"
    finish("pad_case__rim", [real(A + "codex_base")], DESK)
    finish("pad_deck__deck", [real(A + "codex_plate"), real(A + "codex_well_ring")], DESK)
    finish("pad_print__ink", [real(A + n) for n in ("codex_labels", "codex_dots", "codex_plate_line", "codex_joystick_marks")], DESK)
    finish("pad_hard__dark", [real(A + n) for n in ("codex_screws", "codex_joystick_cap", "codex_joystick_ticks", "codex_knob_collar", "codex_usb_c", "codex_feet")], DESK)
    finish("pad_knob__cap", [real(A + n) for n in ("codex_knob", "codex_joystick_base")], DESK)
    finish("pad_board__pcb", [real(A + "codex_controller")], DESK)
    finish("pad_smd__copper", [real(A + n) for n in ("codex_smd", "codex_smd_ends")], DESK)
    sw = [real(o.name) for o in O if o.name.startswith(A + "Switch_")]
    finish("pad_switch__dark", [split(m, lambda n: "Frame" in n) for m in sw], DESK)
    finish("pad_switch__clear", [split(m, lambda n: "Clear" in n) for m in sw] + [real(o.name) for o in O if o.name.startswith(A + "Stem_K_R3") or o.name.startswith(A + "Stem_K_R4")], DESK)
    finish("pad_stem__blue", [real(o.name) for o in O if o.name.startswith((A + "Stem_K_R1", A + "Stem_K_R2"))], DESK)
    finish("key_white__cap", [real(A + "Keycap_K_R3C1", True)], DESK)
    finish("key_wide__cap", [real(A + "Keycap_K_R4C23", True)], DESK)
    finish("key_frost__frost", [real(A + "Keycap_K_R2C1", True)], DESK)
    S = "AST_004_spark_"
    finish("spark_case__shell", [real(S + n) for n in ("chassis", "cover", "front_frame", "power_button", "plate_left", "plate_right", "fins_left", "fins_right")], DESK)
    finish("spark_dark__scoop", [real(S + n) for n in ("recess_left", "recess_right", "grille_back", "rear_panel", "vent_left", "vent_right", "side_screws", "feet", "port_hdmi", "port_lan", "ports_qsfp", "ports_usbc", "mark")], DESK)
    lighter(finish("spark_mesh__weave", [split(real(S + "grille"), lambda n: "Mesh" in n)], DESK), .3)
    cable = finish("cable__rubber", [real("CABLE_C01"), real("CABLE_C01_A_Plug"), real("CABLE_C01_B_Plug")], DESK, 60)
    finish("desk_mat__mat", [real("mat_body")], DESK)
    lighter(finish("desk_stitch__mat", [real("mat_stitch")], DESK), .16)
    top = D.meshes.new("t")
    top.from_pydata([(x, y, -.03) for x, y in ((-9, -3), (16, -3), (16, 8), (-9, 8))], [], [(0, 1, 2, 3)])
    finish("desk_top__oak", [top], DESK)
    path = [TO @ O["CABLE_C01"].matrix_world @ Vector(p.co[:3]) for s in O["CABLE_C01"].data.splines for p in (s.points or s.bezier_points)]
    smooth_path = []
    cu = O["CABLE_C01"].data.copy()
    cu.bevel_depth, cu.bevel_object = 0, None
    t = O.new("line", cu)
    t.matrix_world = O["CABLE_C01"].matrix_world
    sc.collection.objects.link(t)
    bpy.context.view_layer.update()
    line = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    smooth_path = [TO @ t.matrix_world @ v.co for v in line.vertices]

    # ---- six capability symbols for the caps, drawn in millimetres on the cap, facing up


    def seg(p, q, w):
        d = Vector(q) - Vector(p)
        k = Vector((-d.y, d.x)).normalized() * w / 2
        return [(p[0] + k.x, p[1] + k.y), (p[0] - k.x, p[1] - k.y), (q[0] - k.x, q[1] - k.y), (q[0] + k.x, q[1] + k.y)]




    def stroke(points, w=.5, closed=False):
        pairs = list(zip(points, points[1:] + (points[:1] if closed else [])))
        return [seg(p, q, w) for p, q in pairs if p != q] + [disc(*p, w / 2, 12) for p in points]


    def arch(x, y, r, a, b, k=14):
        return [(x + r * cos((a + (b - a) * i / k) * pi / 180), y + r * sin((a + (b - a) * i / k) * pi / 180)) for i in range(k + 1)]


    SIGN = {
        "team": stroke(arch(0, .9, 1.0, 0, 340)) + stroke(arch(0, -2.3, 1.9, 0, 180)) + stroke(arch(2.5, .4, .7, 0, 340)) + stroke(arch(2.6, -2.1, 1.2, 0, 110)) + stroke(arch(-2.5, .4, .7, 0, 340)) + stroke(arch(-2.6, -2.1, 1.2, 70, 180)),
        "laptop": stroke([(-2.1, -.9), (2.1, -.9), (2.1, 2), (-2.1, 2)], closed=True) + stroke([(-3, -1.9), (3, -1.9)], .6),
        "robot": stroke([(-2, -1.8), (2, -1.8), (2, 1.2), (-2, 1.2)], closed=True) + stroke([(0, 1.2), (0, 2.4)]) + [disc(0, 2.6, .45), disc(-.85, 0, .42), disc(.85, 0, .42)] + stroke([(-2.8, -.7), (-2.8, .4)]) + stroke([(2.8, -.7), (2.8, .4)]),
        "links": stroke([(-1, 1.1), (1, 1.1), (1, 2.6), (-1, 2.6)], closed=True) + stroke([(-3, -2.6), (-1, -2.6), (-1, -1.1), (-3, -1.1)], closed=True) + stroke([(1, -2.6), (3, -2.6), (3, -1.1), (1, -1.1)], closed=True) + stroke([(0, 1.1), (0, 0), (-2, 0), (-2, -1.1)]) + stroke([(0, 0), (2, 0), (2, -1.1)]),
        "servers": [q for y in (1.7, 0, -1.7) for q in stroke([(-2.6, y - .6), (2.6, y - .6), (2.6, y + .6), (-2.6, y + .6)], .42, True) + [disc(-1.6, y, .3), disc(-.6, y, .3)]],
        "building": stroke([(-2.8, 1), (0, 2.6), (2.8, 1)], closed=True) + [q for x in (-1.8, 0, 1.8) for q in stroke([(x, .6), (x, -1.5)], .6)] + stroke([(-2.8, -2.2), (2.8, -2.2)], .7),
    }
    for name, loops in SIGN.items():
        vs, fs = [], []
        for i, loop in enumerate(loops):
            fs.append(tuple(range(len(vs), len(vs) + len(loop))))
            vs += [(x * .01 * .95, y * .01 * .95, .0002 * (i % 5)) for x, y in loop]
        me = D.meshes.new("i")
        me.from_pydata(vs, [], fs)
        bm = bmesh.new()
        bm.from_mesh(me)
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()
        finish(f"sign_{name}__ink", [me], DESK, weld=False)

# ---------------------------------------------------------------- Sculta parts
if ONLY_PARTS:
    for o in list(O):
        O.remove(o)
before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HERE / "Sculta" / "Exports" / f"LCG0304_parts_{PV}.glb"))
groups = {}
fresh = [o for o in O if o not in before]
for o in fresh:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(o.matrix_world)
        name, surface = o.name.split(".")[0].split("__")[:2]
        groups.setdefault(f"{name}__{surface}", []).append(me)
for o in fresh:
    O.remove(o)
for name, ms in sorted(groups.items()):
    o = finish(name, ms, PARTS)
    size = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if size > 5000 and not name.startswith("gear"):
        print("HEAVY", name, size)
print("PARTS", len(groups))

# assemblies that never move apart: fewer things to draw


def assemble(name, placed):
    """placed: (part, (x, y, z), turn around z in degrees). One object per surface."""
    out = {}
    for part, at, turn in placed:
        for key, ms in groups.items():
            if key.split("__")[0] == part:
                for me in ms:
                    c = me.copy()
                    c.transform(Matrix.Translation(at) @ Matrix.Rotation(turn * pi / 180, 4, "Z"))
                    out.setdefault(key.split("__")[1], []).append(c)
    for surface, ms in out.items():
        finish(f"{name}__{surface}", ms, PARTS)


for kind in ("process", "comms", "test", "plan", "blank"):
    assemble(f"module_{kind}", [("mod_base", (0, 0, 0), 0), (f"top_{kind}", (0, 0, 0), 0)])
assemble("racks", [(p, (x, .4, z), 0) for x in (-1.25, 0, 1.25) for p, z in [("rack", 0)] + [("unit", .14 + i * .2) for i in range(7)]])
assemble("leds", [("led", (x + .3 + j * .06, .4 - .4, .14 + i * .2 + .1), 0) for x in (-1.25, 0, 1.25) for i in range(7) for j in range(2)])
for side in (-1, 1):
    xs = [side * (2.6 + 6 * i) for i in range(9)]
    hall = [("column", (x, 6.4, 0), 0) for x in xs] + [("finwall", (x + side * 3, 8.6, 0), 0) for x in xs]
    hall += [("overhead", (side * (7 + 14 * i), y, 6.5), 0) for i in range(4) for y in (-.4, 3.4)]
    hall += [("pathway", (side * (2 + 4 * i), -.25, 0), 0) for i in range(13)]
    hall += [(("station", "chamber")[i % 2], (x + side * 3, 7.1, 0), 0) for i, x in enumerate(xs)]
    assemble("hall_" + ("r" if side > 0 else "l"), hall)
for part in ("column", "finwall", "overhead", "pathway", "station", "chamber", "unit", "led", "rack", "mod_base", "top_process", "top_comms", "top_test", "top_plan", "top_blank"):
    for o in [o for o in PARTS.objects if o.name.split("__")[0] == part]:
        O.remove(o)

# ---------------------------------------------------------------- circuit boards


def prism(loop, z0, z1):
    k = len(loop)
    area = sum(loop[i][0] * loop[(i + 1) % k][1] - loop[(i + 1) % k][0] * loop[i][1] for i in range(k))
    loop = loop if area > 0 else loop[::-1]
    vs = [(x, y, z0) for x, y in loop] + [(x, y, z1) for x, y in loop]
    return vs, [tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]


def solid(items):
    vs, fs = [], []
    for v, f in items:
        fs += [tuple(i + len(vs) for i in face) for face in f]
        vs += v
    me = D.meshes.new("b")
    me.from_pydata(vs, [], fs)
    return me


def ribbon(points, w, z, h):
    """One flat track with mitred corners."""
    left, right = [], []
    for i, p in enumerate(points):
        a = Vector(points[max(0, i - 1)])
        b = Vector(points[min(len(points) - 1, i + 1)])
        p = Vector(p)
        d1 = (p - a).normalized() if i else (b - p).normalized()
        d2 = (b - p).normalized() if i < len(points) - 1 else d1
        m = Vector((-(d1 + d2).y, (d1 + d2).x)).normalized()
        k = w / 2 / max(.5, m.dot(Vector((-d1.y, d1.x))))
        left.append(tuple(p + m * k))
        right.append(tuple(p - m * k))
    return prism(right + left[::-1], z, z + h)


def chamfer(w, d, c):
    return [(-w / 2 + c, -d / 2), (w / 2 - c, -d / 2), (w / 2, -d / 2 + c), (w / 2, d / 2 - c), (w / 2 - c, d / 2), (-w / 2 + c, d / 2), (-w / 2, d / 2 - c), (-w / 2, -d / 2 + c)]


def board(name, seed, w, d, base, clear):
    """Buses of parallel tracks with 45 degree turns, vias, and small parts. `clear` keeps the middle calm."""
    rnd = random.Random(seed)
    tracks, vias, chips, metal, prints = [], [], [], [], []
    for _ in range(int(w * d / 5)):
        n, gap = rnd.choice((2, 3, 4, 6)), .13
        x, y = rnd.uniform(-w / 2, w / 2) * .94, rnd.uniform(-d / 2, d / 2) * .92
        turn = rnd.choice((-1, 1))
        a, b, c = rnd.uniform(.8, 3), rnd.uniform(.3, 1.4), rnd.uniform(.8, 3)
        side = rnd.random() < .5
        for i in range(n):
            q = i * gap
            line = [(x - a, y + q), (x + q * .414 * -turn, y + q), (x + b + q * .414 * -turn, y + q + b * turn), (x + b + c, y + q + b * turn)]
            line = [(v, u * d / w) if side else (u, v) for u, v in line]
            if any(abs(u) > w / 2 - .15 or abs(v) > d / 2 - .15 for u, v in line):
                continue
            tracks.append(ribbon(line, .05, 0, .006))
            vias += [line[0], line[-1]]
    small = []
    for _ in range(int(w * d / 2.2)):
        x, y = rnd.uniform(-w / 2, w / 2) * .95, rnd.uniform(-d / 2, d / 2) * .93
        if abs(x) < clear[0] and abs(y) < clear[1] or any(hypot(x - u, y - v) < .55 for u, v in small):
            continue
        small.append((x, y))
        s = rnd.uniform(.8, 1.25)
        quarter = rnd.random() < .5

        def at(ww, dd, px, py):
            px, py, ww, dd = (py, px, dd, ww) if quarter else (px, py, ww, dd)
            return [(x + px - ww / 2, y + py - dd / 2), (x + px + ww / 2, y + py - dd / 2), (x + px + ww / 2, y + py + dd / 2), (x + px - ww / 2, y + py + dd / 2)]
        if rnd.random() < .22:
            chips.append(prism(at(.46 * s, .3 * s, 0, 0), .02, .12))
            metal += [prism(at(.04, .1, (-.17 + i * .085) * s, k * .19 * s), 0, .035) for i in range(5) for k in (-1, 1)]
            prints.append(prism(at(.05, .05, -.16 * s, -.08 * s), .12, .122))
        else:
            chips.append(prism(at(.12 * s, .09 * s, 0, 0), 0, .07))
            metal += [prism(at(.045 * s, .095 * s, k * .08 * s, 0), 0, .074) for k in (-1, 1)]
        if rnd.random() < .5:
            prints.append(prism(at(.14, .012, 0, .3 * s), 0, .003))
    holes = [(sx * (w / 2 - .4), sy * (d / 2 - .4)) for sx in (-1, 1) for sy in (-1, 1)]
    body = solid([prism(chamfer(w, d, .25), -.16, 0)])
    finish(f"{name}__{base}", [body], PARTS, weld=False)
    finish(f"{name}__track", [solid(tracks)], PARTS, weld=False)
    finish(f"{name}__pad", [solid([prism(disc(x, y, .055, 14), 0, .009) for x, y in vias] + [prism(disc(x, y, .2, 28), 0, .01) for x, y in holes] + metal)], PARTS, weld=False)
    finish(f"{name}__chip", [solid(chips + [prism(disc(x, y, .024, 10), .009, .0105) for x, y in vias])], PARTS, weld=False)
    finish(f"{name}__print", [solid(prints)], PARTS, weld=False)


board("board_a", 3, 14, 12, "pcb", (3.3, 2.2))
board("board_b", 8, 14, 12, "pcb", (3.3, 2.2))
board("board_d", 21, 26, 20, "black", (2.2, 1.6))

# ---------------------------------------------------------------- the giant multilayer board everything stands on
FW, FD, P = 112, 36, 5.6
plates, inner = [], []
for i in range(20):
    for j in range(7):
        x, y, a, b = -FW / 2 + P * (i + .5), -FD / 2 + P * (j + .5) - 1.6, P / 2 - .05, P / 2 - .075
        for z0, z1, g in ((-.17, -.1, .0), (-.085, 0, .02)):      # two layers with a dark gap between them
            aa, bb = a - g, b - g
            vs = [(x + sx * aa, y + sy * aa, z0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + sx * aa, y + sy * aa, z1 - .025) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] \
                + [(x + sx * bb, y + sy * bb, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            plates.append((vs, [(8, 9, 10, 11)] + [(k + 4 * r, (k + 1) % 4 + 4 * r, 4 + (k + 1) % 4 + 4 * r, 4 + k + 4 * r) for r in (0, 1) for k in range(4)]))
        # copper of the inner layer, seen in the joints
        inner += [([(x - P / 2, y - P / 2 + o, -.1), (x + P / 2, y - P / 2 + o, -.1), (x + P / 2, y - P / 2 + o + .03, -.1), (x - P / 2, y - P / 2 + o + .03, -.1)], [(0, 1, 2, 3)]) for o in (-.04, .01)]
rnd = random.Random(34)
tracks, vias, chips = [], [], []
for i in range(20):
    for j in range(7):
        cx, cy = -FW / 2 + P * (i + .5), -FD / 2 + P * (j + .5) - 1.6
        if cy > 9:
            continue
        for _ in range(3):      # buses stay on their own plate and turn at 45 degrees
            n, gap, turn = rnd.choice((3, 4, 6, 8)), .1, rnd.choice((-1, 1))
            y0, x1, rise = rnd.uniform(-2.2, 2.2), rnd.uniform(-1.4, 1.4), rnd.uniform(.4, 1.3)
            side = rnd.random() < .4
            for q in (k * gap for k in range(n)):
                line = [(-2.55, y0 + q), (x1 - q * .414 * turn, y0 + q), (x1 + rise - q * .414 * turn, y0 + q + rise * turn), (2.45, y0 + q + rise * turn)]
                if any(abs(v) > 2.6 for _, v in line):
                    continue
                line = [(cx + (v if side else u), cy + (u if side else v)) for u, v in line]
                tracks.append(ribbon(line, .036, 0, .004))
                vias.append(line[-1])
        for _ in range(3):
            x, y, s = cx + rnd.uniform(-2.3, 2.3), cy + rnd.uniform(-2.3, 2.3), rnd.uniform(.07, .16)
            chips.append(prism([(x - s, y - s * .6), (x + s, y - s * .6), (x + s, y + s * .6), (x - s, y + s * .6)], 0, .02))
under = D.meshes.new("u")
under.from_pydata([(x, y, -.18) for x, y in ((-58, -20), (58, -20), (58, 20), (-58, 20))], [], [(0, 1, 2, 3)])
finish("floor__floor", [solid(plates)], PARTS, weld=False)
finish("floor__track", [solid(tracks + inner)], PARTS, weld=False)
finish("floor__pad", [solid([([(u, v, .006) for u, v in disc(x, y, .045, 10)], [tuple(range(10))]) for x, y in vias])], PARTS, weld=False)
finish("floor__chip", [solid(chips)], PARTS, weld=False)
finish("floor__rubber", [under], PARTS, weld=False)

# ---------------------------------------------------------------- clean up, export, save
keep = set(DESK.objects) | set(PARTS.objects)
for o in [o for o in O if o not in keep]:
    O.remove(o)
OUT.mkdir(parents=True, exist_ok=True)
if not ONLY_PARTS:
    (OUT / "cable.json").write_text(json.dumps([[round(p.x, 3), round(p.z, 3), round(-p.y, 3)] for p in smooth_path], separators=(",", ":")), encoding="utf-8")
for c, file in ((DESK, "desk.glb"), (PARTS, "parts.glb"))[ONLY_PARTS:]:
    bpy.ops.object.select_all(action="DESELECT")
    for o in c.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = c.objects[0]
    for draco, target in ((True, OUT / file), (False, HERE / "Exports_Raw" / file)):
        target.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_texcoords=False,
                                  export_draco_mesh_compression_enable=draco, export_draco_position_quantization=15, export_draco_normal_quantization=10)
    print("GLB", file, (OUT / file).stat().st_size, "objects", len(c.objects), "tris", sum(len(p.vertices) - 2 for o in c.objects for p in o.data.polygons))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
print("SAVED", BLEND)
