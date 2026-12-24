"""DSP-002 left monitor: detailed, standalone version with the inside. The approved desk master is not opened or changed.
Hard parts come from 02_Sculta/Exports/DSP-002_parts_vNNN.glb; cables, circuit traces, board print, materials and checks are made here.
Outside sizes are the approved desk monitor's (AST_007). The inside is an ESTIMATED layout: there is no teardown reference.

blender -b --factory-startup --python-exit-code 3 -P build_monitor.py -- --glb v001 --out v001
Writes DSP-002_monitor_<out>.blend (closed) and DSP-002_monitor_<out>_apart.blend (same parts, layers pulled apart, turned upright). No render.
Sizes in mm. X right seen from the front, -Y towards the viewer, Z up, landscape; origin = AST_007_Panel. Existing files are never overwritten.
Root property "apart" (0..1) pulls the layers apart; 0 is the real position.
"""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

T0 = time.time()
ap = argparse.ArgumentParser()
ap.add_argument("--glb", default="v001")
ap.add_argument("--out", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
OUT = HOME / f"04_Blender/DSP-002_monitor_{a.out}.blend"
OUT_APART = OUT.with_name(OUT.stem + "_apart.blend")
for f in (OUT, OUT_APART):
    if f.exists():
        sys.exit(f"ERROR refusing to overwrite {f}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)

# ------------------------------------------------------------------ tunable values (mm)
P = dict(ribbon_t=0.16, wire_r=0.55, coax_r=0.6, trace_h=0.03,
         # how far each layer moves (Y) when "apart" is 1
         apart=dict(L01_glass=-260, L02_panel=-200, L05_frame=-140, L03_graphite=-70, L04_heat=0, L06_source=0, L07_main=60, L08_ports=60, L09_tcon=60,
                    L10_power=60, L11_sound=60, L12_mount=120, L13_light=170, L14_shell=240, L15_ring=290))
# approved outside, read from the desk master (AST_007_*, panel frame): part -> min, max
APPROVED = {"frame_rim": ((-357, -15, -204), (357, -3, 204)), "bezel_gasket": ((-355, -14.6, -202), (355, -12, 202)), "shell_back": ((-260, -3, -150), (260, 17, 150)),
            "light_ring": ((-115, 17, -115), (115, 20, 115)), "frame_chin": ((-45, -15, -213), (45, -7, -204))}


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=0.0, scale=2000, emit=0.0):
    m = M.new("MP_Mon_" + name)
    m.use_nodes = True
    nt = m.node_tree
    i = nt.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Specular IOR Level"].default_value, i["Coat Weight"].default_value = spec, coat
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (*base, 1), emit
    if grain:
        tc, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 3
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain, 0.00003
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    m.diffuse_color = (*base, 1)
    m.metallic, m.roughness = metal, rough
    return m


MAT = {
    "OLED": mat("OLED", (0.004, 0.004, 0.006), 0.18, coat=0.4), "BLACK": mat("Black_Plastic", (0.008, 0.008, 0.009), 0.42, grain=0.2, scale=4000),
    "SHELL": mat("Back_Shell", (0.30, 0.31, 0.33), 0.42, metal=0.35, grain=0.25, scale=5000), "SILVER": mat("Frame_Silver", (0.56, 0.57, 0.59), 0.30, metal=0.95),
    "ALUMINIUM": mat("Aluminium", (0.60, 0.61, 0.62), 0.38, metal=1.0, grain=0.12, scale=3000), "STEEL": mat("Steel", (0.46, 0.47, 0.48), 0.34, metal=1.0),
    "NICKEL": mat("Nickel", (0.62, 0.61, 0.58), 0.26, metal=1.0), "COPPER": mat("Copper", (0.72, 0.33, 0.17), 0.30, metal=1.0),
    "GOLD": mat("Gold_Contact", (0.80, 0.56, 0.20), 0.24, metal=1.0), "SOLDER": mat("Solder", (0.62, 0.63, 0.64), 0.32, metal=1.0),
    "GRAPHITE": mat("Graphite", (0.028, 0.028, 0.030), 0.46, metal=0.55, grain=0.3, scale=1500), "PCB": mat("Board_Black", (0.006, 0.012, 0.011), 0.36, coat=0.35),
    "PCB_POWER": mat("Board_Power", (0.008, 0.034, 0.020), 0.40, coat=0.3), "PCB_WHITE": mat("Board_White", (0.70, 0.71, 0.70), 0.42, coat=0.2),
    "SUBSTRATE": mat("Chip_Carrier", (0.012, 0.045, 0.026), 0.40), "CHIP": mat("Chip_Black", (0.010, 0.010, 0.011), 0.50, grain=0.25, scale=8000),
    "SOCKET": mat("Socket_Black", (0.012, 0.012, 0.013), 0.46), "NYLON": mat("Nylon_White", (0.62, 0.60, 0.54), 0.48), "FERRITE": mat("Ferrite", (0.030, 0.030, 0.032), 0.62, grain=0.4, scale=3000),
    "CERAMIC": mat("Ceramic", (0.34, 0.24, 0.15), 0.42), "FLEX": mat("Flex_Film", (0.30, 0.12, 0.025), 0.30, coat=0.3), "PAD": mat("Thermal_Pad", (0.32, 0.36, 0.42), 0.80),
    "TAPE": mat("Yellow_Tape", (0.62, 0.40, 0.045), 0.40), "SLEEVE": mat("Capacitor_Sleeve", (0.010, 0.014, 0.030), 0.30, coat=0.3), "FILM": mat("Film_Part", (0.42, 0.16, 0.025), 0.42),
    "RUBBER": mat("Rubber", (0.010, 0.010, 0.010), 0.75), "CONE": mat("Speaker_Cone", (0.020, 0.020, 0.022), 0.62, grain=0.3, scale=3000),
    "LED": mat("LED", (0.85, 0.82, 0.62), 0.35), "DIFFUSER": mat("Ring_Diffuser", (0.66, 0.68, 0.72), 0.48),
    "RIBBON": mat("Ribbon_White", (0.60, 0.61, 0.62), 0.40), "WIRE_K": mat("Wire_Black", (0.010, 0.010, 0.011), 0.45), "WIRE_R": mat("Wire_Red", (0.42, 0.018, 0.014), 0.42),
    "WIRE_W": mat("Wire_White", (0.58, 0.58, 0.56), 0.42), "WIRE_B": mat("Wire_Blue", (0.02, 0.06, 0.30), 0.42), "TRACE": mat("Trace", (0.030, 0.050, 0.042), 0.32, metal=0.4),
    "TRACE_P": mat("Trace_Power", (0.022, 0.105, 0.055), 0.34, metal=0.3), "PRINT": mat("Board_Print", (0.62, 0.63, 0.62), 0.6)}
# thin glass: clear, mixed with a mirror by viewing angle (no refraction, so the picture stays sharp and it works in EEVEE)
g = M.new("MP_Mon_Glass")
g.use_nodes = True
nt = g.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"])
tr, gl, fr, mx = (nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader"))
gl.inputs["Roughness"].default_value, fr.inputs["IOR"].default_value = 0.06, 1.45
for x, y in ((fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])):
    nt.links.new(x, y)
if hasattr(g, "surface_render_method"):
    g.surface_render_method = "BLENDED"
g.diffuse_color = (0.5, 0.6, 0.7, 0.15)
MAT["GLASS"] = g

# ------------------------------------------------------------------ root, layers
COL = bpy.data.collections.new("DSP-002_Government_Monitor")
S.collection.children.link(COL)
ROOT = O.new("DSP-002__root", None)
COL.objects.link(ROOT)
ROOT.empty_display_size = 0.05
ROOT["apart"] = 0.0
ROOT.id_properties_ui("apart").update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description="0 = real position, 1 = layers pulled apart")
ROOT["mp_note"] = "Outside = approved desk monitor (AST_007). Inside = estimated layout, no teardown reference."
ROOT["mp_frame"] = "same frame as AST_007_Panel in the desk master"
LAYER = {}
for name, dist in P["apart"].items():
    c = bpy.data.collections.new(f"DSP-002_{name}")
    COL.children.link(c)
    e = O.new(f"DSP-002__{name}", None)
    c.objects.link(e)
    e.parent, e.empty_display_size = ROOT, 0.01
    if dist:
        d = e.driver_add("location", 1).driver
        v = d.variables.new()
        v.name, v.targets[0].id, v.targets[0].data_path = "apart", ROOT, '["apart"]'
        d.expression = f"apart * {dist / 1000}"
    LAYER[name] = (e, c)
