"""Phase 00.04: dual monitor assembly in the master.

- replaces the display and arm proxies (AST-005, AST-007, AST-011) with the Sculta sources DSP-001 (one housing, shared
  mesh data between both displays) and DSP-003 (dual arm, one joint EMPTY per hinge)
- builds each active display plane separately (0.700 x 0.394 m quad, UV_Panel 0-1 physical, UV_Content 0-1 upright
  content) with its own material, plus a temporary test grid + circle image
- adds sockets (VESA, connectors, top) and the independent screen anchors for P04-C05 (Products) and P05-C01 (Government)
- layout presets from display_params.json: reference_layout (Government portrait) and dual_landscape (same objects);
  test stills of both, then restores reference_layout
- previews: CAM_MASTER front, rear and clamp views (wall hidden for the rear views); cable route guides for 00.09
- checks, save as a new version, reopen and re-verify

blender -b --factory-startup --python phase00_displays.py -- --base <in.blend> --out <out.blend> --glb-version v001
        --previews <dir> --report <json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_environment as env  # noqa: E402  (helpers only; its main() is guarded)

ROOT = pp.ROOT
DP = json.loads((ROOT / "06_Master_Workstation/01_Layout/display_params.json").read_text(encoding="utf-8"))
PAN, ARM = DP["panel"], DP["arm"]
DSP001 = "03_Asset_Library/05_Displays/DSP-001_Samsung_Odyssey_G8_G80SD"
DSP003 = "03_Asset_Library/05_Displays/DSP-003_Monitor_Arms"
TEX_DIR = ROOT / "03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures"
DISPLAYS = {"products": ("AST_005_Display_Products", "AST-005", "P04-C05"),
            "government": ("AST_007_Display_Government", "AST-007", "P05-C01")}
JOINTS = ["J1_Swivel", "J2_Lift", "J3_Head_Level", "J4_Head_Swivel", "J5_Pan", "J6_Tilt", "J7_Rotate"]
JOINT_AXIS = {"J1_Swivel": 2, "J2_Lift": 0, "J3_Head_Level": 0, "J4_Head_Swivel": 2, "J5_Pan": 2, "J6_Tilt": 0, "J7_Rotate": 1}
PART_JOINT = {"shoulder": "J1_Swivel", "lug": "J1_Swivel", "hinge_pin": "J1_Swivel", "body": "J2_Lift", "guides": "J2_Lift", "elbow": "J4_Head_Swivel",
              "head_link": "J4_Head_Swivel", "tilt_knuckle": "J5_Pan", "tilt_block": "J6_Tilt", "vesa_plate": "J7_Rotate"}


# ---------------------------------------------------------------- generic helpers
def empty(name, parent, loc=(0, 0, 0), size=0.03, kind="PLAIN_AXES", collection=None):
    e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    e.empty_display_type, e.empty_display_size = kind, size
    if not e.users_collection:
        (collection or parent.users_collection[0]).objects.link(e)
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.location, e.rotation_euler = loc, (0, 0, 0)
    return e


def remove_proxies(roots):
    n = 0
    for rn in roots:
        r = bpy.data.objects.get(rn)
        for ob in list(r.children_recursive) if r else []:
            if ob.name.startswith("PXY_"):
                bpy.data.objects.remove(ob, do_unlink=True)
                n += 1
    return n


def import_parts(path):
    """Import a Sculta GLB; return {part_name: (mesh_object, rest_matrix)} with the import EMPTYs removed."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    parts = {}
    for ob in new:
        if ob.type == "MESH":
            parts[ob.name] = (ob, ob.matrix_world.copy())
    for ob in new:
        if ob.type == "EMPTY":
            bpy.data.objects.remove(ob, do_unlink=True)
    return parts


def place(ob, parent, local, rel_src):
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = local
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    parent.users_collection[0].objects.link(ob)
    ob["mp_source"] = rel_src


