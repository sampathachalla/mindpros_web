"""Phase 00.04: dual monitor assembly sources.

1. Panel model DSP-001 (one reusable housing for AST-005 Products and AST-007 Government): silver edge, fine black
   bezel, separate back shell with VESA 100 recess, rear lighting ring, connector panel and ports, small bottom tab.
   The active display plane is NOT modelled here: Blender builds it as a separate quad with clean 0-1 UVs.
2. Dual arm DSP-003 (AST-011): desk clamp (top plate, spine, jaw, screw, pad), base hub, central pole and, per side,
   shoulder swivel, gas arm, cable guides, elbow, head link, tilt knuckle and block, VESA plate. Every moving part
   carries its hinge as its pivot, in a straight rest pose (all joints at zero).
3. Arm solver: fixed link lengths; for each layout it finds the joint angles that seat each VESA plate on its panel.
   Both layouts are written to 06_Master_Workstation/01_Layout/display_params.json and applied by Blender.

All panel dimensions are estimates (no manufacturer drawing in the project): outer 714 x 408 mm, active area
700 x 394 mm (brief), depth 32 mm. Arm link lengths are chosen to reach both layouts; they are not a product spec.

usage: python build_displays.py [--version 1] [--only DSP-001,DSP-003] [--params-only]
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "production" / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gp_client import Planner  # noqa: E402
from build_environment import jolt_code  # noqa: E402

LAYOUT = ROOT / "06_Master_Workstation" / "01_Layout"
ASSETS = {
    "DSP-001": ROOT / "03_Asset_Library/05_Displays/DSP-001_Samsung_Odyssey_G8_G80SD",
    "DSP-003": ROOT / "03_Asset_Library/05_Displays/DSP-003_Monitor_Arms",
}
SILVER = 'mat("MP_Display_Silver_Edge",color=(0.62,0.63,0.66),metallic=0.9,roughness=0.3)'
BEZEL = 'mat("MP_Display_Bezel_Black",color=(0.012,0.012,0.014),roughness=0.35)'
BACK = 'mat("MP_Display_Back_Shell",color=(0.36,0.37,0.39),metallic=0.6,roughness=0.4)'
RING = 'mat("MP_Display_Rear_Ring",color=(0.80,0.82,0.85),roughness=0.3)'
PORT = 'mat("MP_Connector_Black",color=(0.015,0.015,0.017),roughness=0.6)'
ARM = 'mat("MP_Arm_Black",color=(0.02,0.02,0.022),metallic=0.3,roughness=0.45)'
JOINT = 'mat("MP_Arm_Joint_Dark",color=(0.035,0.035,0.038),metallic=0.6,roughness=0.35)'
CLAMP = 'mat("MP_Clamp_Steel",color=(0.03,0.03,0.032),metallic=0.7,roughness=0.4)'
PAD = 'mat("MP_Rubber_Pad",color=(0.01,0.01,0.01),roughness=0.9)'
SIDES = ("government", "products")


def mm(v):
    return round(v * 1000.0, 2)


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def yaw_of(vx, vy):
    """Blender Z rotation that turns local +Y onto (vx, vy)."""
    return math.atan2(-vx, vy)


def params():
    dev = json.loads((LAYOUT / "device_positions.json").read_text(encoding="utf-8"))["devices"]
    env = json.loads((LAYOUT / "environment_params.json").read_text(encoding="utf-8"))
    d = env["desk"]
    panel = {"outer_w": 0.714, "outer_h": 0.408, "active_w": 0.700, "active_h": 0.394, "front_y": -0.015,
             "screen_y": -0.0149, "body_back_y": -0.003, "back_y": 0.017, "vesa_floor_y": 0.012, "vesa": 0.100,
             "connector_socket": [0.0, 0.007, -0.150], "top_socket": [0.0, -0.005, 0.204],
             "content_px_landscape": [3840, 2160],
             "status": "estimate: outer 714 x 408 x 32 mm, active 700 x 394 mm (brief); no manufacturer drawing"}
    back = d["depth"] / 2
    arm = {"root_world": [d["arm_clamp_zone"]["x"], round(back - 0.06, 4), d["top_z"]],
           "desk_back_local_y": 0.06, "desk_t": d["top_t"],
           "L": 0.45, "o": 0.035, "h": 0.12, "d_h": 0.05, "shoulder_z": {"government": 0.100, "products": 0.100},
           "shoulder_x": {"government": -0.038, "products": 0.038},
           "note": "o = lift hinge offset from the pole axis; two shoulders side by side, 76 mm apart, so the arms rise from the base in a V (04_displays.webp)",
           "status": "link lengths chosen to reach reference_layout and dual_landscape (not a product specification)"}
    pr, gv = dev["products"], dev["government"]
    ref = {"products": {"center": pr["center_m"], "yaw_deg": pr["yaw_deg"], "roll_deg": 0.0},
           "government": {"center": gv["center_m"], "yaw_deg": gv["yaw_deg"], "roll_deg": 90.0}}
    # dual_landscape: Government turned landscape, same yaw and depth, tops level with Products, moved left until it
    # clears Products by at least 30 mm in x AND by 0.5 % of the frame width in CAM_MASTER (no visual overlap)
    W, H = panel["outer_w"], panel["outer_h"]
    cam = json.loads((LAYOUT / "camera_fit_desk095.json").read_text(encoding="utf-8"))["camera"]
    cx, cy = cam["location_m"][0], cam["location_m"][1]
    k = cam["lens_mm"] / cam["sensor_mm"]

    def corners(c, yaw_deg, roll_deg):
        yw, rl = math.radians(yaw_deg), math.radians(roll_deg)
        pts = []
        for lx in (-W / 2, W / 2):
            for lz in (-H / 2, H / 2):
                for ly in (panel["front_y"], panel["back_y"]):
                    xr = lx * math.cos(rl) + lz * math.sin(rl)   # Ry(roll) in the panel frame (x, z plane)
                    pts.append((c[0] + xr * math.cos(yw) - ly * math.sin(yw), c[1] + xr * math.sin(yw) + ly * math.cos(yw)))
        return pts

    def u(p):
        return 0.5 + k * (p[0] - cx) / (p[1] - cy)

    pc = corners(pr["center_m"], pr["yaw_deg"], 0)
    p_min_x, p_min_u = min(p[0] for p in pc), min(u(p) for p in pc)
    # the angled landscape panel swings its right end back toward the arm run (y = arm root): bring it forward so
    # its rear corner stays 40 mm in front of the arm root line
    back_off = max(p[1] for p in corners([0, 0, 0], gv["yaw_deg"], 0))
    g0 = [gv["center_m"][0], min(gv["center_m"][1], round(arm["root_world"][1] - 0.04 - back_off, 4)), pr["center_m"][2]]
    lo, hi = -1.5, 0.0
    for _ in range(60):                                   # largest x (closest to Products) that satisfies both gaps
        mid = (lo + hi) / 2
        gc = corners([mid, g0[1], g0[2]], gv["yaw_deg"], 0)
        ok = max(p[0] for p in gc) <= p_min_x - 0.03 and max(u(p) for p in gc) <= p_min_u - 0.005
        lo, hi = (mid, hi) if ok else (lo, mid)
    gx = lo
    dual = {"products": dict(ref["products"]),
            "government": {"center": [round(gx, 4), g0[1], g0[2]], "yaw_deg": gv["yaw_deg"], "roll_deg": 0.0}}
    layouts = {"reference_layout": ref, "dual_landscape": dual}
    for name, lay in layouts.items():
        lay["arm"] = {s: solve_side(s, lay[s], panel, arm) for s in SIDES}
    return {"panel": panel, "arm": arm, "layouts": layouts, "default_layout": "reference_layout",
            "source": "device_positions.json (00.02 fit) + environment_params.json (00.03)"}


def solve_side(side, lay, panel, arm):
    """Seat the VESA plate of one arm on its panel. Returns joint angles (radians) in the arm-root frame."""
    rx, ry, rz = arm["root_world"]
    yaw = math.radians(lay["yaw_deg"])
    nb = (-math.sin(yaw), math.cos(yaw))                  # panel back normal (world, horizontal)
    c = lay["center"]
    vesa = (c[0] + nb[0] * panel["vesa_floor_y"], c[1] + nb[1] * panel["vesa_floor_y"], c[2])
    T = (vesa[0] + nb[0] * arm["d_h"] - rx, vesa[1] + nb[1] * arm["d_h"] - ry, vesa[2] - rz)   # tilt point, root frame
    S = (arm["shoulder_x"][side], 0.0, arm["shoulder_z"][side])
    L, h, o = arm["L"], arm["h"], arm["o"]
    dz = T[2] - S[2]
    out = {"T_local": [round(v, 5) for v in T], "S_local": list(S)}
    if abs(dz) >= L:
        out["reach_ok"] = False
        return out
    a = o + math.sqrt(L * L - dz * dz)                    # horizontal reach: hinge offset + gas arm
    dx, dy = T[0] - S[0], T[1] - S[1]
    D = math.hypot(dx, dy)
    if not (abs(a - h) <= D <= a + h):
        out.update(reach_ok=False, D=D, a=a)
        return out
    # circle(S, a) and circle(T, h): elbow E, choose the solution farther from the camera (larger y)
    t = (a * a - h * h + D * D) / (2 * D)
    k = math.sqrt(max(0.0, a * a - t * t))
    ux, uy = dx / D, dy / D
    cands = [(S[0] + ux * t - uy * k * sgn, S[1] + uy * t + ux * k * sgn) for sgn in (1, -1)]
    E = max(cands, key=lambda p: p[1])
    y1 = yaw_of(E[0] - S[0], E[1] - S[1])
    elev = math.atan2(dz, a - o)
    y2 = yaw_of(T[0] - E[0], T[1] - E[1])
    yplate = yaw + math.pi                                # plate frame +Y points at the panel (-normal)
    out.update(reach_ok=True, D=round(D, 5), a=round(a, 5), E_local=[round(E[0], 5), round(E[1], 5), round(T[2], 5)],
               joints={"J1_Swivel": round(wrap(y1), 6), "J2_Lift": round(elev, 6), "J3_Head_Level": round(-elev, 6),
                       "J4_Head_Swivel": round(wrap(y2 - y1), 6), "J5_Pan": round(wrap(yplate - y2), 6),
                       "J6_Tilt": 0.0, "J7_Rotate": round(-math.radians(lay["roll_deg"]), 6)})
    return out


def dsp001_code(p):
    holes = "[(-50,10,-50),(50,10,-50),(-50,10,50),(50,10,50)]"
    ports = "[(-70,7,-144.5),(-40,7,-144.5),(-10,7,-144.5),(20,7,-144.5),(55,7,-144.5)]"
    g = 'group("SRC_DSP001/housing")'
    return f"""units("mm")