PARTS = {}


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


def part(name, me, layer, mats, bevel=0.0):
    """me in mm. One named object per part, parented to its layer."""
    me.name = name
    me.materials.clear()
    for m in mats:
        me.materials.append(MAT[m])
    me.transform(MM)
    ob = O.new(f"DSP-002__{name}", me)
    LAYER[layer][1].objects.link(ob)
    ob.parent = LAYER[layer][0]
    if bevel:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap, b.harden_normals = bevel * 0.001, 2, "ANGLE", math.radians(40), True, True
        ob.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    PARTS[name] = ob
    return ob


# ------------------------------------------------------------------ Sculta parts
BEVEL = dict(glass_cover=0.12, heat_plate=0.2, mount_plate=0.2, main_heatsink=0.12, power_sinks=0.15, port_plate=0.1, soc_carrier=0.08, tcon_carrier=0.08,
             main_board=0.1, power_board=0.1, tcon_board=0.08, port_shells=0.12, main_sockets=0.12, main_power_socket=0.2, power_out_socket=0.2, main_small=0.05,
             source_small=0.05, power_small=0.05, tcon_small=0.05, soc_small=0.05, panel_drivers=0.05, frame_chin=0.1)
before = set(O)
bpy.ops.import_scene.gltf(filepath=str(HOME / f"02_Sculta/Exports/DSP-002_parts_{a.glb}.glb"))
new = [o for o in O if o not in before]
for o in new:
    if o.type == "MESH":
        me = o.data.copy()
        me.transform(MM.inverted() @ o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        n = o.name.split(".")[0]
        part(n, done(bm, 25), o.parent.name.split(".")[0], [o.data.materials[0].name.split(".")[0]], BEVEL.get(n, 0.0))
for o in new:
    O.remove(o, do_unlink=True)
for m in [m for m in M if not m.name.startswith("MP_Mon")]:
    M.remove(m)


# ------------------------------------------------------------------ flat cables: a strip through pairs of edge points; corners are real 45 degree folds
def ribbon(name, pairs, layer):
    bm = bmesh.new()
    rows = [(bm.verts.new(p), bm.verts.new(q)) for p, q in pairs]
    for (p0, q0), (p1, q1) in zip(rows, rows[1:]):
        bm.faces.new((p0, q0, q1, p1))
    ob = part(name, done(bm, 60, fix=False), layer, ["RIBBON"])
    s = ob.modifiers.new("Sheet", "SOLIDIFY")
    s.thickness, s.offset = P["ribbon_t"] * 0.001, 0.0
    return ob


ribbon("cable_main_to_panel_controller", [((x, y, -117), (x, y, -87)) for x, y in ((-117.7, -0.1), (-115.6, -0.1), (-114.2, 0.6), (-112.6, 1.8), (-109.8, 2.4), (-106.8, 2.0), (-104.4, 0.8), (-102.6, 0.3), (-100.6, 0.3))], "L09_tcon")
LOOP = ((-130.4, -0.1), (-127.4, -0.1), (-125.9, 0.2), (-125.2, 1.1), (-125.8, 2.0), (-127.4, 2.3), (-134.6, 2.3), (-136.0, 1.8), (-136.5, 0.8), (-136.6, -3.0))
ribbon("cable_panel_left", [((-180, y, z), (-150, y, z)) for z, y in LOOP + ((-136.8, -6.6), (-137.6, -7.7), (-139.5, -8.05), (-174.9, -8.05))], "L09_tcon")
ribbon("cable_panel_right", [((-229, y, z), (-199, y, z)) for z, y in LOOP + ((-137.3, -4.7),)]
       + [((-229, -5.3, -138.5), (-199, -5.3, -168.5)), ((-190, -5.6, -138.5), (-190, -5.6, -168.5)), ((140, -5.6, -138.5), (140, -5.6, -168.5)), ((150, -5.9, -138.5), (180, -5.9, -168.5)),
          ((150, -8.05, -171.8), (180, -8.05, -171.8)), ((150, -8.05, -174.9), (180, -8.05, -174.9))], "L09_tcon")


# ------------------------------------------------------------------ round cables
def wires(name, runs, layer, r):
    """runs: list of (material, points). All runs become one object with one material slot per colour."""
    bm, mats = bmesh.new(), []
    for m, pts in runs:
        cu = bpy.data.curves.new("tmp", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", r, 3, 10, True
        sp = cu.splines.new("NURBS")
        sp.points.add(len(pts) - 1)
        for p_, q in zip(sp.points, pts):
            p_.co = (*q, 1)
        sp.use_endpoint_u, sp.order_u = True, 3
        t = O.new("tmp", cu)
        me = bpy.data.meshes.new_from_object(t)
        O.remove(t)
        bpy.data.curves.remove(cu)
        if m not in mats:
            mats.append(m)
        k = len(bm.faces)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[k:]:
            f.material_index = mats.index(m)
    return part(name, done(bm, 60), layer, mats)


wr = P["wire_r"]
wires("cable_power", [("WIRE_R" if i < 3 else "WIRE_K" if i < 6 else "WIRE_W", [(92.0, 3, za), (96, 3, za), (100, 5.2, za + (zb - za) * 0.2), (108, 5.2, za + (zb - za) * 0.8), (112, 3, zb), (115.4, 3, zb)])
                      for i in range(8) for za, zb in ((-92.75 + 2.5 * i, -68.75 + 2.5 * i),)], "L07_main", 0.9)
wires("cable_speaker_left", [(m, [(-68 + d, 1.7, -21), (-68 + d, 1.7, -14), (-70 + d, 0.5, 6), (-92 + d, -1 + d / 2, 42), (-150 + d, -2 + d / 2, 58 + d), (-184 + d, -2, 74), (-185 + d, 2, 94.5)]) for m, d in (("WIRE_R", -0.8), ("WIRE_K", 0.8))], "L11_sound", wr)
wires("cable_speaker_right", [(m, [(66 + d, 1.7, -21), (66 + d, 1.7, -14), (70 + d, 0.5, 6), (94 + d, -1 - d / 2, 42), (150 + d, -2 - d / 2, 58 - d), (184 + d, -2, 74), (185 + d, 2, 94.5)]) for m, d in (("WIRE_R", -0.8), ("WIRE_K", 0.8))], "L11_sound", wr)
wires("cable_wireless", [(m, [(-188 + 1.3 * i, -1.1, 9.4), (-188 + 1.3 * i, -0.4, 4), (-184 + 1.3 * i, -1.5, -14 + 1.3 * i), (-150, -2.5, -26 + 1.3 * i), (-112, -2, -14 + 1.3 * i), (-88.6 + 1.3 * i, 0.5, -6), (-88.6 + 1.3 * i, 1.7, -15), (-88.6 + 1.3 * i, 1.7, -21)])
                         for i, m in enumerate(("WIRE_R", "WIRE_W", "WIRE_B", "WIRE_K", "WIRE_K"))], "L11_sound", 0.5)
wires("cable_joystick", [(m, [(1.3 * d, -8.1, -175.5), (1.3 * d, -8.1, -170), (-10, -8.3 + 0.0 * d, -154 - 1.3 * d), (-60, -8.4, -150 - 1.3 * d), (-109 - 1.3 * d, -8.4, -149), (-110 - 1.3 * d, -7.6, -130), (-110 - 1.3 * d, -1, -126 + 1.3 * d),
                              (-110 - 1.3 * d, 2.8, -126 + 1.3 * d), (-100, 2.9, -125.8 + 1.3 * d), (-95, 1.7, -127 + 1.3 * d), (-88.4, 1.7, -127 + 1.3 * d)]) for m, d in (("WIRE_R", -1), ("WIRE_W", 0), ("WIRE_K", 1))], "L07_main", 0.5)
wires("cable_light_board", [(m, [(-70 + d, 1.7, -94), (-70 + d, 1.7, -88), (-71 + d, 4, -83), (-75 + d, 9, -80), (-76 + d, 12.55, -78)]) for m, d in (("WIRE_R", -1.3), ("WIRE_W", 0), ("WIRE_K", 1.3))], "L07_main", 0.5)
wires("cable_antennas", [("WIRE_K", [(-168, -0.7, 14), (-168, 0.8, 14), (-172, 1.8, 6), (-200, 3, 2), (-224, 8, -2), (-233, 13.8, -6), (-235, 14.0, -12)]),
                         ("WIRE_K", [(-168, -0.7, 20), (-168, 1.6, 20), (-176, 3.0, 20), (-205, 4, 22), (-226, 9, 24), (-233, 13.8, 26), (-235, 14.0, 32)])], "L11_sound", P["coax_r"])
wires("heatsink_clips", [("STEEL", [(-44, -0.9, z), (-43.4, 3.0, z), (-43.0, 4.6, z), (-40, 4.7, z), (40, 4.7, z), (43.0, 4.6, z), (43.4, 3.0, z), (44, -0.9, z)]) for z in (-73, -51)], "L07_main", 0.6)


# ------------------------------------------------------------------ circuit traces, vias and board print: thin raised copper under the lacquer
def traces(name, top, bundles, vias, layer, m):
    bm = bmesh.new()
    h = P["trace_h"]

    def seg(p, q, w):
        d = Vector((q[0] - p[0], 0, q[1] - p[1]))
        if d.length < 1e-6:
            return
        d.normalize()
        s_ = Vector((-d.z, 0, d.x)) * w / 2
        e_ = d * w * 0.2
        A, B = Vector((p[0], 0, p[1])) - e_, Vector((q[0], 0, q[1])) + e_
        vs = [bm.verts.new((c.x, y, c.z)) for y in (top - h, top + h) for c in (A - s_, B - s_, B + s_, A + s_)]
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])
    for p, q, n, pitch, w, along in bundles:                       # n parallel lines, straight then 45 degrees then straight
        for i in range(n):
            o_ = (i - (n - 1) / 2) * pitch
            x0, z0, x1, z1 = p[0], p[1], q[0], q[1]
            if along == "x":
                z0, z1 = z0 + o_, z1 + o_
                dz, sx = z1 - z0, 1 if x1 > x0 else -1
                run = min(abs(dz), 0.75 * abs(x1 - x0))               # steeper than 45 degrees when the space is short
                xa = (x0 + x1 - sx * run) / 2 + o_ * (0.4 if dz * sx < 0 else -0.4)
                pts = [(x0, z0), (xa, z0), (xa + sx * run, z1), (x1, z1)]
            else:
                x0, x1 = x0 + o_, x1 + o_
                dx, sz = x1 - x0, 1 if z1 > z0 else -1
                run = min(abs(dx), 0.75 * abs(z1 - z0))
                za = (z0 + z1 - sz * run) / 2 + o_ * (0.4 if dx * sz < 0 else -0.4)
                pts = [(x0, z0), (x0, za), (x1, za + sz * run), (x1, z1)]
            for u, v_ in zip(pts, pts[1:]):
                seg(u, v_, w)
    for x, z in vias:
        ring = [(x + 0.32 * math.cos(k * math.pi / 5), z + 0.32 * math.sin(k * math.pi / 5)) for k in range(10)]
        bm.faces.new([bm.verts.new((u, top + h, v_)) for u, v_ in ring])
    return part(name, done(bm, 20), layer, [m])


