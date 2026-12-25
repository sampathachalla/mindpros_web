"""LCG07: assembles the Sculta parts, adds windows, light lines and gold paths, saves the .blend and exports the web models. No render.
blender -b --factory-startup --python-exit-code 3 -P build_world.py -- v001 REPO_APP_DIR
Writes LCG07_world_<v>.blend beside this folder and, into <app>/public/cinematic/LCG07/_group/<v>/: world.glb, monitor.glb, boards.glb;
into <app>/src/experiences/LCG07-Government/story/: story.json (clocks, camera, paths). Existing .blend versions are never overwritten.
Light-line meshes carry their data for the web material: UV0 = along 0..1, across -1..1; UV1 = length; colour = brightness, delay, flow seed."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_parts  # noqa: E402
import story as Y  # noqa: E402

V, APP = sys.argv[sys.argv.index("--") + 1:][:2]
ASM, APP = HERE.parent, Path(APP)
BLEND = ASM / f"LCG07_world_{V}.blend"
OUT = APP / f"public/cinematic/LCG07/_group/{V}"
STORY = APP / "src/experiences/LCG07-Government/story/story.json"
MONITOR = r"F:\mindpros\03_Asset_Library\05_Displays\DSP-002_Government_Monitor\04_Blender\DSP-002_monitor_v001.blend"
MASTER = r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend"
if BLEND.exists():
    sys.exit(f"ERROR refusing to overwrite {BLEND}")
OUT.mkdir(parents=True, exist_ok=True)
STORY.parent.mkdir(parents=True, exist_ok=True)


def desk_camera():
    """Where the site's own zoom on the portrait monitor ends (fly_to.py, item monitor-left), in the monitor's frame."""
    from bpy_extras.object_utils import world_to_camera_view as view
    bpy.ops.wm.open_mainfile(filepath=MASTER, load_ui=False)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
    cam = bpy.data.objects.new("CAM", bpy.data.objects["CAM_MASTER"].data.copy())
    s.collection.objects.link(cam)
    cam.data.lens, cam.data.shift_y = 35, 0
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects
           if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render and o.name.startswith("AST_007_") and "cable" not in o.name for c in o.bound_box]
    centre = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    d = Vector((.34, -.94, 0)).normalized()
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    lo, hi = .12, 3.0
    for _ in range(24):
        mid = (lo + hi) / 2
        cam.location = centre + d * mid
        bpy.context.view_layer.update()
        q = [view(s, cam, p) for p in pts]
        size = max(max(v.x for v in q) - min(v.x for v in q), max(v.y for v in q) - min(v.y for v in q))
        lo, hi = (mid, hi) if min(v.z for v in q) <= .02 or size > .9 else (lo, mid)
    screen = bpy.data.objects["AST_007_Screen"]
    corners = [screen.matrix_world @ Vector(c) for c in screen.bound_box]
    c = sum(corners, Vector()) / 8
    yaw = bpy.data.objects["AST_007_Display_Government"].matrix_world.to_euler().z
    local = Matrix.Rotation(-yaw, 4, "Z") @ Matrix.Translation(-c)
    pos, aim = local @ (centre + d * hi), local @ centre
    fov = math.degrees(2 * math.atan(math.tan(cam.data.angle_x / 2) * 9 / 16))
    web = local @ bpy.data.objects["AST_008_Webcam"].matrix_world.translation
    return dict(pos=yup(pos), look=yup(aim), fov=round(fov, 3), webcam=yup(web))


def yup(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


desk = desk_camera()
bpy.ops.wm.read_factory_settings(use_empty=True)
S, D = bpy.context.scene, bpy.data
S.unit_settings.system = "METRIC"


def mat(name, rgb, rough, metal, emit=0):
    m = D.materials.get("LCG07_" + name) or D.materials.new("LCG07_" + name)
    m.use_nodes = True
    i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value, i["Roughness"].default_value, i["Metallic"].default_value = (*rgb, 1), rough, metal
    if emit:
        i["Emission Color"].default_value, i["Emission Strength"].default_value = (*rgb, 1), emit
    m.diffuse_color = (*rgb, 1)
    return m


# the site's hardware look: graphite, black glass, brushed silver, sky-blue light, one gold signal
for a in (("GLASS", (.006, .009, .014), .12, .2), ("GRAPHITE", (.035, .040, .048), .42, .85), ("SILVER", (.52, .55, .60), .30, 1), ("SILVER_DARK", (.17, .19, .22), .34, 1),
          ("SLAB", (.012, .015, .020), .30, .6), ("SHEET", (.012, .020, .038), .35, .5), ("RIM", (.2, .66, .97), .5, 0, 2), ("INLAY", (.2, .66, .97), .5, 0, 2),
          ("GOLDLINE", (1, .56, .16), .5, 0, 2), ("SIGNAL", (.2, .66, .97), .5, 0, 2)):
    mat(*a)


def collection(name):
    c = D.collections.new(name)
    S.collection.children.link(c)
    return c


def bring(path, coll):
    """Import a Sculta GLB, join its parts per material (city) or keep them single (kit)."""
    before = set(D.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in D.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        w = o.matrix_world.copy()
        o.parent = None
        o.data.transform(w)
        o.matrix_world = Matrix()
        name = "LCG07_" + o.data.materials[0].name.split(".")[0]
        o.data.materials.clear()
        o.data.materials.append(D.materials[name])
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    for o in new:
        if o.type != "MESH":
            D.objects.remove(o)
    return meshes


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]


def quads(name, coll, rows):
    """rows: four corners, length, brightness, delay, seed. One mesh with the light-line data."""
    me = D.meshes.new(name)
    me.from_pydata([p for r in rows for p in r[0]], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(rows))])
    uv, ln = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Length")
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for i, (_, length, bright, delay, seed) in enumerate(rows):
        for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i * 4 + k].uv, ln.data[i * 4 + k].uv = c, (length, 0)
            col.data[i * 4 + k].color = (bright, delay, seed, 1)
    me.color_attributes.active_color = col
    me.materials.append(D.materials["LCG07_SIGNAL"])
    o = D.objects.new(name, me)
    coll.objects.link(o)
    return o


def line(a, b, w, delay=0, seed=.3, bright=1, up=False):
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = Vector((0, 0, 1)) if up else Vector((1, 0, 0)) if abs(t.z) > .9 else t.cross(Vector((0, 0, 1))).normalized()
    s = s * w / 2
    return [a - s, b - s, b + s, a + s], (b - a).length, bright, delay, seed


def windows(name, coll, towers, seed, share):
    """Small lit panes on the front, left and right sides; the camera never sees the backs."""
    r, rows = Y.rng(seed), []
    for x, y, z, w, d, h in towers:
        nz = int((h - .25) / .62)
        for face in range(3):
            span = w if face == 0 else d
            nx = int((span - .35) / .56)
            for i in range(nx):
                for j in range(nz):
                    if r() > share:
                        continue
                    u, v, b = (i - (nx - 1) / 2) * .56, z + .32 + j * .62, .25 + .75 * r() ** 2
                    if face == 0:
                        c = [(x + u + sx * .15, y - d / 2 - .012, v + sz * .17) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    else:
                        q = 1 if face == 1 else -1
                        c = [(x + q * (w / 2 + .012), y + q * (u + sx * .15), v + sz * .17) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    rows.append((c, 0, b, 0, r()))
    return quads(name, coll, rows), len(rows)


def curve_points(pts, n):
    """Centripetal Catmull-Rom through the points, n samples evenly spaced along its length (as in the guide)."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    dense = []
    for i in range(1, len(P) - 2):
        p = P[i - 1:i + 3]
        k = [0.0]
        for a, b in zip(p, p[1:]):
            k.append(k[-1] + max(1e-4, (b - a).length ** .5))
        for s in range(40):
            t = Y.mix(k[1], k[2], s / 40)

            def lerp(a, b, ta, tb):
                return a * ((tb - t) / (tb - ta)) + b * ((t - ta) / (tb - ta))
            a1, a2, a3 = (lerp(p[j], p[j + 1], k[j], k[j + 1]) for j in range(3))
            dense.append(lerp(lerp(a1, a2, k[0], k[2]), lerp(a2, a3, k[1], k[3]), k[1], k[2]))
    return even(dense + [P[-2]], n)


