"""Phase 00.11: light, compare and correct (master workstation).

- Named light rig in 10_GLOBAL_LIGHTING: key (broad soft, above camera left), fill (right), blue rim through the PC
  glass, grazing lights on both acoustic slat fields, logo halo (behind the raised sign, washing the wall), screen
  spill (diffuse only, restrained). Dark world. AgX colour transform, exposure 0 (render_profiles.json).
- CAM_MASTER: depth of field off (every device sharp); framing untouched; stays active in reference_layout.
- Seven static inspection cameras (11_GLOBAL_CAMERAS/INSPECTION), transforms saved to 06_Master_Workstation/05_Global_Cameras.
- Renders with the real rig (no temporary validation lights): 1920x1080 EEVEE still, 960x540 still for the reference
  comparison, 960x540 inspection stills. Landmark comparison from the built geometry (screen content excluded) ->
  08_Validation/Scale/P00-11_camera_match_<tag>.json (input for make_overlay.py).

blender -b --factory-startup --python phase00_lighting.py -- --stage 11 --base <v020.blend> --out <vNNN.blend>
        --previews <dir> --report <json>          (MP_DRY=1: render one 960x540 master still and exit)
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_environment as env  # noqa: E402
import phase00_devices as dev  # noqa: E402

BRIEF_KEYS = {  # brief landmark -> key and kind (same rule as phase00_blockout.compare, 00.02; tolerance 3 %)
    "logo_center": ("sign", "center"), "government_monitor_bounds": ("government", "bounds"),
    "products_monitor_bounds": ("products", "bounds"), "webcam_center": ("webcam", "center"),
    "tower_bounds": ("tower", "bounds"), "router_center": ("router", "center"), "spark_center": ("spark", "center"),
    "codex_center": ("codex", "center"), "keyboard_center": ("keyboard", "center"), "mouse_center": ("mouse", "center"),
}


def compare(proj, lms, desk_front_v):
    rows = []
    for lm, (key, kind) in BRIEF_KEYS.items():
        tgt, got = lms[lm], proj[key]
        if kind == "center":
            err = max(abs(tgt[0] - got["center"][0]), abs(tgt[1] - got["center"][1]))
            rows.append({"landmark": lm, "brief": tgt, "projected": got["center"], "max_err_pct": round(err, 2)})
        else:
            err = max(abs(tgt["x"][0] - got["x"][0]), abs(tgt["x"][1] - got["x"][1]), abs(tgt["y"][0] - got["y"][0]), abs(tgt["y"][1] - got["y"][1]))
            rows.append({"landmark": lm, "brief": tgt, "projected": {"x": got["x"], "y": got["y"]}, "max_err_pct": round(err, 2)})
    rows.append({"landmark": "front_desk_edge_y", "brief": lms["front_desk_edge_y"], "projected": round(desk_front_v, 2),
                 "max_err_pct": round(abs(lms["front_desk_edge_y"] - desk_front_v), 2)})
    for r in rows:
        r["status"] = "PASS" if r["max_err_pct"] <= 3.0 else "CONFLICT"
    return rows

ROOT = pp.ROOT
CAMS = ROOT / "06_Master_Workstation/05_Global_Cameras"
SCALE = ROOT / "06_Master_Workstation/08_Validation/Scale"
RIG = {   # energies (W) and colours; tuned against 00_master.webp (low-key)
    "key": 90.0, "key_spread_deg": 50.0, "fill": 16.0, "rim": 45.0, "slat": 45.0, "halo": 7.0, "spill": 2.5, "world": 0.002,
    "screen_rough": 0.3, "screen_spec": 0.15, "look": "None",
}


def bbox(objs):
    pts = env.world_bbox(objs)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi, (lo + hi) / 2


def vis_meshes(root, exclude=()):
    ex = set()
    for e in exclude:
        ex |= {o.name for o in bpy.data.objects[e].children_recursive}
    return [o for o in bpy.data.objects[root].children_recursive
            if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render and o.name not in ex]   # sign letters are curves


def sub_collection(parent, name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.data.collections[parent].children.link(c)
    return c


def area(name, coll, loc, tgt, energy, sx, sy=None, color=(1, 1, 1), role="", specular=1.0, transmission=1.0, spread=180.0):
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        coll.objects.link(ob)
    L = ob.data
    L.energy, L.color, L.shape = energy, color, "RECTANGLE"
    L.size, L.size_y = sx, sy or sx
    L.specular_factor = specular
    for attr, val in (("transmission_factor", transmission), ("spread", math.radians(spread))):
        try:
            setattr(L, attr, val)
        except AttributeError:
            pass
    ob.location = Vector(loc)
    ob.rotation_euler = dev.look_at(loc, tgt)
    ob["mp_role"] = role
    return ob


def icam(name, coll, loc, tgt, lens, role):
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        coll.objects.link(ob)
    ob.location = Vector(loc)
    ob.rotation_euler = dev.look_at(loc, tgt)
    ob.data.lens, ob.data.sensor_width, ob.data.sensor_fit = lens, 36, "HORIZONTAL"
    ob.data.clip_start, ob.data.clip_end = 0.005, 20
    ob["mp_status"] = "INSPECTION_STATIC_P00_11 (not animated)"
    ob["mp_role"] = role
    CAMS.mkdir(parents=True, exist_ok=True)
    (CAMS / f"{name}.json").write_text(json.dumps({
        "status": "STATIC_INSPECTION_P00_11 (not approved, not animated)", "role": role,
        "location_m": [round(v, 4) for v in ob.location], "rotation_deg": [round(math.degrees(v), 3) for v in ob.rotation_euler],
        "target_m": [round(v, 4) for v in tgt], "lens_mm": lens, "sensor_mm": 36, "sensor_fit": "HORIZONTAL",
        "clip": [0.005, 20], "aspect": "16:9"}, indent=1), encoding="utf-8")
    return ob


def render(scene, cam, path, w, h, samples):
    scene.camera = cam
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    for attr, val in (("taa_render_samples", samples), ("use_raytracing", True), ("use_shadows", True)):
        try:
            setattr(scene.eevee, attr, val)
        except AttributeError:
            pass
    scene.render.filepath = str(path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    return round(time.time() - t0, 1)


def build_rig(scene):
    O = bpy.data.objects
    kf = sub_collection("10_GLOBAL_LIGHTING", "LIGHTS_KEY_FILL")
    ac = sub_collection("10_GLOBAL_LIGHTING", "LIGHTS_ACCENT")
    sp = sub_collection("10_GLOBAL_LIGHTING", "LIGHTS_SCREEN_SPILL")
    dg = bpy.context.evaluated_depsgraph_get()
    area("LGT_Key_Soft", kf, (-1.0, -1.35, 2.15), (0.0, 0.05, 0.75), RIG["key"], 1.8, 1.2, (1.0, 0.97, 0.94),
         "broad soft key above camera left", spread=RIG["key_spread_deg"])
    area("LGT_Fill_Right", kf, (1.45, -1.0, 1.35), (0.3, 0.2, 0.9), RIG["fill"], 1.2, 0.9, (0.92, 0.95, 1.0), "gentle fill, right")
    tlo, thi, tc = bbox(vis_meshes("AST_002_PC_Tower"))
    area("LGT_Rim_Blue_PC", ac, (thi.x + 0.12, thi.y + 0.02, thi.z + 0.25), (tc.x, tc.y, tc.z), RIG["rim"], 0.35, 0.5, (0.2, 0.45, 1.0),
         "controlled blue rim on the PC edges and glass (no transmission: not seen through the glass)", specular=0.6, transmission=0.0)
    slats = [o for o in O["AST_015_Wall"].children_recursive if o.type == "MESH" and o.name.startswith("slat_")]
    for side in ("l", "r"):
        lo, hi, c = bbox([o for o in slats if o.name.startswith(f"slat_{side}_")])
        area(f"LGT_Slat_Graze_{side.upper()}", ac, (c.x, lo.y - 0.12, hi.z + 0.08), (c.x, hi.y, lo.z + 0.6 * (hi.z - lo.z) * 0.0 + lo.z),
             RIG["slat"], hi.x - lo.x, 0.06, (1.0, 0.96, 0.9), f"grazing light on the {'left' if side == 'l' else 'right'} acoustic slats")
    slo, shi, sc = bbox(vis_meshes("AST_014_Wall_Sign"))
    hit, loc, *_ = scene.ray_cast(dg, Vector((sc.x, shi.y + 0.002, sc.z)), Vector((0, 1, 0)), distance=0.5)
    yw = loc.y if hit else shi.y + 0.03
    hy = (shi.y + yw) / 2
    area("LGT_Logo_Halo", ac, (sc.x, hy, sc.z), (sc.x, hy + 1.0, sc.z), RIG["halo"], 0.7 * (shi.x - slo.x), 0.5 * (shi.z - slo.z),
         (0.85, 0.92, 1.0), "restrained halo behind the raised logo (washes the wall)", specular=0.0)
    spill = {}
    for scr, mat in (("AST_005_Screen", "MP_Screen_Products"), ("AST_007_Screen", "MP_Screen_Government")):
        ob = O[scr]
        lo, hi, c = bbox([ob])
        n = (ob.matrix_world.to_3x3() @ ob.data.polygons[0].normal).normalized()
        if n.dot(O["CAM_MASTER"].matrix_world.translation - c) < 0:
            n = -n
        im = bpy.data.materials[mat].node_tree.nodes["MP_Screen_Content"].image
        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3].mean(axis=0)
        col = tuple(float(v) for v in px / max(px.max(), 1e-6))
        p = c + n * 0.03
        area(f"LGT_Screen_Spill_{'Products' if 'Products' in mat else 'Government'}", sp, tuple(p), tuple(p + n), RIG["spill"],
             hi.x - lo.x, hi.z - lo.z, col, "screen spill (diffuse only) for the preview engine", specular=0.0)
        spill[scr] = [round(v, 3) for v in col]
        b = env.principled(bpy.data.materials[mat])
        b.inputs["Roughness"].default_value = RIG["screen_rough"]
        b.inputs["Specular IOR Level"].default_value = RIG["screen_spec"]
    w = scene.world
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (RIG["world"], RIG["world"], RIG["world"] * 1.15, 1), 1.0
    vs = scene.view_settings
    vs.view_transform, vs.exposure = "AgX", 0.0
    try:
        vs.look = RIG["look"]
    except TypeError:
        vs.look = "None"
    cam = O["CAM_MASTER"]
    cam.data.dof.use_dof = False
    return {"spill_colours": spill, "wall_y_behind_sign": round(yw, 4)}


def landmarks(scene):
    cam = bpy.data.objects["CAM_MASTER"]
    keys = {"sign": ("AST_014_Wall_Sign", ()), "government": ("AST_007_Display_Government", ()),
            "products": ("AST_005_Display_Products", ("AST_008_Webcam",)), "webcam": ("AST_008_Webcam", ()),
            "tower": ("AST_002_PC_Tower", ()), "router": ("AST_009_Router", ()), "spark": ("AST_004_DGX_Spark", ()),
            "codex": ("AST_003_Codex_Micro", ()), "keyboard": ("AST_006_Keyboard", ()), "mouse": ("AST_010_Mouse", ())}
    proj = {}
    for k, (root, ex) in keys.items():
        uv = [world_to_camera_view(scene, cam, p) for p in env.world_bbox(vis_meshes(root, ex))]
        us, vs = [100 * q.x for q in uv], [100 * (1 - q.y) for q in uv]
        proj[k] = {"x": [round(min(us), 2), round(max(us), 2)], "y": [round(min(vs), 2), round(max(vs), 2)],
                   "center": [round((min(us) + max(us)) / 2, 2), round((min(vs) + max(vs)) / 2, 2)]}
    dlo, dhi, _ = bbox([bpy.data.objects["desk_top"]])
    front = world_to_camera_view(scene, cam, Vector((0.0, dlo.y, dhi.z)))
    sc_cfg = json.loads((ROOT / "06_Master_Workstation/01_Layout/scene.json").read_text(encoding="utf-8"))
    return compare(proj, sc_cfg["camera"]["landmarks_pct_from_top_left"], 100 * (1 - front.y)), proj


def stage_11(a, scene, check, rep):
    O = bpy.data.objects
    tag = Path(a.out).stem.split("_")[-1]
    prev = Path(a.previews).resolve()
    prev.mkdir(parents=True, exist_ok=True)
    cam = O["CAM_MASTER"]
    cam_m0 = cam.matrix_world.copy()
    info = build_rig(scene)
    if os.environ.get("MP_DRY"):
        t = render(scene, cam, prev / f"DRY_master_{tag}.png", 960, 540, 24)
        print("DRY rendered", t, prev / f"DRY_master_{tag}.png")
        sys.exit(0)

    # inspection cameras
    ic = sub_collection("11_GLOBAL_CAMERAS", "INSPECTION")
    _, thi, tc = bbox(vis_meshes("AST_002_PC_Tower"))
    _, _, kc = bbox(vis_meshes("AST_006_Keyboard") + vis_meshes("AST_003_Codex_Micro"))
    _, _, spc = bbox(vis_meshes("AST_004_DGX_Spark"))
    _, _, wc = bbox(vis_meshes("AST_008_Webcam"))
    _, _, rc = bbox(vis_meshes("AST_009_Router"))
    yw = info["wall_y_behind_sign"]
    cams = {
        "CAM_INSPECT_PC_Internals": ((tc.x - 0.55, tc.y - 0.38, tc.z + 0.05), (tc.x + 0.02, tc.y + 0.05, tc.z), 28, "PC internals through the glass", ["AST_002_PC_Tower"]),
        "CAM_INSPECT_Keyboard_Keypad": ((kc.x, kc.y - 0.36, kc.z + 0.42), (kc.x, kc.y + 0.02, kc.z), 35, "keyboard and Codex keypad", ["AST_006_Keyboard", "AST_003_Codex_Micro"]),
        "CAM_INSPECT_DGX_Spark": ((spc.x - 0.1, spc.y - 0.36, spc.z + 0.12), tuple(spc), 50, "DGX Spark front", ["AST_004_DGX_Spark"]),
        "CAM_INSPECT_Webcam": ((wc.x + 0.07, wc.y - 0.30, wc.z + 0.03), tuple(wc), 50, "webcam", ["AST_008_Webcam"]),
        "CAM_INSPECT_Router": ((rc.x + 0.16, rc.y - 0.45, rc.z + 0.08), tuple(rc), 50, "router", ["AST_009_Router"]),
        "CAM_INSPECT_Rear_Cables": ((0.05, yw - 0.035, 1.12), (0.05, 0.33, 0.64), 14, "rear cable routing and tray", ["AST_016_Cables", "AST_017_Cable_Tray", "AST_012_Desk"]),
        "CAM_INSPECT_Overhead": ((0.0, 0.0, 2.35), (0.0, 0.0005, 0.75), 24, "overhead layout", ["AST_012_Desk", "AST_006_Keyboard", "AST_013_Desk_Mat"]),
    }
    made, visres = {}, {}
    for n, (loc, tgt, lens, role, roots) in cams.items():
        c = icam(n, ic, loc, tgt, lens, role)
        made[n] = c
        bpy.context.view_layer.update()
        names = {o.name for r in roots for o in O[r].children_recursive}
        v = dev.visible_from_camera(scene, c, names, [Vector(tgt)])[0]
        uv = world_to_camera_view(scene, c, Vector(tgt))
        visres[n] = {"target_hit": v, "in_frame": 0 < uv.x < 1 and 0 < uv.y < 1 and uv.z > 0}
    check("seven static inspection cameras: target visible and in frame, transforms saved, not animated",
          len(made) == 7 and all(r["target_hit"] is True and r["in_frame"] for r in visres.values())
          and all(c.animation_data is None for c in made.values()) and all((CAMS / f"{n}.json").exists() for n in made), visres)

    # lights
    L = [o for o in O if o.type == "LIGHT"]
    need = ["LGT_Key_Soft", "LGT_Fill_Right", "LGT_Rim_Blue_PC", "LGT_Slat_Graze_L", "LGT_Slat_Graze_R", "LGT_Logo_Halo",
            "LGT_Screen_Spill_Products", "LGT_Screen_Spill_Government"]
    check("light rig named and grouped (key/fill, accents, screen spill), not animated",
          all(O.get(n) for n in need) and all(o.users_collection[0].name.startswith("LIGHTS_") for o in L) and all(o.animation_data is None for o in L),
          {o.name: [o.users_collection[0].name, round(o.data.energy, 2)] for o in L})

    # renders with the real rig
    sec = render(scene, cam, prev / f"P00-11_master_still_1920x1080_{tag}.png", 1920, 1080, 64)
    sec960 = render(scene, cam, prev / f"P00-11_master_960x540_{tag}.png", 960, 540, 32)
    times = {"master_1920x1080_64spp_s": sec, "master_960x540_32spp_s": sec960}
    for n, c in made.items():
        times[n] = render(scene, c, prev / f"P00-11_{n.replace('CAM_INSPECT_', 'inspect_').lower()}_{tag}.png", 960, 540, 16)
    scene.camera = cam
    rep["measures"] = {"render_seconds": times, "colour": f"{scene.view_settings.view_transform}/{scene.view_settings.look}/exposure {scene.view_settings.exposure}",
                       "eevee_samples": {"still": 64, "comparison": 32, "inspection": 16}, **info, "rig": RIG}

    # clipping: whole frame and screen regions of the 1920 still
    im = bpy.data.images.load(str(prev / f"P00-11_master_still_1920x1080_{tag}.png"))
    W, H = im.size
    px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1, :, :3]
    bpy.data.images.remove(im)
    clip = {"frame_pct": round(100 * float((px.max(axis=2) >= 0.995).mean()), 3)}
    for scr in ("AST_005_Screen", "AST_007_Screen", "AST_002_Corner_Screen"):
        uv = [world_to_camera_view(scene, cam, p) for p in env.world_bbox([O[scr]])]
        x0, x1 = int(W * max(0, min(q.x for q in uv))), int(W * min(1, max(q.x for q in uv)))
        y0, y1 = int(H * (1 - min(1, max(q.y for q in uv)))), int(H * (1 - max(0, min(q.y for q in uv))))
        reg = px[y0:y1, x0:x1]
        clip[scr] = round(100 * float((reg.max(axis=2) >= 0.995).mean()), 3) if reg.size else None
    check("screens light the scene without clipping (< 0.5 % clipped pixels per screen)",
          all(v is not None and v < 0.5 for k, v in clip.items() if k != "frame_pct"), clip)

    # geometry comparison (screen content excluded): built silhouettes vs brief landmarks
    rows, proj = landmarks(scene)
    SCALE.mkdir(parents=True, exist_ok=True)
    (SCALE / f"P00-11_camera_match_{tag}.json").write_text(json.dumps({
        "blend": a.out, "preview": str(prev / f"P00-11_master_960x540_{tag}.png"), "layout": scene.get("mp_layout"),
        "basis": "bounding boxes of the built, render-visible meshes (screen content not compared)",
        "brief_landmarks": rows, "projected_bounds_pct": proj}, indent=1), encoding="utf-8")
    check("built silhouettes match the brief landmarks (<= 3 % of the frame)", all(r.get("status") == "PASS" for r in rows),
          {r["landmark"]: r.get("max_err_pct") for r in rows})
    check("CAM_MASTER framing unchanged, depth of field off, active, reference_layout",
          all(abs(x - y) < 1e-6 for x, y in zip([v for r in cam.matrix_world for v in r], [v for r in cam_m0 for v in r]))
          and not cam.data.dof.use_dof and scene.camera == cam and scene.get("mp_layout") == "reference_layout", scene.get("mp_layout"))
    rep["anchor_names"] = ["CAM_MASTER"] + need + list(made)

    def views(shot, vcam, hide):        # stills are rendered above with the real rig (no temporary lights)
        return None
    return views


dev.STAGES["11"] = ("P00-11", stage_11)

if __name__ == "__main__":
    dev.main()
