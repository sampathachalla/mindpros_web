"""Puts the approved close-up parts inside the approved PC. Reads the desk master (never saved) and writes a new standalone file in the PC tower frame (mm).

blender -b MW_P00_Master_vNNN.blend --factory-startup --python-exit-code 3 -P build_pc_inside.py -- --out vNNN [--old]
--desk: keeps the whole desk and swaps only the inside of the PC; writes the next desk version given by --dest.
--old: keeps the old inside, for a before picture in the same light. Small parts stay separate objects; their meshes stay in the asset files (linked).
"""
import argparse
import json
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--old", action="store_true")
ap.add_argument("--dest")
ap.add_argument("--desk", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
LIB = Path(__file__).resolve().parents[3] / "03_Asset_Library"
HW, PC = LIB / "03_Internal_Hardware", next((LIB / "02_PC_Cabinet").glob("CAB-001_*"))
OUT = Path(a.dest) if a.dest else PC / "04_Blender" / f"CAB-001_inside_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")
S, O = bpy.context.scene, bpy.data.objects
MM = Matrix.Scale(0.001, 4)
T, R = (lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))), (lambda d, ax: Matrix.Rotation(__import__("math").radians(d), 4, ax))
mm = lambda m: MM @ m @ MM.inverted()

# ------------------------------------------------------------------ keep the PC, the lights and the cameras; move everything to the tower frame
root = O["AST_002_PC_Tower"]
inv = root.matrix_world.inverted()
tower = {root, *root.children_recursive}
extra = [o for o in O if o.type == "CAMERA" or (o.type == "LIGHT" and not re.match("LGT_(Desk|Router|Spark|Webcam|Wall_Soft)", o.name))]      # the others light only desk items
INSIDE = {o: o.light_linking.receiver_collection for o in extra if o.type == "LIGHT" and o.light_linking.receiver_collection and o.light_linking.receiver_collection.name.startswith("LL_PC")}
FOR_CARD = {c for c in INSIDE.values() if "AST_002_gpu_shroud" in c.all_objects}
FOR_REST = {c for c in INSIDE.values() if "AST_002_mb_pcb" in c.all_objects}
place = {o: inv @ o.matrix_world for o in extra}
for o in extra if not a.desk else ():
    o.animation_data_clear()
    for c in list(o.constraints):
        o.constraints.remove(c)
    o.parent = None
    o.matrix_world = place[o]
if not a.desk:
    root.animation_data_clear()
    root.parent = None
    root.matrix_world = Matrix()
BASE = root.matrix_world.copy()
for o in list(O):
    if not a.desk and o not in tower and o not in extra:
        O.remove(o, do_unlink=True)
OLD = re.compile(r"AST_001_|AST_002_(gpu_(?!riser|support)|ram_|mb_(?!tray|screws$)|cable_|cooler_|fan_(?!cap_rings)|radiator_|psu_body)")
if not a.old:
    bpy.context.view_layer.update()
    old = [o for o in tower if o.type != "EMPTY" and OLD.match(o.name)]
    held = {c: c.matrix_world.copy() for o in old for c in o.children if c not in old}      # anchors that hang on an old part keep their place
    for c, m in held.items():
        c.parent = root
        c.matrix_parent_inverse = Matrix()
        c.matrix_world = m
    for o in old:
        O.remove(o, do_unlink=True)

# ------------------------------------------------------------------ the parts
SETS = {}


def bring(name, file, prefix, m, skip=()):
    with bpy.data.libraries.load(str(next(HW.glob(file))), link=True, relative=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(prefix)]
    col = bpy.data.collections.new("PC_" + name)
    (root.users_collection[0] if a.desk else S.collection).children.link(col)
    linked = [o for o in dst.objects if not any(k in o.name for k in skip)]
    new = {o: o.copy() for o in linked}                       # local objects, meshes stay in the asset file
    e = O.new("SET_" + name, None)
    col.objects.link(e)
    e.empty_display_size, e.parent = 0.02, root
    for o, n in new.items():
        col.objects.link(n)
        n.parent = new.get(o.parent, e)
        n.matrix_parent_inverse = o.matrix_parent_inverse if o.parent in new else Matrix()      # setting the parent resets it
        for x in (*n.modifiers, *n.constraints):
            for p in ("object", "target"):
                if getattr(x, p, None) in new:
                    keep = x.matrix_inverse.copy() if getattr(x, "type", "") == "HOOK" else None
                    setattr(x, p, new[getattr(x, p)])
                    if keep:
                        x.matrix_inverse = keep             # setting the object resets the hook's rest position
    e.matrix_world = BASE @ mm(m)
    SETS[name] = [n for n in new.values() if n.type in ("MESH", "CURVE")]
    return e