def even(pts, n):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    out, i = [], 0
    for s in range(n):
        x = L[-1] * s / (n - 1)
        while i < len(L) - 2 and L[i + 1] < x:
            i += 1
        out.append(pts[i].lerp(pts[i + 1], (x - L[i]) / max(1e-9, L[i + 1] - L[i])))
    return out, L[-1]


def tube(name, coll, pts, length, radius, sides=8):
    verts, faces, us = [], [], []
    n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((0, 0, 1))
        a = t.cross(ref).normalized()
        b = t.cross(a)
        for k in range(sides):
            g = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(g) + b * math.sin(g)) * radius)
            us.append(i / (n - 1))
    for i in range(n - 1):
        for k in range(sides):
            q = (k + 1) % sides
            faces.append((i * sides + k, i * sides + q, (i + 1) * sides + q, (i + 1) * sides + k))
    me = D.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv, ln = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Length")
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for lp in me.loops:
        uv.data[lp.index].uv, ln.data[lp.index].uv, col.data[lp.index].color = (us[lp.vertex_index], .5), (length, 0), (1, 0, .5, 1)
    me.color_attributes.active_color = col
    me.materials.append(D.materials["LCG07_SIGNAL"])
    o = D.objects.new(name, me)
    coll.objects.link(o)
    return o


