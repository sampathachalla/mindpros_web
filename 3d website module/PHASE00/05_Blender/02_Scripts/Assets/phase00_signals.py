"""Phase 00.09: physical cables (AST-016) and the seven future signal paths (navigation map).

Two data layers, stored separately:
- physical cable map (06_Master_Workstation/03_Connectivity/physical_cable_map.json): what is plugged into what.
  Editable POLY curves with filleted bends (gentle radius), connector boots at both ends, named endpoints
  CABLE_Cxx_A/B at the port faces, routed behind the devices, over the desk's rear edge and through AST-017.
- navigation map (06_Master_Workstation/03_Connectivity/signal_manifest.json): which experience a click opens.
  Exactly S01-S07; each route is an ordered list of reusable guide curves with a direction (forward/reverse).
  Guides live in ROUTE_GUIDES (hidden, non-rendering). A monitor is never implied to send clicks back through
  its display feed: navigation routes are camera paths, not signal flow, and carry mp_direction separately.

blender -b --factory-startup --python phase00_signals.py -- --stage 09 --base <in.blend> --out <out.blend>
        --versions AST-009=v006 --previews <dir> --report <json>
"""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase00_environment as env  # noqa: E402
import phase00_displays as dsp  # noqa: E402
import phase00_tower as tw  # noqa: E402
import phase00_devices as dev  # noqa: E402

ROOT = dev.ROOT
MM = 0.001
CONN = ROOT / "06_Master_Workstation/03_Connectivity"
BACK_Y = 0.508            # drop zone behind the desk (desk rear 0.475, wall 0.560)
UNDER_Z = 0.695           # between the tray rim (0.680) and the desk underside (0.710)
TRAY_FLOOR = 0.578        # tray channel floor (estimate; checked against tray_body by collision test)
PLUG = {"usbc": (12.0, 6.5, 22.0), "dp": (18.0, 8.0, 25.0), "rj45": (14.0, 12.0, 26.0), "power": (16.0, 12.0, 30.0), "usba": (14.0, 7.0, 24.0)}
RADIUS = {"usbc": 2.0, "usba": 2.2, "dp": 2.6, "rj45": 2.8, "power": 3.2}


# ---------------------------------------------------------------- generic helpers
def replace_asset(root_name, asset, version, prefix):
    """Rebuild one component from its saved source: delete only the meshes that came from a source file
    (mp_source) and re-import; anchors, text fields and other children stay."""
    root = bpy.data.objects[root_name]
    old = [o for o in root.children_recursive if o.type == "MESH" and "mp_source" in o]
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    src = f"{dev.SRC[asset]}/02_Sculta/Exports/{asset}_{version}.glb"
    parts = {}
    for ob, M, grp in tw.import_grouped(ROOT / src):
        g = tw.child_empty(f"{prefix}_{grp}", root)
        tw.place(ob, g, M, src)
        base = ob.name.split(".")[0]
        ob.name = f"{prefix}_{base}"
        parts[base] = ob
    env.merge_duplicate_materials()
    root["mp_source"] = src
    return parts, len(old)


def frame_from(n, up_hint=Vector((0, 0, 1))):
    """Rotation whose local +Z is n (plug axis) and local +Y is as close to up_hint as possible."""
    z = n.normalized()
    up = up_hint if abs(z.dot(up_hint)) < 0.95 else Vector((0, 1, 0))
    x = up.cross(z).normalized()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def plug_mesh(name, kind, port, n, coll, mat):
    w, h, L = (v * MM for v in PLUG[kind])
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w, h, L)), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, L / 2)), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(w, h) * 0.18, segments=2, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.matrix_world = Matrix.Translation(port) @ frame_from(n).to_4x4()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob, port + n * L


