"""The desk monitor with its complete inside, v002. One model for both screens: the main monitor (AST_005) and the upright
one (AST_007) have the same outside in the desk master.
Takes the monitor as it stands in the film scene (LCG07_monitor_world_v001.blend, only read), where all four boards have their
small parts, and makes a normal model of it again: metres, every part in its layer, no film lights, dust or signals.
New here: the plain processor lid (the film's has the map of Texas), the heatsink as a layer of its own over it, wires in their colours.
The inside is an ESTIMATED layout: there is no teardown reference.
  blender -b --factory-startup --python-exit-code 3 -P monitor_parts.py -- v002
Writes ../blend/Monitor_parts_<version>.blend, never over an existing file.
Root property "apart": 0 = real position, 1 = pulled apart. Frames 1-90 open, 90-120 rest, 120-210 close (30 fps).
"""
import math
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

VERSION = sys.argv[-1]
WORLD = Path(r"F:\mindpros\07_LCG_Production\LCG07_Government\_Group\03_Assembly\Film\World\LCG07_monitor_world_v001.blend")
OUT = Path(__file__).resolve().parents[1] / f"blend/Monitor_parts_{VERSION}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

# ------------------------------------------------------------------ tunable values
APART = dict(L01_glass=-300, L02_panel=-230, L05_frame=-160, L03_graphite=-80, L04_heat=0, L06_source=35, L07_main=70, L08_ports=70, L09_tcon=70,
             L10_power=70, L11_sound=70, L16_heatsink=125, L12_mount=175, L13_light=225, L14_shell=300, L15_ring=355)          # mm along Y
SEAT = 1.40                                                     # mm over the zero plane: underside of the heatsink, on the lid (1.35)
# what the detail of the film replaces
REPLACED = ("main_small", "main_small_ends", "main_leads", "traces_main", "print_main", "soc_carrier", "soc_lid", "soc_pad", "soc_small", "traces_panel_controller", "traces_power",
            "print_panel_controller", "print_power", "print_chips", "tcon_small", "power_small", "source_small")
FILM_ONLY = ("dust", "glow_", "signal_", "ledge", "lid_top", "tex_line", "recess")
WIRES = dict(cable_power="RRRKKKWW", cable_speaker_left="RK", cable_speaker_right="RK", cable_wireless="RWBKK", cable_joystick="RWK", cable_light_board="RWK")
CALM = dict(LK_Alu=.06, LK_Can=.08, LK_Copper=.08, LK_Steel=.1, LK_Lid=.3, LK_Tin=.2)           # strength of the surface grain
WIRE_NAMES = dict(R="Red", K="Black", W="White", B="Blue")

bpy.ops.wm.open_mainfile(filepath=str(WORLD))
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
part = lambda n: O.get("DSP-002__" + n)
root = part("root")
S.frame_set(1)
root["apart"] = 0.0
root.update_tag()
bpy.context.view_layer.update()

# ------------------------------------------------------------------ out: film things and what the detail replaces
for o in list(O):
    n = o.name.replace("DSP-002__", "")
    film = o.users_collection and o.users_collection[0].name == "LOOK" and n.startswith(FILM_ONLY)
    if film or n in REPLACED or o.type in {"CAMERA", "LIGHT"} or n == "RIG":
        O.remove(o, do_unlink=True)
for o in O:
    if o.animation_data and o.type == "MESH":
        o.animation_data_clear()
    o.hide_render = o.hide_viewport = False
    o.hide_set(False)

