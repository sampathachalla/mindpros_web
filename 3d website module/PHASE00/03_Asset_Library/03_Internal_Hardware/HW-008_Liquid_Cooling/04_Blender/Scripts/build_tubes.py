"""HW-008 bendable cooling tubes vNNN, for LCG01 P01-C01 (prompt 03: the pump lifts off the processor).

Two sleeved hoses from the pump's top fittings to the radiator fittings, in the approved PC tower frame (local frame of
AST_002_PC_Tower in the master, metres). They are live NURBS curves: their pump ends are hooked to the empty
HW-008T__pump_lift with falling strength (1, 1, 0.85, 0.5, 0.2), so moving that empty (the pump's lift) bends the hoses
while the radiator ends stay put. The route and sleeve come from hw008_common.py, shared with the radiator close-up.
In a shot file these replace the approved PC's AST_002_cooler_tubes and AST_002_cooler_collars, and the pump's lift drives the empty.

Preview only (PREVIEW_ONLY): copies of the approved master's cooler, radiator, motherboard, RAM and roof fans (meshes linked,
placed in the tower frame), lights and cameras. The cooler copies ride on the lift empty. The master is read, never written.

  blender -b --factory-startup --python build_tubes.py -- --out v001
"""
import argparse, json, math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hw008_common as HC

HOME = HERE.parents[1]
PROJECT = HOME.parents[2]
MASTER = PROJECT / "06_Master_Workstation/02_Assembly/MW_P00_Master_v039.blend"
OUT = HOME / "04_Blender" / f"HW-008_tubes_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O = bpy.context.scene, bpy.data.objects
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30

P = dict(lift_axis=(-1.0, 0.0, 0.0), lift_full_mm=36.0,          # video FLOW-P01-C01-01: straight up off the board by about the pump's own height (36 mm here)
         hook_strength=(1.0, 1.0, 0.85, 0.5, 0.2), collar_r=6.8, collar_z=(319.5, 327.5))

COL = bpy.data.collections.new("HW-008_Cooling_Tubes")
S.collection.children.link(COL)
ROOT = O.new("HW-008T__root", None)
COL.objects.link(ROOT)
ROOT.empty_display_size = 0.05
ROOT["mp_frame"] = "approved PC tower frame: local frame of AST_002_PC_Tower in MW_P00_Master_v039 (metres)"
ROOT["mp_lift_axis"] = list(P["lift_axis"])
ROOT["mp_lift_full_mm"] = P["lift_full_mm"]
ROOT["mp_replaces"] = "AST_002_cooler_tubes, AST_002_cooler_collars (approved PC)"

pump_fit = [Vector(HC.to_tower(HC.route(z, y)[0])) * 0.001 for z, y in HC.HOSES]
LIFT = O.new("HW-008T__pump_lift", None)
COL.objects.link(LIFT)
LIFT.empty_display_type, LIFT.empty_display_size, LIFT.parent = "ARROWS", 0.02, ROOT
LIFT.location = (pump_fit[0] + pump_fit[1]) / 2
LIFT["mp_note"] = "move along mp_lift_axis (root) by up to mp_lift_full_mm; the pump and the hose ends follow"
bpy.context.view_layer.update()

HOSE = HC.hose_material(bpy)
FIT = bpy.data.materials.new("MP_Rad_Fitting")
FIT.use_nodes = True
_i = FIT.node_tree.nodes["Principled BSDF"].inputs
_i["Base Color"].default_value, _i["Metallic"].default_value, _i["Roughness"].default_value = (0.02, 0.02, 0.022, 1), 0.85, 0.32

TUBES, LEN0 = [], []
for k, (zf, yp) in enumerate(HC.HOSES):
    pts = [Vector(HC.to_tower(p)) * 0.001 for p in HC.route(zf, yp)]
    cu = bpy.data.curves.new(f"tube_{k}", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", HC.HOSE_R * 0.001, 6, 20, True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1)
    sp.use_endpoint_u, sp.order_u = True, 3
    cu.materials.append(HOSE)
    ob = O.new(f"HW-008T__tube_{'inlet' if k == 0 else 'outlet'}", cu)
    COL.objects.link(ob)
    ob.parent = ROOT
    for i, s in enumerate(P["hook_strength"]):
        h = ob.modifiers.new(f"Lift_{i}", "HOOK")
        h.object, h.strength = LIFT, s
        h.use_apply_on_spline = True               # act on the control points, not on the bevelled surface
        h.vertex_indices_set([i])
        h.matrix_inverse = LIFT.matrix_world.inverted()
        h.center = LIFT.matrix_world.translation
    TUBES.append(ob)

# pump-side collars ride on the lift empty (the approved PC's are part of the static AST_002_cooler_collars)
bm = bmesh.new()
for f in pump_fit:
    z0, z1 = (v * 0.001 for v in P["collar_z"])
    m = bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=P["collar_r"] * 0.001, radius2=P["collar_r"] * 0.001, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=m["verts"], vec=(f.x, f.y, (z0 + z1) / 2))
