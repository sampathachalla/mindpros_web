"""Phase 00.12 validation: the nine brief requirements against a saved master, in a fresh Blender process.

Read-only for the master: every test that changes the scene runs on a disposable copy saved next to the master (so
relative paths resolve), which is deleted afterwards; the master's SHA-256 is compared before and after.
Each requirement is reported PASS, FAIL or UNVERIFIED with its evidence.

blender -b --factory-startup --python phase00_validate.py -- --master <MW_P00_Master_vNNN.blend>
        --report <json> --previews <dir>
"""
import argparse
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
import phase00_environment as env  # noqa: E402
import phase00_displays as dsp  # noqa: E402
import phase00_devices as dev  # noqa: E402
import phase00_signals as sig  # noqa: E402
import phase00_lighting as lit  # noqa: E402

ROOT = pp.ROOT
EXPECT = {"AST-001": "AST_001_Processor", "AST-002": "AST_002_PC_Tower", "AST-003": "AST_003_Codex_Micro", "AST-004": "AST_004_DGX_Spark",
          "AST-005": "AST_005_Display_Products", "AST-006": "AST_006_Keyboard", "AST-007": "AST_007_Display_Government",
          "AST-008": "AST_008_Webcam", "AST-009": "AST_009_Router", "AST-010": "AST_010_Mouse", "AST-011": "AST_011_Monitor_Arm",
          "AST-012": "AST_012_Desk", "AST-013": "AST_013_Desk_Mat", "AST-014": "AST_014_Wall_Sign", "AST-015": "AST_015_Wall",
          "AST-016": "AST_016_Cables", "AST-017": "AST_017_Cable_Tray"}
REQ = {}


def req(rid, title):
    REQ[rid] = {"id": rid, "title": title, "checks": [], "notes": []}
    return REQ[rid]


def chk(r, name, ok, value=None, unverified=False):
    r["checks"].append({"check": name, "result": "UNVERIFIED" if unverified else ("PASS" if ok else "FAIL"), "value": value})


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def xf(objs):
    return {o.name: [round(v, 7) for row in o.matrix_world for v in row] for o in objs}


def mats(objs):
    return {o.name: [s.material.name if s.material else None for s in o.material_slots] for o in objs if o.type in ("MESH", "CURVE")}


def tree(name):
    o = bpy.data.objects[name]
    return [o] + list(o.children_recursive)


