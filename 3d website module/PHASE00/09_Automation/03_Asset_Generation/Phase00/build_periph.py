"""Phase 00.08: webcam (AST-008, proposed PER-006, WB7022 style) and router (AST-009, proposed PER-007).

Sources live under 03_Asset_Library/06_Peripherals/_Proposed/ until the owner confirms the registry IDs.
Webcam frame (mm): origin = AST_008 root = top of the Products monitor edge at its centre (z 0 = edge top),
lens axis -Y (toward the user). Monitor edge measured in the master: front y -14.9, back y -3.0; back shell
steps to y +16.2 below z -55. Camera body from the 00.02 fit: diameter 63.8, length 76.6, centre y -10, z 43.9.
Router frame: origin bottom centre, face toward the user (-Y) leaning back 6 deg; size from the 00.02 fit
(131.3 wide, 221.5 high); depth includes the rear kickstand.

usage: python build_periph.py --version N [--only AST-008,AST-009]
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_devices as bd  # noqa: E402

ROOT = bd.ROOT
ASSETS = {"AST-008": "03_Asset_Library/06_Peripherals/_Proposed/AST-008_Webcam",
          "AST-009": "03_Asset_Library/06_Peripherals/_Proposed/AST-009_Router"}
M = dict(bd.M)
M.update({
    "alu": 'mat("MP_Anodized_Black",color=(0.03,0.03,0.034),metallic=0.85,roughness=0.32)',
    "gloss": 'mat("MP_Gloss_Black_Face",color=(0.01,0.01,0.012),roughness=0.08)',
    "ring": 'mat("MP_Lens_Ring_Black",color=(0.02,0.02,0.022),metallic=0.5,roughness=0.35)',
    "optic": 'mat("MP_Optical_Glass",color=(0.05,0.05,0.09),roughness=0.02,transmission=0.3,ior=1.52)',
    "aperture": 'mat("MP_Aperture_Black",color=(0.0,0.0,0.0),roughness=0.9)',
    "clip": 'mat("MP_Clip_Matte_Black",color=(0.02,0.02,0.022),roughness=0.6)',
    "wled": 'mat("MP_Indicator_White",color=(1,1,1),emissive=(1,1,1),emissive_strength=1.5)',
    "rwhite": 'mat("MP_Router_White_Polymer",color=(0.88,0.89,0.9),roughness=0.4)',
    "rface": 'mat("MP_Router_Face",color=(0.92,0.93,0.94),roughness=0.25)',
    "rmark": 'mat("MP_Router_Marking",color=(0.6,0.61,0.63),metallic=0.6,roughness=0.3)',
})
CAM = {"r": 31.9, "len": 76.6, "cy": -10.0, "cz": 43.9}
EDGE = {"front": -14.9, "back": -3.0}
TILT_R, PW, PT, PH, PZ0, PY0 = 6.0, 131.3, 24.0, 218.0, 5.0, -22.6   # PH includes 3 mm lost to the edge rounding


def webcam_params():
    fy = CAM["cy"] - CAM["len"] / 2
    return {"camera_mm": CAM, "front_face_y_mm": fy, "lens_front_mm": [0, fy - 3.5, CAM["cz"]], "sensor_mm": [0, fy + 12, CAM["cz"]],
            "hinge_mm": [0, 1.5, 1.5], "edge_mm": EDGE,
            "status": "body size from the 00.02 fit (a real WB7022 is slimmer); clip measured against the built Products housing"}


def ast008_code(p):
    g = lambda s: f'group("SRC_AST008/{s}")'   # noqa: E731
    r, ln, cy, cz = CAM["r"], CAM["len"], CAM["cy"], CAM["cz"]
    fy = cy - ln / 2
    ax = lambda y: f"move(0,{y:.2f},{cz})"   # noqa: E731
    L = ['units("mm")', "# AST-008 webcam. Origin = top centre of the Products monitor edge; lens axis -Y.",
         f'cam_shell = cyl({r},{ln},axis=y) | bevel(all,2,segs=2) | cut(cyl({r - 2.4},3,axis=y) | move(0,{fy + 0.5 - cy},0)) '
         f'| cut(cyl(17.2,12,axis=y) | move(0,{fy + 6 - cy},0)) | {ax(cy)} | {M["alu"]} | {g("body")}',
         f'cam_face = pipe({r - 2.4},17.2,0.5) | rot(90,0,0) | {ax(fy + 1.75)} | {M["gloss"]} | {g("optics")}',
         f'cam_ring_outer = pipe(17,13.2,11.6) | rot(90,0,0) | {ax(fy + 6.2)} | {M["ring"]} | {g("optics")}',
         f'cam_ring_inner = pipe(13,10.2,11.0) | rot(90,0,0) | {ax(fy + 6.5)} | {M["ring"]} | {g("optics")}',
         f'cam_barrel = pipe(10,8.2,12) | rot(90,0,0) | {ax(fy + 6.0)} | {M["alu"]} | {g("optics")}',
         f'cam_lens_glass = cyl(8,1.2,axis=y) | {ax(fy + 0.6)} | {M["optic"]} | {g("optics")}',
         f'cam_aperture = cyl(4,0.6,axis=y) | {ax(fy + 6)} | {M["aperture"]} | {g("optics")}',
         f'cam_indicator = cyl(1,0.6,axis=y) | move(-22,{fy + 1.2},{cz}) | {M["wled"]} | {g("optics")}',
         f'cam_neck = cyl(6,{cz - r - 4:.2f}) | move(0,{cy},{4 + (cz - r - 4) / 2:.2f}) | {M["clip"]} | {g("clip")}',
         # clip: top plate on the edge, front lip, two hinge knuckles; rear leg with its own knuckle (pivot on the hinge axis)
         f'clip_top = box(50,15,4) | move(0,-8.5,2) | add(box(50,1,3) | move(0,{EDGE["front"] - 0.7},-1.5)) '
         f'| add(cyl(2.4,14,axis=x, at=[(-18,1.5,1.5),(18,1.5,1.5)])) | add(box(50,2.5,4) | move(0,0.25,2)) | {M["clip"]} | {g("clip")}',
         f'clip_leg = box(46,3,50) | move(0,0,-27) | add(cyl(2.4,20,axis=x)) | rot(10,0,0) | move(0,4.6,1.5) | {M["clip"]} | {g("clip")}']
    return "\n".join(L) + "\n"


def router_params():
    t = math.radians(TILT_R)
    top = PZ0 + PH * math.cos(t) + PT * math.sin(t)
    h = 100.0
    ky, kz = PY0 + PT * math.cos(t) + h * math.sin(t) + 2.6, PZ0 + PT * math.sin(t) + h * math.cos(t)
    foot_y = 50.0
    ang = math.degrees(math.atan2(foot_y - ky, kz))
    return {"tilt_deg": TILT_R, "panel_mm": [PW, PT, PH], "top_z_mm": round(top, 2), "kick_top_mm": [round(ky, 2), round(kz, 2)],
            "kick_angle_deg": round(ang, 2), "kick_len_mm": round(math.hypot(foot_y - ky, kz) - 1.2, 2),
            "rings_centre_panel_z_mm": 120.0, "port_mm": [-30.0, 15.0],
            "model_name": {"field": "AST_009_Model_Name (Blender text, editable, hidden until the owner sets it)", "value": "UNVERIFIED"},
            "status": "silhouette from 07_router.webp; width and height from the 00.02 fit; third-party mark not reproduced"}


def ast009_code(p):
    rp = p["router"]
    g = lambda s: f'group("SRC_AST009/{s}")'   # noqa: E731
    pose = f"rot({-TILT_R},0,0) | move(0,{PY0},{PZ0})"          # panel frame (front-bottom edge at origin) -> device

    def pf(shape):
        return f"{shape} | {pose}"
    rz = rp["rings_centre_panel_z_mm"]
    ky, kz = rp["kick_top_mm"]
    # subtle concentric markings (original arrangement), raised 0.3 mm on the face; no third-party mark
    mk = f"rot(90,0,0) | move(0,-0.15,{rz})"
    L = ['units("mm")', "# AST-009 router. Face toward the user (-Y), leaning back 6 deg; panel frame: front-bottom edge at origin, +Y into the panel.",
         f'_panel = box({PW},{PT},{PH}) | bevel(all,3,segs=2) | move(0,{PT / 2},{PH / 2})',
         f'router_body = {pf("_panel | cut(box(%s,2,%s) | move(0,0.4,%s))" % (PW - 6, PH - 8, PH / 2))} | {M["rwhite"]} | {g("body")}',
         f'router_face = {pf("box(%s,1.4,%s) | move(0,0.7,%s)" % (PW - 6.2, PH - 8.2, PH / 2))} | {M["rface"]} | {g("body")}',
         f'router_mark_outer = {pf("pipe(30,29.4,0.3) | scale(1,1.22,1) | " + mk)} | {M["rmark"]} | {g("face_marks")}',
         f'router_mark_ring = {pf("pipe(26,25.4,0.3) | add(cyl(1.0,0.3, at=[(0,26.6,0),(0,-26.6,0)])) | " + mk)} | {M["rmark"]} | {g("face_marks")}',
         f'router_mark_inner = {pf("pipe(23,22.4,0.3) | scale(1,1.08,1) | " + mk)} | {M["rmark"]} | {g("face_marks")}',
         f'router_mark_dot = {pf("cyl(3,0.3) | " + mk)} | {M["rmark"]} | {g("face_marks")}',
         f'router_led = {pf("cyl(0.9,0.4,axis=y) | move(0,-0.2,14)")} | {M["wled"]} | {g("face_marks")}',
         f'router_port = {pf("box(30,5,7) | move(%s,%s,%s)" % (rp["port_mm"][0], PT + 2.5, rp["port_mm"][1]))} | {M["conn"]} | {g("rear")}',
         f'router_stand = box({PW},27,14) | move(0,{PY0 - 2 + 13.5},7) | cut(box(200,60,60) | move(0,0,30) | rot(41,0,0) | move(0,{PY0 - 2},3)) '
         f'| cut(_panel | {pose}) | {M["rwhite"]} | {g("stand")}',
         f'router_kickstand = box(22,3,{rp["kick_len_mm"]}) | move(0,0,{-rp["kick_len_mm"] / 2}) | rot({rp["kick_angle_deg"]},0,0) | move(45,{ky},{kz}) | {M["rwhite"]} | {g("rear")}']
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="AST-008,AST-009")
    a = ap.parse_args()
    extra = {"webcam": webcam_params(), "router": router_params()}
    (bd.LAYOUT / "periph_params.json").write_text(json.dumps(extra, indent=1), encoding="utf-8")
    res = bd.run(a.only.split(","), a.version, ({"AST-008": ast008_code, "AST-009": ast009_code}, ASSETS, extra))
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-08_sculta_build_v{a.version:03d}.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
