"""The map under the spacebar: thousands of metal pins rise and form the continents, then five offices (S02)."""
from base import *

at = lambda lon, lat: ((lon + 10) * .6, (lat - 18) * .72)
OFFICES = [("Baltimore HQ", -76.61, 39.29, 17), ("Baton Rouge", -91.19, 30.45, 18), ("Columbia, SC", -81.03, 34.0, 19), ("Toronto", -79.38, 43.65, 20), ("Quebec City", -71.21, 46.81, 21)]
EAST = (-42.4, 15.6, 2.4)
KEYS = [cam(15, (-6, -4, 0), 380, -10, 38, 21, 11, 0, .05), cam(16.1, (0, -6, 0), 400, -3, 49, 21, 11, 0, .05), cam(16.35, (-2, -5, 0), 396, -2, 49, 21, 11, 0, .05),
        cam(17.35, EAST, 66, -7, 56, 21, 14, -.05, .01), cam(22.05, EAST, 62, 3, 57, 21, 14, -.05, .01), cam(23, (-8, -8, 0), 380, 2, 42, 21, 11, 0, .04)]


def pins(name, step, rgb, m):
    """A field of pins; set(z, k): height in mm and light of every pin."""
    pin = obj("pin_" + name, K.mesh(hexagon(step * .43, 7), m), None, None, (0, 0, -900))
    pin.hide_render = True
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, q, p, s = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo"))
    s.inputs["Object"].default_value = pin
    g.links.new(i.outputs[0], p.inputs["Points"])
    g.links.new(s.outputs["Geometry"], p.inputs["Instance"])
    g.links.new(p.outputs[0], q.inputs[0])
    o.modifiers.new("p", "NODES").node_group = g
    return o


def hexagon(r, h):
    bm = K.bmesh.new()
    K.bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r * MM, radius2=r * MM, depth=h * MM)
    top = [e for e in bm.edges if all(v.co.z > 0 for v in e.verts)]
    K.bmesh.ops.bevel(bm, geom=top, offset=r * .28 * MM, segments=2, affect="EDGES")
    for v in bm.verts:
        v.co.z -= h / 2 * MM
    return bm


def lit_metal(name, rgb, rough):
    m = mat(name, rgb, rough, 1, 0, 0)
    N, L = m.node_tree.nodes, m.node_tree.links
    a, b, x = N.new("ShaderNodeAttribute"), N["Principled BSDF"], N.new("ShaderNodeMath")
    a.attribute_type, a.attribute_name = "INSTANCER", "k"
    x.operation, x.inputs[1].default_value = "MULTIPLY", 3
    L.new(a.outputs["Fac"], x.inputs[0])
    L.new(x.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (.25, .55, 1, 1)
    return m


def build():
    studio(floor=False)
    part("frame", at=(0, 0, 0))
    board(420, 300, 11, (0, 0, -9), 220, lambda x, y: abs(x) < 122 and abs(y) < 70, 160)
    D = json.loads((HERE / "pins.json").read_text())
    st, xy, land = D["step"], [], []
    for j, row in enumerate(D["rows"]):
        for i, c in enumerate(row):
            xy.append((-D["w"] / 2 + 1 + (st / 2 if j % 2 else 0) + i * st, -D["h"] / 2 + 1 + j * st * .866))
            land.append(c == "1")
    xy, land = np.array(xy, np.float32), np.array(land)
    rnd = np.random.default_rng(3).random(len(xy)).astype(np.float32)
    A = {"land": (xy[land], rnd[land], pins("land", st, None, lit_metal("F9_land", (.27, .30, .35), .34))), "sea": (xy[~land], rnd[~land], pins("sea", st, None, lit_metal("F9_sea", (.028, .045, .075), .34)))}
    for p, r, o in A.values():
        o.data.vertices.add(len(p))
        o.data.attributes.new("k", "FLOAT", "POINT")
    office = []
    for n, (name, lon, lat, t0) in enumerate(OFFICES):
        e = part("office", at=(*at(lon, lat), 0), size=.62 if n == 0 else .42, skin={"METAL": M("gold")} if False else None)
        if n == 0:
            e.scale.z = .86
        lamp_of(e, 0, ICE)
        office.append((e, t0, .86 if n == 0 else .42))
    dust = Dust("d")
    no = K.three((0, 0, 0), 240, .45)
    near = K.three((*EAST[:2], 2), 34, .42)
    near[1].data.energy *= .35
    power = [(o, o.data.energy) for o in near]
    far = [(o, o.data.energy) for o in no]
    move = camera(KEYS)
    pt = bpy.data.lights.new("pulse", "POINT")
    pt.color, pt.shadow_soft_size = ICE, .004
    pl = bpy.data.objects.new("pulse", pt)
    bpy.context.scene.collection.objects.link(pl)

    def pose(T):
        move(T)
        front = (T - 15.15) * 210          # the wave starts where the pulse comes in, at the east coast of America
        for nm, (p, r, o) in A.items():
            d = np.hypot(p[:, 0] - at(-76, 39)[0], (p[:, 1] - at(-76, 39)[1]) * 1.25)
            x = np.clip((front - d) / 46, 0, 1)
            s = x * x * (3 - 2 * x)
            crest = np.exp(-((front - d - 14) / 13) ** 2) * (T < 17)
            z = np.where(nm == "land", -1.6 + s * (3.5 + .34 * r) + crest * 1.2, -1.6 + .16 * r + crest * .7) if nm == "land" else -1.6 + .2 * r + crest * .7
            k = crest * (.5 if nm == "land" else .14)
            for i, (e, t0, _) in enumerate(office):
                if t0 - .1 < T < t0 + 1.4:                        # a ring runs out from a new office
                    c = np.hypot(p[:, 0] - e.location.x / MM, p[:, 1] - e.location.y / MM)
                    k = k + np.exp(-((c - (T - t0) * 7) / .5) ** 2) * .5 * (1 - ss(.5, 1.4, T - t0))
            v = np.column_stack((p, z)).astype(np.float32) * MM
            o.data.vertices.foreach_set("co", v.ravel())
            o.data.attributes["k"].data.foreach_set("value", k.astype(np.float32))
            o.data.update()
        pts = []
        c = ss(16.6, 17.3, T) * (1 - ss(22.2, 22.9, T))
        for o, e in power:
            o.data.energy, o.hide_render = e * c, c < .01
        for o, e in far:
            o.data.energy = e * mix(1, .3, c)
        for n, (e, t0, s) in enumerate(office):
            k = key(T, (t0, 0), (t0 + .22, 1.12), (t0 + .42, 1))
            hide(e, k < .02)
            e.location.z = (2.0 - 3.2 * (1 - k)) * MM
            lamp_of(e, (1.0 if n == 0 else .75) * ss(t0 + .1, t0 + .3, T) + 1.6 * flash(t0 + .15, T, .7))
            x, y = e.location.x / MM, e.location.y / MM
            pts += burst(T, t0 + .05, (x, y, 2.4), 1.2, 1.2, 40 + n, 60, .055, 1)
        pts = [(x, y, 2.4 + (z - 2.4) * .22, r, k) for x, y, z, r, k in pts]
        pl.location = Vector((*at(-76, 39), 5)) * MM
        pt.energy = .05 * flash(15.1, T, .5)
        dust.set(pts)
    pose.points = lambda: [(at(lon, lat)[0], at(lon, lat)[1], 2 + 4.6 * (.86 if n == 0 else .42)) for n, (_, lon, lat, _) in enumerate(OFFICES)]
    return pose