# ------------------------------------------------------------------ the film's materials work in a world of 1 unit = 1 mm: bring them to metres, fixed to the part
for m in M:
    if not m.name.startswith("LK_") or not m.node_tree:
        continue
    t = m.node_tree
    for n in list(t.nodes):
        if n.type == "MAPPING" and n.inputs[0].links and n.inputs[0].links[0].from_node.type == "NEW_GEOMETRY":
            x, y, z = n.inputs["Scale"].default_value
            n.inputs["Scale"].default_value = [v * 1000 * (.03 if m.name in ("LK_Alu", "LK_Can") else 1) for v in (x, z, y)]      # large metal: soft clouds, no speckle; film (x, y, z) = part (x, -z, y)
            tc = t.nodes.new("ShaderNodeTexCoord")
            t.links.new(tc.outputs["Object"], n.inputs[0])
        elif n.type == "MAP_RANGE" and m.name in ("LK_Alu", "LK_Can"):
            n.inputs[3].default_value, n.inputs[4].default_value = .33, .37       # an even shine
        elif n.type == "BUMP":
            n.inputs["Distance"].default_value /= 1000
            if m.name in CALM:                                  # the film is filmed from centimetres; from further away its grain reads as speckle
                n.inputs["Strength"].default_value = CALM[m.name]

# ------------------------------------------------------------------ the heatsink becomes a layer of its own
main_layer = part("L07_main")
e = O.new("DSP-002__L16_heatsink", None)
col = bpy.data.collections.new("DSP-002_L16_heatsink")
bpy.data.collections["DSP-002_Government_Monitor"].children.link(col)
col.objects.link(e)
e.parent, e.empty_display_size = root, 0.01
bpy.context.view_layer.update()


def box_of(o):                                                   # in root space, mm
    inv = root.matrix_world.inverted()
    p = [(inv @ o.matrix_world @ Vector(c)) * 1000 for c in o.bound_box]
    return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]


sink = part("main_heatsink")
lo, hi = box_of(sink)
lift = SEAT - lo[1]
print(f"INFO heatsink {[round(v, 2) for v in lo]} {[round(v, 2) for v in hi]} lift {lift:.2f}")
for n in ("main_heatsink", "heatsink_clips"):
    o = part(n)
    if n == "main_heatsink":
        o.data.transform(Matrix.Translation((0, lift / 1000, 0)))
    o.parent = e
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
under = (lo[0], hi[0], lo[2], hi[2])

# ------------------------------------------------------------------ plain processor lid
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1, matrix=Matrix.LocRotScale(Vector((0, 62, .95)), None, Vector((23.2, 23.2, .8))))
bmesh.ops.bevel(bm, geom=[x for x in bm.edges if abs(x.verts[0].co.z - x.verts[1].co.z) > .1], offset=.7, segments=5, affect="EDGES", profile=.5)
bmesh.ops.bevel(bm, geom=[x for x in bm.edges if all(v.co.z > 1.3 for v in x.verts)], offset=.06, segments=2, affect="EDGES", profile=.5)
me = bpy.data.meshes.new("lid_plain")
bm.to_mesh(me)
bm.free()
me.materials.append(M["LK_Lid"])
lid = O.new("lid_plain", me)
bpy.data.collections["LOOK"].objects.link(lid)
bpy.context.view_layer.update()

# ------------------------------------------------------------------ the small parts: one object for each board, kind and material
BOARDS = (("L06_source", (-330, 330, 171, 195)), ("L07_main", (-106, 96, 16, 138)), ("L09_tcon", (-246, -114, 64, 136)), ("L10_power", (111, 247, -5, 131)))
KIND = dict(c="small_parts", p="small_parts", chip="chips", lead="leads", text="print", outline="print", traces="traces", vias="vias", balls="processor", carrier="processor",
            lid_base="processor", lid_plain="processor", pin1="processor", winding="winding", plate_screws="screws")
groups, dropped, clash, lost = defaultdict(list), 0, 0, []
dg = bpy.context.evaluated_depsgraph_get()
BIG = ("traces", "vias")                                        # one object for each board already


