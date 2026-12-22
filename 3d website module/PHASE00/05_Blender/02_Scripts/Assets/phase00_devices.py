"""Phase 00.06-00.08: desk devices in the master (one script, one function per stage).

00.06  Codex Micro (AST-003 / DEV-001) and DGX Spark (AST-004 / DEV-002): Sculta sources replace the proxies; every
       Codex control has a stable ID (key caps parented stems, press axis = local -Z); removable Spark cover;
       conceptual internals; reserved volumes; anchors CODEX_OVERVIEW, CODEX_AI, CODEX_STAFF, CODEX_USB,
       STAFF_ENTRY, SPARK_IO, INSIGHTS_HUB, AI_ENTRY.
Anchor convention (as the 00.05 handoff frames): EMPTY forward = local -Z, up = local +Y (a camera parented with
identity transform looks along forward). Port anchors point outward from the device; internal and overview
anchors look down (-Z world).

blender -b --factory-startup --python phase00_devices.py -- --stage 06 --base <in.blend> --out <out.blend>
        --versions DEV-001=v005,DEV-002=v002 --previews <dir> --report <json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_environment as env  # noqa: E402
import phase00_displays as dsp  # noqa: E402
import phase00_tower as tw  # noqa: E402

ROOT = pp.ROOT
MM = 0.001
DP = json.loads((ROOT / "06_Master_Workstation/01_Layout/devices_params.json").read_text(encoding="utf-8"))
SRC = {
    "DEV-001": "03_Asset_Library/04_Computing_Devices/DEV-001_Codex_Micro",
    "DEV-002": "03_Asset_Library/04_Computing_Devices/DEV-002_NVIDIA_DGX_Spark",
}
DOWN = (0.0, 0.0, 0.0)                    # forward -Z = world down, up +Y = toward the wall
OUT_Y = (90.0, 0.0, 0.0)                  # forward = +Y (toward the wall), up = +Z
OUT_NY = (-90.0, 0.0, 180.0)              # forward = -Y (toward the user), up = +Z


def install(root_name, asset, version, prefix):
    """Replace the proxies under a root with the grouped Sculta parts; return {part_name: object}."""
    root = bpy.data.objects[root_name]
    n = dsp.remove_proxies([root_name])
    src = f"{SRC[asset]}/02_Sculta/Exports/{asset}_{version}.glb"
    groups, parts = {}, {}
    for ob, M, grp in tw.import_grouped(ROOT / src):
        g = groups.get(grp) or tw.child_empty(f"{prefix}_{grp}", root)
        groups[grp] = g
        tw.place(ob, g, M, src)
        base = ob.name.split(".")[0]
        ob.name = f"{prefix}_{base}"
        parts[base] = ob
    env.merge_duplicate_materials()
    root["mp_source"] = src
    return root, groups, parts, n


def anchor(name, parent, loc_mm, rot_deg, props):
    e = dsp.empty(name, parent, tuple(v * MM for v in loc_mm), 0.015, "ARROWS", bpy.data.collections.get("CONNECTION_ANCHORS"))
    e.rotation_euler = tuple(math.radians(v) for v in rot_deg)
    e["mp_convention"] = "forward = local -Z, up = local +Y (camera convention)"
    for k, v in props.items():
        e[k] = v
    return e


def reserve(name, parent, centre_mm, size_mm, props):
    e = dsp.empty(name, parent, tuple(v * MM for v in centre_mm), 1.0, "CUBE", bpy.data.collections.get("CONNECTION_ANCHORS"))
    e.scale = tuple(v * MM / 2 for v in size_mm)
    e.hide_render = True
    for k, v in props.items():
        e[k] = v
    return e


def meshes(root):
    return [o for o in root.children_recursive if o.type == "MESH"]


def local_size(root, objs):
    inv = root.matrix_world.inverted()
    lp = [inv @ p for p in env.world_bbox(objs)]
    return [max(p[i] for p in lp) - min(p[i] for p in lp) for i in range(3)], min(p.z for p in env.world_bbox(objs))


def visible_from_camera(scene, cam, targets, pts):
    """Ray-cast from the camera to each point; True where the first hit belongs to targets."""
    dg = bpy.context.evaluated_depsgraph_get()
    o = cam.matrix_world.translation
    res = []
    for p in pts:
        d = (p - o)
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, o, d.normalized(), distance=d.length + 0.1)
        res.append(True if (hit and ob is not None and ob.name in targets) else (ob.name if ob is not None else "no hit"))
    return res


# ================================================================ 00.06
def stage_06(a, scene, check, rep):
    V = dict(kv.split("=") for kv in a.versions.split(","))
    lay = DP["codex"]

    # ---------------- Codex
    codex, cg, cp, n1 = install("AST_003_Codex_Micro", "DEV-001", V["DEV-001"], "AST_003")
    codex["mp_status"] = "BUILT_P00_06"
    keys = {k["id"]: k for k in lay["keys"]}

    def nearest(ob):
        t = ob.matrix_basis.translation / MM
        return min(keys.values(), key=lambda k: (k["x"] - t.x) ** 2 + (k["y"] - t.y) ** 2)

    caps, sw, st = {}, {}, {}
    for base, ob in list(cp.items()):
        if base.startswith(("codex_cap_", "codex_switch", "codex_stem")):
            k = nearest(ob)
            kind = "Keycap" if base.startswith("codex_cap_") else "Switch" if base.startswith("codex_switch") else "Stem"
            ob.name = f"AST_003_{kind}_{k['id']}"
            {"Keycap": caps, "Switch": sw, "Stem": st}[kind][k["id"]] = ob
    for kid, cap in caps.items():
        k = keys[kid]
        cap["mp_key_id"] = kid
        cap["mp_press_axis"] = "local -Z (travel 2.0 mm; stem is a child)"
        cap["mp_kind"] = k["kind"]
        if "capability_id" in k:
            cap["mp_capability_id"] = k["capability_id"]
            cap["mp_capability"] = k["capability"] or "configurable"
            cap["mp_capability_status"] = k["status"]
        stem = st[kid]
        mw = stem.matrix_world.copy()
        stem.parent = cap
        stem.matrix_world = mw
    for nm, ctrl in (("codex_knob", lay["knob"]), ("codex_joystick_cap", lay["joystick"])):
        ob = cp[nm]
        ob["mp_control_id"] = ctrl["id"]
    # pivots for the knob (rotation about its own Z) and joystick (tilt about its base): move origins
    for nm, z in (("codex_knob", 21.0), ("codex_joystick_cap", 25.0)):
        ob = cp[nm]
        c = lay["knob"] if nm == "codex_knob" else lay["joystick"]
        piv = Matrix.Translation(Vector((c["x"], c["y"], z)) * MM)
        local = ob.matrix_basis.inverted() @ piv
        ob.data.transform(Matrix.Translation(-local.translation))
        ob.matrix_basis = ob.matrix_basis @ Matrix.Translation(local.translation)
    cp["codex_knob"]["mp_rotate_axis"] = "local Z through the knob centre"
    cp["codex_joystick_cap"]["mp_tilt_pivot"] = "origin at the joystick base top (z 25 mm)"
    for nm in ("codex_controller", "codex_usb_c"):
        cp[nm]["mp_visibility"] = "internal (seen through the translucent base and in detail shots)"
    rep["codex_keys"] = {kid: {"capability": c.get("mp_capability_id")} for kid, c in sorted(caps.items())}

    # ---------------- Spark
    spark, sg, sp, n2 = install("AST_004_DGX_Spark", "DEV-002", V["DEV-002"], "AST_004")
    spark["mp_status"] = "BUILT_P00_06"
    cover = sg["cover"]
    cover["mp_removable"] = "hide AST_004_cover (or lift +Z) to expose the conceptual internals and reserves"
    for o in sg["internals_conceptual"].children:
        o["mp_conceptual"] = "conceptual proxy, not product data"
    sg["internals_conceptual"]["mp_conceptual"] = True
    rs = DP["spark"]["reserve_mm"]
    r1 = reserve("RESERVE_P07-C02_Technology_Perspectives", spark, rs["TECH_PERSPECTIVES"]["centre"], rs["TECH_PERSPECTIVES"]["size"],
                 {"mp_component": "P07-C02 Technology Perspectives (LCG04)", "mp_note": "reserved interior volume"})
    r2 = reserve("RESERVE_P11_AI_Services", spark, rs["P11_AI_SERVICES"]["centre"], rs["P11_AI_SERVICES"]["size"],
                 {"mp_component": "P11-C01..03 AI Services (LCG04)", "mp_note": "reserved interior volume; single destination"})

    # ---------------- anchors
    ak = {k["capability_id"]: k for k in lay["keys"] if k.get("capability_id")}
    top = 24.0 + 8.7
    A = {
        "CODEX_OVERVIEW": anchor("CODEX_OVERVIEW", codex, (0, 0, 160), DOWN, {"mp_role": "overview of the Codex from above"}),
        "CODEX_AI": anchor("CODEX_AI", codex, (ak["CAP_AI_SERVICES"]["x"], ak["CAP_AI_SERVICES"]["y"], top + 2), DOWN,
                           {"mp_role": "AI Services key (K_R3C1)", "mp_key_id": "K_R3C1", "mp_leads_to": "P11 via AI_ENTRY"}),
        "CODEX_STAFF": anchor("CODEX_STAFF", codex, (ak["CAP_IT_STAFFING"]["x"], ak["CAP_IT_STAFFING"]["y"], top + 2), DOWN,
                              {"mp_role": "IT Staffing key (K_R3C2)", "mp_key_id": "K_R3C2", "mp_leads_to": "P10 via STAFF_ENTRY"}),
        "CODEX_USB": anchor("CODEX_USB", codex, (lay["usb"]["x"], lay["usb"]["y"] + 1, lay["usb"]["z"]), OUT_Y,
                            {"mp_role": "Codex USB-C port, outward normal (+Y)"}),
        "STAFF_ENTRY": anchor("STAFF_ENTRY", codex, (keys["K_R3C2"]["x"], keys["K_R3C2"]["y"], 15.0), DOWN,
                              {"mp_role": "inside the Codex at controller-board level; P10 entries converge here"}),
        "SPARK_IO": anchor("SPARK_IO", spark, (0, 76.5, 20), OUT_Y, {"mp_role": "Spark rear I/O, outward normal (+Y)"}),
        "INSIGHTS_HUB": anchor("INSIGHTS_HUB", spark, rs["TECH_PERSPECTIVES"]["centre"], DOWN,
                               {"mp_role": "inside the Spark; Technology Perspectives (P07-C02) reserve"}),
        "AI_ENTRY": anchor("AI_ENTRY", spark, rs["P11_AI_SERVICES"]["centre"], DOWN,
                           {"mp_role": "inside the Spark; P11 AI Services entries converge here"}),
    }
    rep["anchors"] = {k: [round(v, 4) for v in e.matrix_world.translation] for k, e in A.items()}
    bpy.context.view_layer.update()

    # ---------------- checks
    rep["proxies_removed"] = n1 + n2
    cm, sm = meshes(codex), meshes(spark)
    cs, cz = local_size(codex, cm)
    ss, sz = local_size(spark, sm)
    check("Codex size 121.9 x 121.9 x 33.3 mm (+-1 mm)", all(abs(s - t) < 0.001 for s, t in zip(cs, (0.1219, 0.1219, 0.0333))), [round(v * 1000, 2) for v in cs])
    check("Spark size 150 x 150 x 50.5 mm (+-0.5 mm)", all(abs(s - t) < 0.0005 for s, t in zip(ss, (0.150, 0.150, 0.0505))), [round(v * 1000, 2) for v in ss])
    check("Codex on the desk mat (feet at its root)", abs(cz - codex.matrix_world.translation.z) < 0.0002, round(cz, 4))
    check("Spark on the desk top (z 0.750)", abs(sz - 0.75) < 0.0002, round(sz, 4))
    check("Codex: 12 keys with switches and stems, 6 capability keys, 2 assigned",
          len(caps) == 12 and len(sw) == 12 and len(st) == 12 and sum(1 for c in caps.values() if "mp_capability_id" in c) == 6
          and sum(1 for c in caps.values() if c.get("mp_capability_status", "").startswith("assigned")) == 2, [len(caps), len(sw), len(st)])
    check("Codex keycaps instanced per kind (3 meshes)", len({c.data.name for c in caps.values()}) == 3, len({c.data.name for c in caps.values()}))
    press_hits = []
    fixed = [o for o in cm if not o.name.startswith(("AST_003_Keycap", "AST_003_Stem"))]
    for kid, cap in caps.items():
        cap.location.z -= 0.002
        bpy.context.view_layer.update()
        if dsp.intersects([cap], fixed):           # the stem slides into its housing by design
            press_hits.append(kid)
        cap.location.z += 0.002
    bpy.context.view_layer.update()
    check("Codex: every key presses 2 mm without collision (stem follows)", not press_hits, press_hits)
    caps_l = list(caps.values())
    hits = [(x.name, y.name) for i, x in enumerate(caps_l) for y in caps_l[i + 1:] if dsp.intersects([x], [y])]
    check("Codex keycaps do not touch each other", not hits, hits[:3])
    kb = bpy.data.objects["AST_006_Keyboard"]
    pairs = {"Codex vs keyboard": (cm, [o for o in kb.children_recursive if o.type == "MESH"]),
             "Spark vs Products monitor": (sm, meshes(bpy.data.objects["AST_005_Display_Products"])),
             "Spark vs monitor arm": (sm, meshes(bpy.data.objects["AST_011_Monitor_Arm"])),
             "Spark vs tower": (sm, [o for o in meshes(bpy.data.objects["AST_002_PC_Tower"])]),
             "Codex vs Government monitor": (cm, meshes(bpy.data.objects["AST_007_Display_Government"]))}
    for nm, (X, Y) in pairs.items():
        if X and Y:
            check(f"no intersection: {nm}", not dsp.intersects(X, Y))
    cover_m = meshes(cover)
    inner = [o for o in sm if o not in cover_m]
    check("Spark cover is separate and clears the body", bool(cover_m) and not dsp.intersects(cover_m, [o for o in inner if "chassis" not in o.name]),
          [o.name for o in cover_m])
    cam = scene.camera
    vis_c = visible_from_camera(scene, cam, {o.name for o in cm}, [codex.matrix_world @ Vector((x, y, 0.030)) for x, y in ((0, 0), (-0.03, -0.03), (0.03, -0.03))])
    vis_s = visible_from_camera(scene, cam, {o.name for o in sm}, [spark.matrix_world @ Vector((x, y, 0.045)) for x, y in ((0, 0), (-0.05, -0.05), (0.05, -0.05))])
    check("CAM_MASTER: Codex top unobstructed (3 rays)", all(v is True for v in vis_c), vis_c)
    check("CAM_MASTER: Spark top unobstructed (3 rays)", all(v is True for v in vis_s), vis_s)
    rep["measures"]["codex_cam_master_pct"] = [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(cm))]
    rep["measures"]["spark_cam_master_pct"] = [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(sm))]
    for nm in ("INSIGHTS_HUB", "AI_ENTRY"):
        p = spark.matrix_world.inverted() @ A[nm].matrix_world.translation
        check(f"{nm} inside the Spark shell", abs(p.x) < 0.071 and abs(p.y) < 0.071 and 0.004 < p.z < 0.0485, [round(v * 1000, 1) for v in p])
    p = codex.matrix_world.inverted() @ A["STAFF_ENTRY"].matrix_world.translation
    check("STAFF_ENTRY inside the Codex base", abs(p.x) < 0.058 and abs(p.y) < 0.058 and 0.004 < p.z < 0.0175, [round(v * 1000, 1) for v in p])
    for nm, kid in (("CODEX_AI", "K_R3C1"), ("CODEX_STAFF", "K_R3C2")):
        d = A[nm].matrix_world.translation - caps[kid].matrix_world.translation
        check(f"{nm} sits on its key {kid} (xy offset < 0.5 mm)", math.hypot(d.x, d.y) < 0.0005 and 0 < d.z < 0.015, [round(v * 1000, 2) for v in d])
    fw = {k: (e.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized() for k, e in A.items()}
    check("port anchors point outward (+Y), interior/overview anchors look down",
          fw["CODEX_USB"].y > 0.999 and fw["SPARK_IO"].y > 0.999 and all(fw[k].z < -0.999 for k in A if k not in ("CODEX_USB", "SPARK_IO")),
          {k: [round(c, 3) for c in v] for k, v in fw.items()})
    rep["measures"]["codex_size_mm"] = [round(v * 1000, 2) for v in cs]
    rep["measures"]["spark_size_mm"] = [round(v * 1000, 2) for v in ss]
    rep["anchor_names"] = list(A)

    # ---------------- previews
    def views(shot, vcam, hide):
        shot("front_master_workbench", workbench=True)
        cw = codex.matrix_world
        vcam("CAM_VALIDATE_CODEX_TOP", tuple(cw @ Vector((0, -0.005, 0.42))), tuple(cw @ Vector((0, 0, 0.02))), 50)
        shot("codex_top_eevee")
        vcam("CAM_VALIDATE_CODEX_DESK", tuple(cw @ Vector((-0.16, -0.30, 0.10))), tuple(cw @ Vector((0, 0, 0.015))), 50)
        shot("codex_desk_height_eevee")
        swm = spark.matrix_world
        vcam("CAM_VALIDATE_SPARK_FRONT", tuple(swm @ Vector((-0.20, -0.42, 0.10))), tuple(swm @ Vector((0, 0, 0.025))), 50)
        shot("spark_desk_height_eevee")
        vcam("CAM_VALIDATE_SPARK_REAR", tuple(swm @ Vector((0.18, 0.30, 0.22))), tuple(swm @ Vector((0, 0.06, 0.02))), 50,
             hide=meshes(bpy.data.objects["AST_011_Monitor_Arm"]) + meshes(bpy.data.objects["AST_005_Display_Products"]))
        shot("spark_rear_io_eevee")
        vcam("CAM_VALIDATE_SPARK_OPEN", tuple(swm @ Vector((-0.12, -0.25, 0.30))), tuple(swm @ Vector((0, 0, 0.02))), 50, hide=cover_m)
        shot("spark_cover_removed_eevee")
    return views


# ================================================================ shared: exposure mechanism and helpers
# One consistent mechanism for every device: the root lists group EMPTYs from the outside in (mp_expose_layers);
# set_exposure(root, n) hides the first n layers (render and viewport), n = 0 restores everything.
EXPOSE = {"AST_003_Codex_Micro": ["AST_003_keycaps", "AST_003_controls", "AST_003_plate", "AST_003_switches"],
          "AST_004_DGX_Spark": ["AST_004_cover"],
          "AST_006_Keyboard": ["AST_006_keycaps", "AST_006_knob", "AST_006_switches", "AST_006_stabilizers", "AST_006_plate"]}


def set_exposure(root, n):
    layers = list(root.get("mp_expose_layers", []))
    for i, nm in enumerate(layers):
        g = bpy.data.objects.get(nm)
        for o in ([g] + list(g.children_recursive)) if g else []:
            o.hide_render = o.hide_viewport = i < n
    root["mp_expose_level"] = n


def look_at(loc, tgt):
    return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def origin_to(ob, local_pt):
    """Move an object's origin to a point given in its own local space, keeping the world shape."""
    ob.data.transform(Matrix.Translation(-Vector(local_pt)))
    ob.matrix_basis = ob.matrix_basis @ Matrix.Translation(Vector(local_pt))