if not a.old:
    BOARD = Matrix(((0, 0, -1, 36.0), (-1, 0, 0, 82.0), (0, 1, 0, 211.5), (0, 0, 0, 1)))           # board frame to tower frame
    CPU = (-13.0, 62.5)
    bring("motherboard", "HW-002_*/04_Blender/HW-002_v003.blend", "HW-002__", BOARD, ("m2_cover_top",))   # the PC's own lifting cover stays over the SSD
    bring("processor", "HW-001_*/04_Blender/HW-001_v005.blend", "HW-001__", BOARD @ T(*CPU, 2.6))
    bring("pump", "HW-008_*/04_Blender/HW-008_pump_v001.blend", "HW-008_pump__", BOARD @ T(*CPU, 2.35))
    for k, x in (("A2", 54.5), ("B2", 71.5)):
        bring("memory_" + k, "HW-004_*/04_Blender/HW-004_closeup_v001.blend", "HW-004_closeup__", BOARD @ T(x, 59.0) @ R(90, "Z"), ("__slot",))
    bring("cables", "HW-015_*/04_Blender/HW-015_in_pc_v001.blend", "HW-015_in_pc__", Matrix())
    CARD = Matrix(((0, 0, -1, -31.5), (-1, 0, 0, 67.5), (0, 1, 0, 126.4), (0, 0, 0, 1)))
    bring("graphics_card", "HW-003_*/04_Blender/HW-003_parts_v001.blend", "HW-003_parts__", CARD)
    bring("radiator", "HW-008_*/04_Blender/HW-008_radiator_v008.blend", "HW-008R__", T(-45, 20, 445), ("__hoses",))
    tubes = bring("hoses", "HW-008_*/04_Blender/HW-008_tubes_v005.blend", "HW-008T__", Matrix())
    lift = next(o for o in O if o.name.startswith("HW-008T__pump_lift") and not o.library)
    lift.location.x -= 0.00235                                  # the pump rests on the real processor
    bring("power_supply", "HW-006_*/04_Blender/HW-006_v001.blend", "HW-006__", Matrix(((0, 0, 1, 55.0), (0, 1, 0, 147.6), (-1, 0, 0, 145.0), (0, 0, 0, 1))))
    fan = "HW-007_*/04_Blender/HW-007_v002.blend"
    for k in range(3):
        bring(f"fan_front_{k + 1}", fan, "HW-007__", T(22, -212.0, 122.2 + 122.5 * k) @ R(90, "X"), ("__cable", "__plug"))
        bring(f"fan_roof_{k + 1}", fan, "HW-007__", T(-45, -93.5 + 122 * k, 415.1) @ R(180, "X"), ("__cable", "__plug"))
    for c in FOR_CARD | FOR_REST:                              # the PC's own inside lights also reach the new parts
        for n, obs in SETS.items():
            if c in (FOR_CARD if n == "graphics_card" else FOR_REST):
                for o in obs:
                    if o.name not in c.objects:
                        c.objects.link(o)
    O["AST_002_fan_cap_rings"].location.y -= 0.0004             # light rings on the hubs of the new fans
    O["AST_002_fan_cap_rings_LED_Soft"].location.x += 0.003
    O["AST_002_fan_cap_rings_LED_Soft"].location.z -= 0.0034
    me = O["AST_002_mb_screws"].data                            # keep only the eight screws that hold the board; the covers bring their own
    bm = bmesh.new()
    bm.from_mesh(me)
    seen = set()
    for v in list(bm.verts):
        if v not in seen:
            isle, todo = {v}, [v]
            while todo:
                for e in todo.pop().link_edges:
                    for w in e.verts:
                        if w not in isle:
                            isle.add(w)
                            todo.append(w)
            seen |= isle
            if min(w.co.x for w in isle) < 0.0305:
                for w in isle:
                    w.tag = True
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.tag], context="VERTS")
    bm.to_mesh(me)
    print("SCREWS", len(me.vertices))
    # the riser slot moves under the card's contacts (the real board sits further back than the approved plain edge)
    O["AST_002_gpu_riser"].location.x += 0.0233
    for v in O["AST_002_gpu_riser"].data.vertices:              # 4.5 mm taller, so the gold contacts sit inside the slot
        if v.co.z > 0.056:
            v.co.z += 0.0045