rng = random.Random(7)


def via_field(x0, z0, x1, z1, n):
    return [(round(rng.uniform(x0, x1) / 1.27) * 1.27, round(rng.uniform(z0, z1) / 1.27) * 1.27) for _ in range(n)]


traces("traces_main", -1.0, [((-14, -62), (-22, -62), 18, 0.8, 0.22, "x"), ((14, -62), (22, -62), 18, 0.8, 0.22, "x"), ((-6, -77), (-40, -126), 10, 0.7, 0.24, "z"), ((0, -77), (-10, -126), 8, 0.7, 0.24, "z"),
                             ((5, -77), (20, -126), 8, 0.7, 0.24, "z"), ((10, -77), (55, -126), 8, 0.8, 0.26, "z"), ((-31, -84), (-97, -102), 20, 0.75, 0.22, "x"), ((-44, -60), (-62, -60), 5, 2.0, 1.3, "x"),
                             ((44, -84), (88, -84), 7, 2.4, 1.5, "x"), ((31, -59), (65, -65), 6, 0.9, 0.24, "x"), ((-10, -47), (-10, -20), 12, 0.8, 0.22, "z"), ((40, -100), (75, -124), 5, 0.9, 0.24, "x")],
       via_field(-58, -120, 60, -88, 90) + via_field(-12, -44, 44, -20, 60) + via_field(60, -98, 84, -76, 25), "L07_main", "TRACE")