def fillet(pts, R):
    """Replace every interior corner with a circular arc (radius <= R, limited by half the adjacent segments)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u, v = (a - b), (c - b)
        lu, lv = u.length, v.length
        if lu < 1e-6 or lv < 1e-6:
            continue
        u, v = u / lu, v / lv
        ang = math.acos(max(-1.0, min(1.0, u.dot(v))))
        if ang > math.radians(178):
            out.append(b)
            continue
        t = math.tan(ang / 2)
        r = min(R, 0.45 * lu * t, 0.45 * lv * t)
        d = r / t
        p0, p1 = b + u * d, b + v * d
        bis = (u + v).normalized()
        centre = b + bis * (r / math.sin(ang / 2))
        a0, a1 = (p0 - centre), (p1 - centre)
        steps = max(3, int(math.degrees(math.pi - ang) / 8))
        for s in range(steps + 1):
            f = s / steps
            q = (a0.lerp(a1, f)).normalized() * r
            out.append(centre + q)
    out.append(pts[-1])
    return out


def min_bend_radius(pts):
    rmin = 1e9
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        ab, bc, ca = (b - a).length, (c - b).length, (a - c).length
        area2 = (b - a).cross(c - a).length
        if area2 > 1e-12 and min(ab, bc) > 1e-5:
            rmin = min(rmin, ab * bc * ca / (2 * area2))
    return rmin


def sag(p, q, frac=0.012, n=3):
    """Points between p and q hanging slightly (free span slack)."""
    span = (q - p).length
    return [p.lerp(q, (i + 1) / (n + 1)) - Vector((0, 0, frac * span * math.sin(math.pi * (i + 1) / (n + 1)))) for i in range(n)]


def poly_curve(name, pts, radius, coll, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q.x, q.y, q.z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    cu.materials.append(mat)
    return ob


def lp(root, mm):
    return bpy.data.objects[root].matrix_world @ (Vector(mm) * MM)


def ldir(root, d):
    return (bpy.data.objects[root].matrix_world.to_3x3() @ Vector(d)).normalized()


def face_point(obj, frame, fx=0.5, fz=0.5, axis=1, side="max"):
    """Point on an object's bbox face expressed in another object's frame (e.g. the tower rear face)."""
    inv = frame.matrix_world.inverted()
    pts = [inv @ (obj.matrix_world @ Vector(c)) for c in obj.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    q = [lo[i] + (hi[i] - lo[i]) * (fx if i == 0 else fz if i == 2 else 0.5) for i in range(3)]
    q[axis] = hi[axis] if side == "max" else lo[axis]
    return frame.matrix_world @ Vector(q)


def surface_z(scene, x, y, skip):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, Vector((x, y, 1.0)), Vector((0, 0, -1)))
    while hit and ob is not None and ob.name in skip:
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, loc - Vector((0, 0, 1e-4)), Vector((0, 0, -1)))
    return loc.z if hit else 0.75


# ================================================================ 00.09
def stage_09(a, scene, check, rep):
    V = dict(kv.split("=") for kv in a.versions.split(","))
    CONN.mkdir(parents=True, exist_ok=True)
    rparts, nrem = replace_asset("AST_009_Router", "AST-009", V["AST-009"], "AST_009")
    rep["router_rebuilt"] = {"version": V["AST-009"], "meshes_replaced": nrem}
    PP = json.loads((ROOT / "06_Master_Workstation/01_Layout/periph_params.json").read_text(encoding="utf-8"))

    # ---------------- AST-016 root, materials, provisional power strip
    pc = env.coll("PHYSICAL_CABLES")
    root = bpy.data.objects.get("AST_016_Cables") or bpy.data.objects.new("AST_016_Cables", None)
    if not root.users_collection:
        pc.objects.link(root)
    root.empty_display_size = 0.05
    root["mp_ast_id"], root["mp_registry_id"], root["mp_status"] = "AST-016", "CON-001..CON-005", "BUILT_P00_09"
    m_black = env.material("MP_Cable_Braided_Black", (0.015, 0.015, 0.017), 0.65)
    m_white = env.material("MP_Cable_White", (0.85, 0.86, 0.87), 0.45)
    m_plug = env.material("MP_Connector_Boot", (0.02, 0.02, 0.022), 0.5)
    m_plug_w = env.material("MP_Connector_Boot_White", (0.88, 0.88, 0.9), 0.45)
    ps = bpy.data.objects.get("PROVISIONAL_POWER_STRIP")
    if ps is None:
        me = bpy.data.meshes.new("PROVISIONAL_POWER_STRIP")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.20, 0.04, 0.035)), verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        ps = bpy.data.objects.new("PROVISIONAL_POWER_STRIP", me)
        pc.objects.link(ps)
        me.materials.append(m_plug)
    ps.parent = root
    ps.matrix_world = Matrix.Translation((0.135, 0.296, 0.5755 + 0.0175))
    ps["mp_provisional"] = "PROVISIONAL routing choice: power strip in the cable tray (not a confirmed product)"
    sockets = [ps.matrix_world @ Vector((x, 0.0, 0.0175)) for x in (-0.075, -0.025, 0.025, 0.075)]   # sockets face up
    for i, s_ in enumerate(sockets):
        e = dsp.empty(f"PORT_POWER_STRIP_{i + 1}", ps, tuple(ps.matrix_world.inverted() @ s_), 0.01, "ARROWS")
        e.rotation_euler = (math.radians(180), 0, 0)

    # ---------------- ports (world point, outward normal)
    T = bpy.data.objects["AST_002_PC_Tower"]
    tfw = ldir("AST_002_PC_Tower", (0, 1, 0))
    rio, rsl, psu = (bpy.data.objects[n] for n in ("AST_002_case_rear_io", "AST_002_case_rear_slots", "AST_002_psu_body"))
    R = PP["router"]
    rin = bpy.data.objects["ROUTER_IN"]
    rfw = (rin.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    rx = ldir("AST_009_Router", (1, 0, 0))
    soc_p, soc_g = bpy.data.objects["AST_005_SOCKET_Connectors"], bpy.data.objects["AST_007_SOCKET_Connectors"]

    def sock(o, dx):
        return o.matrix_world @ Vector((dx, 0, 0)), (o.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    ports = {
        "CODEX_USBC": (lp("AST_003_Codex_Micro", (0, 60.95, 8)), ldir("AST_003_Codex_Micro", (0, 1, 0))),
        "SPARK_USBC_1": (lp("AST_004_DGX_Spark", (-55, 75.0, 12)), ldir("AST_004_DGX_Spark", (0, 1, 0))),
        "SPARK_USBC_4_POWER": (lp("AST_004_DGX_Spark", (-25, 75.0, 12)), ldir("AST_004_DGX_Spark", (0, 1, 0))),
        "SPARK_LAN": (lp("AST_004_DGX_Spark", (0, 75.0, 14)), ldir("AST_004_DGX_Spark", (0, 1, 0))),
        "ROUTER_LAN_1": (rin.matrix_world.translation - rx * 0.007, rfw),
        "ROUTER_LAN_2": (rin.matrix_world.translation + rx * 0.007, rfw),
        "TOWER_USB": (face_point(rio, T, 0.5, 0.80), tfw),
        "TOWER_LAN": (face_point(rio, T, 0.5, 0.45), tfw),
        "TOWER_DP_1": (face_point(rsl, T, 0.5, 0.65), tfw),
        "TOWER_DP_2": (face_point(rsl, T, 0.5, 0.35), tfw),
        "TOWER_PSU": (face_point(psu, T, 0.5, 0.5), tfw),
        "PRODUCTS_DP": sock(soc_p, -0.012), "PRODUCTS_POWER": sock(soc_p, 0.014),
        "GOVERNMENT_DP": sock(soc_g, -0.012), "GOVERNMENT_POWER": sock(soc_g, 0.014),
        "WEBCAM_USB": (lp("AST_008_Webcam", (0, PP["webcam"]["camera_mm"]["cy"] + PP["webcam"]["camera_mm"]["len"] / 2, PP["webcam"]["camera_mm"]["cz"])),
                       ldir("AST_008_Webcam", (0, 1, 0))),
    }
    for i, s_ in enumerate(sockets):
        ports[f"STRIP_{i + 1}"] = (s_, Vector((0, 0, 1)))

    # ---------------- cable routes: device approach -> drape over the desk's rear edge -> tray lane -> back out
    # measured: desk rear edge y 0.475 / z 0.750, desk underside 0.710, tray floor 0.575, tray walls y 0.275-0.405,
    # arm clamp x -0.294..-0.234 (drops stay outside it), arm base plate x -0.339..-0.189
    G = {n: [bpy.data.objects[n].matrix_world @ Vector(q.co[:3]) for q in bpy.data.objects[n].data.splines[0].points]
         for n in ("GUIDE_CableRoute_Products", "GUIDE_CableRoute_Government")}
    lanes = {f"C{i:02d}": 0.326 + 0.0075 * (i - 1) for i in range(1, 11)}   # beside the strip (y <= 0.316)
    TF = 0.5755
    gov_back = ldir("AST_007_Display_Government", (0, 1, 0)) if False else (bpy.data.objects["AST_007_Panel"].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    mlo, mhi = dsp.wb(dev.meshes(bpy.data.objects["AST_013_Desk_Mat"]))

    EDGE_R = 0.028

    def dl(r):
        return 0.7505 + r

    def edge_arc(x, r, up=False):
        R_ = EDGE_R + r                    # drape radius; centre on the edge line, top 1 mm above the desk-top run
        cz = dl(r) + 0.001 - R_            # (clears the near-square desk edge at y 0.475 / z 0.750 by >= 1 mm)
        pts_ = [Vector((x, 0.475 + R_ * math.sin(math.radians(a_)), cz + R_ * math.cos(math.radians(a_)))) for a_ in range(0, 91, 15)]
        return list(reversed(pts_)) if up else pts_

    def tray_in(x, r, cid, lateral=None):
        yd = 0.475 + EDGE_R + r
        pts_ = [Vector((x, yd, UNDER_Z))]
        xe = x
        if lateral is not None:
            yl, xe = lateral
            pts_ += [Vector((x, yl, UNDER_Z)), Vector((xe, yl, UNDER_Z))]
        return pts_ + [Vector((xe, lanes[cid], UNDER_Z)), Vector((xe, lanes[cid], TF + r))]

    def tray_out(x, r, cid, lateral=None):
        return list(reversed(tray_in(x, r, cid, lateral)))

    def low_device(out, x, r):            # port a little above the desk (Spark, router): down to the desk, straight back
        return [Vector((x, out.y + 0.05, dl(r))), Vector((x, 0.445, dl(r)))] + edge_arc(x, r)

    def tower(out, x, r):                 # port high on the tower rear: hang down to the desk, then back
        mid = Vector(((out.x + x) / 2, out.y + 0.035, max(dl(r) + 0.03, out.z - 0.08)))
        return [mid, Vector((x, 0.425, dl(r)))] + edge_arc(x, r)

    def prod_arm(out, dx, xd, r):         # Products: slack loop behind the panel, along the arm, down beside the base plate
        g = G["GUIDE_CableRoute_Products"]
        return [out + Vector((0, 0.025, -0.006)), out + Vector((0, 0.05, 0.0)),
                Vector((out.x - 0.004, g[2].y, g[2].z - 0.03)), g[3] + Vector((dx, 0, -0.03)), Vector((xd, 0.425, dl(r)))] + edge_arc(xd, r)

    def gov_arm(out, n, dz, xd, r):       # Government (portrait): back away from the side connector bay first; keep socket order (z)
        g = G["GUIDE_CableRoute_Government"]
        return [out + n * 0.015 + gov_back * 0.03, out + n * 0.02 + gov_back * 0.07, g[2] + Vector((0, 0, dz - 0.03)), g[3] + Vector((0, 0, dz - 0.03)),
                Vector((xd, 0.425, dl(r)))] + edge_arc(xd, r)

    def rev(seq):
        return list(reversed(seq))

    cables = [
        # id, kind, A port, B port, colour, layer description
        ("C01", "usbc", "CODEX_USBC", "SPARK_USBC_1", "white", "USB-C data: Codex Micro -> DGX Spark"),
        ("C02", "rj45", "SPARK_LAN", "ROUTER_LAN_1", "white", "Ethernet: DGX Spark -> router"),
        ("C03", "rj45", "TOWER_LAN", "ROUTER_LAN_2", "white", "Ethernet: tower -> router"),
        ("C04", "dp", "TOWER_DP_1", "PRODUCTS_DP", "black", "DisplayPort: GPU -> Products monitor (along the Products arm)"),
        ("C05", "dp", "TOWER_DP_2", "GOVERNMENT_DP", "black", "DisplayPort: GPU -> Government monitor (along the Government arm)"),
        ("C06", "usba", "WEBCAM_USB", "TOWER_USB", "black", "USB: webcam -> tower rear I/O"),
        ("C07", "power", "SPARK_USBC_4_POWER", "STRIP_1", "black", "Power: DGX Spark (USB-C PD) -> provisional power strip"),
        ("C08", "power", "PRODUCTS_POWER", "STRIP_2", "black", "Power: Products monitor -> provisional power strip"),
        ("C09", "power", "GOVERNMENT_POWER", "STRIP_3", "black", "Power: Government monitor -> provisional power strip"),
        ("C10", "power", "TOWER_PSU", "STRIP_4", "black", "Power: tower PSU -> provisional power strip"),
    ]
    made, cmap = {}, []
    for cid, kind, pa, pb, col, desc in cables:
        r = RADIUS[kind]
        a_pt, a_n = ports[pa]
        b_pt, b_n = ports[pb]
        mplug = m_plug_w if col == "white" else m_plug
        pa_ob, a_end = plug_mesh(f"CABLE_{cid}_A_Plug", kind, a_pt, a_n, pc, mplug)
        pb_ob, b_end = plug_mesh(f"CABLE_{cid}_B_Plug", "power" if pb.startswith("STRIP") else kind, b_pt, b_n, pc, mplug)
        a_out = a_end + a_n * (0.035 if pa.startswith(("PRODUCTS", "WEBCAM")) else 0.02)
        b_out = b_end + b_n * (0.035 if pb.startswith(("STRIP", "PRODUCTS")) else 0.02)
        rr = r * MM
        if cid == "C01":
            ml = mhi[2] + rr + 0.0005
            way = [Vector((a_out.x - 0.015, mhi[1] - 0.008, ml)), Vector((-0.40, mhi[1] + 0.002, ml)),
                   Vector((-0.40, mhi[1] + 0.03, dl(rr))), Vector((-0.40, 0.445, dl(rr)))] + edge_arc(-0.40, rr) + tray_in(-0.40, rr, cid) + \
                tray_out(0.298, rr, cid) + edge_arc(0.298, rr, up=True) + rev(low_device(b_out, 0.298, rr))[len(edge_arc(0, rr)):]
        elif cid == "C02":
            way = low_device(a_out, 0.353, rr) + tray_in(0.353, rr, cid) + tray_out(b_out.x, rr, cid, (0.440, -0.680)) + \
                edge_arc(b_out.x, rr, up=True) + [Vector((b_out.x, 0.445, dl(rr))), Vector((b_out.x, b_out.y + 0.06, dl(rr)))]
        elif cid == "C03":
            way = tower(a_out, 0.630, rr) + tray_in(0.630, rr, cid) + tray_out(b_out.x, rr, cid, (0.452, -0.665)) + \
                edge_arc(b_out.x, rr, up=True) + [Vector((b_out.x, 0.445, dl(rr))), Vector((b_out.x, b_out.y + 0.06, dl(rr)))]
        elif cid == "C04":
            way = tower(a_out, 0.600, rr) + tray_in(0.600, rr, cid) + tray_out(-0.175, rr, cid) + rev(prod_arm(b_out, -0.007, -0.175, rr))
        elif cid == "C05":
            way = tower(a_out, 0.615, rr) + tray_in(0.615, rr, cid) + tray_out(-0.352, rr, cid) + rev(gov_arm(b_out, b_n, 0.008, -0.352, rr))
        elif cid == "C06":
            web = [Vector((0.06, a_out.y + 0.01, a_out.z - 0.01)), Vector((0.25, 0.235, 1.30)), Vector((0.25, 0.235, 0.98)),
                   Vector((0.25, 0.40, 0.80)), Vector((0.25, 0.445, dl(rr)))] + edge_arc(0.25, rr)
            way = web + tray_in(0.25, rr, cid) + tray_out(0.645, rr, cid) + rev(tower(b_out, 0.645, rr))
        elif cid == "C07":
            way = low_device(a_out, 0.328, rr) + tray_in(0.328, rr, cid)
        elif cid == "C08":
            way = prod_arm(a_out, 0.007, -0.160, rr) + tray_in(-0.160, rr, cid)
        elif cid == "C09":
            way = gov_arm(a_out, a_n, -0.008, -0.364, rr) + tray_in(-0.364, rr, cid)
        else:
            way = tower(a_out, 0.660, rr) + tray_in(0.660, rr, cid)
        if pb.startswith("STRIP"):
            way = way + [Vector((b_out.x, lanes[cid], TF + rr)), Vector((b_out.x, lanes[cid], b_out.z))]
        raw = [a_end, a_out] + way + [b_out, b_end]
        # slack on free spans: add gentle sag between consecutive raw points more than 20 cm apart that are not on a surface
        pts = [raw[0]]
        for p, q in zip(raw[:-1], raw[1:]):
            if (q - p).length > 0.20 and abs(p.z - q.z) < 0.4 and min(p.z, q.z) > 0.8:
                pts += sag(p, q)
            pts.append(q)
        if __import__("os").environ.get("MP_DRY") and cid in ("C01", "C04", "C05", "C06", "C08", "C09"):
            print("DRYRAW", cid, [[round(v, 4) for v in q] for q in raw])
        pts = fillet(pts, 0.025)
        cu = poly_curve(f"CABLE_{cid}", pts, rr, pc, m_white if col == "white" else m_black)
        cu.parent = root
        cu.matrix_parent_inverse = root.matrix_world.inverted()
        for nm_, ob_ in (("A", pa_ob), ("B", pb_ob)):
            ob_.parent = root
            ob_.matrix_parent_inverse = root.matrix_world.inverted()
        ea = dsp.empty(f"CABLE_{cid}_A", root, tuple(root.matrix_world.inverted() @ a_pt), 0.008, "SPHERE")
        eb = dsp.empty(f"CABLE_{cid}_B", root, tuple(root.matrix_world.inverted() @ b_pt), 0.008, "SPHERE")
        for e, pn in ((ea, pa), (eb, pb)):
            e["mp_port"] = pn
        cu["mp_cable_id"], cu["mp_kind"], cu["mp_desc"] = cid, kind, desc
        cu["mp_from"], cu["mp_to"] = pa, pb
        made[cid] = {"curve": cu, "plugs": (pa_ob, pb_ob), "ends": (ea, eb), "pts": pts, "ports": (pa, pb), "r": rr}
        cmap.append({"id": cid, "kind": kind, "radius_mm": r, "from_port": pa, "to_port": pb, "description": desc,
                     "curve": cu.name, "endpoints": [ea.name, eb.name], "plugs": [pa_ob.name, pb_ob.name], "colour": col,
                     "length_m": round(sum((q - p).length for p, q in zip(pts[:-1], pts[1:])), 3)})
    wireless = [{"device": "AST-006 keyboard", "link": "wireless (2.4 GHz / Bluetooth)", "status": "PROVISIONAL routing choice: keeps the foreground clean"},
                {"device": "AST-010 mouse", "link": "wireless", "status": "PROVISIONAL"}]
    (CONN / "physical_cable_map.json").write_text(json.dumps({"layer": "physical", "note": "hardware connections only; navigation is in signal_manifest.json",
                                                             "cables": cmap, "wireless": wireless,
                                                             "provisional": ["PROVISIONAL_POWER_STRIP (tray)"] + [w["device"] for w in wireless],
                                                             "ports": {k: [round(v, 4) for v in p[0]] for k, p in ports.items()}}, indent=1), encoding="utf-8")

    # ---------------- navigation layer: aliases, guides, manifest
    sp = env.coll("SIGNAL_PATHS")
    rg = bpy.data.collections.get("ROUTE_GUIDES") or bpy.data.collections.new("ROUTE_GUIDES")
    if rg.name not in [c.name for c in sp.children]:
        sp.children.link(rg)
    rg.hide_render = True
    rg.hide_viewport = True
    for alias, target in (("GOVERNMENT_SCREEN", "ANCHOR_P05-C01_Screen"), ("PRODUCTS_AI", "ANCHOR_P04-C05_Screen")):
        t_ = bpy.data.objects[target]
        e = dsp.empty(alias, t_, (0, 0, 0), 0.02, "ARROWS", bpy.data.collections.get("CONNECTION_ANCHORS"))
        e["mp_alias_of"] = target
        e["mp_convention"] = "forward = local -Z, up = local +Y (camera convention); identity child of the screen anchor"
    deck = [o for n in ("AST_003_Codex_Micro", "AST_006_Keyboard", "AST_010_Mouse") for o in dev.meshes(bpy.data.objects[n])]
    dlo, dhi = dsp.wb(deck)
    dc = Vector(((dlo[0] + dhi[0]) / 2, (dlo[1] + dhi[1]) / 2, dhi[2]))
    fr = dev.anchor("FRAMING_S04_CONTROL_DECK", bpy.data.objects["AST_003_Codex_Micro"], (0, 0, 0), dev.DOWN,
                    {"mp_role": "S04 end framing: reveals the entire control deck (Codex, keyboard, mouse); 35 mm lens"})
    floc = dc + Vector((0, -0.60, 0.80))
    fr.matrix_world = Matrix.LocRotScale(floc, dev.look_at(floc, dc).to_quaternion(), None)

    seg = {   # reusable guides: name -> (from anchor, to anchor, internal device or None)
        "G_CODEX_STAFF__STAFF_ENTRY": ("CODEX_STAFF", "STAFF_ENTRY"),
        "G_CODEX_AI__CODEX_USB": ("CODEX_AI", "CODEX_USB"),
        "G_CODEX_USB__SPARK_IO": ("CODEX_USB", "SPARK_IO"),
        "G_SPARK_IO__AI_ENTRY": ("SPARK_IO", "AI_ENTRY"),
        "G_INSIGHTS_HUB__SPARK_IO": ("INSIGHTS_HUB", "SPARK_IO"),
        "G_CODEX_USB__STAFF_ENTRY": ("CODEX_USB", "STAFF_ENTRY"),
        "G_CODEX_USB__CODEX_OVERVIEW": ("CODEX_USB", "CODEX_OVERVIEW"),
        "G_INSIGHTS_HUB__AI_ENTRY": ("INSIGHTS_HUB", "AI_ENTRY"),
        "G_SPARK_IO__GOVERNMENT_SCREEN": ("SPARK_IO", "GOVERNMENT_SCREEN"),
        "G_PRODUCTS_AI__SPARK_IO": ("PRODUCTS_AI", "SPARK_IO"),
    }
    c01 = made["C01"]["pts"]
    guides = {}
    for gname, (fa, fb) in seg.items():
        A_, B_ = bpy.data.objects[fa], bpy.data.objects[fb]
        p0, p3 = A_.matrix_world.translation.copy(), B_.matrix_world.translation.copy()
        if gname == "G_CODEX_USB__SPARK_IO":       # the shared deck-to-Spark path follows the physical USB-C cable
            body = [p for p in c01[2:-2]]
            pts = [p0] + body + [p3]
        else:
            fa_ = (A_.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
            fb_ = (B_.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
            dist = (p3 - p0).length
            h0 = p0 + (fa_ if fa in ("CODEX_USB", "SPARK_IO", "PRODUCTS_AI", "GOVERNMENT_SCREEN") and False else (p3 - p0).normalized()) * dist / 3
            h1 = p3 - fb_ * dist / 3
            pts = [((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * h0 + 3 * (1 - t) * t * t * h1 + (t ** 3) * p3 for t in [i / 24 for i in range(25)]]
        g = poly_curve(gname, pts, 0.0, rg, m_plug)
        g.hide_render = True
        g["mp_from"], g["mp_to"] = fa, fb
        g["mp_note"] = "navigation guide (camera path), not signal flow; direction per route in signal_manifest.json"
        guides[gname] = g
    routes = [
        ("S01", "P03-C02-I01", "P10", ["CODEX_STAFF", "STAFF_ENTRY"]),
        ("S02", "P03-C02-I02", "P11", ["CODEX_AI", "CODEX_USB", "SPARK_IO", "AI_ENTRY"]),
        ("S03", "P07-C02-I02", "P10", ["INSIGHTS_HUB", "SPARK_IO", "CODEX_USB", "STAFF_ENTRY"]),
        ("S04", "P07-C02-I03", "P03", ["INSIGHTS_HUB", "SPARK_IO", "CODEX_USB", "CODEX_OVERVIEW"]),
        ("S05", "P07-C02-I01", "P11", ["INSIGHTS_HUB", "AI_ENTRY"]),
        ("S06", "P07-C02-I04", "P05", ["INSIGHTS_HUB", "SPARK_IO", "GOVERNMENT_SCREEN"]),
        ("S07", "P04-C05-I01", "P11", ["PRODUCTS_AI", "SPARK_IO", "AI_ENTRY"]),
    ]
    entry = {"P10": "STAFF_ENTRY", "P11": "AI_ENTRY"}
    manifest = []
    for sid, link, dest, chain in routes:
        steps = []
        for x, y in zip(chain[:-1], chain[1:]):
            fwd = next((gn for gn, (fa, fb) in seg.items() if fa == x and fb == y), None)
            rev = next((gn for gn, (fa, fb) in seg.items() if fa == y and fb == x), None)
            steps.append({"guide": fwd or rev, "direction": "forward" if fwd else "reverse", "from": x, "to": y})
        devs = {dev_of(n) for n in chain}
        manifest.append({"id": sid, "link_id": link, "destination_page": dest, "anchors": chain, "steps": steps,
                         "type": "internal" if len(devs) == 1 else "cross-device", "devices": sorted(devs),
                         "entry_transform": entry.get(dest, chain[-1]),
                         "camera": {"forward": "along the guide in the step direction; at the end, the end anchor's forward (-Z local)",
                                    "framing": "entire control deck (FRAMING_S04_CONTROL_DECK)" if sid == "S04" else f"end on {chain[-1]}"},
                         "note": "navigation only; physical cables are in physical_cable_map.json"})
    anchors_info = {n: {"world": [round(v, 4) for v in bpy.data.objects[n].matrix_world.translation],
                        "forward": [round(v, 4) for v in (bpy.data.objects[n].matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()],
                        "up": [round(v, 4) for v in (bpy.data.objects[n].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()],
                        "role": bpy.data.objects[n].get("mp_role", bpy.data.objects[n].get("mp_alias_of", ""))}
                    for n in sorted({n for _s, _l, _d, ch in routes for n in ch} | {"FRAMING_S04_CONTROL_DECK"})}
    (CONN / "signal_manifest.json").write_text(json.dumps({"layer": "navigation", "convention": "anchor forward = local -Z, up = local +Y",
                                                         "routes": manifest, "guides": {k: list(v) for k, v in seg.items()},
                                                         "aliases": {"GOVERNMENT_SCREEN": "ANCHOR_P05-C01_Screen", "PRODUCTS_AI": "ANCHOR_P04-C05_Screen"},
                                                         "anchors": anchors_info}, indent=1), encoding="utf-8")
    rep["anchor_names"] = ["GOVERNMENT_SCREEN", "PRODUCTS_AI", "FRAMING_S04_CONTROL_DECK"] + list(guides)
    bpy.context.view_layer.update()

    # ---------------- checks: physical
    others = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(("CABLE_", "PROVISIONAL_POWER")) and o.visible_get() is not None
              and not o.hide_render and o.name not in {g.name for g in guides.values()}]
    ends_ok, through, bends, hits, plug_hits = [], [], {}, {}, {}
    tray = bpy.data.objects["tray_body"]
    tlo, thi = dsp.wb([tray])
    for cid, c in made.items():
        for e, pn in zip(c["ends"], c["ports"]):
            ends_ok.append((e.matrix_world.translation - ports[pn][0]).length < 0.0005)
        inside = sum(1 for p in c["pts"] if tlo[0] < p.x < thi[0] and tlo[1] < p.y < thi[1] and tlo[2] < p.z < thi[2])
        through.append(inside >= 3)
        bends[cid] = round(min_bend_radius(c["pts"][1:-1]) * 1000, 1)
    tree_all = dsp.bvh(others)
    for cid, c in made.items():
        if dsp.bvh([c["curve"]]).overlap(tree_all):
            hits[cid] = [o.name for o in others if dsp.intersects([c["curve"]], [o])][:4]
        own = {"C01": ("AST_003", "AST_004"), "C02": ("AST_004", "AST_009"), "C03": ("AST_002", "AST_009"), "C04": ("AST_002", "AST_005"),
               "C05": ("AST_002", "AST_007"), "C06": ("AST_008", "AST_002"), "C07": ("AST_004", "PROVISIONAL"), "C08": ("AST_005", "PROVISIONAL"),
               "C09": ("AST_007", "PROVISIONAL"), "C10": ("AST_002", "PROVISIONAL")}[cid]
        for plug, ownp in zip(c["plugs"], own):
            oth = [o for o in others if not o.name.startswith(ownp)]
            if dsp.intersects([plug], oth):
                plug_hits[plug.name] = [o.name for o in oth if dsp.intersects([plug], [o])][:3]
    check("physical: 10 cables, every endpoint on its port (< 0.5 mm)", len(made) == 10 and all(ends_ok), sum(ends_ok))
    check("physical: every cable passes through the AST-017 tray", all(through), [cid for cid, t_ in zip(made, through) if not t_])
    check("physical: gentle bends (min radius >= 12 mm)", min(bends.values()) >= 12.0, bends)
    check("physical: cables clear of devices, desk, tray and wall", not hits, hits)
    check("physical: plug boots clear of everything except their own device", not plug_hits, plug_hits)
    cc = [(x, y) for i, x in enumerate(made) for y in list(made)[i + 1:] if dsp.intersects([made[x]["curve"]], [made[y]["curve"]])]
    check("physical: cables do not pass through each other", not cc, cc)
    cc = [(x, y) for i, x in enumerate(made) for y in list(made)[i + 1:] if dsp.intersects([made[x]["curve"]], [made[y]["curve"]])]
    if __import__("os").environ.get("MP_DRY"):
        print("DRYCC", cc)
    import os
    if os.environ.get("MP_DRY"):
        for cid, names in hits.items():
            for nm_ in names:
                t_ = dsp.bvh([bpy.data.objects[nm_]])
                bad = [(i, [round(v, 3) for v in p]) for i, p in enumerate(made[cid]["pts"]) if (t_.find_nearest(p)[3] or 1) < made[cid]["r"]]
                print("DRYHIT", cid, nm_, bad[:3], "of", len(made[cid]["pts"]))
        for nm_ in ("tray_body", "AST_011_arm_products_guides", "AST_011_arm_government_guides", "AST_011_arm_clamp_spine", "AST_011_arm_clamp_jaw", "desk_rail_rear"):
            o = bpy.data.objects.get(nm_)
            if o:
                print("DRYBB", nm_, [[round(v, 4) for v in w] for w in dsp.wb([o])])
        dg = bpy.context.evaluated_depsgraph_get()
        for y in (0.30, 0.34, 0.38):
            h = scene.ray_cast(dg, Vector((0.0, y, 0.70)), Vector((0, 0, -1)))
            print("DRYTRAYFLOOR", y, round(h[1].z, 4), h[4].name if h[0] else None)
        for d, y0 in ((1, 0.26), (-1, 0.42)):
            h = scene.ray_cast(dg, Vector((0.0, 0.34, 0.62)), Vector((0, -d, 0)))
            print("DRYTRAYWALL", d, round(h[1].y, 4), h[4].name if h[0] else None)
        for c_ in rep["checks"]:
            print("DRYCHK", c_["pass"], c_["check"], c_["value"])
        for cid, c in made.items():
            P = c["pts"][1:-1]
            worst = None
            for k in range(1, len(P) - 1):
                rad = min_bend_radius(P[k - 1:k + 2])
                if worst is None or rad < worst[0]:
                    worst = (rad, k + 1, [round(v, 3) for v in P[k]])
            print("DRYBEND", cid, round(worst[0] * 1000, 1), worst[1], worst[2], "of", len(c["pts"]))
        sys.exit(0)
    fg = [cid for cid, c in made.items() if any(p.y < -0.19 for p in c["pts"])]
    check("physical: foreground clean (no cable in front of the Codex rear, y < -0.19 m)", not fg, fg)
    # ---------------- checks: navigation
    ids = [m["id"] for m in manifest]
    check("navigation: exactly S01-S07", ids == [f"S0{i}" for i in range(1, 8)], ids)
    unresolved = [n for m in manifest for n in m["anchors"] if bpy.data.objects.get(n) is None]
    gaps = []
    for m in manifest:
        for s in m["steps"]:
            g = guides[s["guide"]]
            pts = [g.matrix_world @ Vector(p.co[:3]) for p in g.data.splines[0].points]
            if s["direction"] == "reverse":
                pts = pts[::-1]
            gaps.append(max((pts[0] - bpy.data.objects[s["from"]].matrix_world.translation).length,
                            (pts[-1] - bpy.data.objects[s["to"]].matrix_world.translation).length))
    check("navigation: all anchors resolve and every step's guide joins its anchors (< 0.5 mm)", not unresolved and max(gaps) < 0.0005,
          {"unresolved": unresolved, "max_gap_mm": round(max(gaps) * 1000, 4)})
    kinds = [m["type"] for m in manifest]
    check("navigation: five cross-device and two internal routes", kinds.count("cross-device") == 5 and kinds.count("internal") == 2,
          {m["id"]: m["type"] for m in manifest})
    p10 = {m["anchors"][-1] for m in manifest if m["destination_page"] == "P10"}
    p11 = {m["anchors"][-1] for m in manifest if m["destination_page"] == "P11"}
    check("navigation: two P10 entries converge on STAFF_ENTRY, three P11 entries on AI_ENTRY",
          sum(m["destination_page"] == "P10" for m in manifest) == 2 and p10 == {"STAFF_ENTRY"}
          and sum(m["destination_page"] == "P11" for m in manifest) == 3 and p11 == {"AI_ENTRY"}, [sorted(p10), sorted(p11)])
    dup = [n for n in ("STAFF_ENTRY", "AI_ENTRY") if len([o for o in bpy.data.objects if o.name.split(".")[0] == n]) != 1]
    check("navigation: no duplicate entry rooms", not dup, dup)
    shared = [m["id"] for m in manifest for s in m["steps"] if s["guide"] == "G_CODEX_USB__SPARK_IO"]
    check("navigation: one reusable Codex-Spark guide used by S02 (forward), S03 and S04 (reverse)",
          sorted(shared) == ["S02", "S03", "S04"] and [s["direction"] for m in manifest for s in m["steps"] if s["guide"] == "G_CODEX_USB__SPARK_IO"] == ["forward", "reverse", "reverse"],
          shared)
    check("navigation: GOVERNMENT_SCREEN and PRODUCTS_AI alias the display anchors",
          bpy.data.objects["GOVERNMENT_SCREEN"].parent.name == "ANCHOR_P05-C01_Screen" and bpy.data.objects["PRODUCTS_AI"].parent.name == "ANCHOR_P04-C05_Screen")
    tmpc = env.tmp_light_and_cam("CAM_VALIDATE_S04", tuple(fr.matrix_world.translation), tuple(dc), 35)
    tmpc.matrix_world = fr.matrix_world.copy()
    fb = env.proj_box(scene, tmpc, env.world_bbox(deck))
    bpy.data.objects.remove(tmpc, do_unlink=True)
    check("navigation: S04 framing shows the whole control deck (35 mm, inside 3-97 %)", fb[0] > 3 and fb[1] < 97 and fb[2] > 3 and fb[3] < 97, [round(v, 1) for v in fb])
    leak = [o.name for o in rg.all_objects if not o.hide_render] + ([] if rg.hide_render else ["ROUTE_GUIDES collection renders"])
    check("navigation: guide collection hidden and non-rendering", not leak and rg.hide_viewport, leak)
    rep["measures"]["cable_lengths_m"] = {c["id"]: c["length_m"] for c in cmap}
    rep["measures"]["min_bend_mm"] = bends
    rep["outputs"] = {"physical_cable_map": str((CONN / "physical_cable_map.json").relative_to(ROOT)),
                      "signal_manifest": str((CONN / "signal_manifest.json").relative_to(ROOT))}

    # ---------------- previews: CAM_MASTER with cables, rear cable view, one debug route preview
    def views(shot, vcam, hide):
        shot("front_master_workbench", workbench=True)
        vcam("CAM_VALIDATE_REAR_CABLES", (0.05, 0.95, 1.35), (0.0, 0.35, 0.70), 24,
             hide=dev.meshes(bpy.data.objects["AST_015_Wall"]) + dev.meshes(bpy.data.objects["AST_014_Wall_Sign"]))
        shot("rear_cables_eevee")
        vcam("CAM_VALIDATE_UNDER_DESK", (0.10, 0.62, 1.15), (0.10, 0.36, 0.60), 18,   # cutaway: desk top hidden for this view only
             hide=dev.meshes(bpy.data.objects["AST_015_Wall"]) + [bpy.data.objects["desk_top"]])
        shot("tray_underside_eevee")
        # debug route preview: guides temporarily visible with thickness and per-route colours, Workbench OBJECT colours
        rg.hide_render = rg.hide_viewport = False
        cols = [(1, 0.2, 0.2, 1), (1, 0.6, 0.1, 1), (0.9, 0.9, 0.1, 1), (0.2, 0.9, 0.3, 1), (0.1, 0.8, 0.9, 1), (0.3, 0.4, 1, 1), (0.9, 0.3, 0.9, 1),
                (1, 1, 1, 1), (0.6, 0.6, 0.6, 1), (0.5, 1, 0.8, 1)]
        for i, g in enumerate(guides.values()):
            g.hide_render = False
            g.data.bevel_depth = 0.0025
            g.color = cols[i % len(cols)]
        sh = scene.display.shading
        old = sh.color_type
        vcam("CAM_VALIDATE_ROUTES", (0.0, -0.75, 1.30), (0.0, 0.10, 0.78), 30)
        scene.render.engine = "BLENDER_WORKBENCH"
        sh.color_type = "OBJECT"
        for o in [o for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.name not in {g.name for g in guides.values()} and not o.hide_render]:
            o["_c"] = list(o.color)
            o.color = (0.35, 0.35, 0.37, 1)
        f = Path(scene.render.filepath).parent
        scene.render.filepath = str(Path(a.previews).resolve() / f"P00-09_debug_routes_{Path(a.out).stem.split('_')[-1]}.png")
        bpy.ops.render.render(write_still=True)
        rep["previews"].append(scene.render.filepath)
        for o in bpy.data.objects:
            if "_c" in o:
                o.color = o["_c"]
                del o["_c"]
        sh.color_type = old
        for g in guides.values():
            g.data.bevel_depth = 0.0
            g.hide_render = True
        rg.hide_render = rg.hide_viewport = True
    return views


def dev_of(anchor_name):
    o = bpy.data.objects[anchor_name]
    while o.parent is not None and "mp_ast_id" not in o:
        o = o.parent
    return o.get("mp_ast_id", o.name)


dev.STAGES["09"] = ("P00-09", stage_09)

if __name__ == "__main__":
    dev.main()