# ------------------------------------------------------------------ city
C = collection("LCG07_City")
parts = bring(ASM / f"Sculta/Exports/WLD-01_city_{V}.glb", C)
by = {}
for o in parts:
    by.setdefault(o.data.materials[0].name.split("_", 1)[1].lower(), []).append(o)
for k, objs in by.items():
    join(objs, "city_" + k)
make_parts.city()
_, n_win = windows("city_windows", C, make_parts.TOWERS + [(a * 8.6, 17, 1.5, 9.2, 11.6, 6.4) for a in (-1, 1)] + [(0, 17, 9.13, 12.8, 6.8, 2.97)], 23, .34)
quads("city_streets", C, [line((a, b, .06), (c, d, .06), w, 0, s) for a, b, c, d, s, w in Y.streets()])
px, py, ph = Y.PLOT
q = ph - .15
ring = [(px - q, py + q), (px + q, py + q), (px + q, py - q), (px - q, py - q)]
quads("plot_edge", C, [line((*ring[i], .08), (*ring[(i + 1) % 4], .08), .16, 0, .4) for i in range(4)])

# ------------------------------------------------------------------ the project on the plot
P = collection("LCG07_Project")
rows = []
for i, (x, y, w, d, h, dl) in enumerate(Y.PROJECT):
    X, Z = px + x, py + y
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.transform(Matrix.Translation((0, 0, h / 2)) @ Matrix.Diagonal((w, d, h, 1)))
    mod = o.modifiers.new("b", "BEVEL")
    mod.width, mod.segments = .07, 2
    bpy.ops.object.modifier_apply(modifier="b")
    o.name = o.data.name = f"project_{i}"
    o.location = (X, Z, 0)
    o.data.materials.append(D.materials["LCG07_GLASS"])
    for c in list(o.users_collection):
        c.objects.unlink(o)
    P.objects.link(o)
    win, _ = windows(f"project_{i}_windows", P, [(0, 0, 0, w, d, h)], 50 + i, .5)
    win.location = (X, Z, 0)
    a, b, c, e = X - w / 2, X + w / 2, Z + d / 2, Z - d / 2
    box4, dq = [(a, c), (b, c), (b, e), (a, e)], .25 + dl
    rows += [line((*box4[k], .12), (*box4[(k + 1) % 4], .12), .12, dq, .2, 1.4) for k in range(4)]
    rows += [line((*p, .1), (*p, h * .35), .06, dq + .2, .2, 1.1) for p in box4]