# ---------------------------------------------------------------- test content
def test_image(name, w, h):
    """Upright test card: grid every 1/16 of the width, centre cross, circle (diameter 80 % of the short side),
    an UP arrow at the top and coloured corners (TL red, TR green, BL blue, BR yellow)."""
    path = TEX_DIR / f"{name}.png"
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (0.04, 0.07, 0.14)
    img[..., 3] = 1
    yy, xx = np.mgrid[0:h, 0:w]                      # row 0 = top
    step = w / 16
    grid = (np.abs((xx + 0.5) % step - step / 2) > step / 2 - 1.2) | (np.abs((yy + 0.5) % step - step / 2) > step / 2 - 1.2)
    img[grid, :3] = (0.55, 0.6, 0.7)
    cross = (np.abs(xx - w / 2) < 2) | (np.abs(yy - h / 2) < 2)
    img[cross, :3] = (0.95, 0.95, 0.95)
    r = 0.4 * min(w, h)
    d = np.hypot(xx - w / 2 + 0.5, yy - h / 2 + 0.5)
    img[np.abs(d - r) < 2.5, :3] = (1.0, 0.85, 0.1)
    # UP arrow (triangle) near the top centre
    ah, aw = 0.10 * min(w, h), 0.08 * min(w, h)
    top = 0.06 * min(w, h)
    tri = (yy >= top) & (yy <= top + ah) & (np.abs(xx - w / 2) <= (yy - top) / ah * aw / 2)
    img[tri, :3] = (0.1, 0.9, 0.4)
    c = int(0.07 * min(w, h))
    img[:c, :c, :3] = (0.9, 0.1, 0.1)
    img[:c, -c:, :3] = (0.1, 0.8, 0.2)
    img[-c:, :c, :3] = (0.1, 0.3, 1.0)
    img[-c:, -c:, :3] = (1.0, 0.9, 0.1)
    path.parent.mkdir(parents=True, exist_ok=True)
    im = bpy.data.images.get(name) or bpy.data.images.new(name, w, h, alpha=False)
    im.scale(w, h)
    im.pixels.foreach_set(np.flipud(img).ravel())  # Blender rows start at the bottom
    im.filepath_raw = str(path)
    im.file_format = "PNG"
    im.save()
    im.source = "FILE"
    im.filepath = bpy.path.relpath(str(path)) if bpy.data.filepath else str(path)
    im.reload()
    im["mp_status"] = "TEMP_TEST_CONTENT_P00_04"
    return im


def screen_material(name, img):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV_Content"
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = "MP_Screen_Content"; tex.image = img
    bsdf.inputs["Base Color"].default_value = (0.005, 0.005, 0.006, 1)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Emission Strength"].default_value = 1.0
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    nt.nodes.active = tex
    m.diffuse_color = (0.05, 0.06, 0.08, 1)
    m["mp_status"] = "WIP_P00_04 (test content; production content set per component)"
    return m


def build_screen(name, parent, mat):
    w, h, y = PAN["active_w"], PAN["active_h"], PAN["screen_y"]
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    me.clear_geometry()
    me.from_pydata([(-w / 2, y, -h / 2), (w / 2, y, -h / 2), (w / 2, y, h / 2), (-w / 2, y, h / 2)], [], [(0, 1, 2, 3)])
    for nm in ("UV_Panel", "UV_Content"):
        if nm not in me.uv_layers:
            me.uv_layers.new(name=nm)
    for li, uvc in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        me.uv_layers["UV_Panel"].data[li].uv = uvc
    me.materials.clear()
    me.materials.append(mat)
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    if not ob.users_collection:
        parent.users_collection[0].objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = Matrix.Identity(4)
    ob["mp_surface"] = "active_display_plane"
    return ob


