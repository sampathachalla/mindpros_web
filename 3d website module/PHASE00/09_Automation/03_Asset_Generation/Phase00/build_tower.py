"""Phase 00.05: HYTE-style tower (AST-002 / CAB-001) and processor assembly (AST-001 / HW-001) sources for Sculta.

Tower frame (mm): origin at the bottom centre of the case, X = width (-160..160, +X = motherboard tray / PSU side),
Y = depth (-235 front .. +235 rear), Z = up (0..470). Main chamber window on the -X side, corner touchscreen on a
25 deg panel at the front-left corner (-X,-Y), front fan chamber behind the front glass (-Y), radiator + roof fans,
motherboard on a tray at x = +38..+42 facing -X, vertical GPU, PSU and cable bundles behind the tray.
Overall size starts from the brief (320 x 470 x 470 mm); internal layout is a conservative estimate from 01_pc.png.

CPU frame (mm): origin on the motherboard surface at the socket centre; -X = out of the board (toward the window).
Parts are written in that frame; Blender parents the AST-001 root to the motherboard at SOCKET (tower 38-1.6, 95, 345).

usage: python build_tower.py [--version 1] [--only CAB-001,HW-001] [--params-only]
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
    "CAB-001": ROOT / "03_Asset_Library/02_PC_Cabinet/CAB-001_HYTE_Y70_Touch_Infinite",
    "HW-001": ROOT / "03_Asset_Library/03_Internal_Hardware/HW-001_Processor",
}
M = {
    "steel": 'mat("MP_Case_Steel_Black",color=(0.02,0.02,0.022),metallic=0.5,roughness=0.45)',
    "glass": 'mat("MP_Case_Glass",color=(0.55,0.58,0.62),roughness=0.04,transmission=0.92,ior=1.5)',
    "filter": 'mat("MP_Dust_Filter",color=(0.03,0.03,0.033),roughness=0.8)',
    "bezel": 'mat("MP_Screen_Bezel_Black",color=(0.01,0.01,0.012),roughness=0.3)',
    "frame": 'mat("MP_Fan_Frame",color=(0.025,0.025,0.028),roughness=0.5)',
    "rotor": 'mat("MP_Fan_Rotor",color=(0.02,0.02,0.024),roughness=0.4)',
    "light": 'mat("MP_Light_Strip_Blue",color=(0.05,0.45,1.0),emissive=(0.1,0.55,1.0),emissive_strength=3.0)',
    "pcb": 'mat("MP_PCB_Black",color=(0.015,0.016,0.02),roughness=0.6)',
    "heatsink": 'mat("MP_Heatsink_Gunmetal",color=(0.12,0.12,0.13),metallic=0.8,roughness=0.35)',
    "ram": 'mat("MP_RAM_White",color=(0.8,0.8,0.82),roughness=0.4)',
    "ramlight": 'mat("MP_RAM_Light",color=(0.85,0.92,1.0),emissive=(0.8,0.9,1.0),emissive_strength=2.0)',
    "gpu": 'mat("MP_GPU_Shroud",color=(0.03,0.03,0.035),metallic=0.6,roughness=0.35)',
    "accent": 'mat("MP_GPU_Accent",color=(0.5,0.5,0.55),metallic=0.9,roughness=0.3)',
    "braid": 'mat("MP_Cable_Braid_Black",color=(0.012,0.012,0.014),roughness=0.7)',
    "psu": 'mat("MP_PSU_Black",color=(0.018,0.018,0.02),metallic=0.4,roughness=0.5)',
    "conn": 'mat("MP_Connector_Black",color=(0.015,0.015,0.017),roughness=0.6)',
    "radiator": 'mat("MP_Radiator_Black",color=(0.02,0.02,0.022),metallic=0.5,roughness=0.55)',
    "slot": 'mat("MP_Slot_Grey",color=(0.12,0.12,0.13),roughness=0.5)',
    "cpu_sub": 'mat("MP_CPU_Substrate",color=(0.05,0.22,0.08),roughness=0.5)',
    "cpu_lid": 'mat("MP_CPU_IHS_Nickel",color=(0.75,0.75,0.77),metallic=1.0,roughness=0.25)',
    "die": 'mat("MP_CPU_Die_Silicon",color=(0.18,0.2,0.28),metallic=0.6,roughness=0.2)',
    "tim": 'mat("MP_Thermal_Paste",color=(0.55,0.56,0.58),roughness=0.7)',
    "copper": 'mat("MP_Cold_Plate_Copper",color=(0.72,0.45,0.3),metallic=1.0,roughness=0.3)',
    "pump": 'mat("MP_Pump_Black",color=(0.02,0.02,0.024),metallic=0.4,roughness=0.4)',
    "cap": 'mat("MP_Pump_Cap_Glass",color=(0.01,0.012,0.02),roughness=0.1)',
    "cyan": 'mat("MP_Pump_Ring_Light",color=(0.1,0.75,1.0),emissive=(0.15,0.8,1.0),emissive_strength=3.0)',
}
SOCKET = (36.4, 95.0, 345.0)          # motherboard component face at the CPU socket centre (tower frame, mm)
CHAMFER = {"A": (-160.0, -189.0), "B": (-60.0, -235.0)}   # corner screen panel line (outer face)


def params():
    dev = json.loads((LAYOUT / "device_positions.json").read_text(encoding="utf-8"))["devices"]["tower"]
    ax, ay = CHAMFER["A"]
    bx, by = CHAMFER["B"]
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    ln = math.hypot(bx - ax, by - ay)
    d = ((bx - ax) / ln, (by - ay) / ln)
    n = (d[1], -d[0])                                      # outward normal (-X,-Y side)
    return {
        "tower": {"root_base_world": [dev["center_m"][0], dev["center_m"][1], dev["center_m"][2] - dev["dims_m"][2] / 2],
                  "yaw_deg": dev["yaw_deg"], "outer_mm": [320, 470, 470],
                  "status": "overall size from the brief; internal layout estimated from 01_pc.png (not a manufacturer drawing)"},
        "screen": {"panel_angle_deg": round(ang, 3), "outer_normal": [round(n[0], 5), round(n[1], 5)],
                   "centre_mm": [round((ax + bx) / 2 + n[0] * 0.1, 3), round((ay + by) / 2 + n[1] * 0.1, 3), 250.0],
                   "active_mm": [100.0, 350.0], "dashboard_px": [360, 1260],
                   "status": "corner touchscreen active area estimate 100 x 350 mm, portrait"},
        "socket_mm": list(SOCKET),
        "cpu_frames": {
            "convention": "EMPTY forward = local -Z, up = local +Y (camera convention; a camera parented with identity "
                          "transform looks along the path). In the tower frame forward = +X (into the board), up = +Z.",
            "CPU_ENTRY": {"local_mm": [-60.0, 0.0, 0.0], "parent": "AST_001 root", "note": "18 mm in front of the pump cap, on the socket axis"},
            "CPU_DIE": {"local_mm": [-1.6, 0.0, 0.0], "parent": "AST_001 root", "note": "centre of the silicon die under the lid"},
            "PCB_EXIT": {"local_mm": [1.6, 0.0, 0.0], "parent": "AST_001 root", "note": "back face of the motherboard behind the socket"},
            "CASE_EXIT": {"tower_mm": [160.0, SOCKET[1], SOCKET[2]], "parent": "AST_002 root", "note": "outer face of the solid right panel on the socket axis"},
        },
    }


def fmt(pts):
    return "[" + ",".join("(" + ",".join(f"{v:.2f}" for v in p) + ")" for p in pts) + "]"


def _v(a, b, s=1.0):
    return [a[k] + s * b[k] for k in range(3)]


def _dot(a, b):
    return sum(a[k] * b[k] for k in range(3))


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return [v / n for v in a]


def _rotate(v, axis, ang):
    """Rodrigues rotation of v about a unit axis."""
    c, s = math.cos(ang), math.sin(ang)
    kxv = _cross(axis, v)
    kdv = _dot(axis, v)
    return [v[k] * c + kxv[k] * s + axis[k] * kdv * (1 - c) for k in range(3)]


def bundle(path, n_cols, n_rows, r, gap):
    """Parallel strands around a polyline: parallel-transport frames per segment and mitred joints, so strands keep
    their spacing through the bends (no crossing)."""
    pts = [list(map(float, p)) for p in path]
    segs = [_unit(_v(pts[i + 1], pts[i], -1)) for i in range(len(pts) - 1)]
    up = [0, 0, 1] if abs(segs[0][2]) < 0.9 else [0, 1, 0]
    n1 = _unit(_cross(segs[0], up))
    frames = [(n1, _cross(segs[0], n1))]
    for i in range(1, len(segs)):
        ax = _cross(segs[i - 1], segs[i])
        if _dot(ax, ax) < 1e-12:
            frames.append(frames[-1])
            continue
        axu = _unit(ax)
        ang = math.acos(max(-1.0, min(1.0, _dot(segs[i - 1], segs[i]))))
        frames.append((_rotate(frames[-1][0], axu, ang), _rotate(frames[-1][1], axu, ang)))
    step = 2 * r + gap
    out = []
    for c in range(n_cols):
        for rr in range(n_rows):
            oc, orow = (c - (n_cols - 1) / 2) * step, (rr - (n_rows - 1) / 2) * step
            offs = [_v([f[0][k] * oc for k in range(3)], f[1], orow) for f in frames]
            strand = [_v(pts[0], offs[0])]
            for i in range(1, len(pts) - 1):
                tp, tn = segs[i - 1], segs[i]
                d = _v(offs[i], offs[i - 1], -1)
                cc = _dot(tp, tn)
                det = -1 + cc * cc
                b1, b2 = _dot(d, tp), _dot(d, tn)
                s = (-b1 + cc * b2) / det if abs(det) > 1e-9 else 0.0   # off_prev + s*tp = off_next + u*tn
                strand.append(_v(_v(pts[i], offs[i - 1]), tp, s))
            strand.append(_v(pts[-1], offs[-1]))
            out.append([tuple(p) for p in strand])
    return out

def cab001_code(p):
    ax, ay = CHAMFER["A"]
    bx, by = CHAMFER["B"]
    poly2d = "[" + ",".join(f"({x:.2f},{y:.2f})" for x, y in [(bx, by), (160, -235), (160, 235), (-160, 235), (ax, ay)]) + "]"
    sc = p["screen"]
    ang = sc["panel_angle_deg"]
    nx, ny = sc["outer_normal"]
    mx, my = (ax + bx) / 2 - nx * 4, (ay + by) / 2 - ny * 4
    vents = fmt([(158, y, z) for y in range(-180, 200, 30) for z in (180, 300)])
    roof_fans = [(-70, y, 387.5) for y in (-110, 10, 130)]
    front_fans = [(50, -202.5, z) for z in (120, 240, 360)]
    gpu_fans = [(-85.5 + 8, y, 150) for y in (-120, -10, 100)]
    L = []
    g = lambda s: f'group("SRC_CAB001/{s}")'   # noqa: E731
    L += ['units("mm")',
          "# CAB-001 tower. Frame: origin bottom centre, X width (+X tray/PSU side), Y depth (-Y front), Z up.",
          "# ---- chassis and removable covers",
          f'case_feet = box(40,60,12, at=[(-115,-180,6),(115,-180,6),(-115,190,6),(115,190,6)]) | {M["steel"]} | {g("chassis")}',
          f'case_plinth = extrude2d({poly2d}, 12, 60) | bevel(top_rim,2,segs=1) | {M["steel"]} | {g("chassis")}',
          f'case_roof = extrude2d({poly2d}, 440, 470) | bevel(top_rim,3,segs=2) | cut(box(240,380,10), at=(-40,10,470)) | {M["steel"]} | {g("chassis")}',
          f'case_roof_filter = box(240,380,2) | move(-40,10,466) | {M["filter"]} | {g("filters")}',
          f'case_bottom_filter = box(260,290,2) | move(0,0,11) | {M["filter"]} | {g("filters")}',
          f'case_rear_panel = box(312,10,380) | move(0,230,250) | {M["steel"]} | {g("chassis")}',
          f'case_rear_io = box(44,3,158) | move(16,236.5,351) | {M["conn"]} | {g("io")}',
          f'case_rear_slots = box(20,3,7, at={fmt([(-55, 236.5, z) for z in range(90, 230, 20)])}) | {M["steel"]} | {g("io")}',
          f'case_right_panel = box(4,470,380) | move(158,0,250) | cut(box(10,22,90), at={vents}) | {M["steel"]} | {g("covers")}',
          f'case_left_glass = box(4,414,380) | move(-158,28,250) | {M["glass"]} | {g("covers")}',
          f'case_front_glass = box(212,4,380) | move(50,-233,250) | {M["glass"]} | {g("covers")}',
          f'case_screen_housing = box(110,8,380) | rot(0,0,{ang:.3f}) | move({mx:.2f},{my:.2f},250) | {M["bezel"]} | {g("corner_screen")}',
          "# ---- front I/O on the plinth",
          f'case_front_io = cyl(6,3,axis=y, at=[(-10,-236.5,36),(70,-236.5,36)]) | {M["conn"]} | {g("io")}',
          f'case_front_ports = box(13,3,5, at=[(12,-236.5,36),(48,-236.5,36)]) | {M["conn"]} | {g("io")}',
          f'case_power_led = box(14,2,14) | cut(box(10,4,10)) | move(30,-236,36) | {M["light"]} | {g("io")}',
          "# ---- light strips",
          f'case_light_roof = box(4,380,6) | move(-152,10,432) | {M["light"]} | {g("lighting")}',
          f'case_light_front_bar = box(3,3,360) | move(150,-226,250) | {M["light"]} | {g("lighting")}',
          f'_hex = pipe(64,61,3,segs=6) | rot(90,0,0) | {M["light"]}',
          f'inst(_hex, at={fmt([(x, -217.5, z) for x, _, z in front_fans])}, group="SRC_CAB001/lighting", name="case_fan_hex_light")',
          "# ---- fans: instanced frames and separate rotors (rotor origin = hub centre on the fan axis)",
          f'_fan_frame = box(120,120,25) | bevel(vertical,5,segs=2) | cut(cyl(59,30)) | add(cyl(20,4) | move(0,0,-10.5)) | add(box(4,40,4) | move(0,39,-10.5) | rot(0,0,45) | radial(4, r=0, axis=z)) | {M["frame"]}',
          f'_fan_rotor = cyl(18,18) | add(box(38,1.6,28) | rot(55,0,0) | move(36,0,0) | radial(7, r=0, axis=z)) | move(0,0,2) | {M["rotor"]}',
          f'inst(_fan_frame, at={fmt(roof_fans)}, group="SRC_CAB001/fans_roof", name="fan_roof_frame")',
          f'inst(_fan_rotor, at={fmt(roof_fans)}, group="SRC_CAB001/fans_roof", name="fan_roof_rotor")',
          f'inst(_fan_frame, at={fmt(front_fans)}, rot={fmt([(90, 0, 0)] * 3)}, group="SRC_CAB001/fans_front", name="fan_front_frame")',
          f'inst(_fan_rotor, at={fmt(front_fans)}, rot={fmt([(90, 0, 0)] * 3)}, group="SRC_CAB001/fans_front", name="fan_front_rotor")',
          f'radiator_core = box(120,385,27) | move(-70,20,413.5) | {M["radiator"]} | {g("cooling")}',
          f'radiator_tank = box(124,22,32) | move(-70,205,413.5) | bevel(all,2,segs=1) | {M["radiator"]} | {g("cooling")}',
          "# ---- motherboard (lightweight), tray, PSU compartment",
          f'mb_tray = box(4,405,380) | move(40,22.5,250) | cut(box(10,34,60), at=[(40,-70,330),(40,-120,240)]) | {M["steel"]} | {g("power_compartment")}',
          f'mb_pcb = box(1.6,244,305) | move(37.2,82,282.5) | {M["pcb"]} | {g("motherboard")}',
          f'mb_vrm_top = box(28,98,28) | move(22,109,412) | {M["heatsink"]} | {g("motherboard")}',
          f'mb_vrm_rear = box(14,40,150) | move(29.4,180,345) | {M["heatsink"]} | {g("motherboard")}',
          f'mb_chipset = box(10,60,60) | move(31.4,20,180) | {M["heatsink"]} | {g("motherboard")}',
          f'mb_m2 = box(8,80,24) | move(32.4,100,232) | {M["heatsink"]} | {g("motherboard")}',
          f'mb_pcie_x16 = box(8,89,8) | move(32.4,154.5,255) | {M["slot"]} | {g("motherboard")}',
          f'mb_pcie_x4 = box(8,89,8) | move(32.4,154.5,150) | {M["slot"]} | {g("motherboard")}',
          f'mb_atx24 = box(10,10,52) | move(31.4,-35,330) | {M["conn"]} | {g("motherboard")}',
          f'mb_eps8 = box(10,18,10) | move(31.4,194,428) | {M["conn"]} | {g("motherboard")}',
          f'mb_dimm_slots = box(6,4,140, at=[(33.4,22,346.5),(33.4,34,346.5)]) | {M["slot"]} | {g("motherboard")}',
          f'ram_sticks = box(32,4,133, at=[(14.4,22,346.5),(14.4,34,346.5)]) | {M["ram"]} | {g("ram")}',
          f'ram_light = box(2,4,128, at=[(-2.6,22,346.5),(-2.6,34,346.5)]) | {M["ramlight"]} | {g("ram")}',
          f'psu_body = box(86,150,150) | move(98,145,145) | {M["psu"]} | {g("power_compartment")}',
          "# ---- vertical GPU, riser, bracket",
          f'gpu_shroud = box(48,330,140) | move(-54,-10,150) | bevel(all,3,segs=1) | cut(cyl(46,30,axis=x), at={fmt([(-78, y, 150) for _, y, _ in gpu_fans])}) | {M["gpu"]} | {g("gpu")}',
          f'gpu_backplate = box(3,330,140) | move(-28.5,-10,150) | {M["gpu"]} | {g("gpu")}',
          f'gpu_accent = box(1,330,2, at=[(-78.5,-10,218),(-78.5,-10,82)]) | {M["accent"]} | {g("gpu")}',
          f'gpu_power_port = box(16,24,6) | move(-54,-40,223) | {M["conn"]} | {g("gpu")}',
          f'_gpu_rotor = cyl(14,13) | add(box(27,1.4,22) | rot(55,0,0) | move(27,0,0) | radial(11, r=0, axis=z)) | rot(0,90,0) | {M["rotor"]}',
          f'inst(_gpu_rotor, at={fmt([(-71.5, y, 150) for _, y, _ in gpu_fans])}, group="SRC_CAB001/gpu", name="gpu_rotor")',
          f'gpu_bracket = box(60,8,170) | move(-56,164,145) | {M["steel"]} | {g("gpu")}',
          f'gpu_riser = tube({fmt([(24, 150, 251), (24, 150, 66), (-50, 150, 66), (-50, 150, 79)])}, r=2.5) | {M["braid"]} | {g("gpu")}',
          "# ---- braided cable bundles (PSU -> tray grommets -> ATX 24-pin and GPU power)"]
    b24 = bundle([(64, 68, 150), (64, -70, 150), (64, -70, 330), (22, -70, 330), (22, -40.5, 330)], 2, 4, 2.4, 0.4)
    bgp = bundle([(96, 68, 190), (96, -120, 190), (96, -120, 240), (-54, -120, 240), (-54, -40, 240), (-54, -40, 226.5)], 3, 1, 2.4, 0.4)
    for i, pth in enumerate(b24):
        L.append(f'cable_atx24_{i:02d} = tube({fmt(pth)}, r=2.4) | {M["braid"]} | {g("cables")}')
    for i, pth in enumerate(bgp):
        L.append(f'cable_gpu_{i:02d} = tube({fmt(pth)}, r=2.4) | {M["braid"]} | {g("cables")}')
    return "\n".join(L) + "\n"


def hw001_code(p):
    g = lambda s: f'group("SRC_HW001/{s}")'   # noqa: E731
    sx, sy, sz = SOCKET
    # AIO tubes in the CPU frame (tower minus socket); see module docstring for the collision-free routing
    to = lambda x, y, z: (x - sx, y - sy, z - sz)   # noqa: E731
    up = [(-23.5, 51, 12), (-23.5, 103, 12), (-23.5, 103, 40), to(-15, 198, 392), to(-15, 198, 401)]
    lo = [(-23.5, 51, -12), (-23.5, 117, -12), (-23.5, 117, 40), to(-15, 212, 392), to(-15, 212, 401)]
    L = ['units("mm")',
         "# HW-001 CPU assembly. Frame: origin on the motherboard surface at the socket centre; -X = out of the board.",
         f'cpu_socket = box(4,70,70) | cut(box(6,42,42)) | move(-2,0,0) | {M["slot"]} | {g("socket")}',
         f'cpu_socket_lever = box(3,4,60) | move(-2,38,0) | {M["heatsink"]} | {g("socket")}',
         f'cpu_substrate = box(1.2,40,40) | move(-0.6,0,0) | {M["cpu_sub"]} | {g("package")}',
         f'cpu_die = box(0.8,14,12) | move(-1.6,0,0) | {M["die"]} | {g("package")}',
         f'cpu_lid = box(4,32,32) | bevel(vertical,1,segs=1) | cut(box(2.0,15,13), at=(1.6,0,0)) | move(-3.2,0,0) | {M["cpu_lid"]} | {g("package")}',
         f'cpu_tim = box(0.3,30,30) | move(-5.35,0,0) | {M["tim"]} | {g("interface")}',
         f'cooler_coldplate = box(3,52,52) | move(-7,0,0) | {M["copper"]} | {g("cooler")}',
         f'cooler_pump = cyl(37,30,axis=x) | bevel(all,3,segs=2) | move(-23.5,0,0) | {M["pump"]} | {g("cooler")}',
         f'cooler_ring = pipe(37,33,3) | rot(0,90,0) | move(-40,0,0) | {M["cyan"]} | {g("cooler")}',
         f'cooler_cap = cyl(33,3,axis=x) | move(-40,0,0) | {M["cap"]} | {g("cooler")}',
         f'cooler_bracket = box(4,100,14) | rot(45,0,0) | add(box(4,100,14) | rot(-45,0,0)) | move(-8,0,0) | {M["pump"]} | {g("cooler")}',
         f'cooler_fittings = cyl(6,14,axis=y, at=[(-23.5,44,12),(-23.5,44,-12)]) | {M["pump"]} | {g("cooler")}',
         f'cooler_tube_upper = tube({fmt(up)}, r=6) | {M["braid"]} | {g("cooler")}',
         f'cooler_tube_lower = tube({fmt(lo)}, r=6) | {M["braid"]} | {g("cooler")}']
    return "\n".join(L) + "\n"


CODE = {"CAB-001": cab001_code, "HW-001": hw001_code}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="")
    ap.add_argument("--params-only", action="store_true")
    a = ap.parse_args()
    v = f"v{a.version:03d}"
    p = params()
    (LAYOUT / "tower_params.json").write_text(json.dumps(p, indent=1), encoding="utf-8")
    print(json.dumps(p["screen"]))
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
                print(f"{asset}: SCULTA FAILED\n{text[:3000]}")
                results[asset] = {"status": "FAILED", "detail": text}
                continue
            ok2, body2 = gp.achieve({"goals": ["j"], "products": {"j": {"engine": "jolteon", "calls": [
                {"tool": "eval", "args": {"code": jolt_code(glb, az=-50, el=20)}},
                {"tool": "export", "args": {"path": jpng.as_posix()}},
                {"tool": "inspect", "args": {}}]}}})
            jtext = body2["products"]["j"].get("text", "") if isinstance(body2, dict) and "products" in body2 else str(body2)
            lint = [ln for ln in text.strip().splitlines() if "LINT" in ln or "WARN" in ln or "ERR" in ln]
            results[asset] = {"status": "OK", "glb": str(glb.relative_to(ROOT)), "source": str(src.relative_to(ROOT)),
                              "sculta_preview": str(png.relative_to(ROOT)), "jolteon_preview": str(jpng.relative_to(ROOT)) if jpng.exists() else None,
                              "lint": lint[:40], "jolteon": jtext.strip().splitlines()[:2], "bytes": glb.stat().st_size}
            print(f"{asset}: OK {glb.stat().st_size} B | {lint[:1]} | jolteon: {results[asset]['jolteon'][:1]}")
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-05_sculta_build_{v}.json"
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