for i in range(-3, 4):
    rows += [line((px - 7.6, py - i * 2.4, .1), (px + 7.6, py - i * 2.4, .1), .035, abs(i) * .05, .2, .6),
             line((px + i * 2.4, py + 7.6, .1), (px + i * 2.4, py - 7.6, .1), .035, abs(i) * .05 + .05, .2, .6)]
quads("blueprint", P, rows)
quads("team_links", P, [line((px + Y.TEAM[a][0], py + Y.TEAM[a][1], 1.2), (px + Y.TEAM[b][0], py + Y.TEAM[b][1], 1.2), .07, i * .05, .8) for i, (a, b) in enumerate(Y.LINKS)])

# ------------------------------------------------------------------ colonnade clauses and hall floor lines
H = collection("LCG07_Hall")
r, rows = Y.rng(31), []
for i in range(10):
    for a in (-1, 1):
        for k in range(7):
            if k != 3:
                n = 1.1 + r() * 1.9
                y = 138 + i * 4.7 + .95
                rows.append(line((a * 5.8, y, 6.9 - k * .72), (a * 5.8, y + n, 6.9 - k * .72), .07 if k else .14, i * .072 + .3 + k * .03, .3, 1, True))
quads("clauses", H, rows)
quads("hall_lines", H, [line((a * 2.6, 128, .06), (a * 2.6, 198, .06), .1, 0, .3) for a in (-1, 1)])

# ------------------------------------------------------------------ gold paths
G = collection("LCG07_Gold")
gold = {"thread_1": [(0, -26, .35), (0, -20, .35), (0, -15.4, .35), (1.4, -14.1, .35), (4, -14, .35), (7.4, -14, .35)],
        "thread_2": [(7.4, -14, .35), (4, -13.8, .35), (1.2, -13.2, .35), (0, -11, .35), (0, 0, .4), (0, 10, 1.2), (0, 24, 1.6), (0, 40, 1.2), (0, 62, .8), (0, 90, .8),
                     (0, 108, .6), (3, 117, 1.2), (3, 119.6, 5)],
        "thread_3": [(3, 119.6, 5), (3, 126, 4), (0, 134, 1.2), (0, 150, .6), (0, 175, .5), (0, 190, .4), (0, 196, .2)]}
for i, x in enumerate(Y.HX):
    gold[f"fork_{i}"] = [(0, 196, .12), (x * .25, 199, .12), (x * .85, 202.5, .12), (x, 206, .12), (x, 208.2, .12)]
paths = {}
for name, pts in gold.items():
    p, length = curve_points(pts, 260 if name == "thread_2" else 140)
    tube(name, G, p, length, .05 if "fork" in name else .07)
    if "thread" in name:
        paths[name] = [yup(v) for v in p]
border, length = even([Vector((Y.TEX[0] + x, Y.TEX[1] - .75, Y.TEX[2] + z)) for x, z in Y.TX + Y.TX[:1]], 420)
tube("texas_border", G, border, length, .06)

# ------------------------------------------------------------------ ribbon cable over the way, single parts
R = collection("LCG07_Bridge")
mid, _ = curve_points([(-60, 70, -6), (-30, 74, 9), (-8, 76, 18), (14, 78, 16.5), (36, 80, 6), (64, 84, -8)], 90)
verts, faces = [], []
for wire in range(24):                                     # 24 round wires side by side
    off, base = (wire - 11.5) * .38, len(verts)
    for i, p in enumerate(mid):
        t = (mid[min(89, i + 1)] - mid[max(0, i - 1)]).normalized()
        up = Vector((0, 1, 0)).cross(t).normalized()
        for k in range(6):
            g = 2 * math.pi * k / 6
            verts.append(p + Vector((0, off + .17 * math.cos(g), 0)) + up * .17 * math.sin(g))
    faces += [(base + i * 6 + k, base + i * 6 + (k + 1) % 6, base + (i + 1) * 6 + (k + 1) % 6, base + (i + 1) * 6 + k) for i in range(89) for k in range(6)]
