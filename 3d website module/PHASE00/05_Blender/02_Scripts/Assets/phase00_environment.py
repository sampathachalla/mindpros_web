"""Phase 00.03: replace the environment proxies in the master with the built assets.

- imports the Sculta GLBs (desk ENV-001, mat ENV-002, floor ENV-003, wall ENV-005, tray CON-006) under stable asset roots
- builds the wall sign (AST-014 / ENV-007) from the project logo SVG: one curve object per letter/symbol, raised 20 mm,
  standing 10 mm off the centre panel; tagline as editable text (font packed) and a thin rule
- adds a procedural woven normal to the mat material (no baked lighting anywhere)
- renders a CAM_MASTER front preview (Workbench) and two oblique EEVEE detail stills with a temporary validation light
- checks: proxies replaced, sign clear of the monitors (3D and in CAM_MASTER), spelling, no backing plate, placement
- saves a new version (never overwrites), reopens and re-verifies

blender -b --factory-startup --python phase00_environment.py -- --base <in.blend> --out <out.blend> --glb-version v003
        --previews <dir> --report <json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402

ROOT = pp.ROOT
P = json.loads((ROOT / "06_Master_Workstation/01_Layout/environment_params.json").read_text(encoding="utf-8"))
GLB = {
    "ENV-001": ("AST_012_Desk", "03_Asset_Library/01_Environment/ENV-001_Desk"),
    "ENV-002": ("AST_013_Desk_Mat", "03_Asset_Library/01_Environment/ENV-002_Desk_Mat"),
    "ENV-003": ("ENV_003_Floor", "03_Asset_Library/01_Environment/ENV-003_Floor"),
    "ENV-005": ("AST_015_Wall", "03_Asset_Library/01_Environment/ENV-005_Walls"),
    "CON-006": ("AST_017_Cable_Tray", "03_Asset_Library/07_Connectivity/CON-006_Cable_Management"),
}
ENV_ROOTS = ["AST_012_Desk", "AST_013_Desk_Mat", "AST_015_Wall", "AST_014_Wall_Sign"]


def srgb(c):
    return tuple(((v / 255) / 12.92) if (v / 255) <= 0.04045 else (((v / 255) + 0.055) / 1.055) ** 2.4 for v in c)


def coll(name):
    c = bpy.data.collections.get(name) or next((c for c in bpy.data.collections if c.name.endswith("_" + name) or c.name.endswith("." + name)), None)
    if c is None:
        raise KeyError(name)
    return c


def new_root(name, ast, reg, collection, loc):
    e = bpy.data.objects.get(name)
    if e is None:
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = "PLAIN_AXES"
        e.empty_display_size = 0.05
        coll(collection).objects.link(e)
    e.location = loc
    e.rotation_euler = (0, 0, 0)
    if ast:
        e["mp_ast_id"] = ast
    e["mp_registry_id"] = reg
    return e


def principled(m):
    if not m.use_nodes:
        m.use_nodes = True
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def material(name, base, rough=0.5, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = principled(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*base, 1)
    m.metallic, m.roughness = metal, rough
    return m


def sync_viewport_colors():
    """Workbench MATERIAL colour comes from diffuse_color; copy it from the Principled base colour."""
    for m in bpy.data.materials:
        if m.library:                                   # linked library materials carry their own viewport colour
            continue
        b = principled(m) if m.node_tree else None
        if b and not b.inputs["Base Color"].is_linked:
            m.diffuse_color = tuple(b.inputs["Base Color"].default_value)


def merge_duplicate_materials():
    for m in list(bpy.data.materials):
        if "." in m.name and m.name.rsplit(".", 1)[1].isdigit():
            base = bpy.data.materials.get(m.name.rsplit(".", 1)[0])
            if base:
                m.user_remap(base)
                bpy.data.materials.remove(m)


def remove_proxies():
    removed = 0
    for rn in ENV_ROOTS:
        r = bpy.data.objects.get(rn)
        if r is None:
            continue
        for ob in list(r.children_recursive):
            if ob.name.startswith("PXY_"):
                bpy.data.objects.remove(ob, do_unlink=True)
                removed += 1
    return removed


def import_glb(asset, ver, root):
    name, folder = GLB[asset]
    path = ROOT / folder / "02_Sculta" / "Exports" / f"{asset}_{ver}.glb"
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    target_cols = list(root.users_collection)
    meshes = 0
    for ob in new:
        if ob.type == "MESH":
            mw = ob.matrix_world.copy()
            ob.parent = root
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_basis = mw                                   # authored in asset-local coordinates
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
            for c in target_cols:
                c.objects.link(ob)
            ob["mp_source"] = f"{folder}/02_Sculta/Exports/{asset}_{ver}.glb"
            meshes += 1
    for ob in new:
        if ob.type == "EMPTY" and ob.name in bpy.data.objects:
            bpy.data.objects.remove(ob, do_unlink=True)
    return meshes, str(path.relative_to(ROOT))


def woven_normal(m):
    """Fine procedural weave on the mat: two perpendicular wave bands -> bump (about 0.8 mm period)."""
    nt = m.node_tree
    b = principled(m)
    if any(n.name == "MP_Weave_Bump" for n in nt.nodes):
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1250, 1250, 1250)
    w1 = nt.nodes.new("ShaderNodeTexWave"); w1.bands_direction = "X"
    w2 = nt.nodes.new("ShaderNodeTexWave"); w2.bands_direction = "Y"
    for w in (w1, w2):
        w.inputs["Scale"].default_value = 1.0
        w.inputs["Distortion"].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    bump = nt.nodes.new("ShaderNodeBump"); bump.name = "MP_Weave_Bump"
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0003
    L = nt.links
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], w1.inputs["Vector"]); L.new(mp.outputs["Vector"], w2.inputs["Vector"])
    L.new(w1.outputs["Fac"], mul.inputs[0]); L.new(w2.outputs["Fac"], mul.inputs[1])
    L.new(mul.outputs["Value"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])


# ---------------------------------------------------------------- sign
def spline_pts(sp):
    return [p.co.xy.copy() for p in sp.bezier_points] if sp.type == "BEZIER" else [p.co.xy.copy() for p in sp.points]


def bbox2(pts):
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def build_sign(root):
    sg = P["sign"]
    s = sg["scale_m_per_unit"]
    svg = ROOT / sg["svg"]
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(svg))
    imported = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    # map importer coordinates back to SVG units with the overall bbox (the viewBox is fully used: x 0..920, y 0..340.2)
    allpts = [p for o in imported for sp in o.data.splines for p in spline_pts(sp)]
    allw = [o.matrix_world for o in imported]
    wpts = []
    for o in imported:
        for sp in o.data.splines:
            wpts += [(o.matrix_world @ Vector((p.x, p.y, 0))).xy for p in spline_pts(sp)]
    x0, y0, x1, y1 = bbox2(wpts)
    vbw, vbh = sg["svg_viewbox"]
    fx, fy = vbw / (x1 - x0), vbh / (y1 - y0)

    def to_local(o, co):
        w = (o.matrix_world @ Vector((co.x, co.y, 0))).xy
        sx = (w.x - x0) * fx                      # svg x
        sy = (y1 - w.y) * fy                      # svg y (down)
        return Vector(((sx - vbw / 2) * s, -(sy - vbh / 2) * s, 0))

    white = material("MP_Sign_White_Acrylic", (0.85, 0.85, 0.86), rough=0.3)
    blue = material("MP_Sign_Blue", srgb((0, 171, 236)), rough=0.35)
    silver = material("MP_Sign_Silver", (0.78, 0.78, 0.8), rough=0.3, metal=1.0)

    groups_out = []
    for o in imported:
        col = o.active_material.diffuse_color if o.active_material else (1, 1, 1, 1)
        is_blue = col[2] > col[0] + 0.2
        sps = list(o.data.splines)
        boxes = [bbox2(spline_pts(sp)) for sp in sps]
        outer = [i for i, b in enumerate(boxes)
                 if not any(j != i and boxes[j][0] <= b[0] and boxes[j][1] <= b[1] and boxes[j][2] >= b[2] and boxes[j][3] >= b[3]
                            for j in range(len(sps)))]
        groups = {i: [i] for i in outer}
        for i in range(len(sps)):
            if i in outer:
                continue
            b = boxes[i]
            host = next(j for j in outer if boxes[j][0] <= b[0] and boxes[j][1] <= b[1] and boxes[j][2] >= b[2] and boxes[j][3] >= b[3])
            groups[host].append(i)
        for gi, members in groups.items():
            pts = [to_local(o, c) for c in spline_pts(sps[gi])]
            groups_out.append({"blue": is_blue, "o": o, "members": members, "minx": min(p.x for p in pts), "maxy": max(p.y for p in pts)})

    whites = sorted([g for g in groups_out if not g["blue"]], key=lambda g: g["minx"])
    blues = [g for g in groups_out if g["blue"]]
    horns = sorted(sorted(blues, key=lambda g: -g["maxy"])[:2], key=lambda g: g["minx"])
    letters = sorted([g for g in blues if g not in horns], key=lambda g: g["minx"])
    names = list(zip(whites, ["M", "Tie", "n", "d"])) + list(zip(horns, ["Horn_L", "Horn_R"])) + list(zip(letters, ["P", "R", "O", "S"]))
    if len(whites) != 4 or len(letters) != 4:
        raise RuntimeError(f"unexpected logo structure: {len(whites)} white, {len(blues)} blue groups")

    depth, standoff = sg["letter_depth"], sg["standoff"]
    made = []
    for g, nm in names:
        cd = bpy.data.curves.new(f"SIGN_{nm}", "CURVE")
        cd.dimensions = "2D"
        cd.fill_mode = "BOTH"
        cd.extrude = depth / 2
        cd.bevel_depth = 0.0006
        cd.bevel_resolution = 2
        cd.resolution_u = 6
        for i in g["members"]:
            src = g["o"].data.splines[i]
            if src.type == "BEZIER":
                sp = cd.splines.new("BEZIER")
                sp.bezier_points.add(len(src.bezier_points) - 1)
                for a, b in zip(src.bezier_points, sp.bezier_points):
                    b.co = to_local(g["o"], a.co)
                    b.handle_left = to_local(g["o"], a.handle_left)
                    b.handle_right = to_local(g["o"], a.handle_right)
                    b.handle_left_type, b.handle_right_type = a.handle_left_type, a.handle_right_type
            else:
                sp = cd.splines.new("POLY")
                sp.points.add(len(src.points) - 1)
                for a, b in zip(src.points, sp.points):
                    v = to_local(g["o"], a.co)
                    b.co = (v.x, v.y, 0, 1)
            sp.use_cyclic_u = True
        cd.materials.append(blue if g["blue"] else white)
        ob = bpy.data.objects.new(f"AST_014_Sign_{nm}", cd)
        ob.parent = root
        ob.location = (0, -(standoff + depth / 2), 0)
        ob.rotation_euler = (math.radians(90), 0, 0)
        ob["mp_sign_part"] = nm
        for c in root.users_collection:
            c.objects.link(ob)
        made.append(ob)
    for o in imported:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data.users == 0:
            bpy.data.curves.remove(data)
    for c in list(bpy.data.collections):
        if c.name.lower().startswith("mindpros-logo") and not c.objects:
            bpy.data.collections.remove(c)

    # rule and tagline (separate, editable)
    r = sg["rule"]
    rx0, rx1 = (r["x0_svg"] - vbw / 2) * s, (r["x1_svg"] - vbw / 2) * s
    ry = -(r["y_svg"] - vbh / 2) * s
    me = bpy.data.meshes.new("SIGN_Rule")
    w, h, dd = rx1 - rx0, r["h_svg"] * s, r["depth"]
    vs = [(x, y, z) for x in (rx0, rx1) for y in (-dd / 2, dd / 2) for z in (ry - h / 2, ry + h / 2)]
    me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(silver)
    rule = bpy.data.objects.new("AST_014_Sign_Rule", me)
    rule.parent = root
    rule.location = (0, -(0.005 + dd / 2), 0)
    for c in root.users_collection:
        c.objects.link(rule)
    made.append(rule)

    t = sg["tagline"]
    font_path = t["font"].split(" ")[0]
    fnt = bpy.data.fonts.load(font_path, check_existing=True)
    fnt.pack()
    td = bpy.data.curves.new("SIGN_Tagline", "FONT")
    td.body = t["text"]
    td.font = fnt
    td.align_x = "LEFT"
    td.extrude = 0.0025
    td.materials.append(silver)
    tg = bpy.data.objects.new("AST_014_Sign_Tagline", td)
    tg.parent = root
    tg.rotation_euler = (math.radians(90), 0, 0)
    for c in root.users_collection:
        c.objects.link(tg)
    # size from cap height, then tracking to the measured width
    cap_target = (t["baseline_svg"] - t["cap_top_svg"]) * s
    width_target = (t["x1_svg"] - t["x0_svg"]) * s
    td.size = 1.0
    bpy.context.view_layer.update()
    cap_ratio = tg.dimensions.y if tg.dimensions.y > 0 else 0.72   # local Y = letter height (all caps, no descenders)
    td.size = cap_target / cap_ratio
    for _ in range(30):
        bpy.context.view_layer.update()
        wnow = tg.dimensions.x
        if abs(wnow - width_target) < 0.0005:
            break
        td.space_character = max(0.5, td.space_character * (1 + (width_target - wnow) / wnow))
    tg.location = ((t["x0_svg"] - vbw / 2) * s, -(0.005 + 0.0025), -(t["baseline_svg"] - vbh / 2) * s)
    made.append(tg)
    bpy.context.view_layer.update()
    return made, {"tagline_size": round(td.size, 5), "tagline_tracking": round(td.space_character, 4),
                  "tagline_width_m": round(tg.dimensions.x, 4), "tagline_width_target_m": round(width_target, 4),
                  "cap_height_m": round(cap_target, 4)}


# ---------------------------------------------------------------- checks and previews
def world_bbox(objs):
    # Original-data bounds: in Blender 5.3 the evaluated bound_box of CURVE objects is padded to about +/-1 m
    # (verified against the evaluated mesh vertices), while o.bound_box matches the real geometry.
    bpy.context.view_layer.update()
    pts = []
    for o in objs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts


def proj_box(scene, cam, pts):
    uv = [world_to_camera_view(scene, cam, p) for p in pts]
    us, vs = [100 * q.x for q in uv], [100 * (1 - q.y) for q in uv]
    return min(us), max(us), min(vs), max(vs)


def overlap(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[2], b[2]))


def tmp_light_and_cam(name, loc, target, lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cam = bpy.data.objects.new(name, cd)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam["mp_status"] = "VALIDATION_ONLY_P00_03"
    coll("VALIDATION_HELPERS").objects.link(cam)
    return cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--glb-version", default="v003")
    ap.add_argument("--previews", required=True)
    ap.add_argument("--report", required=True)
    a = ap.parse_args(pp.script_args())
    out, prev, rep_p = Path(a.out).resolve(), Path(a.previews).resolve(), Path(a.report).resolve()
    if out.exists():
        sys.exit(f"REFUSED: {out} exists")
    bpy.ops.wm.open_mainfile(filepath=str(Path(a.base).resolve()))
    scene = bpy.context.scene
    scene.render.fps = 30
    rep = {"base": a.base, "out": str(out), "glb_version": a.glb_version, "checks": []}

    def check(name, ok, value=None):
        rep["checks"].append({"check": name, "pass": bool(ok), "value": value})

    removed = remove_proxies()
    rep["proxies_removed"] = removed
    # roots (stable IDs) and their transforms from the environment parameters
    desk = new_root("AST_012_Desk", "AST-012", "ENV-001", "DESK", (0, 0, 0))
    matr = new_root("AST_013_Desk_Mat", "AST-013", "ENV-002", "DESK", P["mat"]["root_world"])
    wall = new_root("AST_015_Wall", "AST-015", "ENV-005", "BACKGROUND", P["wall"]["root_world"])
    floor = new_root("ENV_003_Floor", None, "ENV-003", "BACKGROUND", (0, 0, 0))
    tray = new_root("AST_017_Cable_Tray", "AST-017", "CON-006", "PHYSICAL_CABLES", P["tray"]["root_world"])
    sg = P["sign"]
    s = sg["scale_m_per_unit"]
    ox, _, oz = sg["svg_origin_world"]
    sign = new_root("AST_014_Wall_Sign", "AST-014", "ENV-007", "BACKGROUND",
                    (ox + 460.0 * s, sg["panel_front_y"], oz - 170.1 * s))
    for r_, st in ((desk, "BUILT_P00_03"), (matr, "BUILT_P00_03"), (wall, "BUILT_P00_03"), (floor, "BUILT_P00_03"), (tray, "BUILT_P00_03"), (sign, "BUILT_P00_03")):
        r_["mp_status"] = st
    imports = {}
    for asset, root in (("ENV-001", desk), ("ENV-002", matr), ("ENV-003", floor), ("ENV-005", wall), ("CON-006", tray)):
        n, src = import_glb(asset, a.glb_version, root)
        imports[asset] = {"meshes": n, "source": src}
    merge_duplicate_materials()
    m = bpy.data.materials.get("MP_Woven_Textile")
    if m:
        woven_normal(m)
    made, sign_info = build_sign(sign)
    rep["imports"], rep["sign"] = imports, sign_info
    sync_viewport_colors()

    # ---------------- checks
    for rn in ENV_ROOTS:
        r = bpy.data.objects.get(rn)
        left = [o.name for o in r.children_recursive if o.name.startswith("PXY_")] if r else ["missing root"]
        check(f"{rn}: proxies replaced", not left, left)
    check("slat instances share one mesh", len({o.data.name for o in wall.children if o.name.startswith("slat_")}) == 1,
          len([o for o in wall.children if o.name.startswith("slat_")]))
    parts = sorted(o.get("mp_sign_part", o.name) for o in sign.children)
    check("sign parts (M, Tie, n, d, horns, P, R, O, S, rule, tagline)", len(sign.children) == 12, parts)
    check("tagline spelling", bpy.data.objects["AST_014_Sign_Tagline"].data.body == "THE PROFESSIONAL MINDS")
    check("no backing plate behind the sign", all(o.type in ("CURVE", "FONT") or o.name == "AST_014_Sign_Rule" for o in sign.children))
    font = bpy.data.objects["AST_014_Sign_Tagline"].data.font
    check("tagline font packed (no external font path)", font.packed_file is not None, font.name)
    check("tagline width matches measured width (+-5 mm)", abs(sign_info["tagline_width_m"] - sign_info["tagline_width_target_m"]) < 0.005,
          [sign_info["tagline_width_m"], sign_info["tagline_width_target_m"]])

    cam = scene.camera
    sign_pts = world_bbox([o for o in sign.children])
    sb = proj_box(scene, cam, sign_pts)
    mon = {k: world_bbox([o for o in bpy.data.objects[k].children_recursive if o.type == "MESH" and "Panel" in o.name])
           for k in ("AST_005_Display_Products", "AST_007_Display_Government")}
    for k, pts in mon.items():
        mb = proj_box(scene, cam, pts)
        check(f"sign clear of {k} in CAM_MASTER (2D overlap %^2)", overlap(sb, mb) == 0, round(overlap(sb, mb), 3))
        gap = min(p.z for p in sign_pts) - max(p.z for p in pts)
        check(f"sign above {k} top (3D gap m)", gap > 0.02, round(gap, 4))
    words = [o for o in sign.children if o.get("mp_sign_part") in ("M", "Tie", "n", "d", "Horn_L", "Horn_R", "P", "R", "O", "S")]
    wb = proj_box(scene, cam, world_bbox(words))
    rep["sign_parts_projected_pct"] = {o.get("mp_sign_part"): [round(v, 2) for v in proj_box(scene, cam, world_bbox([o]))] for o in words}
    check("wordmark extent vs reference (36.87-63.38% x, top 7.64%)",
          abs(wb[0] - 36.87) < 1.0 and abs(wb[1] - 63.38) < 1.0 and abs(wb[2] - 7.64) < 1.0, [round(v, 2) for v in wb])
    # wall / desk / devices clearances
    slat_front = P["wall"]["slat_front_y_world"]
    mon_back = max(p.y for pts in mon.values() for p in pts)
    check("monitor backs in front of the slats (m)", mon_back < slat_front - 0.03, round(slat_front - mon_back, 4))
    letters_back = max(p.y for p in sign_pts)
    check("sign letters in front of the centre panel (gap m)", letters_back <= sg["panel_front_y"] - 0.004, round(sg["panel_front_y"] - letters_back, 4))
    dtop = max(p.z for p in world_bbox([o for o in desk.children if o.name.startswith("desk_top")]))
    check("desk top at 0.750 m", abs(dtop - 0.75) < 0.0015, round(dtop, 4))
    mz = world_bbox([o for o in matr.children if o.name.startswith("mat_body")])
    check("mat lies on the desk (bottom z)", abs(min(p.z for p in mz) - 0.75) < 0.001, round(min(p.z for p in mz), 4))
    for k in ("AST_006_Keyboard", "AST_003_Codex_Micro", "AST_010_Mouse"):
        ob = bpy.data.objects[k]
        inside = min(p.x for p in mz) < ob.location.x < max(p.x for p in mz) and min(p.y for p in mz) < ob.location.y < max(p.y for p in mz)
        check(f"{k} sits on the mat", inside, [round(v, 3) for v in ob.location])
    tb = world_bbox(list(tray.children))
    clamp_y0 = P["desk"]["depth"] / 2 - P["desk"]["arm_clamp_zone"]["jaw_depth"]
    check("tray clear of the arm clamp jaw (m)", max(p.y for p in tb) < clamp_y0, round(clamp_y0 - max(p.y for p in tb), 4))
    check("tray below the desk rails", max(p.z for p in tb) <= 0.75 - 0.04 + 1e-4, round(max(p.z for p in tb), 4))

    # ---------------- previews
    prev.mkdir(parents=True, exist_ok=True)
    TAG = Path(a.out).stem.split("_")[-1]   # preview suffix follows the output version, so earlier previews are kept
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.render.filepath = str(prev / f"P00-03_front_workbench_{TAG}.png")
    bpy.ops.render.render(write_still=True)

    # oblique EEVEE details with a temporary validation light (not production lighting, removed before saving)
    light = bpy.data.objects.new("TMP_VALIDATION_AREA", bpy.data.lights.new("TMP_VALIDATION_AREA", "AREA"))
    light.data.energy, light.data.size = 400, 1.2
    light.location = (-1.2, -1.6, 2.6)
    light.rotation_euler = (Vector((0, 0.4, 1.2)) - light.location).to_track_quat("-Z", "Y").to_euler()
    coll("VALIDATION_HELPERS").objects.link(light)
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    old_bg = (tuple(bg.inputs[0].default_value), bg.inputs[1].default_value) if bg else None
    if bg:
        bg.inputs[0].default_value = (0.05, 0.05, 0.055, 1)
        bg.inputs[1].default_value = 0.4
    scene.render.engine = "BLENDER_EEVEE"
    try:
        scene.eevee.taa_render_samples = 16
    except AttributeError:
        pass
    shots = {
        f"P00-03_oblique_sign_slats_eevee_{TAG}.png": ((-1.05, -0.15, 1.75), (-0.05, 0.53, 1.72), 35),
        f"P00-03_oblique_desk_mat_tray_eevee_{TAG}.png": ((-1.55, -0.95, 0.95), (-0.2, 0.15, 0.70), 28),
    }
    cams = []
    for fn, (loc, tgt, lens) in shots.items():
        c = tmp_light_and_cam("CAM_VALIDATE_" + fn.split("_")[2].upper(), loc, tgt, lens)
        cams.append(c)
        scene.camera = c
        scene.render.filepath = str(prev / fn)
        bpy.ops.render.render(write_still=True)
    scene.camera = cam
    for c in cams:
        bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(light, do_unlink=True)
    if bg and old_bg:
        bg.inputs[0].default_value, bg.inputs[1].default_value = old_bg
    scene.render.engine = "BLENDER_WORKBENCH"
    rep["previews"] = [str(prev / f"P00-03_front_workbench_{TAG}.png")] + [str(prev / f) for f in shots]

    # ---------------- save, reopen, verify
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
    n1 = len(bpy.data.objects)
    roots1 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    bpy.ops.wm.open_mainfile(filepath=str(out))
    roots2 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    check("reopen: object count and roots unchanged", n1 == len(bpy.data.objects) and roots1 == roots2, [n1, len(bpy.data.objects), roots2])
    check("reopen: no missing external files", not missing, missing)
    check("reopen: no temporary validation objects saved", not [o.name for o in bpy.data.objects if o.name.startswith(("TMP_", "CAM_VALIDATE"))])
    check("reopen: CAM_MASTER active", bpy.context.scene.camera and bpy.context.scene.camera.name == "CAM_MASTER")
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    for c in rep["checks"]:
        print("CHK", "PASS" if c["pass"] else "FAIL", c["check"], c["value"] if c["value"] is not None else "")
    print("CHK ALL", "PASS" if rep["all_pass"] else "FAIL", "| sign", sign_info, "| imports", imports)


if __name__ == "__main__":   # importable by later Phase 00 scripts for its helpers
    main()
