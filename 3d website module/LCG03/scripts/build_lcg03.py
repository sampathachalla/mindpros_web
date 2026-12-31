"""LCG03: the Codex Micro comes together out of its 18 floating parts, one part of the text at a time.
It goes on from the last picture of the opening of LCG03 in LCG00 (marker LCG03_OPEN_END) and stops with the large key pressed.
The world behind that key is a scene of its own.

  blender -b LCG00_desk_parts_v002.blend --factory-startup -P build_lcg03.py -- OUT.blend OUT_STORY.json
The LCG00 file is only read. Nothing is rendered.

Frame 1 here = LCG03_OPEN_END there: same camera, same light, same place of every part.
The top plate is two pieces, because a solid plate cannot go over keys that are in place:
  deck   under the switches, moves with them (part of the switch assembly)
  cover  the visible white cover with an opening for every key, dial and joystick; goes on in S03
Together they have the outside of the plate of LCG00."""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import key_icons as KI  # noqa: E402

OUT, STORY = sys.argv[sys.argv.index("--") + 1:][:2]
D, S = bpy.data, bpy.context.scene
FPS, STEP = 30, 2

# ---------------------------------------------------------------- timing (frames)
S01, S02, KEYS, KEY, TOGETHER, S03, S04A, S04B, S04C, DONE, S05, END = 1, 331, 541, 120, 1261, 1321, 1561, 1681, 1831, 1981, 2191, 2280
DARK = (12, 84)                                             # the room goes, the universe stays
SELECT, HERO, ABOVE, LOCK, HOLD = 0, 36, 68, 82, 112        # one capability, from its first frame
PRESS = 2236
SPIN = math.radians(-1.3)                                   # the circle of LCG00, a frame
MIDDLE = Vector((-.15, -.55, 1.28))                         # its middle, and the middle of the finished item
FROSTED = ["K_R1C2", "K_R1C3", "K_R2C1", "K_R2C2", "K_R2C3", "K_R2C4"]      # capability 01 to 06
WHITE = ["K_R3C1", "K_R3C2", "K_R3C3", "K_R3C4", "K_R4C4", "K_R4C23"]       # A; B, B, B; C, C
CAPS = FROSTED + WHITE
BODY = ["base", "board", "switches", "knob", "joystick"]

# ---------------------------------------------------------------- 1. LCG00 stands still at the end of the opening
START = next(m.frame for m in S.timeline_markers if m.name == "LCG03_OPEN_END")
S.frame_set(START)
bpy.context.view_layer.update()
item = D.objects["ITEM_CODEX"]
air = item.matrix_world.copy()
parts = {o.name[11:].replace("Keycap_", ""): o for o in S.objects if o.name.startswith("PART_CODEX_")}
assert len(parts) == 18 and set(parts) == set(BODY + CAPS + ["plate"]), sorted(parts)
first = {n: o.matrix_world.copy() for n, o in parts.items()}
cam, look = D.objects["CAM_LCG00"], D.objects["CAM_LCG00_LOOK"]
cam0, look0, stop0 = cam.matrix_world.translation.copy(), look.matrix_world.translation.copy(), cam.data.dof.aperture_fstop
S.frame_set(next(m.frame for m in S.timeline_markers if m.name == "LCG03_ON_DESK"))
bpy.context.view_layer.update()
home = item.matrix_world.copy()
rest = {n: home.inverted() @ o.matrix_world for n, o in parts.items()}      # places in the finished item
S.frame_set(START)
bpy.context.view_layer.update()
for block in (D.objects, D.materials, D.lights, D.cameras, D.curves, D.meshes, D.worlds, D.node_groups):
    for d in block:
        for x in (d, getattr(d, "node_tree", None)):
            if x and x.animation_data:
                x.animation_data_clear()                    # the values of this frame stay
S.timeline_markers.clear()
for d in (S, S.world):
    d.animation_data_clear()
bpy.context.view_layer.update()

LCG = D.collections.new("LCG03")
S.collection.children.link(LCG)
codex = {o for p in parts.values() for o in p.children_recursive}

# ---------------------------------------------------------------- 2. the plate in two: deck and cover (mm in the item)
plate = D.objects["AST_003_codex_plate"]
to_item = rest["plate"] @ first["plate"].inverted() @ plate.matrix_world       # plate -> its place in the finished item, m
SPLIT = 20.6
at = {n: rest[n].translation * 1000 for n in CAPS + ["knob", "joystick"]}


