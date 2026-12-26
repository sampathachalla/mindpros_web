"""LCG07: puts the detailed parts (WLD-05) into the world. Opens the v003 world (only read), swaps meshes of the same name, makes finer
people and trees, and exports. Places, cameras, light data and textures stay as they are.
blender -b --factory-startup --python-exit-code 3 -P build_v004.py -- v004 REPO_APP_DIR
Writes LCG07_world_<v>.blend (never overwritten) and <app>/public/cinematic/LCG07/_group/<v>/world.glb."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import story as Y  # noqa: E402

V, APP = sys.argv[sys.argv.index("--") + 1:][:2]
ASM = HERE.parent
BLEND, OUT = ASM / f"LCG07_world_{V}.blend", Path(APP) / f"public/cinematic/LCG07/_group/{V}"
if BLEND.exists():
    sys.exit(f"ERROR refusing to overwrite {BLEND}")
bpy.ops.wm.open_mainfile(filepath=str(ASM / "LCG07_world_v003.blend"), load_ui=False)
D, S = bpy.data, bpy.context.scene
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
before_total = sum(tris(o) for o in S.objects if o.type == "MESH")


def plain_uv(o, tile=2.):
    """Box projection, as in build_buildings.py."""
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    co = np.array([v.co[:] for v in me.vertices], "f") / tile
    out = np.empty((len(me.loops), 2), "f")
    for q in me.polygons:
        ax = max(range(3), key=lambda k: abs(q.normal[k]))
        uv = co[list(q.vertices)][:, [k for k in range(3) if k != ax]]
        out[list(q.loop_indices)] = uv - np.floor(uv.min(0))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", out.ravel())


def swap(old, me):
    """The object keeps its name, place and material; only its shape changes."""
    mat = old.data.materials[0]
    uv = bool(old.data.uv_layers)
    me.materials.clear()
    me.materials.append(mat)
    gone, name = old.data, old.data.name
    old.data = me
    D.meshes.remove(gone)
    me.name = name
    if uv:
        plain_uv(old)


# ------------------------------------------------------------------ the parts from Sculta
known = set(D.objects)
bpy.ops.import_scene.gltf(filepath=str(ASM / "Sculta/Exports/WLD-05_detailed_v001.glb"))
new = [o for o in D.objects if o not in known]
swapped = []
for o in [o for o in new if o.type == "MESH"]:
    name = o.name.split(".")[0]
    me = o.data.copy()
    me.transform(o.matrix_world)
    if name.startswith("hall_more_"):                          # joins what the civic hall already has
        hall = D.objects["hall_" + name.rsplit("_", 1)[1]]
        bm = bmesh.new()
        bm.from_mesh(hall.data)
        while bm.loops.layers.uv:
            bm.loops.layers.uv.remove(bm.loops.layers.uv[0])
        bm.from_mesh(me)
        for f in bm.faces:
            f.material_index = 0
        both = D.meshes.new("both")
        bm.to_mesh(both)
        bm.free()
        old = hall
        me = both
    else:
        old = D.objects[name]
    was = tris(old)
    swap(old, me)
    swapped.append((old.name, was, tris(old)))
for o in new:
    D.objects.remove(o)


# ------------------------------------------------------------------ people: the same poses, finer, dressed
def person(name, pose):
    mb = D.metaballs.new(name)
    mb.resolution = mb.render_resolution = .02
    mb.threshold = .35
    o = D.objects.new("mb", mb)
    S.collection.objects.link(o)

    def ball(p, rad, sx=1., sy=1., sz=1.):
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius, e.size_x, e.size_y, e.size_z, e.stiffness = p, rad * 1.45, sx, sy, sz, 2.2

    def limb(a, b, ra, rb, k):
        for i in range(k + 1):
            ball(Vector(a).lerp(Vector(b), i / k), ra + (rb - ra) * i / k)
    lh, rh, lf, rf, look = pose
    for s, f in ((-1, lf), (1, rf)):
        hip, knee, foot = Vector((s * .1, 0, 1.06)), Vector((s * .115 + f[0] * .5, f[1] * .5 - .015, .58)), Vector((s * .12 + f[0], f[1], .1))
        limb(hip, knee, .115, .08, 6)
        limb(knee, foot, .08, .062, 7)
        limb(foot + Vector((0, .03, -.045)), foot + Vector((s * .02, -.16, -.06)), .052, .042, 4)
    for z, w, d, rad in ((1.02, 1.0, .72, .165), (1.12, .98, .7, .17), (1.22, .92, .66, .168), (1.33, .96, .66, .175), (1.44, 1.06, .68, .182), (1.54, 1.14, .66, .178), (1.62, 1.1, .6, .15)):
        ball((0, 0, z), rad, w, d, .8)
    hands = []
    for s, h in ((-1, lh), (1, rh)):
        sh, hand = Vector((s * .225, 0, 1.6)), Vector(h)
        reach = (hand - sh).length
        bend = math.sqrt(max(0, .33 ** 2 - (reach / 2) ** 2)) if reach < .66 else 0
        elbow = (sh + hand) / 2 + Vector((s * bend * .55, bend * .8, -bend * .2))
        ball(sh, .078)
        limb(Vector((s * .07, .01, 1.7)), sh + Vector((0, 0, .015)), .066, .07, 4)          # slope of the shoulder
        limb(sh, elbow, .076, .066, 6)
        limb(elbow, hand, .064, .052, 6)
        ball(hand, .054, .7, 1, 1.25)
        go = (hand - elbow).normalized()
        for k in range(4):                                      # fingers
            a = hand + go * .035 + Vector((0, (k - 1.5) * .017, 0))
            limb(a, a + go * (.055 - .006 * abs(k - 1.3)), .019, .015, 3)
        hands.append((elbow, hand, go))
    limb((0, .005, 1.66), (0, -.005, 1.84), .082, .078, 5)
    hx = look * .02
    ball((hx, -.015, 1.965), .128, .84, .98, 1.1)               # head, jaw, nose, ears
    ball((hx * 1.4, -.045, 1.885), .092, .84, .9, .85)
    ball((hx * 1.6, -.128, 1.935), .026, .7, 1.1, 1.5)
    for s in (-1, 1):
        ball((hx + s * .098, .0, 1.935), .026, .5, .9, 1.4)
    ball((hx, .02, 2.03), .118, .98, 1.06, .72)                 # hair
    ball((hx, .06, 1.965), .106, 1.0, .85, 1.0)
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(o)
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(me)
    skin = BVHTree.FromBMesh(bm)

    def front(x, z, y0=-1.):
        hit = skin.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))[0]
        return hit.y if hit else -.1

    def strip(rows, out=.007):
        """Cloth laid on the chest: rows of (x left, x right, z)."""
        a = [[bm.verts.new((x, front(x, z) - o_, z)) for x, o_ in ((l, 0), (l, out), (r, out), (r, 0))] for l, r, z in rows]
        for p, q in zip(a, a[1:]):
            for i in range(3):
                bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
    for s in (-1, 1):                                           # lapels
        strip([(min(s * a, s * b), max(s * a, s * b), z) for a, b, z in ((.045, .085, 1.7), (.035, .125, 1.62), (.024, .1, 1.53), (.014, .062, 1.42), (.006, .02, 1.33))], .012)
        strip([(s * .13 - .035, s * .13 + .035, z) for z in (1.545, 1.53)], .006)
    strip([(-.012, .012, 1.68), (-.02, .02, 1.6), (-.024, .024, 1.5), (-.018, .018, 1.4)], .006)                # tie
    strip([(-.004, .004, z) for z in (1.32, 1.25, 1.18, 1.1, 1.03)], .004)                                     # front edge of the jacket
    def add(shape):
        bmesh.ops.recalc_face_normals(shape, faces=shape.faces[:])
        t = D.meshes.new("t")
        shape.to_mesh(t)
        shape.free()
        bm.from_mesh(t)
        D.meshes.remove(t)
    for elbow, hand, go in hands:                               # cuffs
        c = bmesh.new()
        bmesh.ops.create_cone(c, cap_ends=True, segments=16, radius1=.058, radius2=.056, depth=.03)
        c.transform(Matrix.Translation(hand - go * .06) @ go.to_track_quat("Z", "Y").to_matrix().to_4x4())
        add(c)
    for z in (1.27, 1.18):                                      # buttons
        c = bmesh.new()
        bmesh.ops.create_cone(c, cap_ends=True, segments=10, radius1=.008, radius2=.008, depth=.01)
        c.transform(Matrix.Translation((.014, front(.014, z) - .003, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        add(c)
    out = D.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    D.meshes.remove(me)
    lo, hi = min(v.co.z for v in out.vertices), max(v.co.z for v in out.vertices)
    out.transform(Matrix.Scale(2.14 / (hi - lo), 4) @ Matrix.Translation((0, 0, -lo)))
    out.shade_smooth()
    out.set_sharp_from_angle(angle=math.radians(40))
    old = D.objects[name]
    was = tris(old)
    t = D.objects.new("t", out)
    S.collection.objects.link(t)
    m = t.modifiers.new("d", "DECIMATE")
    m.ratio = min(1, 7500 / tris(t))
    done = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(t)
    swap(old, done)
    swapped.append((name, was, tris(old)))


person("k_person", ((-.3, -.03, 1.0), (.3, -.03, 1.0), (-.03, .03, 0), (.03, -.03, 0), 0))
person("k_person_b", ((-.12, -.27, 1.26), (.1, -.29, 1.3), (-.05, -.05, 0), (.02, .05, 0), .6))
person("k_person_c", ((-.3, .02, 1.0), (.2, -.36, 1.42), (-.02, .06, 0), (.05, -.06, 0), -.6))

# ------------------------------------------------------------------ tree: a trunk that divides twice, fuller crown
r = Y.rng(5)
verts, faces = [], []


def stick(a, b, ra, rb, sides):
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    u = t.orthogonal().normalized()
    w = t.cross(u)
    base = len(verts)
    for p, rad in ((a, ra), (b, rb)):
        verts.extend([tuple(p + (u * math.cos(k * 2 * math.pi / sides) + w * math.sin(k * 2 * math.pi / sides)) * rad) for k in range(sides)])
    faces.extend([(base + k, base + (k + 1) % sides, base + sides + (k + 1) % sides, base + sides + k) for k in range(sides)])


stick((0, 0, 0), (.004, 0, .06), .048, .034, 8)
stick((.004, 0, .06), (.012, 0, .3), .034, .028, 8)
stick((.012, 0, .3), (0, .008, .54), .028, .02, 8)
tips = []
for k in range(8):
    g, up = k * 2.4, .4 + k * .025
    mid = Vector((math.cos(g) * .13, math.sin(g) * .13, up + .16))
    tip = Vector((math.cos(g) * (.27 - k * .015), math.sin(g) * (.27 - k * .015), .74 + k * .042))
    stick((.004, .004, up), mid, .014, .01, 5)
    stick(mid, tip, .01, .004, 4)
    stick(mid, mid + Vector((math.cos(g + .9) * .1, math.sin(g + .9) * .1, .12)), .007, .003, 4)
    tips.append(tip)
trunk = D.meshes.new("trunk")
trunk.from_pydata(verts, [], faces)
trunk.shade_smooth()
swap(D.objects["d_tree_trunk"], trunk)
verts, faces = [], []
for k in range(520):
    c = tips[int(r() * 8)] if r() < .8 else Vector((0, 0, .88))
    g, e, m = r() * 6.283, math.asin(2 * r() - 1), .05 + .15 * r() ** .5
    out = Vector((math.cos(g) * math.cos(e), math.sin(g) * math.cos(e), math.sin(e) * .85))
    p = c + out * m
    q = (out + Vector((r() - .5, r() - .5, r() - .2)) * .9).normalized()
    u = (Matrix.Rotation(r() * 6.283, 3, q) @ q.orthogonal().normalized()) * (.034 + .016 * r())
    w = q.cross(u) * .6
    b = len(verts)
    verts += [tuple(p - u), tuple(p + w + q * .006), tuple(p + u), tuple(p - w + q * .006)]
    faces += [(b, b + 1, b + 2, b + 3)]
leaves = D.meshes.new("leaves")
leaves.from_pydata(verts, [], faces)
swap(D.objects["d_tree_leaves"], leaves)
centre = Vector((0, 0, .84))
leaves.normals_split_custom_set([tuple((leaves.vertices[lp.vertex_index].co - centre).normalized()) for lp in leaves.loops])

# ------------------------------------------------------------------ export, with the settings of build_buildings.py
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="DESELECT")
for o in [o for o in S.objects if o.type == "MESH"]:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "world.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                          export_vertex_color="ACTIVE", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                          export_draco_position_quantization=16, export_draco_texcoord_quantization=14, export_draco_color_quantization=12)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
print("WORLD MB", round((OUT / "world.glb").stat().st_size / 1e6, 2), "triangles", before_total, "->", sum(tris(o) for o in S.objects if o.type == "MESH"))
print("SWAPPED", len(swapped), swapped)
