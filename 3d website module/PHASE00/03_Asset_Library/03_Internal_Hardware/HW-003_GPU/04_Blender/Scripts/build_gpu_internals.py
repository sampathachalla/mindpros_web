"""HW-003 graphics card internals vNNN, for LCG02 P06-C05 (prompt 09: three cutaway regions, then the braided power plug).

What is inside the approved PC's closed card shell, in the PC tower frame (local frame of AST_002_PC_Tower, metres):
circuit board against the backplate, GPU package with stiffener and die, memory, power stage (chokes, MOSFETs, capacitors),
orderly data traces with an optional glow, thermal pads, base plate, nickel cold plate, heatpipes, fin stack, and a 16-pin
socket on a small riser board that lands in the approved PC's power port.
Three cutter boxes (HW-003I__cut_R1..R3, one per fan region) slide in along +x and cut the shell, fans and cooler, never the board
parts: R1 power stage (y 168, nearest the bracket), R2 GPU and memory (y 70), R3 data traces (y -28).

Deviation from the approved PC: its gold contacts and power port sit at mid-thickness (x -54); a real board sits against the
backplate. The board is placed there; the riser board carries the socket to the approved port; the contacts (below the shell, in the
riser slot) are left as they are.

Preview only: copies of the master's card shell, fans, bracket and prints (meshes linked); the master's fins, heatpipes and power port
are left out, since these internals replace them. The master is read, never written.
  blender -b --factory-startup --python build_gpu_internals.py -- --out v001 [--glb-out]
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--glb-out", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
HOME = Path(__file__).resolve().parents[2]
PROJECT = HOME.parents[2]
MASTER = PROJECT / "06_Master_Workstation/02_Assembly/MW_P00_Master_v039.blend"
OUT = HOME / "04_Blender" / f"HW-003_internals_{a.out}.blend"
if OUT.exists():
    sys.exit(f"ERROR refusing to overwrite {OUT}")

bpy.ops.wm.read_factory_settings(use_empty=True)
S, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials
S.unit_settings.system, S.unit_settings.length_unit, S.render.fps = "METRIC", "MILLIMETERS", 30
MM = Matrix.Scale(0.001, 4)
rnd = random.Random(3)

# ------------------------------------------------------------------ layout (tower frame, mm). Components face -x (toward the fans and the glass).
P = dict(pcb_x=-31.5, pcb_t=1.6, pcb_y=(-79.5, 214.5), pcb_z=(75.8, 177.0),
         die_c=(69.5, 126.4), fans_y=(167.5, 69.5, -28.5), fin_x=(-64.0, -37.4), fin_z=(77.5, 173.6), fin_pitch=1.8, fin_t=0.35,
         base_x=(-36.9, -34.9), port=dict(x=(-64.0, -50.0), y=(7.0, 33.0), z=(178.4, 187.4)), riser_z=(175.0, 176.6),
         cut_depth_x=-31.62, cut_slide=110.0, glow=(0.02, 0.42, 1.0))
X0 = P["pcb_x"]                       # component face of the board
YC, ZC = P["die_c"]


def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, film=0.0, emit_attr=None, bump=0.0, scale=900):
    m = M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    i = nt.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value = rough, metal
    i["Specular IOR Level"].default_value, i["Coat Weight"].default_value = spec, coat
    if film:
        i["Thin Film Thickness"].default_value = film
    if emit_attr:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "OBJECT", emit_attr
        i["Emission Color"].default_value = (*P["glow"], 1)
        nt.links.new(at.outputs["Fac"], i["Emission Strength"])
    if bump:
        tc, nz, bp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 4
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.00002
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


MAT = dict(
    pcb=mat("MP_GPU_Board", (0.012, 0.014, 0.013), 0.42, spec=0.5, coat=0.25, bump=0.05),
    trace=mat("MP_GPU_Trace", (0.030, 0.034, 0.032), 0.28, spec=0.6, coat=0.4, emit_attr="mp_glow"),
    copper=mat("MP_GPU_Copper", (0.80, 0.42, 0.24), 0.3, metal=1.0),
    gold=mat("MP_GPU_Gold", (0.83, 0.60, 0.25), 0.25, metal=1.0),
    substrate=mat("MP_GPU_Substrate", (0.018, 0.030, 0.026), 0.4, coat=0.3),
    die=mat("MP_GPU_Die", (0.010, 0.012, 0.020), 0.18, metal=0.35, film=300, emit_attr="mp_glow"),
    stiffener=mat("MP_GPU_Stiffener", (0.62, 0.62, 0.64), 0.28, metal=1.0, bump=0.08, scale=4000),
    ic=mat("MP_GPU_IC", (0.010, 0.010, 0.011), 0.55, spec=0.4),
    choke=mat("MP_GPU_Choke", (0.045, 0.045, 0.048), 0.62, metal=0.2),
    cap=mat("MP_GPU_Cap", (0.55, 0.56, 0.58), 0.3, metal=1.0),
    sleeve=mat("MP_GPU_Cap_Sleeve", (0.02, 0.02, 0.022), 0.4),
    pad=mat("MP_GPU_Thermal_Pad", (0.42, 0.47, 0.52), 0.82),
    nickel=mat("MP_GPU_Nickel", (0.70, 0.68, 0.64), 0.22, metal=1.0, bump=0.05, scale=3000),
    base=mat("MP_GPU_Baseplate", (0.035, 0.036, 0.040), 0.5, metal=0.5),
    fin=mat("MP_GPU_Fin", (0.62, 0.61, 0.58), 0.32, metal=1.0),
    plastic=mat("MP_GPU_Socket", (0.014, 0.014, 0.015), 0.5, spec=0.4),
    print=mat("MP_GPU_Silk", (0.78, 0.80, 0.82), 0.6),
)


def done(bm, deg=35):
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    if len(me.polygons):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def boxes(bm, specs):
    """specs: (x0, x1, y0, y1, z0, z1) in mm."""
    for x0, x1, y0, y1, z0, z1 in specs:
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * abs(x1 - x0), (y0 + y1) / 2 + v.co.y * abs(y1 - y0), (z0 + z1) / 2 + v.co.z * abs(z1 - z0)))


def cyls(bm, specs, seg=24):
    """specs: (x0, x1, y, z, r): cylinders along x."""
    for x0, x1, y, z, r in specs:
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=abs(x1 - x0))
        bmesh.ops.rotate(bm, verts=c["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
        bmesh.ops.translate(bm, verts=c["verts"], vec=((x0 + x1) / 2, y, z))


COL = bpy.data.collections.new("HW-003_GPU_Internals")
S.collection.children.link(COL)
ROOT = O.new("HW-003I__root", None)
COL.objects.link(ROOT)
ROOT.empty_display_size = 0.05
ROOT["mp_frame"] = "approved PC tower frame: local frame of AST_002_PC_Tower in MW_P00_Master_v039 (metres)"
ROOT["mp_replaces"] = "AST_002_gpu_fins, AST_002_gpu_pipes, AST_002_gpu_power_port (approved PC)"
PARTS = {}


def part(name, me, material, bevel=0.0, cover=False):
    me.name = name
    me.transform(MM)
    me.materials.append(material)
    ob = O.new(f"HW-003I__{name}", me)
    COL.objects.link(ob)
    ob.parent = ROOT
    if bevel:
        b = ob.modifiers.new("Edge", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit, b.use_clamp_overlap = bevel * 0.001, 2, "ANGLE", math.radians(40), True
    ob["mp_cover"] = cover            # covers are cut by the region cutters
    PARTS[name] = ob
    return ob


# ------------------------------------------------------------------ board
bm = bmesh.new()
(y0, y1), (z0, z1) = P["pcb_y"], P["pcb_z"]
boxes(bm, [(X0, X0 + P["pcb_t"], y0, y1, 88.0, z1), (X0, X0 + P["pcb_t"], -68.0, y1, z0, 88.0)])     # corner cut: the shell has a rounded inner corner there
part("board", done(bm, 50), MAT["pcb"], 0.3)
holes = [(YC + dy, ZC + dz) for dy in (-34, 34) for dz in (-34, 34)] + [(200, 84), (200, 168), (-70, 84), (-70, 168), (130, 84), (130, 168), (10, 84), (10, 168)]
bm = bmesh.new()
for y, z in holes:
    r = bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=2.9)
    bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    bmesh.ops.translate(bm, verts=r["verts"], vec=(X0 - 0.02, y, z))
part("board_rings", done(bm), MAT["copper"])

# ------------------------------------------------------------------ GPU package (R2)
bm = bmesh.new()
boxes(bm, [(X0 - 1.0, X0, YC - 21, YC + 21, ZC - 21, ZC + 21)])
part("gpu_substrate", done(bm, 50), MAT["substrate"], 0.2)
bm = bmesh.new()
boxes(bm, [(X0 - 1.6, X0, YC - 28, YC + 28, ZC + 22, ZC + 28), (X0 - 1.6, X0, YC - 28, YC + 28, ZC - 28, ZC - 22),
           (X0 - 1.6, X0, YC - 28, YC - 22, ZC - 22, ZC + 22), (X0 - 1.6, X0, YC + 22, YC + 28, ZC - 22, ZC + 22)])
part("gpu_stiffener", done(bm, 50), MAT["stiffener"], 0.4)
bm = bmesh.new()
boxes(bm, [(X0 - 1.8, X0 - 1.0, YC - 13, YC + 13, ZC - 10.5, ZC + 10.5)])
die = part("gpu_die", done(bm, 50), MAT["die"], 0.15)
die["mp_glow"] = 0.0
bm = bmesh.new()             # small capacitors on the substrate around the die
for k in range(36):
    side, t = k % 4, (k // 4) / 8.0
    y, z = [(YC - 17 + 34 * t, ZC + 15.5), (YC - 17 + 34 * t, ZC - 15.5), (YC - 17.5, ZC - 12 + 24 * t), (YC + 17.5, ZC - 12 + 24 * t)][side]
    w, h = (1.0, 0.5) if side < 2 else (0.5, 1.0)
    boxes(bm, [(X0 - 1.5, X0 - 1.0, y - w / 2, y + w / 2, z - h / 2, z + h / 2)])
part("gpu_caps", done(bm), MAT["cap"])
mem = [(YC + dy, ZC + 40) for dy in (-20, 0, 20)] + [(YC + dy, ZC - 40) for dy in (-20, 0, 20)] + [(YC - 42, ZC), (YC + 42, ZC)]
bm = bmesh.new()
boxes(bm, [(X0 - 1.2, X0, y - 7, y + 7, z - 6, z + 6) if abs(z - ZC) > 1 else (X0 - 1.2, X0, y - 6, y + 6, z - 7, z + 7) for y, z in mem])
part("memory", done(bm, 50), MAT["ic"], 0.15)

# ------------------------------------------------------------------ power stage (R1: y 122..212)
chokes = [(y, 87 + 13 * i) for y in (150.0, 163.0) for i in range(7)]
mos = [(y, 87 + 13 * i) for y in (139.0, 174.0) for i in range(7)]
bm = bmesh.new()
boxes(bm, [(X0 - 3.0, X0, y - 3.3, y + 3.3, z - 3.3, z + 3.3) for y, z in chokes])
part("chokes", done(bm, 50), MAT["choke"], 0.35)
bm = bmesh.new()
boxes(bm, [(X0 - 0.9, X0, y - 2.5, y + 2.5, z - 3.0, z + 3.0) for y, z in mos])
part("mosfets", done(bm, 50), MAT["ic"], 0.1)
caps = [(y, 84 + 11 * i) for y in (186.0, 194.0) for i in range(9)] + [(127.0, 92 + 14 * i) for i in range(6)]
bm = bmesh.new()
cyls(bm, [(X0 - 3.0, X0, y, z, 2.9) for y, z in caps], seg=32)                # low polymer caps, under the base plate
part("caps_body", done(bm, 40), MAT["sleeve"], 0.3)
bm = bmesh.new()
cyls(bm, [(X0 - 3.12, X0 - 2.9, y, z, 2.6) for y, z in caps], seg=32)
part("caps_top", done(bm, 40), MAT["cap"])

# ------------------------------------------------------------------ small parts everywhere (0402 / 0603), clear of the big parts
big = [(YC, ZC, 30, 30)] + [(y, z, 8, 8) for y, z in mem] + [(y, z, 4.2, 4.2) for y, z in chokes + mos] + [(y, z, 3.6, 3.6) for y, z in caps] + [(y, z, 4, 4) for y, z in holes]
bm, smd = bmesh.new(), []
while len(smd) < 520:
    y, z = rnd.uniform(y0 + 4, y1 - 6), rnd.uniform(z0 + 4, z1 - 4)
    if any(abs(y - by) < bw and abs(z - bz) < bh for by, bz, bw, bh in big):
        continue
    if (5 < y < 36 and z > 168) or (y < -66 and z < 90):     # riser board foot, board corner cut
        continue
    w, h = rnd.choice(((1.0, 0.5), (0.5, 1.0), (1.6, 0.8), (0.8, 1.6)))
    smd.append((X0 - 0.45, X0, y - w / 2, y + w / 2, z - h / 2, z + h / 2))
boxes(bm, smd)
part("smd", done(bm, 50), MAT["ic"])
bm = bmesh.new()                    # their solder ends
boxes(bm, [(b[0] - 0.02, b[1], b[2], b[2] + (b[3] - b[2]) * 0.22, b[4], b[5]) if (b[3] - b[2]) > (b[5] - b[4]) else (b[0] - 0.02, b[1], b[2], b[3], b[4], b[4] + (b[5] - b[4]) * 0.22) for b in smd])
part("smd_ends", done(bm, 50), MAT["cap"])

# ------------------------------------------------------------------ data traces (R3 and around the GPU): bundles of parallel lanes with 45° turns
def lane(bm, pts, w=0.22, t=0.035):
    for (ya, za), (yb, zb) in zip(pts[:-1], pts[1:]):
        d = Vector((0, yb - ya, zb - za))
        n = Vector((0, -d.z, d.y)).normalized() * (w / 2)
        q = [Vector((X0 - t, ya, za)) + n, Vector((X0 - t, ya, za)) - n, Vector((X0 - t, yb, zb)) - n, Vector((X0 - t, yb, zb)) + n]
        vs = [bm.verts.new(v) for v in q]
        bm.faces.new(vs)


bm = bmesh.new()
for b in range(3):                                   # three buses from the GPU edge toward the front of the card (R3)
    zb = ZC - 18 + 18 * b
    for k in range(14):
        off = (k - 6.5) * 0.65
        z_ = zb + off
        lane(bm, [(YC - 31, z_), (YC - 46, z_), (YC - 58 - 0.5 * k, z_ - 12 + b * 12), (-60 + b * 6, z_ - 12 + b * 12), (-68 + b * 6, z_ - 20 + b * 12)])
for k in range(18):                                  # GPU to memory, top and bottom
    off = (k - 8.5) * 0.7
    lane(bm, [(YC + off, ZC + 28.5), (YC + off, ZC + 33.5)])
    lane(bm, [(YC + off, ZC - 28.5), (YC + off, ZC - 33.5)])
for k in range(10):                                  # power feed from the riser board foot to the power stage
    off = (k - 4.5) * 0.9
    lane(bm, [(20 + off, 170), (20 + off, 160), (60, 150 + off * 0.5), (128, 150 + off * 0.5)], w=0.6)
tr = part("traces", done(bm, 80), MAT["trace"])
tr["mp_glow"] = 0.0
tr["mp_note"] = "raise mp_glow (0..3) for the data-path pulse; the die has its own mp_glow"

# ------------------------------------------------------------------ silkscreen print
FONT = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")
bm = bmesh.new()
for body, size, y, z in (("MindPROS", 4.0, -40.0, 86.0), ("MP-G3  REV 001", 1.6, -40.0, 81.5), ("HW-003", 1.6, 112.0, 80.0)):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.font = body, size, "CENTER", "CENTER", FONT
    ob = O.new("t", cu)
    me = bpy.data.meshes.new_from_object(ob)
    O.remove(ob)
    bpy.data.curves.remove(cu)
    me.transform(Matrix.Translation((X0 - 0.01, y, z)) @ Matrix.Rotation(math.radians(-90), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z"))
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
part("silkscreen", done(bm), MAT["print"])

# ------------------------------------------------------------------ cooler: pads, base plate, cold plate, heatpipes, fin stack (covers)
bx0, bx1 = P["base_x"]
bm = bmesh.new()
boxes(bm, [(bx1, X0 - 1.2, y - 6.5, y + 6.5, z - 5.5, z + 5.5) for y, z in mem if abs(z - ZC) > 1] +
      [(bx1, X0 - 1.2, y - 5.5, y + 5.5, z - 6.5, z + 6.5) for y, z in mem if abs(z - ZC) < 1] +
      [(bx1, X0 - 3.0, 146.5, 166.5, 81, 179 - 4.5)] + [(bx1, X0 - 0.9, y - 2.4, y + 2.4, 82, 175) for y in (139.0, 174.0)])
part("thermal_pads", done(bm, 50), MAT["pad"], 0.15, cover=True)      # pads stay on the cooler side: the cutaway lifts them with it
bm = bmesh.new()
boxes(bm, [(bx0, bx1, -66, YC - 31, 79, 174), (bx0, bx1, YC + 31, 205, 79, 174), (bx0, bx1, YC - 31, YC + 31, 79, ZC - 31), (bx0, bx1, YC - 31, YC + 31, ZC + 31, 174)])
part("baseplate", done(bm, 50), MAT["base"], 0.4, cover=True)
bm = bmesh.new()
boxes(bm, [(P["fin_x"][1], X0 - 1.85, YC - 30.5, YC + 30.5, ZC - 30.5, ZC + 30.5)])
part("coldplate", done(bm, 50), MAT["nickel"], 0.6, cover=True)
pipes = []
for k, zk in enumerate((92.0, 106.0, 120.0, 134.0, 148.0, 162.0)):
    xr = -41.5 if k % 2 == 0 else -49.5
    yend = -70.0 if k < 3 else 204.0
    ys = YC - 18 + 7.2 * k
    pts = [(-36.8, ys, ZC + (zk - ZC) * 0.35), (-40.4, ys + (yend - ys) * 0.12, zk), (xr, ys + (yend - ys) * 0.3, zk), (xr, yend, zk)]
    pipes.append(pts)
cu = bpy.data.curves.new("pipes", "CURVE")
cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", 0.003, 4, 12, True
for pts in pipes:
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*(Vector(q) * 0.001), 1)
    sp.use_endpoint_u, sp.order_u = True, 3
tmp = O.new("tmp", cu)
COL.objects.link(tmp)
bpy.context.view_layer.update()
pme = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
O.remove(tmp)
bpy.data.curves.remove(cu)
pme.transform(MM.inverted())
for p_ in pme.polygons:
    p_.use_smooth = True
part("heatpipes", pme, MAT["nickel"], cover=True)
fx0, fx1 = P["fin_x"]
fz0, fz1 = P["fin_z"]
bm = bmesh.new()
y, n_fin = -67.0, 0
while y < 211.0:
    if not (YC - 31 < y < YC + 31):                  # the cold plate sits under the middle fan; fins there start above it
        boxes(bm, [(fx0, fx1, y, y + P["fin_t"], fz0, fz1)])
    else:
        boxes(bm, [(fx0, -46.0, y, y + P["fin_t"], fz0, fz1)])
    y += P["fin_pitch"]
    n_fin += 1
boxes(bm, [(fx0 - 0.6, fx0, -67.0, 211.0, fz0, fz0 + 1.2), (fx0 - 0.6, fx0, -67.0, 211.0, fz1 - 1.2, fz1)])     # folded fin edges
part("fins", done(bm, 50), MAT["fin"], cover=True)

# ------------------------------------------------------------------ 16-pin socket on a riser board, landing in the approved power port
pt = P["port"]
bm = bmesh.new()
boxes(bm, [(pt["x"][0] - 1.0, X0, pt["y"][0] - 1.0, pt["y"][1] + 1.0, *P["riser_z"])])
part("power_riser", done(bm, 50), MAT["pcb"], 0.2)
bm = bmesh.new()
boxes(bm, [(pt["x"][0] + 2.0, pt["x"][1] - 2.0, pt["y"][0] + 2.5, pt["y"][1] - 2.5, P["riser_z"][1], pt["z"][1])])
part("power_socket", done(bm, 50), MAT["plastic"], 0.4)
bm = bmesh.new()
xc, yc0 = (pt["x"][0] + pt["x"][1]) / 2, (pt["y"][0] + pt["y"][1]) / 2
pins = [(xc + dx, yc0 + (i - 2.5) * 3.0) for dx in (-1.6, 1.6) for i in range(6)]
for x_, y_ in pins:                                 # pin openings: dark recess with a gold contact at the bottom
    boxes(bm, [(x_ - 1.2, x_ + 1.2, y_ - 1.2, y_ + 1.2, pt["z"][1] - 0.5, pt["z"][1] + 0.02)])
part("power_socket_holes", done(bm, 50), MAT["ic"])
bm = bmesh.new()
for x_, y_ in pins:
    boxes(bm, [(x_ - 0.7, x_ + 0.7, y_ - 0.7, y_ + 0.7, pt["z"][1] - 0.6, pt["z"][1] - 0.48)])
part("power_socket_pins", done(bm, 50), MAT["gold"])

# ------------------------------------------------------------------ region cutters (cut only the covers)
CUT = bpy.data.collections.new("HW-003I_Cutters")
COL.children.link(CUT)
for k, (yc, label) in enumerate(zip(P["fans_y"], ("power stage", "GPU and memory", "data traces"))):
    bm = bmesh.new()
    x1 = P["cut_depth_x"]
    boxes(bm, [(x1 - 80.0, x1, yc - 44, yc + 44, 81, 171)])
    me = done(bm, 50)
    me.transform(MM)
    c = O.new(f"HW-003I__cut_R{k + 1}", me)
    CUT.objects.link(c)
    c.parent, c.display_type, c.hide_render = ROOT, "WIRE", True
    c.location.x = -P["cut_slide"] * 0.001                  # parked outside the card: cuts nothing
    c["mp_region"] = label
    c["mp_note"] = f"slide +x by {P['cut_slide']} mm to open (location.x 0); park at {-P['cut_slide']} mm to close"
for ob in [o for o in COL.objects if o.get("mp_cover")]:
    b = ob.modifiers.new("Cutaway", "BOOLEAN")
    b.operation, b.operand_type, b.collection, b.solver = "DIFFERENCE", "COLLECTION", CUT, "EXACT"

ANCH = []
for nme, at, fwd, use in [(f"GPU_R{k + 1}", (-80.0, yc, 126.4), (1, 0, 0), u) for k, (yc, u) in enumerate(zip(P["fans_y"], ("power stage", "GPU and memory", "data traces")))] + \
                         [("GPU_POWER_SOCKET", (xc, yc0, pt["z"][1]), (0, 0, -1), "16-pin opening: the HW-015 plug goes in along -z")]:
    e = O.new(nme, None)
    COL.objects.link(e)
    e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.02, ROOT, Vector(at) * 0.001
    e.rotation_euler = Vector(fwd).to_track_quat("-Z", "Y").to_euler()
    ANCH.append({"name": nme, "position_mm": list(at), "forward": list(fwd), "use": use})
COL.asset_mark()

# ------------------------------------------------------------------ preview: the approved card shell and fans from the master, cut by the same cutters
PV = bpy.data.collections.new("PREVIEW_ONLY")
S.collection.children.link(PV)
SHELL = ("AST_002_gpu_shroud", "AST_002_gpu_backplate", "AST_002_gpu_bracket", "AST_002_gpu_fan_rims", "AST_002_gpu_rotor_0", "AST_002_gpu_rotor_1",
         "AST_002_gpu_rotor_2", "AST_002_gpu_screws", "AST_002_gpu_lines", "AST_002_gpu_text", "AST_002_gpu_text_Print", "AST_002_gpu_text_large",
         "AST_002_gpu_support", "AST_002_gpu_riser", "AST_002_gpu_edge", "AST_002_gpu_contacts", "AST_002_PC_Tower")
with bpy.data.libraries.load(str(MASTER), link=True, relative=True) as (src, dst):
    dst.objects = [n for n in SHELL if n in src.objects]


def world(o):
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.matrix_parent_inverse @ m
        o = o.parent
        m = o.matrix_basis @ m
    return m


TOWER_INV = world(O["AST_002_PC_Tower"]).inverted()
SHELL_OBS = []
for lo in [o for o in dst.objects if o and o.name != "AST_002_PC_Tower"]:
    c = lo.copy()
    c.parent = None
    PV.objects.link(c)
    c.matrix_world = TOWER_INV @ world(lo)
    c.name = "PREVIEW_" + lo.name
    SHELL_OBS.append(c)
    if not any(k in lo.name for k in ("backplate", "bracket", "support", "riser", "edge", "contacts")):    # the fan face and fans are cut
        b = c.modifiers.new("Cutaway", "BOOLEAN")
        b.operation, b.operand_type, b.collection, b.solver = "DIFFERENCE", "COLLECTION", CUT, "EXACT"

for nme, at, to, sx, sy, w, col in (("KEY", (-420, -260, 330), (-50, 70, 126), 0.5, 0.35, 14.0, (1, 0.97, 0.93)),
                                    ("FILL", (-300, 320, 80), (-50, 70, 126), 0.4, 0.4, 3.0, (0.9, 0.94, 1)),
                                    ("RIM", (-60, -320, 260), (-40, 70, 140), 0.08, 0.5, 4.0, (0.55, 0.7, 1))):
    li = bpy.data.lights.new(f"LGT_{nme}", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx, sy, w, col
    ob = O.new(li.name, li)
    PV.objects.link(ob)
    ob.location = Vector(at) * 0.001
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
CAMS = [("CAM_hero", (-330, -230, 190), (-50, 70, 126), 40, 11)] + \
       [(f"CAM_R{k + 1}", (-205, yc - 55, 170), (-34, yc, 126.4), 45, 8) for k, yc in enumerate(P["fans_y"])] + \
       [("CAM_plug", (-150, -60, 270), (-57, 20, 182), 50, 8)]
for nme, at, to, lens, f in CAMS:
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

# ------------------------------------------------------------------ checks (cutters parked: nothing is cut)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def tree(ob):
    e = ob.evaluated_get(dg)
    me_ = e.to_mesh()
    t_ = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in me_.vertices], [p.vertices for p in me_.polygons])
    e.to_mesh_clear()
    return t_


trees = {n: tree(o) for n, o in PARTS.items()}
names = list(trees)
touch = {f"{x} / {y}": len(trees[x].overlap(trees[y])) for i, x in enumerate(names) for y in names[i + 1:] if trees[x].overlap(trees[y])}
shell_hits = {}
for c in SHELL_OBS:
    t_ = tree(c)
    h = [n for n, tr_ in trees.items() if tr_.overlap(t_)]
    if h:
        shell_hits[c.name] = h
pts_ = [(o.matrix_world @ v.co) for o in COL.objects if o.type == "MESH" and not o.name.startswith("HW-003I__cut") for v in o.evaluated_get(dg).data.vertices]
lo_, hi_ = ([round(f(p[i] for p in pts_) * 1000, 1) for i in range(3)] for f in (min, max))
rep = {"asset": "HW-003 GPU internals", "version": a.out, "bounds_mm": [lo_, hi_], "fins": n_fin, "smd": len(smd), "touching_parts": touch,
       "shell_hits": shell_hits, "anchors": ANCH, "parameters": {k: v for k, v in P.items() if k != "port"},
       "triangles": sum(len(o.evaluated_get(dg).data.loop_triangles) for o in COL.objects if o.type == "MESH" and not o.name.startswith("HW-003I__cut"))}
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True, relative_remap=True)
if a.glb_out:
    for o in O:
        o.select_set(o.name in COL.objects and not o.name.startswith("HW-003I__cut"))
    bpy.ops.export_scene.gltf(filepath=str(HOME / f"11_Exports/GLB/HW-003_internals_{a.out}.glb"), use_selection=True, export_apply=True)
(HOME / "12_Logs").mkdir(exist_ok=True)
(HOME / f"12_Logs/build_internals_{a.out}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("anchors", "parameters")}))
