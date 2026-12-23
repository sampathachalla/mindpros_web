"""Shared kit for the internal hardware assets (HW-002, 006, 009 to 015, and the close-ups of HW-004, 008 and 015): helpers, materials and the small parts used by several assets.

Sizes are mm. Parts stand on the board: x = right, y = up the board, z = out of the board, board surface z = 0.
Board positions and the look follow the approved PC (phase00_tower_detail.py): X = (u + 0.082) * 1000, Y = (v - 0.2825) * 1000.
No third-party brand marks: only MindPROS. Used by build_hw.py.
"""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

O, M, D = bpy.data.objects, bpy.data.materials, bpy.data
PROJECT = Path(__file__).resolve().parents[3]
HW = PROJECT / "03_Asset_Library/03_Internal_Hardware"
MM = Matrix.Scale(0.001, 4)
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
R = lambda deg, axis: Matrix.Rotation(math.radians(deg), 4, axis)
TAU = math.tau


# ------------------------------------------------------------------ meshes (mm)
def finish(bm, deg=35, normals=True):
    if normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    return smooth(me, deg)


def smooth(me, deg=35):
    if len(me.polygons):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(deg))
    return me


def box(x0, y0, z0, x1, y1, z1, bevel=0.0, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.4 * min(x1 - x0, y1 - y0, z1 - z0)), segments=seg, profile=0.5, affect="EDGES")
    return finish(bm)


def block(cx, cy, w, h, z0, z1, bevel=0.0, seg=2):
    return box(cx - w / 2, cy - h / 2, z0, cx + w / 2, cy + h / 2, z1, bevel, seg)


def _curve(cu, m, deg=35):
    ob = O.new("tmp", cu)
    me = D.meshes.new_from_object(ob)
    O.remove(ob)
    D.curves.remove(cu)
    me.materials.clear()
    me.transform(m)
    return smooth(me, deg)


def plate(outline, z0, z1, holes=(), bevel=0.0, res=1, m=Matrix()):
    """Flat part between z0 and z1 with holes and bevelled edges."""
    t = z1 - z0
    bevel = min(bevel, t * 0.45)
    cu = D.curves.new("tmp", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = t / 2 - bevel, bevel, res, -bevel
    for pts in (outline, *holes):
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    return _curve(cu, m @ T(0, 0, (z0 + z1) / 2))


def lathe(profile, n=64, m=Matrix()):
    """[(radius, z), ...] turned round z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-6 else [bm.verts.new((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            f = list(dict.fromkeys(f))
            if len(f) > 2:
                bm.faces.new(f)
    me = finish(bm, 30)
    me.transform(m)
    return me


def cyl(cx, cy, r, z0, z1, n=48, bevel=0.0):
    b = min(bevel, 0.45 * (z1 - z0), 0.45 * r)
    k = [(b * (1 - math.sin(a)), b * (1 - math.cos(a))) for a in (0, math.pi / 8, math.pi / 4, 3 * math.pi / 8, math.pi / 2)] if b else [(0, 0)]
    top = [(r - q, z1 - p) for p, q in k]
    return lathe([(0, z0), (r, z0), *top, (0, z1)], n, T(cx, cy))


def tube(pts, r, res=4, seg=10, bezier=True):
    cu = D.curves.new("tmp", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", r, res, seg, True
    if bezier:
        s = cu.splines.new("BEZIER")
        s.bezier_points.add(len(pts) - 1)
        for p, q in zip(s.bezier_points, pts):
            p.co, p.handle_left_type, p.handle_right_type = q, "AUTO", "AUTO"
    else:
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts):
            p.co = (*q, 1)
    return _curve(cu, Matrix(), 50)


def sleeve(pts, r, seg=16, step=0.8):
    """Round sleeve along a path; UVs are (length in mm, turn), so that a weave keeps one size everywhere."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
    line = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):                    # smooth curve through the points
        n = max(2, int((c - b).length / step))
        line += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
    line.append(P[-2])
    vs, fs, uv, s, side = [], [], [], 0.0, None
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        if side is None:
            side = Vector((-d.y, d.x, 0)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        side = (side - d * side.dot(d)).normalized()                  # carried along the path without twist
        up = d.cross(side)
        vs += [p + side * (r * math.cos(TAU * k / seg)) + up * (r * math.sin(TAU * k / seg)) for k in range(seg)]
        if i:
            s1, m = s + (p - line[i - 1]).length, (i - 1) * seg
            for k in range(seg):
                q = (k + 1) % seg
                fs.append((m + k, m + seg + k, m + seg + q, m + q))
                uv += [(s, k / seg), (s1, k / seg), (s1, (k + 1) / seg), (s, (k + 1) / seg)]
            s = s1
    m = (len(line) - 1) * seg
    fs += [tuple(range(seg)), tuple(m + k for k in reversed(range(seg)))]
    uv += [(0, 0)] * (2 * seg)
    me = D.meshes.new("tmp")
    me.from_pydata(vs, [], fs)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for q in uv for c in q])
    return smooth(me, 50)


def loom(centre, across, cols, rows, px, py, r, step=1.5):
    """Flat bundle of parallel sleeves that may bend and twist. centre: path; across: direction of the row at each point.
    Returns (sleeves, frames); a frame has x across the row, y along the path, z through the rows."""
    counts = [max(2, int((Vector(b) - Vector(a)).length / step)) for a, b in zip(centre, centre[1:])]

    def curve(pts):
        P = [Vector(p) for p in pts]
        P, out = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]], []
        for (a, b, c, d), n in zip(zip(P, P[1:], P[2:], P[3:]), counts):
            out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
        return out + [P[-2]]

    C, W, frames = curve(centre), curve(across), []
    for i, p in enumerate(C):
        d = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
        x = (W[i] - d * W[i].dot(d)).normalized()
        z = x.cross(d)
        frames.append(Matrix(((x.x, d.x, z.x, p.x), (x.y, d.y, z.y, p.y), (x.z, d.z, z.z, p.z), (0, 0, 0, 1))))
    wires = [[f @ Vector(((c - (cols - 1) / 2) * px, 0, (k - (rows - 1) / 2) * py)) for f in frames] for c in range(cols) for k in range(rows)]
    return [sleeve(w, r, 14, 1.6) for w in wires], frames


FONTS = {}


def text(body, size, x, y, z, rot=0, font="segoeuib.ttf", align="CENTER", t=0.02, m=Matrix()):
    cu = D.curves.new("tmp", "FONT")
    if font not in FONTS:
        FONTS[font] = D.fonts.load(str(Path(r"C:\Windows\Fonts") / font))
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font, cu.resolution_u = body, size, t / 2, align, "CENTER", FONTS[font], 3
    return _curve(cu, m @ T(x, y, z + t / 2) @ R(rot, "Z"))


