"""LCG05 P04-C02 · turn a Sculta story scene into the web GLB with its 8 s story animation.

Run headless (no render):
  blender -b --factory-startup --python build_story_glb.py -- --story an01 --version v001

Reads   03_Local_Assets/Sculta/P04C02_story_<story>_<version>.glb
Saves   03_Local_Assets/Blender/P04C02_story_<story>_<version>.blend
Exports 11_Exports/Web/story_<story>.glb   (meters, Y-up, 8 s at 30 fps)

The website does not play the clip on a clock: the scroll sets its time (0 → 8 s).
Colour and light changes (alert red → blue, units powering on) are done by the
website on the named materials, from the same timeline.
Blender coordinates here equal the Sculta ones in metres (Z up, front = -Y).
"""
import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
FPS = 30
DUR = 8.0
ZERO = 1e-4  # "scale 0" without a degenerate matrix

# Draft materials by Sculta part material name (the website applies its own studio look).
MATS = {
    'MP_Desk': dict(color=(0.006, 0.008, 0.012), metallic=0.0, roughness=0.35),
    'MP_Alu': dict(color=(0.58, 0.61, 0.66), metallic=1.0, roughness=0.34),
    'MP_SpaceGrey': dict(color=(0.045, 0.05, 0.058), metallic=1.0, roughness=0.38),
    'MP_BlackGlass': dict(color=(0.002, 0.002, 0.003), metallic=0.0, roughness=0.05),
    'MP_Glass': dict(color=(0.6, 0.7, 0.85), metallic=0.0, roughness=0.05, alpha=0.15),
    'MP_Blue': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.3, emission=2.0),
    'MP_Track': dict(color=(0.1, 0.14, 0.22), metallic=0.0, roughness=0.6),
    'MP_Token': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.2, emission=0.6),
    'MP_Card': dict(color=(0.55, 0.7, 0.95), metallic=0.0, roughness=0.35),
    'MP_CardInk': dict(color=(0.05, 0.2, 0.6), metallic=0.0, roughness=0.5),
    'MP_Alert': dict(color=(1.0, 0.3, 0.25), metallic=0.0, roughness=0.3, emission=3.0),
    'MP_Lamp': dict(color=(0.1, 0.14, 0.22), metallic=0.0, roughness=0.4),
    'MP_Overload': dict(color=(1.0, 0.3, 0.25), metallic=0.0, roughness=0.2, emission=1.5),
    'MP_Liquid': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.2, emission=1.5),
    'MP_Path': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.3, emission=4.0),
    'MP_PathDim': dict(color=(0.05, 0.08, 0.14), metallic=0.0, roughness=0.6),
    'MP_Signal': dict(color=(0.8, 0.9, 1.0), metallic=0.0, roughness=0.3, emission=6.0),
    'MP_Glow_Q': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Glow_C': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Glow_R': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Glow_W': dict(color=(0.16, 0.45, 1.0), metallic=0.0, roughness=0.5, emission=1.0),
    # AN02–AN05 use neutral names; the website colours them with each product's accent.
    'MP_Accent': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.3, emission=2.0),
    'MP_White': dict(color=(0.85, 0.86, 0.88), metallic=0.0, roughness=0.4),
    'MP_Ink': dict(color=(0.03, 0.03, 0.05), metallic=0.0, roughness=0.5),
    'MP_Plan': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Scan': dict(color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.5, emission=6.0),
    'MP_Shield': dict(color=(0.6, 0.9, 0.8), metallic=0.0, roughness=0.05, alpha=0.12),
    'MP_Data': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.25, emission=0.5),
    'MP_DataLight': dict(color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.3, emission=4.0),
    'MP_Pattern': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.25, emission=0.5),
    'MP_PatternLine': dict(color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.3, emission=6.0),
    'MP_Wake': dict(color=(0.02, 0.02, 0.03), metallic=0.0, roughness=0.2),
    'MP_Glow_A': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Glow_B': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.5, emission=1.0),
    'MP_Glow_D': dict(color=(0.6, 0.6, 0.6), metallic=0.0, roughness=0.5, emission=1.0),
}


def material(name):
    spec = MATS.get(name)
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    if spec:
        bsdf.inputs['Base Color'].default_value = (*spec['color'], 1)
        bsdf.inputs['Metallic'].default_value = spec['metallic']
        bsdf.inputs['Roughness'].default_value = spec['roughness']
        if 'alpha' in spec:
            bsdf.inputs['Alpha'].default_value = spec['alpha']
            mat.surface_render_method = 'BLENDED'
        if 'emission' in spec:
            bsdf.inputs['Emission Color'].default_value = (*spec['color'], 1)
            bsdf.inputs['Emission Strength'].default_value = spec['emission']
    return mat


def set_origin(obj, point):
    """Move the object's origin to point (world), keeping the mesh where it is."""
    p = Vector(point)
    local = obj.matrix_world.inverted() @ p
    obj.data.transform(Matrix.Translation(-local))
    obj.matrix_world = obj.matrix_world @ Matrix.Translation(local)


def bbox_point(obj, where='center'):
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c = (lo + hi) / 2
    return Vector((c.x, c.y, lo.z)) if where == 'bottom' else c