def world_tree(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    t = BVHTree.FromPolygons([ev.matrix_world @ v.co for v in me.vertices], [f.vertices for f in me.polygons])
    ev.to_mesh_clear()
    return t


# the film looks at the boards from below: turn their names round, so that they read from behind the monitor
names = [o for o in bpy.data.collections["LOOK"].objects if o.name.split(".")[0] == "text" and o.data.materials and o.data.materials[0].name in ("LK_Ink", "LK_Laser")]
spot = {}
for o in names:
    p = [o.matrix_world @ Vector(c) for c in o.bound_box]
    spot[o] = [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
rows = [o for o in names if spot[o][1][0] - spot[o][0][0] > 1.5 * (spot[o][1][1] - spot[o][0][1])]     # only what lies along the board
team = {o: {o} for o in rows}                                   # lines printed one under the other turn together
for i, o in enumerate(rows):
    for q in rows[i + 1:]:
        a, b = spot[o], spot[q]
        gap = max(a[0][1], b[0][1]) - min(a[1][1], b[1][1])
        if team[o] is not team[q] and a[0][0] < b[1][0] and b[0][0] < a[1][0] and gap < (1.2 if max(a[1][1] - a[0][1], b[1][1] - b[0][1]) < 1.5 else 3) * min(a[1][1] - a[0][1], b[1][1] - b[0][1]) and abs(a[1][2] - b[1][2]) < .05:
            joint = team[o] | team[q]
            for z in joint:
                team[z] = joint
for group in {id(t): t for t in team.values()}.values():
    x, y = [(min(spot[o][0][k] for o in group) + max(spot[o][1][k] for o in group)) / 2 for k in (0, 1)]
    c = Matrix.Translation((x, y, 0))
    for o in group:
        o.matrix_world = c @ Matrix.Rotation(math.pi, 4, "Z") @ c.inverted() @ o.matrix_world
bpy.context.view_layer.update()
TITLES = []                                                    # the board names and the line under them stay free of small parts
for t in {id(t): t for t in team.values()}.values():
    if any(spot[o][1][1] - spot[o][0][1] > 1.5 for o in t):
        p = [o.matrix_world @ Vector(c) for o in t for c in o.bound_box]
        TITLES.append([min(q[i] for q in p) - .3 for i in (0, 1)] + [max(q[i] for q in p) + .3 for i in (0, 1)])
print("INFO turned", len(rows), "of", len(names), "prints")

SOLID = [world_tree(part(n)) for n in ("panel_films", "heatsink_clips")]     # a small part never stands in one of these
for o in list(bpy.data.collections["LOOK"].objects):
    if o.type != "MESH":
        lost.append(o.name)
        continue
    kind = KIND.get(o.name.split(".")[0])
    p = [o.matrix_world @ Vector(c) for c in o.bound_box]
    a, b = [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
    x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    layer = "L08_ports" if kind == "screws" else next((n for n, (x0, x1, y0, y1) in BOARDS if x0 <= x <= x1 and y0 <= y <= y1), None)
    if kind is None or layer is None:
        lost.append(f"{o.name}@{x:.0f},{y:.0f}")
        continue
    # nothing taller than the seat stands under the heatsink (film y = -z of the part)
    if layer == "L07_main" and kind not in ("processor", "print") and b[2] > SEAT - .05 and b[0] > under[0] and a[0] < under[1] and b[1] > -under[3] and a[1] < -under[2]:
        dropped += 1
        continue
    if kind == "small_parts" and (any(a[0] < t[2] and b[0] > t[0] and a[1] < t[3] and b[1] > t[1] for t in TITLES) or any(t.overlap(world_tree(o)) for t in SOLID)):
        clash += 1
        continue
    groups[(layer, kind)].append(o)
print("INFO left out", len(lost), lost[:12], "| too tall for the heatsink", dropped, "| in the films or clips, or on a board name", clash)

for (layer, kind), obs in groups.items():
    empty = part(layer)
    inv = empty.matrix_world.inverted()
    bm, mats = bmesh.new(), []
    cache = {}
    for o in obs:
        k0 = len(bm.faces)
        me = o.data.copy()
        me.transform(inv @ o.matrix_world)
        slots = [s.material for s in o.material_slots]
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bm.faces.ensure_lookup_table()
        for m in slots:
            if m not in mats:
                mats.append(m)
        if slots:
            index = [mats.index(m) for m in slots]
            for f in bm.faces[k0:]:
                f.material_index = index[min(f.material_index, len(index) - 1)]
    me = bpy.data.meshes.new(f"{layer[4:]}_{kind}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    n = O.new(f"DSP-002__{layer[4:]}_{kind}", me)
    empty.users_collection[0].objects.link(n)
    n.parent = empty
    print("INFO made", n.name, len(obs), "parts", len(me.polygons), "faces")
for o in list(bpy.data.collections["LOOK"].objects):
    O.remove(o, do_unlink=True)
for n in ("LOOK", "PREVIEW_ONLY"):
    if n in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections[n])

# ------------------------------------------------------------------ wires in their own colours (the slots were there, every face used the first)
for n, order in WIRES.items():
    me = part(n).data
    each, rest = divmod(len(me.polygons), len(order))
    assert rest == 0, n
    slot = {k: next(i for i, m in enumerate(me.materials) if m.name.endswith("Wire_" + WIRE_NAMES[k])) for k in set(order)}
    me.polygons.foreach_set("material_index", [slot[k] for k in order for _ in range(each)])

# ------------------------------------------------------------------ flat faces stay flat beside their small chamfers (22 degrees each)
for o in O:
    if o.type == "MESH" and any(k in o.name for k in ("chips", "coil", "transformer")):
        o.data.set_sharp_from_angle(angle=math.radians(15))

# ------------------------------------------------------------------ metres again, landscape, screen towards -Y; the layers follow "apart"
root.animation_data_clear()
root.scale, root.rotation_euler, root.location = (1, 1, 1), (0, 0, 0), (0, 0, 0)
S.unit_settings.scale_length, S.render.fps, S.frame_start, S.frame_end = 1.0, 30, 1, 210
for name, dist in APART.items():
    o = part(name)
    o.animation_data_clear()
    o.location = (0, 0, 0)
    d = o.driver_add("location", 1).driver
    v = d.variables.new()
    v.name, v.targets[0].id, v.targets[0].data_path = "apart", root, '["apart"]'
    d.expression = f"apart * {dist / 1000}"
for frame, value in ((1, 0.), (90, 1.), (120, 1.), (210, 0.)):
    root["apart"] = value
    root.keyframe_insert('["apart"]', frame=frame)
root["mp_note"] = "Main and upright monitor (same outside). Inside = estimated layout, no teardown reference."

# ------------------------------------------------------------------ check: does the heatsink or a new part run into another layer?
S.frame_set(1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def tree(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    vs = [(ev.matrix_world @ v.co) * 1000 for v in me.vertices]
    t = BVHTree.FromPolygons(vs, [p.vertices for p in me.polygons])
    b = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
    ev.to_mesh_clear()
    return t, b


T = {o.name[9:]: (*tree(o), o.parent.name[9:]) for o in O if o.type == "MESH" and o.name.startswith("DSP-002__") and o.data.polygons}
new = {f"{la[4:]}_{k}" for la, k in groups} | {"main_heatsink", "heatsink_clips"}
for a in sorted(new):
    for b in sorted(T):
        if a == b or (b in new and b < a):
            continue
        A, B = T[a], T[b]
        if all(A[1][0][i] <= B[1][1][i] and B[1][0][i] <= A[1][1][i] for i in range(3)) and (A[2] != B[2] or "heatsink" in a + b):
            hits = len(A[0].overlap(B[0]))
            if hits:
                print("TOUCH", a, b, hits)
lo, hi = [min(t[1][0][i] for t in T.values()) for i in range(3)], [max(t[1][1][i] for t in T.values()) for i in range(3)]
print("INFO size", [round(v, 1) for v in lo], [round(v, 1) for v in hi], "objects", len(T), "faces", sum(len(o.data.polygons) for o in O if o.type == "MESH"))
bpy.ops.outliner.orphans_purge(do_recursive=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
print("SAVED", OUT)