def rrect(x0, y0, x1, y1, r=1.0, n=5):
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def crect(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def circle(cx, cy, r, n=40, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]


def offset_line(pts, d):
    """The polyline moved sideways by d with mitred corners."""
    P = [Vector(p) for p in pts]
    out = []
    for i, p in enumerate(P):
        d0 = (p - P[i - 1]).normalized() if i else (P[1] - p).normalized()
        d1 = (P[i + 1] - p).normalized() if i < len(P) - 1 else d0
        n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
        n = (n0 + n1).normalized()
        out.append(p + n * (d / max(n.dot(n0), 0.3)))
    return out


def ribbons(lines, w, z0, z1):
    """Many flat tracks in one mesh: top face and side walls."""
    vs, fs = [], []
    for pts in lines:
        a, b = offset_line(pts, w / 2), offset_line(pts, -w / 2)
        base, n = len(vs), len(pts)
        for p, q in zip(a, b):
            vs += [(p.x, p.y, z0), (p.x, p.y, z1), (q.x, q.y, z1), (q.x, q.y, z0)]
        for i in range(n - 1):
            k = base + 4 * i
            fs += [(k + 1, k + 2, k + 6, k + 5), (k, k + 1, k + 5, k + 4), (k + 2, k + 3, k + 7, k + 6)]
        e = base + 4 * (n - 1)
        fs += [(base, base + 3, base + 2, base + 1), (e, e + 1, e + 2, e + 3)]
    me = D.meshes.new("tmp")
    me.from_pydata(vs, [], fs)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    D.meshes.remove(me)
    return finish(bm, 30)


def repeat(me, mats):
    """One mesh with a copy of me for each matrix (quick for thousands of small parts)."""
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = np.c_[co.reshape(-1, 3), np.ones(n)]
    faces = [tuple(p.vertices) for p in me.polygons]
    vs = np.concatenate([co @ np.array(m).T for m in mats])[:, :3]
    fs = [tuple(i + n * k for i in f) for k in range(len(mats)) for f in faces]
    out = D.meshes.new("tmp")
    out.from_pydata(vs.tolist(), [], fs)
    D.meshes.remove(me)
    return smooth(out)


def moved(me, m):
    me.transform(m)
    return me


# ------------------------------------------------------------------ parts of the asset
class Asset:
    """Collects meshes per part and material, then writes one object per part."""

    def __init__(self, code, name):
        self.code, self.parts, self.at, self.props = code, {}, {}, {}
        self.col = D.collections.new(f"{code}_{name}")
        bpy.context.scene.collection.children.link(self.col)
        self.root = O.new(f"{code}__root", None)
        self.root.empty_display_size = 0.02
        self.col.objects.link(self.root)
        self.anchors = []

    def add(self, part, material, *meshes, at=None):
        if at is not None:
            self.at[part] = Vector(at)
        slot = self.parts.setdefault(part, {}).setdefault(material, bmesh.new())
        for me in meshes:
            slot.from_mesh(me)
            D.meshes.remove(me)

    def place(self, items, m=Matrix(), part=None):
        """Items of a shared part builder: [(part, material, mesh)]."""
        for p, material, me in items:
            self.add(part or p, material, moved(me, m))

    def write(self):
        for part, slots in self.parts.items():
            me, bm = D.meshes.new(part), bmesh.new()
            for k, (material, src) in enumerate(slots.items()):
                tmp = D.meshes.new("tmp")
                src.to_mesh(tmp)
                src.free()
                n = len(bm.faces)
                bm.from_mesh(tmp)
                D.meshes.remove(tmp)
                bm.faces.ensure_lookup_table()
                for f in bm.faces[n:]:
                    f.material_index = k
            bm.to_mesh(me)
            bm.free()
            for material in slots:
                me.materials.append(M[material])
            at = self.at.get(part, Vector())
            me.transform(MM @ Matrix.Translation(-at))
            ob = O.new(f"{self.code}__{part}", me)
            self.col.objects.link(ob)
            ob.parent, ob.location = self.root, at * 0.001
            for k, v in self.props.get(part, {}).items():
                ob[k] = v
        self.col.asset_mark()

    def anchor(self, name, at, forward, use):
        e = O.new(name, None)
        self.col.objects.link(e)
        e.empty_display_type, e.empty_display_size, e.parent, e.location = "SINGLE_ARROW", 0.008, self.root, Vector(at) * 0.001
        e.rotation_euler = Vector(forward).to_track_quat("-Z", "Y").to_euler()
        self.anchors.append({"name": name, "position_mm": [round(c, 2) for c in at], "forward": list(forward), "use": use})


# ------------------------------------------------------------------ materials: the values of the approved PC, plus what macro views need
def mat(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, grain=None, emit=None, strength=0.0):
    m = M.get(name) or M.new(name)
    m.use_nodes = True
    nt = m.node_tree
    i = nt.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (*base, 1)
    i["Roughness"].default_value, i["Metallic"].default_value, i["Specular IOR Level"].default_value = rough, metal, spec
    i["Coat Weight"].default_value, i["Coat Roughness"].default_value = coat, 0.15
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (*emit, 1), strength
    if grain:                                       # scale (1/m), bump, roughness change, optional stretch (brushed metal)
        tc, mp, n, bp, mr = (nt.nodes.new("ShaderNode" + t) for t in ("TexCoord", "Mapping", "TexNoise", "Bump", "MapRange"))
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = grain[0], 3
        if len(grain) > 3:
            mp.inputs["Scale"].default_value = grain[3]
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = grain[1], 0.00003
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough - grain[2], rough + grain[2]
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(n.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], i["Roughness"])
        nt.links.new(bp.outputs[0], i["Normal"])
    return m


def braid(name, base, around=20, along=0.8):
    """Woven sleeve for sleeve(): two crossing strands (same recipe as the hoses of the approved PC)."""
    m = mat(name, base, 0.42, spec=0.30)
    nt = m.node_tree

    def calc(op, x, y=0.0):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, q in enumerate((x, y)):
            if isinstance(q, (int, float)):
                n.inputs[i].default_value = q
            else:
                nt.links.new(q, n.inputs[i])
        return n.outputs[0]

    uv, sep, bp = (nt.nodes.new("ShaderNode" + k) for k in ("UVMap", "SeparateXYZ", "Bump"))
    nt.links.new(uv.outputs[0], sep.inputs[0])
    u, v = calc("MULTIPLY", sep.outputs[0], along * TAU), calc("MULTIPLY", sep.outputs[1], around * TAU / 2)
    h = calc("MULTIPLY", calc("SINE", calc("ADD", u, v)), calc("SINE", calc("SUBTRACT", u, v)))
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.00022
    nt.links.new(h, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])