def bbox_local(ob):
    bb = [Vector(c) for c in ob.bound_box]
    return Vector([min(p[i] for p in bb) for i in range(3)]), Vector([max(p[i] for p in bb) for i in range(3)])


def finish_mouse(mp_):
    """Mouse pivots after import (shared by 00.07 and any rebuild): wheels about their centres, buttons hinge at the rear edge."""
    for nm in ("mouse_wheel", "mouse_thumb_wheel"):
        lo_, hi_ = bbox_local(mp_[nm])
        origin_to(mp_[nm], (lo_ + hi_) / 2)
    mp_["mouse_wheel"]["mp_rotate_axis"] = "local X"
    mp_["mouse_thumb_wheel"]["mp_rotate_axis"] = "local Y"
    for nm in ("mouse_button_left", "mouse_button_right"):
        lo_, hi_ = bbox_local(mp_[nm])
        origin_to(mp_[nm], (((lo_.x + hi_.x) / 2), lo_.y, lo_.z))
        mp_[nm]["mp_click_axis"] = "local X at the rear hinge edge (rotate a few degrees about -X)"


SRC.update({"PER-001": "03_Asset_Library/06_Peripherals/PER-001_Keychron_Q6_Max",
            "PER-002": "03_Asset_Library/06_Peripherals/PER-002_Mouse"})


