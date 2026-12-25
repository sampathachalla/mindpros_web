"""LCG07: the detailed world. Opens the v001 assembly (only read) and adds facades, figures, trees, small parts, texture coordinates and textures. No render.
blender -b --factory-startup --python-exit-code 3 -P build_detail.py -- v002 REPO_APP_DIR
Writes LCG07_world_<v>.blend (never overwritten) and, into <app>/public/cinematic/LCG07/_group/<v>/: world.glb, tex/*.webp;
into <app>/src/experiences/LCG07-Government/story/: details.json (where every small part stands, web axes)."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_parts  # noqa: E402
import story as Y  # noqa: E402

V, APP = sys.argv[sys.argv.index("--") + 1:][:2]
ASM, APP = HERE.parent, Path(APP)
BLEND = ASM / f"LCG07_world_{V}.blend"
OUT = APP / f"public/cinematic/LCG07/_group/{V}"
TEX = OUT / "tex"
if BLEND.exists():
    sys.exit(f"ERROR refusing to overwrite {BLEND}")
TEX.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(ASM / "LCG07_world_v001.blend"), load_ui=False)
D, S = bpy.data, bpy.context.scene
px, py, ph = Y.PLOT
C = D.collections["LCG07_City"]
K = D.collections.new("LCG07_Details")
S.collection.children.link(K)


def material(name, rgb=(.5, .5, .5)):
    m = D.materials.get("LCG07_" + name)
    if not m:
        m = D.materials.new("LCG07_" + name)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
        m.diffuse_color = (*rgb, 1)
    return m


def mesh(name, verts, faces, mat, coll, uvs=None):
    me = D.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uvs, "f").ravel())
    me.materials.append(material(mat))
    o = D.objects.new(name, me)
    coll.objects.link(o)
    return o


# ------------------------------------------------------------------ facades: window frames and floor bands, and the panes between them
PX, PZ = .56, .62                                              # one window: width, floor height


def facade(towers, seed, share, name, coll):
    """Frames stand .035 proud of the glass on the front and both sides. Panes carry the same data as the other light meshes:
    colour = brightness, delay, seed; the seed also picks the room behind the pane."""
    r = Y.rng(seed)
    V3, F, panes = [], [], []

    def bar(face, x, y, w, d, u0, u1, v0, v1, out):
        """A bar on one face, seen from outside: its front and four edges."""
        def p(u, v, o):
            if face == 0:
                return (x + u, y - d / 2 - o, v)
            q = 1 if face == 1 else -1
            return (x + q * (w / 2 + o), y + q * u, v)
        b = len(V3)
        V3.extend([p(u, v, o) for o in (out, 0) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
        F.extend([tuple(b + i for i in q) for q in ((0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3))])

    for x, y, z, w, d, h in towers:
        nz = int((h - .25) / PZ)
        if nz < 1:
            continue
        for face in range(3):
            span = w if face == 0 else d
            nx = int((span - .35) / PX)
            if nx < 1:
                continue
            half = nx * PX / 2
            lo, hi = z + .01, z + .01 + nz * PZ
            for i in range(nx + 1):
                bar(face, x, y, w, d, -half + i * PX - .022, -half + i * PX + .022, lo, hi, .045)
            for j in range(nz + 1):
                bar(face, x, y, w, d, -half - .03, half + .03, lo + j * PZ - .035, lo + j * PZ + .035, .032)
            for i in range(nx):
                floor_lit = None
                for j in range(nz):
                    if r() > share:
                        continue
                    u, v, b = -half + (i + .5) * PX, lo + (j + .5) * PZ, .3 + .7 * r() ** 2
                    su, sv = PX / 2 - .024, PZ / 2 - .037
                    corner = ((-1, -1), (1, -1), (1, 1), (-1, 1))
                    if face == 0:
                        c = [(x + u + a * su, y - d / 2 - .01, v + e * sv) for a, e in corner]
                    else:
                        q = 1 if face == 1 else -1
                        c = [(x + q * (w / 2 + .01), y + q * (u + a * su), v + e * sv) for a, e in corner]
                    panes.append((c, 0, b, 0, r()))
    frames = mesh(name + "_frames", V3, F, "GRAPHITE", coll)
    me = D.meshes.new(name + "_windows")
    me.from_pydata([p for q in panes for p in q[0]], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(panes))])
    uv, ln = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Length")
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    n = len(panes)
    uv.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], "f"), n))
    ln.data.foreach_set("uv", np.zeros(n * 8, "f"))
    col.data.foreach_set("color", np.repeat(np.array([(b, dl, s, 1) for _, _, b, dl, s in panes], "f"), 4, axis=0).ravel())
    me.color_attributes.active_color = col
    me.materials.append(D.materials["LCG07_SIGNAL"])
    old = D.objects.get(name + "_windows")
    loc = old.location.copy() if old else Vector()
    if old:
        D.objects.remove(old)
    o = D.objects.new(name + "_windows", me)
    coll.objects.link(o)
    o.location = frames.location = loc
    return n


make_parts.city()
TOWERS = list(make_parts.TOWERS)
hall = [(a * 8.6, 17, 1.5, 9.2, 11.6, 6.4) for a in (-1, 1)] + [(0, 17, 9.13, 12.8, 6.8, 2.97)]
n_win = facade(TOWERS + hall, 23, .4, "city", C)
for i, (x, y, w, d, h, dl) in enumerate(Y.PROJECT):
    n_win += facade([(0, 0, 0, w, d, h)], 50 + i, .62, f"project_{i}", D.collections["LCG07_Project"])

# ------------------------------------------------------------------ where the small parts stand (web axes: x, height, -y, turn, size)
r = Y.rng(77)
spots = {k: [] for k in ("unit", "vent", "tank", "mast", "lamp", "tree", "planter")}


def put(kind, x, y, z, turn=0., size=1.):
    spots[kind].append([round(v, 3) for v in (x, z, -y, turn, size)])


def roof(x, y, z, w, d, kinds, scale=1):
    """Two to four parts on a free roof, on a loose grid so they never touch."""
    cells = [(a, b) for a in (-.27, .27) for b in (-.25, .25)]
    for a, b in cells:
        k = r()
        if k > .86 or min(w, d) < 1.5:
            continue
        kind = kinds[int(k / .86 * len(kinds))]
        put(kind, x + a * w, y + b * d, z, round(r() * 4) * math.pi / 2, scale * (.75 + .25 * r()))


for i, (x, y, z, w, d, h) in enumerate(TOWERS):
    top = z + h + .16
    covered = any(j != i and abs(t[0] - x) < .1 and abs(t[1] - y) < .1 and t[2] > z + .1 for j, t in enumerate(TOWERS))
    if not covered:
        roof(x, y, top, w, d, ("unit", "unit", "vent", "tank", "mast") if h > 3 else ("unit", "vent", "vent"))
for a in (-1, 1):
    for i in range(3):
        put("unit", a * (6 + i * 3.4), 17 + (i % 2) * 5 - 2.5, 8.62, 0, 1.15)
project_roofs = []                                             # stand on buildings that grow, so they keep their building's number
for i, (x, y, w, d, h, dl) in enumerate(Y.PROJECT):
    for a, b, kind in ((-.25, -.22, "unit"), (.25, .2, "unit"), (.26, -.24, "vent"), (-.24, .24, "mast" if h > 6 else "vent")):
        project_roofs.append([i, kind, round(a * w, 3), round(-b * d, 3), h])

LOTS = Y.city()


def free(x, y, m=.12):
    """Not on a lot, the plot or the hall."""
    if abs(x - px) < ph + .4 and abs(y - py) < ph + .4 or abs(x) < 18 and 5 < y < 29:
        return False
    return all(abs(x - a) > (w + .7) / 2 + m or abs(y - b) > (d + .7) / 2 + m for a, b, w, d, *_ in LOTS)


# the avenue: planters with trees and lamps in turn, clear of the cross streets and the gold path
for side in (-1, 1):
    k = 0
    y = -58.
    while y < 3:
        cross = abs((y - 2 + 4) % 8 - 4) < 1.15 or abs(y + 14) < 2.4
        if not cross:
            if k % 3 == 1:
                put("lamp", side * 2.95, y, .02, math.pi if side > 0 else 0, 1.25)
            else:
                put("planter", side * 3.05, y, .02)
                put("tree", side * 3.05, y, .1, r() * 6.28, .85 + r() * .4)
            k += 1
        y += 1.35
# the other streets: a lamp and a tree near the corners of the blocks, where there is room
for i in range(-7, 8):
    for j in range(-7, 8):
        cx, cy = i * 8, -(j * 8 - 2)
        if i == 0 or math.hypot(cx, cy) > 57:
            continue
        for a, b, kind in ((.68, .68, "lamp"), (-.7, 2.1, "tree"), (.7, -2.4, "tree"), (-.68, -.68, "lamp"), (2.3, .7, "tree")):
            if free(cx + a, cy + b, .1):
                put(kind, cx + a, cy + b, .02, 0 if kind == "lamp" and a < 0 else math.pi if kind == "lamp" else r() * 6.28, .8 + r() * .35 if kind == "tree" else 1)
# cars: street, lane, start, speed (web: x0, z0, x1, z1, start, speed, colour)
cars = []
for x0, y0, x1, y1, _, _ in Y.streets():
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 14 or abs(x0) < 3 and abs(x1) < 3:
        continue
    for lane in (-1, 1):
        for _ in range(1 + (L > 60)):
            ux, uy = (x1 - x0) / L * lane, (y1 - y0) / L * lane
            ox, oy = uy * .27, -ux * .27                         # drive on the right
            a, b = ((x0, y0), (x1, y1)) if lane > 0 else ((x1, y1), (x0, y0))
            cars.append([round(v, 3) for v in (a[0] + ox, -(a[1] + oy), b[0] + ox, -(b[1] + oy), r(), (1.1 + r() * 1.2) / L, r())])
(APP / "src/experiences/LCG07-Government/story/details.json").write_text(
    json.dumps(dict(spots=spots, roofs=project_roofs, slabs=[[p[2], p[3], p[4]] for p in Y.PROJECT], cars=cars), separators=(",", ":")), encoding="utf-8")

# ------------------------------------------------------------------ small parts from Sculta
before = set(D.objects)
bpy.ops.import_scene.gltf(filepath=str(ASM / "Sculta/Exports/WLD-03_details_v001.glb"))
for o in [o for o in D.objects if o not in before]:
    if o.type == "MESH":
        w = o.matrix_world.copy()
        o.parent = None
        o.data.transform(w)
        o.matrix_world = Matrix()
        o.name = o.data.name = o.name.split(".")[0]
        kind = o.name.rsplit("_", 1)[1]
        o.data.materials.clear()
        o.data.materials.append(material({"steel": "SILVER_DARK", "stone": "SLAB", "glass": "GLASS", "graphite": "GRAPHITE", "dark": "SLAB", "paint": "SILVER"}.get(kind, "INLAY")))
        for c in list(o.users_collection):
            c.objects.unlink(o)
        K.objects.link(o)
for o in [o for o in D.objects if o not in before and o.type != "MESH"]:
    D.objects.remove(o)


# ------------------------------------------------------------------ figures: standing people, smooth forms, 2.14 high like the part they replace
def person(name, pose):
    """pose: left hand, right hand, left foot, right foot offsets, turn of the head."""
    mb = D.metaballs.new(name)
    mb.resolution, mb.render_resolution, mb.threshold = .032, .032, .35
    o = D.objects.new(name, mb)
    S.collection.objects.link(o)

    def ball(p, rad, sx=1., sy=1., sz=1.):
        e = mb.elements.new(type="ELLIPSOID")
        e.co, e.radius, e.size_x, e.size_y, e.size_z, e.stiffness = p, rad * 1.45, sx, sy, sz, 2.2

    def limb(a, b, ra, rb, n):
        for i in range(n + 1):
            t = i / n
            ball(Vector(a).lerp(Vector(b), t), ra + (rb - ra) * t)
    lh, rh, lf, rf, look = pose
    # legs and shoes
    for s, f in ((-1, lf), (1, rf)):
        hip, knee, foot = Vector((s * .1, 0, 1.06)), Vector((s * .115 + f[0] * .5, f[1] * .5 - .015, .58)), Vector((s * .12 + f[0], f[1], .1))
        limb(hip, knee, .115, .08, 6)
        limb(knee, foot, .08, .058, 7)
        limb(foot + Vector((0, .02, -.045)), foot + Vector((s * .02, -.15, -.055)), .055, .045, 3)
    # jacket: hips, waist, chest, shoulders
    for z, w, d, rad in ((1.02, 1.0, .72, .165), (1.12, .98, .7, .17), (1.22, .92, .66, .168), (1.33, .96, .66, .175), (1.44, 1.06, .68, .182), (1.54, 1.14, .66, .178), (1.62, 1.1, .6, .15)):
        ball((0, 0, z), rad, w, d, .8)
    for s, h in ((-1, lh), (1, rh)):
        sh, hand = Vector((s * .225, 0, 1.6)), Vector(h)
        mid = (sh + hand) / 2
        reach = (hand - sh).length
        bend = math.sqrt(max(0, .33 ** 2 - (reach / 2) ** 2)) if reach < .66 else 0
        elbow = mid + Vector((s * bend * .55, bend * .8, -bend * .2))
        ball(sh, .082)
        limb(sh, elbow, .072, .058, 5)
        limb(elbow, hand, .055, .042, 5)
        ball(hand, .046, .8, 1, 1.25)
    limb((0, 0, 1.68), (0, -.012, 1.8), .058, .056, 3)
    ball((look * .02, -.02, 1.95), .118, .82, .95, 1.12)
    ball((look * .03, -.055, 1.885), .075, .8, .9, .9)
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(o)
    lo, hi = min(v.co.z for v in me.vertices), max(v.co.z for v in me.vertices)
    me.transform(Matrix.Diagonal((1, 1, 1, 1)) @ Matrix.Scale(2.14 / (hi - lo), 4) @ Matrix.Translation((0, 0, -lo)))
    me.shade_smooth()
    me.materials.clear()
    me.materials.append(D.materials["LCG07_SILVER_DARK"])
    old = D.objects.get(name)
    if old:
        D.objects.remove(old)
    n = D.objects.new(name, me)
    D.collections["LCG07_Kit"].objects.link(n)
    bpy.context.view_layer.objects.active = n
    count = len(me.polygons)
    m = n.modifiers.new("d", "DECIMATE")
    m.ratio = min(1, 3600 / (count * 2))
    with bpy.context.temp_override(object=n, active_object=n, selected_objects=[n]):
        bpy.ops.object.modifier_apply(modifier="d")
    size = [round(max(v.co[i] for v in n.data.vertices) - min(v.co[i] for v in n.data.vertices), 2) for i in range(3)]
    print("PERSON", name, "size", size, "polygons", len(n.data.polygons))


person("k_person", ((-.3, -.03, 1.0), (.3, -.03, 1.0), (-.03, .03, 0), (.03, -.03, 0), 0))
person("k_person_b", ((-.12, -.27, 1.26), (.1, -.29, 1.3), (-.05, -.05, 0), (.02, .05, 0), .6))        # holding a tablet
person("k_person_c", ((-.3, .02, 1.0), (.2, -.36, 1.42), (-.02, .06, 0), (.05, -.06, 0), -.6))        # pointing something out
bpy.ops.mesh.primitive_cube_add(size=1)
tablet = bpy.context.object
tablet.data.transform(Matrix.Translation((0, -.36, 1.4)) @ Matrix.Rotation(math.radians(-55), 4, "X") @ Matrix.Diagonal((.34, .24, .014, 1)))
tablet.name = tablet.data.name = "k_tablet"
tablet.data.materials.append(D.materials["LCG07_GLASS"])

# ------------------------------------------------------------------ tree: trunk, branches, and leaves as small bent cards
r = Y.rng(5)
verts, faces = [], []


def stick(a, b, ra, rb, sides=6):
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    u = t.orthogonal().normalized()
    w = t.cross(u)
    base = len(verts)
    for p, rad in ((a, ra), (b, rb)):
        verts.extend([tuple(p + (u * math.cos(k * 2 * math.pi / sides) + w * math.sin(k * 2 * math.pi / sides)) * rad) for k in range(sides)])
    faces.extend([(base + k, base + (k + 1) % sides, base + sides + (k + 1) % sides, base + sides + k) for k in range(sides)])


stick((0, 0, 0), (.01, 0, .5), .034, .024)
tips = []
for k in range(7):
    g, up = k * 2.4, .42 + k * .035
    tip = (math.cos(g) * (.26 - k * .015), math.sin(g) * (.26 - k * .015), .74 + k * .045)
    stick((0, 0, up), tip, .016, .006, 5)
    tips.append(Vector(tip))
trunk = mesh("d_tree_trunk", verts, faces, "SLAB", K)
trunk.data.shade_smooth()
verts, faces = [], []
for k in range(340):
    c = tips[int(r() * 7)] if r() < .75 else Vector((0, 0, .86))
    g, e, m = r() * 6.283, math.asin(2 * r() - 1), .06 + .15 * r() ** .5
    out = Vector((math.cos(g) * math.cos(e), math.sin(g) * math.cos(e), math.sin(e) * .85))
    p = c + out * m
    n = (out + Vector((r() - .5, r() - .5, r() - .2)) * .9).normalized()
    u = n.orthogonal().normalized()
    u = (Matrix.Rotation(r() * 6.283, 3, n) @ u) * (.04 + .018 * r())
    w = n.cross(u) * .62
    b = len(verts)
    verts += [tuple(p - u), tuple(p + w + n * .006), tuple(p + u), tuple(p - w + n * .006)]
    faces += [(b, b + 1, b + 2, b + 3)]
leaves = mesh("d_tree_leaves", verts, faces, "SLAB", K)
# leaves are lit as part of a round crown, not as single cards
centre = Vector((0, 0, .84))
leaves.data.normals_split_custom_set([tuple((leaves.data.vertices[lp.vertex_index].co - centre).normalized()) for lp in leaves.data.loops])


# ------------------------------------------------------------------ texture coordinates: box projection, 2 m a tile, kept near 0 so compression stays exact
def box_uv(o, tile=2.):
    me = o.data
    n = len(me.loops)
    if not n:
        return
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    co = np.empty(len(me.vertices) * 3, "f")
    me.vertices.foreach_get("co", co)
    vi, start, total = np.empty(n, "i"), np.empty(len(me.polygons), "i"), np.empty(len(me.polygons), "i")
    me.loops.foreach_get("vertex_index", vi)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", total)
    nor = np.empty(len(me.polygons) * 3, "f")
    me.polygons.foreach_get("normal", nor)
    p, ax = co.reshape(-1, 3)[vi] / tile, np.abs(nor.reshape(-1, 3)).argmax(1)
    order = np.argsort(start)
    poly = np.empty(n, "i")
    poly[:] = np.repeat(order, total[order])
    a = ax[poly]
    uv = np.where((a == 0)[:, None], p[:, [1, 2]], np.where((a == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]]))
    low = np.full((len(start), 2), 1e9, "f")
    np.minimum.at(low, poly, uv)
    uv = uv - np.floor(low)[poly]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype("f").ravel())


TEXTURED = ("GLASS", "GRAPHITE", "SILVER", "SILVER_DARK", "SLAB", "SHEET")
for o in list(S.objects):
    if o.type == "MESH" and o.data.materials and o.data.materials[0].name.split("_", 1)[1] in TEXTURED:
        box_uv(o)

# ------------------------------------------------------------------ textures, all seamless, drawn from seeded noise
rng = np.random.default_rng(7)


def save(name, rgb, quality=88):
    h, w = rgb.shape[:2]
    im = D.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    px4 = np.ones((h, w, 4), "f")
    px4[..., :3] = np.clip(rgb, 0, 1)[::-1]
    im.pixels.foreach_set(px4.ravel())
    s = S.render.image_settings
    s.file_format, s.quality, s.color_mode = "WEBP", quality, "RGB"
    S.view_settings.view_transform = "Raw"
    im.file_format = "WEBP"
    path = TEX / f"{name}.webp"
    im.save(filepath=str(path), quality=quality)
    print("TEXTURE", name, w, h, "KB", path.stat().st_size // 1024)
    D.images.remove(im)


def noise(n, lo, hi, stretch=1.):
    """Seamless noise with details between lo and hi waves per tile; stretch > 1 draws it out along x."""
    fx, fy = np.meshgrid(np.fft.fftfreq(n) * n * stretch, np.fft.fftfreq(n) * n)
    f = np.hypot(fx, fy)
    band = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1), 0)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * band).real
    return (a - a.mean()) / a.std()


def normal(height, strength):
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength, (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * strength
    v = np.dstack([-dx, -dy, np.ones_like(dx)])
    return v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5


N = 512
smudge = noise(N, 1, 9)
brush = noise(N, 6, 250, 14)
grain = noise(N, 20, 250)
save("metal_rough", np.repeat((.72 + .1 * smudge + .07 * brush)[..., None], 3, 2))
save("metal_normal", normal(brush * .8 + grain * .15, .055), 90)
pits = np.clip(noise(N, 10, 90) - 1.5, 0, 1)
save("stone_rough", np.repeat((.78 + .1 * smudge - .2 * pits)[..., None], 3, 2))
save("stone_normal", normal(grain * .5 - pits * 3 + noise(N, 3, 30) * .4, .12), 90)

# the rooms behind the windows: 4 x 2 small offices seen from outside
cw, ch = 256, 288
atlas = np.zeros((ch * 2, cw * 4, 3), "f")
yy, xx = np.mgrid[0:ch, 0:cw] / np.array([ch, cw]).reshape(2, 1, 1)
for k in range(8):
    warm = np.array([(1, .95, .88), (.9, .96, 1.), (1, .92, .82), (.84, .93, 1.)][k % 4])
    m = .17                                                    # back wall inset: a simple one point perspective
    depth = np.minimum(1, np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) / m)
    ceil_, floor_ = (yy < np.minimum(xx, 1 - xx)) & (yy < m), (1 - yy < np.minimum(xx, 1 - xx)) & (1 - yy < m)
    img = np.repeat((.42 + .16 * (1 - yy))[..., None], 3, 2)
    img[ceil_] = .62
    img[floor_] = .2
    side = (depth < 1) & ~ceil_ & ~floor_
    img[side] *= .72
    for a in (.24, .5, .76):                                   # ceiling lights
        img[(np.abs(xx - a) < .07) & (np.abs(yy - .085) < .022)] = 1.9
    if k % 4 != 3:                                             # desk, screens, chair backs
        img[(np.abs(yy - .72) < .012) & (xx > .14) & (xx < .86)] = .3
        img[(yy > .73) & (yy < .9) & ((np.abs(xx - .2) < .012) | (np.abs(xx - .8) < .012))] = .12
        for a in (.34, .62) if k % 2 else (.5,):
            img[(np.abs(xx - a) < .085) & (np.abs(yy - .62) < .06)] = (.1, .16, .24)
            img[(np.abs(xx - a) < .07) & (np.abs(yy - .62) < .047)] = (.45, .75, 1.05)
    if k in (1, 4, 6):                                         # somebody at work
        a = (.76, .3, .5)[(1, 4, 6).index(k)]
        img[(np.hypot((xx - a) / .042, (yy - .47) / .05) < 1) | ((np.hypot((xx - a) / .09, (yy - .68) / .16) < 1) & (yy < .84))] = .07
    if k in (2, 5):                                            # shelves
        for b in (.36, .46, .56):
            img[(np.abs(yy - b) < .006) & (xx > .22) & (xx < .8)] = .2
            for a in np.arange(.24, .78, .035):
                if rng.random() < .75:
                    img[(np.abs(xx - a) < .012) & (yy < b) & (yy > b - .03 - .04 * rng.random())] = rng.uniform(.12, .5, 3)
    if k in (3, 7, 0):                                         # blinds, part way down
        end = (.55, .3, .8)[(3, 7, 0).index(k)]
        slat = (yy * 38) % 1
        img = np.where(((yy < end) & (slat < .72))[..., None], .5 + .15 * slat[..., None], img)
    img = img * warm * (.72 + .28 * depth[..., None])
    atlas[(k // 4) * ch:(k // 4 + 1) * ch, (k % 4) * cw:(k % 4 + 1) * cw] = img / 1.9
save("rooms", atlas, 90)

# the ground: 125.6 m across, asphalt, pavements, crossings, lane marks and the pools of light under the lamps
G, R0 = 3072, 62.8
gx, gy = np.meshgrid((np.arange(G) + .5) / G * 2 * R0 - R0, R0 - (np.arange(G) + .5) / G * 2 * R0)          # Blender x, y
tilen = np.tile(noise(N, 8, 250), (6, 6))
big = np.tile(noise(N, 1, 6), (6, 6))
base = .085 + .012 * tilen + .008 * big                        # pavement slabs
joint = (np.abs((gx * 2.5) % 1 - .5) > .47) | (np.abs((gy * 2.5) % 1 - .5) > .47)
base = np.where(joint, base * .62, base)
dx, dy = np.abs((gx + 4) % 8 - 4), np.abs((gy - 2 + 4) % 8 - 4)                                             # distance to the nearest street line
dx = np.where(np.abs(gx) < 4, 9, dx)
road_x, road_y, avenue = dx < .5, dy < .5, np.abs(gx) < 2.55
in_hall = (np.abs(gx) < 19) & (gy > 5) & (gy < 29)
plot = (np.abs(gx - px) < ph) & (np.abs(gy - py) < ph)
road = (road_x | road_y | avenue) & ~in_hall & ~plot
kerb = ((dx < .56) | (dy < .56) | (np.abs(gx) < 2.62)) & ~road & ~in_hall & ~plot
base = np.where(road, .03 + .007 * tilen + .004 * big, base)
base = np.where(kerb, .17, base)
cross = (road_x & road_y) | (avenue & road_y)
white = np.zeros((G, G), bool)
for d, o in ((dx, dy), (dy, dx)):
    white |= (d < .5) & (o > .58) & (o < .92) & (((d * 9) % 1) < .55)                                       # zebra crossings
white |= avenue & (dy > .58) & (dy < 1.0) & ((np.abs(gx) * 4 % 1) < .55)
white |= avenue & (np.abs(np.abs(gx) - 1.25) < .03) & ((gy * .9) % 1 < .55) & (dy > 1.1)
white |= avenue & (np.abs(np.abs(gx) - 2.42) < .02)
base = np.where(white & road & ~cross, .3 + .05 * tilen, base)
rgb = np.repeat(base[..., None], 3, 2) * np.array([.94, 1., 1.08])
pool = np.zeros((G, G), "f")
for x, _, z, turn, size in spots["lamp"]:
    cx, cy = x + math.cos(turn) * .25 * size, -z
    i0, j0, w = int((cx + R0) / (2 * R0) * G), int((R0 - cy) / (2 * R0) * G), 62
    a, b, c, e = max(0, j0 - w), min(G, j0 + w), max(0, i0 - w), min(G, i0 + w)
    pool[a:b, c:e] += np.exp(-((gx[a:b, c:e] - cx) ** 2 + (gy[a:b, c:e] - cy) ** 2) / .62)
save("ground", np.clip(rgb, 0, 1) ** (1 / 2.2), 82)
wet = np.clip(.5 + .16 * big, .2, .9)
small = lambda a: a.reshape(G // 3, 3, G // 3, 3).mean((1, 3))                                             # noqa: E731
save("ground_pool", np.repeat(small(np.clip(pool, 0, 1))[..., None], 3, 2) * np.array([.9, .97, 1.05]), 86)
save("ground_rough", np.repeat(small(np.where(road, wet, .78))[..., None], 3, 2), 86)

# the sky at dusk: deep navy, a band of city glow, thin cloud, and the far city
w, h = 2048, 1024
el = (.5 - (np.arange(h) + .5) / h)[:, None] * math.pi           # elevation, up is positive
t = np.clip(el / (math.pi / 2), 0, 1)
sky = np.array([.0016, .004, .011]) * np.ones((h, w, 1)) + np.exp(-t * 7)[..., None] * np.array([.006, .021, .052]) + np.exp(-t * 28)[..., None] * np.array([.028, .045, .062])
cloud = np.tile(np.kron(noise(N, 2, 40, .3), np.ones((2, 2))), (1, 2))
cloud = np.clip(cloud - .2, 0, 2) * np.exp(-((t - .16) / .14) ** 2)
sky += cloud[..., None] * np.array([.003, .007, .014])
for _ in range(900):
    i, j = rng.integers(0, w), int(h / 2 - (h / 2) * (rng.random() ** .7) * .9 - 60)
    if 0 <= j < h:
        sky[j, i] += rng.random() ** 3 * .5
for _ in range(1100):                                           # far towers with a few lit windows
    i, ww, hh = rng.integers(0, w), rng.integers(3, 10), int(3 + 13 * rng.random() ** 3)
    shade = np.array([.004, .009, .018]) * rng.uniform(.7, 1.6)
    top = h // 2 - hh
    sky[top:h // 2 + 6, i:i + ww] = shade
    lit = rng.random((h // 2 + 6 - top, min(ww, w - i))) < .045
    sky[top:h // 2 + 6, i:i + ww][lit] = np.array([.11, .15, .19]) * rng.uniform(.3, 1)
sky[h // 2 + 6:] = (.004, .008, .015)
save("sky", np.clip(sky, 0, 1) ** (1 / 2.2), 90)


# ------------------------------------------------------------------ export
def tris(objs):
    return sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)


world = [o for o in S.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in world:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "world.glb"), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                          export_vertex_color="ACTIVE", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                          export_draco_position_quantization=16, export_draco_texcoord_quantization=12, export_draco_color_quantization=12)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
print("WORLD MB", round((OUT / "world.glb").stat().st_size / 1e6, 2), "triangles", tris(world), "windows", n_win)
print("HEAVY", sorted(((tris([o]), o.name) for o in world), reverse=True)[:12])
print("SPOTS", {k: len(v) for k, v in spots.items()}, "cars", len(cars), "roofs", len(project_roofs))
