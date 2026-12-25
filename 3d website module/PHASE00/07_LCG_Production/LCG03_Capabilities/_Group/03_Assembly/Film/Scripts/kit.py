"""LCG03 + LCG04 film: shared kit. Real parts, printed words, one dark studio with light cards (the look of LCG01).
Lengths are millimetres in every call; the scene is in metres, +Z up. Approved files are only linked, never written.
A scene is a function that builds its things and returns pose(t), t in seconds since the shot began."""
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parents[1]
ART = HERE / "Art"
LIB = Path(r"F:\mindpros\03_Asset_Library")
HW = LIB / "03_Internal_Hardware"
STORY = json.loads((HERE / "story.json").read_text())
FPS = 12
MM = .001
COOL, AMBER, MINT, WHITE, COPPER = (.32, .62, 1), (1, .42, .06), (.12, 1, .5), (1, .97, .93), (1, .42, .16)
S = None
ANCHORS = None      # points for the overview buttons, set by a scene


# ---------------------------------------------------------------- time, as in clock.js
def clamp(x, a=0., b=1.):
    return min(b, max(a, x))


def mix(a, b, k):
    return a + (b - a) * k


def ss(a, b, x):
    v = clamp((x - a) / (b - a))
    return v * v * (3 - 2 * v)


def key(t, *k):
    """Smooth path through (time, value) keys; still at every key. Values may be tuples."""
    if t <= k[0][0]:
        return k[0][1]
    for (a, p), (b, q) in zip(k, k[1:]):
        if t < b:
            x = (t - a) / (b - a)
            x = x * x * x * (x * (6 * x - 15) + 10)
            return tuple(mix(u, v, x) for u, v in zip(p, q)) if isinstance(p, tuple) else mix(p, q, x)
    return k[-1][1]


def track(keys):
    """Smooth path through [time, *values] that keeps moving through its keys and never overshoots (clock.js)."""
    n, w = len(keys) - 1, len(keys[0])
    step = [b[0] - a[0] for a, b in zip(keys, keys[1:])]
    m = [[0] * (w - 1) for _ in keys]
    for i in range(1, n):
        for j in range(1, w):
            a, b = (keys[i][j] - keys[i - 1][j]) / step[i - 1], (keys[i + 1][j] - keys[i][j]) / step[i]
            if a * b > 0:
                w1, w2 = 2 * step[i] + step[i - 1], step[i] + 2 * step[i - 1]
                m[i][j - 1] = (w1 + w2) / (w1 / a + w2 / b)

    def at(t):
        t = clamp(t, keys[0][0], keys[-1][0])
        i = 0
        while i < n - 1 and t > keys[i + 1][0]:
            i += 1
        h = step[i]
        s = (t - keys[i][0]) / h
        a, b = s * s, s * s * s
        return [(2 * b - 3 * a + 1) * keys[i][j + 1] + (b - 2 * a + s) * h * m[i][j] + (3 * a - 2 * b) * keys[i + 1][j + 1] + (b - a) * h * m[i + 1][j] for j in range(w - 1)]
    return at


def flash(at, t, long=.5):
    return 0 if t < at else math.exp(-(t - at) * 3 / long)


# ---------------------------------------------------------------- materials
MATS = {}