traces("traces_panel_controller", -1.4, [((-184, -107), (-214, -127), 16, 0.8, 0.22, "z"), ((-178, -107), (-165, -127), 16, 0.8, 0.22, "z"), ((-171, -98), (-121, -102), 20, 0.8, 0.22, "x"), ((-193, -92), (-201, -90), 10, 0.8, 0.22, "x")],
       via_field(-236, -118, -122, -70, 90), "L09_tcon", "TRACE")
traces("traces_power", -1.0, [((119, -60), (150, -46), 5, 3.4, 2.2, "x"), ((186, -40), (200, -34), 4, 4.0, 2.6, "x"), ((150, -64), (156, -64), 5, 3.4, 2.2, "x"), ((206, -52), (206, -84), 3, 3.4, 2.2, "z")],
       via_field(122, -20, 166, -4, 40) + via_field(206, -16, 236, 0, 40), "L10_power", "TRACE_P")
FONT = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")


def board_text(name, rows, y, layer, m="PRINT"):
    bm = bmesh.new()
    for body, size, x, z in rows:                                  # readable from the back (+Y): right-hand text runs towards -X
        cu = bpy.data.curves.new("tmp", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.font, cu.resolution_u = body, size, "CENTER", "CENTER", 0.015, FONT, 3
        t = O.new("tmp", cu)
        me = bpy.data.meshes.new_from_object(t)
        O.remove(t)
        bpy.data.curves.remove(cu)
        me.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return part(name, done(bm, 20, fix=False), layer, [m])


board_text("print_main", [("MindPROS", 5, 25, -26), ("DSP-002 MAIN  REV A", 2, 25, -31), ("HDMI 1", 1.8, -40, -123.8), ("HDMI 2", 1.8, -10, -123.8), ("DP", 1.8, 20, -123.8), ("USB", 1.8, 48, -123.8), ("SPK L", 1.4, -68, -26), ("SPK R", 1.4, 66, -26), ("PANEL PWR", 1.4, 79, -100)], -0.95, "L07_main")
board_text("print_panel_controller", [("MindPROS", 4, -138, -76), ("DSP-002 PANEL", 1.8, -140, -80.5)], -1.35, "L09_tcon")
board_text("print_power", [("MindPROS", 5, 142, -8), ("DSP-002 POWER", 2.2, 142, -13.5)], -0.95, "L10_power")
board_text("print_chips", [("MindPROS", 2.2, -182, -94), ("PANEL 1", 1.6, -182, -98)], 0.42, "L09_tcon")

# ------------------------------------------------------------------ anchors, preview light and camera (nothing is rendered here)
for nme, at, note in (("SCREEN_CENTER", (0, -14.9, 0), "same place as ANCHOR_P05-C01_Screen's surface"), ("PROCESSOR", (0, 1.0, -62), "main chip"), ("PANEL_CONTROLLER", (-182, 0.4, -96), "panel controller chip"),
                      ("PORTS", (-5, 4, -143.5), "port row, middle"), ("VESA", (0, 12, 0), "mount pocket")):
    e = O.new(f"DSP-002_ANCHOR_{nme}", None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location, e["mp_note"] = "PLAIN_AXES", 0.008, ROOT, Vector(at) * 0.001, note
COL.asset_mark()
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
for nme, at, size, w, c in (("KEY", (-700, 900, 800), 0.7, 22, (1, 0.97, 0.93)), ("RIM", (800, 500, -300), 0.4, 12, (0.55, 0.70, 1)), ("FRONT", (300, -1100, 600), 0.8, 18, (0.95, 0.97, 1))):
    li = bpy.data.lights.new(f"LGT_{nme}", "AREA")
    li.size, li.energy, li.color = size, w, c
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("CAM_inside")
cd.lens, cd.clip_start, cd.clip_end = 50, 0.005, 20
ob = O.new("CAM_inside", cd)
PV.objects.link(ob)
ob.location = (-1.05, 1.35, 0.55)
ob.rotation_euler = (-ob.location).to_track_quat("-Z", "Y").to_euler()
S.camera = ob
S.world = bpy.data.worlds.new("W")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.026, 1)
S.view_settings.view_transform = "AgX"
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == "VIEW_3D":
                sp.shading.type, sp.clip_start = "MATERIAL", 0.001

# ------------------------------------------------------------------ checks
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
GEO = {}
for n, o in PARTS.items():
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    vs = [(e.matrix_world @ v.co) * 1000 for v in me.vertices]
    GEO[n] = (vs, BVHTree.FromPolygons(vs, [p.vertices for p in me.polygons]), [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)], len(me.loop_triangles) or sum(len(p.vertices) - 2 for p in me.polygons))
    e.to_mesh_clear()


