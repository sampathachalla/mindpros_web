"""Phase 00.07: keyboard (AST-006 / PER-001, Keychron Q6 Max style) and mouse (AST-010 / PER-002, MX Master style).

Keyboard frame (mm): origin bottom centre, +Y = back (away from the user), Z up; footprint 446 x 137 (brief).
Layout traced row by row from 05_keyboard.webp: 22.5 u wide (main 15 u, nav 3 u, numpad 4 u), 1 u = 19.05 mm,
6.25 u deep (function row + 0.25 u gap + 5 rows). The key deck (plate, PCB, switches, caps, stabilisers, knob) is
tilted TILT deg about X through the origin; every key keeps its own transform (instances).
Mouse frame: origin bottom centre, +Y = front (buttons), footprint from the 00.02 fit (64.6 x 95 x 38, unverified).

usage: python build_input.py --version N [--only PER-001,PER-002]
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_devices as bd  # noqa: E402
from build_tower import fmt  # noqa: E402

ROOT = bd.ROOT
U = 19.05
TILT = 2.0
FEET, CASE_TOP = 1.2, 22.2            # case rim at y = 0 (rim follows the tilt)
PLATE_Z, SW_TOP, TRAVEL = 17.0, 23.0, 3.5
ROW_H = {0: 9.0, 1: 9.0, 2: 8.5, 3: 8.0, 4: 8.5, 5: 9.0}
ASSETS = {"PER-001": "03_Asset_Library/06_Peripherals/PER-001_Keychron_Q6_Max",
          "PER-002": "03_Asset_Library/06_Peripherals/PER-002_Mouse"}
M = dict(bd.M)
M.update({
    "case": 'mat("MP_Keyboard_Case_Carbon",color=(0.045,0.046,0.05),metallic=0.7,roughness=0.38)',
    "plate": 'mat("MP_Keyboard_Plate",color=(0.25,0.26,0.28),metallic=0.8,roughness=0.4)',
    "white": 'mat("MP_Keycap_White_PBT",color=(0.86,0.87,0.88),roughness=0.62)',
    "dark": 'mat("MP_Keycap_Dark_PBT",color=(0.12,0.14,0.18),roughness=0.6)',
    "teal": 'mat("MP_Keycap_Teal_PBT",color=(0.1,0.62,0.66),roughness=0.55)',
    "sw": 'mat("MP_Switch_Housing_Black",color=(0.03,0.03,0.035),roughness=0.5)',
    "stem": 'mat("MP_Switch_Stem_Red",color=(0.75,0.12,0.1),roughness=0.4)',
    "wire": 'mat("MP_Stabilizer_Wire",color=(0.7,0.7,0.72),metallic=1.0,roughness=0.25)',
    "chip": 'mat("MP_Chip_Black",color=(0.02,0.02,0.022),roughness=0.4)',
    "knob": 'mat("MP_Knob_Aluminium",color=(0.1,0.1,0.11),metallic=1.0,roughness=0.3)',
    "graphite": 'mat("MP_Mouse_Graphite",color=(0.07,0.075,0.08),roughness=0.55)',
    "msole": 'mat("MP_Mouse_Sole",color=(0.03,0.03,0.032),roughness=0.7)',
    "steel": 'mat("MP_Mouse_Wheel_Steel",color=(0.72,0.73,0.75),metallic=1.0,roughness=0.22)',
})


# ---------------------------------------------------------------- keyboard layout
def keyboard_layout():
    keys = []

    def add(kid, legend, row, x, w=1.0, h=1, colour="white"):
        keys.append({"id": kid, "legend": legend, "row": row, "x_u": x, "w_u": w, "h_u": h, "colour": colour})

    D, W, T = "dark", "white", "teal"
    # row 0: esc, F1-F12 in groups, knob (not a key), 3 media, 4 numpad macro
    add("K_ESC", "esc", 0, 0, colour=T)
    for i in range(4):
        add(f"K_F{i + 1}", f"F{i + 1}", 0, 1.25 + i, colour=W)
    for i in range(4):
        add(f"K_F{i + 5}", f"F{i + 5}", 0, 5.5 + i, colour=D)
    for i in range(4):
        add(f"K_F{i + 9}", f"F{i + 9}", 0, 9.75 + i, colour=W)
    for i, (k, lg) in enumerate((("K_SNAP", "snap"), ("K_MIC", "mic"), ("K_LIGHT", "light"))):
        add(k, lg, 0, 15.25 + i, colour=D)
    for i, (k, lg) in enumerate((("K_M1", "o"), ("K_M2", "^"), ("K_M3", "[]"), ("K_M4", "x"))):
        add(k, lg, 0, 18.5 + i, colour=W)
    # row 1
    add("K_GRAVE", "~\n`", 1, 0, colour=D)
    for i, (d, s) in enumerate(zip("1234567890", "!@#$%^&*()")):
        add(f"K_{d}", f"{s}\n{d}", 1, 1 + i)
    add("K_MINUS", "_\n-", 1, 11)
    add("K_EQUAL", "+\n=", 1, 12)
    add("K_BACKSPACE", "backspace", 1, 13, 2, colour=D)
    for i, (k, lg) in enumerate((("K_INS", "ins"), ("K_HOME", "home"), ("K_PGUP", "pgup"))):
        add(k, lg, 1, 15.25 + i, colour=D)
    for i, (k, lg) in enumerate((("K_NUMCLEAR", "num\nclear"), ("K_NUMSLASH", "/"), ("K_NUMSTAR", "*"), ("K_NUMMINUS", "-"))):
        add(k, lg, 1, 18.5 + i)
    # row 2
    add("K_TAB", "tab", 2, 0, 1.5, colour=D)
    for i, c in enumerate("QWERTYUIOP"):
        add(f"K_{c}", c, 2, 1.5 + i)
    add("K_LBRACKET", "{\n[", 2, 11.5)
    add("K_RBRACKET", "}\n]", 2, 12.5)
    add("K_BACKSLASH", "|\n\\", 2, 13.5, 1.5, colour=D)
    for i, (k, lg) in enumerate((("K_DEL", "del"), ("K_END", "end"), ("K_PGDN", "pgdn"))):
        add(k, lg, 2, 15.25 + i, colour=D)
    for i, d in enumerate("789"):
        add(f"K_NUM{d}", d, 2, 18.5 + i)
    add("K_NUMPLUS", "+", 2, 21.5, 1, 2)
    # row 3
    add("K_CAPS", "caps lock", 3, 0, 1.75, colour=D)
    for i, c in enumerate("ASDFGHJKL"):
        add(f"K_{c}", c, 3, 1.75 + i)
    add("K_SEMICOLON", ":\n;", 3, 10.75)
    add("K_QUOTE", "\"\n'", 3, 11.75)
    add("K_ENTER", "enter", 3, 12.75, 2.25, colour=T)
    for i, d in enumerate("456"):
        add(f"K_NUM{d}", d, 3, 18.5 + i)
    # row 4
    add("K_LSHIFT", "shift", 4, 0, 2.25, colour=D)
    for i, c in enumerate("ZXCVBNM"):
        add(f"K_{c}", c, 4, 2.25 + i)
    add("K_COMMA", "<\n,", 4, 9.25)
    add("K_PERIOD", ">\n.", 4, 10.25)
    add("K_SLASH", "?\n/", 4, 11.25)
    add("K_RSHIFT", "shift", 4, 12.25, 2.75, colour=D)
    add("K_UP", "^", 4, 16.25)
    for i, d in enumerate("123"):
        add(f"K_NUM{d}", d, 4, 18.5 + i)
    add("K_NUMENTER", "enter", 4, 21.5, 1, 2)
    # row 5
    for i, (k, lg, w) in enumerate((("K_LCTRL", "control", 1.25), ("K_LOPT", "option", 1.25), ("K_LCMD", "cmd", 1.25))):
        add(k, lg, 5, i * 1.25, w, colour=D)
    add("K_SPACE", "", 5, 3.75, 6.25)
    for i, (k, lg) in enumerate((("K_RCMD", "cmd"), ("K_ROPT", "option"), ("K_FN", "fn"), ("K_RCTRL", "control"))):
        add(k, lg, 5, 10 + i * 1.25, 1.25, colour=D)
    for i, (k, lg) in enumerate((("K_LEFT", "<"), ("K_DOWN", "v"), ("K_RIGHT", ">"))):
        add(k, lg, 5, 15.25 + i)
    add("K_NUM0", "0", 5, 18.5, 2)
    add("K_NUMDOT", ".", 5, 20.5)

    t = math.radians(TILT)
    left, back = -22.5 * U / 2, 6.25 * U / 2
    for k in keys:
        cx = left + (k["x_u"] + k["w_u"] / 2) * U
        top = back if k["row"] == 0 else back - (1.25 + k["row"] - 1) * U
        cy = top - k["h_u"] * U / 2
        k["flat_mm"] = [round(cx, 3), round(cy, 3), SW_TOP]
        k["local_mm"] = [round(cx, 3), round(cy * math.cos(t) - SW_TOP * math.sin(t), 3), round(cy * math.sin(t) + SW_TOP * math.cos(t), 3)]
        k["cap_h_mm"] = ROW_H[k["row"]]
        k["size_class"] = f"r{k['row']}_{k['w_u']:g}x{k['h_u']}"
    ids = [k["id"] for k in keys]
    assert len(ids) == len(set(ids)), "duplicate key id"
    client = [f"K_{c}" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + [f"K_{d}" for d in "1234567890"] + \
             ["K_MINUS", "K_EQUAL", "K_LBRACKET", "K_RBRACKET", "K_SEMICOLON", "K_QUOTE", "K_COMMA"]
    byid = {k["id"]: k for k in keys}
    assert len(client) == 43 and len(set(client)) == 43 and all(byid[c]["w_u"] == 1 and byid[c]["h_u"] == 1 for c in client)
    knob = {"id": "KNOB", "x_u": 14.0, "row": 0}
    kx = left + 14.5 * U
    ky = back - U / 2
    knob["local_mm"] = [round(kx, 3), round(ky * math.cos(t) - PLATE_Z * math.sin(t), 3), round(ky * math.sin(t) + PLATE_Z * math.cos(t), 3)]
    return {"unit_mm": U, "tilt_deg": TILT, "keys": keys, "knob": knob, "key_count": len(keys),
            "client_map": {"status": "PROVISIONAL: slots reserved, client list not approved; ordinary legends stay in the master",
                           "slots": [{"slot": f"CLIENT_{i + 1:02d}", "key_id": c, "client": None} for i, c in enumerate(client)]},
            "z_mm": {"feet": FEET, "case_rim_at_y0": CASE_TOP, "plate": PLATE_Z, "switch_top": SW_TOP, "travel": TRAVEL},
            "status": "layout traced from 05_keyboard.webp; footprint 446 x 137 from the brief; heights and tilt estimated"}


def per001_code(p):
    kl = p["keyboard"]
    g = lambda s: f'group("SRC_PER001/{s}")'   # noqa: E731
    td = f"rot({TILT},0,0)"
    L = ['units("mm")', "# PER-001 keyboard (Q6 Max style). Deck tilted about X through the origin.",
         f'kb_case = box(446,137,{CASE_TOP + 12 - FEET}) | bevel(vertical,6,segs=3) | bevel(top_rim,1.5,segs=2) | align_z0({FEET}) '
         f'| cut(box(600,300,60) | move(0,0,{CASE_TOP + 30}) | {td}) | cut(box(432.5,123.5,60) | align_z0(8)) | {M["case"]} | {g("case")}',
         f'kb_feet = box(30,8,{FEET}, at=[(-190,-55,{FEET / 2}),(190,-55,{FEET / 2}),(-190,55,{FEET / 2}),(190,55,{FEET / 2})]) | {M["rubber"]} | {g("case")}',
         f'kb_pcb = box(426,117,1.6) | move(0,0,11.5) | {td} | {M["pcb"]} | {g("pcb")}',
         f'kb_pcb_mcu = box(10,10,1.4) | move(-40,40,13.0) | {td} | {M["chip"]} | {g("pcb")}',
         f'kb_pcb_radio = box(14,9,1.8) | move(60,40,13.2) | {td} | {M["chip"]} | {g("pcb")}',
         f'kb_plate = box(428,119,1.5) | move(0,0,{PLATE_Z}) | {td} | {M["plate"]} | {g("plate")}']
    hs = SW_TOP - TRAVEL - 0.4 - (PLATE_Z + 0.75)
    L += [f'_sw = box(14,14,{hs:.3f}) | move(0,0,{-(TRAVEL + 0.4) - hs / 2:.3f}) | {M["sw"]}',
          f'_stem = cyl(2.6,{TRAVEL + 0.4 + 3:.2f}) | move(0,0,{(3 - TRAVEL - 0.4) / 2:.3f}) | {M["stem"]}']
    allpos = [tuple(k["local_mm"]) for k in kl["keys"]]
    rots = [(TILT, 0, 0)] * len(allpos)
    L.append(f'inst(_sw, at={fmt(allpos)}, rot={fmt(rots)}, group="SRC_PER001/switches", name="kb_switch")')
    L.append(f'inst(_stem, at={fmt(allpos)}, rot={fmt(rots)}, group="SRC_PER001/switches", name="kb_stem")')
    classes = {}
    for k in kl["keys"]:
        classes.setdefault((k["size_class"], k["colour"]), []).append(k)
    for (sc, col), ks in sorted(classes.items()):
        k0 = ks[0]
        w, h, H = k0["w_u"] * U - 1.2, k0["h_u"] * U - 1.2, k0["cap_h_mm"]
        nm = f"_cap_{sc.replace('.', 'p')}_{col}"
        L.append(f'{nm} = box({w:.3f},{h:.3f},{H}) | bevel(all,1.6,segs=2) | move(0,0,{0.2 + H / 2}) | cut(cyl(3.1,6) | move(0,0,3)) | {M[col]}')
        pos = [tuple(k["local_mm"]) for k in ks]
        L.append(f'inst({nm}, at={fmt(pos)}, rot={fmt([(TILT, 0, 0)] * len(pos))}, group="SRC_PER001/keycaps", name="kb_cap_{sc.replace(".", "p")}_{col}")')
    # simplified stabilisers under every key of 2 u or more: two housings and a wire behind the switch
    stabs = []
    for k in kl["keys"]:
        if max(k["w_u"], k["h_u"]) >= 2:
            fx, fy, _ = k["flat_mm"]
            off = 11.9 if max(k["w_u"], k["h_u"]) < 6 else 50.0
            zh, zw = PLATE_Z + 0.75 + 0.8, PLATE_Z + 0.75 + 0.65
            if k["h_u"] == 2:
                parts = f'box(12,6,1.6, at=[({fx - 3:.2f},{fy - off:.2f},{zh}),({fx - 3:.2f},{fy + off:.2f},{zh})]) | add(cyl(0.6,{2 * off:.2f},axis=y) | move({fx - 8.0:.2f},{fy:.2f},{zw}))'
            else:
                parts = f'box(6,12,1.6, at=[({fx - off:.2f},{fy + 3:.2f},{zh}),({fx + off:.2f},{fy + 3:.2f},{zh})]) | add(cyl(0.6,{2 * off:.2f},axis=x) | move({fx:.2f},{fy + 8.0:.2f},{zw}))'
            stabs.append(f'kb_stab_{k["id"][2:].lower()} = {parts} | {td} | {M["wire"]} | {g("stabilizers")}')
    L += stabs
    kn = kl["knob"]["local_mm"]
    L += [f'kb_knob = cyl(8.5,11) | bevel(top_rim,1,segs=2) | move(0,0,{0.75 + 2 + 5.5}) | rot({TILT},0,0) | move({kn[0]},{kn[1]},{kn[2]}) | {M["knob"]} | {g("knob")}',
          f'kb_knob_shaft = cyl(3,2) | move(0,0,{0.75 + 1}) | rot({TILT},0,0) | move({kn[0]},{kn[1]},{kn[2]}) | {M["black"]} | {g("knob")}']
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- mouse (outline traced on 08_mouse_alt.webp, top view)
OUTLINE_PX = [(745, 15), (1500, 90), (1660, 300), (1760, 700), (1800, 1100), (1760, 1600), (1550, 1870), (1100, 1915),
              (600, 1830), (340, 1500), (330, 900), (420, 700), (640, 600), (700, 400), (720, 100)]


def mouse_params():
    W, Lm, H = 64.6, 95.0, 38.0
    sx, sy = 1.026 * W / 1470.0, 1.0355 * Lm / 1900.0   # pre-scaled: subsurf shrinks the loft
    pts = [((x - 1065) * sx, (957 - y) * sy) for x, y in OUTLINE_PX]
    return {"outer_mm": [W, Lm, H], "outline_mm": [[round(a, 2), round(b, 2)] for a, b in pts],
            "wheel_mm": [3.7, 18.0, 28.0], "thumb_wheel_mm": [-27.0, 4.0, 17.0], "button_split_y_mm": 10.0,
            "status": "size from the 00.02 camera fit (a real MX Master is larger); outline traced on 08_mouse_alt.webp"}


def per002_code(p):
    mp = p["mouse"]
    g = lambda s: f'group("SRC_PER002/{s}")'   # noqa: E731
    pts = mp["outline_mm"]
    cx, cy = 4.0, -12.0                              # hump centre (back, right of centre)

    def layer(z, s):
        return f'({z},[' + ",".join(f"({cx + (x - cx) * s:.2f},{cy + (y - cy) * s:.2f})" for x, y in pts) + "])"
    body = "loft([" + ",".join(layer(z, s) for z, s in ((2.0, 1.0), (13, 0.99), (22, 0.92), (29, 0.78), (34, 0.58), (37, 0.34), (38, 0.12))) + "])"
    split = mp["button_split_y_mm"]
    wx, wy, wz = mp["wheel_mm"]
    tx, ty, tz = mp["thumb_wheel_mm"]
    L = ['units("mm")', "# PER-002 mouse (MX Master style, graphite). +Y = front (buttons).",
         f'_body = {body} | subsurf(levels=2)',
         f'_front = box(80,60,30) | move(0,{split + 30},{20 + 15})',
         f'_slot = box(11,30,30) | move({wx},{wy},{wz})',
         f'mouse_shell = _body | cut(_front) | cut(_slot) | cut(box(9,13,13) | move({tx},{ty},{tz})) '
         f'| cut(box(6,10,6, at=[({tx + 0.5},{ty - 10},{tz - 1}),({tx + 0.5},{ty - 20},{tz - 2})])) | smooth(40) | {M["graphite"]} | {g("shell")}',
         f'mouse_sole = extrude2d([' + ",".join(f"({x * 0.88:.2f},{y * 0.88:.2f})" for x, y in pts) + f'],0,2) | {M["msole"]} | {g("shell")}',
         f'mouse_button_left = _body | intersect(box(40,58,30) | move({wx - 6.0 - 20:.2f},{split + 0.6 + 29},{20.6 + 15})) | smooth(40) | {M["graphite"]} | {g("buttons")}',
         f'mouse_button_right = _body | intersect(box(40,58,30) | move({wx + 6.0 + 20:.2f},{split + 0.6 + 29},{20.6 + 15})) | smooth(40) | {M["graphite"]} | {g("buttons")}',
         f'mouse_wheel = gear(40,0.34,7) | rot(0,90,0) | move({wx},{wy},{wz}) | {M["steel"]} | {g("wheels")}',
         f'mouse_thumb_wheel = gear(28,0.3,5) | rot(90,0,0) | move({tx},{ty},{tz}) | {M["steel"]} | {g("wheels")}',
         f'mouse_side_buttons = box(4,9,5, at=[({tx + 0.5},{ty - 10},{tz - 1}),({tx + 0.5},{ty - 20},{tz - 2})]) | {M["msole"]} | {g("buttons")}']
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1)
    ap.add_argument("--only", default="PER-001,PER-002")
    a = ap.parse_args()
    extra = {"keyboard": keyboard_layout(), "mouse": mouse_params()}
    (bd.LAYOUT / "input_params.json").write_text(json.dumps(extra, indent=1), encoding="utf-8")
    res = bd.run(a.only.split(","), a.version, ({"PER-001": per001_code, "PER-002": per002_code}, ASSETS, extra))
    out = ROOT / "00_Project_Management/08_Reports/Production/Phase00" / f"P00-07_sculta_build_v{a.version:03d}.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0 if all(r["status"] in ("OK", "KEPT") for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