def world_bvh(objs, lift=0.0):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in objs:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except RuntimeError:
            continue
        if me is None:
            continue
        mw = o.matrix_world
        base = len(verts)
        verts += [mw @ v.co + Vector((0, 0, lift)) for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None


def render_px(scene, cam, path, w=960, h=540, engine="BLENDER_WORKBENCH", samples=16):
    scene.camera = cam
    scene.render.engine = engine
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = w, h, 100
    if engine == "BLENDER_WORKBENCH":
        scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "MATERIAL"
    else:
        for attr, val in (("taa_render_samples", samples), ("use_raytracing", True)):
            try:
                setattr(scene.eevee, attr, val)
            except AttributeError:
                pass
    scene.render.filepath = str(path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = round(time.time() - t0, 2)
    im = bpy.data.images.load(str(path))
    px = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]
    bpy.data.images.remove(im)
    return px, dt


# ================================================================ requirements on the opened master (read-only)
def r1():
    r = req("1", "All 17 logical asset IDs resolve exactly once to their intended roots; AST-001 inside AST-002; two displays share one panel model")
    O = bpy.data.objects
    found = {}
    for o in O:
        if "mp_ast_id" in o:
            found.setdefault(o["mp_ast_id"], []).append(o.name)
    chk(r, "17 IDs, each exactly once, on the intended root", found == {k: [v] for k, v in EXPECT.items()}, found)
    chain, p = [], O["AST_001_Processor"].parent
    while p is not None:
        chain.append(p.name)
        p = p.parent
    chk(r, "AST-001 is inside AST-002 (parent chain)", "AST_002_PC_Tower" in chain, chain)
    pairs = [(o, O.get(o.name.replace("AST_005_", "AST_007_"))) for o in O["AST_005_Panel"].children if o.type == "MESH" and o.name != "AST_005_Screen"]
    shared = [a.name for a, b in pairs if b is not None and a.data == b.data]
    chk(r, "both display instances share the panel mesh data (one model)", len(shared) == len(pairs) > 0, {"shared": len(shared), "parts": len(pairs)})
    return r


def r2(scene):
    r = req("2", "Camera, 16:9 aspect, layout preset, desk proportions, image orientation and logo match the chosen brief")
    O = bpy.data.objects
    cam = O["CAM_MASTER"]
    cj = json.loads((ROOT / "06_Master_Workstation/05_Global_Cameras/CAM_MASTER.json").read_text(encoding="utf-8"))
    loc_ok = all(abs(a - b) < 2e-4 for a, b in zip(cam.location, cj["location_m"]))
    rot_ok = all(abs(math.degrees(a) - b) < 0.01 for a, b in zip(cam.rotation_euler, cj["rotation_deg"]))
    lens_ok = abs(cam.data.lens - cj["lens_mm"]) < 0.01 and abs(cam.data.shift_y - cj["shift_y"]) < 1e-4 and abs(cam.data.shift_x - cj["shift_x"]) < 1e-4
    chk(r, "CAM_MASTER matches the fitted camera record (location, rotation, lens, shift)", loc_ok and rot_ok and lens_ok,
        {"location": [round(v, 4) for v in cam.location], "lens": round(cam.data.lens, 3), "shift_y": round(cam.data.shift_y, 5)})
    chk(r, "CAM_MASTER is the active camera", scene.camera == cam)
    ar = scene.render.resolution_x / scene.render.resolution_y
    chk(r, "16:9 output aspect", abs(ar - 16 / 9) < 1e-6, [scene.render.resolution_x, scene.render.resolution_y])
    chk(r, "layout preset = reference_layout (scene, displays, arm)", scene.get("mp_layout") == "reference_layout" and
        all(O[n].get("mp_layout") == "reference_layout" for n in ("AST_005_Display_Products", "AST_007_Display_Government", "AST_011_Monitor_Arm")))
    ep = json.loads((ROOT / "06_Master_Workstation/01_Layout/environment_params.json").read_text(encoding="utf-8"))["desk"]
    lo, hi = dsp.wb([O["desk_top"]])
    dims = [round(hi[i] - lo[i], 4) for i in range(3)]
    chk(r, "desk proportions match environment_params (width x depth x top thickness, +-3 mm)",
        abs(dims[0] - ep["width"]) < 0.003 and abs(dims[1] - ep["depth"]) < 0.003 and abs(hi[2] - ep["top_z"]) < 0.003,
        {"measured": dims, "top_z": round(hi[2], 4), "params": [ep["width"], ep["depth"], ep["top_z"]]})
    def u(n):
        return world_to_camera_view(scene, cam, sum(env.world_bbox([O[n]]), Vector()) / 8)
    m, s, tie, rule = u("AST_014_Sign_M"), u("AST_014_Sign_S"), u("AST_014_Sign_Tie"), u("AST_014_Sign_Rule")
    chk(r, "image orientation: logo reads left to right, tie above the rule (not mirrored or flipped)", m.x < s.x and tie.y > rule.y,
        {"M_x": round(m.x, 3), "S_x": round(s.x, 3), "tie_y": round(tie.y, 3), "rule_y": round(rule.y, 3)})
    rows, _ = lit.landmarks(scene)
    chk(r, "logo and device silhouettes within 3 % of the brief landmarks", all(x["status"] == "PASS" for x in rows),
        {x["landmark"]: x["max_err_pct"] for x in rows})
    r["notes"] += [
        "Unresolved differences (owner): desk depth 0.95 m chosen over the 0.68 m alternative fit; screen content is original "
        "(the reference's dragon artwork is deliberately not reproduced); router model unverified; overall exposure slightly brighter than the reference.",
        "Screenshot: 06_Master_Workstation/09_Previews/Front/P00-11_compare_v021_side_by_side.png (and _overlay.png)"]
    return r


def r4():
    r = req("4", "Every external dependency resolves; no missing textures, absolute external paths, temporary-file dependencies or missing libraries")
    deps = []
    for lib in bpy.data.libraries:
        deps.append(("library", lib.filepath, Path(bpy.path.abspath(lib.filepath)).exists()))
    for im in bpy.data.images:
        if im.source == "FILE" and not im.packed_file:
            deps.append(("image", im.filepath, Path(bpy.path.abspath(im.filepath)).exists()))
    for f in bpy.data.fonts:
        if f.filepath != "<builtin>" and not f.packed_file:
            deps.append(("font", f.filepath, Path(bpy.path.abspath(f.filepath)).exists()))
    for c in bpy.data.cache_files:
        deps.append(("cache", c.filepath, Path(bpy.path.abspath(c.filepath)).exists()))
    for s in bpy.data.sounds:
        deps.append(("sound", s.filepath, Path(bpy.path.abspath(s.filepath)).exists()))
    chk(r, "all dependencies exist", all(d[2] for d in deps), [d for d in deps if not d[2]])
    chk(r, "no absolute paths (all relative to the .blend)", all(d[1].startswith("//") for d in deps), [d[1] for d in deps if not d[1].startswith("//")])
    tmpdirs = ("temp", "tmp", "scratchpad", "appdata")
    chk(r, "no temporary-file dependencies", not [d for d in deps if any(t in d[1].lower() for t in tmpdirs)])
    resolved = [Path(bpy.path.abspath(d[1])).resolve() for d in deps]
    outside = [str(p) for p in resolved if not str(p).lower().startswith(str(ROOT).lower())]
    chk(r, "every dependency is inside the project", not outside,
        outside or sorted({str(p.relative_to(ROOT)) for p in resolved}))
    missing_linked = [m.name for m in bpy.data.materials if m.library and m.is_missing]
    chk(r, "no missing linked data", not missing_linked, missing_linked)
    r["notes"].append(f"{len(deps)} external files: " + ", ".join(sorted({d[0] for d in deps})))
    return r


def r6(scene, prev, tag):
    r = req("6", "Seven unique routes (five cross-device, two internal); two entries into P10 and three into P11; no hidden helpers in render output")
    man = json.loads((ROOT / "06_Master_Workstation/03_Connectivity/signal_manifest.json").read_text(encoding="utf-8"))
    routes = man["routes"]
    ids = [x["id"] for x in routes]
    chk(r, "seven unique routes S01-S07", sorted(ids) == [f"S0{i}" for i in range(1, 8)] and len(set(ids)) == 7, ids)
    types = {x["id"]: x["type"] for x in routes}
    chk(r, "five cross-device and two internal", list(types.values()).count("cross-device") == 5 and list(types.values()).count("internal") == 2, types)
    p10 = [x["id"] for x in routes if x["destination_page"] == "P10"]
    p11 = [x["id"] for x in routes if x["destination_page"] == "P11"]
    chk(r, "two entries into P10 and three into P11", len(p10) == 2 and len(p11) == 3, {"P10": p10, "P11": p11})
    anchors = {a for x in routes for a in x["anchors"]} | {st["guide"] for x in routes for st in x["steps"]}
    missing = [a for a in anchors if bpy.data.objects.get(a) is None]
    chk(r, "every route anchor and guide exists in the saved scene", not missing, missing)
    helpers = [o for o in bpy.data.objects if o.type != "EMPTY" and (o.name.startswith(("GUIDE", "G_", "RESERVE", "ANCHOR", "PXY")) or
               any(c.name in ("ROUTE_GUIDES", "13_VALIDATION_HELPERS", "CONNECTION_ANCHORS") for c in o.users_collection))]
    chk(r, "every non-empty helper is excluded from render", all(o.hide_render for o in helpers), [o.name for o in helpers if not o.hide_render])
    cam = bpy.data.objects["CAM_MASTER"]
    tmp = Path(tempfile.mkdtemp())
    a, _ = render_px(scene, cam, tmp / "asis.png")
    state = {o.name: o.hide_render for o in helpers}
    for o in helpers:
        o.hide_render = True
    b, _ = render_px(scene, cam, tmp / "forced.png")
    for o in helpers:
        o.hide_render = state[o.name]
    shutil.rmtree(tmp, ignore_errors=True)
    chk(r, "CAM_MASTER render identical with all helpers forced hidden (helpers contribute nothing)", float(np.abs(a - b).max()) < 1e-6,
        {"helpers": len(helpers), "max_pixel_diff": float(np.abs(a - b).max())})
    return r


def r7(scene):
    r = req("7", "Rear cable continuity, monitor-arm articulation, floating objects and visible intersections (mating surfaces distinguished)")
    O = bpy.data.objects
    gaps = {}
    for i in range(1, 11):
        cid = f"C{i:02d}"
        cu = O[f"CABLE_{cid}"]
        pts = [cu.matrix_world @ Vector(p.co[:3]) for p in cu.data.splines[0].points]
        row = {"splines": len(cu.data.splines)}
        for end, cp in (("A", pts[0]), ("B", pts[-1])):
            plug = world_bvh([O[f"CABLE_{cid}_{end}_Plug"]])
            port = O[f"CABLE_{cid}_{end}"].matrix_world.translation
            row[end] = [round(plug.find_nearest(cp)[3] * 1000, 3), round(plug.find_nearest(port)[3] * 1000, 3)]
        gaps[cid] = row
    chk(r, "rear cables continuous: one spline each; each end joins its plug boot and each boot sits on its port (< 0.5 mm)",
        all(v["splines"] == 1 and all(x < 0.5 for e in ("A", "B") for x in v[e]) for v in gaps.values()),
        {"mm [cable end-boot, boot-port]": gaps})
    # monitor arm (disposable change, restored at once): joints pivot in place and carry their segments
    art = {}
    for side in ("Products", "Government"):
        j = O[f"AST_011_{side}_J1_Swivel"]
        segs = [o for o in j.children_recursive if o.type == "MESH"]
        p0, m0 = j.matrix_world.translation.copy(), {o.name: o.matrix_world.copy() for o in segs}
        rot0 = j.rotation_euler.copy()
        j.rotation_euler.z += math.radians(10)
        bpy.context.view_layer.update()
        moved = sum(1 for o in segs if (o.matrix_world.translation - m0[o.name].translation).length > 1e-5 or
                    any(abs(a - b) > 1e-6 for ra, rb in zip(o.matrix_world, m0[o.name]) for a, b in zip(ra, rb)))
        pivot = (j.matrix_world.translation - p0).length
        j.rotation_euler = rot0
        bpy.context.view_layer.update()
        art[side] = {"pivot_shift_mm": round(pivot * 1000, 4), "segments_following": f"{moved}/{len(segs)}"}
    chk(r, "monitor arm: J1 swivel pivots in place and carries every downstream segment (each side)",
        all(v["pivot_shift_mm"] < 0.01 and v["segments_following"].split("/")[0] == v["segments_following"].split("/")[1] for v in art.values()), art)
    seat = {}
    for side, tag in (("Products", "AST_005"), ("Government", "AST_007")):
        j7 = O[f"AST_011_{side}_J7_Rotate"].matrix_world
        plate = j7 @ Vector((0, dsp.ARM["d_h"], 0))
        vesa = O[f"{tag}_SOCKET_VESA"].matrix_world.translation
        seat[side] = round((plate - vesa).length * 1000, 3)
    chk(r, "arm VESA plates seated on both panels (< 1 mm) in the saved layout", all(v < 1.0 for v in seat.values()), seat)
    r["notes"].append("Displays are positioned by the layout preset (phase00_displays.apply_layout), which drives the arm joints and the "
                      "display roots together; the display roots are not parented to J7, so animating a single joint does not carry its "
                      "display. For LCG animation, add a Child Of constraint or parent the display root to its J7 joint.")
    # floating / support contact
    dg = bpy.context.evaluated_depsgraph_get()
    fl = {}
    for rn in ("AST_009_Router", "AST_004_DGX_Spark", "AST_002_PC_Tower", "AST_013_Desk_Mat", "AST_003_Codex_Micro", "AST_006_Keyboard", "AST_010_Mouse"):
        own = tree(rn)
        lo, hi = dsp.wb([o for o in dev.meshes(O[rn]) if not o.hide_render])
        org = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + 0.002))
        hv = {o.name: o.hide_viewport for o in own}
        for o in own:                                     # the asset itself is hidden, so coincident contact faces are not skipped
            o.hide_viewport = True
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        sup = None
        for _ in range(50):                               # first render-visible surface below the asset
            hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, org, Vector((0, 0, -1)), distance=1.0)
            if not hit:
                break
            if ob.hide_render:
                org = loc - Vector((0, 0, 1e-5))
                continue
            sup = (round(loc.z, 5), ob.name)
            break
        for o in own:
            o.hide_viewport = hv[o.name]
        bpy.context.view_layer.update()
        fl[rn] = {"gap_mm": round((lo[2] - sup[0]) * 1000, 3) if sup else None, "support": sup[1] if sup else None}
    chk(r, "no floating desk objects: lowest point on the surface below it (-0.5 .. +1.0 mm, ray-cast support)",
        all(v["gap_mm"] is not None and -0.5 <= v["gap_mm"] <= 1.0 for v in fl.values()), fl)
    # intersections between asset roots
    mating = {frozenset(p) for p in [
        ("AST_001_Processor", "AST_002_PC_Tower"), ("AST_008_Webcam", "AST_005_Display_Products"),
        ("AST_011_Monitor_Arm", "AST_005_Display_Products"), ("AST_011_Monitor_Arm", "AST_007_Display_Government"),
        ("AST_011_Monitor_Arm", "AST_012_Desk"), ("AST_013_Desk_Mat", "AST_012_Desk"), ("AST_009_Router", "AST_012_Desk"),
        ("AST_004_DGX_Spark", "AST_012_Desk"), ("AST_002_PC_Tower", "AST_012_Desk"), ("AST_003_Codex_Micro", "AST_013_Desk_Mat"),
        ("AST_006_Keyboard", "AST_013_Desk_Mat"), ("AST_010_Mouse", "AST_013_Desk_Mat"), ("AST_017_Cable_Tray", "AST_012_Desk"),
        ("AST_014_Wall_Sign", "AST_015_Wall"), ("AST_016_Cables", "AST_017_Cable_Tray"),
        ("AST_016_Cables", "AST_004_DGX_Spark"), ("AST_016_Cables", "AST_009_Router"), ("AST_016_Cables", "AST_002_PC_Tower"),
        ("AST_016_Cables", "AST_005_Display_Products"), ("AST_016_Cables", "AST_007_Display_Government"),
        ("AST_016_Cables", "AST_008_Webcam"), ("AST_016_Cables", "AST_003_Codex_Micro")]}
    roots = list(EXPECT.values())
    own = {}
    for rn in roots:
        objs = [o for o in tree(rn) if o.type in ("MESH", "CURVE")]
        if rn == "AST_005_Display_Products":
            objs = [o for o in objs if not o.name.startswith("AST_008_")]
        if rn == "AST_002_PC_Tower":
            objs = [o for o in objs if not o.name.startswith("AST_001_")]
        own[rn] = objs
    bv = {rn: world_bvh(own[rn]) for rn in roots}
    errors, contact = [], []
    for i, a in enumerate(roots):
        for b in roots[i + 1:]:
            if bv[a] and bv[b] and bv[a].overlap(bv[b]):
                (contact if frozenset((a, b)) in mating else errors).append(f"{a} x {b}")
    chk(r, "no unintended intersections between assets (intentional mating listed separately)", not errors,
        {"unintended": errors, "intentional_mating_contact": contact})
    # resting contacts must not penetrate: lift the resting asset 1 mm and re-test against its support
    pen = []
    for rn, support in (("AST_009_Router", "AST_012_Desk"), ("AST_004_DGX_Spark", "AST_012_Desk"), ("AST_002_PC_Tower", "AST_012_Desk"),
                        ("AST_013_Desk_Mat", "AST_012_Desk"), ("AST_003_Codex_Micro", "AST_013_Desk_Mat"), ("AST_006_Keyboard", "AST_013_Desk_Mat"),
                        ("AST_010_Mouse", "AST_013_Desk_Mat")):
        lifted = world_bvh(own[rn], lift=0.001)
        if lifted and bv[support] and lifted.overlap(bv[support]):
            pen.append(f"{rn} on {support}")
    chk(r, "resting assets do not penetrate their support (clear after a 1 mm lift)", not pen, pen)
    return r


