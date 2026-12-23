"""Router, desk top, desk mat and cables after REF-P00-06 (router) and REF-P00-07 (desk, mat edge, cable).

Router: whiter shell, glossy front with a real soft reflection (LGT_Router_Card, seen only by the router front).
Desk: open black wood grain. Mat: visible weave, thick wrapped edge with a stitch line. Cables: round, matte black.
Shapes, positions, names and anchors of the devices stay; the outline of the mat stays.

blender -b <v044.blend> --factory-startup --python-exit-code 3 -P phase00_surface_look.py -- --out <v045.blend>
An existing --out file is never overwritten.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "phase00_items_detail.py").read_text(encoding="utf-8")
exec(compile(SRC[:SRC.index("# ================================================================== Codex Micro")], "items_detail_helpers", "exec"))   # shared helpers, reads --out


class Tree:
    """Short way to write shader node chains."""
    def __init__(s, m):
        s.nt = m.node_tree
        s.p = next(n for n in s.nt.nodes if n.type == "BSDF_PRINCIPLED")

    def n(s, kind, *inputs, **props):
        nd = s.nt.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(nd, k, v)
        for i, v in enumerate(inputs):
            if isinstance(v, bpy.types.NodeSocket):
                s.nt.links.new(v, nd.inputs[i])
            elif v is not None:
                nd.inputs[i].default_value = v
        return nd

    def math(s, op, a, b=0.0):
        return s.n("Math", a, b, operation=op).outputs[0]

    def ramp(s, v, a, b, c=0.0, d=1.0):
        return s.n("MapRange", v, a, b, c, d).outputs[0]

    def noise(s, vec, scale, detail=2.0):
        m = s.n("Mapping", vec)
        m.inputs["Scale"].default_value = scale
        nz = s.n("TexNoise", m.outputs[0])
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, detail
        return nz.outputs[0]

    def to(s, sock, name):
        s.nt.links.new(sock, s.p.inputs[name])

    def bump(s, h, strength, dist, normal=None):
        b = s.n("Bump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, dist
        s.nt.links.new(h, b.inputs["Height"])
        if normal:
            s.nt.links.new(normal, b.inputs["Normal"])
        s.to(b.outputs[0], "Normal")

    def colour(s, fac, a, b):
        m = s.n("Mix", data_type="RGBA")
        m.inputs[6].default_value, m.inputs[7].default_value = (*a, 1), (*b, 1)
        s.nt.links.new(fac, m.inputs[0])
        s.to(m.outputs[2], "Base Color")


# ---------------------------------------------------------------- router
mat("MP_Router_Shell", (0.50, 0.51, 0.535), 0.40, spec=0.4, grain=0.08)
mat("MP_Router_Front", (0.33, 0.34, 0.37), 0.055, spec=0.5)
R = O["AST_009_Router"].matrix_world
face = O["AST_009_router_face"]
centre = R @ Vector((0, -0.010, 0.113))
nrm = (R.to_3x3() @ Vector((0, -math.cos(math.radians(6)), math.sin(math.radians(6))))).normalized()
eye = bpy.context.scene.camera.matrix_world.translation
view = (eye - centre).normalized()
out = (2 * view.dot(nrm) * nrm - view).normalized()
lamp = bpy.data.lights.new("LGT_Router_Card", "AREA")
lamp.shape, lamp.size, lamp.size_y, lamp.energy, lamp.color = "RECTANGLE", 0.62, 1.30, 17.0, (0.93, 0.96, 1.0)
card = O.new("LGT_Router_Card", lamp)
for c in next(o for o in O if o.type == "LIGHT" and o.name.startswith("LGT_")).users_collection:
    c.objects.link(card)
q = (-out).to_track_quat("-Z", "Y").to_matrix().to_4x4()
side = q.to_3x3() @ Vector((1, 0, 0))
card.matrix_world = Matrix.Translation(centre + out * 1.1 - side * 0.33) @ q @ Matrix.Rotation(math.radians(28), 4, "Z")   # its slanted edge crosses the front
card.visible_camera = card.visible_diffuse = card.visible_transmission = card.visible_volume_scatter = False
link = bpy.data.collections.new("LINK_Router_Front_Only")
link.objects.link(face)
card.light_linking.receiver_collection = link
print("LOOK card", [round(v, 3) for v in card.matrix_world.translation])

# ---------------------------------------------------------------- desk top: black oak, grain along the width
m = O["desk_top"].data.materials[0].copy()
m.name = "MP_Desk_Black_Oak"
O["desk_top"].data.materials[0] = m
T = Tree(m)
rounded = next((l.from_socket for l in T.p.inputs["Normal"].links), None)
co = T.n("TexCoord").outputs["Object"]
wob = T.noise(co, (1.6, 7.0, 7.0), 2)                      # slow bend, so the lines are never ruler straight
xyz = T.n("SeparateXYZ", co)
bent = T.n("CombineXYZ", xyz.outputs[0], T.math("ADD", xyz.outputs[1], T.math("MULTIPLY", wob, 0.055)), xyz.outputs[2]).outputs[0]
pores = T.ramp(T.noise(bent, (80, 1150, 1150), 2.5), 0.60, 0.74)
dense = T.ramp(T.noise(bent, (1.8, 34, 34), 2), 0.36, 0.60)    # pores come in bands
pore = T.math("MULTIPLY", pores, dense)
band = T.noise(bent, (1.1, 70, 70), 4)
T.colour(pore, (0.0038, 0.0038, 0.0043), (0.0012, 0.0012, 0.0014))
T.to(T.math("ADD", T.ramp(band, 0.30, 0.70, 0.36, 0.50), T.math("MULTIPLY", pore, 0.25)), "Roughness")
fine = T.noise(co, (900, 900, 900), 2)
T.bump(T.math("ADD", T.math("MULTIPLY", pore, -1.0), T.math("ADD", T.math("MULTIPLY", band, 0.25), T.math("MULTIPLY", fine, 0.12))), 0.30, 0.00018, rounded)

# ---------------------------------------------------------------- mat: plain weave
body = O["mat_body"]
m = mat("MP_Mat_Black_Weave", (0.002, 0.002, 0.0023), 0.92, spec=0.05)
m.node_tree.nodes[1].inputs["Sheen Weight"].default_value = 0.015
T = Tree(m)
co = T.n("TexCoord").outputs["Object"]
xyz = T.n("SeparateXYZ", co)
k = TAU / 0.0021
sx, sy = (T.math("SINE", T.math("MULTIPLY", xyz.outputs[i], k)) for i in (0, 1))
weave = T.ramp(T.math("MULTIPLY", sx, sy), -1, 1)
yarn = T.noise(co, (1400, 1400, 1400), 2)
h = T.math("ADD", weave, T.math("MULTIPLY", yarn, 0.35))
T.colour(T.ramp(h, 0.45, 1.15), (0.0005, 0.0005, 0.0006), (0.0036, 0.0036, 0.0041))
T.bump(h, 0.6, 0.00025)
body.data.materials[0] = m

# mat edge: thread wrapped round the rim, and a stitch line inside it
B = 95.0


def path(inset, step):
    pts = [(x, y + B / 2) for x, y in ring(429.6 - inset, 160.8 + B / 2 - inset, max(4, 34 - inset), 40)]
    pts = [Vector(p) for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 1e-4]
    if (pts[0] - pts[-1]).length < 1e-4:
        pts.pop()
    P = pts + [pts[0]]
    run = [0.0]
    for u, v in zip(P, P[1:]):
        run.append(run[-1] + (v - u).length)
    n = int(run[-1] / step / 4) * 4
    res, i = [], 0
    for j in range(n):
        d = run[-1] * j / n
        while run[i + 1] < d:
            i += 1
        e = (P[i + 1] - P[i]).normalized()
        res.append((P[i] + e * (d - run[i]), e))
    return res


W, TOP = 2.3, 3.42                                         # half width and top of the wrapped edge
prof = [(-1.0, 0.25), (-1.02, 0.9), (-0.96, 1.9), (-0.74, 2.75), (-0.36, 3.28), (0.05, TOP), (0.45, 3.34), (0.80, 3.08), (1.0, 2.7)]   # outside -> inside
bm = bmesh.new()
rows = []
for j, (p, e) in enumerate(path(W, 0.30)):
    nin = Vector((-e.y, e.x))                              # points to the middle of the mat
    rib = (0.0, 0.13, 0.17, 0.11)[j % 4]
    sl = lambda t: e * (t * 0.45)                          # threads lie slightly slanted
    rows.append([bm.verts.new((*(p + nin * (a_ * W + (-rib if a_ < -.5 else 0)) + sl(a_)), z + (rib if z > 2.5 else 0))) for a_, z in prof])
for A, C in zip(rows, rows[1:] + rows[:1]):
    for i in range(len(prof) - 1):
        bm.faces.new((A[i], C[i], C[i + 1], A[i + 1]))
wrap = from_bm(bm, 60)
bm = bmesh.new()
for j, (p, e) in enumerate(path(2 * W + 0.75, 0.70)):
    if j % 4 == 0:                                         # one stitch every 2.8 mm
        s = Vector((-e.y, e.x))
        ringv = [[bm.verts.new((*(p + e * (u * 0.95) + s * (w * 0.27 * g)), 2.95 + z * g)) for w, z in ((-1, 0), (-.6, .34), (.6, .34), (1, 0))] for u, g in ((-1, .4), (-.6, 1), (.6, 1), (1, .4))]
        for A, C in zip(ringv, ringv[1:]):
            for i in range(3):
                bm.faces.new((A[i], C[i], C[i + 1], A[i + 1]))
stitches = from_bm(bm, 60)
thread = mat("MP_Mat_Edge_Thread", (0.0042, 0.0042, 0.0047), 0.62, spec=0.30)
put("AST_013_Desk_Mat", "mat_stitch", join(wrap, stitches), thread)

# ---------------------------------------------------------------- cables
rubber = mat("MP_Cable_Black_Matte", (0.0065, 0.0065, 0.0072), 0.46, spec=0.35, grain=0.10, scale=2200)
for o in O:
    if o.name.startswith("CABLE_") and o.type == "CURVE" and o.data.materials and o.data.materials[0].name.startswith("MPL_Braided_Cable"):
        o.data.materials[0] = rubber
        o.data.bevel_resolution = max(o.data.bevel_resolution, 6)

bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("LOOK saved", a.out)