def mat(name, rgb=(.5, .5, .5), rough=.4, metal=0, wear=.06, bump=.06, coat=0, grain=1., alpha=1, trans=0, emit=0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    for k, v in (("Base Color", (*rgb, 1)), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Coat Roughness", .08), ("Alpha", alpha), ("Transmission Weight", trans)):
        b.inputs[k].default_value = v
    if emit:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*rgb, 1), emit
    if wear or bump:
        co = N.new("ShaderNodeTexCoord")
        big, fine = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexNoise")
        big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 60 * grain, 6
        fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 1600 * grain, 2
        for n in (big, fine):
            L.new(co.outputs["Object"], n.inputs["Vector"])
        r = N.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(.03, rough - wear * .45), min(1, rough + wear * .45)
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = .3, .7
        L.new(big.outputs["Fac"], r.inputs["Value"])
        L.new(r.outputs[0], b.inputs["Roughness"])
        if bump:
            u = N.new("ShaderNodeBump")
            u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, .00004
            L.new(fine.outputs["Fac"], u.inputs["Height"])
            L.new(u.outputs[0], b.inputs["Normal"])
    MATS[name] = m
    return m


def M(k):
    """The palette: few materials, all of them things people know."""
    T = {"black": ((.012, .013, .015), .42, 0, .08, .25), "shell": ((.03, .032, .037), .36, .7, .06, .12), "steel": ((.48, .5, .53), .28, 1, .06, .05), "dark_steel": ((.13, .14, .155), .34, 1, .07, .08),
         "alu": ((.62, .64, .67), .3, 1, .05, .16), "graphite": ((.075, .08, .09), .38, .85, .06, .16), "white": ((.72, .73, .74), .42, 0, .05, .08), "copper": ((.86, .37, .17), .26, 1, .07, .04), "gold": ((.85, .6, .25), .25, 1, .06, .03),
         "matte": ((.014, .015, .018), .7, 0, .04, .1), "rubber": ((.014, .014, .015), .75, 0, .06, .3), "pcb": ((.003, .022, .03), .72, 0, .05, .06), "glass": ((.9, .95, 1), .04, 0, 0, 0), "ink": ((.86, .9, .95), .55, 0, 0, 0), "ink_dark": ((.02, .022, .026), .6, 0, 0, 0),
         "blue": ((.03, .14, .42), .38, 0, .05, .08), "paper": ((.8, .79, .76), .72, 0, .04, .2), "floor": ((.007, .008, .01), .24, 0, .05, .015), "cable": ((.016, .017, .02), .6, 0, .05, .5), "cable_blue": ((.03, .16, .45), .5, 0, .05, .4), "cable_amber": ((.75, .28, .03), .5, 0, .05, .4)}[k]
    if k == "glass":
        return mat("F_glass", (.9, .95, 1), .03, 0, 0, 0, trans=1)
    return mat("F_" + k, *T, coat=.15 if k == "pcb" else 0, emit=.32 if k == "ink" else 0)


def glow(name="F_glow", strength=3.):
    """Light whose colour and strength come from the object: o.color = (r, g, b, k)."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, i, x = N["Principled BSDF"], N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeMath")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.03, .035, .04, 1), .3
    x.operation = "MULTIPLY"
    x.inputs[1].default_value = strength
    L.new(i.outputs["Alpha"], x.inputs[0])
    L.new(x.outputs[0], b.inputs["Emission Strength"])
    L.new(i.outputs["Color"], b.inputs["Emission Color"])
    MATS[name] = m
    return m


def picture(file, emit=0., rough=.6):
    """A printed or lit surface from Art/. A lit one follows o.color[3]."""
    name = f"F_pic_{file}_{emit}"
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b, t = N["Principled BSDF"], N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(ART / f"{file}.png"), check_existing=True)
    t.interpolation = "Cubic"
    b.inputs["Roughness"].default_value = rough
    if emit:
        i, x = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeMath")
        x.operation = "MULTIPLY"
        x.inputs[1].default_value = emit
        L.new(i.outputs["Alpha"], x.inputs[0])
        L.new(x.outputs[0], b.inputs["Emission Strength"])
        L.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Base Color"].default_value = (.004, .005, .006, 1)
        b.inputs["Roughness"].default_value = .12
    else:
        L.new(t.outputs["Color"], b.inputs["Base Color"])
    MATS[name] = m
    return m


# ---------------------------------------------------------------- shapes (origin at the bottom centre unless told otherwise)
def obj(name, me, m=None, parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    if m and me is not None and not me.materials:
        me.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    o.location = Vector(at) * MM
    o.rotation_euler = [math.radians(v) for v in turn]
    o.parent = parent
    return o


def empty(name, parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
    return obj(name, None, None, parent, at, turn)


def mesh(bm, m, smooth=True):
    me = bpy.data.meshes.new("m")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(35))
    return me


def box_me(w, d, h, m, bev=.6, seg=3, z0=0, at=(0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w + at[0], v.co.y * d + at[1], (v.co.z + .5) * h + z0)) * MM
    if bev:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, w * .45, d * .45, h * .45) * MM, segments=seg, profile=.5, affect="EDGES")
    return mesh(bm, m)


def prism_me(loop, h, m, bev=.4, z0=0, holes=()):
    """Plate from an outline in mm, with holes, by a filled curve."""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", max(0, h / 2 - bev) * MM, bev * MM, 2
    for ring in (loop, *holes):
        s = cu.splines.new("POLY")
        s.points.add(len(ring) - 1)
        for p, (x, y) in zip(s.points, ring):
            p.co = (x * MM, y * MM, 0, 1)
        s.use_cyclic_u = True
    t = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.transform(Matrix.Translation((0, 0, (z0 + h / 2) * MM)))
    me.materials.clear()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
    return me


def rr(w, d, r, x=0, y=0, k=6):
    return [(x + sx * (w / 2 - r) + r * math.cos(a + i * math.pi / 2 / k), y + sy * (d / 2 - r) + r * math.sin(a + i * math.pi / 2 / k))
            for sx, sy, a in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 3 * math.pi / 2)) for i in range(k + 1)]


def cyl_me(r, h, m, seg=48, bev=.3, z0=0, at=(0, 0), axis="z"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * MM, radius2=r * MM, depth=h * MM)
    if bev:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7], offset=min(bev, r * .4, h * .4) * MM, segments=2, affect="EDGES")
    T = Matrix.Translation(Vector((at[0], at[1], z0 + h / 2)) * MM)
    if axis != "z":
        T = Matrix.Rotation(math.pi / 2, 4, "X" if axis == "y" else "Y") @ T
    bm.transform(T)
    return mesh(bm, m)


def join(name, parts, parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
    """parts: (mesh, (x, y, z)[, turn z]). One mesh, all materials kept."""
    bm, mats = bmesh.new(), []
    for p in parts:
        me, off, tz = (*p, 0)[:3] if isinstance(p, tuple) else (p, (0, 0, 0), 0)
        c = me.copy()
        c.transform(Matrix.Translation(Vector(off) * MM) @ Matrix.Rotation(math.radians(tz), 4, "Z"))
        n = len(bm.faces)
        bm.from_mesh(c)
        bm.faces.ensure_lookup_table()
        ids = [mats.index(m) if m in mats else (mats.append(m) or len(mats) - 1) for m in me.materials]
        for f in bm.faces[n:]:
            f.material_index = ids[f.material_index] if ids else 0
        bpy.data.meshes.remove(c)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    out.set_sharp_from_angle(angle=math.radians(35))
    return obj(name, out, None, parent, at, turn)


FONT = None


def text_me(s, size, m, bold=True, align="CENTER", thick=.04):
    global FONT
    FONT = FONT or {b: bpy.data.fonts.load(rf"C:\Windows\Fonts\{f}") for b, f in ((True, "seguisb.ttf"), (False, "segoeui.ttf"))}
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.font, cu.align_x, cu.align_y, cu.extrude, cu.space_character = s, size * MM, FONT[bold], align, "CENTER", thick * MM, 1.06
    t = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.materials.clear()
    me.materials.append(m)
    return me


def text(s, size, m=None, parent=None, at=(0, 0, 0), turn=(0, 0, 0), **k):
    return obj("txt_" + s[:12], text_me(s, size, m or M("ink"), **k), None, parent, at, turn)


def sheet_me(w, h, m, curl=0.):
    """A printed sheet, lying on z = 0, picture upright seen from -y. curl lifts the far corners a little."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    k = 12 if curl else 1
    g = [[bm.verts.new(((i / k - .5) * w * MM, (j / k - .5) * h * MM, curl * MM * ((2 * i / k - 1) ** 2 * .5 + (j / k) ** 3))) for i in range(k + 1)] for j in range(k + 1)]
    for j in range(k):
        for i in range(k):
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                l[uv].uv = (u / k, v / k)
    return mesh(bm, m)


def tube(name, pts, r, m, parent=None, res=10):
    """Cable or light line through points in mm. o.data.bevel_factor_end draws it."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", r * MM, 3, res, True
    s = cu.splines.new("BEZIER" if len(pts) > 2 else "POLY")
    if len(pts) > 2:
        s.bezier_points.add(len(pts) - 1)
        for b, p in zip(s.bezier_points, pts):
            b.co = Vector(p) * MM
            b.handle_left_type = b.handle_right_type = "AUTO"
    else:
        s.points.add(1)
        for b, p in zip(s.points, pts):
            b.co = (*(Vector(p) * MM), 1)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def wire(name, pts, r, m, parent=None):
    """Line with square corners, for tracks and light on a flat surface."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r * MM, 2
    s = cu.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for b, p in zip(s.points, pts):
        b.co = (*(Vector(p) * MM), 1)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def run(o, head, tail=0., k=1., rgb=None):
    """Draws the part of a line between tail and head (0 to 1) with strength k."""
    c = o.data
    c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = "SPLINE"
    c.bevel_factor_start, c.bevel_factor_end = clamp(tail), max(clamp(head), clamp(tail) + 1e-4)
    show(o, k if head > .002 and tail < .998 else 0, rgb)


def show(o, k, rgb=None):
    o.color = (*(rgb or tuple(o.color)[:3]), k)
    o.hide_render = k < .004


def tint(o, rgb, k=1.):
    o.color = (*rgb, k)
    return o


def dup(o, parent=None, at=None):
    """A second one of the same thing, with everything that hangs on it."""
    c = o.copy()
    bpy.context.scene.collection.objects.link(c)
    c.parent = parent
    for ch in o.children:
        dup(ch, c)
    if at:
        c.location = Vector(at) * MM
    return c


def put(o, at=None, turn=None):
    if at is not None:
        o.location = Vector(at) * MM
    if turn is not None:
        o.rotation_euler = [math.radians(v) for v in turn]


def hide(o, h=True):
    o.hide_render = h
    for c in o.children_recursive:
        c.hide_render = h


# ---------------------------------------------------------------- real hardware, linked
def hardware(rel, prefix, at=(0, 0, 0), only=None):
    """name -> (local object on the linked mesh, rest matrix)."""
    with bpy.data.libraries.load(str(HW / rel), link=True) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(prefix)]
    P, obs = {}, [o for o in dst.objects if o]
    for o in obs:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in obs:
        if o.type != "EMPTY" and (not only or any(k in o.name for k in only)):
            c = o.copy()
            c.parent = None
            c.matrix_world = Matrix.Translation(Vector(at) * MM) @ o.matrix_world
            bpy.context.scene.collection.objects.link(c)
            P[o.name] = (c, c.matrix_world.copy())
    for o in obs:
        bpy.context.scene.collection.objects.unlink(o)
    return P