def glow(name, colour, strength, base=(0, 0, 0), rough=0.4):
    """Light whose strength follows the property mp_glow of the object (0 = off)."""
    m = mat(name, base, rough, emit=colour)
    nt = m.node_tree
    at, mu = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath")
    at.attribute_type, at.attribute_name, mu.operation, mu.inputs[1].default_value = "OBJECT", "mp_glow", "MULTIPLY", strength
    nt.links.new(at.outputs["Fac"], mu.inputs[0])
    nt.links.new(mu.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    return m


def closeup_materials():
    """Pump and memory: the values of the approved PC (phase00_tower_detail.py)."""
    mat("HW_Pump_Dark", (0.012, 0.012, 0.014), 0.36, 0.2, grain=(3000, 0.10, 0.05))
    mat("HW_Pump_Gloss", (0.004, 0.004, 0.005), 0.10, coat=0.6)
    mat("HW_Pump_Glass", (0.002, 0.002, 0.003), 0.03, coat=1.0)
    mat("HW_Pump_Metal", (0.45, 0.46, 0.48), 0.24, 1.0)
    mat("HW_Pump_Metal_Dark", (0.13, 0.13, 0.145), 0.28, 1.0)
    mat("HW_Bezel_Plate", (0.055, 0.058, 0.065), 0.38)
    glow("HW_Pump_Light", (0.0, 0.29, 1.0), 1.05)
    glow("HW_Display_White", (0.80, 0.92, 1.0), 1.1)
    glow("HW_Display_Line", (0.0, 0.75, 0.85), 1.2)
    c = mat("HW_Cold_Plate", (0.78, 0.40, 0.24), 0.17, 1.0)              # turned copper: fine rings
    nt = c.node_tree
    tc, wv, bp = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "TexWave", "Bump"))
    wv.wave_type, wv.rings_direction, wv.inputs["Scale"].default_value = "RINGS", "Z", 900.0
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.25, 0.00001
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    mat("HW_RAM_Body", (0.006, 0.007, 0.010), 0.34, coat=0.2)
    mat("HW_RAM_Panel", (0.012, 0.014, 0.019), 0.26, 0.4)
    mat("HW_RAM_Print", (0.0, 0.02, 0.10), 0.5)
    glow("HW_RAM_LED", (0.62, 0.84, 1.0), 1.7)
    glow("HW_RAM_Edge", (0.0, 0.20, 1.0), 1.1)
    glow("HW_RAM_Trace", (0.0, 0.32, 1.0), 2.2, (0.0105, 0.0165, 0.0270), 0.32)
    glow("HW_RAM_Bank", (0.0, 0.36, 1.0), 3.0, (0.020, 0.026, 0.036), 0.4)


def materials():
    mat("HW_Mask", (0.0045, 0.0056, 0.0078), 0.42, spec=0.28)                         # solder mask over bare board
    mat("HW_Trace", (0.0105, 0.0165, 0.0270), 0.32, spec=0.45, coat=0.10)                        # mask over copper: a little lighter
    mat("HW_Copper", (0.78, 0.36, 0.18), 0.26, 1.0)
    mat("HW_Core", (0.030, 0.026, 0.018), 0.75)                                                 # board edge
    mat("HW_Gold", (0.80, 0.55, 0.20), 0.24, 1.0)
    mat("HW_Tin", (0.62, 0.63, 0.66), 0.28, 1.0)
    mat("HW_Solder", (0.52, 0.53, 0.56), 0.36, 1.0)
    mat("HW_Silk", (0.42, 0.45, 0.48), 0.6)
    mat("HW_IC", (0.0105, 0.0105, 0.0115), 0.46, spec=0.4, grain=(9000, 0.30, 0.05))
    mat("HW_IC_Print", (0.20, 0.21, 0.22), 0.55)
    mat("HW_Plastic", (0.0090, 0.0090, 0.0100), 0.46, spec=0.4, grain=(5000, 0.18, 0.05))
    mat("HW_Plastic_Grey", (0.045, 0.047, 0.052), 0.48, spec=0.4)
    mat("HW_Hole", (0.0015, 0.0015, 0.0016), 0.7, spec=0.1)
    mat("HW_Heatsink", (0.018, 0.019, 0.022), 0.36, 0.85, grain=(1800, 0.12, 0.06))
    mat("HW_Heatsink_Cut", (0.20, 0.205, 0.215), 0.24, 1.0)                                      # machined edge
    mat("HW_Slash", (0.040, 0.185, 0.290), 0.4)
    mat("HW_Mark", (0.032, 0.150, 0.240), 0.38, 0.2)
    mat("HW_Can", (0.50, 0.51, 0.53), 0.30, 1.0, grain=(2500, 0.10, 0.05))
    mat("HW_Can_Print", (0.010, 0.012, 0.030), 0.45)
    mat("HW_Ceramic", (0.235, 0.150, 0.088), 0.50, spec=0.4)
    mat("HW_Tantal", (0.50, 0.27, 0.05), 0.42)
    mat("HW_Resistor", (0.012, 0.012, 0.013), 0.30, coat=0.2)
    mat("HW_Choke", (0.040, 0.041, 0.046), 0.50, 0.35, grain=(4000, 0.35, 0.08))
    mat("HW_Steel", (0.44, 0.445, 0.46), 0.30, 1.0, grain=(700, 0.10, 0.07, (1, 14, 1)))         # brushed
    mat("HW_Steel_Dark", (0.060, 0.061, 0.066), 0.34, 0.9)
    mat("HW_Powder", (0.0095, 0.0095, 0.0105), 0.52, spec=0.35, grain=(2600, 0.45, 0.06))
    mat("HW_Label", (0.016, 0.016, 0.018), 0.36, spec=0.4)
    mat("HW_White", (0.60, 0.61, 0.63), 0.5)
    mat("HW_Blue", (0.0, 0.055, 0.50), 0.4)
    mat("HW_Die", (0.10, 0.11, 0.14), 0.10, 0.7)
    mat("HW_Thermal", (0.24, 0.25, 0.27), 0.8)
    mat("HW_Red", (0.35, 0.012, 0.010), 0.45)
    braid("HW_Braid", (0.0030, 0.0030, 0.0036))
    mat("HW_LED_Blue", (0, 0, 0), 0.4, emit=(0.0, 0.29, 1.0), strength=2.0)