def set_content_uv(screen, roll):
    """UV_Content = the quad's position in the upright (root) frame, normalised to 0-1: content stays upright for any roll."""
    me = screen.data
    R = Matrix.Rotation(roll, 3, "Y")
    pts = [R @ me.vertices[me.loops[li].vertex_index].co for li in range(len(me.loops))]
    xs, zs = [p.x for p in pts], [p.z for p in pts]
    for li, p in enumerate(pts):
        me.uv_layers["UV_Content"].data[li].uv = ((p.x - min(xs)) / (max(xs) - min(xs)), (p.z - min(zs)) / (max(zs) - min(zs)))
    me.uv_layers["UV_Content"].active = True
    me.uv_layers["UV_Content"].active_render = True
    return (max(xs) - min(xs)), (max(zs) - min(zs))


# ---------------------------------------------------------------- layouts
def apply_layout(name, S):
    lay = DP["layouts"][name]
    for side, (rn, ast, comp) in DISPLAYS.items():
        L = lay[side]
        root = bpy.data.objects[rn]
        root.location = L["center"]
        root.rotation_euler = (0, 0, math.radians(L["yaw_deg"]))
        roll = math.radians(L["roll_deg"])
        S[side]["panel"].rotation_euler = (0, roll, 0)
        cw, ch = set_content_uv(S[side]["screen"], roll)
        portrait = ch > cw
        img = S["img_portrait"] if portrait else S["img_landscape"]
        S[side]["mat"].node_tree.nodes["MP_Screen_Content"].image = img
        anc = S[side]["anchor"]
        anc.rotation_euler = (0, -roll, 0)               # anchor stays upright: X = content right, Z = content up
        px = PAN["content_px_landscape"]
        anc["mp_content_px"] = [px[1], px[0]] if portrait else list(px)
        anc["mp_content_size_m"] = [round(cw, 4), round(ch, 4)]
        anc["mp_orientation"] = "portrait" if portrait else "landscape"
        root["mp_layout"] = name
        for jn in JOINTS:
            j = S["joints"][side][jn]
            r = [0.0, 0.0, 0.0]
            r[JOINT_AXIS[jn]] = lay["arm"][side]["joints"][jn]
            j.rotation_euler = r
    bpy.context.scene["mp_layout"] = name
    bpy.data.objects["AST_011_Monitor_Arm"]["mp_layout"] = name
    bpy.context.view_layer.update()
    cable_guides(S)


def cable_guides(S):
    """Route guides for 00.09 (helpers, not production cables): connector socket -> arm guides -> base -> desk edge -> tray."""
    arm_root = bpy.data.objects["AST_011_Monitor_Arm"]
    tray = bpy.data.objects.get("AST_017_Cable_Tray")
    L, z_off = ARM["L"], -0.019
    for side in DISPLAYS:
        j2 = S["joints"][side]["J2_Lift"].matrix_world
        conn = S[side]["socket_conn"].matrix_world.translation
        pts = [conn, conn + Vector((0, 0, -0.06))]
        pts += [j2 @ Vector((0, 0.7 * L, z_off - 0.006)), j2 @ Vector((0, 0.35 * L, z_off - 0.006))]
        pts += [arm_root.matrix_world @ Vector((0.03 if side == "products" else -0.03, 0.05, 0.07)),
                arm_root.matrix_world @ Vector((0.03 if side == "products" else -0.03, 0.085, 0.0)),
                arm_root.matrix_world @ Vector((0.03 if side == "products" else -0.03, 0.085, -0.05))]
        if tray:
            tw = tray.matrix_world.translation
            pts.append(Vector((arm_root.matrix_world.translation.x + (0.03 if side == "products" else -0.03), tw.y + 0.03, tw.z + 0.11)))
        name = f"GUIDE_CableRoute_{side.capitalize()}"
        cu = bpy.data.curves.get(name) or bpy.data.curves.new(name, "CURVE")
        cu.splines.clear()
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.003, 2
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*q, 1)
        ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, cu)
        if not ob.users_collection:
            env.coll("VALIDATION_HELPERS").objects.link(ob)
        ob.hide_render = True
        ob["mp_status"] = "GUIDE_FOR_P00_09 (route only, not a cable)"
        mat = env.material("MP_Guide_Route", (0.9, 0.35, 0.05), rough=0.6)
        if not cu.materials:
            cu.materials.append(mat)