def hang(P, name, at=(0, 0, 0), pick=None):
    """Hangs hardware parts on one empty, so that they move together."""
    e = empty(name, at=at)
    bpy.context.view_layer.update()
    for n, (o, rest) in P.items():
        if not pick or pick(n):
            o.parent, o.matrix_parent_inverse = e, Matrix()
            o.matrix_basis = rest
    return e


# ---------------------------------------------------------------- studio
def studio(floor=True, sky=.004):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    global FONT
    FONT = None
    S = bpy.context.scene
    w = bpy.data.worlds.new("Black")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (sky * .7, sky * .85, sky * 1.2, 1)
    S.world = w
    if floor:
        obj("floor", box_me(9000, 9000, 20, M("floor"), 0, z0=-20))
    cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.clip_start, cam.data.clip_end, cam.data.dof.use_dof = .002, 60, True


def card(pos, aim, size, watts, rgb=WHITE, name="card"):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", size[0] * MM, size[1] * MM, watts, rgb
    o = bpy.data.objects.new(name, d)
    p, q = Vector(pos) * MM, Vector(aim) * MM
    o.location, o.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    return o


def three(c, size, k=1., cool=(.62, .8, 1)):
    """Key from the front left, long rim from behind, cool side: scaled to a subject of `size` mm around c."""
    x, y, z = c
    a = (size / 400) ** 2 * k
    s = size
    return [card((x - 1.1 * s, y - 1.0 * s, z + 1.3 * s), c, (.5 * s, 1.3 * s), 5.5 * a),
            card((x + .3 * s, y + 1.4 * s, z + .95 * s), c, (1.7 * s, .22 * s), 6.5 * a, cool),
            card((x + 1.5 * s, y - .3 * s, z + .5 * s), c, (.16 * s, 1.5 * s), 3.2 * a, cool),
            card((x - .1 * s, y + .1 * s, z + 2.0 * s), c, (1.2 * s, .5 * s), 2.0 * a)]