# ------------------------------------------------------------------ capacitors
def can(r=4.0, h=8.0, code=("270", "16V", "MP5"), colour="HW_Can_Print"):
    """Solid polymer capacitor: aluminium can with a rolled groove on a black base with two tabs."""
    b = 0.9
    g = lambda z, d: (r - d, z)
    prof = [(0, b), (r - 0.15, b), (r, b + 0.15), g(b + 0.75, 0), g(b + 0.95, 0.10), g(b + 1.15, 0.30), g(b + 1.35, 0.10), g(b + 1.55, 0)]
    prof += [(r - 0.7 + 0.7 * math.cos(t), h - 0.7 + 0.7 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(r - 1.0, h - 0.07), (0, h - 0.07)]
    s = r + 0.25
    base = [(-s, -s + 0.0), (s - 1.3, -s), (s, -s + 1.3), (s, s - 1.3), (s - 1.3, s), (-s, s)]
    out = [("can", "HW_Can", lathe(prof, 72)), ("can", "HW_Plastic", plate(base, 0.12, b + 0.05, bevel=0.12))]
    out += [("can", "HW_Solder", box(x0, -0.4 * r, 0, x1, 0.4 * r, 0.14, 0.03)) for x0, x1 in ((-s - 0.6, -0.4 * r), (0.4 * r, s + 0.6))]
    k = [((r - 1.05) * math.cos(t), (r - 1.05) * math.sin(t)) for t in np.linspace(math.radians(118), math.radians(242), 26)]
    z = h - 0.068
    out.append(("can", colour, plate(k, z, z + 0.02)))
    out += [("can", colour, text(c, r * 0.44, r * 0.20, r * (0.44 - 0.44 * i), z, t=0.02)) for i, c in enumerate(code)]
    return out


def ceramic(l=2.0, w=1.25, h=0.9, body="HW_Ceramic"):
    """Two-pole surface part (capacitor or resistor) with tin ends and solder feet."""
    e = l * 0.21
    out = [("smd", body, box(-l / 2 + e * 0.6, -w / 2 + 0.02, 0.03, l / 2 - e * 0.6, w / 2 - 0.02, h, min(0.07, h * 0.12)))]
    for s in (-1, 1):
        a, b = sorted((s * l / 2, s * (l / 2 - e)))
        out.append(("smd", "HW_Tin", box(a, -w / 2, 0.02, b, w / 2, h + 0.02, min(0.09, h * 0.15))))
        a, b = sorted((s * (l / 2 - e * 0.3), s * (l / 2 + e * 0.8)))
        out.append(("smd", "HW_Solder", box(a, -w / 2 - 0.06, 0, b, w / 2 + 0.06, h * 0.30, h * 0.12)))
    return out


def tantal(l=3.5, w=2.8, h=1.9):
    out = [("tantalum", "HW_Tantal", box(-l / 2, -w / 2, 0.1, l / 2, w / 2, h, 0.16)), ("tantalum", "HW_IC", box(l / 2 - 0.75, -w / 2 + 0.12, h - 0.002, l / 2 - 0.20, w / 2 - 0.12, h + 0.012))]
    out += [("tantalum", "HW_IC", text(c, 0.85, -0.35, y, h, t=0.012)) for c, y in (("107", 0.55), ("16V", -0.5))]
    out += [("tantalum", "HW_Tin", box(*sorted((s * (l / 2 - 0.8), s * (l / 2 + 0.12)))[:1], -1.1, 0, sorted((s * (l / 2 - 0.8), s * (l / 2 + 0.12)))[1], 1.1, 0.75, 0.05)) for s in (-1, 1)]
    return out


def choke(w=7.4, d=7.4, h=5.0, code="R22"):
    return [("choke", "HW_Choke", block(0, 0, w, d, 0.15, h, 0.55, 3)), ("choke", "HW_IC_Print", text(code, w * 0.30, 0, 0, h, t=0.015))] + \
           [("choke", "HW_Solder", box(*((-w / 2 - 0.35, -d * 0.3, 0, -w / 2 + 0.3, d * 0.3, min(1.6, h * 0.5)) if s < 0 else (w / 2 - 0.3, -d * 0.3, 0, w / 2 + 0.35, d * 0.3, min(1.6, h * 0.5))), 0.08)) for s in (-1, 1)]


# ------------------------------------------------------------------ chips
def leg(b=0.22, out=1.0, z=0.62, t=0.13):
    """Bent leg of a chip: leaves the body at height z, runs outwards along +x and ends flat on the board."""
    a = [(-0.25, z), (0.28 * out, z), (0.52 * out, t), (out, t)]
    c = [(out, 0.0), (0.42 * out, 0.0), (0.20 * out, z - t), (-0.25, z - t)]
    bm = bmesh.new()
    P = a + c
    lo, hi = [bm.verts.new((x, -b / 2, zz)) for x, zz in P], [bm.verts.new((x, b / 2, zz)) for x, zz in P]
    for i in range(4 - 1):
        for q in (lo, hi):
            bm.faces.new((q[i], q[i + 1], q[6 - i], q[7 - i]))
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    return finish(bm, 25)


def chip(w, h, sides, pitch, t=1.3, lines=(), size=None, name="chip"):
    """Moulded chip. sides: legs on (left/right, top/bottom); pin-one dimple and print on the top."""
    n = [0, 0]
    out = [(name, "HW_IC", block(0, 0, w, h, 0.10, t, 0.10))]
    mats = []
    for axis, (span, dist) in enumerate(((h, w / 2), (w, h / 2))):
        if not sides[axis]:
            continue
        k = int((span - 1.0) / pitch) + 1
        n[axis] = k
        for i in range(k):
            p = (i - (k - 1) / 2) * pitch
            for a in ((0, 180) if axis == 0 else (90, 270)):
                mats.append(R(a, "Z") @ T(dist, p if a in (0, 90) else -p, 0))
    if mats:
        out.append((name, "HW_Tin", repeat(leg(pitch * 0.45, 0.95, t * 0.5), mats)))
    r = min(w, h) * 0.045 + 0.12
    out.append((name, "HW_Hole", cyl(-w / 2 + r * 2.3, h / 2 - r * 2.3, r, t - 0.01, t + 0.004, 24)))
    s = size or min(w, h) * 0.13
    for i, line in enumerate(lines):
        out.append((name, "HW_IC_Print", text(line, s, 0, (len(lines) / 2 - 0.5 - i) * s * 1.35 - s * 0.15, t, t=0.008)))
    return out


def bga(w=14.0, h=10.0, t=1.1, lines=("MP-DDR5", "16 Gb")):
    """Memory style chip on solder balls."""
    balls = [T(x, y, 0.21) for x in np.arange(-w / 2 + 0.8, w / 2 - 0.7, 0.8) for y in np.arange(-h / 2 + 0.8, h / 2 - 0.7, 0.8)]
    out = [("bga", "HW_IC", block(0, 0, w, h, 0.36, t, 0.06)), ("bga", "HW_Solder", repeat(lathe([(0, -0.21), (0.17, -0.13), (0.24, 0), (0.17, 0.13), (0, 0.21)], 10), balls))]
    out.append(("bga", "HW_Hole", cyl(-w / 2 + 0.9, h / 2 - 0.9, 0.3, t - 0.01, t + 0.004, 24)))
    return out + [("bga", "HW_IC_Print", text(c, h * 0.14, 0, (0.5 - i) * h * 0.2, t, t=0.008)) for i, c in enumerate(lines)]


def chipset(w=24.0):
    """Large controller: board carrier with solder balls, frame of small parts and a bare mirror-like die."""
    rnd = random.Random(3)
    k = np.arange(-w / 2 + 0.9, w / 2 - 0.8, 0.95)
    out = [("chipset", "HW_Mask", plate(rrect(-w / 2, -w / 2, w / 2, w / 2, 0.4), 0.42, 1.25, bevel=0.05)),
           ("chipset", "HW_Solder", repeat(lathe([(0, -0.24), (0.20, -0.15), (0.28, 0), (0.20, 0.15), (0, 0.24)], 8), [T(x, y, 0.24) for x in k for y in k if max(abs(x), abs(y)) > w / 2 - 4.2])),
           ("chipset", "HW_Die", block(0, 0, w * 0.42, w * 0.36, 1.25, 2.0, 0.05)), ("chipset", "HW_IC", plate(rrect(-w * 0.235, -w * 0.205, w * 0.235, w * 0.205, 0.8), 1.25, 1.36, bevel=0.05)),
           ("chipset", "HW_Gold", plate([(-w / 2 + 0.6, w / 2 - 0.6), (-w / 2 + 2.0, w / 2 - 0.6), (-w / 2 + 0.6, w / 2 - 2.0)], 1.25, 1.262))]
    for side in range(4):
        for i in range(9):
            if rnd.random() < 0.8:
                p = R(90 * side, "Z") @ T((i - 4) * 2.0, w * 0.36 + rnd.choice((0, 1.4)), 1.25)
                out += [("chipset", m, moved(me, p)) for _, m, me in ceramic(1.0, 0.5, 0.45)]
    return out + [("chipset", "HW_IC_Print", text("MindPROS  M1", 1.5, 0, 0, 2.0, t=0.006))]


# ------------------------------------------------------------------ circuit tracks: planned groups first, then free space is filled; tracks never cross
class Tracks:
    def __init__(self, x0, y0, x1, y1, seed=5, cell=0.2):
        self.b, self.cell = (x0, y0, x1, y1), cell
        self.grid = np.zeros((int((y1 - y0) / cell) + 1, int((x1 - x0) / cell) + 1), bool)
        self.rnd = random.Random(seed)
        self.lines, self.vias = [], []

    def cells(self, pts, half):
        xs, ys = [], []
        for p, q in zip(pts, pts[1:]):
            d = q - p
            ln = d.length
            if ln < 1e-6:
                continue
            n = max(2, int(ln / self.cell * 1.6))
            s = Vector((-d.y, d.x)) / ln
            for o in np.arange(-half, half + 1e-6, self.cell * 0.7):
                t = np.linspace(0, 1, n)
                xs.append(p.x + d.x * t + s.x * o)
                ys.append(p.y + d.y * t + s.y * o)
        return np.concatenate(xs), np.concatenate(ys)

    def bundle(self, pts, n, w=0.16, gap=0.20, vias=True, margin=0.18):
        """n parallel tracks along a line; refused if any of them would touch another track or leave the board."""
        pitch, half = w + gap, (n * (w + gap)) / 2 + margin + (0.35 if vias else 0)
        P = [Vector(p) for p in pts]
        x, y = self.cells(P, half)
        x0, y0, x1, y1 = self.b
        if x.min() < x0 or x.max() > x1 or y.min() < y0 or y.max() > y1:
            return False
        ix, iy = ((x - x0) / self.cell).astype(int), ((y - y0) / self.cell).astype(int)
        if self.grid[iy, ix].any():
            return False
        self.grid[iy, ix] = True
        for k in range(n):
            q = offset_line(P, (k - (n - 1) / 2) * pitch)
            self.lines.append((w, q))
            if vias:                                  # staggered so that the rings clear each other
                for end, nxt in ((0, 1), (-1, -2)):
                    d = (q[nxt] - q[end]).normalized()
                    v = q[end] - d * (0.65 * (k % 3))
                    self.lines.append((w, [q[end], v - d * 0.01])) if k % 3 else None
                    self.vias.append(tuple(v))
        return True

    def block(self, x0, y0, x1, y1):
        bx, by = self.b[0], self.b[1]
        c = lambda v, o: max(0, int((v - o) / self.cell))
        self.grid[c(y0, by):c(y1, by) + 1, c(x0, bx):c(x1, bx) + 1] = True

    def fill(self, tries, wide=(2, 9), length=(6, 34)):
        DIRS = [Vector((math.cos(a * math.pi / 4), math.sin(a * math.pi / 4))) for a in range(8)]
        x0, y0, x1, y1 = self.b
        for _ in range(tries):
            p, d = Vector((self.rnd.uniform(x0, x1), self.rnd.uniform(y0, y1))), self.rnd.choice((0, 2, 4, 6))
            pts, n = [p], self.rnd.randint(*wide)
            for _k in range(self.rnd.randint(2, 4)):
                p = p + DIRS[d % 8] * self.rnd.uniform(*length) * (0.5 if d % 2 else 1.0)
                pts.append(p)
                d += self.rnd.choice((-1, 1))
            self.bundle(pts, n, self.rnd.choice((0.13, 0.16, 0.16, 0.28)))

    def items(self, material="HW_Trace", z=0.0, t=0.045, via="HW_Gold"):
        out = []
        for w in sorted({w for w, _ in self.lines}):
            out.append(("traces", material, ribbons([q for ww, q in self.lines if ww == w], w, z, z + t)))
        if self.vias:
            ring = lathe([(0.14, z + 0.005), (0.15, z + t + 0.01), (0.27, z + t + 0.01), (0.29, z)], 14)
            out.append(("vias", via, repeat(ring, [T(x, y, 0) for x, y in self.vias])))
            out.append(("vias", "HW_Hole", repeat(lathe([(0, z + 0.008), (0.145, z + 0.008)], 14), [T(x, y, 0) for x, y in self.vias])))
        return out


# ------------------------------------------------------------------ connectors
def latch_plug(rows, cols, pitch=4.2, h=11.0, wall=0.75, name="header"):
    """Power header on the board: a block of open square wells with a pin in each."""
    w, d = cols * pitch + 1.2, rows * pitch + 1.2
    holes = [rrect((c - (cols - 1) / 2) * pitch - (pitch - wall) / 2, (r - (rows - 1) / 2) * pitch - (pitch - wall) / 2,
                   (c - (cols - 1) / 2) * pitch + (pitch - wall) / 2, (r - (rows - 1) / 2) * pitch + (pitch - wall) / 2, 0.75 if (r + c) % 2 else 0.2, 2) for r in range(rows) for c in range(cols)]
    out = [(name, "HW_Plastic", plate(rrect(-w / 2, -d / 2, w / 2, d / 2, 0.5), 2.0, h, holes, bevel=0.15)), (name, "HW_Hole", block(0, 0, w - 0.3, d - 0.3, 0, 2.0, 0.1)),
           (name, "HW_Plastic", box(-3.0, d / 2 - 0.1, 0.4, 3.0, d / 2 + 1.7, h - 2.6, 0.3))]
    pins = [T((c - (cols - 1) / 2) * pitch, (r - (rows - 1) / 2) * pitch) for r in range(rows) for c in range(cols)]
    return out + [(name, "HW_Tin", repeat(box(-0.55, -0.55, 1.9, 0.55, 0.55, h - 2.2, 0.18), pins))]


def pin_header(cols, rows=1, pitch=2.54, shroud=False):
    w, d = cols * pitch, rows * pitch
    pins = [T((c - (cols - 1) / 2) * pitch, (r - (rows - 1) / 2) * pitch) for r in range(rows) for c in range(cols)]
    out = [("headers", "HW_Plastic", block(0, 0, w, d, 0, 2.5, 0.25)), ("headers", "HW_Gold", repeat(box(-0.32, -0.32, 2.4, 0.32, 0.32, 8.4, 0.12), pins))]
    if shroud:
        out.append(("headers", "HW_Plastic", plate(rrect(-w / 2 - 1.4, -d / 2 - 1.4, w / 2 + 1.4, d / 2 + 1.4, 0.4), 0, 8.8, [rrect(-w / 2 - 0.4, -d / 2 - 0.4, w / 2 + 0.4, d / 2 + 0.4, 0.2)], bevel=0.15)))
    return out


def pcie(length=89.0, steel=True):
    """Long expansion slot: x along the slot; contacts inside, optional steel cover, latch on the right end."""
    w = 7.4
    out = [("pcie", "HW_Plastic", plate(rrect(-length / 2, -w / 2, length / 2, w / 2, 0.5), 0.0, 11.2, [rrect(-length / 2 + 1.6, -0.9, -length / 2 + 12.8, 0.9, 0.2, 2), rrect(-length / 2 + 14.6, -0.9, length / 2 - 1.6, 0.9, 0.2, 2)], bevel=0.2)),
           ("pcie", "HW_Hole", block(0, 0, length - 2, 2.2, 1.0, 3.2))]
    n = int((length - 6) / 1.0)
    spots = [T(-length / 2 + 3 + i, s * 0.98, 0) for i in range(n) for s in (-1, 1) if not 12.4 < 3 + i < 15.2]
    out.append(("pcie", "HW_Gold", repeat(box(-0.3, -0.16, 3.2, 0.3, 0.16, 10.2, 0.05), spots)))
    if steel:
        for s in (-1, 1):
            y0, y1 = sorted((s * (w / 2 + 0.05), s * (w / 2 + 0.45)))
            out.append(("pcie", "HW_Steel", box(-length / 2 - 0.5, y0, 0.3, length / 2 + 0.5, y1, 11.4, 0.12)))
            y0, y1 = sorted((s * 1.7, s * (w / 2 + 0.45)))
            out.append(("pcie", "HW_Steel", box(-length / 2 - 0.5, y0, 11.22, length / 2 + 0.5, y1, 11.6, 0.12)))
    out.append(("pcie", "HW_Plastic", plate([(length / 2 + 0.7, -3.2), (length / 2 + 7.5, -3.2), (length / 2 + 9.5, -1.6), (length / 2 + 9.5, 1.6), (length / 2 + 7.5, 3.2), (length / 2 + 0.7, 3.2)], 1.0, 9.0, bevel=0.5)))
    return out


def dimm_slots(places):
    """Memory slots in the approved Sculta shape (HW-004): slot along local x, board surface z = 0; one per matrix."""
    before, out = set(O), []
    bpy.ops.import_scene.gltf(filepath=str(HW / "HW-004_RAM/02_Sculta/Exports/HW-004_v001.glb"))
    new = [o for o in O if o not in before]
    frame = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 36.0), (0, 0, 0, 1)))
    for o in new:
        n = o.name.split(".")[0]
        if o.type == "MESH" and n.startswith("dimm"):
            me = o.data.copy()
            me.transform(MM.inverted() @ o.matrix_world)
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
            me = finish(bm, 25)
            for p in places:
                c = me.copy()
                c.transform(p @ frame)
                c.materials.clear()
                out.append(("memory_slots", "HW_Plastic_Grey" if "latch" in n else "HW_Plastic", c))
    for o in new:
        O.remove(o)
    pins = [p @ T((i - 71.5) * 0.92 + (1.6 if i > 73 else 0), s * 0.72, 0) for p in places for s in (-1, 1) for i in range(142)]
    return out + [("memory_slots", "HW_Gold", repeat(box(-0.24, -0.09, 1.0, 0.24, 0.09, 6.4), pins))]