# ================================================================ 00.07
def stage_07(a, scene, check, rep):
    V = dict(kv.split("=") for kv in a.versions.split(","))
    IP = json.loads((ROOT / "06_Master_Workstation/01_Layout/input_params.json").read_text(encoding="utf-8"))
    kl = IP["keyboard"]
    keys = {k["id"]: k for k in kl["keys"]}
    for rn, layers in EXPOSE.items():
        r = bpy.data.objects.get(rn)
        if r:
            r["mp_expose_layers"] = layers
            r["mp_expose_note"] = "set_exposure(root, n) in phase00_devices.py hides the first n layers; 0 restores"

    # ---------------- keyboard
    kb, kg, kparts, n1 = install("AST_006_Keyboard", "PER-001", V["PER-001"], "AST_006")
    kb["mp_status"] = "BUILT_P00_07"
    kb["mp_expose_layers"] = EXPOSE["AST_006_Keyboard"]
    caps, sw, st = {}, {}, {}

    def nearest(ob):
        t = ob.matrix_basis.translation / MM
        return min(keys.values(), key=lambda k: sum((k["local_mm"][i] - t[i]) ** 2 for i in range(3)))

    for base, ob in list(kparts.items()):
        if base.startswith(("kb_cap_", "kb_switch", "kb_stem")):
            k = nearest(ob)
            kind = "Keycap" if base.startswith("kb_cap_") else "Switch" if base.startswith("kb_switch") else "Stem"
            d = (ob.matrix_basis.translation / MM - Vector(k["local_mm"])).length
            ob.name = f"AST_006_{kind}_{k['id'][2:]}"
            {"Keycap": caps, "Switch": sw, "Stem": st}[kind].setdefault(k["id"], []).append((ob, d))
    worst = max(d for dct in (caps, sw, st) for lst in dct.values() for _o, d in lst)
    dup = [kid for dct in (caps, sw, st) for kid, lst in dct.items() if len(lst) != 1]
    caps = {k: v[0][0] for k, v in caps.items()}
    sw = {k: v[0][0] for k, v in sw.items()}
    st = {k: v[0][0] for k, v in st.items()}
    m_dark = env.material("MP_Legend_Dark", (0.06, 0.07, 0.08), 0.5)
    m_light = env.material("MP_Legend_Light", (0.92, 0.93, 0.94), 0.5)
    kcoll = kb.users_collection[0]
    slots = {s["key_id"]: s["slot"] for s in kl["client_map"]["slots"]}
    legends = {}
    for kid, cap in caps.items():
        k = keys[kid]
        cap["mp_key_id"] = kid
        cap["mp_press_axis"] = f"local -Z (travel {kl['z_mm']['travel']} mm; stem is a child)"
        cap["mp_size_u"] = f"{k['w_u']:g}x{k['h_u']}"
        if kid in slots:
            cap["mp_client_slot"] = slots[kid]
            cap["mp_client_status"] = "PROVISIONAL (client list not approved)"
        stem = st[kid]
        mw = stem.matrix_world.copy()
        stem.parent = cap
        stem.matrix_world = mw
        txt = k["legend"]
        if not txt:
            continue
        cu = bpy.data.curves.new(f"AST_006_Legend_{kid[2:]}", "FONT")
        cu.body = txt
        lines = txt.split("\n")
        longest = max(len(s) for s in lines)
        size = 4.0 if (len(lines) == 1 and longest <= 2) else 2.7 if len(lines) == 2 else min(2.5, (k["w_u"] * 19.05 - 5) / (0.62 * longest))
        cu.size = size * MM
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.materials.append(m_dark if k["colour"] == "white" else m_light)
        lo = bpy.data.objects.new(cu.name, cu)
        kcoll.objects.link(lo)
        lo.parent = cap
        lo.matrix_parent_inverse = Matrix.Identity(4)
        lo.location = (0, 0, (0.2 + k["cap_h_mm"]) * MM + 0.00005)
        lo["mp_key_id"] = kid
        lo["mp_artwork"] = "ordinary legend (replaceable per key)"
        legends[kid] = lo
    knob = kparts["kb_knob"]
    lo_, hi_ = bbox_local(knob)
    origin_to(knob, (lo_ + hi_) / 2)
    knob["mp_control_id"] = "KNOB"
    knob["mp_rotate_axis"] = "local Z of the deck (tilted 2 deg), through the knob centre"
    cmap = ROOT / "06_Master_Workstation/01_Layout/keyboard_client_map.json"
    cmap.write_text(json.dumps(kl["client_map"], indent=1), encoding="utf-8")
    rep["client_map"] = str(cmap.relative_to(ROOT))

    # ---------------- mouse
    ms, mg, mp_, n2 = install("AST_010_Mouse", "PER-002", V["PER-002"], "AST_010")
    ms["mp_status"] = "BUILT_P00_07"
    finish_mouse(mp_)

    # ---------------- anchors
    kw = kb.matrix_world

    def kp(x, y, z):
        return kw @ Vector((x * MM, y * MM, z * MM))

    def anc(name, parent, loc_w, tgt_w, props):
        e = anchor(name, parent, (0, 0, 0), DOWN, props)
        e.matrix_world = Matrix.LocRotScale(loc_w, look_at(loc_w, tgt_w).to_quaternion(), None)
        return e

    g, num5, mcu = keys["K_G"]["local_mm"], keys["K_NUM5"]["local_mm"], (-40.0, 40.0, 13.0)
    A = {"KEYBOARD_WIDE": anc("KEYBOARD_WIDE", kb, kp(0, -420, 260), kp(0, 0, 25), {"mp_role": "whole keyboard, front-high"}),
         "KEY_FIELD": anc("KEY_FIELD", kb, kp(g[0], g[1] - 30, 150), kp(g[0], g[1], 30), {"mp_role": "alphanumeric key field"}),
         "PCB_MACRO": anc("PCB_MACRO", kb, kp(mcu[0] - 12, mcu[1] - 28, 15.0), kp(*mcu), {"mp_role": "PCB macro at the controller; use set_exposure(AST_006, 5)"}),
         "NUMPAD_STATS": anc("NUMPAD_STATS", kb, kp(num5[0], num5[1] - 25, 140), kp(num5[0], num5[1], 30), {"mp_role": "number pad, statistics"})}
    rep["anchor_names"] = list(A)
    rep["anchors"] = {k: [round(v, 4) for v in e.matrix_world.translation] for k, e in A.items()}
    bpy.context.view_layer.update()

    # ---------------- checks
    rep["proxies_removed"] = n1 + n2
    km, mm = meshes(kb), meshes(ms)
    ks, kz = local_size(kb, km)
    check("keyboard footprint 446 x 137 mm (+-1 mm), height 35 +-1.5 mm", abs(ks[0] - 0.446) < 0.001 and abs(ks[1] - 0.137) < 0.001 and abs(ks[2] - 0.035) < 0.0015,
          [round(v * 1000, 2) for v in ks])
    check("keyboard on the desk mat (z = root)", abs(kz - kb.matrix_world.translation.z) < 0.0002, round(kz, 4))
    check("108 keys: one cap, switch and stem per ID, matched within 0.05 mm", len(caps) == len(sw) == len(st) == 108 == kl["key_count"] and not dup and worst < 0.05,
          {"caps": len(caps), "dup": dup[:3], "worst_mm": round(worst, 4)})
    check("every key with a printed legend has its own legend object", len(legends) == sum(1 for k in keys.values() if k["legend"]), len(legends))
    ncls = len({k["size_class"] + k["colour"] for k in keys.values()})
    cls = {}
    for kid, c in caps.items():
        cls.setdefault(keys[kid]["size_class"] + keys[kid]["colour"], set()).add(c.data.name)
    check("keycap meshes reused (one mesh per row/size/colour class; identical classes may share) with independent transforms",
          all(len(v) == 1 for v in cls.values()) and len({c.data.name for c in caps.values()}) <= ncls,
          [len({c.data.name for c in caps.values()}), ncls])
    cm_ = kl["client_map"]["slots"]
    check("client map: 43 distinct 1 u keys, provisional", len(cm_) == 43 and len({s["key_id"] for s in cm_}) == 43
          and all(keys[s["key_id"]]["w_u"] == 1 and keys[s["key_id"]]["h_u"] == 1 for s in cm_) and all(s["client"] is None for s in cm_), len(cm_))
    # artwork swap on one key leaves neighbours untouched
    nb = ["K_F", "K_H", "K_T", "K_B", "K_Y", "K_V"]

    def snap(kids):
        return {kk: (legends[kk].data.body, legends[kk].data.materials[0].name, tuple(round(v, 7) for row in legends[kk].matrix_world for v in row),
                     caps[kk].data.name, tuple(m.name for m in caps[kk].data.materials)) for kk in kids}
    before = snap(nb)
    lg = legends["K_G"]
    old = (lg.data.body, lg.data.materials[0])
    test_m = bpy.data.materials.new("TMP_TEST_ARTWORK")
    lg.data.body, lg.data.materials[0] = "CLIENT", test_m
    bpy.context.view_layer.update()
    after = snap(nb)
    lg.data.body, lg.data.materials[0] = old
    bpy.data.materials.remove(test_m)
    check("replacing K_G artwork leaves its neighbours unchanged", before == after and lg.data.body == "G", nb)
    # presses (cap against fixed parts) and cap-to-cap clearance
    fixed = [o for o in km if not o.name.startswith(("AST_006_Keycap", "AST_006_Stem"))]
    tf = dsp.bvh(fixed)
    hits = []
    for kid, cap in caps.items():
        cap.location.z -= kl["z_mm"]["travel"] * MM
        bpy.context.view_layer.update()
        tcap = dsp.bvh([cap])
        if tcap.overlap(tf):
            hits.append(kid)
        cap.location.z += kl["z_mm"]["travel"] * MM
    bpy.context.view_layer.update()
    check(f"every key presses {kl['z_mm']['travel']} mm without collision; all restored to rest", not hits, hits[:5])
    trees = {kid: dsp.bvh([c]) for kid, c in caps.items()}
    cl = list(caps.items())
    touch = [(x, y) for i, (x, cx) in enumerate(cl) for y, cy in cl[i + 1:]
             if (cx.matrix_world.translation - cy.matrix_world.translation).length < 0.06 and trees[x].overlap(trees[y])]
    check("keycaps do not touch each other", not touch, touch[:4])
    msz, mz = local_size(ms, mm)
    check("mouse size from the fit 64.6 x 95 x 38 mm (+-3 mm)", all(abs(s - t) < 0.003 for s, t in zip(msz, (0.0646, 0.095, 0.038))), [round(v * 1000, 1) for v in msz])
    check("mouse on the desk mat", abs(mz - ms.matrix_world.translation.z) < 0.0002, round(mz, 4))
    kmin, kmax = dsp.wb(km)
    mmin, mmax = dsp.wb(mm)
    check("mouse right of the keyboard with a clear gap", mmin[0] - kmax[0] > 0.02, round((mmin[0] - kmax[0]) * 1000, 1))
    for nm, (X, Y) in {"keyboard vs Codex": (km, meshes(bpy.data.objects["AST_003_Codex_Micro"])), "mouse vs keyboard": (mm, km),
                       "keyboard vs Products monitor": (km, meshes(bpy.data.objects["AST_005_Display_Products"]))}.items():
        check(f"no intersection: {nm}", not dsp.intersects(X, Y))
    for root in ("AST_006_Keyboard", "AST_004_DGX_Spark", "AST_003_Codex_Micro"):
        r = bpy.data.objects[root]
        set_exposure(r, len(r["mp_expose_layers"]))
        vis = [o for o in meshes(r) if not o.hide_render]
        set_exposure(r, 0)
        restored = all(not o.hide_render for o in meshes(r))
        check(f"exposure mechanism on {root}: full exposure leaves inner parts, level 0 restores", bool(vis) and restored, [o.name for o in vis][:4])
    cam = scene.camera
    vk = visible_from_camera(scene, cam, {o.name for o in km} | {o.name for o in legends.values()},
                             [kp(*keys[k]["local_mm"][:2], 33) for k in ("K_ESC", "K_G", "K_NUM5", "K_SPACE")])
    vm = visible_from_camera(scene, cam, {o.name for o in mm}, [ms.matrix_world @ Vector((0, -0.01, 0.034))])
    check("CAM_MASTER: keyboard and mouse unobstructed", all(v is True for v in vk + vm), vk + vm)
    rep["measures"]["keyboard_cam_master_pct"] = [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(km))]
    rep["measures"]["mouse_cam_master_pct"] = [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(mm))]
    rep["measures"]["keyboard_size_mm"] = [round(v * 1000, 2) for v in ks]
    rep["measures"]["mouse_size_mm"] = [round(v * 1000, 2) for v in msz]

    # ---------------- previews
    def views(shot, vcam, hide):
        shot("front_master_workbench", workbench=True)
        c = (kw @ Vector((0.05, 0.0, 0))).lerp(ms.matrix_world.translation, 0.0)
        vcam("CAM_VALIDATE_INPUT_TOP", tuple(c + Vector((0, -0.01, 1.05))), tuple(c), 35)
        shot("input_overhead_eevee")
        wheel = mp_["mouse_wheel"].matrix_world.translation
        k3 = caps["K_NUMDOT"]
        tgt = (wheel + kp(*keys["K_NUMDOT"]["local_mm"][:2], 22)) / 2
        vcam("CAM_VALIDATE_KEY_WHEEL", tuple(tgt + Vector((-0.02, -0.20, 0.10))), tuple(tgt), 50, hide=[k3] + list(k3.children_recursive))
        shot("key_switch_wheel_macro_eevee")
        set_exposure(kb, 5)
        vcam("CAM_VALIDATE_PCB", tuple(kp(-40, -150, 160)), tuple(kp(-40, 20, 12)), 40)
        shot("keyboard_pcb_exposed_eevee")
        set_exposure(kb, 0)
    return views


