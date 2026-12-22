"""Phase 00.03: build the environment assets with Sculta (via the Goal Planner MCP gateway) and preview each one
with Jolteon (CPU). Parameters are derived once from the fitted CAM_MASTER and the 00.02 placements and saved as
JSON next to each asset; the generated .sculta source is saved in the asset's 02_Sculta/Scripts folder.

Assets: ENV-001 desk (AST-012), ENV-002 mat (AST-013), ENV-003 floor, ENV-005 wall + slats (AST-015),
CON-006 cable tray (AST-017). The wall sign (AST-014, ENV-007) is built in Blender from the project logo SVG.

usage: python build_environment.py [--version 1] [--only ENV-001,...]
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "production" / "tools"))
from gp_client import Planner  # noqa: E402

LAYOUT = ROOT / "06_Master_Workstation" / "01_Layout"
ASSETS = {
    "ENV-001": ROOT / "03_Asset_Library/01_Environment/ENV-001_Desk",
    "ENV-002": ROOT / "03_Asset_Library/01_Environment/ENV-002_Desk_Mat",
    "ENV-003": ROOT / "03_Asset_Library/01_Environment/ENV-003_Floor",
    "ENV-005": ROOT / "03_Asset_Library/01_Environment/ENV-005_Walls",
    "CON-006": ROOT / "03_Asset_Library/07_Connectivity/CON-006_Cable_Management",
}
ASPECT, SENSOR, DESK_TOP = 16 / 9, 36.0, 0.75


class Cam:
    def __init__(self, c):
        self.x, self.y, self.z = c["location_m"]
        self.lens, self.sy = c["lens_mm"], c["shift_y"]

    def k(self, y0):
        return (y0 - self.y) * SENSOR / self.lens

    def on_plane_y(self, u, v, y0):
        k = self.k(y0)
        return (self.x + (u / 100 - 0.5) * k, y0, self.z + ((0.5 - v / 100) / ASPECT + self.sy) * k)

    def on_plane_z(self, u, v, z0):
        t = ((0.5 - v / 100) / ASPECT + self.sy) * SENSOR / self.lens
        depth = (z0 - self.z) / t
        return (self.x + (u / 100 - 0.5) * depth * SENSOR / self.lens, self.y + depth, z0)


def params():
    fit = json.loads((LAYOUT / "camera_fit_desk095.json").read_text(encoding="utf-8"))
    cam = Cam(fit["camera"])
    dev = fit["devices"]
    D, W = fit["desk"]["depth_m"], fit["desk"]["width_m"]
    back = D / 2
    p = {"_source": "06_Master_Workstation/01_Layout/camera_fit_desk095.json", "units": "m (Sculta scripts use mm)"}

    # wall (local origin: floor, x=0, on the wall surface plane; room side is -Y)
    wall_surface_y = 0.56
    felt_t, slat_d, slat_w, pitch = 0.012, 0.021, 0.027, 0.044     # pitch measured: 29 px at slat depth = 43.9 mm
    slat_front_y = wall_surface_y - felt_t - slat_d
    xl = cam.on_plane_y(27.8, 50, slat_front_y)[0]                 # slat fields end at 27.8% / 72.2% (measured)
    xr = cam.on_plane_y(72.2, 50, slat_front_y)[0]
    p["wall"] = {"root_world": [0.0, wall_surface_y, 0.0], "height": 2.80, "extent_x": 2.70, "felt_t": felt_t,
                 "slat_d": slat_d, "slat_w": slat_w, "pitch": pitch, "slat_front_y_world": round(slat_front_y, 4),
                 "centre_x0": round(xl, 4), "centre_x1": round(xr, 4), "centre_width": round(xr - xl, 4),
                 "source": "slat pitch and clear-centre edges measured on 00_master.webp"}

    # desk (local = world: origin on the floor below the desk centre)
    clamp = cam.on_plane_z(40.2, 75.5, DESK_TOP)
    p["desk"] = {"width": W, "depth": D, "top_z": DESK_TOP, "top_t": 0.040, "bevel": 0.002,
                 "fascia": {"width": W - 0.10, "height": 0.07, "t": 0.018, "setback": 0.025},
                 "rails_y": 0.20, "leg_x": W / 2 - 0.12,
                 "rear_slots": [{"x": 0.56, "w": 0.32, "d": 0.05}, {"x": -0.76, "w": 0.32, "d": 0.05}],
                 "slot_inset": 0.045, "arm_clamp_x": round(clamp[0], 4),
                 "arm_clamp_zone": {"x": round(clamp[0], 4), "half_w": 0.08, "jaw_depth": 0.05}}

    # mat (local origin: bottom centre). Front corners measured at (18.4%, 93.3%) and (80.2%, 93.3%) on the desk
    zt = DESK_TOP
    fl, fr = cam.on_plane_z(18.4, 93.3, zt), cam.on_plane_z(80.2, 93.3, zt)
    input_backs = [dev[k]["center_m"][1] + dev[k]["dims_m"][1] / 2 for k in ("keyboard", "codex", "mouse")]
    mat_back = max(input_backs) + 0.07                              # visible border behind the input devices
    mat_w = fr[0] - fl[0]
    mat_d = mat_back - fl[1]
    p["mat"] = {"width": round(mat_w, 4), "depth": round(mat_d, 4), "t": 0.003, "corner_r": 0.015,
                "stitch_inset": 0.004, "stitch_r": 0.0012,
                "root_world": [round((fl[0] + fr[0]) / 2, 4), round(fl[1] + mat_d / 2, 4), DESK_TOP],
                "source": "front edge measured; back edge hidden in the reference -> 70 mm behind the input devices (assumption)"}

    # cable tray under the rear edge, clear of the rails and the arm clamp jaw
    p["tray"] = {"length": 1.40, "width": 0.14, "height": 0.11, "wall_t": 0.005,
                 "root_world": [0.0, round(back - 0.065 - 0.07, 4), 0.57],
                 "bracket_to_z": DESK_TOP - 0.040,
                 "clearance_note": "tray back face 15 mm in front of the arm clamp jaw (jaw depth 50 mm from the back edge)"}

    p["floor"] = {"width": 6.0, "depth": 4.0, "t": 0.02}

    # sign (built in Blender): SVG mapped by measured image extents onto the letter-front plane
    letter_front_y = slat_front_y - 0.010 - 0.020                  # 20 mm deep letters standing 10 mm off the panel
    k = cam.k(letter_front_y)
    x0 = cam.on_plane_y(36.87, 7.64, letter_front_y)
    x1 = cam.on_plane_y(63.38, 7.64, letter_front_y)
    s = (x1[0] - x0[0]) / 920.0
    p["sign"] = {"svg": "02_Visual_References/01_Art_Direction/Branding/mindpros-logo.svg", "svg_viewbox": [920, 340.2],
                 "scale_m_per_unit": round(s, 7), "svg_origin_world": [round(x0[0], 4), round(letter_front_y, 4), round(x0[2], 4)],
                 "letter_depth": 0.020, "standoff": 0.010, "panel_front_y": round(slat_front_y, 4),
                 "rule": {"x0_svg": 247.0, "x1_svg": 920.0, "y_svg": 302.0, "h_svg": 3.4, "depth": 0.004},
                 "tagline": {"text": "THE PROFESSIONAL MINDS", "x0_svg": 247.0, "x1_svg": 920.0, "cap_top_svg": 312.0,
                             "baseline_svg": 349.0, "depth": 0.005,
                             "font": "C:/Windows/Fonts/GOTHICB.TTF (Century Gothic Bold, packed into the .blend)"},
                 "source": "measured on 00_master.webp: wordmark 36.87-63.38%, horn top 7.64%, rule 23.1%, tagline 44.0-63.2% x, 23.6-25.5% y"}
    p["camera"] = fit["camera"]
    return p


def mm(v):
    return round(v * 1000, 2)


def rrect(w, d, r, inset, z, segs=6):
    """Closed rounded-rectangle polyline (mm) for tube()."""
    hw, hd, rr = w / 2 - inset, d / 2 - inset, max(r - inset, 0.001)
    pts = []
    for cx, cy, a0 in ((hw - rr, hd - rr, 0), (-hw + rr, hd - rr, 90), (-hw + rr, -hd + rr, 180), (hw - rr, -hd + rr, 270)):
        for i in range(segs + 1):
            a = math.radians(a0 + 90 * i / segs)
            pts.append((mm(cx + rr * math.cos(a)), mm(cy + rr * math.sin(a)), mm(z)))
    pts.append(pts[0])
    return pts


def sculta_code(asset, p):
    if asset == "ENV-001":
        d = p["desk"]
        tz = mm(d["top_z"])
        slot_y = mm(d["depth"] / 2 - d["slot_inset"] - 0.025)
        cuts = " ".join(f"| cut(_slot, at=({mm(s['x'])},{slot_y},{tz - 20}))" for s in d["rear_slots"])
        f = d["fascia"]
        fy = mm(-d["depth"] / 2 + f["setback"] + f["t"] / 2)
        rails = "\n".join(f"desk_rail_{n} = box({mm(2 * d['leg_x'] - 0.070)},40,30) | align_z0({tz - 40 - 30}) | move(0,{mm(sy * d['rails_y'])},0) | mat(\"MP_Black_Anodized\",color=(0.018,0.018,0.02),metallic=0.7,roughness=0.4) | group(\"SRC_ENV001/frame\")"
                          for n, sy in (("front", -1), ("rear", 1)))
        legs = "\n".join(
            f"desk_leg_{n} = box(70,70,{tz - 40 - 30 - 30}) | align_z0(30) | move({mm(sx * d['leg_x'])},0,0) | mat(\"MP_Black_Anodized\",color=(0.018,0.018,0.02),metallic=0.7,roughness=0.4) | group(\"SRC_ENV001/frame\")\n"
            f"desk_foot_{n} = box(80,{mm(d['depth'] - 0.15)},30) | align_z0(0) | bevel(top_rim,4,segs=2) | move({mm(sx * d['leg_x'])},0,0) | mat(\"MP_Black_Anodized\",color=(0.018,0.018,0.02),metallic=0.7,roughness=0.4) | group(\"SRC_ENV001/frame\")\n"
            f"desk_head_{n} = box(70,{mm(d['depth'] - 0.20)},30) | align_z0({tz - 40 - 30}) | move({mm(sx * d['leg_x'])},0,0) | mat(\"MP_Black_Anodized\",color=(0.018,0.018,0.02),metallic=0.7,roughness=0.4) | group(\"SRC_ENV001/frame\")"
            for n, sx in (("left", -1), ("right", 1)))
        return f"""units("mm")
