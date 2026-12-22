"""Phase 00.02: build the master-workstation blockout (real 3D proxies, one root per asset), CAM_MASTER from the
fitted camera, the reference as a non-rendering camera background, a 960x540 neutral Workbench preview, and a
projected-bounds report. Saves a versioned .blend (never overwrites) and re-verifies it after reopening.

blender -b --factory-startup --python phase00_blockout.py -- --fit <camera_fit.json> --out <MW_..._vNNN.blend>
        --preview <png> --report <json> [--layout reference_layout]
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
from Core import collection_manager, configure_blender, project_paths as pp  # noqa: E402

ASPECT = 16 / 9
SENSOR = 36.0
DESK_TOP = 0.75

# proxy colours (Workbench, neutral readable greys with light hue hints; not production materials)
COL = {
    "desk": (0.06, 0.06, 0.065), "mat": (0.03, 0.03, 0.035), "wall": (0.035, 0.035, 0.04), "slat": (0.015, 0.015, 0.018),
    "sign_white": (0.85, 0.85, 0.85), "sign_blue": (0.05, 0.35, 0.85), "panel": (0.02, 0.02, 0.025), "screen": (0.10, 0.16, 0.28),
    "tower": (0.025, 0.025, 0.03), "tower_screen": (0.05, 0.15, 0.6), "spark": (0.45, 0.38, 0.25), "codex": (0.75, 0.85, 0.8),
    "keyboard": (0.04, 0.04, 0.045), "keys": (0.8, 0.8, 0.8), "mouse": (0.12, 0.12, 0.13), "router": (0.88, 0.88, 0.9),
    "arm": (0.02, 0.02, 0.02), "webcam": (0.03, 0.03, 0.035),
}


def mat(name):
    m = bpy.data.materials.get("PXY_" + name)
    if m is None:
        m = bpy.data.materials.new("PXY_" + name)
        c = COL[name]
        m.diffuse_color = (*c, 1.0)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*c, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.6
    return m


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = next((c for c in bpy.data.collections if c.name.endswith("." + name) or c.name.endswith("_" + name)), None)
    if c is None:
        raise KeyError("collection " + name)
    return c


def root(name, ast, registry, collection, loc=(0, 0, 0), yaw_deg=0.0):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.05
    e.location = loc
    e.rotation_euler = (0, 0, math.radians(yaw_deg))
    e["mp_ast_id"] = ast
    e["mp_registry_id"] = registry
    e["mp_status"] = "PROXY_P00_02"
    coll(collection).objects.link(e)
    return e


def box(name, dims, local_center, parent, material, collection):
    w, d, h = dims
    vs = [(x * w / 2, y * d / 2, z * h / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    me.materials.append(mat(material))
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    ob.location = local_center
    coll(collection).objects.link(ob)
    return ob


def cyl(name, r, h, local_center, parent, material, collection, axis="Z", segs=24):
    vs, fs = [], []
    for z in (-h / 2, h / 2):
        for i in range(segs):
            a = 2 * math.pi * i / segs
            vs.append((r * math.cos(a), r * math.sin(a), z))
    fs.append(tuple(range(segs - 1, -1, -1)))
    fs.append(tuple(range(segs, 2 * segs)))
    for i in range(segs):
        j = (i + 1) % segs
        fs.append((i, j, segs + j, segs + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    if axis == "Y":
        me.transform(Matrix.Rotation(math.radians(90), 4, "X"))
    me.update()
    me.materials.append(mat(material))
    ob = bpy.data.objects.new(name, me)
    ob.parent = parent
    ob.location = local_center
    coll(collection).objects.link(ob)
    return ob


class Cam:
    def __init__(self, c):
        self.x, self.y, self.z = c["location_m"]
        self.lens, self.sy = c["lens_mm"], c["shift_y"]

    def on_plane_y(self, u, v, y0):
        depth = y0 - self.y
        k = depth * SENSOR / self.lens
        return (self.x + (u / 100 - 0.5) * k, y0, self.z + ((0.5 - v / 100) / ASPECT + self.sy) * k)

    def on_plane_z(self, u, v, z0):   # sy is Blender shift_y (+ moves the frame up)
        t = ((0.5 - v / 100) / ASPECT + self.sy) * SENSOR / self.lens
        depth = (z0 - self.z) / t
        return (self.x + (u / 100 - 0.5) * depth * SENSOR / self.lens, self.y + depth, z0)


def build(fit, layout):
    dev = fit["devices"]
    desk = fit["desk"]
    cam = Cam(fit["camera"])
    D, W = desk["depth_m"], desk["width_m"]
    back = D / 2
    wall_y = back + 0.01
    made = {}

    # --- environment: desk (AST-012), mat (AST-013), wall + slats (AST-015), sign (AST-014)
    r = root("AST_012_Desk", "AST-012", "ENV-001", "DESK")
    box("PXY_Desk_Top", (W, D, 0.04), (0, 0, DESK_TOP - 0.02), r, "desk", "DESK")
    box("PXY_Desk_Fascia", (W, 0.02, 0.10), (0, -back + 0.01, DESK_TOP - 0.09), r, "desk", "DESK")
    for sx in (-1, 1):
        box(f"PXY_Desk_Leg_{'L' if sx < 0 else 'R'}", (0.06, D - 0.1, DESK_TOP - 0.04), (sx * (W / 2 - 0.08), 0, (DESK_TOP - 0.04) / 2), r, "desk", "DESK")
    made["desk"] = r

    fl, fr = cam.on_plane_z(18.4, 93.3, DESK_TOP + 0.003), cam.on_plane_z(80.2, 93.3, DESK_TOP + 0.003)
    mat_depth = 0.40  # back edge hidden behind devices in the reference: assumption
    mat_w = fr[0] - fl[0]
    r = root("AST_013_Desk_Mat", "AST-013", "ENV-002", "DESK", loc=((fl[0] + fr[0]) / 2, fl[1] + mat_depth / 2, DESK_TOP))
    box("PXY_Mat", (mat_w, mat_depth, 0.003), (0, 0, 0.0015), r, "mat", "DESK")
    made["mat"] = r

    r = root("AST_015_Wall", "AST-015", "ENV-005", "BACKGROUND", loc=(0, wall_y, 0))
    box("PXY_Wall_Panel", (5.0, 0.02, 3.0), (0, 0.06, 1.5), r, "wall", "BACKGROUND")
    # slat fields: clear centre panel measured from the reference at wall depth (slats end near x 27% / 73%)
    slat_y = wall_y + 0.03
    lx = cam.on_plane_y(27.0, 50, slat_y)[0]
    rx = cam.on_plane_y(73.0, 50, slat_y)[0]
    pitch, sw, sd = 0.045, 0.025, 0.035
    n_side = 26
    for side, x_in in (("L", lx), ("R", rx)):
        for i in range(n_side):
            x = x_in - (i + 0.5) * pitch if side == "L" else x_in + (i + 0.5) * pitch
            box(f"PXY_Slat_{side}{i:02d}", (sw, sd, 2.8), (x, 0.03, 1.4), r, "slat", "BACKGROUND")
    box("PXY_Wall_Centre_Panel", (rx - lx, sd, 2.8), ((lx + rx) / 2, 0.03, 1.4), r, "wall", "BACKGROUND")  # flush with slat fronts
    made["wall"] = r

    sign_y = wall_y + 0.0125 - 0.02   # 20 mm deep lettering standing 10 mm off the centre panel
    tl = cam.on_plane_y(36.7, 7.6, sign_y)
    br = cam.on_plane_y(63.4, 25.7, sign_y)
    sw_, sh_ = br[0] - tl[0], tl[2] - br[2]
    r = root("AST_014_Wall_Sign", "AST-014", "PROPOSED ENV-007", "BACKGROUND", loc=((tl[0] + br[0]) / 2, sign_y, (tl[2] + br[2]) / 2))
    box("PXY_Sign_Wordmark_White", (sw_ * 0.47, 0.02, sh_ * 0.55), (-sw_ * 0.25, -0.01, sh_ * 0.05), r, "sign_white", "BACKGROUND")
    box("PXY_Sign_Wordmark_Blue", (sw_ * 0.48, 0.02, sh_ * 0.40), (sw_ * 0.26, -0.01, sh_ * 0.02), r, "sign_blue", "BACKGROUND")
    box("PXY_Sign_Tagline", (sw_ * 0.64, 0.01, sh_ * 0.12), (sw_ * 0.17, -0.01, -sh_ * 0.42), r, "sign_white", "BACKGROUND")
    made["sign"] = r
    fit.setdefault("derived", {})["sign_bounds_m"] = {"width": round(sw_, 4), "height": round(sh_, 4)}
    fit["derived"]["mat_m"] = {"width": round(mat_w, 4), "depth_assumed": mat_depth}
    fit["derived"]["slat_clear_centre_m"] = round(rx - lx, 4)

    # --- displays (AST-005 products, AST-007 government) sharing one panel proxy mesh
    p = dev["products"]
    r = root("AST_005_Display_Products", "AST-005", "DSP-001", "PRODUCTS_MONITOR", loc=p["center_m"])
    panel = box("PXY_Panel_Products", p["dims_m"], (0, 0, 0), r, "panel", "PRODUCTS_MONITOR")
    scr = box("PXY_Screen_Products", (0.700, 0.002, 0.394), (0, -p["dims_m"][1] / 2 - 0.001, 0), r, "screen", "PRODUCTS_MONITOR")
    made["products"] = r
    g = dev["government"]
    r = root("AST_007_Display_Government", "AST-007", "DSP-002", "GOVERNMENT_MONITOR", loc=g["center_m"], yaw_deg=g["yaw_deg"])
    gp = bpy.data.objects.new("PXY_Panel_Government", panel.data)      # same mesh datablock: one panel model
    gp.parent = r
    gp.rotation_euler = (0, math.radians(90), 0)                         # portrait: 90 deg about the screen normal
    coll("GOVERNMENT_MONITOR").objects.link(gp)
    gs = bpy.data.objects.new("PXY_Screen_Government", scr.data.copy())   # separate screen data/material slot
    gs.parent = r
    gs.location = (0, -p["dims_m"][1] / 2 - 0.001, 0)
    gs.rotation_euler = (0, math.radians(90), 0)
    coll("GOVERNMENT_MONITOR").objects.link(gs)
    made["government"] = r

    # --- dual arm (AST-011): clamp at desk back, pole, two arms to the panel backs (proxy)
    clamp = cam.on_plane_z(40.2, 75.5, DESK_TOP)
    cx = clamp[0]
    r = root("AST_011_Monitor_Arm", "AST-011", "DSP-003", "MONITOR_ARMS", loc=(cx, back - 0.06, DESK_TOP))
    box("PXY_Arm_Clamp", (0.10, 0.12, 0.05), (0, 0, 0.025), r, "arm", "MONITOR_ARMS")
    pole_h = 0.40
    box("PXY_Arm_Pole", (0.05, 0.05, pole_h), (0, 0, pole_h / 2), r, "arm", "MONITOR_ARMS")
    for tgt, nm in ((dev["products"], "Products"), (dev["government"], "Government")):
        t = Vector(tgt["center_m"]) + Vector((0, tgt["dims_m"][1] / 2 + 0.03, -0.05))
        s = Vector((cx, back - 0.06, DESK_TOP + pole_h))
        mid = (s + t) / 2
        L = (t - s).length
        ob = box(f"PXY_Arm_{nm}", (0.05, L, 0.04), (0, 0, 0), r, "arm", "MONITOR_ARMS")
        ob.parent = None
        ob.location = mid
        ob.rotation_euler = (t - s).to_track_quat("Y", "Z").to_euler()
        ob.parent = r
        ob.matrix_parent_inverse = r.matrix_world.inverted()
    made["arm"] = r

    # --- webcam (AST-008) clipped to the top centre of the products panel
    wl, wr = cam.on_plane_y(49.1, 30, p["center_m"][1]), cam.on_plane_y(51.7, 30, p["center_m"][1])
    wr_r = (wr[0] - wl[0]) / 2
    top = p["center_m"][2] + p["dims_m"][2] / 2
    r = root("AST_008_Webcam", "AST-008", "PROPOSED PER-006", "PERIPHERALS",
             loc=(p["center_m"][0], p["center_m"][1], top))
    cyl("PXY_Webcam_Body", wr_r, wr_r * 2.4, (0, -0.01, wr_r + 0.012), r, "webcam", "PERIPHERALS", axis="Y")
    box("PXY_Webcam_Clip", (0.05, 0.04, 0.012), (0, 0, 0.006), r, "webcam", "PERIPHERALS")
    made["webcam"] = r
    fit["derived"]["webcam_radius_m"] = round(wr_r, 4)

    # --- desk devices from the fit
    spec = [
        ("tower", "AST_002_PC_Tower", "AST-002", "CAB-001", "FRAME", "tower"),
        ("spark", "AST_004_DGX_Spark", "AST-004", "DEV-002", "DGX_SPARK.ENCLOSURE", "spark"),
        ("codex", "AST_003_Codex_Micro", "AST-003", "DEV-001", "CODEX_MICRO.ENCLOSURE", "codex"),
        ("keyboard", "AST_006_Keyboard", "AST-006", "PER-001", "KEYBOARD", "keyboard"),
        ("mouse", "AST_010_Mouse", "AST-010", "PER-002", "MOUSE", "mouse"),
        ("router", "AST_009_Router", "AST-009", "PROPOSED PER-007", "ACCESSORIES", "router"),
    ]
    for key, nm, ast, reg, col, m in spec:
        d = dev[key]
        c = d["center_m"]
        base = (c[0], c[1], c[2] - d["dims_m"][2] / 2)
        r = root(nm, ast, reg, col, loc=base, yaw_deg=d["yaw_deg"])
        box("PXY_" + nm[8:], d["dims_m"], (0, 0, d["dims_m"][2] / 2), r, m, col)
        made[key] = r
    # tower corner screen and CPU placeholder parented inside the tower (AST-001 inside AST-002)
    t = made["tower"]
    td = dev["tower"]["dims_m"]
    box("PXY_Tower_Corner_Screen", (0.004, 0.10, 0.40), (td[0] / 2 + 0.002, -td[1] / 2 + 0.06, td[2] / 2), t, "tower_screen", "DISPLAY")
    cpu = root("AST_001_Processor", "AST-001", "HW-001", "PROCESSOR", loc=(0, 0, 0))
    cpu.parent = t
    cpu.location = (-0.05, 0.05, td[2] * 0.62)
    box("PXY_CPU", (0.06, 0.012, 0.06), (0, 0, 0), cpu, "tower", "PROCESSOR")
    made["cpu"] = cpu
    return made


def camera(fit, ref_path):
    c = fit["camera"]
    cd = bpy.data.cameras.new("CAM_MASTER")
    cd.lens = c["lens_mm"]
    cd.sensor_width = SENSOR
    cd.sensor_fit = "HORIZONTAL"
    cd.shift_x = c["shift_x"]
    cd.shift_y = c["shift_y"]
    cd.clip_start, cd.clip_end = 0.05, 50
    cd.dof.use_dof = False
    if ref_path and Path(ref_path).is_file():                  # comparison only: never rendered
        img = bpy.data.images.load(str(ref_path), check_existing=True)
        bg = cd.background_images.new()
        bg.image = img
        bg.alpha = 0.5
        bg.display_depth = "FRONT"
        cd.show_background_images = True
    ob = bpy.data.objects.new("CAM_MASTER", cd)
    ob.location = c["location_m"]
    ob.rotation_euler = [math.radians(a) for a in c["rotation_deg"]]
    ob["mp_status"] = "FITTED_P00_02"
    coll("GLOBAL_CAMERAS").objects.link(ob)
    bpy.context.scene.camera = ob
    return ob


def projected(scene, cam, roots):
    out = {}
    for key, r in roots.items():
        pts = []
        for ob in [r, *r.children_recursive]:
            if ob.type == "MESH":
                pts += [ob.matrix_world @ Vector(v) for v in ob.bound_box]
        if not pts:
            continue
        uv = [world_to_camera_view(scene, cam, p) for p in pts]
        us = [100 * q.x for q in uv]
        vs = [100 * (1 - q.y) for q in uv]
        out[key] = {"x": [round(min(us), 2), round(max(us), 2)], "y": [round(min(vs), 2), round(max(vs), 2)],
                    "center": [round((min(us) + max(us)) / 2, 2), round((min(vs) + max(vs)) / 2, 2)]}
    return out


BRIEF_KEYS = {  # brief landmark -> our root key and kind
    "logo_center": ("sign", "center"), "government_monitor_bounds": ("government", "bounds"),
    "products_monitor_bounds": ("products", "bounds"), "webcam_center": ("webcam", "center"),
    "tower_bounds": ("tower", "bounds"), "router_center": ("router", "center"), "spark_center": ("spark", "center"),
    "codex_center": ("codex", "center"), "keyboard_center": ("keyboard", "center"), "mouse_center": ("mouse", "center"),
}


def compare(proj, landmarks, desk_front_v):
    rows = []
    for lm, (key, kind) in BRIEF_KEYS.items():
        tgt, got = landmarks[lm], proj.get(key)
        if got is None:
            rows.append({"landmark": lm, "status": "MISSING"}); continue
        if kind == "center":
            err = max(abs(tgt[0] - got["center"][0]), abs(tgt[1] - got["center"][1]))
            rows.append({"landmark": lm, "brief": tgt, "projected": got["center"], "max_err_pct": round(err, 2)})
        else:
            err = max(abs(tgt["x"][0] - got["x"][0]), abs(tgt["x"][1] - got["x"][1]), abs(tgt["y"][0] - got["y"][0]), abs(tgt["y"][1] - got["y"][1]))
            rows.append({"landmark": lm, "brief": tgt, "projected": {"x": got["x"], "y": got["y"]}, "max_err_pct": round(err, 2)})
    rows.append({"landmark": "front_desk_edge_y", "brief": landmarks["front_desk_edge_y"], "projected": round(desk_front_v, 2),
                 "max_err_pct": round(abs(landmarks["front_desk_edge_y"] - desk_front_v), 2)})
    for r in rows:
        if "max_err_pct" in r:
            r["status"] = "PASS" if r["max_err_pct"] <= 3.0 else "CONFLICT"
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--layout", default="reference_layout")
    a = ap.parse_args(pp.script_args())
    out = Path(a.out).resolve()
    a.preview = str(Path(a.preview).resolve())
    a.report = str(Path(a.report).resolve())
    if out.exists():
        sys.exit(f"REFUSED: {out} exists (versioned files are never overwritten)")
    fit = json.loads(Path(a.fit).read_text(encoding="utf-8"))
    sc_cfg = json.loads((pp.ROOT / "06_Master_Workstation/01_Layout/scene.json").read_text(encoding="utf-8"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_blender.apply(scene, gpu=False)
    collection_manager.ensure_hierarchy("master_collections", scene)
    roots = build(fit, a.layout)
    ref = pp.ROOT / sc_cfg["references"]["dir"] / sc_cfg["references"]["master"]
    cam = camera(fit, ref)

    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = False
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 960, 540, 100
    scene.render.film_transparent = False
    scene["mp_layout"] = a.layout
    scene["mp_phase"] = "PHASE_00_MASTER_WORKSTATION"
    Path(a.preview).parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(a.preview)
    bpy.ops.render.render(write_still=True)

    proj = projected(scene, cam, roots)
    desk_front = world_to_camera_view(scene, cam, Vector((0, -fit["desk"]["depth_m"] / 2, DESK_TOP)))
    rows = compare(proj, sc_cfg["camera"]["landmarks_pct_from_top_left"], 100 * (1 - desk_front.y))

    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
    n_obj = len(bpy.data.objects)
    ids = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    bpy.ops.wm.open_mainfile(filepath=str(out))                  # reopen and re-verify
    ids2 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    reopen = {"objects_before": n_obj, "objects_after": len(bpy.data.objects), "ast_roots": ids2,
              "camera": bpy.context.scene.camera.name if bpy.context.scene.camera else None,
              "consistent": n_obj == len(bpy.data.objects) and ids == ids2}
    shared = bpy.data.objects["PXY_Panel_Government"].data == bpy.data.objects["PXY_Panel_Products"].data

    rep = {"blend": str(out), "preview": str(a.preview), "layout": a.layout, "fit": str(a.fit),
           "camera": fit["camera"], "desk": fit["desk"], "derived": fit.get("derived"),
           "projected_bounds_pct": proj, "brief_landmarks": rows,
           "brief_pass": sum(r.get("status") == "PASS" for r in rows), "brief_total": len(rows),
           "panel_mesh_shared": shared, "reopen": reopen}
    Path(a.report).write_text(json.dumps(rep, indent=1), encoding="utf-8")
    for r in rows:
        print("LM", r.get("status"), r["landmark"], r.get("max_err_pct"))
    print("LM panel_shared", shared, "reopen", reopen["consistent"], reopen["objects_after"], "roots", len(ids2))


main()