# ---------------------------------------------------------------- measurements
def bvh(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        off = len(verts)
        verts += [o.matrix_world @ v.co for v in me.vertices]
        polys += [[off + i for i in p.vertices] for p in me.polygons]
        o.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0) if polys else None


def intersects(a, b):
    ta, tb = bvh(a), bvh(b)
    return bool(ta and tb and ta.overlap(tb))


def wb(objs):
    pts = env.world_bbox(objs)
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--glb-version", default="v001", help="DSP-001 panel version")
    ap.add_argument("--arm-version", default="v001", help="DSP-003 arm version")
    ap.add_argument("--previews", required=True)
    ap.add_argument("--report", required=True)
    a = ap.parse_args(pp.script_args())
    out, prev, rep_p = Path(a.out).resolve(), Path(a.previews).resolve(), Path(a.report).resolve()
    if out.exists():
        sys.exit(f"REFUSED: {out} exists")
    bpy.ops.wm.open_mainfile(filepath=str(Path(a.base).resolve()))
    scene = bpy.context.scene
    scene.render.fps = 30
    TAG = out.stem.split("_")[-1]
    rep = {"base": a.base, "out": str(out), "glb_version": a.glb_version, "checks": [], "measures": {}}

    def check(name, ok, value=None):
        rep["checks"].append({"check": name, "pass": bool(ok), "value": value})

    rep["proxies_removed"] = remove_proxies(["AST_005_Display_Products", "AST_007_Display_Government", "AST_011_Monitor_Arm"])

    # ---------------- panels
    v = a.glb_version
    hp = import_parts(ROOT / DSP001 / "02_Sculta/Exports" / f"DSP-001_{v}.glb")
    imgL = test_image("TEST_screen_grid_landscape_1024x576", 1024, 576)
    imgP = test_image("TEST_screen_grid_portrait_576x1024", 576, 1024)
    S = {"img_landscape": imgL, "img_portrait": imgP, "joints": {}}
    ring_base = bpy.data.materials.get("MP_Display_Rear_Ring")
    for side, (rn, ast, comp) in DISPLAYS.items():
        root = bpy.data.objects[rn]
        root["mp_status"] = "BUILT_P00_04"
        tag = ast.replace("-", "_")
        panel = empty(f"{tag}_Panel", root, size=0.05)
        panel["mp_note"] = "rotation Y = roll about the screen normal (portrait = 90 deg)"
        for pn, (ob, M) in hp.items():
            base = pn.split(".")[0]
            if side == "products":
                o = ob
                o.name = f"{tag}_{base}"
            else:
                o = bpy.data.objects.new(f"{tag}_{base}", ob.data)          # shared housing mesh data
                panel.users_collection[0].objects.link(o)
            place(o, panel, M, f"{DSP001}/02_Sculta/Exports/DSP-001_{v}.glb")
            if base == "dsp_rear_ring" and ring_base:                         # ring lighting controllable per display
                rm = bpy.data.materials.get(f"MP_Display_Rear_Ring_{side.capitalize()}") or ring_base.copy()
                rm.name = f"MP_Display_Rear_Ring_{side.capitalize()}"
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = rm
        mat = screen_material(f"MP_Screen_{side.capitalize()}", imgL)
        scr = build_screen(f"{tag}_Screen", panel, mat)
        sv = empty(f"{tag}_SOCKET_VESA", panel, (0, PAN["vesa_floor_y"], 0), 0.04, "ARROWS")
        sc = empty(f"{tag}_SOCKET_Connectors", panel, tuple(PAN["connector_socket"]), 0.03, "ARROWS")
        st = empty(f"{tag}_SOCKET_Top", panel, tuple(PAN["top_socket"]), 0.03, "ARROWS")
        anc = empty(f"ANCHOR_{comp}_Screen", panel, (0, PAN["screen_y"] - 0.0005, 0), 0.1, "IMAGE" if False else "CUBE")
        anc.empty_display_size = 0.02
        anc["mp_component"], anc["mp_display"] = comp, ast
        anc["mp_note"] = "screen content anchor: X = content right, Z = content up, -Y = out of the screen"
        S[side] = {"panel": panel, "screen": scr, "mat": mat, "socket_vesa": sv, "socket_conn": sc, "socket_top": st, "anchor": anc}
    env.merge_duplicate_materials()

    # ---------------- arm
    arm_root = bpy.data.objects["AST_011_Monitor_Arm"]
    arm_root.location, arm_root.rotation_euler = ARM["root_world"], (0, 0, 0)
    arm_root["mp_status"] = "BUILT_P00_04"
    ap_ = import_parts(ROOT / DSP003 / "02_Sculta/Exports" / f"DSP-003_{a.arm_version}.glb")
    L, h, o = ARM["L"], ARM["h"], ARM["o"]
    rest = {}
    for side in DISPLAYS:
        z, x = ARM["shoulder_z"][side], ARM.get("shoulder_x", {}).get(side, 0.0)
        js = {}
        par = arm_root
        locs = {"J1_Swivel": (x, 0, z), "J2_Lift": (0, o, 0), "J3_Head_Level": (0, L, 0), "J4_Head_Swivel": (0, 0, 0),
                "J5_Pan": (0, h, 0), "J6_Tilt": (0, 0, 0), "J7_Rotate": (0, 0, 0)}
        world = {"J1_Swivel": (x, 0, z), "J2_Lift": (x, o, z), "J3_Head_Level": (x, o + L, z), "J4_Head_Swivel": (x, o + L, z),
                 "J5_Pan": (x, o + L + h, z), "J6_Tilt": (x, o + L + h, z), "J7_Rotate": (x, o + L + h, z)}
        for jn in JOINTS:
            j = empty(f"AST_011_{side.capitalize()}_{jn}", par, locs[jn], 0.03, "ARROWS")
            j["mp_joint_axis"] = "XYZ"[JOINT_AXIS[jn]]
            js[jn] = j
            par = j
        S["joints"][side] = js
        rest[side] = world
    for pn, (ob, M) in ap_.items():
        base = pn.split(".")[0]
        bits = base.split("_", 2)                      # arm_<side>_<part> or arm_<basepart>
        if len(bits) == 3 and bits[1] in DISPLAYS:
            side, part = bits[1], bits[2]
            jn = PART_JOINT[part]
            jr = Matrix.Translation(Vector(rest[side][jn]))
            place(ob, S["joints"][side][jn], jr.inverted() @ M, f"{DSP003}/02_Sculta/Exports/DSP-003_{a.arm_version}.glb")
        else:
            place(ob, arm_root, M, f"{DSP003}/02_Sculta/Exports/DSP-003_{a.arm_version}.glb")
        ob.name = f"AST_011_{base}"
    env.merge_duplicate_materials()
    env.sync_viewport_colors()

    # ---------------- layouts: test both, restore reference
    cam = scene.camera
    prev.mkdir(parents=True, exist_ok=True)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", True, True
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    disp_objs = {s: [o for o in S[s]["panel"].children if o.type == "MESH"] for s in DISPLAYS}
    housing = {s: [o for o in disp_objs[s] if not o.name.endswith("_Screen")] for s in DISPLAYS}
    arm_side = {s: [o for o in S["joints"][s]["J1_Swivel"].children_recursive if o.type == "MESH"] for s in DISPLAYS}
    arm_base = [o for o in arm_root.children if o.type == "MESH"]
    sign = [o for o in bpy.data.objects["AST_014_Wall_Sign"].children]
    rep["previews"] = []

    def layout_checks(name):
        meas = {}
        for s in DISPLAYS:
            j7 = S["joints"][s]["J7_Rotate"].matrix_world
            plate_face = j7 @ Vector((0, ARM["d_h"], 0))
            vesa = S[s]["socket_vesa"].matrix_world.translation
            gap = (plate_face - vesa).length
            pn = S[s]["panel"].matrix_world.to_3x3().normalized()
            jr = j7.to_3x3().normalized()
            align_n = jr.col[1].dot(-pn.col[1])
            align_x = abs(jr.col[0].dot(pn.col[0]))
            check(f"{name}: {s} VESA plate seated on the panel (gap mm)", gap < 0.001, round(gap * 1000, 3))
            check(f"{name}: {s} plate parallel to the panel back and rotated with it", align_n > 0.9999 and align_x > 0.9999, [round(align_n, 6), round(align_x, 6)])
            cu = S[s]["screen"].data.uv_layers["UV_Content"]
            mw = S[s]["screen"].matrix_world
            corners = {tuple(round(c) for c in cu.data[li].uv): mw @ S[s]["screen"].data.vertices[S[s]["screen"].data.loops[li].vertex_index].co for li in range(4)}
            up = (corners[(0, 1)] - corners[(0, 0)]).normalized()
            right = (corners[(1, 0)] - corners[(0, 0)]).normalized()
            rootx = bpy.data.objects[DISPLAYS[s][0]].matrix_world.to_3x3().col[0].normalized()
            check(f"{name}: {s} content upright (up . Z, right . root X)", up.z > 0.9999 and right.dot(rootx) > 0.9999, [round(up.z, 6), round(right.dot(rootx), 6)])
            img = S[s]["mat"].node_tree.nodes["MP_Screen_Content"].image
            cw, ch = S[s]["anchor"]["mp_content_size_m"]
            ar_img, ar_phys = img.size[0] / img.size[1], cw / ch
            check(f"{name}: {s} test card aspect matches the display (circle stays round)", abs(ar_img / ar_phys - 1) < 0.015, [round(ar_img, 4), round(ar_phys, 4)])
            meas[s] = {"panel_bbox": [[round(v, 4) for v in b] for b in wb(housing[s])],
                       "cam_master_pct": [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(housing[s]))]}
            # arm side vs both panels (plate, tilt block and knuckle sit in/at the own recess by design)
            moving = [o for o in arm_side[s] if not any(k in o.name for k in ("vesa_plate", "tilt_block"))]
            for t in DISPLAYS:
                check(f"{name}: {s} arm clear of the {t} panel", not intersects(moving, housing[t]))
        check(f"{name}: panels do not intersect", not intersects(housing["products"], housing["government"]))
        check(f"{name}: arms do not intersect each other", not intersects(arm_side["products"], arm_side["government"]))
        slat_front = env.P["wall"]["slat_front_y_world"]
        ymax = max(wb(housing["products"] + housing["government"] + arm_side["products"] + arm_side["government"] + arm_base)[1][1], 0)
        check(f"{name}: displays and arm clear of the wall slats (m)", ymax < slat_front - 0.01, round(slat_front - ymax, 4))
        zmin = min(wb(housing["government"])[0][2], wb(housing["products"])[0][2])
        check(f"{name}: panels above the desk top (m)", zmin > 0.75 + 0.02, round(zmin - 0.75, 4))
        ov = env.overlap(env.proj_box(scene, cam, env.world_bbox(housing["products"])), env.proj_box(scene, cam, env.world_bbox(housing["government"])))
        meas["cam_master_panel_overlap_pct2"] = round(ov, 3)
        sp = env.proj_box(scene, cam, env.world_bbox(sign))
        for s in DISPLAYS:
            check(f"{name}: sign clear of {s} in CAM_MASTER (overlap %^2)", env.overlap(sp, env.proj_box(scene, cam, env.world_bbox(housing[s]))) == 0)
        inframe = all(0 <= v <= 100 for s in DISPLAYS for v in meas[s]["cam_master_pct"])
        meas["inside_cam_master"] = inframe
        rep["measures"][name] = meas
        return meas

    # dual_landscape test still first, then reference_layout (left active)
    apply_layout("dual_landscape", S)
    m_dual = layout_checks("dual_landscape")
    check("dual_landscape: both panels inside CAM_MASTER (no alternate camera needed)", m_dual["inside_cam_master"], {s: m_dual[s]["cam_master_pct"] for s in DISPLAYS})
    check("dual_landscape: panels side by side without overlap in CAM_MASTER", m_dual["cam_master_panel_overlap_pct2"] == 0, m_dual["cam_master_panel_overlap_pct2"])
    f = prev / f"P00-04_test_dual_landscape_{TAG}.png"
    scene.render.filepath = str(f); bpy.ops.render.render(write_still=True); rep["previews"].append(str(f))
    snap = {o.name: o.matrix_world.copy() for o in arm_side["products"] + housing["products"]}
    apply_layout("reference_layout", S)
    m_ref = layout_checks("reference_layout")
    check("switch back: Products side unchanged between layouts", all((bpy.data.objects[n].matrix_world - M).to_3x3().is_identity or
          max(abs(x) for r in (bpy.data.objects[n].matrix_world - M) for x in r) < 1e-6 for n, M in snap.items()))
    # 00.02 landmarks for the displays (brief): Government x 19-36 %, y 24-74 %; Products x 36-65 %, y 34-65 %
    tgt = {"government": (19, 36, 24, 74), "products": (36, 65, 34, 65)}
    for s, t in tgt.items():
        b = m_ref[s]["cam_master_pct"]
        err = max(abs(b[i] - t[i]) for i in range(4))
        check(f"reference_layout: {s} panel within 3 % of the brief landmarks", err <= 3.0, {"got": b, "target": t, "max_err": round(err, 2)})
    f = prev / f"P00-04_front_reference_layout_{TAG}.png"
    scene.render.filepath = str(f); bpy.ops.render.render(write_still=True); rep["previews"].append(str(f))

    # clamp grips the desk (reference pose; base parts are layout independent)
    def part(n):
        return bpy.data.objects[f"AST_011_{n}"]
    pad_top = wb([part("arm_clamp_pad")])[1][2]
    plate_bot = wb([part("arm_base_plate")])[0][2]
    spine_front = wb([part("arm_clamp_spine")])[0][1]
    desk_back = env.P["desk"]["depth"] / 2
    check("clamp: pad presses the desk underside (z = 0.710)", abs(pad_top - 0.71) < 0.001, round(pad_top, 4))
    check("clamp: top plate sits on the desk top (z = 0.750)", abs(plate_bot - 0.75) < 0.001, round(plate_bot, 4))
    check("clamp: spine against the desk back edge", abs(spine_front - desk_back) < 0.001, round(spine_front, 4))
    desk_top = [o for o in bpy.data.objects["AST_012_Desk"].children if o.name.startswith("desk_top")]
    check("clamp jaw/pad do not penetrate the desk top", not intersects([part("arm_clamp_jaw"), part("arm_clamp_knob")], desk_top))
    check("arm clamp clear of the cable tray", not intersects([part(n) for n in ("arm_clamp_jaw", "arm_clamp_spine", "arm_clamp_pad", "arm_clamp_knob")],
                                                             [o for o in bpy.data.objects["AST_017_Cable_Tray"].children if o.type == "MESH"]))
    check("housing geometry shared between both displays", all(
        bpy.data.objects[f"AST_005_{n}"].data == bpy.data.objects[f"AST_007_{n}"].data
        for n in ("dsp_housing_edge", "dsp_bezel", "dsp_back_shell", "dsp_rear_ring", "dsp_connector_ports", "dsp_chin_tab")))
    check("screens are separate meshes with separate materials",
          S["products"]["screen"].data != S["government"]["screen"].data and S["products"]["mat"] != S["government"]["mat"])
    d = S["products"]["screen"].dimensions
    check("active display plane 0.700 x 0.394 m", abs(d.x - 0.700) < 1e-4 and abs(d.z - 0.394) < 1e-4, [round(d.x, 4), round(d.z, 4)])
    for s in DISPLAYS:
        uvs = [tuple(u.uv) for u in S[s]["screen"].data.uv_layers["UV_Panel"].data]
        check(f"{s}: UV_Panel spans exactly 0-1", sorted(uvs) == [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)], uvs)
    check("screen anchors present (P04-C05 Products, P05-C01 Government)", all(bpy.data.objects.get(f"ANCHOR_{c}_Screen") for c in ("P04-C05", "P05-C01")))

    # ---------------- rear and clamp previews (wall + sign hidden, temporary validation light and cameras)
    hidden = [o for o in bpy.data.objects["AST_015_Wall"].children_recursive] + sign
    for o in hidden:
        o.hide_render = True
    guides = [bpy.data.objects[f"GUIDE_CableRoute_{s.capitalize()}"] for s in DISPLAYS]
    for g in guides:
        g.hide_render = False
    sh.color_type = "MATERIAL"
    shots = {f"P00-04_rear_mount_cables_{TAG}.png": ((-0.15, 1.75, 1.55), (-0.27, 0.25, 0.98), 26),
             f"P00-04_clamp_detail_{TAG}.png": ((0.35, 1.05, 0.58), (-0.26, 0.44, 0.73), 40),
             f"P00-04_oblique_front_left_{TAG}.png": ((-1.35, -0.85, 1.35), (-0.3, 0.25, 1.05), 30)}
    vcams = []
    for fn, (loc, tg, lens) in shots.items():
        c = env.tmp_light_and_cam("CAM_VALIDATE_" + fn.split("_")[1].upper(), loc, tg, lens)
        c["mp_status"] = "VALIDATION_ONLY_P00_04"
        vcams.append(c)
        scene.camera = c
        if "oblique" in fn:
            for o in hidden:
                o.hide_render = False
            sh.color_type = "TEXTURE"
        scene.render.filepath = str(prev / fn)
        bpy.ops.render.render(write_still=True)
        rep["previews"].append(str(prev / fn))
    scene.camera = cam
    for c in vcams:
        bpy.data.objects.remove(c, do_unlink=True)
    for o in hidden:
        o.hide_render = False
    for g in guides:
        g.hide_render = True
    sh.color_type = "TEXTURE"

    # ---------------- save, reopen, verify
    ref_state = {o.name: [round(x, 6) for r in o.matrix_world for x in r] for o in housing["government"] + arm_side["government"]}
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
    n1 = len(bpy.data.objects)
    roots1 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    bpy.ops.wm.open_mainfile(filepath=str(out))
    roots2 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    drift = max(abs(x - y) for n, v in ref_state.items() for x, y in zip([x for r in bpy.data.objects[n].matrix_world for x in r], v))
    check("reopen: object count and roots unchanged", n1 == len(bpy.data.objects) and roots1 == roots2, [n1, len(bpy.data.objects), roots2])
    check("reopen: reference_layout restored and saved (Government transforms identical)", drift < 1e-5 and bpy.context.scene.get("mp_layout") == "reference_layout", drift)
    check("reopen: no missing external files", not missing, missing)
    check("reopen: no temporary validation objects saved", not [o.name for o in bpy.data.objects if o.name.startswith(("TMP_", "CAM_VALIDATE"))])
    check("reopen: CAM_MASTER active", bpy.context.scene.camera and bpy.context.scene.camera.name == "CAM_MASTER")
    rep["object_count"] = len(bpy.data.objects)
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    for c in rep["checks"]:
        print("CHK", "PASS" if c["pass"] else "FAIL", c["check"], c["value"] if c["value"] is not None else "")
    print("CHK ALL", "PASS" if rep["all_pass"] else "FAIL", "| measures", json.dumps(rep["measures"]))


if __name__ == "__main__":
    main()
