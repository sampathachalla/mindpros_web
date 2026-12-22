"""Phase 00.06-00.08: desk devices for Sculta (one generator, one function per asset).

Frames (mm): origin at the bottom centre of each device, X right, Y back (away from the user), Z up.
DEV-001 Codex Micro (AST-003)   footprint from the 00.02 fit (121.9 mm), layout measured on 02_codex.webp
DEV-002 DGX Spark (AST-004)     150 x 150 x 50.5 mm (brief), grille end toward the user (-Y), I/O at the rear
Further assets are added by the 00.07 / 00.08 functions below.

usage: python build_devices.py --only DEV-001,DEV-002 [--version 1]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "production" / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gp_client import Planner  # noqa: E402
from build_environment import jolt_code  # noqa: E402
from build_tower import fmt  # noqa: E402

LAYOUT = ROOT / "06_Master_Workstation" / "01_Layout"
ASSETS = {
    "DEV-001": "03_Asset_Library/04_Computing_Devices/DEV-001_Codex_Micro",
    "DEV-002": "03_Asset_Library/04_Computing_Devices/DEV-002_NVIDIA_DGX_Spark",
}
M = {
    "mint": 'mat("MP_Codex_Mint_Translucent",color=(0.62,0.95,0.82),roughness=0.35,transmission=0.6,emissive=(0.25,0.95,0.65),emissive_strength=0.35)',
    "plate": 'mat("MP_Codex_Plate_White",color=(0.86,0.87,0.88),metallic=0.2,roughness=0.35)',
    "keyw": 'mat("MP_White_PBT",color=(0.9,0.9,0.92),roughness=0.55)',
    "keyt": 'mat("MP_Codex_Key_Frosted",color=(0.85,0.88,0.9),roughness=0.45,transmission=0.7)',
    "stem": 'mat("MP_Switch_Stem_Violet",color=(0.35,0.3,0.8),emissive=(0.3,0.25,0.9),emissive_strength=0.6)',
    "switch": 'mat("MP_Switch_Housing",color=(0.75,0.76,0.78),roughness=0.5)',
    "black": 'mat("MP_Black_Hardware",color=(0.02,0.02,0.022),metallic=0.6,roughness=0.4)',
    "pcb": 'mat("MP_PCB_Black",color=(0.015,0.016,0.02),roughness=0.6)',
    "conn": 'mat("MP_Connector_Black",color=(0.015,0.015,0.017),roughness=0.6)',
    "led": 'mat("MP_Status_LED",color=(0.9,0.95,0.9),emissive=(0.8,1.0,0.85),emissive_strength=2.0)',
    "rubber": 'mat("MP_Rubber_Pad",color=(0.01,0.01,0.01),roughness=0.9)',
    "gold": 'mat("MP_Champagne_Gold",color=(0.78,0.69,0.52),metallic=1.0,roughness=0.32)',
    "goldp": 'mat("MP_Champagne_Gold_Polished",color=(0.82,0.72,0.55),metallic=1.0,roughness=0.15)',
    "grille": 'mat("MP_Spark_Grille",color=(0.42,0.36,0.27),metallic=0.9,roughness=0.45)',
    "dark": 'mat("MP_Spark_Recess_Dark",color=(0.03,0.028,0.025),metallic=0.5,roughness=0.5)',
    "concept": 'mat("MP_Conceptual_Proxy",color=(0.2,0.35,0.55),roughness=0.6)',
}
# Codex grid measured on 02_codex.webp (mm from the base centre; +Y = back, the plate arrow)
COLS = [-32.4, -10.8, 10.8, 32.4]
ROWS = [35.0, 14.1, -6.8, -27.7]
PLATE_TOP, SWITCH_TOP, TRAVEL = 19.0, 24.0, 2.0


def codex_layout():
    """Every control with a stable ID. Six white capability keys (rows 3-4); IDs for AI Services and IT Staffing
    are assigned, the other four stay configurable."""
    keys = []
    for c in (1, 2):
        keys.append({"id": f"K_R1C{c + 1}", "kind": "translucent", "x": COLS[c], "y": ROWS[0], "u": 1})
    for c in range(4):
        keys.append({"id": f"K_R2C{c + 1}", "kind": "translucent", "x": COLS[c], "y": ROWS[1], "u": 1})
    for c in range(4):
        keys.append({"id": f"K_R3C{c + 1}", "kind": "white", "x": COLS[c], "y": ROWS[2], "u": 1})
    keys.append({"id": "K_R4C23", "kind": "white_wide", "x": 0.0, "y": ROWS[3], "u": 2})
    keys.append({"id": "K_R4C4", "kind": "white", "x": COLS[3], "y": ROWS[3], "u": 1})
    caps = {"K_R3C1": ("CAP_AI_SERVICES", "AI Services", "assigned (provisional choice of key; owner may move it)"),
            "K_R3C2": ("CAP_IT_STAFFING", "IT Staffing", "assigned (provisional choice of key; owner may move it)"),
            "K_R3C3": ("CAP_3", None, "configurable"), "K_R3C4": ("CAP_4", None, "configurable"),
            "K_R4C23": ("CAP_5", None, "configurable"), "K_R4C4": ("CAP_6", None, "configurable")}
    for k in keys:
        if k["id"] in caps:
            k["capability_id"], k["capability"], k["status"] = caps[k["id"]]
    return {"keys": keys, "knob": {"id": "KNOB_R1C1", "x": COLS[0], "y": ROWS[0]},
            "joystick": {"id": "JOY_R1C4", "x": COLS[3], "y": ROWS[0]},
            "sensor_well": {"id": "WELL_R4C1", "x": COLS[0], "y": ROWS[3]},
            "screws": [(-44.5, 45.0), (44.5, 45.0), (-44.5, -41.0), (44.5, -41.0)],
            "usb": {"x": 0.0, "y": 61.0, "z": 8.0},
            "footprint_mm": [121.9, 121.9], "height_mm": 33.3,
            "status": "layout measured on 02_codex.webp; footprint from the 00.02 fit (unverified product size)"}


def dev001_code(p):
    lay = p["codex"]
    g = lambda s: f'group("SRC_DEV001/{s}")'   # noqa: E731
    L = ['units("mm")', "# DEV-001 Codex Micro. Origin bottom centre, +Y = back (plate arrow), keys move along local Z.",
         f'codex_base = box(121.9,121.9,16) | bevel(vertical,16,segs=4) | bevel(top_rim,3,segs=2) | shell(2.5,open_top=true) | align_z0(1.5) | cut(box(10,6,4), at=(0,60,8)) | {M["mint"]} | {g("body")}',
         f'codex_feet = cyl(5,1.5, at=[(-45,-45,0.75),(45,-45,0.75),(-45,45,0.75),(45,45,0.75)]) | {M["rubber"]} | {g("body")}',
         f'codex_controller = box(98,98,1.6) | move(0,0,12.8) | {M["pcb"]} | {g("internals")}',
         f'codex_usb_c = box(9,4,3.4) | move(0,58.9,8) | {M["conn"]} | {g("internals")}',
         f'codex_plate = box(102,102,3) | bevel(vertical,6,segs=2) | move(0,0,{PLATE_TOP - 1.5}) | cut(cyl(5.5,6), at=({COLS[0]},{ROWS[3]},{PLATE_TOP})) | {M["plate"]} | {g("plate")}',
         f'codex_well_ring = pipe(8,5.5,1) | move({COLS[0]},{ROWS[3]},{PLATE_TOP + 0.5}) | {M["plate"]} | {g("plate")}',
         f'codex_screws = cyl(3.6,2,segs=6, at={fmt([(x, y, PLATE_TOP + 1) for x, y in lay["screws"]])}) | {M["black"]} | {g("plate")}',
         f'codex_leds = box(2,1.2,0.6, at=[(-43,-24,{PLATE_TOP + 0.3}),(-43,-27,{PLATE_TOP + 0.3}),(-43,-30,{PLATE_TOP + 0.3})]) | {M["led"]} | {g("plate")}',
         # switches (one per key) and caps; prototypes have their origin at the switch top centre (key axis = local Z)
         # switch housing stops TRAVEL below the cap so a press of TRAVEL mm is collision-free; stem rides in the cap socket
         f'_switch = box(14,14,{SWITCH_TOP - PLATE_TOP - TRAVEL - 0.4}) | move(0,0,{-(SWITCH_TOP - PLATE_TOP + TRAVEL + 0.4) / 2}) | {M["switch"]}',
         f'_stem = cyl(2.8,5.4) | move(0,0,0.3) | {M["stem"]}',
         f'_cap_t = box(19,19,8) | bevel(all,3,segs=2) | move(0,0,4.2) | cut(cyl(3.3,6) | move(0,0,3)) | {M["keyt"]}',
         f'_cap_w = box(19.5,19.5,8.5) | bevel(all,3.5,segs=3) | move(0,0,4.45) | cut(cyl(3.3,6) | move(0,0,3)) | {M["keyw"]}',
         f'_cap_2u = box(41,19.5,8.5) | bevel(all,3.5,segs=3) | move(0,0,4.45) | cut(cyl(3.3,6) | move(0,0,3)) | {M["keyw"]}']
    kk = lay["keys"]
    allpos = [(k["x"], k["y"], SWITCH_TOP) for k in kk]
    L.append(f'inst(_switch, at={fmt(allpos)}, group="SRC_DEV001/switches", name="codex_switch")')
    L.append(f'inst(_stem, at={fmt(allpos)}, group="SRC_DEV001/switches", name="codex_stem")')
    for kind, proto in (("translucent", "_cap_t"), ("white", "_cap_w"), ("white_wide", "_cap_2u")):
        pos = [(k["x"], k["y"], SWITCH_TOP) for k in kk if k["kind"] == kind]
        L.append(f'inst({proto}, at={fmt(pos)}, group="SRC_DEV001/keycaps", name="codex_cap_{kind}")')
    kn, jy = lay["knob"], lay["joystick"]
    L += [f'codex_knob = cyl(9.5,12) | cut(box(30,30,12) | rot(0,38,0) | move(6,0,13)) | move({kn["x"]},{kn["y"]},{PLATE_TOP + 8.05}) | {M["plate"]} | {g("controls")}',
          f'codex_knob_collar = cyl(10.5,2) | move({kn["x"]},{kn["y"]},{PLATE_TOP + 1}) | {M["black"]} | {g("controls")}',
          f'codex_joystick_base = box(19,19,6) | bevel(vertical,4,segs=1) | move({jy["x"]},{jy["y"]},{PLATE_TOP + 3}) | {M["plate"]} | {g("controls")}',
          f'codex_joystick_cap = cyl(8.5,5) | bevel(top_rim,1.5,segs=2) | move({jy["x"]},{jy["y"]},{PLATE_TOP + 8.5}) | {M["black"]} | {g("controls")}']
    return "\n".join(L) + "\n"


def dev002_code(p):
    g = lambda s: f'group("SRC_DEV002/{s}")'   # noqa: E731
    io = [(-55, 74.25, 12), (-45, 74.25, 12), (-35, 74.25, 12), (-25, 74.25, 12)]   # flush with the rear edge
    L = ['units("mm")', "# DEV-002 DGX Spark. Origin bottom centre, grille end toward the user (-Y), I/O at the rear (+Y).",
         '_body = box(150,150,48.5) | bevel(all,4,segs=3) | align_z0(2)',
         '_cavity = box(145,145,44.5) | align_z0(4)',
         '_ends = box(142,10,40, at=[(0,-75,26),(0,75,26)])',
         f'spark_chassis = _body | cut(_cavity) | cut(_ends) | cut(box(160,160,50) | align_z0(46.5)) | {M["gold"]} | {g("chassis")}',
         f'spark_cover = _body | cut(_cavity) | cut(_ends) | intersect(box(160,160,50) | align_z0(46.5)) | {M["gold"]} | {g("cover")}',
         '_slot = box(16,4,22) | add(cyl(8,4,axis=y, at=[(0,0,11),(0,0,-11)]))',
         f'spark_grille = box(142,2,40) | move(0,-73.5,26) | cut(_slot, at=[(-54,-73.5,26),(54,-73.5,26)]) | {M["grille"]} | {g("front")}',
         f'spark_recess_left = box(12,1,30) | move(-54,-73.5,26) | {M["dark"]} | {g("front")}',
         f'spark_recess_right = box(12,1,30) | move(54,-73.5,26) | {M["dark"]} | {g("front")}',
         f'spark_rear_panel = box(142,2,40) | move(0,72.4,26) | {M["dark"]} | {g("rear_io")}',
         f'spark_ports_usbc = box(9,1.5,3.4, at={fmt(io)}) | {M["conn"]} | {g("rear_io")}',
         f'spark_port_lan = box(16,1.5,13) | move(0,74.25,14) | {M["conn"]} | {g("rear_io")}',
         f'spark_ports_qsfp = box(18,1.5,9, at=[(25,74.25,14),(47,74.25,14)]) | {M["conn"]} | {g("rear_io")}',
         f'spark_port_hdmi = box(15,1.5,6) | move(-8,74.25,32) | {M["conn"]} | {g("rear_io")}',
         f'spark_power_button = cyl(3,1.5,axis=y) | move(60,74.25,36) | {M["goldp"]} | {g("rear_io")}',
         f'spark_feet = cyl(6,2, at=[(-55,-55,1),(55,-55,1),(-55,55,1),(55,55,1)]) | {M["rubber"]} | {g("chassis")}',
         "# conceptual internals (unseen; not product data)",
         f'spark_concept_board = box(130,130,1.6) | move(0,0,6.8) | {M["concept"]} | {g("internals_conceptual")}',
         f'spark_concept_soc = box(40,40,3) | move(0,-10,9.1) | {M["concept"]} | {g("internals_conceptual")}',
         f'spark_concept_heatsink = box(70,70,16) | move(0,-10,18.6) | {M["concept"]} | {g("internals_conceptual")}',
         f'spark_concept_io_block = box(120,10,14) | move(0,66,14.6) | {M["concept"]} | {g("internals_conceptual")}']
    return "\n".join(L) + "\n"


CODE = {"DEV-001": dev001_code, "DEV-002": dev002_code}


def params():
    return {"codex": codex_layout(),
            "spark": {"outer_mm": [150, 150, 50.5], "front": "-Y grille", "rear_io": "+Y",
                      "status": "size from the brief; ports and internals conceptual (no product drawing)",
                      "reserve_mm": {"TECH_PERSPECTIVES": {"centre": [-35, 20, 37], "size": [60, 80, 18]},
                                     "P11_AI_SERVICES": {"centre": [35, 20, 37], "size": [60, 80, 18]}},
                      "note": "reserves sit above the conceptual heatsink (top z 26.6) and below the cover (inner z 48.5)"},
            "codex_travel_mm": TRAVEL}


def run(assets, version, extra_code=None):
    """Shared Sculta + Jolteon build loop (never overwrites a GLB)."""
    p = params()
    if extra_code:
        CODE.update(extra_code[0])
        ASSETS.update(extra_code[1])
        p.update(extra_code[2])
    (LAYOUT / "devices_params.json").write_text(json.dumps(p, indent=1), encoding="utf-8") if not extra_code else None
    v = f"v{version:03d}"
    results = {}
    with Planner() as gp:
        for asset in assets:
            base = ROOT / ASSETS[asset]
            code = CODE[asset](p)
            src = base / "02_Sculta" / "Scripts" / f"{asset}_{v}.sculta"
            glb = base / "02_Sculta" / "Exports" / f"{asset}_{v}.glb"
            png = base / "08_Previews" / "Geometry" / f"{asset}_{v}_sculta.png"
            jpng = base / "08_Previews" / "Jolteon" / f"{asset}_{v}_jolteon_cpu.png"
            for f in (src, glb, png, jpng, base / "02_Sculta" / "Parameters" / "x"):
                f.parent.mkdir(parents=True, exist_ok=True)
            if glb.exists():
                print(f"{asset}: {glb.name} exists, kept")
                results[asset] = {"glb": str(glb.relative_to(ROOT)), "status": "KEPT"}
                continue
            src.write_text(code, encoding="utf-8")
            (base / "02_Sculta" / "Parameters" / f"{asset}_{v}.json").write_text(json.dumps(p, indent=1), encoding="utf-8")
            ok, body = gp.achieve({"goals": ["g"], "products": {"g": {"engine": "sculta", "calls": [
                {"tool": "eval", "args": {"code": code, "scene": True, "out": [glb.as_posix(), png.as_posix()], "view": "iso", "size": 640}},
                {"tool": "inspect", "args": {"lint": True}}]}}})
            text = body["products"]["g"].get("text", "") if isinstance(body, dict) and "products" in body else str(body)
            if not ok or not glb.exists():
                print(f"{asset}: SCULTA FAILED\n{text[:2500]}")
                results[asset] = {"status": "FAILED", "detail": text[:4000]}
                continue
            ok2, body2 = gp.achieve({"goals": ["j"], "products": {"j": {"engine": "jolteon", "calls": [
                {"tool": "eval", "args": {"code": jolt_code(glb, az=-35, el=35)}},
                {"tool": "export", "args": {"path": jpng.as_posix()}}, {"tool": "inspect", "args": {}}]}}})
            jtext = body2["products"]["j"].get("text", "") if isinstance(body2, dict) and "products" in body2 else str(body2)
            lint = [ln for ln in text.strip().splitlines() if "LINT" in ln or "WARN" in ln or "ERR" in ln]
            results[asset] = {"status": "OK", "glb": str(glb.relative_to(ROOT)), "source": str(src.relative_to(ROOT)),
                              "sculta_preview": str(png.relative_to(ROOT)), "jolteon_preview": str(jpng.relative_to(ROOT)) if jpng.exists() else None,
                              "lint": lint[:40], "jolteon": jtext.strip().splitlines()[:1]}
            print(f"{asset}: OK | {len(lint) - 1 if lint else 0} lint | jolteon {results[asset]['jolteon']}")
            for ln in lint[1:25]:
                print("   ", ln)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="DEV-001,DEV-002")
    a = ap.parse_args()
    res = run(a.only.split(","), a.version)
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-06_sculta_build_v{a.version:03d}.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
