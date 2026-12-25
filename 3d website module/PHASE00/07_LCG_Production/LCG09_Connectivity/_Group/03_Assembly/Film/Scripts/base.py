"""LCG09 film: shared base on top of the LCG03 film kit (studio, materials, shapes). Real keyboard v003, Sculta parts, particles, one camera.
Every pose is worked out from the story time T alone (0 to 66 s), so any picture can be drawn by itself."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ASM = HERE.parent
sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts")
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import kit as K
from kit import MM, M, box_me, card, clamp, cyl_me, empty, flash, glow, hide, join, key, mat, mesh, mix, obj, prism_me, put, rr, run, sheet_me, show, ss, studio, text, text_me, tint, track, tube, wire

FPS = 15
ICE, BLUE, WARM = (.5, .76, 1), (.16, .42, 1), (1, .62, .3)


class Objects:      # bpy.data.objects, looked up afresh: a new file makes the old list invalid
    __iter__ = lambda s: iter(bpy.data.objects)
    __getitem__ = lambda s, k: bpy.data.objects[k]
    remove = lambda s, o: bpy.data.objects.remove(o)


O = Objects()
CAPS = {"SPACE": (-83.3, -52.3), "F1": (-181.0, 47.4), "F2": (-161.9, 47.4), "F3": (-142.9, 47.4), "F4": (-123.8, 47.4), "NUM1": (147.6, -33.3), "NUM2": (166.7, -33.3), "NUM3": (185.7, -33.3), "NUM4": (147.6, -14.3), "NUMPLUS": (204.8, -4.8), "ENTER": (50.0, -14.3)}


def around(aim, dist, az, el):
    a, e = math.radians(az), math.radians(el)
    return (aim[0] + dist * math.cos(e) * math.sin(a), aim[1] - dist * math.cos(e) * math.cos(a), aim[2] + dist * math.sin(e))


# K-CAM-00: position, aim, vertical angle, f-stop, sideways and upward shift
HOME_AIM = (0, 0, 24)
HOME = (*around(HOME_AIM, 800, -15, 40), *HOME_AIM, 23.9, 11, 0, .083)


def cam(t, aim, dist, az, el, fov=20, f=5.6, sx=-.16, sy=0.):
    return (t, *around(aim, dist, az, el), *aim, fov, f, sx, sy)


def home(t):
    return (t, *HOME)


def camera(keys):
    path = track(keys)

    def pose(T, base=Vector((0, 0, 0)), c=None):
        v = path(T)
        c = c or bpy.context.scene.camera
        p, q = Vector(v[0:3]) * MM + base, Vector(v[3:6]) * MM + base
        c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
        d = c.data
        d.sensor_width, d.sensor_fit = 36, "HORIZONTAL"
        d.angle = 2 * math.atan(math.tan(math.radians(v[6]) / 2) * 16 / 9)
        d.shift_x, d.shift_y = v[8], v[9]
        d.dof.focus_distance, d.dof.aperture_fstop = (q - p).length, v[7]
    pose.path = path
    return pose


def no_floor(lights, share=.03):
    """The studio lights draw the subject; the desk under it stays nearly black."""
    c = bpy.data.collections.get("dark_floor")
    if not c:
        c = bpy.data.collections.new("dark_floor")
        c.objects.link(O["floor"])
        c.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for o in lights:
        o.light_linking.receiver_collection = c
    return lights


# ---------------------------------------------------------------- surfaces of the Sculta parts
def surface(k):
    if k == "CLEAR":
        return mat("F9_clear", (.8, .9, 1), .12, 0, 0, 0, trans=.92)
    if k == "RED":
        return mat("F9_red", (.36, .012, .01), .34, 0, .06, .05, coat=.3)
    if k == "RUBBER":
        return M("rubber")
    if k == "SKIN":
        return mat("F9_skin", (.5, .33, .16), .3, 1, .06, .05)
    if k in ("SCALE", "INK"):
        return M("ink")
    if k in ("LIGHT", "SIGNAL", "SCREEN", "LINE"):
        return glow("F9_glow", 5)
    return {"METAL": M("alu"), "STONE": M("alu"), "DARK": M("graphite"), "BLACK": M("shell"), "COPPER": M("copper"), "PAPER": M("paper"), "FIGURE": M("alu"), "GLASS": M("glass"), "LEAF": M("alu")}[k]


_lib = {}


def library(file, scale):
    """name__surface -> mesh, in metres."""
    if file not in _lib:
        before = set(O)
        bpy.ops.import_scene.gltf(filepath=str(ASM / "Sculta" / "Exports" / file))
        bpy.context.view_layer.update()
        d = {}
        for o in [o for o in O if o not in before]:
            if o.type == "MESH":
                me = o.data.copy()
                me.transform(Matrix.Scale(scale, 4) @ o.matrix_world)
                nm = next((q.name for q in (o, o.parent) if q and "__" in q.name), o.data.name)
                d[nm.split(".")[0].split("/")[-1]] = me
        for o in [o for o in O if o not in before]:
            O.remove(o)
        _lib[file] = d
    return _lib[file]


def part(name, parent=None, at=(0, 0, 0), turn=(0, 0, 0), old=False, size=1., skin=None):
    """One thing from the Sculta sets: an empty with one mesh per surface. old: the KEY-02 set, one key pitch = `size` mm."""
    lib = library("KEY-02_parts_v002.glb", MM) if old else library("KEY-03_film_v001.glb", 1.)
    e = empty(name, parent, at, turn)
    e.scale = (size,) * 3
    hits = [k for k in lib if k.split("__")[0] == name]
    assert hits, (name, sorted(lib)[:80])
    for k in hits:
        me = lib[k]
        s = k.split("__")[1].upper()
        if not me.get("done"):
            me.materials.clear()
            me.materials.append((skin or {}).get(s) or surface(s))
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(32))
            me["done"] = 1
        o = obj(k, me, None, e)
        if not (skin or {}).get(s):
            b = o.modifiers.new("b", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = (.06 if not old else .004) * MM / (1 if not old else MM), 2, "ANGLE", math.radians(40)
        if s in ("LIGHT", "SIGNAL", "SCREEN", "LINE"):
            tint(o, ICE, 0)
    return e


def lamp_of(e, k, rgb=None):
    for c in e.children:
        if any(s in c.name for s in ("LIGHT", "SIGNAL", "SCREEN", "LINE", "__light", "__signal", "__screen", "__line")):
            c.color = (*(rgb or tuple(c.color)[:3]), k)


def grow(e, k, depth):
    """Rises out of the surface below it. k 0..1; hidden at 0."""
    hide(e, k < .01)
    e.location.z = -depth * MM * (1 - k)


# ---------------------------------------------------------------- particles
class Dust:
    """Glowing points. each frame: set(list of (x, y, z in mm, radius in mm, brightness))."""

    def __init__(self, name, rgb=ICE, strength=14):
        me = bpy.data.meshes.new(name)
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        N, L = m.node_tree.nodes, m.node_tree.links
        N.clear()
        e, a, x, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeAttribute"), N.new("ShaderNodeMath"), N.new("ShaderNodeOutputMaterial")
        a.attribute_name, x.operation = "k", "MULTIPLY"
        x.inputs[1].default_value, e.inputs[0].default_value = strength, (*rgb, 1)
        L.new(a.outputs["Fac"], x.inputs[0])
        L.new(x.outputs[0], e.inputs[1])
        L.new(e.outputs[0], out.inputs[0])
        g = bpy.data.node_groups.new(name, "GeometryNodeTree")
        g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
        g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        i, o, p, r, s = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodeInputNamedAttribute", "GeometryNodeSetMaterial"))
        r.data_type, r.inputs[0].default_value, s.inputs["Material"].default_value = "FLOAT", "rad", m
        g.links.new(i.outputs[0], p.inputs[0])
        g.links.new(r.outputs[0], p.inputs["Radius"])
        g.links.new(p.outputs[0], s.inputs[0])
        g.links.new(s.outputs[0], o.inputs[0])
        self.o.modifiers.new("p", "NODES").node_group = g

    def set(self, pts):
        me = self.o.data
        me.clear_geometry()
        pts = [p for p in pts if p[4] > .01 and p[3] > .001]
        self.o.hide_render = not pts
        if not pts:
            return
        a = np.array(pts, dtype=np.float32)
        me.vertices.add(len(a))
        me.vertices.foreach_set("co", (a[:, :3] * MM).ravel())
        for n, v in (("rad", a[:, 3] * MM), ("k", a[:, 4])):
            t = me.attributes.get(n) or me.attributes.new(n, "FLOAT", "POINT")
            t.data.foreach_set("value", v)
        me.update()


def stream(T, t0, dur, a, b, seed, n=26, r=.35, lift=60, spread=9, k=1.):
    """Particles that leave a at t0 and arrive at b by t0 + dur, a loose comet on an arc."""
    if T < t0 or T > t0 + dur + .35:
        return []
    R = random.Random(seed)
    out = []
    for i in range(n):
        late, w, s = R.random() * .42, [R.gauss(0, 1) for _ in range(3)], .5 + R.random()
        u = (T - t0) / dur - late
        if u <= 0:
            continue
        v = clamp(u / .58)
        e = v * v * (3 - 2 * v)
        fade = 1 - ss(.9, 1.25, u / .58)
        q = spread * math.sin(math.pi * e) * .6
        arc = lift * math.sin(math.pi * e)
        p = [mix(a[j], b[j], e) + w[j] * q for j in range(3)]
        out.append((p[0], p[1], p[2] + arc, r * s * (1 - .45 * e), k * fade * ss(0, .12, u)))
    return out


def burst(T, t0, at, w, d, seed, n=22, r=.22, k=1.):
    """Fine sparks out of the seam round a key."""
    x = T - t0
    if x < 0 or x > .5:
        return []
    R = random.Random(seed)
    out = []
    for _ in range(n):
        side, u = R.randrange(4), R.random() - .5
        px, py = ((u * w, -d / 2), (u * w, d / 2), (-w / 2, u * d), (w / 2, u * d))[side]
        ox, oy = ((0, -1), (0, 1), (-1, 0), (1, 0))[side]
        v, h = 14 + 30 * R.random(), 26 + 60 * R.random()
        out.append((at[0] + px + ox * v * x, at[1] + py + oy * v * x, at[2] + h * x - 95 * x * x, r * (.5 + R.random()), k * (1 - x / .5) ** 1.5))
    return out


# ---------------------------------------------------------------- the real keyboard
def keyboard():
    with bpy.data.libraries.load(str(ASM / "LCG09_keyboard_v003.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    rest = {o.name[15:]: o.matrix_basis.copy() for o in O if o.name.startswith("AST_006_Keycap_")}
    lit = {}
    g = glow("F9_label", 4)
    for k in ("SPACE", "F1", "F2", "F3", "F4", "ENTER", "NUM1", "NUM2", "NUM3", "NUM4", "NUMPLUS"):
        cap = O["AST_006_Keycap_" + k]
        lab = [c for c in cap.children if "Symbol" in c.name or "Legend" in c.name]
        for c in lab:
            c.data = c.data.copy()
            c.data.materials.clear()
            c.data.materials.append(g)
        b = [cap.matrix_world @ Vector(c) for c in cap.bound_box]
        w, d = [(max(v[i] for v in b) - min(v[i] for v in b)) / MM for i in range(2)]
        x, y = CAPS[k]
        z = min(v.z for v in b) / MM
        pad = obj("pad_" + k, box_me(w + .3, d + .3, .5, glow("F9_pad", 5), .1), None, None, (x, y, z - 1.1), (5, 0, 0))
        tint(pad, BLUE, 0)
        lit[k] = (lab, pad)
    for m in bpy.data.materials:         # the desk's plain surfaces get the fine wear of the studio
        if m.name.startswith("MP_Key_White"):
            m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .12
    return rest, lit


def shine(lit, k, v, rgb=ICE):
    lab, pad = lit[k]
    for c in lab:
        c.color = (*rgb, v)
    show(pad, v * .55, (.2, .48, 1))


def press(rest, k, mm):
    O["AST_006_Keycap_" + k].matrix_basis = rest[k] @ Matrix.Translation((0, 0, -mm * MM))


# ---------------------------------------------------------------- a circuit board with real relief
def board(w, d, seed=3, at=(0, 0, 0), traces=70, keep=None, parts=46):
    R = random.Random(seed)
    e = empty("board", None, at)
    obj("pcb", prism_me(rr(w, d, 2), 1.6, M("pcb"), .2, z0=-1.6), None, e)
    tr = mat("F9_trace", (.012, .07, .085), .45, .55, .05, .03)
    bits = []
    for i in range(traces):
        x, y = (R.random() - .5) * w * .96, (R.random() - .5) * d * .96
        pts, a = [(x, y)], R.randrange(8)
        for _ in range(R.randrange(2, 6)):
            L = R.choice((4, 7, 11, 18, 26))
            a = (a + R.choice((-1, 0, 1))) % 8
            x, y = clamp(x + L * math.cos(a * math.pi / 4), -w * .485, w * .485), clamp(y + L * math.sin(a * math.pi / 4), -d * .485, d * .485)
            pts.append((x, y))
        for s in range(R.choice((1, 1, 2, 3))):
            o = wire("tr", [(p[0] + s * .62, p[1] + s * .25, .02) for p in pts], .16, tr, e)
            o.scale.z = .35
        bits.append((cyl_me(.5, .1, M("copper"), 20, 0), (pts[0][0], pts[0][1], 0)))
        bits.append((cyl_me(.5, .1, M("copper"), 20, 0), (pts[-1][0], pts[-1][1], 0)))
    for i in range(parts):
        x, y = (R.random() - .5) * w * .94, (R.random() - .5) * d * .94
        if keep and keep(x, y):
            continue
        t = R.choice((0, 90))
        kind = R.random()
        if kind < .7:
            bits += [(box_me(1.7, .95, .7, M("shell"), .1), (x, y, 0), t), (box_me(2.2, 1.0, .5, M("steel"), .1), (x, y, 0), t)]
        elif kind < .9:
            bits.append((box_me(4.6, 3.6, 1.2, M("black"), .15), (x, y, .1), t))
            bits += [(box_me(.35, 5.0, .3, M("steel"), .05), (x + (j - 1.5) * 1.1, y, 0), 0) for j in range(4)] if t == 0 else []
        else:
            bits.append((cyl_me(1.8, 3.2, M("alu"), 32), (x, y, 0)))
    join("smd", bits, e)
    return e
