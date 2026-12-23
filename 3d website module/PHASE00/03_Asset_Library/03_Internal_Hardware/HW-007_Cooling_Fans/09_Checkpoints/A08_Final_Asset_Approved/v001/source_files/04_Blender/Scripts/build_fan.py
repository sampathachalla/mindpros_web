"""HW-007 120 mm case fan: standalone, reusable asset. The frame and pads come from 02_Sculta/Exports/HW-007_vNNN.glb; the rotor (hub and 7 curved
blades), cap print, rear label, cable, plug, materials, anchors and the preview light are made here. The desk master is not opened.

blender -b --factory-startup --python-exit-code 3 -P build_fan.py -- --glb v001 --out v001 [--glb-out]
All sizes are mm: fan axis = z, air flows from the front (+z) to the back (-z), z = 0 at the frame middle. Standard: 120 x 120 x 25 mm frame,
4.3 mm holes on a 105 mm square, 2.54 mm pin pitch. Everything else (hub, blades, cable, plug) is an estimate. An existing .blend is never overwritten.
The rotor is one object with its origin on the fan axis; it spins about local Z, clockwise seen from the front (negative angle).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--glb", default="v001")
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
PROJECT = HOME.parents[2]
OUT = HOME / "04_Blender" / f"HW-007_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)
T = Matrix.Translation

# ------------------------------------------------------------------ tunable values (mm, degrees)
P = dict(blades=7, hub_r=20.5, hub_z=(-7.2, 10.0), cap_r=16.2, cap_h=0.5, root_r=19.6, tip_r=56.9, z_mid=1.6, h_root=17.0, h_tip=15.0,
         span_root=44.0, span_tip=41.0, sweep=16.0, camber=1.4, t_mid=1.5, t_edge=0.35, cable_r=1.5, bore_r=58.2, strut_back=-8.5)


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=0.0, scale=900):
    m = M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    i = p.inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Specular IOR Level"].default_value, i["Coat Weight"].default_value, i["Coat Roughness"].default_value = spec, coat, 0.2
    if grain:
        tc, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 3
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.00003
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


FRAME = mat("MP_Fan_Frame", (0.016, 0.016, 0.018), 0.55, spec=0.4, grain=0.25, scale=2500)
BLADE = mat("MP_Fan_Blade", (0.010, 0.010, 0.012), 0.26, spec=0.5, coat=0.1)
CAP = mat("MP_Fan_Cap", (0.020, 0.020, 0.022), 0.62, spec=0.4, grain=0.2, scale=4000)
RUBBER = mat("MP_Fan_Rubber", (0.030, 0.030, 0.032), 0.85, spec=0.3)
PRINT = mat("MP_Fan_Print", (0.42, 0.43, 0.45), 0.6)
LABEL = mat("MP_Fan_Label", (0.012, 0.012, 0.014), 0.4, spec=0.45, coat=0.15)
WHITE = mat("MP_Fan_Label_White", (0.74, 0.75, 0.76), 0.45)
BLUE = mat("MP_Fan_Label_Blue", (0.0, 0.055, 0.50), 0.4)
PLUG = mat("MP_Fan_Plug", (0.014, 0.014, 0.016), 0.45, spec=0.45)
SHRINK = mat("MP_Fan_Heatshrink", (0.010, 0.010, 0.011), 0.3, spec=0.5)
PIN = mat("MP_Fan_Pin", (0.83, 0.53, 0.19), 0.25, metal=1.0)
HOLE = mat("MP_Fan_Hole", (0.002, 0.002, 0.002), 0.6)
LIB = PROJECT / "04_Material_Library" / "MP_Material_Library_v002.blend"     # shared braided cable, linked
with bpy.data.libraries.load(str(LIB), link=True, relative=True) as (src, dst):
    dst.materials = ["MPL_Braided_Cable"]
BRAID = dst.materials[0]


# ------------------------------------------------------------------ geometry helpers (mm)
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


def box(cx, cy, z0, w, d, h, bevel=0.1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * w, cy + v.co.y * d, z0 + (v.co.z + 0.5) * h))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.3 * min(w, d, h)), segments=2, profile=0.5, affect="EDGES")
    return done(bm)


def disc(r, z0, h, n=96, bevel=0.0, cx=0.0, cy=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=h, matrix=T((cx, cy, z0 + h / 2)))
    if bevel:
        top = [e for e in bm.edges if all(abs(v.co.z - (z0 + h)) < 1e-5 for v in e.verts) and e.is_boundary is False and len(e.link_faces) == 2
               and any(abs(f.normal.z) < 0.5 for f in e.link_faces)]
        bmesh.ops.bevel(bm, geom=top, offset=bevel, segments=4, profile=0.5, affect="EDGES")
    return done(bm, 40)


FONT = {k: bpy.data.fonts.load(f"C:/Windows/Fonts/{f}") for k, f in (("b", "arialbd.ttf"), ("r", "arial.ttf"))}


def text(body, size, x, y, z, rot=0, f="r", flip=False, h=0.012):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.font, cu.resolution_u = body, size, "CENTER", "CENTER", h / 2, FONT[f], 4
    ob = O.new("tmp", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(T((x, y, z)) @ (Matrix.Rotation(math.pi, 4, "Y") if flip else Matrix()) @ Matrix.Rotation(math.radians(rot), 4, "Z"))
    return me


def joined(pairs, name):
    """[(mesh, material)] -> one mesh with one slot per material."""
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


# ------------------------------------------------------------------ blade: curved, swept, cambered, thick in the middle and thin at the edges
def blade_point(u, v):
    r = P["root_r"] + (P["tip_r"] - P["root_r"]) * u
    tip = max(0.0, (u - 0.84) / 0.16)                           # rounded tip corners
    cut = 0.30 * (1 - math.sqrt(max(0.0, 1 - tip * tip)))
    v = cut + (1 - 2 * cut) * v
    span = math.radians(P["span_root"] + (P["span_tip"] - P["span_root"]) * u)
    th = math.radians(P["sweep"]) * u * u + span * v
    h = P["h_root"] + (P["h_tip"] - P["h_root"]) * u
    z = P["z_mid"] + h * (0.5 - v) + P["camber"] * math.sin(math.pi * v) * (0.6 + 0.4 * u)
    return Vector((r * math.cos(th), r * math.sin(th), z))


def blade_mesh(angle):
    NU, NV = 30, 22
    grid = [[blade_point(iu / (NU - 1), iv / (NV - 1)) for iv in range(NV)] for iu in range(NU)]
    bm = bmesh.new()
    top, bot = [], []
    for iu in range(NU):
        rt, rb = [], []
        for iv in range(NV):
            du = grid[min(iu + 1, NU - 1)][iv] - grid[max(iu - 1, 0)][iv]
            dv = grid[iu][min(iv + 1, NV - 1)] - grid[iu][max(iv - 1, 0)]
            n = du.cross(dv).normalized()
            v = iv / (NV - 1)
            t = P["t_edge"] + (P["t_mid"] - P["t_edge"]) * math.sin(math.pi * v) ** 0.6
            t *= 1.0 - 0.35 * iu / (NU - 1)                      # thinner towards the tip
            rt.append(bm.verts.new(grid[iu][iv] + n * t / 2))
            rb.append(bm.verts.new(grid[iu][iv] - n * t / 2))
        top.append(rt)
        bot.append(rb)
    for iu in range(NU - 1):
        for iv in range(NV - 1):
            bm.faces.new((top[iu][iv], top[iu + 1][iv], top[iu + 1][iv + 1], top[iu][iv + 1]))
            bm.faces.new((bot[iu][iv + 1], bot[iu + 1][iv + 1], bot[iu + 1][iv], bot[iu][iv]))
    for iu in range(NU - 1):                                     # leading and trailing edges
        for iv in (0, NV - 1):
            bm.faces.new((top[iu][iv], bot[iu][iv], bot[iu + 1][iv], top[iu + 1][iv]))
    for iu in (0, NU - 1):                                       # root (inside the hub) and tip
        for iv in range(NV - 1):
            bm.faces.new((top[iu][iv], top[iu][iv + 1], bot[iu][iv + 1], bot[iu][iv]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.rotate(bm, verts=bm.verts[:], cent=(0, 0, 0), matrix=Matrix.Rotation(angle, 3, "Z"))
    return done(bm, 50, fix=False)


# ------------------------------------------------------------------ asset structure
COL = bpy.data.collections.new("HW-007_Cooling_Fan")
S.collection.children.link(COL)
ROOT = O.new("HW-007__root", None)
ROOT.empty_display_size = 0.03
COL.objects.link(ROOT)


def part(name, me, at=(0, 0, 0), parent=None):
    if me.name != name:
        me.name = name
    me.transform(MM @ T(-Vector(at)))
    ob = O.new(f"HW-007__{name}", me)
    COL.objects.link(ob)
    ob.parent, ob.location = parent or ROOT, Vector(at) * 0.001
    return ob


def edge_bevel(ob, w):
    b = ob.modifiers.new("Edge", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap, b.harden_normals = w * 0.001, 2, "ANGLE", math.radians(40), True, True
    ob.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True


before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HOME / f"02_Sculta/Exports/HW-007_{a.glb}.glb"))
G = {}
for o in [o for o in O if o not in before]:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(MM.inverted() @ o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        G[o.name.split(".")[0]] = done(bm, 20)                 # below the 11.25 deg corner steps x2: flat faces stay flat (v001 streaks)
for o in [o for o in O if o not in before]:
    O.remove(o, do_unlink=True)
for m in [m for m in M if not m.name.startswith(("MP_Fan", "MPL_"))]:
    M.remove(m)

frame = part("frame", joined([(G["fan_frame"], FRAME)], "frame"))
edge_bevel(frame, 0.35)
pads = part("pads", joined([(G["fan_pads"], RUBBER)], "pads"))
edge_bevel(pads, 0.3)

# rotor: hub + blades + cap, one object, origin on the axis
z0, z1 = P["hub_z"]
blades = [blade_mesh(-math.tau * k / P["blades"]) for k in range(P["blades"])]
bvh = [BVHTree.FromPolygons([v.co for v in b.vertices], [p.vertices for p in b.polygons]) for b in blades]
blade_touch = [(k, (k + 1) % P["blades"]) for k in range(P["blades"]) if bvh[k].overlap(bvh[(k + 1) % P["blades"]])]
hub = disc(P["hub_r"], z0, z1 - z0, 128, bevel=1.4)
cap = disc(P["cap_r"], z1 - 0.05, P["cap_h"] + 0.05, 128, bevel=0.25)
logo = [text("MindPROS", 4.4, 0, 0.9, z1 + P["cap_h"] + 0.002, f="b"), text("HW-007", 1.9, 0, -3.6, z1 + P["cap_h"] + 0.002)]
rotor = part("rotor", joined([(hub, BLADE)] + [(b, BLADE) for b in blades] + [(cap, CAP)] + [(m, PRINT) for m in logo], "rotor"))
rotor["mp_spin_axis"] = "local Z, clockwise seen from the front (negative angle)"

# rear label on the motor mount (back face at z = -12.5)
LZ = -12.5
lab = [(disc(18.0, LZ - 0.08, 0.08, 128), LABEL), (box(0, -9.6, LZ - 0.084, 18, 1.0, 0.004, 0), BLUE)]
lab += [(text(b, s, 0, y, LZ - 0.083, f=f, flip=True, h=0.006), m) for b, s, y, f, m in
        (("MindPROS", 5.0, 4.6, "b", WHITE), ("120 mm CASE FAN", 1.9, -0.4, "r", WHITE), ("4-PIN PWM   12 V", 1.6, -3.6, "r", PRINT), ("HW-007  REV 001", 1.4, -6.4, "r", PRINT))]
part("label", joined(lab, "label"), (0, 0, LZ))

# cable: along the back of one strut, out past the frame side, ending in a 4-pin plug
CR = P["cable_r"]
cz = LZ - CR - 0.05
pts = [(14.8, 14.8, cz), (40.0, 40.0, cz), (46.0, 44.0, cz), (56.0, 45.0, cz), (64.0, 45.0, cz - 0.5), (74.0, 44.0, cz - 3.5), (86.0, 40.0, cz - 10.0),
       (98.0, 33.0, cz - 16.0), (108.0, 25.0, cz - 19.0)]
cu = bpy.data.curves.new("cable", "CURVE")
cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", CR, 6, 16
sp = cu.splines.new("NURBS")
sp.points.add(len(pts) - 1)
for p, q in zip(sp.points, pts):
    p.co = (*q, 1)
sp.use_endpoint_u, sp.order_u = True, 4
tmp = O.new("tmp", cu)
COL.objects.link(tmp)
bpy.context.view_layer.update()
cable_me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
O.remove(tmp)
bpy.data.curves.remove(cu)
cable_me.materials.clear()
cable_me.materials.append(BRAID)
for f in cable_me.polygons:
    f.use_smooth = True
part("cable", cable_me)
end, d = Vector(pts[-1]), (Vector(pts[-1]) - Vector(pts[-2])).normalized()
plug_rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()          # plug local +Z points away from the cable
pl = [(disc(CR + 0.35, -11.0, 11.0, 48), SHRINK), (box(0, 0, 0, 10.2, 5.0, 13.0, 0.3), PLUG), (box(3.6, 3.0, 2.0, 2.0, 1.6, 9.0, 0.2), PLUG)]
pl += [(disc(0.55, 12.95, 0.06, 24, cx=-3.81 + 2.54 * i), HOLE) for i in range(4)] + [(disc(0.32, 12.9, 0.12, 16, cx=-3.81 + 2.54 * i), PIN) for i in range(4)]
plug_me = joined(pl, "plug")
plug_me.transform(T(end - d * 1.0) @ plug_rot)
part("plug", plug_me, tuple(end))

# ------------------------------------------------------------------ anchors: forward = local -Z, up = local +Y (project rule)
ANCH = []
for n, at, fwd, use in (("FAN_FRONT", (0, 0, 60), (0, 0, -1), "looks into the fan along the airflow"), ("FAN_HUB", (0, 0, z1 + P["cap_h"]), (0, 0, -1), "cap centre"),
                        ("FAN_BACK", (0, 0, -60), (0, 0, 1), "looks at the rear label"), ("FAN_AIR_OUT", (0, 0, -12.5), (0, 0, -1), "airflow exit, back face"),
                        ("FAN_PLUG", tuple(end + d * 13.0), tuple(d), "plug front, pin side")):
    e = O.new(n, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.01, ROOT, Vector(at) * 0.001
    e.rotation_mode, e.rotation_euler = "XYZ", Vector(fwd).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": n, "position_mm": [round(c, 2) for c in at], "forward": [round(c, 3) for c in fwd], "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview light and cameras (not part of the asset)
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
for n, at, to, sx, sy_, w, c in (("KEY", (-260, 120, 360), (0, 0, 0), 300, 200, 9.0, (1, 0.97, 0.93)), ("RIM", (180, 260, -40), (0, 0, 0), 60, 360, 2.6, (0.2, 0.46, 1)),
                                 ("FILL", (260, -120, 260), (0, 0, 0), 260, 260, 2.2, (0.85, 0.92, 1))):
    li = bpy.data.lights.new(f"LGT_{n}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx / 1000, sy_ / 1000, w, c
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
for n, at, to, lens, f in (("CAM_hero", (150, -170, 250), (0, 0, 0), 62, 11), ("CAM_front", (0, 0, 470), (0, 0, 0), 70, 16), ("CAM_back", (-170, 170, -230), (20, 10, -10), 55, 11),
                           ("CAM_hub", (45, -60, 95), (0, 0, 4), 70, 8)):
    cd = bpy.data.cameras.new(n)
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.005, 20
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f
    ob = O.new(n, cd)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
S.camera = O["CAM_hero"]
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.024, 0.03, 1)
S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"
S.render.engine, S.render.resolution_x, S.render.resolution_y = "CYCLES", 1600, 900
S.cycles.samples, S.cycles.use_denoising = 96, True

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def tree(ob, extra=Matrix.Identity(4)):
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    mw = extra @ ob.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [p.vertices for p in me.polygons])
    e.to_mesh_clear()
    return t


rv = [v.co * 1000 for v in rotor.data.vertices]
radial = max(math.hypot(v.x, v.y) for v in rv if v.z < z1 - 0.1 and math.hypot(v.x, v.y) > P["hub_r"] + 0.5)
fr, pd, cb, pg = tree(frame), tree(pads), tree(O["HW-007__cable"]), tree(O["HW-007__plug"])
spin = []
for k in range(12):                                          # one blade pitch in 12 steps
    ang = -math.tau / P["blades"] * k / 12
    if tree(rotor, Matrix.Rotation(ang, 4, "Z")).overlap(fr):
        spin.append(round(math.degrees(ang), 1))
pts_all = [(o.matrix_world @ v.co) for o in COL.objects if o.type == "MESH" and o.name not in ("HW-007__cable", "HW-007__plug") for v in o.evaluated_get(dg).data.vertices]
lo, hi = ([round(f(p[i] for p in pts_all) * 1000, 3) for i in range(3)] for f in (min, max))
rep = {"size_mm_without_cable": [round(h - l, 3) for l, h in zip(lo, hi)], "min": lo, "max": hi, "blade_radius_max": round(radial, 3), "bore_radius": P["bore_r"],
       "tip_clearance": round(P["bore_r"] - radial, 3), "rotor_z": [round(min(v.z for v in rv), 3), round(max(v.z for v in rv), 3)], "strut_back_face_z": P["strut_back"],
       "blade_touch": blade_touch, "rotor_hits_frame_at_deg": spin, "cable_hits_frame": bool(cb.overlap(fr)), "cable_hits_pads": bool(cb.overlap(pd)),
       "plug_hits_frame": bool(pg.overlap(fr)), "objects": len(COL.objects),
       "triangles": sum(len(o.evaluated_get(dg).data.loop_triangles) for o in COL.objects if o.type == "MESH"), "anchors": ANCH, "parameters": P,
       "materials": sorted(m.name for m in M if "Preview" not in m.name)}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, relative_remap=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects)
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-007_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "materials", "parameters")}))