bpy.context.view_layer.update()

# ------------------------------------------------------------------ cameras
if not a.desk:
    for o in list(O):
        if o.type == "CAMERA" and o.name not in ("CAM_INSPECT_PC_RefView", "CAM_INSPECT_PC_Internals", "CAM_INSPECT_PC_Closeup"):
            O.remove(o, do_unlink=True)
    VIEWS = {"side": ((-900, -230, 300), (0, 0, 240), 50, 16), "corner": ((-720, -560, 420), (0, 0, 245), 48, 16), "board": ((-330, 10, 330), (30, 85, 270), 42, 14), "card": ((-330, -190, 250), (-40, 60, 130), 42, 14),
             "slot": ((-330, -60, 84), (-30, 118, 66), 75, 16), "roof": ((-330, -170, 330), (-45, 30, 430), 40, 14), "power": ((460, 330, 330), (90, 148, 150), 45, 16)}
    for n, (at, to, lens, f) in VIEWS.items():
        cd = bpy.data.cameras.new("CAM_" + n)
        cd.lens, cd.clip_start, cd.clip_end = lens, 0.005, 50
        cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
        ob = O.new("CAM_" + n, cd)
        S.collection.objects.link(ob)
        ob.location, ob.rotation_euler = Vector(at) * 0.001, (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    S.camera = O["CAM_corner"]
    S.render.resolution_x, S.render.resolution_y = 1600, 900
    S["mp_preview_states"] = json.dumps({"power": {"AST_002_case_right_panel": {"hide": True}, "LGT_PREVIEW_power": {"hide": False}}, "slot": {"LGT_PREVIEW_slot": {"hide": False}}})
    li = bpy.data.lights.new("LGT_PREVIEW_power", "AREA")           # outside the closed right panel: only seen when the panel is hidden
    li.size, li.energy = 0.4, 6.0
    ob = O.new(li.name, li)
    S.collection.objects.link(ob)
    ob.hide_render = True
    l2 = bpy.data.lights.new("LGT_PREVIEW_slot", "AREA")
    l2.size, l2.energy = 0.10, 0.35
    o2 = O.new(l2.name, l2)
    S.collection.objects.link(o2)
    o2.location, o2.rotation_euler, o2.hide_render = (-0.14, 0.02, 0.09), Vector((0.11, 0.09, -0.03)).to_track_quat("-Z", "Y").to_euler(), True
    ob.location, ob.rotation_euler = (0.70, -0.10, 0.55), Vector((-0.6, 0.25, -0.4)).to_track_quat("-Z", "Y").to_euler()
for o in O:
    if o.name.startswith("HW-008T__tube") and not o.library:
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        print("TUBE", o.name, [[round(f((o.matrix_world @ v.co)[i] for v in me.vertices) * 1000, 1) for i in range(3)] for f in (min, max)], [m.object.library for m in o.modifiers if getattr(m, "object", None)])
print("LIGHTS", [(o.name, round(o.data.energy, 2), tuple(round(c, 2) for c in o.location)) for o in O if o.type == "LIGHT"])

# ------------------------------------------------------------------ which parts of different sets cut into each other
if not a.old:
    SETS["case"] = [o for o in O if o.name.startswith(("AST_002_", "HW-005__")) and o.type in ("MESH", "CURVE")]
    dg, trees = bpy.context.evaluated_depsgraph_get(), {}
    for s, obs in SETS.items():
        for o in obs:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            if me and len(me.polygons):
                trees[s, o.name] = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
            e.to_mesh_clear()
    keys, hits = list(trees), {}
    for i, p in enumerate(keys):
        for q in keys[i + 1:]:
            if p[0] != q[0]:
                n = len(trees[p].overlap(trees[q]))
                if n:
                    hits[f"{p[0]}:{p[1].split('__')[-1]} / {q[0]}:{q[1].split('__')[-1]}"] = n
    for k, n in hits.items():
        print("HIT", n, k)
    (PC / "12_Logs").mkdir(exist_ok=True)
    (PC / f"12_Logs/build_inside_{a.out}{'_' + OUT.stem if a.desk else ''}.json").write_text(json.dumps({"version": a.out, "sets": {k: len(v) for k, v in SETS.items()}, "contacts_and_overlaps": hits}, indent=1), encoding="utf-8")
bpy.ops.outliner.orphans_purge(do_recursive=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile(compress=True)
print("SAVED", OUT, round(OUT.stat().st_size / 1e6, 1), "MB")