# DSP-001 panel housing (estimate). Local frame: centre of the panel, -Y = viewing side, +Z = up (landscape).
# Front rim face y=-15; bezel face y=-14.6; screen plane (Blender) y=-14.9; slim body to y=-3; back shell to y=+17.
dsp_housing_edge = box(714,12,408) | bevel(all,1.5,segs=2) | cut(box(710,6,404), at=(0,-6,0)) | move(0,-9,0) | {SILVER} | {g}
dsp_bezel = box(710,2.6,404) | move(0,-13.3,0) | {BEZEL} | {g}
dsp_back_shell = box(520,20,300) | bevel(all,10,segs=3) | cut(box(120,10,120), at=(0,10,0)) | cut(cyl(2.6,20,axis=y), at={holes}) | cut(box(200,16,14), at=(0,0,-150)) | move(0,7,0) | {BACK} | {g}
dsp_rear_ring = pipe(115,105,3) | rot(90,0,0) | align(y,min,17) | {RING} | {g}
dsp_connector_ports = box(14,6,3, at={ports}) | {PORT} | {g}
dsp_chin_tab = box(90,8,9) | bevel(all,1.5,segs=1) | move(0,-11,-208.5) | {BEZEL} | {g}
"""


def dsp003_code(p):
    a = p["arm"]
    L, h, dh, o = mm(a["L"]), mm(a["h"]), mm(a["d_h"]), mm(a["o"])
    pole_top = mm(max(a["shoulder_z"].values())) + 25
    s = ['units("mm")',
         "# DSP-003 dual arm, arm-root frame (origin on the desk top, 60 mm in front of the back edge). Rest pose: all joints 0.",
         f'arm_base_plate = box(150,120,10) | bevel(top_rim,3,segs=2) | align_z0(0) | {ARM} | group("SRC_DSP003/base")',
         f'arm_base_hub = box(110,90,55) | bevel(all,12,segs=3) | align_z0(10) | move(0,-10,0) | {ARM} | group("SRC_DSP003/base")',
         f'arm_pole = cyl(19,{pole_top - 10}) | align_z0(10) | {JOINT} | group("SRC_DSP003/base")',
         f'arm_clamp_spine = box(60,16,74) | align_z0(-64) | move(0,68,0) | {CLAMP} | group("SRC_DSP003/clamp")',
         f'arm_clamp_jaw = box(60,66,12) | align_z0(-64) | move(0,43,0) | {CLAMP} | group("SRC_DSP003/clamp")',
         f'arm_clamp_screw = cyl(6,12) | align_z0(-56) | move(0,35,0) | {CLAMP} | group("SRC_DSP003/clamp")',
         f'arm_clamp_knob = cyl(15,12) | align_z0(-76) | move(0,35,0) | {CLAMP} | group("SRC_DSP003/clamp")',
         f'arm_clamp_pad = cyl(18,4) | align_z0(-44) | move(0,35,0) | {PAD} | group("SRC_DSP003/clamp")']
    for side in SIDES:
        z = mm(a["shoulder_z"][side])
        G = f"SRC_DSP003/{side}"
        e, t = o + L, o + L + h                           # elbow and tilt hinge distance from the pole axis
        s += [f"# {side}: J1 swivel at (0,0,{z}); J2 lift hinge at (0,{o},{z}); J3/J4 elbow at (0,{e},{z}); J5-J7 pan/tilt/rotate at (0,{t},{z})",
              f'arm_{side}_shoulder = pipe(27,19.5,26) | align_z0({z - 13}) | {JOINT} | group("{G}/swivel") | pivot((0,0,{z}))',
              f'arm_{side}_lug = box(34,{o + 12 - 18},26) | move(0,{(18 + o + 12) / 2},{z}) | {JOINT} | group("{G}/swivel") | pivot((0,0,{z}))',
              f'arm_{side}_hinge_pin = cyl(13,50,axis=x) | move(0,{o},{z}) | {JOINT} | group("{G}/swivel") | pivot((0,0,{z}))',
              f'arm_{side}_body = box(44,{L - 32},30) | bevel(all,8,segs=2) | move(0,{o + 12 + (L - 32) / 2},{z}) | {ARM} | group("{G}/lift") | pivot((0,{o},{z}))',
              f'arm_{side}_guides = box(26,14,8, at=[(0,{round(o + 0.35 * L, 2)},{z - 19}),(0,{round(o + 0.7 * L, 2)},{z - 19})]) | {JOINT} | group("{G}/lift") | pivot((0,{o},{z}))',
              f'arm_{side}_elbow = cyl(17,44) | align_z0({z - 22}) | move(0,{e},0) | {JOINT} | group("{G}/head") | pivot((0,{e},{z}))',
              f'arm_{side}_head_link = box(30,{h - 34},24) | bevel(all,5,segs=1) | move(0,{e + h / 2},{z}) | {ARM} | group("{G}/head") | pivot((0,{e},{z}))',
              f'arm_{side}_tilt_knuckle = cyl(16,40) | align_z0({z - 20}) | move(0,{t},0) | {JOINT} | group("{G}/tilt") | pivot((0,{t},{z}))',
              f'arm_{side}_tilt_block = box(46,{dh - 22},46) | bevel(all,4,segs=1) | move(0,{t + 16 + (dh - 22) / 2},{z}) | {ARM} | group("{G}/tilt") | pivot((0,{t},{z}))',
              f'arm_{side}_vesa_plate = box(115,6,115) | bevel(vertical,6,segs=2) | cut(cyl(2.7,12,axis=y), at=[(-50,0,-50),(50,0,-50),(-50,0,50),(50,0,50)]) | move(0,{t + dh - 3},{z}) | {ARM} | group("{G}/plate") | pivot((0,{t},{z}))']
    return "\n".join(s) + "\n"


CODE = {"DSP-001": dsp001_code, "DSP-003": dsp003_code}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="")
    ap.add_argument("--params-only", action="store_true")
    a = ap.parse_args()
    v = f"v{a.version:03d}"
    p = params()
    (LAYOUT / "display_params.json").write_text(json.dumps(p, indent=1), encoding="utf-8")
    for name, lay in p["layouts"].items():
        print(name, {s: (lay["arm"][s]["reach_ok"], lay["arm"][s].get("D"), lay["arm"][s].get("a")) for s in SIDES}, "gov centre", lay["government"]["center"])
    if a.params_only:
        return 0
    todo = [x for x in ASSETS if not a.only or x in a.only.split(",")]
    results = {}
    with Planner() as gp:
        for asset in todo:
            base = ASSETS[asset]
            code = CODE[asset](p)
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
            (base / "02_Sculta" / "Parameters").mkdir(parents=True, exist_ok=True)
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
                {"tool": "eval", "args": {"code": jolt_code(glb, az=145 if asset == "DSP-001" else -35)}},
                {"tool": "export", "args": {"path": jpng.as_posix()}},
                {"tool": "inspect", "args": {}}]}}})
            jtext = body2["products"]["j"].get("text", "") if isinstance(body2, dict) and "products" in body2 else str(body2)
            results[asset] = {"status": "OK", "glb": str(glb.relative_to(ROOT)), "source": str(src.relative_to(ROOT)),
                              "sculta_preview": str(png.relative_to(ROOT)), "jolteon_preview": str(jpng.relative_to(ROOT)) if jpng.exists() else None,
                              "lint": text.strip().splitlines()[:8], "jolteon": jtext.strip().splitlines()[:2], "bytes": glb.stat().st_size}
            print(f"{asset}: OK {glb.stat().st_size} B | {' / '.join(results[asset]['lint'][:3])} | jolteon: {results[asset]['jolteon'][:1]}")
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-04_sculta_build_{v}.json"
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