def outline(w, d, r, n=8):
    pts = []
    for cx, cy, a0 in ((w - r, d - r, 0), (r - w, d - r, 90), (r - w, r - d, 180), (w - r, r - d, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts


def holes(gap):
    """The openings of the cover (gap 0); a bit smaller, what fills them on the deck. They are as large as what must pass them."""
    out = []
    for n in FROSTED:
        out.append((at[n], outline(10.15 - gap, 10.15 - gap, 2.4)))
    for n in WHITE:                                         # these keys come after the cover: only the switch passes
        w = 15.75 if n == "K_R4C23" else 8.35
        out.append((at[n], outline(w - gap, 8.85 - gap, 1.2)))
    out.append((at["knob"], [((10.6 - gap) * math.cos(i * math.tau / 64), (10.6 - gap) * math.sin(i * math.tau / 64)) for i in range(64)]))
    out.append((at["joystick"], outline(9.95 - gap, 9.95 - gap, 2.0)))
    return out


def solid(name, shapes, z0, z1):
    bm = bmesh.new()
    for c, pts in shapes:
        lo = [bm.verts.new((c.x + x, c.y + y, z0)) for x, y in pts]
        hi = [bm.verts.new((c.x + x, c.y + y, z1)) for x, y in pts]
        bm.faces.new(lo[::-1])
        bm.faces.new(hi)
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = D.objects.new(name, me)
    LCG.objects.link(ob)
    return ob


def cut(ob, tool, how):
    m = ob.modifiers.new("cut", "BOOLEAN")
    m.object, m.operation, m.solver = tool, how, "EXACT"
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = me


def in_mm(name):
    me = plate.data.copy()
    me.transform(Matrix.Scale(1000, 4) @ to_item)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = D.objects.new(name, me)
    LCG.objects.link(ob)
    return ob


big = lambda z0, z1: [(Vector((0, 0, 0)), [(-80, -80), (80, -80), (80, 80), (-80, 80)])]
cover, deck, pads = in_mm("CODEX_cover"), in_mm("CODEX_deck"), in_mm("CODEX_pads")
tools = [solid("t_low", big(0, 0), 0, SPLIT), solid("t_high", big(0, 0), SPLIT - .05, 60), solid("t_open", holes(0), 10, 40), solid("t_pads", holes(.08), SPLIT - .4, 40)]
cut(cover, tools[0], "DIFFERENCE")
cut(cover, tools[2], "DIFFERENCE")
cut(deck, tools[1], "DIFFERENCE")
cut(pads, tools[3], "INTERSECT")
for ob in (cover, deck, pads):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    zs, ne, vol = [v.co.z for v in bm.verts], sum(not e.is_manifold for e in bm.edges), bm.calc_volume()
    print("PLATE", ob.name, "z", round(min(zs), 2), round(max(zs), 2), "open edges", ne, "mm3", round(vol))
    assert vol > 100 and ne == 0, ob.name
    bm.free()
    ob.data.transform(to_item.inverted() @ Matrix.Scale(.001, 4))
    ob.data.materials.clear()
    ob.data.materials.append(plate.data.materials[0])
    for p in ob.data.polygons:
        p.use_smooth = False
for t in tools:
    D.objects.remove(t)
OPEN = holes(0)


def hang(ob, holder):
    """Into a part, where it is now."""
    m = ob.matrix_world.copy()
    ob.parent, ob.matrix_parent_inverse = holder, Matrix.Identity(4)
    ob.matrix_basis = holder.matrix_world.inverted() @ m


def empty(name, m, size=.03):
    ob = D.objects.new(name, None)
    ob.empty_display_type, ob.empty_display_size, ob.rotation_mode, ob.matrix_world = "SPHERE", size, "QUATERNION", m
    LCG.objects.link(ob)
    return ob


parts["cover"] = parts.pop("plate")
parts["cover"].name = "PART_CODEX_cover"
first["cover"], rest["cover"] = first.pop("plate"), rest.pop("plate")
first["deck"], rest["deck"] = first["cover"].copy(), rest["cover"].copy()
parts["deck"] = empty("PART_CODEX_deck", first["deck"])
bpy.context.view_layer.update()
for ob, n in ((cover, "cover"), (deck, "deck"), (pads, "deck")):
    ob.parent, ob.matrix_basis = parts[n], first[n].inverted() @ plate.matrix_world
    codex.add(ob)
codex.discard(plate)
D.objects.remove(plate)
for ob in [o for o in codex if o.parent == parts["cover"] and o.name.split("codex_")[-1] in ("labels", "dots", "smd", "smd_ends", "leds")]:
    m = Matrix.Scale(1000, 4) @ first["cover"].inverted() @ ob.matrix_world
    for v in ob.data.vertices:                              # nothing printed may hang over an opening
        q = m @ v.co + rest["cover"].translation * 1000
        for c, pts in OPEN:
            w, d = max(p[0] for p in pts), max(p[1] for p in pts)
            assert not (abs(q.x - c.x) < w - .05 and abs(q.y - c.y) < d - .05), ("over an opening", ob.name, tuple(q))

# ---------------------------------------------------------------- 3. light of the keys: a contact ring under each, and the caps themselves
MINT = (.10, .95, .72, 1)
glow = {}                                                   # key: [(node tree, socket, full)]


def ring_mesh(name, w, d, t, h):
    a, b = outline(w, d, 1.0, 5), outline(w - t, d - t, .8, 5)
    bm = bmesh.new()
    loops = [[bm.verts.new((x / 1000, y / 1000, z / 1000)) for x, y in p] for p, z in ((a, 0), (a, h), (b, h), (b, 0))]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        for k in range(4):
            q, r = loops[k], loops[(k + 1) % 4]
            bm.faces.new((q[i], q[j], r[j], r[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


for n in CAPS:
    m = D.materials.new("MP_LCG03_Contact_" + n)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.55, .42, .18, 1), .3
    b.inputs["Metallic"].default_value, b.inputs["Emission Color"].default_value = 1, MINT
    b.inputs["Emission Strength"].default_value = 0
    glow[n] = [(m.node_tree, b.inputs["Emission Strength"], 9)]
    me = ring_mesh("LCG03_contact_" + n, 15.6 if n == "K_R4C23" else 8.2, 8.7, .38, .35)
    me.materials.append(m)
    ob = D.objects.new("LCG03_contact_" + n, me)
    LCG.objects.link(ob)
    ob.parent = parts["switches"]
    ob.matrix_basis = rest["switches"].inverted() @ Matrix.Translation((at[n].x / 1000, at[n].y / 1000, .02202))
    codex.add(ob)
    cap = D.objects["AST_003_Keycap_" + n]
    slot = cap.material_slots[0]
    mat = slot.material.copy()                              # one of its own for each cap, on the object: the meshes stay shared
    mat.name = f"MP_LCG03_Cap_{n}"
    slot.link = "OBJECT"
    slot.material = mat
    b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    s = b.inputs["Emission Strength"]
    for link in list(s.links):
        mat.node_tree.links.remove(link)
    b.inputs["Emission Color"].default_value, s.default_value = MINT, 0
    glow[n].append((mat.node_tree, s, .40 if n in FROSTED else .10))


def key_value(tree, socket, frame, value):
    socket.default_value = value
    socket.keyframe_insert("default_value", frame=frame)


def light(n, *keys):
    for frame, level in keys:
        for tree, socket, full in glow[n]:
            key_value(tree, socket, frame, full * level)


# ---------------------------------------------------------------- 4. places
TOWARD = Vector((0, -.95, .31)).normalized()                # from the middle to the camera of LCG00
UP = TOWARD.cross(Vector((1, 0, 0)))
UP = UP if UP.z > 0 else -UP
view = lambda r, u, d: MIDDLE + Vector((r, 0, 0)) + UP * u + TOWARD * d
turn_air = air.to_quaternion()
face = Matrix((Vector((1, 0, 0)), UP, TOWARD)).transposed().to_quaternion()          # lies flat before the camera, top to it
place = lambda p, q: Matrix.Translation(p) @ q.to_matrix().to_4x4()
seated = {n: air @ m for n, m in rest.items()}
raised = lambda n, z: air @ Matrix.Translation((0, 0, z)) @ rest[n]
spot = lambda n: seated[n].translation


def smooth(a, b, f):
    x = min(1, max(0, (f - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def between(a, b, u):
    return a if u <= 0 else b if u >= 1 else place(a.translation.lerp(b.translation, u), a.to_quaternion().slerp(b.to_quaternion(), u))


AXIS = (first["switches"].translation - MIDDLE).cross(first["K_R1C2"].translation - MIDDLE)
lean = Matrix.Rotation(math.radians(-10), 3, "Y") @ Matrix.Rotation(math.radians(40), 3, "X")       # the circle of LCG00
AXIS = lean @ Vector((0, 0, 1))


def circle(n, f):
    """The circle of LCG00 turns on."""
    if n == "base":
        return first[n]
    return Matrix.Translation(MIDDLE) @ Matrix.Rotation(SPIN * (f - 1), 4, AXIS) @ Matrix.Translation(-MIDDLE) @ first[n]


rnd = random.Random(3)
bpy.context.view_layer.update()
radius = {n: max((parts[n].matrix_world.inverted() @ (o.matrix_world @ Vector(c))).length for o in ([*parts[n].children_recursive]) if o.type == "MESH" for c in o.bound_box) for n in parts}
CAMERA = [  # frame, camera, looks at, f-stop: S01 as (right, up, toward) from the middle
    (150, (-.05, .01, .36), (-.13, -.05, 0), 11), (200, (.0, .05, .31), (.13, .09, .02), 11), (240, (.04, .0, .27), (.02, .02, -.06), 11), (272, (.02, -.03, .25), (.12, -.09, -.10), 11)]
floats = {"base": (.13, -.10, -.10), "board": (-.15, -.06, .0), "switches": (.15, .11, .02), "cover": (-.09, .14, -.13)}
track = []
for a, b in zip([(1, (0, 0, .66), 0, 0)] + CAMERA, CAMERA + [(331, (.05, .05, .60), 0, 0)]):
    track += [Vector(a[1]).lerp(Vector(b[1]), i / 12) for i in range(13)]
for n in ["knob", "joystick"] + CAPS:                       # the small ones: anywhere there is room, not in the way of the camera
    for _ in range(20000):
        p = Vector((rnd.uniform(-.24, .24), rnd.uniform(-.13, .15), rnd.uniform(-.20, .19)))
        if abs(p.x) < (.62 - p.z) * .46 and abs(p.y) < (.62 - p.z) * .25 and all((p - Vector(q)).length > radius[n] + radius[o] + .012 for o, q in floats.items()) and min((p - q).length for q in track) > .075:
            floats[n] = tuple(p)
            break
    assert n in floats, n
spinning = {n: (Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.3, 1))).normalized(), math.radians(rnd.choice((-1, 1)) * (rnd.uniform(.22, .38) if n in BODY[:3] + ["cover"] else rnd.uniform(.5, 1.0)))) for n in parts}


def floating(n, f):
    axis, rate = spinning[n]
    bob = .003 * math.sin(f / 40 + spinning[n][1] * 900)
    r = floats[n]
    return place(view(r[0], r[1] + bob, r[2]), Quaternion(axis, rate * f) @ first[n].to_quaternion())


APART = {"base": -.052, "board": .004, "switches": .027, "deck": .027, "knob": .048, "joystick": .048, "cover": .068, **{n: .086 + .005 * (i % 3) for i, n in enumerate(CAPS)}}
exploded = {n: raised(n, z) for n, z in APART.items()}
# on the way into and out of the row the keys pass a wide, open layout above it
wide = {n: air @ Matrix.Translation((at[n].x * .0013, at[n].y * .0013, APART[n] + .035)) @ rest[n] for n in CAPS}
wide["cover"] = raised("cover", .125)

wait = {n: (-.165 + .066 * i, .135, -.12) for i, n in enumerate(FROSTED)}
wait.update({n: (-.215 + .086 * i, .205, -.20) for i, n in enumerate(WHITE)})
wait["cover"] = (.0, .27, -.40)


def waiting(n, f):
    axis, rate = spinning[n]
    r = wait[n]
    sway = Quaternion(Vector((1, 0, 0)), .30 * math.sin(f / 47 + rate * 700)) @ Quaternion(Vector((0, 1, 0)), .35 * math.sin(f / 59 + rate * 1100))
    return place(view(r[0], r[1] + .003 * math.sin(f / 38 + rate * 900), r[2]), sway @ Quaternion(TOWARD, rate * .5 * (f - S02)) @ face)


def chain(f, start, *steps):
    """start(f), then one place after the other: (from frame, to frame, place)."""
    m = start
    for a, b, p in steps:
        if f <= a:
            break
        m = between(m, p, smooth(a, b, f))
    return m


def settle(f, lock):
    """A key goes 1.2 mm deeper as it locks and comes back."""
    return -.0012 * (smooth(lock - 2, lock + 2, f) - smooth(lock + 2, lock + 10, f))


COVER_NEAR = place(view(.02, .125, .13), Quaternion(Vector((1, 0, 0)), math.radians(-14)) @ Quaternion(Vector((0, 1, 0)), math.radians(10)) @ face)
BODY_IN = {"base": (340, 405), "board": (372, 440), "switches": (410, 478), "deck": (410, 478), "knob": (446, 508), "joystick": (456, 518)}
WHITE_IN = {"K_R3C1": (S04A + 6, S04A + 46, S04A + 74, None),
            "K_R3C2": (S04B + 4, S04B + 46, S04B + 92, (-.17, .035, .05)), "K_R3C3": (S04B + 4, S04B + 46, S04B + 92, (.0, .15, .03)), "K_R3C4": (S04B + 4, S04B + 46, S04B + 92, (.17, .045, .05)),
            "K_R4C4": (S04C + 4, S04C + 48, S04C + 90, (.10, .06, .07)), "K_R4C23": (S04C + 4, S04C + 48, S04C + 90, (-.06, .05, .08))}
LOCKS = {n: KEYS + i * KEY + LOCK for i, n in enumerate(FROSTED)}
LOCKS.update({n: v[2] for n, v in WHITE_IN.items()})


def plan(n, f):
    i = list(parts).index(n)
    if n == "deck":                                         # leaves the cover and joins the switches while both float
        on_cover, on_switches = pose("cover", f), pose("switches", f) @ rest["switches"].inverted() @ rest["deck"]
        if f <= 60:
            return on_cover
        out = on_cover @ Matrix.Translation((0, 0, -.075))
        below = on_switches @ Matrix.Translation((0, 0, -.05))
        return between(between(between(on_cover, out, smooth(60, 96, f)), below, smooth(88, 138, f)), on_switches, smooth(126, 160, f))
    m = between(circle(n, f), floating(n, f), smooth(14 + i % 6 * 3, 104 + i % 6 * 3, f))
    if f > 262:
        k = 262 + (i * 5) % 18
        if n in wide:
            m = between(m, wide[n], smooth(k - 12, k + 26, f))
        m = between(m, exploded[n], smooth(k + 12 if n in wide else k, k + 46, f))
    if n in BODY:
        return between(m, seated[n], smooth(*BODY_IN[n], f)) if f > 330 else m
    if f <= 336:
        return m
    m = between(m, wide[n], smooth(336, 370, f)) if n != "cover" else m
    m = between(m, waiting(n, f), smooth(336 if n == "cover" else 354 + i % 5 * 4, 396 if n == "cover" else 420 + i % 5 * 4, f))
    if n == "cover":
        return chain(f, m, (S03 + 2, S03 + 56, COVER_NEAR), (S03 + 138, S03 + 184, raised(n, .062)), (S03 + 182, S03 + 218, seated[n]))
    lock = LOCKS[n]
    down = raised(n, settle(f, lock))
    if n == "K_R4C23" and f > DONE:                         # the click that ends the scene: 2 mm, and it stays down
        return raised(n, -.002 * smooth(PRESS, PRESS + 9, f))
    if n in FROSTED:
        s = KEYS + FROSTED.index(n) * KEY
        p = spot(n)
        hero = place(p + Vector((-.012, 0, 0)) + UP * .045 + TOWARD * .085,
                     Quaternion(TOWARD, math.radians(-25)) @ Quaternion(UP, math.tau * smooth(s, s + 36, f)) @ Quaternion(Vector((1, 0, 0)), math.radians(-28)) @ face)
        return chain(f, m, (s + SELECT, s + HERO, hero), (s + HERO - 2, s + ABOVE, raised(n, .030)), (s + ABOVE - 6, s + LOCK, down))
    a, b, c, side = WHITE_IN[n]
    if side:
        return chain(f, m, (a, b, place(view(*side), turn_air)), (b - 6, c - 22, raised(n, .034)), (c - 22, c, down))
    p = spot(n)
    hero = place(p + UP * .045 + TOWARD * .085, Quaternion(UP, math.radians(20)) @ Quaternion(Vector((1, 0, 0)), math.radians(-24)) @ face)
    return chain(f, m, (a, b - 6, hero), (b - 8, c - 14, raised(n, .030)), (c - 18, c, down))


nudges = {n: [] for n in parts}                             # (middle frame, reach in frames, way): where a part gives way to another


def pose(n, f):
    m = plan(n, f)
    for mid, reach, way in nudges[n]:
        if abs(f - mid) < reach:
            k = math.cos((f - mid) / reach * math.pi / 2) ** 2 * smooth(1, 24, f)
            m = Matrix.Translation(way * k) @ m
    return m


# ---- parts that would pass through each other give way
shape = {}
for n, h in parts.items():
    v, p, inv = [], [], h.matrix_world.inverted()
    for o in h.children_recursive:
        if o.type != "MESH" or "contact" in o.name or "Stem" in o.name:
            continue
        q = inv @ o.matrix_world
        k = len(v)
        if o.name == "CODEX_board":
            v += [q @ Vector(c) for c in o.bound_box]
            p += [[k + i for i in s] for s in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7))]
        else:
            v += [q @ x.co for x in o.data.vertices]
            p += [[k + i for i in s.vertices] for s in o.data.polygons]
    shape[n] = (v, p, max(x.length for x in v))
near_home = lambda n, m: max(abs(a - b) for r, q in zip(m, seated[n]) for a, b in zip(r, q)) < 2.2e-3


def touching(f):
    now, trees, out = {n: pose(n, f) for n in parts}, {}, []
    names_ = list(parts)
    home_ = {n: near_home(n, now[n]) for n in names_}
    for i, a in enumerate(names_):
        for b in names_[i + 1:]:
            if home_[a] and home_[b] or {a, b} == {"deck", "switches"} and f > 124 or {a, b} == {"deck", "cover"} and f <= 66 or (now[a].translation - now[b].translation).length > shape[a][2] + shape[b][2]:
                continue
            for n in (a, b):
                if n not in trees:
                    trees[n] = BVHTree.FromPolygons([now[n] @ x for x in shape[n][0]], shape[n][1])
            if trees[a].overlap(trees[b]):
                out.append((a, b, now[b].translation - now[a].translation))
    return out


todo = list(range(1, S02 + 210, 3)) + list(range(S03, DONE, 3))
for turn_ in range(60):
    found = {}
    for f in todo:
        for a, b, way in touching(f):
            found.setdefault((a, b), []).append((f, way))
    print("CROSSINGS", turn_, len(found), [(k, v[0][0], v[-1][0]) for k, v in found.items()][:4])
    if not found:
        break
    again = set()
    for (a, b), hits in found.items():
        run = [hits[0]]
        for h_ in hits[1:]:
            if h_[0] - run[-1][0] > 12:
                break
            run.append(h_)
        f, way = run[len(run) // 2]
        real = lambda n: "deck" if n == "deck" and False else ("switches" if f > 110 else "cover") if n == "deck" else n
        a_, b_ = real(a), real(b)
        if a_ == b_:
            continue
        way = way.normalized() if way.length > 1e-4 else UP
        reach = 26 + (run[-1][0] - run[0][0]) / 2
        ra, rb = shape[a_][2], shape[b_][2]
        for n, s, share in ((a_, -1, rb / (ra + rb)), (b_, 1, ra / (ra + rb))):
            if share > .25 and n != "base":
                nudges[n].append((f, reach, way * s * .011 * share))
        again |= set(range(int(f - reach) - 3, int(f + reach) + 4))
    if turn_ % 6 != 5:                                      # only where something changed, all of it now and then
        todo = [f for f in list(range(1, S02 + 210, 3)) + list(range(S03, DONE, 3)) if f in again]
        if not todo:
            todo = list(range(1, S02 + 210, 3)) + list(range(S03, DONE, 3))
    else:
        todo = list(range(1, S02 + 210, 3)) + list(range(S03, DONE, 3))
print("GIVE WAY", {n: (len(v), round(max(x[2].length for x in v) * 1000, 1)) for n, v in nudges.items() if v})

# ---------------------------------------------------------------- 5. the parts move
turns = {}


def ease(ob, frame, m):
    loc, q, _s = m.decompose()
    if ob.name in turns and turns[ob.name].dot(q) < 0:
        q.negate()
    turns[ob.name] = q.copy()
    ob.location, ob.rotation_quaternion = loc, q
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


item.rotation_mode = "QUATERNION"
for h in parts.values():
    h.parent, h.matrix_parent_inverse, h.rotation_mode = item, Matrix.Identity(4), "QUATERNION"
back = air.inverted()
frames = list(range(1, END + 1, STEP)) + [END]
count = 0
for n, h in parts.items():
    keyed, last = None, None
    for f in frames:
        m = back @ pose(n, f)
        if last is not None and max(abs(a - b) for r, q in zip(m, last) for a, b in zip(r, q)) < 1e-7:
            still = f
        else:
            if keyed is not None and keyed != before:
                ease(h, before, last)                       # end of a stop
                count += 1
            ease(h, f, m)
            keyed = f
            count += 1
        last, before = m, f
print("KEYS on parts", count)

# once round when it is complete (as in LCG00), and the dial turns
centre = Vector((0, 0, .018))
ease(item, 1, air)
for f in range(DONE + 34, DONE + 165, STEP):
    ease(item, f, air @ Matrix.Translation(centre) @ Matrix.Rotation(-math.tau * smooth(DONE + 34, DONE + 164, f), 4, "Z") @ Matrix.Translation(-centre))
dial = empty("LCG03_dial", parts["knob"].matrix_world, .015)
dial.parent, dial.matrix_basis = parts["knob"], Matrix.Identity(4)
bpy.context.view_layer.update()
knob = D.objects["AST_003_codex_knob"]
axis = rest["knob"].inverted() @ Vector((at["knob"].x / 1000, at["knob"].y / 1000, 0))
assert Vector((axis.x, axis.y)).length < 1e-4, "dial axis"
basis = knob.matrix_basis.copy()
knob.parent, knob.matrix_parent_inverse, knob.matrix_basis = dial, Matrix.Identity(4), basis
for f in range(DONE + 4, DONE + 65, STEP):
    ease(dial, f, Matrix.Rotation(-math.tau * smooth(DONE + 4, DONE + 64, f), 4, "Z"))

# ---------------------------------------------------------------- 6. light
for n in CAPS:
    k = LOCKS[n]
    light(n, (1, 0), (k - 3, 0), (k + 3, 1), (k + 30, .35))
for n in FROSTED:                                           # all six together
    light(n, (TOGETHER + 6, .35), (TOGETHER + 18, 1), (TOGETHER + 48, .35))
for n in CAPS:                                              # the wave
    k = DONE + 20 + round(((at[n].x + 32.4) - (at[n].y - 35) * .6) * .42)
    light(n, (k, .35), (k + 8, 1), (k + 30, .35))
light("K_R4C23", (PRESS + 2, .35), (PRESS + 10, 1.6), (END, 1.3))
for name, frame in (("MP_Codex_Rim_Frosted", DONE + 14), ("MP_Codex_Stem_Blue", DONE + 14), ("MP_Status_LED", DONE + 6)):
    mat = D.materials[name]
    dim = mat.node_tree.nodes.get("LCG00_dimmer")
    b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    socket, full = (dim.inputs[1], 1) if dim else (b.inputs["Emission Strength"], {"MP_Codex_Stem_Blue": .55, "MP_Status_LED": 2}[name])
    if name == "MP_Status_LED":                             # the router on the desk has the same one: the Codex gets its own
        mat = mat.copy()
        mat.name = "MP_LCG03_Status_LED"
        D.objects["AST_003_codex_leds"].material_slots[0].material = mat
        socket = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    now = socket.default_value if name != "MP_Status_LED" else D.materials[name].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value
    key_value(mat.node_tree, socket, 1, now)
    key_value(mat.node_tree, socket, frame, now)
    key_value(mat.node_tree, socket, frame + 18, full)


def lamp(name, p, to, size, energy, colour):
    li = D.lights.new(name, "AREA")
    li.shape, li.size, li.size_y, li.color = "RECTANGLE", *size, colour
    ob = D.objects.new(name, li)
    LCG.objects.link(ob)
    ob.location, ob.rotation_euler = p, (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    for f, e in ((1, 0), (DARK[0], 0), (DARK[1] + 20, energy)):
        li.energy = e
        li.keyframe_insert("energy", frame=f)


STAY = ("LGT_LCG00_Air", "LGT_Key_Soft")
for ob in [o for o in S.objects if o.type == "LIGHT" and not o.name.startswith(STAY) and not o.hide_render and o.data.energy > 0]:
    e = ob.data.energy
    for f, v in ((DARK[0], e), (DARK[1], 0)):
        ob.data.energy = v
        ob.data.keyframe_insert("energy", frame=f)
lamp("LGT_LCG03_Rim", view(.45, .55, -.75), MIDDLE, (.5, .5), 6, (.62, .80, 1))
lamp("LGT_LCG03_Side", view(-.85, .10, .15), MIDDLE, (.5, .7), 3, (.75, 1, .92))

# ---------------------------------------------------------------- 7. the room goes dark behind the parts, then stars
CARD = 1.0
card_me = D.meshes.new("LCG03_dark")
card_me.from_pydata([(-1.2, -.7, -CARD), (1.2, -.7, -CARD), (1.2, .7, -CARD), (-1.2, .7, -CARD)], [], [(0, 1, 2, 3)])
card = D.objects.new("LCG03_dark", card_me)
LCG.objects.link(card)
card.parent = cam
card.visible_shadow = False
m = D.materials.new("MP_LCG03_Dark")
m.use_nodes = True
m.surface_render_method = "DITHERED"
nt = m.node_tree
nt.nodes.clear()
out, mix, clear, dark = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission"))
dark.inputs["Color"].default_value, dark.inputs["Strength"].default_value = (0, 0, 0, 1), 0
nt.links.new(clear.outputs[0], mix.inputs[1])
nt.links.new(dark.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])
key_value(nt, mix.inputs[0], DARK[0], 0)
key_value(nt, mix.inputs[0], DARK[1], 1)
card_me.materials.append(m)


def show(ob, *keys):
    for frame, visible in keys:
        ob.hide_render = ob.hide_viewport = not visible
        ob.keyframe_insert("hide_render", frame=frame)
        ob.keyframe_insert("hide_viewport", frame=frame)


show(card, (1, False), (DARK[0], True), (DARK[1] + 2, False))
room = [o for o in S.objects if o.type in ("MESH", "CURVE", "FONT", "SURFACE") and o not in codex and o.name != "LCG03_dark" and not o.hide_render]
for ob in room:
    show(ob, (1, True), (DARK[1] + 1, False))
helpers = [o for o in S.objects if o.type not in ("LIGHT", "CAMERA", "EMPTY") and o not in codex and o not in room and o.name != "LCG03_dark" and o.hide_render and not o.hide_viewport]
for ob in helpers:                                          # guides that only the viewport shows: gone with the room
    for frame, hidden in ((1, False), (DARK[1] + 1, True)):
        ob.hide_viewport = hidden
        ob.keyframe_insert("hide_viewport", frame=frame)
print("HELPERS", [o.name for o in helpers])
print("ROOM", len(room), "objects go at", DARK[1] + 1)

bm = bmesh.new()
for _ in range(700):
    v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(3.2, 7)
    r = rnd.choice((.0016, .0022, .0022, .003, .0045)) * v.length / 4
    c = [bm.verts.new(MIDDLE + v + Vector(d) * r) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
        bm.faces.new((c[a], c[b], c[4]))
        bm.faces.new((c[b], c[a], c[5]))
star_me = D.meshes.new("LCG03_stars")
bm.to_mesh(star_me)
bm.free()
stars = D.objects.new("LCG03_stars", star_me)
LCG.objects.link(stars)
stars.visible_shadow = False
m = D.materials.new("MP_LCG03_Stars")
m.use_nodes = True
nt = m.node_tree
nt.nodes.clear()
out, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
e.inputs["Color"].default_value = (.70, .85, 1, 1)
nt.links.new(e.outputs[0], out.inputs["Surface"])
key_value(nt, e.inputs["Strength"], DARK[1] + 2, 0)
key_value(nt, e.inputs["Strength"], DARK[1] + 50, 1.6)
star_me.materials.append(m)
show(stars, (1, False), (DARK[1] + 2, True))

# ---------------------------------------------------------------- 8. camera
cam.name, look.name = "CAM_LCG03", "CAM_LCG03_LOOK"
cam.data.name = "CAM_LCG03"


def aim(frame, p, to, stop=16):
    cam.location, look.location, cam.data.dof.aperture_fstop = p, to, stop
    cam.keyframe_insert("location", frame=frame)
    look.keyframe_insert("location", frame=frame)
    cam.data.dof.keyframe_insert("aperture_fstop", frame=frame)


aim(1, cam0, look0, stop0)
aim(40, cam0, look0, stop0)
for f, p, to, stop in CAMERA:
    aim(f, view(*p), view(*to), stop)
aim(322, view(.07, .06, .60), view(.07, .012, 0))           # the item in parts, text beside it
aim(345, view(.07, .06, .60), view(.07, .012, 0))
aim(470, view(.05, .19, .42), view(.05, .012, 0))           # down onto the switches
aim(KEYS - 6, view(.05, .19, .42), view(.05, .012, 0))
for i, n in enumerate(FROSTED):
    s, p, w = KEYS + i * KEY, spot(n), view(*wait[n])
    side = Vector((.052, 0, 0))                             # room for the text on the right
    to = p + side + UP * .012
    aim(s + 22, p + side + UP * .10 + TOWARD * .37, (to * .72).lerp(w * .72, .28) + (to * .28).lerp(w * .28, .28), 14)
    aim(s + ABOVE, p + side + UP * .12 + TOWARD * .30, to, 14)
    aim(s + HOLD, p + side + UP * .125 + TOWARD * .29, to, 14)
aim(TOGETHER + 24, view(.05, .22, .40), view(.05, .006, 0))
aim(S03, view(.05, .22, .40), view(.05, .012, 0))
q = COVER_NEAR
over = lambda x, y, z: q @ Vector((x, y, z))
aim(S03 + 58, over(-.040, -.060, .125), over(-.028, -.012, 0), 14)
aim(S03 + 96, over(.010, -.050, .115), over(.012, .004, 0), 14)
aim(S03 + 130, over(.045, -.020, .135), over(.030, .022, 0), 14)
aim(S03 + 184, view(.05, .20, .44), view(.05, .020, 0))
aim(S03 + 216, view(.05, .22, .38), view(.05, .006, 0))
aim(S04A, view(.05, .22, .40), view(.05, .006, 0))
p = spot("K_R3C1")
aim(S04A + 46, p + Vector((.052, 0, 0)) + UP * .12 + TOWARD * .31, p + Vector((.052, 0, 0)) + UP * .010, 14)
aim(S04A + 108, p + Vector((.052, 0, 0)) + UP * .125 + TOWARD * .30, p + Vector((.052, 0, 0)) + UP * .008, 14)
aim(S04B + 46, view(.05, .16, .45), view(.05, .025, 0))
aim(S04B + 96, view(.05, .17, .36), view(.05, .005, 0))
aim(S04B + 140, view(.05, .17, .355), view(.05, .004, 0))
aim(S04C + 48, view(.055, .15, .40), view(.055, .015, 0))
aim(S04C + 92, view(.05, .16, .33), view(.05, .000, 0))
aim(DONE, view(.05, .16, .34), view(.05, .000, 0))
aim(DONE + 50, view(.0, .13, .36), view(.0, .002, 0))
aim(DONE + 110, view(.0, .07, .40), view(.0, .002, 0))
aim(S05 - 12, view(.0, .10, .38), view(.0, .002, 0))
p = spot("K_R4C23")
aim(PRESS - 6, p + UP * .105 + TOWARD * .165, p, 14)
aim(END, p + UP * .092 + TOWARD * .140, p, 14)              # the click; the next scene starts here

# ---------------------------------------------------------------- icons: each key shows what it stands for
# LCG00 has the old marks on the white keys; each changes while the top of its key is turned away from the camera
lit = D.materials.new("MP_LCG03_Icon_Light")
lit.use_nodes = True
b = next(x for x in lit.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.9, .95, .93, 1), .4
b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.92, 1, .97, 1), 1.1
away = {n: [] for n in CAPS}
for f in range(DARK[1] + 2, 331, 2):
    S.frame_set(f)
    for n in CAPS:
        q = parts[n].matrix_world
        away[n].append((q.to_3x3().col[2].normalized().dot((cam.matrix_world.translation - q.translation).normalized()), f))
for n in CAPS:
    cap, h = D.objects["AST_003_Keycap_" + n], parts[n]
    lowest, f = min(away[n])
    new = []
    if n in FROSTED:                                        # a flush window in the well of the key, with the icon on it
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=.0072, radius2=.0072, depth=.0006, matrix=Matrix.Translation((0, 0, .0034)))
        me = D.meshes.new("LCG03_window_" + n)
        bm.to_mesh(me)
        bm.free()
        w = D.objects.new("LCG03_window_" + n, me)
        me.materials.append(cap.material_slots[0].material)
        w.parent = h
        icon = KI.make(n, cap, h, 3.7, 5.2)
        icon.data.materials.append(lit)
        new = [w, icon]
    else:
        old = D.objects["AST_003_Icon_" + n]
        icon = KI.make(n, cap, h, None, 5.6)
        icon.data.materials.append(old.active_material)
        show(old, (1, True), (f, False))
        new = [icon]
    for ob in new:
        LCG.objects.link(ob)
        show(ob, (1, False), (f, True))
    print("ICON", n, KI.ICONS[n][0], "=", KI.ICONS[n][1], "| from frame", f, "turned away" if lowest < 0 else f"SEEN {lowest:.2f}")

# ---------------------------------------------------------------- 9. marks, text for the website, save
marks = {"LCG03_P03-C01_FLOAT": S01, "LCG03_P03-C01_IN_PARTS": 322, "LCG03_P03-C02_INTRO": S02, "LCG03_P03-C02_TOGETHER": TOGETHER, "LCG03_P10-C01_COVER": S03, "LCG03_P10-C01_SEATED": S03 + 218,
         "LCG03_P10-C02_A": S04A, "LCG03_P10-C02_B": S04B, "LCG03_P10-C02_C": S04C, "LCG03_P10-C02_COMPLETE": DONE, "LCG03_P10-C03_CLICK": PRESS, "LCG03_P10-C03_WORLD_WITHIN": END}
for i in range(6):
    marks[f"LCG03_P03-C02_KEY{i + 1:02}"] = KEYS + i * KEY
    marks[f"LCG03_P03-C02_KEY{i + 1:02}_LOCK"] = KEYS + i * KEY + LOCK
for n, f in marks.items():
    S.timeline_markers.new(n, frame=f)
names = ["IT Staff Augmentation", "Product Development", "AI Bots and Enabled Systems", "Project and Program Management", "Data-Center Management", "State and Federal Government Contracting"]
shots = [{"id": "01", "scene": "P03-C01", "from": S01, "to": S02 - 1, "text_in": 130}, {"id": "02", "scene": "P03-C02", "from": S02, "to": KEYS - 1, "text_in": S02 + 20}]
for i, t in enumerate(names):
    s = KEYS + i * KEY
    shots.append({"id": "02" + "ABCDEF"[i], "scene": "P03-C02", "from": s, "to": s + KEY - 1, "key": FROSTED[i], "name": t, "name_in": s + 14, "text_in": s + HERO + 8, "locked": s + LOCK, "hold_to": s + HOLD})
shots += [{"id": "02_all", "scene": "P03-C02", "from": TOGETHER, "to": S03 - 1}, {"id": "03", "scene": "P10-C01", "from": S03, "to": S04A - 1, "text_in": S03 + 200},
          {"id": "04A", "scene": "P10-C02", "from": S04A, "to": S04B - 1, "keys": WHITE[:1], "text_in": S04A + 30}, {"id": "04B", "scene": "P10-C02", "from": S04B, "to": S04C - 1, "keys": WHITE[1:4], "text_in": S04B + 40},
          {"id": "04C", "scene": "P10-C02", "from": S04C, "to": DONE - 1, "keys": WHITE[4:], "text_in": S04C + 40}, {"id": "04_done", "scene": "P10-C02", "from": DONE, "to": S05 - 1},
          {"id": "05_click", "scene": "P10-C03", "from": S05, "to": END, "press": PRESS}]
for s_ in shots:
    s_["icons"] = {n: KI.ICONS[n][0] for n in s_.get("keys", [s_["key"]] if "key" in s_ else [])}
S.frame_start, S.frame_end, S.render.fps, S.camera, S.name = 1, END, FPS, cam, "LCG03"
S.frame_set(END)
bpy.context.view_layer.update()
json.dump({"fps": FPS, "frames": END, "starts_from": {"scene": "LCG00", "frame": START, "marker": "LCG03_OPEN_END"}, "shots": shots,
           "exit_state": {"camera": [round(v, 5) for v in cam.matrix_world.translation], "looks_at": [round(v, 5) for v in look.matrix_world.translation], "lens": cam.data.lens, "aperture": round(cam.data.dof.aperture_fstop, 2),
                          "item": [[round(v, 5) for v in r] for r in item.matrix_world], "key_pressed": "K_R4C23"}}, open(STORY, "w"), indent=1)
S.frame_set(1)
for t in list(D.texts):
    if t.name.startswith("LCG00"):
        D.texts.remove(t)
D.texts.new("LCG03_README").write(__doc__ + "\n\n" + "\n".join(f"{m.frame:5}  {m.name}" for m in sorted(S.timeline_markers, key=lambda m: m.frame)))
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, "frames", END)
