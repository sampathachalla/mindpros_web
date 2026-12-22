"""Phase 00.05: HYTE-style tower (AST-002 / CAB-001) and processor (AST-001 / HW-001) in the master.

- replaces the tower and CPU proxies with the Sculta sources; groups become EMPTYs (chassis, covers, fans, gpu, ...)
- AST-001 is a separate child assembly parented to the motherboard PCB, with its cooler under AST_001_Cooler
  (hide it for the diagnostic chip view); MindPROS symbol from the project vector on the pump cap
- corner touchscreen: separate portrait quad (UV 0-1) with a replaceable dark-blue operations dashboard image
- handoff transforms CPU_ENTRY, CPU_DIE, PCB_EXIT (on AST-001) and CASE_EXIT (on AST-002): forward = local -Z,
  up = local +Y (camera convention); in the tower frame forward = +X (into the board), up = +Z
- glass: physical 4 mm panels, transmission + slight roughness; Workbench preview alpha via viewport colour
- previews: CAM_MASTER (Workbench + EEVEE), tower oblique, side inspection with glass hidden, CPU macro and the
  diagnostic macro (cooler, paste and lid hidden); checks; save new version; reopen and re-verify

blender -b --factory-startup --python phase00_tower.py -- --base <in.blend> --out <out.blend> --cab-version v004
        --cpu-version v001 --previews <dir> --report <json>
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_environment as env  # noqa: E402
import phase00_displays as dsp  # noqa: E402

ROOT = pp.ROOT
TP = json.loads((ROOT / "06_Master_Workstation/01_Layout/tower_params.json").read_text(encoding="utf-8"))
CAB = "03_Asset_Library/02_PC_Cabinet/CAB-001_HYTE_Y70_Touch_Infinite"
HW = "03_Asset_Library/03_Internal_Hardware/HW-001_Processor"
MM = 0.001
CAM_ROT = (math.radians(90), 0.0, math.radians(-90))   # local -Z -> tower +X, local +Y -> tower +Z


def import_grouped(path):
    """Import a Sculta GLB; returns [(mesh_object, matrix, group_leaf)] and removes the import EMPTYs."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    out = []
    for ob in new:
        if ob.type == "MESH":
            out.append((ob, ob.matrix_world.copy(), ob.parent.name.split(".")[0] if ob.parent else "root"))
    for ob in new:
        if ob.type == "EMPTY":
            bpy.data.objects.remove(ob, do_unlink=True)
    return out


def child_empty(name, parent, matrix=None, size=0.02):
    e = dsp.empty(name, parent, size=size)
    if matrix is not None:
        e.matrix_basis = matrix
    return e


def place(ob, parent, local, src):
    dsp.place(ob, parent, local, src)


def link_to(ob, coll_name):
    c = env.coll(coll_name)
    for cc in list(ob.users_collection):
        cc.objects.unlink(ob)
    c.objects.link(ob)


# ---------------------------------------------------------------- dashboard
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcfgd"}