# ENV-001 / AST-012 desk. Local origin = world origin (floor, below the desk centre). Generated by build_environment.py
_slot = box({mm(d['rear_slots'][0]['w'])},{mm(d['rear_slots'][0]['d'])},80) | bevel(vertical,24,segs=6)
desk_top = box({mm(d['width'])},{mm(d['depth'])},{mm(d['top_t'])}) | align_z0({tz - mm(d['top_t'])}) | bevel(all,{mm(d['bevel'])},segs=2) {cuts} | mat("MP_Graphite_Matte",color=(0.035,0.036,0.04),roughness=0.55) | group("SRC_ENV001/top")
desk_fascia = box({mm(f['width'])},{mm(f['t'])},{mm(f['height'])}) | align_z0({tz - mm(d['top_t']) - mm(f['height'])}) | move(0,{fy},0) | bevel(all,1.5,segs=1) | mat("MP_Fascia_Dark",color=(0.012,0.012,0.014),roughness=0.5) | group("SRC_ENV001/top")
{rails}
{legs}
"""
    if asset == "ENV-002":
        m = p["mat"]
        stitch = rrect(m["width"], m["depth"], m["corner_r"], m["stitch_inset"], m["t"] - 0.0006)
        return f"""units("mm")
# ENV-002 / AST-013 desk mat. Local origin = bottom centre. Woven normal detail is a Blender material (procedural).
mat_body = box({mm(m['width'])},{mm(m['depth'])},{mm(m['t'])}) | align_z0(0) | bevel(vertical,{mm(m['corner_r'])},segs=8) | mat("MP_Woven_Textile",color=(0.02,0.02,0.022),roughness=0.85) | group("SRC_ENV002/mat")
mat_stitch = tube({stitch}, r={mm(m['stitch_r'])}) | mat("MP_Stitch_Thread",color=(0.05,0.05,0.055),roughness=0.8) | group("SRC_ENV002/mat")
"""
    if asset == "ENV-003":
        f = p["floor"]
        return f"""units("mm")