def parent_keep(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def frame(sec):
    return round(sec * FPS)


def loc_keys(obj, keys, interp=None):
    """keys: (seconds, (dx, dy, dz) millimetres from the rest position)."""
    rest = obj.location.copy()
    keys = sorted(keys)
    if keys[0][0] > 0:
        keys.insert(0, (0.0, keys[0][1]))
    if keys[-1][0] < DUR:
        keys.append((DUR, keys[-1][1]))
    for sec, d in keys:
        obj.location = rest + Vector(d) / 1000
        obj.keyframe_insert('location', frame=frame(sec))
    obj.location = rest
    if interp:
        set_interp(obj, 'location', interp)


def scale_keys(obj, keys, interp=None):
    """keys: (seconds, (sx, sy, sz))."""
    keys = sorted(keys)
    if keys[0][0] > 0:
        keys.insert(0, (0.0, keys[0][1]))
    if keys[-1][0] < DUR:
        keys.append((DUR, keys[-1][1]))
    for sec, s in keys:
        obj.scale = s
        obj.keyframe_insert('scale', frame=frame(sec))
    if interp:
        set_interp(obj, 'scale', interp)


def rot_keys(obj, keys):
    """keys: (seconds, z degrees)."""
    obj.rotation_mode = 'XYZ'
    keys = sorted(keys)
    if keys[0][0] > 0:
        keys.insert(0, (0.0, keys[0][1]))
    if keys[-1][0] < DUR:
        keys.append((DUR, keys[-1][1]))
    for sec, deg in keys:
        obj.rotation_euler[2] = math.radians(deg)
        obj.keyframe_insert('rotation_euler', index=2, frame=frame(sec))


def set_interp(obj, path, interp):
    act = obj.animation_data.action
    curves = []
    # Blender 4.4+ layered actions keep f-curves in channelbags.
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                curves += list(bag.fcurves)
    if not curves and hasattr(act, 'fcurves'):
        curves = list(act.fcurves)
    for fc in curves:
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def solid(name, mat, verts_fn):
    """A new mesh object built by verts_fn(bm)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts_fn(bm)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(material(mat))
    for poly in me.polygons:
        poly.use_smooth = True
    return obj


def box_fn(sx, sy, sz):
    def fn(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return fn


def cyl_fn(r, length, segs=12):
    """A cylinder along +Z from 0 to length."""
    def fn(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=length)
        bmesh.ops.translate(bm, vec=(0, 0, length / 2), verts=bm.verts)
    return fn


def sphere_fn(r):
    def fn(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
    return fn


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


# --- AN01 · Partner Dashboard ---------------------------------------------------------
WL_START = [0.95, 0.18, 0.9, 0.12]
WL_END = [0.6, 0.56, 0.62, 0.58]
TOK_FINAL = [(-790, 298), (-734, 298), (-678, 298), (-790, 360), (-734, 360), (-678, 360), (-790, 422), (-734, 422)]
# Four light pathways on the table, satellite → console (mm, cubic Bézier).
PATHS = [
    [(-440, 330), (-380, 330), (-420, 20), (-345, 20)],   # queue
    [(530, 360), (470, 360), (420, 20), (345, 20)],       # calendar
    [(-400, -240), (-300, -240), (-260, -30), (-200, -30)],  # resources
    [(420, -240), (320, -240), (260, -30), (200, -30)],   # workload
]
SEG = 20


def path_point(p, t, z):
    pts = [Vector((x / 1000, y / 1000, z)) for x, y in PATHS[p]]
    return bezier(*pts, t)


def an01(scene):
    ob = scene.objects
    con = ob['con_body']

    # Origins for parts that scale: gauges and liquids grow from their base.
    for n in [f'con_gauge_{i}' for i in range(4)] + [f'wl_liq_{i}' for i in range(4)]:
        set_origin(ob[n], bbox_point(ob[n], 'bottom'))
    for n in [f'con_chip_{i}' for i in range(6)] + ['con_core'] + [f'cal_hi_{i}' for i in range(3)] \
            + [f'res_card_{i}' for i in range(3)] + [f'tok_{i}' for i in range(8)]:
        set_origin(ob[n], bbox_point(ob[n]))

    # Console ring: 24 dim segments (one mesh) and 24 bright ones that light in turn.
    cx, cz, r = 0.170, 0.200, 0.085
    dim_parts = []
    ring = []
    for i in range(24):
        th = math.radians(90 - i * 15)  # from the top, clockwise seen from the front
        pos = Vector((cx + r * math.cos(th), 0, cz + r * math.sin(th)))
        rot = Matrix.Rotation(-(th + math.pi / 2), 4, 'Y')
        d = solid(f'_ring_dim_{i}', 'MP_Track', box_fn(0.019, 0.003, 0.012))
        d.matrix_world = Matrix.Translation(pos + Vector((0, -0.0085, 0))) @ rot
        dim_parts.append(d)
        b = solid(f'con_ring_{i:02d}', 'MP_Blue', box_fn(0.019, 0.006, 0.012))
        b.matrix_world = Matrix.Translation(pos + Vector((0, -0.010, 0))) @ rot
        ring.append(b)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for d in dim_parts:
        d.select_set(True)
    bpy.context.view_layer.objects.active = dim_parts[0]
    bpy.ops.object.join()
    ring_dim = bpy.context.view_layer.objects.active
    ring_dim.name = 'con_ring_dim'
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    set_origin(ring_dim, (0, 0, 0))

    # The console carries everything on its face.
    for o in [o for o in scene.objects if o.name.startswith('con_') and o is not con]:
        parent_keep(o, con)
    for i in range(3):
        parent_keep(ob[f'res_card_{i}_lines'], ob[f'res_card_{i}'])

    # Light pathways: a dim inlay, and 20 bright segments per path that run to the console.
    dims = []
    for p in range(4):
        pts = [path_point(p, j / SEG, 0.003) for j in range(SEG + 1)]
        for j in range(SEG):
            a, b = pts[j], pts[j + 1]
            v = b - a
            q = Vector((0, 0, 1)).rotation_difference(v.normalized())
            d = solid(f'_path_dim_{p}_{j}', 'MP_PathDim', cyl_fn(0.0045, v.length * 1.04))
            d.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4()
            dims.append(d)
            s = solid(f'path_{p}_{j:02d}', 'MP_Path', cyl_fn(0.0052, v.length * 1.04))
            s.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4()
            s.rotation_mode = 'QUATERNION'
            t0 = 2.3 + 0.1 * p + 0.8 * j / SEG
            scale_keys(s, [(t0, (ZERO,) * 3), (t0 + 0.06, (1, 1, 1))])
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for d in dims:
        d.select_set(True)
    bpy.context.view_layer.objects.active = dims[0]
    bpy.ops.object.join()
    path_dim = bpy.context.view_layer.objects.active
    path_dim.name = 'path_dim'
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    set_origin(path_dim, (0, 0, 0))

    # Signals: light pulses that travel along the pathways into the console.
    travels = {i: [(i % 4, 2.9 + 0.12 * i, 0.7)] for i in range(8)}
    for i in range(4):
        travels[i].append((i, 6.9 + 0.05 * i, 0.8))
    for i, runs in travels.items():
        sig = solid(f'signal_{i}', 'MP_Signal', sphere_fn(0.009))
        p0 = path_point(runs[0][0], 0, 0.012)
        sig.location = p0
        bpy.context.view_layer.update()
        locs, scales = [], [(0.0, (ZERO,) * 3)]
        for p, t0, dur in runs:
            for k in range(9):
                pt = path_point(p, k / 8, 0.012)
                locs.append((t0 + dur * k / 8, tuple((pt - p0) * 1000)))
            scales += [(t0, (1, 1, 1)), (t0 + dur, (ZERO,) * 3)]
        loc_keys(sig, locs, 'LINEAR')
        scale_keys(sig, scales, 'CONSTANT')

    # 2.0–2.8 s: the console rises out of the table slot (a small overshoot, then settles).
    loc_keys(con, [(2.0, (0, 0, -460)), (2.6, (0, 0, 10)), (2.8, (0, 0, 0))])

    # 4.0–4.8 s: the crammed requests are lifted into their lanes.
    for i, (fx, fy) in enumerate(TOK_FINAL):
        if i < 6:
            sx, sz = -790 + 50 * i, 0
        else:
            sx, sz = (-765, 18) if i == 6 else (-715, 18)
        d = (sx - fx, 298 - fy, sz)
        t0 = 4.0 + 0.05 * i
        if d[1] == 0 and sz == 0:
            loc_keys(ob[f'tok_{i}'], [(t0, d), (t0 + 0.8, (0, 0, 0))])
        else:
            loc_keys(ob[f'tok_{i}'], [(t0, d), (t0 + 0.25, (d[0], d[1], sz + 16)), (t0 + 0.6, (0, 0, 16)), (t0 + 0.8, (0, 0, 0))])

    # 4.3–5.2 s: the three highlighted classes line up in one calendar column.
    for i, sc in enumerate([3, 0, 4]):
        dx = (sc - 1) * 56
        t0 = 4.3 + 0.1 * i
        loc_keys(ob[f'cal_hi_{i}'], [(t0, (dx, 0, 0)), (t0 + 0.15, (dx, -8, 0)), (t0 + 0.55, (0, -8, 0)), (t0 + 0.7, (0, 0, 0))])

    # 4.2–5.2 s: the stacked task cards spread across the three resources.
    bays = [-755, -620, -485]
    for i in range(3):
        card = ob[f'res_card_{i}']
        d = (bays[0] - bays[i] + i * 6, 0, i * 7)
        t0 = 4.2 + 0.15 * i
        if i == 0:
            rot_keys(card, [(t0, 0), (t0 + 0.7, 0)])
            continue
        loc_keys(card, [(t0, d), (t0 + 0.2, (d[0], 0, d[2] + 20)), (t0 + 0.55, (0, 0, 20)), (t0 + 0.7, (0, 0, 0))])
        rot_keys(card, [(t0, 4 * i), (t0 + 0.7, 0)])

    # 4.6–5.6 s: workloads balance (liquids and the console gauges).
    for i in range(4):
        scale_keys(ob[f'wl_liq_{i}'], [(4.6, (1, 1, WL_START[i])), (5.5, (1, 1, WL_END[i]))])
        scale_keys(ob[f'con_gauge_{i}'], [(4.7, (1, 1, WL_START[i])), (5.6, (1, 1, WL_END[i]))])
    # 4.6 s: the console's schedule chips light up in turn.
    for i in range(6):
        t0 = 4.6 + 0.08 * i
        scale_keys(ob[f'con_chip_{i}'], [(t0, (ZERO,) * 3), (t0 + 0.2, (1, 1, 1))])

    # 5.9–6.9 s: the ring closes segment by segment; 6.7 s the core pulses: in sync.
    for i, b in enumerate(ring):
        t0 = 5.9 + i / 24
        scale_keys(b, [(t0, (ZERO,) * 3), (t0 + 0.08, (1, 1, 1))])
    scale_keys(ob['con_core'], [(6.7, (1, 1, 1)), (6.85, (1.5, 1, 1.5)), (7.2, (1, 1, 1))])


# --- shared helpers for AN02–AN05 ------------------------------------------------------
def join(objs, name):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    out = bpy.context.view_layer.objects.active
    out.name = name
    out.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    set_origin(out, (0, 0, 0))
    return out


def split(scene, name, key):
    """Separate a multi-piece Sculta part into numbered objects, ordered by key(centre)."""
    obj = scene.objects[name]
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    # Sculta keeps each face's corners separate (flat normals): weld them first, or
    # every face would become its own piece.
    bpy.ops.mesh.remove_doubles(threshold=1e-6)
    bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    parts = [o for o in scene.objects if o.name == name or o.name.startswith(name + '.')]
    parts.sort(key=lambda o: key(bbox_point(o)))
    for i, o in enumerate(parts):
        o.name = f'{name}_{i:02d}'
        o.data.name = o.name
    return parts


def group(scene, root, prefix):
    for o in [o for o in scene.objects if o.name.startswith(prefix) and o.name != root.name and o.parent is None]:
        parent_keep(o, root)


def appear(obj, t, dur=0.25, axis=None, pop=False):
    """Scale in from nothing (all axes, or only one axis index)."""
    zero = [1, 1, 1]
    if axis is None:
        zero = [ZERO] * 3
    else:
        zero[axis] = ZERO
    keys = [(t, tuple(zero))]
    if pop:
        keys += [(t + dur * 0.7, (1.15, 1.15, 1.15)), (t + dur, (1, 1, 1))]
    else:
        keys.append((t + dur, (1, 1, 1)))
    scale_keys(obj, keys)


def rise(obj, t0, depth, t1):
    """Rise out of the table: from depth mm below, a small overshoot, then settle."""
    loc_keys(obj, [(t0, (0, 0, -depth)), (t1, (0, 0, 8)), (t1 + 0.15, (0, 0, 0))])


def segment(name, mat, a, b, r):
    v = b - a
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    s = solid(name, mat, cyl_fn(r, v.length * 1.04))
    s.matrix_world = Matrix.Translation(a) @ q.to_matrix().to_4x4()
    s.rotation_mode = 'QUATERNION'
    return s


def light_line(name, pts, mat, t0, dur, r=0.004):
    """A glowing polyline (points in metres) that draws itself segment by segment."""
    n = len(pts) - 1
    for j in range(n):
        s = segment(f'{name}_{j:02d}', mat, pts[j], pts[j + 1], r)
        tj = t0 + dur * j / n
        scale_keys(s, [(tj, (ZERO,) * 3), (tj + max(0.04, dur / n), (1, 1, 1))])


def table_paths(paths, starts, dur=0.6, prefix='path', z=0.003):
    """Light pathways inlaid on the table (mm Béziers): a dim inlay and bright segments."""
    dims = []
    for p, ctrl in enumerate(paths):
        pts = [bez_point(ctrl, j / SEG, z) for j in range(SEG + 1)]
        for j in range(SEG):
            dims.append(segment(f'_dim_{prefix}_{p}_{j}', 'MP_PathDim', pts[j], pts[j + 1], 0.0045))
            s = segment(f'{prefix}_{p}_{j:02d}', 'MP_Path', pts[j], pts[j + 1], 0.0052)
            tj = starts[p] + dur * j / SEG
            scale_keys(s, [(tj, (ZERO,) * 3), (tj + 0.06, (1, 1, 1))])
    join(dims, f'{prefix}_dim')


def bez_point(ctrl, t, z):
    pts = [Vector((x / 1000, y / 1000, z)) for x, y in ctrl]
    return bezier(*pts, t)


def table_signals(paths, runs, prefix='signal'):
    """runs: {signal index: [(path index, start s, duration s)]}."""
    for i, rs in runs.items():
        sig = solid(f'{prefix}_{i}', 'MP_Signal', sphere_fn(0.009))
        p0 = bez_point(paths[rs[0][0]], 0, 0.012)
        sig.location = p0
        bpy.context.view_layer.update()
        locs, scales = [], [(0.0, (ZERO,) * 3)]
        for p, t0, dur in rs:
            for k in range(9):
                pt = bez_point(paths[p], k / 8, 0.012)
                locs.append((t0 + dur * k / 8, tuple((pt - p0) * 1000)))
            scales += [(t0, (1, 1, 1)), (t0 + dur, (ZERO,) * 3)]
        loc_keys(sig, locs, 'LINEAR')
        scale_keys(sig, scales, 'CONSTANT')


def ring(name, centre, radius, n, t0, dur, fill=1.0, y_front=0.0):
    """A dial in the XZ plane: dim segments, and bright ones that light in turn (clockwise from the top)."""
    cx, cy, cz = centre
    dims = []
    for i in range(n):
        th = math.radians(90 - i * 360 / n)
        pos = Vector((cx + radius * math.cos(th), cy, cz + radius * math.sin(th)))
        rot = Matrix.Rotation(-(th + math.pi / 2), 4, 'Y')
        seg_len = 2 * math.pi * radius / n * 0.8
        d = solid(f'_{name}_dim_{i}', 'MP_Track', box_fn(seg_len, 0.003, radius * 0.14))
        d.matrix_world = Matrix.Translation(pos) @ rot
        dims.append(d)
        if i < round(n * fill):
            b = solid(f'{name}_{i:02d}', 'MP_Accent', box_fn(seg_len, 0.006, radius * 0.14))
            b.matrix_world = Matrix.Translation(pos + Vector((0, y_front, 0))) @ rot
            tj = t0 + dur * i / n
            scale_keys(b, [(tj, (ZERO,) * 3), (tj + 0.08, (1, 1, 1))])
    join(dims, f'{name}_dim')


def ease(u):
    return u * u * (3 - 2 * u)


def move_along(obj, phases, rest):
    """phases: [(t0, t1, fn(u) -> world point in mm)], sampled with ease; holds between phases."""
    keys = []
    for t0, t1, fn in phases:
        for k in range(7):
            u = k / 6
            p = fn(ease(u))
            keys.append((t0 + (t1 - t0) * u, tuple(Vector(p) - Vector(rest))))
    loc_keys(obj, keys, 'LINEAR')


def arc(a, b, lift):
    a, b = Vector(a), Vector(b)

    def fn(u):
        c = (a + b) / 2 + Vector((0, 0, lift))
        return a * (1 - u) ** 2 + c * 2 * u * (1 - u) + b * u * u
    return fn


def mm(v):
    return Vector(v) / 1000


# --- AN02 · visitorPROS -------------------------------------------------------------
AN02_PATHS = [
    [(-390, 40), (-320, 40), (-250, -20), (-178, -20)],     # phone → kiosk
    [(178, -20), (300, -20), (400, -120), (470, -120)],     # kiosk → gate
    [(640, 215), (640, 300), (560, 330), (520, 370)],       # gate → host
    [(0, 115), (0, 300), (150, 440), (305, 440)],           # kiosk → host
]


def an02(scene):
    ob = scene.objects
    for n in ['ph_invite', 'pass_card', 'pass_photo', 'pass_lines', 'pass_strip', 'kiosk_scan', 'kiosk_tick', 'host_note']:
        set_origin(ob[n], bbox_point(ob[n]))
    set_origin(ob['gate_wing_a'], mm((565, 20, 170)))
    set_origin(ob['gate_wing_b'], mm((715, 20, 170)))

    # The pass's QR pattern (7 × 7 raised cells), made here.
    cells = []
    for r in range(7):
        for c in range(7):
            corner = (r < 2 and c < 2) or (r < 2 and c > 4) or (r > 4 and c < 2)
            if corner or ((r * 7 + c) * 13 + r * c) % 3 == 0:
                q = solid(f'_qr_{r}_{c}', 'MP_Ink', box_fn(0.0055, 0.0055, 0.0012))
                q.location = mm((-545 - 18 + c * 6, -212 + 18 - r * 6, 4.6))
                cells.append(q)
    qr = join(cells, 'pass_qr')
    set_origin(qr, bbox_point(qr))

    # 0.2 s the invitation arrives on the phone; 0.5–1.6 s the pass assembles.
    appear(ob['ph_invite'], 0.2, 0.35, pop=True)
    appear(ob['pass_card'], 0.5, 0.25)
    for k, n in enumerate(['pass_photo', 'pass_lines', 'pass_strip', 'pass_qr']):
        t0 = 0.8 + 0.2 * k
        loc_keys(ob[n], [(t0, (0, 0, 90)), (t0 + 0.35, (0, 0, 0))])
        appear(ob[n], t0, 0.2)
        parent_keep(ob[n], ob['pass_card'])

    # 2.0–2.75 s the kiosk rises; 2.8–3.45 s the pass travels onto its reader.
    group(scene, ob['kiosk_body'], 'kiosk_')
    rise(ob['kiosk_body'], 2.0, 620, 2.6)
    loc_keys(ob['pass_card'], [(2.8, (0, 0, 0)), (3.0, (0, 0, 120)), (3.25, (450, 130, 380)), (3.45, (600, 160, 296))])
    # 3.5–4.0 s the scan line crosses the pass; 3.95 s check-in confirmed.
    loc_keys(ob['kiosk_scan'], [(3.5, (0, -50, 6)), (3.95, (0, 50, 6))])
    scale_keys(ob['kiosk_scan'], [(3.5, (ZERO,) * 3), (3.55, (1, 1, 1)), (3.95, (1, 1, 1)), (4.0, (ZERO,) * 3)])
    appear(ob['kiosk_tick'], 3.95, 0.3, pop=True)

    # 4.1–4.6 s the gate wings swing open toward the exit; 4.6 s the host is notified.
    rot_keys(ob['gate_wing_a'], [(4.1, 0), (4.6, 90)])
    rot_keys(ob['gate_wing_b'], [(4.1, 0), (4.6, -90)])
    loc_keys(ob['host_note'], [(4.6, (0, 0, 40)), (4.95, (0, 0, 0))])
    appear(ob['host_note'], 4.6, 0.25)

    # 6.0 s the floor plan lights (website) and pathways connect all four; signals run.
    table_paths(AN02_PATHS, [6.0, 6.12, 6.24, 6.18])
    table_signals(AN02_PATHS, {0: [(0, 6.5, 0.6)], 1: [(1, 6.6, 0.6)], 2: [(2, 6.75, 0.5)], 3: [(3, 6.7, 0.6)],
                               4: [(0, 7.0, 0.6)], 5: [(3, 7.1, 0.6)]})


# --- AN03 · eHealthPROS -------------------------------------------------------------
AN03_PATHS = [
    [(-470, -220), (-350, -220), (-250, -60), (-172, -60)],
    [(-460, 200), (-350, 200), (-250, -10), (-172, -10)],
    [(520, -230), (400, -230), (250, -60), (172, -60)],
    [(460, 200), (350, 200), (250, -10), (172, -10)],
    [(-150, -90), (-220, -150), (-300, -200), (-322, -200)],
    [(150, -90), (220, -150), (300, -200), (322, -200)],
]
BEAT = [(0, 0), (0.3, 0), (0.35, 12), (0.4, 0), (0.45, 0), (0.48, -20), (0.52, 90), (0.56, -35), (0.6, 0), (0.7, 0), (0.78, 20), (0.86, 0), (1, 0)]


def an03(scene):
    ob = scene.objects
    # 0.1–1.7 s the ECG waveform draws on the monitor wall (three beats).
    pts = []
    for b in range(3):
        for u, h in BEAT[(1 if b else 0):]:
            pts.append(mm((-420 + 280 * (b + u), 420.5, 190 + h)))
    light_line('ecg_line', pts, 'MP_Path', 0.1, 1.6, r=0.0032)

    # 0.4–1.75 s the four sources of information appear, one after another.
    for k in range(4):
        root = ob[f'it{k}_root']
        set_origin(root, bbox_point(root, 'bottom'))
        group(scene, root, f'it{k}_')
        t0 = 0.4 + 0.3 * k
        loc_keys(root, [(t0, (0, 0, 100)), (t0 + 0.45, (0, 0, 0))])
        appear(root, t0, 0.35)

    # Report bars and panels: split, origins at the base.
    for k in range(2):
        for b in split(scene, f'rep_{k}_bars', lambda c: c.x):
            set_origin(b, bbox_point(b, 'bottom'))
    for n in [f'pr_lamp_{i}' for i in range(4)] + [f'card_{i}' for i in range(4)]:
        set_origin(ob[n], bbox_point(ob[n]))

    # 2.0–2.75 s the patient record rises; 2.6–3.8 s the data cards fly into it.
    group(scene, ob['pr_body'], 'pr_')
    for i in range(4):
        parent_keep(ob[f'card_{i}'], ob['pr_body'])
    rise(ob['pr_body'], 2.0, 440, 2.6)
    starts = [(-580, -220, 160), (-580, 200, 260), (620, -230, 180), (580, 215, 330)]
    for i, s in enumerate(starts):
        final = (0, -40, 255 - 60 * i)
        t0 = 2.75 + 0.12 * i
        card = ob[f'card_{i}']
        move_along(card, [(0.0, 2.6, lambda u, s=s: s), (t0, t0 + 0.6, arc(s, final, 150))], final)
        scale_keys(card, [(2.6, (ZERO,) * 3), (2.75, (0.5, 0.5, 0.5)), (t0 + 0.6, (1, 1, 1))])

    # 4.0–4.9 s a glass shield closes around the record; 4.8–5.6 s workflow lamps.
    for i in range(16):
        a = math.radians(-90 + i * 22.5)
        p = solid(f'shield_{i:02d}', 'MP_Shield', lambda bm: (bmesh.ops.create_cube(bm, size=1.0),
                                                              bmesh.ops.scale(bm, vec=(0.104, 0.005, 0.46), verts=bm.verts),
                                                              bmesh.ops.translate(bm, vec=(0, 0, 0.23), verts=bm.verts)))
        p.location = (0.27 * math.cos(a), -0.02 + 0.27 * math.sin(a), 0)
        p.rotation_mode = 'XYZ'
        p.rotation_euler = (0, 0, a + math.pi / 2)
        appear(p, 4.0 + 0.045 * i, 0.3, axis=2)
    for i in range(4):
        appear(ob[f'pr_lamp_{i}'], 4.8 + 0.2 * i, 0.2, pop=True)

    # 6.0–6.8 s two report panels open out of the record; 6.7 s their analytics grow.
    for k, x in enumerate([-400, 400]):
        root = ob[f'rep_{k}_root']
        set_origin(root, bbox_point(root, 'bottom'))
        group(scene, root, f'rep_{k}_')
        loc_keys(root, [(6.0, (-x, 180, 150)), (6.8, (0, 0, 0))])
        scale_keys(root, [(6.0, (ZERO,) * 3), (6.15, (0.2, 0.2, 0.2)), (6.8, (1, 1, 1))])
        for b, bar in enumerate(sorted([o for o in scene.objects if o.name.startswith(f'rep_{k}_bars_')], key=lambda o: o.name)):
            appear(bar, 6.75 + 0.08 * b, 0.3, axis=2)

    table_paths(AN03_PATHS, [2.2, 2.28, 2.36, 2.44, 6.5, 6.55], dur=0.5)
    table_signals(AN03_PATHS, {0: [(0, 2.6, 0.5)], 1: [(1, 2.7, 0.5)], 2: [(2, 2.8, 0.5)], 3: [(3, 2.9, 0.5)],
                               4: [(4, 6.9, 0.5)], 5: [(5, 6.95, 0.5)], 6: [(4, 7.2, 0.5)], 7: [(5, 7.25, 0.5)]})


# --- AN04 · eDataPROS -----------------------------------------------------------------
AN04_PATHS = [
    [(-480, 280), (-350, 280), (-200, 140), (-115, 110)],
    [(470, 280), (350, 280), (200, 140), (115, 110)],
    [(-450, -220), (-300, -220), (-200, 0), (-115, 10)],
    [(540, -220), (380, -220), (200, 0), (115, 10)],
    [(0, 172), (0, 300), (0, 420), (0, 498)],
]
CORE = (0, 60, 255)


def an04(scene):
    import random
    rnd = random.Random(7)
    ob = scene.objects

    # 1.9–2.65 s the processing core rises; pathways from the sources draw to it.
    group(scene, ob['core_base'], 'core_')
    rise(ob['core_base'], 1.9, 380, 2.5)
    table_paths(AN04_PATHS, [1.9, 2.0, 2.1, 2.2, 4.4], dur=0.5)

    # Dataset slots in front of the core: 3 groups × 4 columns × 2 rows; bar heights.
    slots = []
    for g, gx in enumerate([-250, 0, 250]):
        for row, y in enumerate([-170, -220]):
            for c, dx in enumerate([-66, -22, 22, 66]):
                slots.append((gx + dx, y))
    heights = [60 + ((m * 37) % 7) * 22 for m in range(24)]
    pattern = [m for m in range(24) if m % 5 == 2]

    sources = [(-600, 280, 120), (600, 280, 110), (-600, -210, 110), (620, -200, 170)]
    m = 0
    for s, src in enumerate(sources):
        for j in range(8):
            k = s * 8 + j
            scatter = (src[0] + rnd.uniform(-200, 200), src[1] + rnd.uniform(-150, 150), rnd.uniform(140, 320))
            bob = (scatter[0], scatter[1], scatter[2] + rnd.choice([-18, 18]))
            t_b = 0.5 + 0.05 * k * 0.5
            t_t = 2.35 + 0.025 * k
            cube = j < 6
            if cube:
                x, y = slots[m]
                rest = (x, y, 0)
                mat = 'MP_Pattern' if m in pattern else 'MP_Data'
                p = solid(f'data_{m:02d}', mat, lambda bm: (bmesh.ops.create_cube(bm, size=0.034),
                                                            bmesh.ops.translate(bm, vec=(0, 0, 0.017), verts=bm.verts)))
                # The cube is held by its base, so the core point is its centre minus 17 mm.
                core = (CORE[0], CORE[1], CORE[2] - 17)
                t_e = 3.4 + 0.03 * m
                p.location = mm(rest)
                move_along(p, [(0.0, t_b, lambda u, a=src: a), (t_b, t_b + 0.7, arc(src, scatter, 60)),
                               (1.7, 2.2, arc(scatter, bob, 0)), (t_t, t_t + 0.75, arc(bob, core, 180)),
                               (t_e, t_e + 0.6, arc(core, rest, 260))], rest)
                scale_keys(p, [(t_b, (ZERO,) * 3), (t_b + 0.3, (1, 1, 1)), (t_t + 0.65, (0.6, 0.6, 0.6)),
                               (t_t + 0.75, (ZERO,) * 3), (t_e, (ZERO,) * 3), (t_e + 0.3, (1, 1, 1)),
                               (4.3 + 0.04 * m, (1, 1, 1)), (4.9 + 0.04 * m, (1, 1, heights[m] / 34))])
                m += 1
            else:
                p = solid(f'data_light_{k:02d}', 'MP_DataLight', sphere_fn(0.014))
                p.location = mm(CORE)
                move_along(p, [(0.0, t_b, lambda u, a=src: a), (t_b, t_b + 0.7, arc(src, scatter, 60)),
                               (1.7, 2.2, arc(scatter, bob, 0)), (t_t, t_t + 0.75, arc(bob, CORE, 180))], CORE)
                scale_keys(p, [(t_b, (ZERO,) * 3), (t_b + 0.3, (1, 1, 1)), (t_t + 0.65, (0.6, 0.6, 0.6)), (t_t + 0.75, (ZERO,) * 3)])

    # 4.6–5.4 s a trend line draws on the wall; 4.8–5.6 s the gauge fills to 70 %.
    vals = [20, 50, 35, 80, 60, 110, 95, 150, 130, 170]
    pts = [mm((-300 + 500 * i / 9, 524.5, 90 + v)) for i, v in enumerate(vals)]
    light_line('trend_line', pts, 'MP_Accent', 4.6, 0.8, r=0.004)
    peak = solid('trend_peak', 'MP_Signal', sphere_fn(0.011))
    peak.location = pts[-1]
    appear(peak, 6.5, 0.3, pop=True)
    ring('gauge', mm((260, 525, 160)), 0.06, 20, 4.8, 0.8, fill=0.7, y_front=-0.0015)

    # 6.3–7.0 s the hidden pattern: a line of light joins the highlighted bars.
    tops = [mm((slots[i][0], slots[i][1], heights[i] + 10)) for i in pattern]
    tops.sort(key=lambda v: v.x)
    light_line('pattern_line', tops, 'MP_PatternLine', 6.3, 0.7, r=0.003)
    table_signals(AN04_PATHS, {0: [(4, 4.9, 0.5)], 1: [(4, 6.6, 0.5)], 2: [(4, 6.8, 0.5)]})


# --- AN05 · eSchoolPROS ---------------------------------------------------------------
AN05_PATHS = [
    [(430, -320), (150, -340), (-200, -340), (-455, -240)],   # assignments → student record
    [(-370, 330), (-250, 330), (-180, 40), (-172, -60)],       # calendar → report
    [(370, 300), (250, 300), (180, 40), (172, -60)],           # attendance → report
    [(0, -35), (0, 100), (0, 250), (0, 336)],                  # report → phone
    [(-455, -180), (-330, -180), (-250, -75), (-172, -75)],    # student record → report
    [(440, -180), (330, -180), (250, -75), (172, -75)],        # assignments → report
]


def an05(scene):
    ob = scene.objects
    # 2.0–3.0 s the calendar fills with scheduled classes (three slots stay free).
    for i, t in enumerate(split(scene, 'cal_fill', lambda c: (-round(c.z, 3), c.x))):
        set_origin(t, bbox_point(t))
        if i in (4, 8, 13):
            scale_keys(t, [(0.0, (ZERO,) * 3), (DUR, (ZERO,) * 3)])
        else:
            appear(t, 2.0 + 0.065 * i, 0.2, pop=True)
    # 2.4–3.4 s attendance activates peg by peg (two absent).
    for i, p in enumerate(split(scene, 'att_pegs', lambda c: (round(c.y, 3), c.x))):
        set_origin(p, bbox_point(p, 'bottom'))
        if i in (7, 16):
            scale_keys(p, [(0.0, (1, 1, ZERO)), (DUR, (1, 1, ZERO))])
        else:
            appear(p, 2.4 + 0.05 * i, 0.2, axis=2)

    # 4.0–4.6 s each assignment is ticked; 4.4–5.3 s the record's progress grows.
    for k in range(3):
        t = ob[f'asg_{k}_tick']
        set_origin(t, bbox_point(t))
        appear(t, 4.0 + 0.2 * k, 0.3, pop=True)
    for k, end in enumerate([0.85, 0.6, 0.95]):
        bar = ob[f'srec_prog_{k}']
        c = bbox_point(bar)
        lo = min((bar.matrix_world @ v.co).x for v in bar.data.vertices)
        set_origin(bar, (lo, c.y, c.z))
        scale_keys(bar, [(4.4 + 0.15 * k, (0.08, 1, 1)), (5.0 + 0.15 * k, (end, 1, 1))])

    # 4.8–5.55 s the consolidated report rises; its lines fill in; 6.0 s the seal.
    for i in range(5):
        line = ob[f'rpt_line_{i}']
        c = bbox_point(line)
        lo = min((line.matrix_world @ v.co).x for v in line.data.vertices)
        set_origin(line, (lo, c.y, c.z))
    set_origin(ob['rpt_seal'], bbox_point(ob['rpt_seal']))
    group(scene, ob['rpt_body'], 'rpt_')
    rise(ob['rpt_body'], 4.8, 420, 5.4)
    for i in range(5):
        appear(ob[f'rpt_line_{i}'], 5.5 + 0.1 * i, 0.25, axis=0)
    appear(ob['rpt_seal'], 6.0, 0.3, pop=True)

    # 6.3 s a notification reaches the phone (its screen wakes: website).
    set_origin(ob['pho_note'], bbox_point(ob['pho_note']))
    loc_keys(ob['pho_note'], [(6.3, (0, 0, 40)), (6.65, (0, 0, 0))])
    appear(ob['pho_note'], 6.3, 0.25)

    table_paths(AN05_PATHS, [3.0, 5.9, 5.98, 6.2, 6.06, 6.14])
    table_signals(AN05_PATHS, {0: [(0, 4.4, 0.6)], 1: [(0, 4.6, 0.6)], 2: [(3, 6.35, 0.5)], 3: [(3, 6.5, 0.5)],
                               4: [(1, 6.5, 0.5)], 5: [(2, 6.55, 0.5)], 6: [(4, 6.6, 0.5)], 7: [(5, 6.65, 0.5)]})


STORIES = {'an01': an01, 'an02': an02, 'an03': an03, 'an04': an04, 'an05': an05}


def join_details(scene):
    """Detail parts named <part>__<detail> become extra surfaces of <part>, so they move with it."""
    hosts = {}
    for o in [o for o in scene.objects if '__' in o.name]:
        hosts.setdefault(o.name.split('__')[0], []).append(o)
    for host, extra in hosts.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in [scene.objects[host], *extra]:
            o.select_set(True)
        bpy.context.view_layer.objects.active = scene.objects[host]
        bpy.ops.object.join()


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--story', required=True)
    ap.add_argument('--version', default='v001')
    ap.add_argument('--folder', default='', help='subfolder of 11_Exports/Web for a new web version')
    args = ap.parse_args(argv)

    src = ROOT / '03_Local_Assets' / 'Sculta' / f'P04C02_story_{args.story}_{args.version}.glb'
    blend = ROOT / '03_Local_Assets' / 'Blender' / f'P04C02_story_{args.story}_{args.version}.blend'
    out = ROOT / '11_Exports' / 'Web' / args.folder / f'story_{args.story}.glb'
    out.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS  # before importing anything animated
    bpy.ops.import_scene.gltf(filepath=str(src))

    meshes = [o for o in scene.objects if o.type == 'MESH']
    height = max(max((o.matrix_world @ v.co).z for v in o.data.vertices) for o in meshes)
    if height > 20:  # millimetres came through as metres
        for o in scene.objects:
            if o.parent is None:
                o.scale = [s * 0.001 for s in o.scale]
        bpy.context.view_layer.update()

    # Flatten: apply transforms, drop the import's empties, one object per part.
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    for o in meshes:  # Sculta shares identical meshes between parts
        if o.data.users > 1:
            o.data = o.data.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in [o for o in scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)

    for m in list(bpy.data.materials):
        m.name = f'_import_{m.name}'
    for o in meshes:
        old = o.data.materials[0].name.removeprefix('_import_').split('.')[0] if o.data.materials else 'MP_Alu'
        o.data.materials.clear()
        o.data.materials.append(material(old))
        o.data.name = o.name
        for poly in o.data.polygons:
            poly.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(35))
        o.rotation_mode = 'XYZ'
    for m in [m for m in bpy.data.materials if m.name.startswith('_import_')]:
        bpy.data.materials.remove(m)

    join_details(scene)
    scene.frame_start, scene.frame_end = 0, frame(DUR)
    STORIES[args.story](scene)
    scene.frame_set(0)  # the rest pose is the story's first frame

    animated = [o for o in scene.objects if o.animation_data and o.animation_data.action]
    print(f'OBJECTS {len(scene.objects)}  ANIMATED {len(animated)}')
    blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    bpy.ops.export_scene.gltf(
        filepath=str(out), export_format='GLB', export_yup=True, export_apply=True,
        export_animations=True, export_animation_mode='SCENE', export_force_sampling=True,
        # 15 samples a second: the website interpolates between them; halves the file.
        export_frame_step=2,
        export_frame_range=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
    )
    print(f'SAVED {blend}\nEXPORTED {out} ({out.stat().st_size // 1024} KB) frames {scene.frame_start}-{scene.frame_end}')


main()