def screw(r=3.0, h=1.5, material="HW_Tin"):
    star = [(0.52 * r * (1.0 if i % 2 else 0.62) * math.cos(TAU * i / 12), 0.52 * r * (1.0 if i % 2 else 0.62) * math.sin(TAU * i / 12)) for i in range(12)]
    return [("screws", material, cyl(0, 0, r, 0, h, 48, 0.45)), ("screws", "HW_Hole", plate(star, h - 0.01, h + 0.012))]


def cpu_pads():
    """Contact field of the processor HW-001 v004: 41 x 41 at 0.9 mm, open strip in the middle, pin-one corner left out."""
    return [((i - 20) * 0.9, (j - 20) * 0.9) for i in range(41) for j in range(41) if not (abs(i - 20) < 1.5 and abs(j - 20) < 6) and i + j >= 3]


# ------------------------------------------------------------------ processor socket (fits the 40 x 40 mm processor HW-001)
def socket(opened=True):
    """Returns the items and the hinge points of the load plate and lever. Open: plate 112 deg, lever 100 deg."""
    out, W = [], 40.0
    seat = 2.6
    # plastic body with a sunken contact field
    out.append(("socket_body", "HW_Plastic", plate(rrect(-26, -26, 26, 26, 1.5), 0.0, 1.5, bevel=0.1)))
    e, key = W / 2 + 0.3, [(math.cos(a) * 0.72, math.sin(a) * 0.72) for a in np.linspace(math.pi / 2, -math.pi / 2, 9)]
    notch = [(-e, -e), (e, -e), *[(e - c, 7 - s) for c, s in key], (e, e), (-e, e), *[(-e + c, 7 + s) for c, s in key]]        # keys for the notches of HW-001
    out.append(("socket_body", "HW_Plastic", plate(rrect(-25, -25, 25, 25, 1.2), 1.4, 5.0, [notch], bevel=0.25, res=2)))
    out.append(("socket_body", "HW_IC_Print", plate([(-24, -24), (-21.5, -24), (-24, -21.5)], 5.0, 5.012)))
    # gold spring contacts in two halves that lean towards each other; empty middle field
    c = bmesh.new()
    prof = [(-0.12, 0.0), (0.02, 0.45), (0.34, 0.92), (0.42, 1.10), (0.34, 1.12)]
    rows = [[c.verts.new((x, y, z)) for x, z in prof] for y in (-0.19, 0.19)]
    for i in range(4):
        c.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    spring = finish(c, 60)
    spots = [T(x, y, 1.5) @ R(45 if y > 0 else 225, "Z") @ T(-0.38, 0, 0) for x, y in cpu_pads()]          # spring tips under the pad centres
    out.append(("contacts", "HW_Gold", repeat(spring, spots)))
    out.append(("contacts", "HW_Hole", repeat(box(-0.34, -0.34, 1.49, 0.34, 0.34, 1.506), [m @ T(0.05, 0, -1.5) for m in spots])))
    for k in range(4):
        out += [("contacts", m, moved(me, T(0, (k - 1.5) * 2.2, 1.5) @ R(90, "Z"))) for _, m, me in ceramic(1.0, 0.5, 0.42)]
    # steel frame, hinge barrels, screws
    out.append(("retention", "HW_Steel_Dark", plate(rrect(-33, -36, 33, 36, 3), 0.0, 1.3, [rrect(-26.4, -26.4, 26.4, 26.4, 1.6), *[circle(sx * 28.5, sy * 31.5, 2.2) for sx in (-1, 1) for sy in (-1, 1)]], bevel=0.2)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out += [("retention", m, moved(me, T(sx * 28.5, sy * 31.5, 1.3))) for _, m, me in screw(3.3, 2.0)]
        out.append(("retention", "HW_Steel", moved(cyl(0, 0, 1.7, -4, 4, 32, 0.2), T(sx * 14, 31.0, 3.0) @ R(90, "Y"))))
        out.append(("retention", "HW_Steel_Dark", box(sx * 14 - 5, 29.2, 1.0, sx * 14 + 5, 33.0, 2.2, 0.3)))
    out.append(("retention", "HW_Steel_Dark", box(-5, -34.5, 1.0, 5, -29.5, 3.6, 0.5)))       # catch for the plate tongue
    out.append(("retention", "HW_Steel_Dark", box(30.0, -30, 1.0, 33.4, -26, 5.2, 0.5)))       # catch for the lever
    # load plate, built closed; the hinge line is y = 31, z = 3
    hy, hz = 31.0, 3.0
    window = rrect(-16.7, -17.6, 16.7, 17.6, 2.0)
    outline = [(-25, -24), (-8, -24), (-6.5, -29), (-4, -32), (4, -32), (6.5, -29), (8, -24), (25, -24), (26, -20), (26, 22), (22, 27), (-22, 27), (-26, 22), (-26, -20)]
    lid = [plate(outline, 5.4, 6.4, [window], bevel=0.22, res=2)]          # below the lid top of HW-001 (7.8), so the cooler reaches it
    lid += [box(sx * 17.35 - 0.6, -7, 4.80, sx * 17.35 + 0.6, 7, 5.5, 0.12) for sx in (-1, 1)]      # fingers that press on the lid flange
    lid += [plate(rrect(-24.5, -22.5, 24.5, 22.5, 3), 6.30, 6.75, [rrect(-19.0, -20.0, 19.0, 20.0, 3)], bevel=0.18)]      # pressed step
    lid += [box(sx * 14 - 3.2, 25.5, 5.4, sx * 14 + 3.2, 30.0, 6.4, 0.25) for sx in (-1, 1)]
    lid += [moved(cyl(0, 0, 2.3, -3.2, 3.2, 32, 0.2), T(sx * 14, hy, hz + 1.2) @ R(90, "Y")) for sx in (-1, 1)] + [box(sx * 14 - 3.2, 29.0, 4.0, sx * 14 + 3.2, 31.6, 6.4, 0.6) for sx in (-1, 1)]
    turn = T(0, hy, hz) @ R(-112 if opened else 0, "X") @ T(0, -hy, -hz)
    for me in lid:
        out.append(("load_plate", "HW_Steel", moved(me, turn)))
    out.append(("load_plate", "HW_Hole", moved(text("MindPROS", 3.0, 0, 21.3, 6.76, t=0.012), turn)))
    # lever: bent steel wire along the right side, hinge at its lower end near the plate hinge
    ly, lz = 26.0, 3.4
    wire = tube([(24.0, ly, lz), (31.6, ly, lz), (32.0, ly - 0.4, lz), (32.0, -24, lz + 0.6), (32.0, -29, lz + 1.4), (33.4, -33, lz + 2.4), (36.5, -34.6, lz + 2.6)], 1.15, 5, 10, bezier=False)
    swing = T(0, ly, lz) @ R(-100 if opened else 0, "X") @ T(0, -ly, -lz)
    out.append(("lever", "HW_Steel", moved(wire, swing)))
    out.append(("retention", "HW_Steel_Dark", box(25.5, ly - 2.6, 1.0, 30.2, ly + 2.6, 5.2, 0.5)))
    return out, {"load_plate": (0, hy, hz), "lever": (0, ly, lz), "seat": seat}


# ------------------------------------------------------------------ heatsinks: outlines of the approved board
MARK = []


def mark_meshes():
    """MindPROS sign shapes (horns and tie) from the approved desk, flat, 1 mm high, centred."""
    if not MARK:
        src = max((PROJECT / "06_Master_Workstation/02_Assembly").glob("MW_P00_Master_v0*.blend"))
        names = ["AST_014_Sign_Horn_L", "AST_014_Sign_Horn_R", "AST_014_Sign_Tie"]
        with D.libraries.load(str(src), link=False) as (s, d):
            d.objects = names
        flat = []
        for ob in d.objects:
            bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        for ob in d.objects:
            me = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            me.transform(ob.matrix_world)
            me.materials.clear()
            flat.append(me)
        for ob in d.objects:
            O.remove(ob)
        p = [v.co for me in flat for v in me.vertices]
        lo, hi = [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
        s = 1.0 / (hi[2] - lo[2])
        m = Matrix(((s, 0, 0, -s * (lo[0] + hi[0]) / 2), (0, 0, s, -s * (lo[2] + hi[2]) / 2), (0, -s * 0.2, 0, s * 0.2 * hi[1]), (0, 0, 0, 1)))
        for me in flat:
            me.transform(m)
            zs = [v.co.z for v in me.vertices]
            me.transform(Matrix.Diagonal((1, 1, 0.012 / max(max(zs) - min(zs), 1e-6), 1)) @ T(0, 0, -min(zs)))
            MARK.append(smooth(me))
    return [me.copy() for me in MARK]


def slashes(x0, y0, x1, y1, n, z, rnd, clear=()):
    out = []
    for _ in range(n):
        ln = rnd.choice((4, 8, 12, 20))
        cx, cy, d = rnd.uniform(x0, x1), rnd.uniform(y0, y1), Vector((0.80, -0.60)) * ln / 2
        e = ((cx - d.x, cy - d.y), (cx + d.x, cy + d.y))
        if all(x0 < q[0] < x1 and y0 < q[1] < y1 for q in e) and not any(a - 2 < cx < c + 2 and b - 2 < cy < f + 2 for a, b, c, f in clear):
            out.append(ribbons([[Vector(e[0]), Vector(e[1])]], rnd.choice((0.4, 0.6, 1.2)), z, z + 0.03 + 0.0015 * len(out)))      # each a hair higher, so overlaps stay clean
    return out


ARM = [(-121, -0.5), (-98, -0.5), (-72.5, 19.5), (-72.5, 103.5), (-110, 149), (-121, 149)]
COVERS = {"m2_cover_top": (-68, -18, 36, 5.5), "m2_cover_mid": (-48, -60, 92, -35.5), "chipset_cover": (22, -142.5, 92, -77.5)}


def heatsinks():
    out, rnd = [], random.Random(7)
    H = "HW_Heatsink"
    # rear armour with cooling fins and the MindPROS mark
    out.append(("vrm_left", H, plate(ARM, 3.0, 18.0, bevel=1.4, res=3)))
    for k in range(9):
        y = 9.5 + k * 8.5 + 3.0
        out.append(("vrm_left", H, box(-74.0, y, 3.0, -64.5, y + 4.5, 16.5, 0.5)))
        out.append(("vrm_left", "HW_Heatsink_Cut", box(-66.0, y + 0.5, 16.49, -64.9, y + 4.0, 16.52)))
    out.append(("vrm_left", H, box(-75.0, 8.0, 3.0, -64.6, 90.0, 6.0, 0.5)))
    keep = [(-111, 44, -82, 97)]
    out += [("vrm_left", "HW_Slash", me) for me in slashes(-119, 2, -78, 40, 34, 18.0, rnd) + slashes(-119, 100, -92, 145, 34, 18.0, rnd)]
    out += [("vrm_left", "HW_Mark", moved(me, T(-97.0, 70.5, 18.0) @ Matrix.Diagonal((46, 46, 1, 1)))) for me in mark_meshes()]
    out += [("vrm_left", "HW_Thermal", box(-73.5, 20, 2.0, -66.5, 88, 3.2, 0.2))]
    # upper heatsink: stacked fins under a cap plate
    for k in range(12):
        y = 121.0 + k * 2.4
        out.append(("vrm_top", H, box(-64.5, y, 4.0, 26, y + 1.15, 14.6, 0.2, 1)))
    out += [("vrm_top", H, box(-64.5, 121.0, 2.6, 26, 148.6, 5.2, 0.4)), ("vrm_top", H, plate(crect(-64.0, 121.0, 24.0, 150.0, 4), 14.5, 18.5, bevel=0.8, res=2))]
    out += [("vrm_top", "HW_Slash", me) for me in slashes(-62, 123, -37, 148.5, 22, 18.5, rnd) + slashes(4, 123, 23, 148.5, 18, 18.5, rnd)]
    out.append(("vrm_top", "HW_Slash", text("MINDPROS", 6.2, -16.0, 135.0, 18.5, t=0.03)))


    # heat pipe between the two
    out.append(("heat_pipe", "HW_Copper", tube([(-69.5, 60, 9), (-69.5, 100, 9), (-69.0, 112, 9.4), (-62.0, 118.6, 10), (-52, 119.0, 10), (-6, 119.0, 10)], 2.6, 6, 14)))
    # flat covers with bright cut edges
    for name, (x0, y0, x1, y1) in COVERS.items():
        out.append((name, H, plate(crect(x0, y0, x1, y1, 4), 3.6, 9.0, bevel=0.9, res=2)))
        edge = crect(x0 + 1.0, y0 + 1.0, x1 - 1.0, y1 - 1.0, 3.6)
        out.append((name, "HW_Heatsink_Cut", ribbons([[Vector(p) for p in edge + edge[:1]]], 0.22, 9.0, 9.02)))
        my = (y0 + y1) / 2
        words = {"m2_cover_top": ("M.2_1", 3.4, x1 - 20), "m2_cover_mid": ("M.2_2", 3.4, x1 - 20), "chipset_cover": ("MINDPROS", 6.0, (x0 + x1) / 2)}[name]
        out.append((name, "HW_Slash", text(words[0], words[1], words[2], my, 9.0, t=0.03)))
        w = len(words[0]) * words[1] * 0.36
        out += [(name, "HW_Slash", me) for me in slashes(x0 + 10, y0 + 2, x1 - 10, y1 - 2, 26, 9.0, rnd, [(words[2] - w, my - 4, words[2] + w, my + 4)])]
        for xs in (x0 + 6, x1 - 6):
            out.append((name, "HW_Hole", cyl(xs, my, 3.4, 8.9, 9.012, 40)))
            out += [(name, m, moved(me, T(xs, my, 8.6))) for _, m, me in screw(2.6, 1.2)]
    return out


# ------------------------------------------------------------------ preview light, floor and cameras (not part of the asset)
def studio(size, views, floor=0.0, target=(0, 0, 0), fit=(), extra=()):
    """size: largest dimension in mm; views: {name: (camera, target, lens, f-stop[, up])} in mm."""
    s, sc = size / 120.0, bpy.context.scene
    pv = D.collections.new("PREVIEW_ONLY")
    sc.collection.children.link(pv)
    t = Vector(target)
    for n, at, sx, sy, w, c in (("KEY", (-330, -60, 300), 260, 180, 5.0, (1, 0.97, 0.93)), ("RIM", (190, 300, 90), 60, 330, 3.4, (0.20, 0.46, 1)), ("FILL", (260, -170, 240), 260, 260, 2.0, (0.85, 0.92, 1)),
                                ("FRONT", (-60, -330, 130), 300, 40, 0.8, (1, 1, 1)), *extra):
        li = D.lights.new("LGT_" + n, "AREA")
        li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", sx * s / 1000, sy * s / 1000, w * s * s, c
        ob = O.new(li.name, li)
        pv.objects.link(ob)
        ob.location = (t + Vector(at) * s) * 0.001
        ob.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
    if floor is not None:
        mat("HW_Preview_Floor", (0.0040, 0.0043, 0.0050), 0.42, spec=0.22)
        me = moved(box(-20 * size, -20 * size, floor - 2, 20 * size, 20 * size, floor), MM)
        me.materials.append(M["HW_Preview_Floor"])
        pv.objects.link(O.new("PREVIEW_floor", me))
    for n, (at, to, lens, f, *up) in views.items():
        cd = D.cameras.new("CAM_" + n)
        cd.lens, cd.clip_start, cd.clip_end = lens, 0.002, 50
        cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector(to) - Vector(at)).length * 0.001, f * max(1.0, 260 / size)
        ob = O.new("CAM_" + n, cd)
        pv.objects.link(ob)
        ob.location = Vector(at) * 0.001
        ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        if up:                                                  # picture upright along this direction instead of z
            back = (Vector(at) - Vector(to)).normalized()
            right = Vector(up[0]).cross(back).normalized()
            ob.rotation_euler = Matrix((right, back.cross(right), back)).transposed().to_euler()
        if n in ("hero", "top", "back") and fit:                # whole asset in the picture with a margin
            sc.render.resolution_x, sc.render.resolution_y = 1600, 900
            bpy.context.view_layer.update()
            c = sum(fit, Vector()) / len(fit)
            loc, _ = ob.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [x for p in fit for x in c + (p - c) * 1.10])
            ob.location = loc
            cd.dof.focus_distance = (c - loc).length
    sc.camera = O["CAM_" + next(iter(views))]
    sc.world = D.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.024, 0.03, 1)
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.render.engine, sc.render.resolution_x, sc.render.resolution_y = "CYCLES", 1600, 900
    sc.cycles.samples, sc.cycles.use_denoising = 96, True