# ENV-003 floor. Local origin = world origin. Top surface at Z=0.
floor_slab = box({mm(f['width'])},{mm(f['depth'])},{mm(f['t'])}) | align_z0({-mm(f['t'])}) | mat("MP_Floor_Dark",color=(0.03,0.03,0.032),roughness=0.7) | group("SRC_ENV003/floor")
"""
    if asset == "ENV-005":
        w = p["wall"]
        H, ex = mm(w["height"]), mm(w["extent_x"])
        x0, x1 = mm(w["centre_x0"]), mm(w["centre_x1"])
        pitch, sw = mm(w["pitch"]), mm(w["slat_w"])
        felt_t, sd = mm(w["felt_t"]), mm(w["slat_d"])
        yc_slat = -(felt_t + sd / 2)
        yc_felt = -felt_t / 2
        nl = int((x0 + ex) // pitch)
        nr = int((ex - x1) // pitch)
        left = [(round(x0 - (i + 0.5) * pitch, 2), yc_slat, 0) for i in range(nl)]
        right = [(round(x1 + (i + 0.5) * pitch, 2), yc_slat, 0) for i in range(nr)]
        return f"""units("mm")
# ENV-005 / AST-015 wall: drywall, felt backing, instanced acoustic slats, clear charcoal centre panel.
# Local origin = floor, x=0, on the wall surface plane; the room is on -Y.
wall_surface = box({2 * ex + 400},100,{H + 200}) | align_z0(0) | move(0,50,0) | mat("MP_Wall_Charcoal",color=(0.03,0.03,0.034),roughness=0.8) | group("SRC_ENV005/structure")
wall_felt_left = box({ex + x0},{felt_t},{H}) | align_z0(0) | move({(-ex + x0) / 2},{yc_felt},0) | mat("MP_Felt_Black",color=(0.012,0.012,0.013),roughness=0.95) | group("SRC_ENV005/slats_left")
wall_felt_right = box({ex - x1},{felt_t},{H}) | align_z0(0) | move({(ex + x1) / 2},{yc_felt},0) | mat("MP_Felt_Black",color=(0.012,0.012,0.013),roughness=0.95) | group("SRC_ENV005/slats_right")
wall_centre_panel = box({x1 - x0},{felt_t + sd},{H}) | align_z0(0) | move({(x0 + x1) / 2},{-(felt_t + sd) / 2},0) | bevel(vertical,1.5,segs=1) | mat("MP_Panel_Charcoal",color=(0.04,0.04,0.045),roughness=0.6) | group("SRC_ENV005/centre")
_slat = box({sw},{sd},{H}) | align_z0(0) | bevel(vertical,1,segs=1) | mat("MP_Slat_Black_Wood",color=(0.015,0.014,0.014),roughness=0.55)
inst(_slat, at={json.dumps(left)}, group="SRC_ENV005/slats_left", name="slat_l")
inst(_slat, at={json.dumps(right)}, group="SRC_ENV005/slats_right", name="slat_r")
"""
    if asset == "CON-006":
        t = p["tray"]
        h = mm(t["height"])
        br = mm(t["bracket_to_z"] - t["root_world"][2]) - h
        return f"""units("mm")