me = bpy.data.meshes.new("pump_collars")
bm.to_mesh(me)
bm.free()
me.materials.append(FIT)
for p_ in me.polygons:
    p_.use_smooth = True
COLLARS = O.new("HW-008T__pump_collars", me)
COL.objects.link(COLLARS)
COLLARS.parent = LIFT
COLLARS.matrix_parent_inverse = LIFT.matrix_world.inverted()
bv = COLLARS.modifiers.new("Edge", "BEVEL")
bv.width, bv.segments, bv.limit_method = 0.0006, 2, "ANGLE"

# radiator-side collars (static): the approved PC keeps them in the same object as the pump collars, which a shot file hides
bm = bmesh.new()
for zf, yp in HC.HOSES:
    c = Vector(HC.to_tower(HC.route(zf, yp)[-1])) * 0.001            # hose end, inside the fitting
    m = bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.0066, radius2=0.0066, depth=0.006)
    bmesh.ops.rotate(bm, verts=m["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    bmesh.ops.translate(bm, verts=m["verts"], vec=(0.020, c.y, c.z))     # x 17 to 23 mm: against the tank face (x 17)
me = bpy.data.meshes.new("radiator_collars")
bm.to_mesh(me)
bm.free()
me.materials.append(FIT)
for p_ in me.polygons:
    p_.use_smooth = True
RCOL = O.new("HW-008T__radiator_collars", me)
COL.objects.link(RCOL)
RCOL.parent = ROOT
bv = RCOL.modifiers.new("Edge", "BEVEL")
bv.width, bv.segments, bv.limit_method = 0.0006, 2, "ANGLE"

ANCH = []
for nme, at, use in (("TUBE_PUMP_IN", pump_fit[0], "inlet hose at the pump (moves with the lift)"), ("TUBE_PUMP_OUT", pump_fit[1], "outlet hose at the pump (moves with the lift)")):
    e = O.new(nme, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size = "SINGLE_ARROW", 0.015
    e.parent, e.matrix_parent_inverse, e.location = LIFT, LIFT.matrix_world.inverted(), at
    e.rotation_euler = Vector((0, 0, -1)).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": nme, "position_mm": [round(c * 1000, 2) for c in at], "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview: approved master parts, copied into the tower frame
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
CTX = ("AST_002_radiator_core", "AST_002_radiator_tank", "AST_002_mb_pcb", "AST_002_ram_panels", "AST_002_ram_pcb", "AST_002_roof_fan_sides",
       "AST_002_roof_fan_insets", "AST_002_fan_roof_rotor_0", "AST_002_fan_roof_rotor_1", "AST_002_fan_roof_rotor_2", "AST_002_PC_Tower")
with bpy.data.libraries.load(str(MASTER), link=True, relative=True) as (src, dst):
    dst.objects = [n for n in src.objects if n in CTX or n.startswith(("AST_001_cooler", "AST_001_Cooler_Logo"))]
def world(o):
    """World matrix through the whole parent chain. Linked objects outside the scene are not evaluated, so their stored
    matrix_world can miss a parent's move (the master lowers the board group, cooler included, by 71 mm through a parent)."""
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.matrix_parent_inverse @ m
        o = o.parent
        m = o.matrix_basis @ m
    return m


TOWER_INV = world(O["AST_002_PC_Tower"]).inverted()
CONTEXT, PUMP = [], []
for lo in [o for o in dst.objects if o and o.name != "AST_002_PC_Tower" and o.type in ("MESH", "FONT", "CURVE")]:
    c = lo.copy()
    c.parent = None
    PV.objects.link(c)
    c.matrix_world = TOWER_INV @ world(lo)
    c.name = "PREVIEW_" + lo.name
    if lo.name.startswith("AST_001"):
        mw = c.matrix_world.copy()
        c.parent = LIFT
        c.matrix_parent_inverse = LIFT.matrix_world.inverted()
        c.matrix_world = mw
        PUMP.append(c)
    else:
        CONTEXT.append(c)

for nme, at, to, sx, sy, w, col in (("KEY", (-330, -220, 360), (0, 110, 370), 0.35, 0.25, 9.0, (1, 0.97, 0.93)),     # under the radiator: it shades the pump from above
                                    ("FILL", (-260, 260, 300), (0, 110, 370), 0.3, 0.3, 2.5, (0.9, 0.94, 1)),
                                    ("RIM", (-20, -260, 410), (5, 110, 380), 0.06, 0.3, 3.0, (0.55, 0.7, 1))):
    li = bpy.data.lights.new(f"LGT_{nme}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx, sy, w, col
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
for nme, at, to, lens, f in (("CAM_hero", (-300, -90, 300), (8, 120, 375), 40, 11), ("CAM_pump", (-190, 10, 330), (5, 100, 340), 45, 8),
                             ("CAM_side", (-430, 120, 350), (10, 120, 360), 35, 11), ("CAM_front", (-60, -170, 400), (-2, 95, 375), 40, 11)):    # front: the lift reads sideways
    cd = bpy.data.cameras.new(nme)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.005, 20
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
    ob = O.new(nme, cd)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
S.camera = O["CAM_hero"]
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.012, 0.016, 1)
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.render.engine, S.render.resolution_x, S.render.resolution_y = "CYCLES", 1600, 900
S.cycles.samples, S.cycles.use_denoising = 96, True


# ------------------------------------------------------------------ checks at rest, half and full lift
def tree(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me_ = e.to_mesh()
    t_ = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me_.vertices], [p.vertices for p in me_.polygons])
    e.to_mesh_clear()
    return t_


def length(ob):
    """Hose centreline length (mm) as deformed: control points moved by the hooks, curve sampled finely."""
    delta = LIFT.location - rest
    cps = [Vector(p.co[:3]) for p in ob.data.splines[0].points]
    cps = [c + delta * (P["hook_strength"][i] if i < len(P["hook_strength"]) else 0) for i, c in enumerate(cps)]
    tmp = bpy.data.curves.new("len", "CURVE")
    tmp.dimensions, tmp.resolution_u = "3D", 64
    sp_ = tmp.splines.new("NURBS")
    sp_.points.add(len(cps) - 1)
    for p_, q in zip(sp_.points, cps):
        p_.co = (*q, 1)
    sp_.use_endpoint_u, sp_.order_u = True, 3
    t_ob = O.new("len", tmp)
    S.collection.objects.link(t_ob)
    bpy.context.view_layer.update()
    me_ = bpy.data.meshes.new_from_object(t_ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    vs = [v.co for v in me_.vertices]
    O.remove(t_ob)
    bpy.data.curves.remove(tmp)
    bpy.data.meshes.remove(me_)
    return sum((b - c).length for b, c in zip(vs[1:], vs[:-1])) * 1000


rest = LIFT.location.copy()
states = {}
for frac in (0.0, 0.5, 1.0):
    LIFT.location = rest + Vector(P["lift_axis"]) * P["lift_full_mm"] * 0.001 * frac
    bpy.context.view_layer.update()
    tt = {t.name: tree(t) for t in TUBES}
    hits = {}
    for c in CONTEXT + [p for p in PUMP if p.type == "MESH"]:          # the pump too: the hoses must only meet its fittings
        ct = tree(c)
        for n_, t_ in tt.items():
            if t_.overlap(ct):
                hits.setdefault(n_, []).append(c.name)
    names = list(tt)
    between = len(tt[names[0]].overlap(tt[names[1]]))
    states[f"lift_{int(frac * P['lift_full_mm'])}mm"] = {"tube_hits": hits, "tube_to_tube": between,
                                                          "control_length_mm": {t.name: round(length(t), 1) for t in TUBES}}
LIFT.location = rest
bpy.context.view_layer.update()

rep = {"asset": "HW-008 tubes", "version": a.out, "tubes": [t.name for t in TUBES], "hose_r_mm": HC.HOSE_R, "states": states, "anchors": ANCH,
       "parameters": P, "preview_context": sorted(c.name for c in CONTEXT), "preview_pump_parts": len(PUMP)}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, relative_remap=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-008_tubes_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / f"12_Logs/build_tubes_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k in ("version", "states", "preview_pump_parts")}))
