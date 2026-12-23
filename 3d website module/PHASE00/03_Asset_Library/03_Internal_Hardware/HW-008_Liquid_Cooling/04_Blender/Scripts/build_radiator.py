"""HW-008 360 radiator v001: close-up, standalone version for LCG02 scene 08 (camera slides between the fins). The approved PC keeps its plain box.
Rails, tank, end cap and fittings come from 02_Sculta/Exports/HW-008_radiator_vNNN.glb; flat tubes, folded fins, print, materials, anchors and
the preview (light, three linked HW-007 fans) are made here. The desk master is not opened. An existing .blend is never overwritten.

blender -b --factory-startup --python-exit-code 3 -P build_radiator.py -- --glb v001 --out v001 [--glb-out]
v008: rim with screw tabs (glb v002), open zigzag fins at 16 per inch with bare metal edges, light from behind so the edges read.
Sizes in mm. x across (120), y along the length (end tank at +y), z through the core (fans on -z), origin at the core centre.
Placement in the approved PC tower frame: translate (-45, 20, 445), no rotation.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--glb", default="v002")
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
HW = HOME.parent
OUT = HOME / "04_Blender" / f"HW-008_radiator_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)
T = Matrix.Translation

# ------------------------------------------------------------------ tunable values (mm)
P = dict(inner=58.2, tubes=12, tube_w=1.8, core_z=12.2, fin_z=11.7, y0=-181.95, y1=173.95, fin_pitch=1.5875, fin_turn=0.17, fin_jitter=0.035, fin_inset=0.06,
         fin_t=0.09, fin_arc=6, hose_r=5.6,fans_y=(-113.5, 8.5, 130.5), fan_gap=3.6,      # 3.6: the HW-007 cable (3.26 mm proud of the frame) clears the rails
         light_w=dict(KEY=1.6, RIM=1.2, FILL=0.5, BACK=1.9, SIDE=2.2, END=2.0, UNDER=1.6))


def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=0.0, scale=2000):
    m = M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    i = nt.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Specular IOR Level"].default_value, i["Coat Weight"].default_value = spec, coat
    if grain:
        tc, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 3
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.00003
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


FIN = mat("MP_Rad_Fin", (0.010, 0.010, 0.011), 0.60, metal=0.1, spec=0.30)       # black-painted aluminium, as REF-HW-008-01
FIN_EDGE = mat("MP_Rad_Fin_Edge", (0.50, 0.50, 0.51), 0.36, metal=0.95)          # sheet edge, thin paint worn to the metal
TUBE = mat("MP_Rad_Tube", (0.045, 0.045, 0.047), 0.34, metal=0.8, spec=0.5)
RAIL = mat("MP_Rad_Rail", (0.014, 0.014, 0.016), 0.44, spec=0.45, grain=0.3, scale=3000)
TANK = mat("MP_Rad_Tank", (0.012, 0.012, 0.014), 0.50, spec=0.40, grain=0.25, scale=5000)
FITTING = mat("MP_Rad_Fitting", (0.020, 0.020, 0.022), 0.32, metal=0.85)
PRINT = mat("MP_Rad_Print", (0.55, 0.56, 0.58), 0.6)


def done(bm, deg=35, fix=True):
    if fix:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    if len(me.polygons):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def box(cx, cy, cz, w, d, h, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * w, cy + v.co.y * d, cz + v.co.z * h))
    if bevel:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().y) > 0.9],
                        offset=min(bevel, 0.45 * min(w, h)), segments=3, profile=0.5, affect="EDGES")
    return done(bm, 50)


FONT = {k: bpy.data.fonts.load(f"C:/Windows/Fonts/{f}") for k, f in (("b", "arialbd.ttf"), ("r", "arial.ttf"))}


def side_text(body, size, y, z, f="r"):
    """Print on the outer face of the -x rail, read from outside (x = -60)."""
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.font = body, size, "CENTER", "CENTER", 0.004, FONT[f]
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(T((-60.006, y, z)) @ Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    return me


def joined(pairs, name):
    bm, mats = bmesh.new(), []
    for me, m in pairs:
        if m not in mats:
            mats.append(m)
        n = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f.material_index = mats.index(m)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


COL = bpy.data.collections.new("HW-008_Radiator_360")
S.collection.children.link(COL)
ROOT = O.new("HW-008R__root", None)
ROOT.empty_display_size = 0.05
COL.objects.link(ROOT)
ROOT["mp_pc_frame"] = "approved PC tower frame = this frame translated by (-45, 20, 445) mm, no rotation"


def part(name, me, bevel=0.0):
    me.name = name
    me.transform(MM)
    ob = O.new(f"HW-008R__{name}", me)
    COL.objects.link(ob)
    ob.parent = ROOT
    if bevel:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap, b.harden_normals = bevel * 0.001, 2, "ANGLE", math.radians(40), True, True
        ob.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HOME / f"02_Sculta/Exports/HW-008_radiator_{a.glb}.glb"))
G = {}
for o in [o for o in O if o not in before]:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(MM.inverted() @ o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        G[o.name.split(".")[0]] = done(bm, 20)
for o in [o for o in O if o not in before]:
    O.remove(o, do_unlink=True)
for m in [m for m in M if not m.name.startswith("MP_Rad")]:
    M.remove(m)

prt = [(side_text("MindPROS", 7.0, 60.0, 0.5, "b"), PRINT), (side_text("360 RADIATOR  ·  HW-008", 2.4, 60.0, -6.0), PRINT)]
part("rails", joined([(G["rad_rails"], RAIL)] + prt, "rails"), 0.25)
part("tank", joined([(G["rad_tank"], TANK)], "tank"), 1.2)
part("end_cap", joined([(G["rad_cap"], TANK)], "end_cap"), 0.8)
part("fittings", joined([(G["rad_fittings"], FITTING)], "fittings"), 0.3)

# ------------------------------------------------------------------ flat tubes and folded fins
n, tw, inner = P["tubes"], P["tube_w"], P["inner"]
gap = (2 * inner - n * tw) / (n + 1)
tube_x = [-inner + gap + tw / 2 + i * (gap + tw) for i in range(n)]
part("tubes", joined([(box(x, (P["y0"] + P["y1"]) / 2, 0, tw, P["y1"] - P["y0"], 2 * P["core_z"], 0.6), TUBE) for x in tube_x], "tubes"))
walls = [-inner] + [w for x in tube_x for w in (x - tw / 2, x + tw / 2)] + [inner]
bm = bmesh.new()
fz, pitch, ins = P["fin_z"], P["fin_pitch"], P["fin_inset"]
plates = 0
for g in range(n + 1):
    xl, xr = walls[2 * g] + ins, walls[2 * g + 1] - ins
    pts, y, k = [], P["y0"] + 0.45, 0
    r = pitch * P["fin_turn"]                                  # tight turn at each tube wall; the rest of the pitch is the slope of the zigzag
    rng = random.Random(g)
    while y + pitch < P["y1"] - 0.45:
        s = 1 if k % 2 == 0 else -1
        a_, b_ = (xl + r, xr - r) if s > 0 else (xr - r, xl + r)
        j_ = rng.uniform(-1, 1) * P["fin_jitter"]                  # hand-handled fins are never perfectly even
        rise = pitch - 2 * r
        pts += [(a_, y), ((a_ + b_) / 2, y + rise / 2 + j_), (b_, y + rise)]
        cy = y + rise + r
        pts += [(b_ + s * r * math.sin(math.pi * j / P["fin_arc"]), cy - r * math.cos(math.pi * j / P["fin_arc"])) for j in range(1, P["fin_arc"])]
        y, k = y + pitch, k + 1
    plates += k
    lo = [bm.verts.new((x, yy, -fz)) for x, yy in pts]
    hi = [bm.verts.new((x, yy, fz)) for x, yy in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
fins = done(bm, 60, fix=False)
fins.materials.append(FIN)
fins.materials.append(FIN_EDGE)
fins_ob = part("fins", fins)
sol = fins_ob.modifiers.new("Sheet", "SOLIDIFY")                 # real fin stock thickness, so the crests catch light
sol.thickness, sol.offset, sol.use_even_offset = P["fin_t"] * 0.001, 0.0, True
sol.material_offset_rim = 1
ROOT["mp_fins_per_inch"] = round(25.4 / pitch, 1)

# ------------------------------------------------------------------ hoses: the approved PC tube route (phase00_tower_detail.py, cooler_tubes), in this frame
# Route and sleeve come from hw008_common.py, shared with the bendable tubes (build_tubes.py), so both always match.
# Separate object, so the scene 03 bendable tubes can replace it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hw008_common as HC
BRAID = HC.hose_material(bpy)
hose_mes, HOSE_ENDS = [], []
for zf, yt in HC.HOSES:
    pts = HC.route(zf, yt)
    cu = bpy.data.curves.new("hose", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", P["hose_r"], 6, 16, True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1)
    sp.use_endpoint_u, sp.order_u = True, 3
    tmp = O.new("tmp", cu)
    COL.objects.link(tmp)
    bpy.context.view_layer.update()
    hose_mes.append(bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    O.remove(tmp)
    bpy.data.curves.remove(cu)
    HOSE_ENDS.append(pts[0])
hm = joined([(m_, BRAID) for m_ in hose_mes], "hoses")
for f in hm.polygons:
    f.use_smooth = True
hoses_ob = part("hoses", hm)
hoses_ob["mp_note"] = "first hose = upper fitting (inlet); ends at the pump's top collars in the approved PC; hide when the scene 03 bendable tubes are used"

# ------------------------------------------------------------------ anchors: forward = local -Z, up = local +Y (project rule)
ANCH = []
for nme, at, fwd, use in (("RAD_INLET", (67, 185, 2), (1, 0, 0), "upper fitting, coolant in from the pump"),
                          ("RAD_OUTLET", (67, 185, -11.5), (1, 0, 0), "lower fitting, coolant back to the pump"),
                          ("RAD_FIN_ENTRY", (0, -175, 16), (0, 1, 0), "start of a slide along the fin field (roof side)"),
                          ("RAD_FIN_EXIT", (0, 165, 16), (0, 1, 0), "end of the slide, before the tank"),
                          ("RAD_FAN_SIDE", (0, 8.5, -60), (0, 0, 1), "looks up at the fan side, middle fan"),
                          ("HOSE_PUMP_IN", HOSE_ENDS[0], (0, 0, -1), "upper hose end, in the pump's top collar (approved PC position)"),
                          ("HOSE_PUMP_OUT", HOSE_ENDS[1], (0, 0, -1), "lower hose end, in the pump's top collar (approved PC position)")):
    e = O.new(nme, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.02, ROOT, Vector(at) * 0.001
    e.rotation_mode, e.rotation_euler = "XYZ", Vector(fwd).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": nme, "position_mm": list(at), "forward": list(fwd), "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview: three linked HW-007 fans under the radiator, light, cameras
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
fan_blend = HW / "HW-007_Cooling_Fans/04_Blender/HW-007_v002.blend"
with bpy.data.libraries.load(str(fan_blend), link=True, relative=True) as (src, dst):
    dst.collections = ["HW-007_Cooling_Fan"]
fan_col = dst.collections[0]
# The fan's own cable is shaped for a fan lying face down: flipped under the radiator it would rise into the rails, tank or hoses.
# The preview instances the fan body without it and gives each fan the way a builder routes it: along the back face, round the frame edge
# on the -x side, then hanging down. The HW-007 asset is not changed.
body = bpy.data.collections.new("PREVIEW_fan_body")
for o in fan_col.all_objects:
    if o.name not in ("HW-007__cable", "HW-007__plug"):
        body.objects.link(o)
src_cable, src_plug = O["HW-007__cable"], O["HW-007__plug"]
CRf = 1.5
czf = -12.5 - CRf - 0.05
old_d = (Vector((108.0, 25.0, czf - 19.0)) - Vector((98.0, 33.0, czf - 16.0))).normalized()
fz_c = -13.5 - P["fan_gap"] - 12.8
FAN_PARTS = []
for k, yc in enumerate(P["fans_y"]):
    e = O.new(f"PREVIEW_fan_{k}", None)
    e.instance_type, e.instance_collection = "COLLECTION", body
    e.location, e.rotation_euler = (0, yc / 1000, fz_c / 1000), (math.pi, 0, math.pi)  # intake down, air up through the core; cable side -x, away from the hoses
    PV.objects.link(e)
    bpy.context.view_layer.update()
    cpts = [(14.8, -14.8, czf), (40.0, -40.0, czf), (46.0, -44.0, czf), (56.0, -45.0, czf), (61.0, -45.0, czf + 0.3), (63.2, -45.0, czf + 2.5),
            (63.4, -45.0, 0.0), (63.4, -44.5, 14.0), (63.8, -43.0, 32.0), (64.2, -41.0, 52.0)]       # fan local mm; local +z = down here
    cu = bpy.data.curves.new("fan_cable", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", CRf / 1000, 6, 16
    sp = cu.splines.new("NURBS")
    sp.points.add(len(cpts) - 1)
    for p_, q in zip(sp.points, cpts):
        p_.co = (*(Vector(q) * 0.001), 1)
    sp.use_endpoint_u, sp.order_u = True, 3
    for m_ in src_cable.data.materials:
        cu.materials.append(m_)
    cab = O.new(f"PREVIEW_fan_{k}_cable", cu)
    PV.objects.link(cab)
    cab.matrix_world = e.matrix_world
    new_d = (Vector(cpts[-1]) - Vector(cpts[-2])).normalized()
    pl = O.new(f"PREVIEW_fan_{k}_plug", src_plug.data)
    PV.objects.link(pl)
    pl.matrix_world = e.matrix_world @ T(Vector(cpts[-1]) * 0.001) @ old_d.rotation_difference(new_d).to_matrix().to_4x4()
    FAN_PARTS += [(e, o) for o in body.all_objects if o.type == "MESH"] + [(None, cab), (None, pl)]
for nme, at, to, sx, sy_, w, c in (("KEY", (-300, -250, 420), (0, 0, 0), 500, 300, 0, (1, 0.97, 0.93)), ("RIM", (260, 300, 60), (0, 0, 0), 80, 500, 0, (0.45, 0.62, 1)),
                                   ("FILL", (320, -260, 200), (0, 0, 0), 400, 400, 0, (0.9, 0.94, 1)), ("SIDE", (-430, 60, 150), (-60, 20, 0), 300, 200, 0, (1, 0.98, 0.95)), ("END", (330, 430, 120), (62, 185, 0), 220, 220, 0, (1, 0.98, 0.95)),
                                   ("BACK", (0, 430, 270), (0, 0, 0), 560, 240, 0, (1, 0.98, 0.95)),
                                   ("UNDER", (160, -280, -260), (0, -10, -30), 300, 200, 0, (0.92, 0.95, 1))):     # soft neutral light on the fan faces
    li = bpy.data.lights.new(f"LGT_{nme}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx / 1000, sy_ / 1000, P["light_w"][nme], c
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
for nme, at, to, lens, f in (("CAM_hero", (14, -385, 215), (0, -72, 0), 52, 22), ("CAM_low", (95, -330, 95), (0, -10, 0), 50, 22), ("CAM_macro", (10, -78, 62), (0, -20, 12), 70, 22),
                             ("CAM_tank", (150, 260, 55), (62, 185, -4), 55, 11), ("CAM_side", (-260, -60, 30), (-60, 30, 0), 50, 16),
                             ("CAM_fans", (110, -330, -120), (0, -10, -25), 45, 16)):
    cd = bpy.data.cameras.new(nme)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.002, 20
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
    ob = O.new(nme, cd)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
S.camera = O["CAM_hero"]
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.014, 0.018, 1)
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.render.engine, S.render.resolution_x, S.render.resolution_y = "CYCLES", 1600, 900
S.cycles.samples, S.cycles.use_denoising = 96, True

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def tree(ob, mw=None):
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    mw = mw or ob.matrix_world
    t_ = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [p.vertices for p in me.polygons])
    e.to_mesh_clear()
    return t_


parts = {k: O[f"HW-008R__{k}"] for k in ("rails", "tank", "end_cap", "fittings", "tubes", "fins", "hoses")}
trees = {k: tree(o) for k, o in parts.items()}
touch = {f"{a_} / {b_}": len(trees[a_].overlap(trees[b_])) for i, a_ in enumerate(trees) for b_ in list(trees)[i + 1:] if trees[a_].overlap(trees[b_])}
fan_hits = []
for e, src_ob in FAN_PARTS:
    t_ = tree(src_ob, e.matrix_world @ src_ob.matrix_world if e else src_ob.matrix_world)
    hits = [n_ for n_, tr in trees.items() if t_.overlap(tr)]
    if hits:
        fan_hits.append(((e.name if e else ""), src_ob.name, hits))
pts = [(o.matrix_world @ v.co) for o in COL.objects if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices]
lo, hi = ([round(f(p[i] for p in pts) * 1000, 3) for i in range(3)] for f in (min, max))
rep = {"asset": "HW-008 radiator", "version": a.out, "size_mm": [round(h - l, 3) for l, h in zip(lo, hi)], "min": lo, "max": hi, "tubes": n, "fin_gaps": n + 1,
       "fin_plates": plates, "fins_per_inch": ROOT["mp_fins_per_inch"], "touching_parts": touch, "fan_hits": fan_hits, "objects": len(COL.objects),
       "triangles": sum(len(o.evaluated_get(dg).data.loop_triangles) for o in COL.objects if o.type == "MESH"), "anchors": ANCH, "parameters": P,
       "materials": sorted(m.name for m in M if m.name.startswith("MP_Rad"))}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, relative_remap=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-008_radiator_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build_radiator_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "materials", "parameters")}))