def depth(n1, n2):
    """How deep points of n1 sit inside n2 (mm), counted along three directions so open or joined parts do not fool it."""
    vs, _, _, _, _ = GEO[n1]
    _, t, lo, hi, _ = GEO[n2]
    best = 0.0
    for v in vs[::max(1, len(vs) // 3000)]:
        if all(lo[i] < v[i] < hi[i] for i in range(3)):
            near = t.find_nearest(v)
            if near[3] is None or near[3] <= best:
                continue
            votes = 0
            for d in (Vector((0.013, 1, 0.017)), Vector((1, 0.019, 0.011)), Vector((0.023, 0.007, 1))):
                k, p = 0, v.copy()
                while k < 60:
                    hit = t.ray_cast(p, d)
                    if hit[0] is None:
                        break
                    k, p = k + 1, hit[0] + d * 1e-4
                votes += k % 2
            if votes >= 2:
                best = near[3]
    return best


names, touching, pairs = list(GEO), [], 0
for i, n1 in enumerate(names):
    for n2 in names[i + 1:]:
        A, B = GEO[n1], GEO[n2]
        if any(A[2][k] > B[3][k] or B[2][k] > A[3][k] for k in range(3)):
            continue
        pairs += 1
        hits = len(A[1].overlap(B[1]))
        if hits:
            touching.append((n1, n2, hits, round(max(depth(n1, n2), depth(n2, n1)), 3)))
fit = {}
for n, (lo, hi) in APPROVED.items():
    fit[n] = max(abs(x - y) for x, y in zip(list(GEO[n][2]) + list(GEO[n][3]), list(lo) + list(hi)))
lo, hi = [min(x[2][i] for x in GEO.values()) for i in range(3)], [max(x[3][i] for x in GEO.values()) for i in range(3)]
rep = {"asset": "DSP-002", "version": a.out, "parts": len(PARTS), "layers": len(LAYER), "triangles": sum(x[4] for x in GEO.values()), "min": [round(v, 2) for v in lo], "max": [round(v, 2) for v in hi],
       "difference_from_approved_mm": {k: round(v, 3) for k, v in fit.items()}, "pairs_checked": pairs, "touching": sorted(touching, key=lambda t: -t[3]), "materials": len(M), "parameters": P,
       "note": "inside layout estimated; nothing rendered"}

# ------------------------------------------------------------------ save: closed, then the pulled-apart copy
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
ROOT["apart"] = 1.0
ROOT.rotation_euler = (0, math.radians(90), 0)
ROOT.update_tag()
bpy.context.view_layer.update()
rep["apart_moves_shell_mm"] = round(PARTS["shell_back"].matrix_world.translation.y * 1000, 1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_APART), compress=True)
rep["seconds"] = round(time.time() - T0, 1)
(HOME / f"12_Logs/build_monitor_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("parameters", "touching")}))
for t in rep["touching"]:
    print("TOUCH", *t)