me = D.meshes.new("ribbon")
me.from_pydata(verts, [], faces)
me.shade_smooth()
me.materials.append(D.materials["LCG07_GRAPHITE"])
R.objects.link(D.objects.new("ribbon", me))
kit = bring(ASM / f"Sculta/Exports/WLD-02_kit_{V}.glb", collection("LCG07_Kit"))
for o in kit:
    o.name = o.data.name = o.name.split(".")[0]


def tris(objs):
    return sum(len(p.vertices) - 2 for o in objs if o.type == "MESH" for p in o.data.polygons)


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                              export_vertex_color="ACTIVE", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                              export_draco_position_quantization=16, export_draco_texcoord_quantization=14, export_draco_color_quantization=12)
    print(f"EXPORT {path.name} objects {len(objs)} triangles {tris(objs)} MB {path.stat().st_size / 1e6:.2f}")


world = [o for o in S.objects if o.type == "MESH"]
export(OUT / "world.glb", world)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)

# ------------------------------------------------------------------ the portrait monitor (DSP-002), upright, screen centre at 0
bpy.ops.wm.open_mainfile(filepath=MONITOR, load_ui=False)
layer = {}
for c in bpy.data.collections:
    if c.name.startswith("DSP-002_L"):
        layer[c.name.split("_")[1]] = [o for o in c.all_objects if o.type in {"MESH", "CURVE"}]
turn = Matrix.Rotation(math.pi / 2, 4, "Y")
D, S = bpy.data, bpy.context.scene


def take(keys, name, extra=Matrix()):
    dg = bpy.context.evaluated_depsgraph_get()
    done, by_mat = [], {}
    for k in keys:
        for o in layer[k]:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(extra @ turn @ o.matrix_world)
            n = bpy.data.objects.new(o.name + "_web", me)
            S.collection.objects.link(n)
            by_mat.setdefault((k, me.materials[0].name if me.materials else "none"), []).append(n)
    bpy.context.view_layer.update()
    for (k, m), objs in by_mat.items():
        done.append(join(objs, f"{name}_{k}_{m}"))
    return done


print("LAYERS", {k: (len(v), tris(v)) for k, v in layer.items()})
export(OUT / "monitor.glb", take(["L01", "L05", "L14", "L15"], "mon"))
export(OUT / "boards.glb", take(["L07", "L09", "L10"], "board"))

data = dict(dur=Y.DUR, w0=Y.W0, scenes={k: v[:2] for k, v in Y.SCENES.items()}, plot=[px, -py, ph], tex=[Y.TEX[0], Y.TEX[2], -Y.TEX[1]], hx=Y.HX, ht=Y.HT, hallZ=-Y.HALLY,
            wall=dict(pos=yup(Y.WPOS), look=yup(Y.WLOOK), fov=Y.WFOV, closeFov=round(Y.WF, 4)), pitch=round(Y.PITCH, 6),
            texas=[[round(a, 3), round(b, 3)] for a, b in Y.TX], team=[[a, -b] for a, b in Y.TEAM],
            project=[[px + p[0], -(py + p[1]), p[4], p[5]] for p in Y.PROJECT], desk=desk, paths=paths,
            camB=[[t, *yup(v[:3]), *yup(v[3:6]), v[6]] for t, v in Y.KEYS_B], camC=[[t, *yup(v[:3]), *yup(v[3:6]), v[6]] for t, v in Y.KEYS_C])
STORY.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
print("WINDOWS", n_win, "DESK", desk, "STORY KB", STORY.stat().st_size // 1024)
