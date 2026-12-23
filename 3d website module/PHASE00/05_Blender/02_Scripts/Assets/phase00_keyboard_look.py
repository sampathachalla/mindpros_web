"""AST-006 keyboard after 05_keyboard.webp: crisper keycaps, true colours, clean letters, dark aluminium case, homing bars.

Key positions, heights, names, switches, stems and the case shape stay. Letters use Inter (open licence, ships with Blender).

blender -b <v046.blend> --factory-startup --python-exit-code 3 -P phase00_keyboard_look.py -- --out <v047.blend>
An existing --out file is never overwritten. Sizes in mm.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "phase00_items_detail.py").read_text(encoding="utf-8")
exec(compile(SRC[:SRC.index("# ================================================================== Codex Micro")], "items_detail_helpers", "exec"))   # shared helpers, reads --out

R = "AST_006_Keyboard"
# colours are judged under the strong desk lights
mat("MP_Key_White", (0.385, 0.388, 0.395), 0.50, spec=0.32, grain=0.22, scale=2400)
mat("MP_Key_Navy", (0.0095, 0.0118, 0.0180), 0.50, spec=0.30, grain=0.22, scale=2400)
mat("MP_Key_Teal", (0.006, 0.215, 0.225), 0.48, spec=0.32, grain=0.22, scale=2400)
mat("MP_Keyboard_Case_Metal", (0.030, 0.0305, 0.032), 0.40, metal=0.85, spec=0.4, grain=0.16, scale=3000)
ink_light = mat("MP_Key_Ink_Light", (0.62, 0.63, 0.65), 0.5)
ink_dark = mat("MP_Key_Ink_Dark", (0.008, 0.009, 0.011), 0.6, spec=0.2)

keys = {k["id"]: k for k in json.loads((PRJ / "06_Master_Workstation/01_Layout/input_params.json").read_text(encoding="utf-8"))["keyboard"]["keys"]}
font = bpy.data.fonts.load(str(Path(bpy.utils.system_resource("DATAFILES")) / "fonts" / "Inter.woff2"))
DISH = 0.55
ICONS = set("\U0001F505\U0001F506\u29c9\u229e\u2702\U0001F3A4\U0001F4A1\u2715\u2318")
done = {}
for o in [o for o in O[R].children_recursive if o.name.startswith("AST_006_Keycap_")]:
    kid = "K_" + o.name[15:]
    k, old = keys[kid], o.data
    c = [Vector(b) * 1000 for b in o.bound_box]
    hw, hh, top = max(v.x for v in c), max(v.y for v in c), max(v.z for v in c)   # top of the rim
    if kid == "K_SPACE":
        top -= 0.05
    h = top - 0.35
    if old.name not in done:
        f = lambda i, r, z: (ring(hw - i, hh - i, r, 8), z)
        rows = [f(0.25, 0.8, 0.15), f(0.03, 0.9, 0.35), f(0, 1.0, 1.0), f(0.75, 1.3, h * 0.38), f(1.55, 1.7, h * 0.68), f(2.25, 2.1, h - 0.75), f(2.55, 2.3, h - 0.05), f(2.72, 2.4, top - 0.10), f(2.95, 2.4, top), f(3.22, 2.3, top)]
        if kid == "K_SPACE":
            rows += [f(3.6, 2.1, top + 0.02), f(5.2, 1.6, top + 0.05)]
        else:
            rows += [f(3.45, 2.2, top - 0.05), f(4.0, 2.0, top - 0.20), f(4.8, 1.7, top - 0.40), f(5.6, 1.4, top - DISH)]
        me = loft(rows, deg=38)
        me.name = old.name.replace("_v2", "_v3")
        me.materials.append(old.materials[0])
        me.transform(MM)
        done[old.name] = me
    o.data = done[old.name]
    o["mp_look"] = "phase00_keyboard_look.py"
    lg = O.get("AST_006_Legend_" + o.name[15:])
    if lg:
        cu = lg.data
        symbols = cu.font                                  # Blender's own font has the icons that Inter lacks
        cu.font, cu.font_bold = font, symbols
        for ch, fm in zip(cu.body, cu.body_format):
            fm.use_bold = ch in ICONS
        one = cu.body.replace("\n", "")
        if "\n" in cu.body:
            cu.size, cu.space_line = (0.0034, 1.15) if kid != "K_NUMCLEAR" else (0.0031, 1.0)
        else:
            cu.size = 0.0049 if len(one) == 1 else 0.0035
        cu.space_character = 1.02
        cu.offset = 0.00001 if k["colour"] == "dark" else 0.00011   # dark ink on white needs a little more weight
        cu.materials.clear()
        cu.materials.append(ink_light if k["colour"] == "dark" else ink_dark)
    if kid in ("K_F", "K_J", "K_NUM5"):                     # homing bar
        me = moved(box((-1.7, -0.22, 0), (1.7, 0.22, 0.42), 0.15), (0, -(hh - 4.7), top - 0.42))
        me.materials.append(o.data.materials[0])
        me.transform(MM)
        bar = O.new("AST_006_Homing_" + o.name[15:], me)
        for cl in o.users_collection:
            cl.objects.link(bar)
        bar.parent = o
print("KEYS shapes", len(done), "homing", [o.name for o in O if o.name.startswith("AST_006_Homing_")])
font.pack()
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("KEYS saved", a.out)