# CON-006 / AST-017 under-desk cable tray. Local origin = tray bottom centre (root placed under the rear edge).
tray_body = box({mm(t['length'])},{mm(t['width'])},{h}) | shell({mm(t['wall_t'])},open_top=true) | align_z0(0) | mat("MP_Black_Steel",color=(0.02,0.02,0.022),metallic=0.6,roughness=0.45) | group("SRC_CON006/tray")
tray_bracket_l = box(40,{mm(t['width'])},{br}) | align_z0({h}) | move(-500,0,0) | mat("MP_Black_Steel",color=(0.02,0.02,0.022),metallic=0.6,roughness=0.45) | group("SRC_CON006/tray")
tray_bracket_r = box(40,{mm(t['width'])},{br}) | align_z0({h}) | move(500,0,0) | mat("MP_Black_Steel",color=(0.02,0.02,0.022),metallic=0.6,roughness=0.45) | group("SRC_CON006/tray")
"""
    raise KeyError(asset)


def jolt_code(glb, size=(960, 540), az=-35, el=25):
    return (f'import("{glb.as_posix()}", as="a") | hero()\n'
            f'env(studio_soft)\n'
            f'camera(lens=40) | frame(a, fill=0.8, az={az}, el={el})\n'
            f'render(engine=fast, res=({size[0]},{size[1]}))')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    v = f"v{a.version:03d}"
    p = params()
    (LAYOUT / "environment_params.json").write_text(json.dumps(p, indent=1), encoding="utf-8")
    todo = [x for x in ASSETS if not a.only or x in a.only.split(",")]
    results = {}
    with Planner() as gp:
        for asset in todo:
            base = ASSETS[asset]
            code = sculta_code(asset, p)
            src = base / "02_Sculta" / "Scripts" / f"{asset}_{v}.sculta"
            glb = base / "02_Sculta" / "Exports" / f"{asset}_{v}.glb"
            png = base / "08_Previews" / "Geometry" / f"{asset}_{v}_sculta.png"
            jpng = base / "08_Previews" / "Jolteon" / f"{asset}_{v}_jolteon_cpu.png"
            for f in (src, glb, png, jpng):
                f.parent.mkdir(parents=True, exist_ok=True)
            if glb.exists():
                print(f"{asset}: {glb.name} exists, kept (never overwritten)")
                results[asset] = {"glb": str(glb), "status": "KEPT"}
                continue
            src.write_text(code, encoding="utf-8")
            (base / "02_Sculta" / "Parameters" / f"{asset}_{v}.json").write_text(json.dumps(p, indent=1), encoding="utf-8")
            ok, body = gp.achieve({"goals": ["g"], "products": {"g": {"engine": "sculta", "calls": [
                {"tool": "eval", "args": {"code": code, "scene": True, "out": [glb.as_posix(), png.as_posix()], "view": "iso", "size": 640}},
                {"tool": "inspect", "args": {"lint": True}}]}}})
            text = body["products"]["g"].get("text", "") if isinstance(body, dict) and "products" in body else str(body)
            if not ok or not glb.exists():
                print(f"{asset}: SCULTA FAILED\n{text}")
                results[asset] = {"status": "FAILED", "detail": text}
                continue
            ok2, body2 = gp.achieve({"goals": ["j"], "products": {"j": {"engine": "jolteon", "calls": [
                {"tool": "eval", "args": {"code": jolt_code(glb)}},
                {"tool": "export", "args": {"path": jpng.as_posix()}},
                {"tool": "inspect", "args": {}}]}}})
            jtext = body2["products"]["j"].get("text", "") if isinstance(body2, dict) and "products" in body2 else str(body2)
            results[asset] = {"status": "OK", "glb": str(glb.relative_to(ROOT)), "source": str(src.relative_to(ROOT)),
                              "sculta_preview": str(png.relative_to(ROOT)), "jolteon_preview": str(jpng.relative_to(ROOT)) if jpng.exists() else None,
                              "lint": text.strip().splitlines()[:6], "jolteon": jtext.strip().splitlines()[:2], "bytes": glb.stat().st_size}
            print(f"{asset}: OK {glb.stat().st_size} B | {' / '.join(results[asset]['lint'][:2])} | jolteon: {results[asset]['jolteon'][:1]}")
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-03_sculta_build_{v}.json"
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