SRC.update({"AST-008": "03_Asset_Library/06_Peripherals/_Proposed/AST-008_Webcam",
            "AST-009": "03_Asset_Library/06_Peripherals/_Proposed/AST-009_Router"})


# ================================================================ 00.08
def stage_08(a, scene, check, rep):
    V = dict(kv.split("=") for kv in a.versions.split(","))
    PP = json.loads((ROOT / "06_Master_Workstation/01_Layout/periph_params.json").read_text(encoding="utf-8"))
    cam = scene.camera
    prox = {}
    for rn in ("AST_008_Webcam", "AST_009_Router"):
        objs = [o for o in bpy.data.objects[rn].children_recursive if o.name.startswith("PXY_")]
        prox[rn] = [round(v, 2) for v in env.proj_box(scene, cam, env.world_bbox(objs))]

    # ---------------- webcam on the Products monitor
    wc, wg, wp, n1 = install("AST_008_Webcam", "AST-008", V["AST-008"], "AST_008")
    wc["mp_status"] = "BUILT_P00_08"
    sock = bpy.data.objects.get("AST_005_SOCKET_Top")
    panel = bpy.data.objects["AST_005_Panel"]
    par = sock if sock and (sock.matrix_world.translation - wc.matrix_world.translation).length < 0.002 else panel
    mw = wc.matrix_world.copy()
    wc.parent = par
    wc.matrix_parent_inverse = par.matrix_world.inverted()
    wc.matrix_world = mw
    rep["webcam_parent"] = par.name
    leg = wp["clip_leg"]
    origin_to(leg, Vector((0, 1.5, 1.5)) * MM - leg.matrix_basis.translation)
    leg["mp_hinge_axis"] = "local X through the clip hinge (pivot = origin)"
    W = PP["webcam"]
    fy, cz = W["front_face_y_mm"], W["camera_mm"]["cz"]
    A = {"PEOPLE_ENTRY": anchor("PEOPLE_ENTRY", wc, (0, fy - 250, cz), OUT_Y, {"mp_role": "on the optical axis, 250 mm in front of the lens"}),
         "LENS_FRONT": anchor("LENS_FRONT", wc, (0, fy, cz), OUT_Y, {"mp_role": "front of the lens glass on the optical axis"}),
         "LENS_AXIS": anchor("LENS_AXIS", wc, tuple(W["sensor_mm"]), OUT_Y, {"mp_role": "on the optical axis behind the aperture (sensor plane)"})}
    for e in A.values():
        e["mp_forward_note"] = "forward = +Y = into the lens along the optical axis (PEOPLE_ENTRY -> LENS_FRONT -> LENS_AXIS); reverse for exit"

    # ---------------- router
    rt, rg, rp_, n2 = install("AST_009_Router", "AST-009", V["AST-009"], "AST_009")
    rt["mp_status"] = "BUILT_P00_08"
    R = PP["router"]
    t = math.radians(R["tilt_deg"])
    cu = bpy.data.curves.new("AST_009_Model_Name", "FONT")
    cu.body = "MODEL NAME"
    cu.size = 0.008
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(env.material("MP_Router_Marking", (0.6, 0.61, 0.63), 0.3, 0.6))
    nm = bpy.data.objects.new(cu.name, cu)
    rt.users_collection[0].objects.link(nm)
    nm.parent = rt
    nm.matrix_parent_inverse = Matrix.Identity(4)
    hz = 40.0
    nm.location = (0, (-22.6 + hz * math.sin(t) - 0.4) * MM, (5.0 + hz * math.cos(t)) * MM)
    nm.rotation_euler = (math.radians(90) - t, 0, 0)
    nm.hide_render = True
    nm["mp_model_name"] = "UNVERIFIED"
    nm["mp_note"] = "editable model-name field; set the body and un-hide when the owner confirms the model"
    pz = R["port_mm"][1]
    py = -22.6 + 24.0 * math.cos(t) + pz * math.sin(t) + 5.0
    A["ROUTER_IN"] = anchor("ROUTER_IN", rt, (R["port_mm"][0], py, 5.0 + 24 * math.sin(t) + pz * math.cos(t)), OUT_Y,
                            {"mp_role": "rear cable exit (outward normal +Y); cables arrive here"})
    A["GLOBAL_EXIT"] = anchor("GLOBAL_EXIT", rt, (0, -22.6 + 12 * math.cos(t) + 215 * math.sin(t), R["top_z_mm"] + 5), (180.0, 0.0, 0.0),
                              {"mp_role": "top of the router, forward +Z (up/out); satellite and global network reserved for LCG09"})
    rep["anchor_names"] = list(A)
    rep["anchors"] = {k: [round(v, 4) for v in e.matrix_world.translation] for k, e in A.items()}
    bpy.context.view_layer.update()

    # ---------------- checks
    rep["proxies_removed"] = n1 + n2
    wm, rm = meshes(wc), meshes(rt)
    pm = [o for o in meshes(bpy.data.objects["AST_005_Display_Products"]) if o not in set(meshes(wc))]

    def penetrates(objs, others, lift=0.0001):
        """Intended resting contact is allowed: test with the webcam lifted 0.1 mm."""
        wc.location.z += lift
        bpy.context.view_layer.update()
        r = dsp.intersects(objs, others)
        wc.location.z -= lift
        bpy.context.view_layer.update()
        return r
    check("webcam parented to the Products display housing", wc.parent == par and par.name.startswith("AST_005"), par.name)
    check("no penetration: webcam/clip vs Products monitor (resting contact allowed, 0.1 mm lift)", not penetrates(wm, pm))
    for o in wm:
        o.hide_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sup = []
    for x in (-0.02, 0.0, 0.02):
        o = wc.matrix_world @ Vector((x, -0.009, 0.005))
        hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, o, Vector((0, 0, -1)))
        sup.append(round((loc.z - wc.matrix_world.translation.z) * 1000, 3) if hit else None)
    for o in wm:
        o.hide_viewport = False
    bpy.context.view_layer.update()
    check("clip plate seated on the monitor edge (3 rays, edge within 0.3 mm of the plate underside)", all(s is not None and abs(s) < 0.3 for s in sup), sup)
    lo_, hi_ = dsp.wb(wm)
    check("webcam centred on the Products monitor (x offset < 1 mm)", abs((lo_[0] + hi_[0]) / 2 - panel.matrix_world.translation.x) < 0.001,
          round(((lo_[0] + hi_[0]) / 2 - panel.matrix_world.translation.x) * 1000, 2))
    before = [o.matrix_world.translation.copy() for o in wm]
    pr = bpy.data.objects["AST_005_Display_Products"]
    pr.location.x += 0.05
    pr.location.z += 0.02
    bpy.context.view_layer.update()
    moved = [(o.matrix_world.translation - b) for o, b in zip(wm, before)]
    pr.location.x -= 0.05
    pr.location.z -= 0.02
    bpy.context.view_layer.update()
    back = max((o.matrix_world.translation - b).length for o, b in zip(wm, before))
    check("moving the Products assembly carries the webcam and clip; restored", all((m - Vector((0.05, 0, 0.02))).length < 1e-6 for m in moved) and back < 1e-7,
          round(back * 1000, 6))
    leg.rotation_euler.x += math.radians(-8)
    bpy.context.view_layer.update()
    hinge_ok = not penetrates([leg], pm)
    leg.rotation_euler.x -= math.radians(-8)
    bpy.context.view_layer.update()
    check("clip leg swings 8 deg toward the monitor about its hinge without collision", hinge_ok)
    fw = {k: (e.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized() for k, e in A.items()}
    lens_axis = (A["LENS_AXIS"].matrix_world.translation - A["PEOPLE_ENTRY"].matrix_world.translation).normalized()
    off = max(((A[k].matrix_world.translation - A["PEOPLE_ENTRY"].matrix_world.translation).cross(lens_axis)).length for k in ("LENS_FRONT", "LENS_AXIS"))
    check("webcam anchors on one optical axis, forward along it", off < 1e-6 and all(fw[k].dot(lens_axis) > 0.9999 for k in ("PEOPLE_ENTRY", "LENS_FRONT", "LENS_AXIS")),
          round(off * 1000, 6))
    rs, rz = local_size(rt, rm)
    check("router width and height from the fit 131.3 x 221.5 mm (+-1 mm)", abs(rs[0] - 0.1313) < 0.001 and abs(rs[2] - 0.2215) < 0.001, [round(v * 1000, 1) for v in rs])
    check("router on the desk (z 0.750)", abs(rz - 0.75) < 0.0003, round(rz, 4))
    gov = meshes(bpy.data.objects["AST_007_Display_Government"])
    rb = env.proj_box(scene, cam, env.world_bbox(rm))
    gb = env.proj_box(scene, cam, env.world_bbox(gov))
    gap = gb[0] - rb[1]
    check("CAM_MASTER: clear gap between the router and the Government display", gap > 0.5, round(gap, 2))
    for nm_, (X, Y) in {"router vs Government monitor": (rm, gov), "router vs desk and wall": (rm, meshes(bpy.data.objects["AST_012_Desk"]) + meshes(bpy.data.objects["AST_015_Wall"]))}.items():
        check(f"no intersection: {nm_}", not dsp.intersects(X, Y))
    wb_ = env.proj_box(scene, cam, env.world_bbox([o for o in wm if o != leg]))   # leg is hidden behind the monitor
    rep["measures"]["webcam_cam_master_pct"] = [round(v, 2) for v in wb_]
    rep["measures"]["router_cam_master_pct"] = [round(v, 2) for v in rb]
    rep["measures"]["proxy_cam_master_pct"] = prox
    for rn, b in (("AST_008_Webcam", wb_), ("AST_009_Router", rb)):
        err = max(abs(b[i] - prox[rn][i]) for i in range(4))
        check(f"CAM_MASTER silhouette of {rn} within 1.5 % of the fitted proxy", err <= 1.5, round(err, 2))
    vis = visible_from_camera(scene, cam, {o.name for o in wm}, [wc.matrix_world @ Vector((0, fy * MM + 0.001, cz * MM))]) + \
        visible_from_camera(scene, cam, {o.name for o in rm}, [rt.matrix_world @ Vector((0, -0.01, 0.12))])
    check("CAM_MASTER: lens and router face unobstructed", all(v is True for v in vis), vis)
    check("model-name field editable, hidden until the model is confirmed", nm.type == "FONT" and nm.hide_render and nm["mp_model_name"] == "UNVERIFIED")

    # ---------------- previews
    def views(shot, vcam, hide):
        shot("front_master_workbench", workbench=True)
        w = wc.matrix_world
        vcam("CAM_VALIDATE_WEBCAM_SIDE", tuple(w @ Vector((0.40, 0.0, 0.0))), tuple(w @ Vector((0, 0.0, 0.0))), 50)
        shot("webcam_side_eevee")
        vcam("CAM_VALIDATE_WEBCAM_FRONT", tuple(w @ Vector((-0.06, -0.32, 0.06))), tuple(w @ Vector((0, -0.04, 0.03))), 50)
        shot("webcam_front_eevee")
        vcam("CAM_VALIDATE_LENS_MACRO", tuple(w @ Vector((0.02, -0.15, 0.05))), tuple(w @ Vector((0, fy * MM, cz * MM))), 85)
        shot("webcam_lens_macro_eevee")
        r = rt.matrix_world
        vcam("CAM_VALIDATE_ROUTER_FRONT", tuple(r @ Vector((0.12, -0.55, 0.20))), tuple(r @ Vector((0, 0, 0.11))), 50)
        shot("router_front_eevee")
        vcam("CAM_VALIDATE_ROUTER_SIDE", tuple(r @ Vector((0.55, 0.05, 0.14))), tuple(r @ Vector((0, 0, 0.11))), 50,
             hide=meshes(bpy.data.objects["AST_013_Desk_Mat"]))
        shot("router_side_eevee")
        vcam("CAM_VALIDATE_ROUTER_MACRO", tuple(r @ Vector((0.04, -0.20, 0.14))), tuple(r @ Vector((0, -0.01, 0.125))), 85)
        shot("router_face_macro_eevee")
    return views


STAGES = {"06": ("P00-06", stage_06), "07": ("P00-07", stage_07), "08": ("P00-08", stage_08)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--versions", default="")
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
    code, fn = STAGES[a.stage]
    rep = {"stage": a.stage, "base": a.base, "out": str(out), "versions": a.versions, "checks": [], "measures": {}}

    def check(name, ok, value=None):
        rep["checks"].append({"check": name, "pass": bool(ok), "value": value})

    views = fn(a, scene, check, rep)
    env.sync_viewport_colors()
    tw.glass_setup()
    bpy.context.view_layer.update()

    # ---------------- previews (temporary validation lights and cameras, removed before saving)
    prev.mkdir(parents=True, exist_ok=True)
    rep["previews"] = []
    cam = scene.camera
    sh = scene.display.shading
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    tmp, hidden = [], []
    world = scene.world
    bg = world.node_tree.nodes.get("Background") if world and world.use_nodes else None
    old_bg = (tuple(bg.inputs[0].default_value), bg.inputs[1].default_value) if bg else None

    def light(name, kind, loc, energy, size=0.5, target=None):
        L = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
        L.data.energy = energy
        if kind == "AREA":
            L.data.size = size
        L.location = loc
        if target is not None:
            L.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        env.coll("VALIDATION_HELPERS").objects.link(L)
        tmp.append(L)

    def shot(name, workbench=False):
        if workbench:
            scene.render.engine = "BLENDER_WORKBENCH"
            sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", True, True
        else:
            if not [o for o in tmp if o.name.startswith("TMP_VALIDATION")]:
                light("TMP_VALIDATION_KEY", "AREA", (-0.6, -1.6, 2.4), 450, 1.5, (0.0, 0.0, 0.8))
                light("TMP_VALIDATION_FILL", "AREA", (0.9, -1.2, 1.4), 150, 1.0, (0.0, 0.0, 0.8))
                light("TMP_VALIDATION_TOP", "AREA", (0.0, -0.2, 1.9), 120, 1.2, (0.0, -0.1, 0.75))
                if bg:
                    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.05, 0.05, 0.055, 1), 0.4
            scene.render.engine = "BLENDER_EEVEE"
            for attr, val in (("taa_render_samples", 24), ("use_raytracing", True)):
                try:
                    setattr(scene.eevee, attr, val)
                except AttributeError:
                    pass
        f = prev / f"{code}_{name}_{TAG}.png"
        scene.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        rep["previews"].append(str(f))

    def vcam(name, loc, tgt, lens, hide=()):
        for o in hidden:
            o.hide_render = False
        hidden.clear()
        for o in hide:
            if not o.hide_render:
                o.hide_render = True
                hidden.append(o)
        for o in [o for o in tmp if o.name.startswith("TMP_CAMFILL")]:
            tmp.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
        c = env.tmp_light_and_cam(name, loc, tgt, lens)
        c["mp_status"] = "VALIDATION_ONLY"
        dist = (Vector(tgt) - Vector(loc)).length
        light(f"TMP_CAMFILL_{name}", "AREA", tuple(Vector(loc) + Vector((0.0, 0.0, 0.05))), 10.0 * dist * dist, 0.25 * dist + 0.05, tgt)
        c.data.clip_start = 0.005
        tmp.append(c)
        scene.camera = c
        return c

    views(shot, vcam, hidden)
    for o in hidden:
        o.hide_render = False
    scene.camera = cam
    for o in tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    if bg and old_bg:
        bg.inputs[0].default_value, bg.inputs[1].default_value = old_bg
    scene.render.engine = "BLENDER_WORKBENCH"

    # ---------------- save, reopen, verify
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
    n1 = len(bpy.data.objects)
    roots1 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    anchors1 = sorted(rep.get("anchor_names", []))
    bpy.ops.wm.open_mainfile(filepath=str(out))
    roots2 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    check("reopen: object count and roots unchanged", n1 == len(bpy.data.objects) and roots1 == roots2, [n1, len(bpy.data.objects), len(roots2)])
    check("reopen: no missing external files", not missing, missing)
    check("reopen: no temporary validation objects saved", not [o.name for o in bpy.data.objects if o.name.startswith(("TMP_", "CAM_VALIDATE"))])
    check("reopen: CAM_MASTER active and nothing left hidden from render",
          bpy.context.scene.camera.name == "CAM_MASTER" and not [o.name for o in bpy.data.objects if o.type == "MESH" and o.hide_render
                                                                  and not o.name.startswith(("GUIDE", "PXY"))], None)
    check("reopen: stage anchors present", all(bpy.data.objects.get(n) for n in anchors1), anchors1)
    rep["object_count"] = len(bpy.data.objects)
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    for c in rep["checks"]:
        print("CHK", "PASS" if c["pass"] else "FAIL", c["check"], c["value"] if c["value"] is not None else "")
    print("CHK ALL", "PASS" if rep["all_pass"] else "FAIL", "| measures", json.dumps(rep["measures"]))


if __name__ == "__main__":
    main()