def draw_digit(img, ch, x0, y0, w, h, col):
    t = max(2, int(w * 0.18))
    rects = {"a": (x0, y0, x0 + w, y0 + t), "d": (x0, y0 + h - t, x0 + w, y0 + h), "g": (x0, y0 + h // 2 - t // 2, x0 + w, y0 + h // 2 + t - t // 2),
             "f": (x0, y0, x0 + t, y0 + h // 2), "b": (x0 + w - t, y0, x0 + w, y0 + h // 2),
             "e": (x0, y0 + h // 2, x0 + t, y0 + h), "c": (x0 + w - t, y0 + h // 2, x0 + w, y0 + h)}
    for s in SEG[ch]:
        a, b, c, d = rects[s]
        img[b:d, a:c, :3] = col


def rrect(img, x0, y0, x1, y1, r, col, alpha=1.0):
    yy, xx = np.mgrid[y0:y1, x0:x1]
    cx = np.clip(xx, x0 + r, x1 - 1 - r)
    cy = np.clip(yy, y0 + r, y1 - 1 - r)
    m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    sub = img[y0:y1, x0:x1, :3]
    sub[m] = sub[m] * (1 - alpha) + np.array(col) * alpha


def dashboard(path, w, h):
    """Replaceable dark-blue operations dashboard (original, no third-party marks): time tiles, two ring gauges,
    a load chart, status rows and a dock."""
    img = np.zeros((h, w, 4), np.float32)
    img[..., 3] = 1
    yy, xx = np.mgrid[0:h, 0:w]
    g = yy / h
    img[..., 0] = 0.01 + 0.02 * g
    img[..., 1] = 0.025 + 0.05 * g
    img[..., 2] = 0.09 + 0.16 * g
    glow = np.exp(-(((xx - w / 2) / (w * 0.45)) ** 2 + ((yy - h * 0.45) / (h * 0.25)) ** 2))
    img[..., 0] += 0.05 * glow; img[..., 1] += 0.12 * glow; img[..., 2] += 0.35 * glow
    tile = (w - 4 * 14) // 3
    for i, txt in enumerate(("09", "41", "27")):
        x0 = 14 + i * (tile + 14)
        rrect(img, x0, 40, x0 + tile, 150, 14, (0.08, 0.25, 0.85))
        dw, dh = tile // 2 - 14, 70
        for k, ch in enumerate(txt):
            draw_digit(img, ch, x0 + 9 + k * (dw + 10), 60, dw, dh, (0.95, 0.97, 1.0))
    for cx, cy, frac in ((w * 0.28, 470, 0.62), (w * 0.72, 470, 0.38)):
        d = np.hypot(xx - cx, yy - cy)
        ring = (d > 52) & (d < 62)
        img[ring, :3] = (0.12, 0.2, 0.45)
        ang = (np.arctan2(xx - cx, -(yy - cy)) / (2 * math.pi)) % 1.0
        img[ring & (ang < frac), :3] = (0.2, 0.75, 1.0)
    rrect(img, 16, 580, w - 16, 800, 12, (0.03, 0.07, 0.2), 0.85)
    vals = [0.35, 0.5, 0.42, 0.7, 0.55, 0.8, 0.62, 0.9, 0.58, 0.74, 0.66, 0.85]
    bw = (w - 64) // len(vals)
    for i, v in enumerate(vals):
        x0 = 32 + i * bw
        img[780 - int(170 * v):780, x0:x0 + bw - 6, :3] = (0.15, 0.55, 0.95)
    for i in range(5):
        y0 = 840 + i * 52
        rrect(img, 16, y0, w - 16, y0 + 40, 10, (0.04, 0.09, 0.24), 0.9)
        img[y0 + 14:y0 + 26, 34:46, :3] = (0.2, 0.9, 0.45) if i != 3 else (1.0, 0.7, 0.1)
        img[y0 + 16:y0 + 24, 60:60 + int((w - 100) * (0.4 + 0.1 * i)), :3] = (0.35, 0.55, 0.9)
    for i in range(4):
        x0 = 16 + i * ((w - 32) // 4)
        rrect(img, x0 + 6, h - 110, x0 + (w - 32) // 4 - 6, h - 30, 16, (0.1, 0.2 + 0.1 * i, 0.7))
    path.parent.mkdir(parents=True, exist_ok=True)
    im = bpy.data.images.get(path.stem) or bpy.data.images.new(path.stem, w, h, alpha=False)
    im.scale(w, h)
    im.pixels.foreach_set(np.flipud(np.clip(img, 0, 1)).ravel())
    im.filepath_raw = str(path)
    im.file_format = "PNG"
    im.save()
    im.source = "FILE"
    im.filepath = bpy.path.relpath(str(path))
    im.reload()
    im["mp_status"] = "REPLACEABLE_DASHBOARD_P00_05"
    return im


def build_corner_screen(root):
    sc = TP["screen"]
    w, h = sc["active_mm"][0] * MM, sc["active_mm"][1] * MM
    a = math.radians(sc["panel_angle_deg"])
    d = Vector((math.cos(a), math.sin(a), 0))
    up = Vector((0, 0, 1))
    c = Vector(sc["centre_mm"]) * MM
    verts = [c - d * w / 2 - up * h / 2, c + d * w / 2 - up * h / 2, c + d * w / 2 + up * h / 2, c - d * w / 2 + up * h / 2]
    me = bpy.data.meshes.new("AST_002_Corner_Screen")
    me.from_pydata([tuple(v) for v in verts], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV_Screen")
    for li, u in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = u
    img = dashboard(ROOT / CAB / "06_Textures" / "AST002_corner_dashboard_360x1260.png", *sc["dashboard_px"])
    m = dsp.screen_material("MP_Tower_Corner_Screen", img)
    for n in m.node_tree.nodes:
        if n.type == "UVMAP":
            n.uv_map = "UV_Screen"
    me.materials.append(m)
    ob = bpy.data.objects.new("AST_002_Corner_Screen", me)
    env.coll("DISPLAY").objects.link(ob)
    ob.parent = root
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob["mp_surface"] = "corner touchscreen, portrait, UV_Screen 0-1; replace image node MP_Screen_Content"
    return ob, img


def logo_on_cap(cooler, cpu_root):
    sg = env.P["sign"]
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(ROOT / sg["svg"]))
    curves = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    pts = []
    for o in curves:
        for sp in o.data.splines:
            for p in (sp.bezier_points if sp.type == "BEZIER" else sp.points):
                pts.append((o.matrix_world @ Vector((p.co[0], p.co[1], 0))))
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    width = 0.050
    s = width / (x1 - x0)
    centre = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
    frame = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # logo x -> -Y, y -> +Z, normal -> -X
    face = Matrix.Translation(Vector((-0.04165, 0, 0)))
    white = bpy.data.materials.get("MP_Sign_White_Acrylic")
    blue = bpy.data.materials.get("MP_Sign_Blue")
    made = []
    for o in curves:
        mw = cpu_root.matrix_world @ face @ frame @ Matrix.Scale(s, 4) @ Matrix.Translation(-centre) @ o.matrix_world
        col = o.active_material.diffuse_color if o.active_material else (1, 1, 1, 1)
        is_blue = col[2] > 2 * col[0] + 0.05
        for c in list(o.users_collection):
            c.objects.unlink(o)
        cooler.users_collection[0].objects.link(o)
        o.parent = cooler
        o.matrix_world = mw
        o.data.dimensions = "2D"
        o.data.fill_mode = "BOTH"
        o.data.extrude = 0.00006 / s
        o.data.materials.clear()
        o.data.materials.append(blue if is_blue else white)
        o.name = "AST_001_Cooler_Logo_" + ("Blue" if is_blue else "White")
        o["mp_note"] = "MindPROS symbol and wordmark from the project vector (02_Visual_References/01_Art_Direction/Branding)"
        made.append(o)
    for m in [m for m in bpy.data.materials if m.name.startswith("SVGMat") and m.users == 0]:
        bpy.data.materials.remove(m)
    return made


def handoff_frames(cpu_root, tower_root):
    cf = TP["cpu_frames"]
    made = {}
    for nm in ("CPU_ENTRY", "CPU_DIE", "PCB_EXIT"):
        e = dsp.empty(nm, cpu_root, tuple(v * MM for v in cf[nm]["local_mm"]), 0.02, "ARROWS")
        e.rotation_euler = CAM_ROT
        made[nm] = e
    e = dsp.empty("CASE_EXIT", tower_root, tuple(v * MM for v in cf["CASE_EXIT"]["tower_mm"]), 0.03, "ARROWS")
    e.rotation_euler = CAM_ROT
    made["CASE_EXIT"] = e
    for nm, e in made.items():
        e["mp_handoff"] = "LCG01-LCG02"
        e["mp_forward_axis"] = "-Z local (camera convention) = tower +X: from the window side into the board and out of the right panel"
        e["mp_up_axis"] = "+Y local = tower +Z"
        e["mp_note"] = cf[nm]["note"]
    return made


def set_cpu_diagnostic(on, lid=False):
    """Diagnostic chip view: hide the cooler (and optionally the paste and lid) to expose the CPU."""
    hide = list(bpy.data.objects["AST_001_Cooler"].children_recursive)
    if lid:
        hide += [bpy.data.objects[n] for n in ("AST_001_cpu_tim", "AST_001_cpu_lid")]
    for o in hide:
        o.hide_render = on
        o.hide_viewport = on


def glass_setup():
    """Physical glass: full transmission with a light grey tint, slight roughness, reduced specular; EEVEE uses
    ray-traced refraction with slab thickness (chosen from a three-way test: dithered + raytrace reads as real glass)."""
    m = bpy.data.materials.get("MP_Case_Glass")
    b = env.principled(m)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Base Color"].default_value = (0.75, 0.78, 0.82, 1)
    b.inputs["Specular IOR Level"].default_value = 0.35            # restrained reflections
    for attr, val in (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", True), ("thickness_mode", "SLAB")):
        try:
            setattr(m, attr, val)
        except (AttributeError, TypeError):
            pass
    m.use_backface_culling = False
    m.diffuse_color = (0.3, 0.33, 0.38, 0.18)                       # Workbench: see-through glass
    m["mp_note"] = "4 mm physical glass; transmission 1.0, roughness 0.04, specular 0.35; EEVEE needs scene raytracing on"
    return m

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cab-version", default="v004")
    ap.add_argument("--cpu-version", default="v001")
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
    rep = {"base": a.base, "out": str(out), "cab": a.cab_version, "cpu": a.cpu_version, "checks": [], "measures": {}}

    def check(name, ok, value=None):
        rep["checks"].append({"check": name, "pass": bool(ok), "value": value})

    rep["proxies_removed"] = dsp.remove_proxies(["AST_002_PC_Tower", "AST_001_Processor"])
    tower = bpy.data.objects["AST_002_PC_Tower"]
    tower.location = TP["tower"]["root_base_world"]
    tower.rotation_euler = (0, 0, math.radians(TP["tower"]["yaw_deg"]))
    tower["mp_status"] = "BUILT_P00_05"
    bpy.context.view_layer.update()

    # ---------------- case
    src = f"{CAB}/02_Sculta/Exports/CAB-001_{a.cab_version}.glb"
    groups = {}
    parts = import_grouped(ROOT / src)
    for ob, M, grp in parts:
        g = groups.get(grp) or child_empty(f"AST_002_{grp}", tower)
        groups[grp] = g
        place(ob, g, M, src)
        ob.name = "AST_002_" + ob.name.split(".")[0]
        if "rotor" in ob.name:
            ob["mp_rotor_axis"] = "local Z" if "gpu" not in ob.name else "local Z (rotated: tower -X facing)"
    env.merge_duplicate_materials()
    glass_setup()
    screen, dash = build_corner_screen(tower)
    bpy.context.view_layer.update()

    # ---------------- CPU (AST-001) on the motherboard
    pcb = bpy.data.objects["AST_002_mb_pcb"]
    cpu = bpy.data.objects["AST_001_Processor"]
    sock_tower = Matrix.Translation(Vector(TP["socket_mm"]) * MM)
    cpu.parent = pcb
    cpu.matrix_parent_inverse = Matrix.Identity(4)
    cpu.matrix_world = tower.matrix_world @ sock_tower
    cpu["mp_status"] = "BUILT_P00_05"
    cpu["mp_note"] = "child assembly on the motherboard (AST_002_mb_pcb); set_cpu_diagnostic() hides AST_001_Cooler"
    cooler = child_empty("AST_001_Cooler", cpu)
    csrc = f"{HW}/02_Sculta/Exports/HW-001_{a.cpu_version}.glb"
    for ob, M, grp in import_grouped(ROOT / csrc):
        par = cooler if grp == "cooler" else cpu
        place(ob, par, M, csrc)
        ob.name = "AST_001_" + ob.name.split(".")[0]
        link_to(ob, "PROCESSOR")
    link_to(cooler, "PROCESSOR")
    env.merge_duplicate_materials()
    bpy.context.view_layer.update()
    logo = logo_on_cap(cooler, cpu)
    frames = handoff_frames(cpu, tower)
    env.sync_viewport_colors()
    glass_setup()
    bpy.context.view_layer.update()

    # ---------------- checks
    tmeshes = [o for o in tower.children_recursive if o.type == "MESH" and not o.name.startswith("AST_001")]
    inv = tower.matrix_world.inverted()
    lp = [inv @ p for p in env.world_bbox(tmeshes)]
    size = [max(p[i] for p in lp) - min(p[i] for p in lp) for i in range(3)]
    check("tower overall size ~ 320 x 470 x 470 mm (+-8 mm incl. I/O)", all(abs(s_ - t) < 0.008 for s_, t in zip(size, (0.320, 0.470, 0.470))), [round(s_ * 1000, 1) for s_ in size])
    zmin = min(p.z for p in env.world_bbox(tmeshes))
    check("tower feet on the desk top (z = 0.750)", abs(zmin - 0.75) < 0.001, round(zmin, 4))
    die = bpy.data.objects["AST_001_cpu_die"]
    dl = inv @ die.matrix_world.translation
    inside = -0.156 < dl.x < 0.156 and -0.231 < dl.y < 0.225 and 0.06 < dl.z < 0.44
    check("CPU die inside this single case (tower frame, m)", inside, [round(v, 4) for v in dl])
    check("AST-001 is a child of the motherboard", cpu.parent == pcb and cpu.parent.parent.parent == tower, cpu.parent.name)
    sub = bpy.data.objects["AST_001_cpu_substrate"]
    sub_back = max((inv @ p).x for p in env.world_bbox([sub]))
    pcb_face = min((inv @ p).x for p in env.world_bbox([pcb]))
    check("CPU package seated on the board (gap mm)", abs(sub_back - pcb_face) < 0.0002, round((pcb_face - sub_back) * 1000, 3))
    frames_ = [o for o in tower.children_recursive if "fan_" in o.name and "frame" in o.name]
    rotors = [o for o in tower.children_recursive if "fan_" in o.name and "rotor" in o.name]
    grot = [o for o in tower.children_recursive if "gpu_rotor" in o.name]
    check("fan frames instanced (one mesh)", len(frames_) == 6 and len({o.data.name for o in frames_}) == 1, [len(frames_), len({o.data.name for o in frames_})])
    check("fan rotors separate and instanced (one mesh)", len(rotors) == 6 and len({o.data.name for o in rotors}) == 1, [len(rotors), len({o.data.name for o in rotors})])
    check("GPU rotors instanced (one mesh)", len(grot) == 3 and len({o.data.name for o in grot}) == 1, len(grot))
    piv = []
    for r in rotors:
        f = min(frames_, key=lambda fo: (fo.matrix_world.translation - r.matrix_world.translation).length)
        bb = [Vector(c) for c in r.bound_box]
        cx, cy = (min(p.x for p in bb) + max(p.x for p in bb)) / 2, (min(p.y for p in bb) + max(p.y for p in bb)) / 2
        piv.append(max((f.matrix_world.translation - r.matrix_world.translation).length, abs(cx), abs(cy)))
    for r in grot:
        bb = [Vector(c) for c in r.bound_box]
        piv.append(max(abs((min(p[i] for p in bb) + max(p[i] for p in bb)) / 2) for i in (1, 2)))
    check("rotor pivots on the fan axis (max offset mm)", max(piv) < 0.0006, round(max(piv) * 1000, 3))
    for r in rotors:
        f = min(frames_, key=lambda fo: (fo.matrix_world.translation - r.matrix_world.translation).length)
        if dsp.intersects([r], [f]):
            check(f"blades clear of frame {f.name}", False, r.name)
    check("fan blades clear of their frames", not any(c["check"].startswith("blades clear of frame") for c in rep["checks"]))
    G = lambda *names: [o for o in tower.children_recursive if o.type == "MESH" and any(n in o.name for n in names)]   # noqa: E731
    tubes = [bpy.data.objects["AST_001_cooler_tube_upper"], bpy.data.objects["AST_001_cooler_tube_lower"]]
    gpu = G("gpu_shroud", "gpu_backplate", "gpu_rotor", "gpu_bracket")
    fans = G("fan_roof", "fan_front")
    board_parts = G("mb_vrm", "mb_chipset", "mb_m2", "ram_", "mb_eps8", "mb_atx24")
    cables = G("cable_")
    pairs = {"AIO tubes vs fans": (tubes, fans), "AIO tubes vs GPU": (tubes, gpu), "AIO tubes vs board parts and RAM": (tubes, board_parts),
             "GPU vs fans": (gpu, fans), "GPU vs motherboard": (gpu, G("mb_", "ram_")), "cables vs GPU": (cables, G("gpu_shroud", "gpu_rotor", "gpu_bracket")),
             "cables vs fans": (cables, fans), "cables vs RAM and board parts": (cables, G("ram_", "mb_vrm", "mb_chipset", "mb_m2")),
             "pump/cooler vs RAM and board parts": (list(cooler.children_recursive), board_parts),
             "tower vs Products monitor": (tmeshes, [o for o in bpy.data.objects["AST_005_Display_Products"].children_recursive if o.type == "MESH"]),
             "tower vs wall": (tmeshes, [o for o in bpy.data.objects["AST_015_Wall"].children if o.type == "MESH"])}
    for nm, (A, B) in pairs.items():
        if A and B:
            check(f"no intersection: {nm}", not dsp.intersects(A, B))
    strands = sorted(cables, key=lambda o: o.name)
    hits = [(x.name, y.name) for i, x in enumerate(strands) for y in strands[i + 1:] if dsp.intersects([x], [y])]
    check("cable strands do not intersect each other", not hits, hits[:4])
    uvs = sorted(tuple(u.uv) for u in screen.data.uv_layers["UV_Screen"].data)
    check("corner screen UV exactly 0-1", uvs == [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)], uvs)
    sd = screen.dimensions
    phys = TP["screen"]["active_mm"][0] / TP["screen"]["active_mm"][1]
    check("dashboard aspect matches the portrait screen", abs((dash.size[0] / dash.size[1]) / phys - 1) < 0.015, [dash.size[0], dash.size[1], round(phys, 4)])
    fw = (tower.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    order = [(frames[n].matrix_world.translation).dot(fw) for n in ("CPU_ENTRY", "CPU_DIE", "PCB_EXIT", "CASE_EXIT")]
    fwd_ok = all(((frames[n].matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()).dot(fw) > 0.9999 for n in frames)
    check("handoff frames: forward (-Z) = tower +X, ordered ENTRY < DIE < PCB_EXIT < CASE_EXIT", fwd_ok and order == sorted(order), [round(v, 4) for v in order])
    check("cooler logo from the project vector on the pump cap", len(logo) >= 2, [o.name for o in logo])
    lb = env.world_bbox(logo)
    cap_c = cpu.matrix_world @ Vector((-0.0415, 0, 0))
    check("logo within the cap face (radius 33 mm)", max((p - cap_c).length for p in lb) < 0.0335, round(max((p - cap_c).length for p in lb) * 1000, 2))
    cam = scene.camera
    b = env.proj_box(scene, cam, env.world_bbox(tmeshes))
    tgt = (70, 96, 38, 86)
    err = max(abs(b[i] - tgt[i]) for i in range(4))
    check("CAM_MASTER: tower within 3 % of the brief landmark (x 70-96, y 38-86)", err <= 3.0, {"got": [round(v, 2) for v in b], "max_err": round(err, 2)})
    sb = env.proj_box(scene, cam, env.world_bbox([screen]))
    rep["measures"]["corner_screen_cam_master_pct"] = [round(v, 2) for v in sb]
    rep["measures"]["tower_size_mm"] = [round(s_ * 1000, 1) for s_ in size]

    # ---------------- previews
    prev.mkdir(parents=True, exist_ok=True)
    rep["previews"] = []
    sh = scene.display.shading
    scene.render.engine = "BLENDER_WORKBENCH"
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "TEXTURE", True, True
    scene.render.resolution_x, scene.render.resolution_y = 960, 540

    def shot(fn):
        scene.render.filepath = str(prev / fn)
        bpy.ops.render.render(write_still=True)
        rep["previews"].append(str(prev / fn))

    shot(f"P00-05_front_master_workbench_{TAG}.png")
    # EEVEE with temporary validation lights (not production lighting; removed before saving)
    tmp = []

    def tmp_light(name, kind, loc, energy, size=0.5, target=None):
        L = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
        L.data.energy = energy
        if kind == "AREA":
            L.data.size = size
        L.location = loc
        if target is not None:
            L.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        env.coll("VALIDATION_HELPERS").objects.link(L)
        tmp.append(L)
        return L

    tw = tower.matrix_world
    tmp_light("TMP_VALIDATION_KEY", "AREA", (-0.6, -1.6, 2.4), 450, 1.5, (0.3, 0.2, 0.9))
    tmp_light("TMP_VALIDATION_TOWER_FILL", "AREA", tuple(tw @ Vector((-0.6, -0.8, 0.9))), 120, 0.8, tuple(tw @ Vector((0, 0, 0.25))))
    tmp_light("TMP_VALIDATION_INTERIOR", "POINT", tuple(tw @ Vector((-0.06, 0.0, 0.30))), 6)
    world = scene.world
    bg = world.node_tree.nodes.get("Background") if world and world.use_nodes else None
    old_bg = (tuple(bg.inputs[0].default_value), bg.inputs[1].default_value) if bg else None
    if bg:
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.05, 0.05, 0.055, 1), 0.4
    scene.render.engine = "BLENDER_EEVEE"
    for attr, val in (("taa_render_samples", 24), ("use_raytracing", True)):
        try:
            setattr(scene.eevee, attr, val)
        except AttributeError:
            pass
    shot(f"P00-05_front_master_eevee_{TAG}.png")
    vc = []

    def vcam(name, loc_t, tgt_t, lens):
        c = env.tmp_light_and_cam(name, tuple(tw @ Vector(loc_t)), tuple(tw @ Vector(tgt_t)), lens)
        c["mp_status"] = "VALIDATION_ONLY_P00_05"
        vc.append(c)
        scene.camera = c
        return c

    vcam("CAM_VALIDATE_TOWER", (-0.75, -0.95, 0.62), (0.0, 0.0, 0.25), 35)
    shot(f"P00-05_tower_oblique_eevee_{TAG}.png")
    glass = [o for o in tower.children_recursive if o.name.startswith(("AST_002_case_left_glass", "AST_002_case_front_glass"))]
    fg = [o for n in ("AST_005_Display_Products", "AST_007_Display_Government", "AST_011_Monitor_Arm", "AST_004_DGX_Spark")
          for o in bpy.data.objects[n].children_recursive if not o.hide_render]
    for o in glass + fg:
        o.hide_render = True
    vcam("CAM_VALIDATE_SIDE", (-1.05, 0.0, 0.26), (0.0, 0.0, 0.25), 28)
    shot(f"P00-05_side_inspection_glass_hidden_{TAG}.png")
    sc_ = Vector(TP["socket_mm"]) * MM
    for o in fg:
        o.hide_render = False
    vcam("CAM_VALIDATE_CPU", tuple(sc_ + Vector((-0.17, -0.07, 0.05))), tuple(sc_ + Vector((-0.03, 0, 0))), 60)
    shot(f"P00-05_cpu_macro_{TAG}.png")
    set_cpu_diagnostic(True, lid=True)
    vcam("CAM_VALIDATE_CPU_DIAG", tuple(sc_ + Vector((-0.09, -0.04, 0.03))), tuple(sc_ + Vector((-0.002, 0, 0))), 70)
    shot(f"P00-05_cpu_macro_diagnostic_{TAG}.png")
    set_cpu_diagnostic(False, lid=True)
    for o in glass:
        o.hide_render = False
    scene.camera = cam
    for o in vc + tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    if bg and old_bg:
        bg.inputs[0].default_value, bg.inputs[1].default_value = old_bg
    scene.render.engine = "BLENDER_WORKBENCH"

    # ---------------- save, reopen, verify
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True)
    n1 = len(bpy.data.objects)
    roots1 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    bpy.ops.wm.open_mainfile(filepath=str(out))
    roots2 = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    check("reopen: object count and roots unchanged", n1 == len(bpy.data.objects) and roots1 == roots2, [n1, len(bpy.data.objects), roots2])
    check("reopen: no missing external files", not missing, missing)
    check("reopen: no temporary validation objects saved", not [o.name for o in bpy.data.objects if o.name.startswith(("TMP_", "CAM_VALIDATE"))])
    check("reopen: cooler visible (diagnostic view off) and CAM_MASTER active",
          not any(o.hide_render for o in bpy.data.objects["AST_001_Cooler"].children_recursive) and bpy.context.scene.camera.name == "CAM_MASTER")
    check("reopen: handoff frames present", all(bpy.data.objects.get(n) for n in ("CPU_ENTRY", "CPU_DIE", "PCB_EXIT", "CASE_EXIT")))
    rep["object_count"] = len(bpy.data.objects)
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    rep_p.parent.mkdir(parents=True, exist_ok=True)
    rep_p.write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    for c in rep["checks"]:
        print("CHK", "PASS" if c["pass"] else "FAIL", c["check"], c["value"] if c["value"] is not None else "")
    print("CHK ALL", "PASS" if rep["all_pass"] else "FAIL", "| measures", json.dumps(rep["measures"]))


if __name__ == "__main__":
    main()