def camera(keys, shift=-.15):
    """keys: (t, position, target, vertical view angle, f-stop[, focus point]). Subject right of the text, as in camera.js."""
    path = track([(k[0], *k[1], *k[2], k[3], k[4], *(k[5] if len(k) > 5 else k[2])) for k in keys])

    def pose(t):
        v = path(t)
        c = S.camera
        p, q = Vector(v[0:3]) * MM, Vector(v[3:6]) * MM
        far = (q - p).length
        sway = lambda a, b: (math.sin(t * a) + math.sin(t * a * 1.7 + b)) * .0012 * far
        p = p + Vector((sway(.7, 1), 0, sway(.9, 2)))
        c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
        c.data.sensor_width = 36
        c.data.angle = 2 * math.atan(math.tan(math.radians(v[6]) / 2) * 16 / 9)
        c.data.shift_x = shift
        c.data.dof.focus_distance = max(.02, (Vector(v[8:11]) * MM - p).dot((q - p).normalized()))
        c.data.dof.aperture_fstop = v[7]
    return pose


def seen(points):
    """Where points (metres) stand in the picture: shares of its width and height."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    S.render.resolution_x, S.render.resolution_y = 1280, 720
    return [[round(v.x, 4), round(1 - v.y, 4)] for v in (world_to_camera_view(S, S.camera, Vector(p)) for p in points)]


def setup(w, h, samples, engine="CYCLES"):
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    S.render.engine = engine
    c = S.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "GPU", samples, True, .03
    c.use_denoising, c.denoiser = True, "OPTIX"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 7, 2, 4, 6, 8
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    S.render.use_persistent_data = True
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.compression = 20
