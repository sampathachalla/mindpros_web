"""LCG07: the endless scene on the upright desk monitor (owner, 2026-12-27; website: Scene0000.jsx). Over the chip of the
monitor's own board a light builds one metal sign after another: Texas, signed contract, public building, identity card,
people. Every sign starts and ends with the empty chip, so any order of the five plays without a cut.
Opens World/LCG07_monitor_world_v001.blend and never saves it. Pictures already there are kept.
  blender -b --factory-startup --python-exit-code 3 -P monitor_loop_v001.py -- OUT all/STEP | 20,95,170 W H SAMPLES"""
import math
import sys
import time
from pathlib import Path

ARGS = sys.argv[sys.argv.index("--") + 1:]
HERE = Path(__file__).resolve().parent
OUT = Path(ARGS[0])
# monitor_film_v002.py runs its last part when it is read: only what stands above it is taken over
code = (HERE / "monitor_film_v002.py").read_text(encoding="utf-8").split("# ================================================================\nOUT = ")[0]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["loop"]
__file__ = str(HERE / "monitor_film_v002.py")
exec(compile(code, __file__, "exec"))

EACH, STATE = 75, 20.5                                           # pictures per sign (5 s); the board just before the light reaches the chip
WIDE, FOOT = 40., 9.                                             # mm: size of a sign, height of its foot over the board


def ring(x, y, r, n=40):
    return [(x + r * math.cos(k / n * math.tau), y + r * math.sin(k / n * math.tau)) for k in range(n)]


def box(x, y, w, h, r=0.):
    if not r:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    return [(cx + r * math.cos(math.radians(a0 + a)), cy + r * math.sin(math.radians(a0 + a)))
            for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)) for a in range(0, 91, 15)]


def body(x, y, r, h):                                            # shoulders of a person
    return [(x - r, y), (x + r, y)] + [(x + r * math.cos(math.radians(a)), y + h - r + r * math.sin(math.radians(a))) for a in range(0, 181, 12)]


def signature():
    return [(-10 + 17 * k / 60, 7 + 2.6 * math.sin(k / 60 * 21) * (1 - k / 75)) for k in range(61)]


def signs():                                                     # name: solid shapes, lines of light on their front
    t = STORY["texas"]
    lo, hi = min(p[0] for p in t), max(p[0] for p in t)
    k, low = WIDE / (hi - lo), min(p[1] for p in t)
    texas = [((p[0] - (lo + hi) / 2) * k, (p[1] - low) * k) for p in t]
    return dict(
        texas=([texas], []),
        doc=([[(-15, 0), (15, 0), (15, 32), (7, 40), (-15, 40)]],
             [[(7, 40), (7, 32), (15, 32)], [(-10, 33), (2, 33)], [(-10, 28), (10, 28)], [(-10, 23), (10, 23)], [(-10, 18), (4, 18)], signature()]),
        hall=([[(-21, 26), (21, 26), (21, 29), (0, 39), (-21, 29)], *[box(x - 2.6, 7, 5.2, 18) for x in (-15.5, -5.2, 5.2, 15.5)], box(-19.5, 3.2, 39, 3), box(-22, 0, 44, 2.6)],
              [ring(0, 32, 2)]),
        card=([box(-21, 3, 42, 30, 3)], [[(-21, 27), (21, 27)], ring(-11, 18.5, 3.4), body(-11, 7, 6, 6.5), [(1, 21), (16, 21)], [(1, 15.5), (16, 15.5)], [(1, 10), (10, 10)]]),
        people=([ring(-14, 23.5, 4.2), body(-14.5, 3, 6.3, 14.5), ring(14, 23.5, 4.2), body(14.5, 3, 6.3, 14.5), ring(0, 29.5, 5.4), body(0, 0, 7.4, 22)], []))


def level(m, up=None):                                           # the material exists up to a height: a light builds it and takes it away
    N, L, op = m.node_tree.nodes, m.node_tree.links, maths(m)
    new = lambda k: N.new("ShaderNode" + k)
    geo, sep, head = new("NewGeometry"), new("SeparateXYZ"), new("Value")
    L.new(geo.outputs["Position"], sep.inputs[0])
    d = op("SUBTRACT", head.outputs[0], sep.outputs[2])
    here, edge = op("GREATER_THAN", d, 0.), op("EXPONENT", op("MULTIPLY", d, -.9))
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    was = out.inputs[0].links[0].from_socket
    fire, both, clear, blend = new("Emission"), new("AddShader"), new("BsdfTransparent"), new("MixShader")
    fire.inputs[0].default_value = (1, .27, .02, 1)
    L.new(op("MULTIPLY", edge, 5.), fire.inputs[1])
    L.new(was, both.inputs[0]), L.new(fire.outputs[0], both.inputs[1])
    L.new(here, blend.inputs[0]), L.new(clear.outputs[0], blend.inputs[1]), L.new(both.outputs[0], blend.inputs[2]), L.new(blend.outputs[0], out.inputs[0])
    return head.outputs[0]


def curve(name, shapes, mat, solid, z=0.):
    cu = bpy.data.curves.new(name, "CURVE")
    for pts, closed in shapes:
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, (x, y) in zip(s.points, pts):
            p.co = (x, y, 0 if solid else z, 1)
        s.use_cyclic_u = closed
    if solid:
        cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = "2D", "BOTH", 1.3, .35, 2, -.35
    else:
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .26, 2
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    return o


OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(WORLD))
S, O, M = setup(*map(int, ARGS[2:5])), bpy.data.objects, bpy.data.materials
pose = poser()
chip = next(o for o in O if o.name.startswith("lid_top"))
c = chip.matrix_world @ (sum((Vector(v) for v in chip.bound_box), Vector()) / 8)
steel = M.new("loop_steel")
steel.use_nodes = True
b = steel.node_tree.nodes["Principled BSDF"].inputs
b["Base Color"].default_value, b["Metallic"].default_value, b["Roughness"].default_value = (.30, .33, .38, 1), 1, .34
gold = M.new("loop_gold")
gold.use_nodes = True
N = gold.node_tree.nodes
N.clear()
e, o_ = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
e.inputs[0].default_value, e.inputs[1].default_value = (1, .30, .012, 1), 2.
gold.node_tree.links.new(e.outputs[0], o_.inputs[0])
heads = level(steel), level(gold)
stand = bpy.data.objects.new("stand", None)
S.collection.objects.link(stand)
stand.location = (c.x, c.y, FOOT)
groups = []
for name, (solids, lines) in signs().items():
    parts = [curve("s_" + name, [(p, True) for p in solids], steel, True),
             *[curve("g_" + name, [(p, True) for p in solids], gold, False, z) for z in (1.72, -1.72)]]
    if lines:
        parts.append(curve("l_" + name, [(p, len(p) in (40, 18)) for p in lines], gold, False, 1.8))
    for o in parts:
        o.parent, o.rotation_euler = stand, (math.radians(90), 0, 0)
    groups.append(parts)


def lamp(name, at, sx, sy, watts, col):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y, li.color, li.energy = "RECTANGLE", sx, sy, col, watts
    o = O.new(name, li)
    S.collection.objects.link(o)
    o.location = c + Vector(at)
    o.rotation_euler, o.visible_camera = (c + Vector((0, 0, 28)) - o.location).to_track_quat("-Z", "Y").to_euler(), False
    return o


lamp("loop_key", (-70, -90, 95), 60, 90, 2.6e5, (.92, .96, 1))
lamp("loop_rim", (85, 45, 60), 25, 110, 1.3e5, (.20, .46, 1))
under = lamp("loop_under", (0, -6, 6), 30, 6, 0, (1, .45, .12))
main = json.loads(S["paths"])["main"]
beads = []
for k in range(3):                                               # light that keeps running to the chip
    me = bpy.data.curves.new(f"bead{k}", "CURVE")
    me.dimensions, me.bevel_depth, me.bevel_resolution = "3D", .3, 3
    s = me.splines.new("POLY")
    s.points.add(11)
    m = M.new(f"bead{k}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Emission Color"].default_value = (1, .42, .08, 1)
    me.materials.append(m)
    o = O.new(f"bead{k}", me)
    S.collection.objects.link(o)
    beads.append((o, s, b["Emission Strength"]))


def on_path(h):
    acc, pts = main["acc"], main["pts"]
    h = clamp(h, 0, acc[-1])
    i = max(0, next(k for k, a in enumerate(acc) if a >= h) - 1)
    u = (h - acc[i]) / (acc[i + 1] - acc[i])
    return mix(pts[i][0], pts[i + 1][0], u), mix(pts[i][1], pts[i + 1][1], u), main["z"] + .5


pose(STATE)
for name in ("spill_main",):
    O[name].data.energy = 0
top = FOOT + 43
todo = range(0, EACH * 5, int(ARGS[1][4:])) if ARGS[1].startswith("all/") else [int(v) for v in ARGS[1].split(",")]
for i in todo:
    if (OUT / f"f_{i:05}.png").exists():
        continue
    a, k, t = time.time(), i // EACH, i % EACH / 15
    up = ss(.15, 1.9, t) * (1 - ss(4.15, 4.95, t))
    for h in heads:
        h.default_value = mix(FOOT - 3, top, up)
    for n, parts in enumerate(groups):
        for o in parts:
            o.hide_render = n != k or up <= 0
    stand.rotation_euler[2] = math.radians(mix(-40, 34, t / 5))
    under.data.energy = 2.2e4 * (ss(0, .5, t) * (1 - ss(1.4, 2.6, t)) + .35 * ss(1.4, 2.6, t) * (1 - ss(4.3, 5, t)) + .9 * ss(3.9, 4.4, t) * (1 - ss(4.5, 5, t)))
    for n, (o, s, glow) in enumerate(beads):
        u = (t / 5 + n / 3) % 1
        for j, p in enumerate(s.points):
            p.co, p.radius = (*on_path(u * main["acc"][-1] - j * .9), 1), 1 - j / 13
        glow.default_value = 26 * ss(0, .08, u) * (1 - ss(.94, 1, u))
    eye, look = c + Vector((0, -128, 42)), Vector((c.x, c.y, 41))
    aim(eye, look, 46, .5)
    bpy.ops.render.render()
    save(OUT / f"f_{i:05}")
    print(f"PICTURE {i} {time.time() - a:.1f}s", flush=True)
print("DONE", flush=True)