# ================================================================ disposable-copy tests
def r3_r5(scene, r3, r5):
    O = bpy.data.objects
    # ---- requirement 5 (pivots, independence)
    fan = O.get("AST_002_fan_front_rotor_0") or O["HW-007__rotor"]  # HW-007 since desk v051
    def centroid(o):
        return sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    def axis_of(o, unique=True):
        lo, hi = dev.bbox_local(o)
        d = [hi[i] - lo[i] for i in range(3)]
        if unique:   # the dimension that differs from the other two (disc or knob axis)
            pairs = [(abs(d[(i + 1) % 3] - d[(i + 2) % 3]), i) for i in range(3)]
            return min(pairs)[1]
        return d.index(min(d))
    others0 = xf([o for o in O if o not in (fan,) and o.parent != fan])
    c0, o0 = centroid(fan), fan.matrix_world.translation.copy()
    ax = axis_of(fan)
    fan.matrix_basis = fan.matrix_basis @ Matrix.Rotation(math.radians(37), 4, "XYZ"[ax])
    bpy.context.view_layer.update()
    c1 = centroid(fan)
    chk(r5, "fan rotation: rotor turns about its own hub (centroid and origin fixed), nothing else moves",
        (c1 - c0).length < 0.0005 and (fan.matrix_world.translation - o0).length < 1e-7 and xf([O[n] for n in others0]) == others0,
        {"axis_local": "XYZ"[ax], "centroid_shift_mm": round((c1 - c0).length * 1000, 3)})
    key = O["AST_003_Keycap_K_R3C1"]
    stem = O["AST_003_Stem_K_R3C1"]
    nb = O["AST_003_Keycap_K_R3C2"]
    k0, s0, n0 = key.matrix_world.translation.copy(), stem.matrix_world.translation.copy(), nb.matrix_world.translation.copy()
    key.matrix_basis = key.matrix_basis @ Matrix.Translation((0, 0, -0.002))
    bpy.context.view_layer.update()
    d = key.matrix_world.translation - k0
    down = (O["AST_003_Codex_Micro"].matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    chk(r5, "key press: K_R3C1 travels 2 mm along the Codex -Z, its stem follows, the neighbour stays",
        abs(d.length - 0.002) < 1e-6 and d.normalized().dot(down) > 0.9999 and ((stem.matrix_world.translation - s0) - d).length < 1e-7
        and (nb.matrix_world.translation - n0).length < 1e-9, {"travel_mm": round(d.length * 1000, 4), "dir_dot": round(d.normalized().dot(down), 6)})
    knob = O["AST_006_kb_knob"]
    kc0, ko0 = centroid(knob), knob.matrix_world.translation.copy()
    kax = axis_of(knob)
    knob.matrix_basis = knob.matrix_basis @ Matrix.Rotation(math.radians(45), 4, "XYZ"[kax])
    bpy.context.view_layer.update()
    chk(r5, "knob rotation: turns about its own axis (centroid fixed)", (centroid(knob) - kc0).length < 0.0002 and (knob.matrix_world.translation - ko0).length < 1e-7,
        {"axis_local": "XYZ"[kax], "centroid_shift_mm": round((centroid(knob) - kc0).length * 1000, 4)})
    mp, mg = bpy.data.materials["MP_Screen_Products"], bpy.data.materials["MP_Screen_Government"]
    g_img = mg.node_tree.nodes["MP_Screen_Content"].image.name
    test = bpy.data.images.load(str(dsp.TEX_DIR / "TEST_screen_grid_landscape_1024x576.png"), check_existing=True)
    mp.node_tree.nodes["MP_Screen_Content"].image = test
    chk(r5, "independent display swap: Products content replaced, Government untouched (separate materials)",
        mp != mg and mg.node_tree.nodes["MP_Screen_Content"].image.name == g_img and mp.node_tree.nodes["MP_Screen_Content"].image == test,
        {"products": test.name, "government": g_img})
    cooler = tree("SET_pump" if "SET_pump" in O else "AST_001_Cooler")  # SET_pump and HW-001 since desk v051
    vis0 = {o.name: o.hide_render for o in O}
    for o in cooler:
        o.hide_render = True
    changed = [n for n, v in vis0.items() if O[n].hide_render != v]
    chk(r5, "cooler visibility change hides only the cooler (CPU and tower unaffected)",
        set(changed) == {o.name for o in cooler if not vis0[o.name]} and not (O.get("AST_001_cpu_lid") or O["HW-001__lid"]).hide_render, {"hidden": len(changed)})
    # ---- requirement 3 (both layouts) on the same disposable copy
    S = {"img_landscape": test, "img_portrait": bpy.data.images.load(str(dsp.TEX_DIR / "TEST_screen_grid_portrait_576x1024.png"), check_existing=True),
         "joints": {}}
    for side, (rn, ast, comp) in dsp.DISPLAYS.items():
        t = ast.replace("-", "_")
        S[side] = {"panel": O[f"{t}_Panel"], "screen": O[f"{t}_Screen"], "mat": bpy.data.materials[f"MP_Screen_{side.capitalize()}"],
                   "socket_vesa": O[f"{t}_SOCKET_VESA"], "socket_conn": O[f"{t}_SOCKET_Connectors"], "socket_top": O[f"{t}_SOCKET_Top"],
                   "anchor": O[f"ANCHOR_{comp}_Screen"]}
        S["joints"][side] = {jn: O[f"AST_011_{side.capitalize()}_{jn}"] for jn in dsp.JOINTS}
    watch = [O[dsp.DISPLAYS[s][0]] for s in dsp.DISPLAYS] + [S[s]["panel"] for s in dsp.DISPLAYS] + [j for s in dsp.DISPLAYS for j in S["joints"][s].values()]
    ref0 = xf(watch)
    cam = O["CAM_MASTER"]
    for lay in ("dual_landscape", "reference_layout"):
        dsp.apply_layout(lay, S)
        bpy.context.view_layer.update()
        housing = {s: [o for o in S[s]["panel"].children if o.type == "MESH" and not o.name.endswith("_Screen")] for s in dsp.DISPLAYS}
        res = {}
        for s in dsp.DISPLAYS:
            img = S[s]["mat"].node_tree.nodes["MP_Screen_Content"].image
            cw, ch = S[s]["anchor"]["mp_content_size_m"]
            pct = env.proj_box(scene, cam, env.world_bbox(housing[s]))
            j7 = S["joints"][s]["J7_Rotate"].matrix_world
            gap = ((j7 @ Vector((0, dsp.ARM["d_h"], 0))) - S[s]["socket_vesa"].matrix_world.translation).length
            res[s] = {"uv_aspect_error": round(abs((img.size[0] / img.size[1]) / (cw / ch) - 1), 4), "in_frame_pct": [round(v, 2) for v in pct],
                      "vesa_gap_mm": round(gap * 1000, 3)}
        clip = dsp.intersects(housing["products"], housing["government"])
        ok = (not clip and all(v["uv_aspect_error"] < 0.015 and all(0 <= p <= 100 for p in v["in_frame_pct"]) and v["vesa_gap_mm"] < 1.0 for v in res.values()))
        chk(r3, f"{lay}: loads without clipping (panels clear, inside CAM_MASTER), UVs not stretched, arm seated", ok, {**res, "panels_intersect": clip})
    drift = max(abs(a - b) for n in ref0 for a, b in zip(ref0[n], xf([O[n]])[n]))
    chk(r3, "reference_layout restored after testing (display, panel and joint transforms identical)", drift < 1e-6 and scene["mp_layout"] == "reference_layout",
        round(drift, 9))
    r3["notes"].append("Physical cables (00.09) are fitted to reference_layout; dual_landscape needs the cable refit described in the brief's layout override.")
    r3["notes"].append("Layout tests use the 00.04 test cards (both orientations); the production content is portrait for Government.")


def r9(r):
    O = bpy.data.objects
    mouse = O["AST_010_Mouse"]
    src = mouse["mp_source"]
    asset, ver = Path(src).stem.rsplit("_", 1)
    parts0 = {o.name: o for o in mouse.children_recursive if o.type == "MESH"}
    p_xf, p_mat = xf(parts0.values()), mats(parts0.values())
    unrelated = [o for o in O if o.name not in parts0 and o != mouse]
    u_xf, u_mat = xf(unrelated), mats(unrelated)
    names_u = {o.name for o in unrelated}
    parts, n_old = sig.replace_asset("AST_010_Mouse", asset, ver, "AST_010")
    dev.finish_mouse(parts)                                # the component's own post-import step (00.07 pivots)
    bpy.context.view_layer.update()
    new = {o.name: o for o in O["AST_010_Mouse"].children_recursive if o.type == "MESH"}
    still = [O[n] for n in names_u if O.get(n) is not None]
    chk(r, f"mouse rebuilt from its saved source {src} ({n_old} meshes replaced)", len(new) == len(parts0) and set(new) == set(parts0),
        {"before": sorted(parts0), "after": sorted(new)})
    dpos = max((abs(a - b) for n in p_xf for a, b in zip(p_xf[n], xf([new[n]])[new[n].name])), default=0)
    chk(r, "rebuilt mouse parts land in the same place with the same materials", dpos < 1e-6 and mats(new.values()) == p_mat, round(dpos, 9))
    chk(r, "unrelated objects keep their positions and materials", len(still) == len(unrelated) and xf(still) == u_xf and mats(still) == u_mat,
        {"unrelated_objects": len(unrelated)})


# ================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--previews", required=True)
    a = ap.parse_args(pp.script_args())
    master = Path(a.master).resolve()
    prev = Path(a.previews).resolve()
    tag = master.stem.split("_")[-1]
    h0 = sha(master)
    t_open = time.time()
    bpy.ops.wm.open_mainfile(filepath=str(master))
    t_open = round(time.time() - t_open, 2)
    scene = bpy.context.scene
    r1()
    r2(scene)
    r4()
    r6(scene, prev, tag)
    r7(scene)
    # 8: reopen (this fresh process) + low-cost still + roots/route targets + performance
    r8 = req("8", "Saved master reopens; low-cost CAM_MASTER still reproduced; 17 roots and route targets re-checked; performance logged")
    cam = bpy.data.objects["CAM_MASTER"]
    prev.mkdir(parents=True, exist_ok=True)
    still = prev / f"P00-12_reopen_still_eevee_960x540_{tag}.png"
    _, dt = render_px(scene, cam, still, engine="BLENDER_EEVEE", samples=16)
    chk(r8, "reopened in a fresh Blender process and rendered a 960x540 EEVEE still (16 samples)", still.exists(), {"still": str(still.relative_to(ROOT)), "seconds": dt})
    roots = sorted(o["mp_ast_id"] for o in bpy.data.objects if "mp_ast_id" in o)
    man = json.loads((ROOT / "06_Master_Workstation/03_Connectivity/signal_manifest.json").read_text(encoding="utf-8"))
    targets = sorted({x["entry_transform"] for x in man["routes"]})
    chk(r8, "17 roots and every route entry target present after reopen", roots == sorted(EXPECT) and all(bpy.data.objects.get(t) for t in targets),
        {"roots": len(roots), "entry_targets": targets})
    tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    r8["performance"] = {"file_mb": round(master.stat().st_size / 1e6, 2), "open_seconds": t_open, "objects": len(bpy.data.objects),
                         "mesh_objects": sum(1 for o in bpy.data.objects if o.type == "MESH"), "mesh_datablocks": len(bpy.data.meshes),
                         "triangles": tris, "materials": len(bpy.data.materials), "still_960x540_eevee16_s": dt,
                         "gpu": "RTX 4050 6 GB (per CLAUDE.md); VRAM and memory peaks are not exposed to Python and are not logged"}
    # disposable copy: requirements 3, 5 and 9
    copy = master.with_name(master.stem + "_DISPOSABLE_TEST.blend")
    shutil.copy2(master, copy)
    r3 = req("3", "Both display layouts load without clipping or stretched material UVs; reference layout restored after testing")
    r5 = req("5", "Fan rotation, key press, knob rotation, independent display swap and cooler visibility in a disposable copy; correct pivots; master unchanged")
    r9_ = req("9", "Rebuild one component from its saved source; unrelated objects keep positions and materials")
    try:
        bpy.ops.wm.open_mainfile(filepath=str(copy))
        r3_r5(bpy.context.scene, r3, r5)
        bpy.ops.wm.open_mainfile(filepath=str(copy))
        r9(r9_)
    finally:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for p in (copy, copy.with_suffix(".blend1")):
            if p.exists():
                p.unlink()
    h1 = sha(master)
    chk(r5, "master file unchanged by every test (SHA-256 before = after); disposable copy deleted", h0 == h1 and not copy.exists(), h0[:16])
    out = []
    for rid in sorted(REQ, key=int):
        rr = REQ[rid]
        res = [c["result"] for c in rr["checks"]]
        rr["status"] = "FAIL" if "FAIL" in res else ("UNVERIFIED" if "UNVERIFIED" in res else "PASS")
        out.append(rr)
    verdict = "READY FOR REVIEW" if all(x["status"] == "PASS" for x in out) else "PARTIAL"
    rep = {"master": str(master.relative_to(ROOT)), "sha256": h0, "validated": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "process": "fresh Blender process (blender -b --factory-startup)", "verdict": verdict, "requirements": out}
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    for x in out:
        print("REQ", x["id"], x["status"], x["title"])
        for c in x["checks"]:
            if c["result"] != "PASS":
                print("   ", c["result"], c["check"], json.dumps(c["value"], default=str)[:600])
    print("VERDICT", verdict)


if __name__ == "__main__":
    main()
