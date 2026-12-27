"""Phase 00 and LCG06: the click on the router as ONE camera move in the real desk scene. The camera leaves
the opening desk picture, passes the front of the router, goes round its side while the router opens part by
part, and in through the ring of the inner shield, on one curve that never stops or turns back. How far and
when each part moves: LCG06 enter06.py. The .blend is never saved; finished pictures are kept.
blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P router_open.py -- OUT_DIR WIDTH HEIGHT SAMPLES all|N,N
Picture n is second n / 30. 1 to 45: the click on the desk; 45 + k: second k / 30 of LCG06.
Writes OUT_DIR/p_0001.png ..., screens.json (where the monitors stand in each picture), masks.json (what stands
in front of the left monitor) and cams.json (the cameras in the frame of world06.py, for its mode `through`,
which draws the first room of the film behind the ring). router_open_pack.py makes the site's pictures.
"""
import json
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RATE, JOIN = 30, 45  # pictures a second; the picture on which LCG06 begins
LONG = 3.6  # seconds of the way in
LAST = JOIN + round(LONG * RATE) - 1

out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:5]
script = os.path.join(HERE, "fly_to_section.py")
source = open(script, encoding="utf-8").read()
stop = "\nimport kit as K"
assert source.count(stop) == 1
sys.argv = [script, "--", "router", out, w, h, samples, "all"]
fly = {"__name__": "fly", "__file__": script}
exec(compile(source[:source.index(stop)], script, "exec"), fly)
import kit as K  # noqa: E402
import live_screens  # noqa: E402

S, O, cam = bpy.context.scene, bpy.data.objects, fly["cam"]
look = S.view_settings.look
K.S = S
K.setup(int(w), int(h), int(samples))
S.view_settings.look = look
S.render.use_compositing = False
live_screens.turn_off()

# ---------------------------------------------------------------- the router with its inside (AST-009 internals), in the approved colours of the desk
LCG06 = r"F:\mindpros\07_LCG_Production\LCG06_Clients\_Group\03_Assembly\Film"
ASSET = r"F:\mindpros\03_Asset_Library\06_Peripherals\_Proposed\AST-009_Router\04_Blender\AST-009_internals_v002.blend"
SCRIPT06 = open(os.path.join(LCG06, "Scripts", "enter06.py"), encoding="utf-8").read()
part = {}
exec(SCRIPT06[SCRIPT06.index("SIZE ="):SCRIPT06.index("TONE =")], {"Matrix": Matrix, "Vector": Vector, "math": math, "Path": str}, part)
APART, BOARD, AWAY, LEAN, DESK, SIZE, HOLE, PLATE_Y, PLATE_Z = (part[k] for k in ("APART", "BOARD", "AWAY", "LEAN", "DESK", "SIZE", "HOLE", "PLATE_Y", "PLATE_Z"))
MM = K.MM
router = O.new("router_open", None)
S.collection.objects.link(router)
router.matrix_world = DESK @ LEAN
items = []


def add(o, name, keep):
    o.parent, o.matrix_parent_inverse, o.matrix_local = router, Matrix(), keep
    items.append((o, o.location.copy(), next((v for k, v in APART if k in name), BOARD)))


bpy.context.view_layer.update()
old = [o for o in O if o.name.startswith("AST_009_") and o.type in ("MESH", "FONT") and not o.hide_render]
world = {o: o.matrix_world.copy() for o in old}
SAME = {"MP_RouterInt_Shell": bpy.data.materials["MP_Router_Shell"], "MP_RouterInt_Face": bpy.data.materials["MP_Router_Front"]}
with bpy.data.libraries.load(ASSET) as (a, b):
    b.objects = [n for n in a.objects if n.startswith("AST_009_") and n != "AST_009_Internals"]
for o in b.objects:
    S.collection.objects.link(o)
    add(o, o.name.removeprefix("AST_009_"), o.matrix_basis.copy())
    for slot in o.material_slots:
        if slot.material and slot.material.name.split(".")[0] in SAME:
            slot.material = SAME[slot.material.name.split(".")[0]]
for o in old:
    if "mark" in o.name or "led" in o.name:
        add(o, "mark" if "mark" in o.name else "led_front", Matrix.Translation((0, -.0004, 0)) @ (DESK @ LEAN).inverted() @ world[o])
    else:
        o.hide_render = True
with bpy.data.libraries.load(os.path.join(LCG06, "World", "parts_v001.blend")) as (a, b):  # the shield of the film's first room
    b.meshes = a.meshes
for me in b.meshes:
    if me.get("part") in ("w1_shield", "w1_collar"):
        e = O.new("shield_plate", None)
        S.collection.objects.link(e)
        add(e, "shield_plate", Matrix.Translation((0, PLATE_Y * .001, PLATE_Z * .001)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(SIZE * .001 / MM, 4) @ Matrix.Translation(-Vector(HOLE) * MM))
        o = O.new(me["part"], me)
        S.collection.objects.link(o)
        o.parent, o.location = e, Vector((0, HOLE[1], HOLE[2])) * MM

# ---------------------------------------------------------------- camera
at = lambda *v: DESK @ (Vector(v) * .001)
master = fly["master"]
START = (DESK.inverted() @ master.matrix_world.translation) * 1000
turn0, fov0, shift0 = master.matrix_world.to_quaternion(), 2 * math.atan(18 / master.data.lens), (master.data.shift_x, master.data.shift_y)
K.camera([(3.4, (0, -2010, 1800), (0, -1880, 1200), 34, 4), (4.3, (0, -1960, 1010), (10, -1500, 150), 34, 4)], 0)(3.4)  # the first camera of world06.py
bpy.context.view_layer.update()
plate = Matrix.Translation((0, (PLATE_Y - 190) * .001, PLATE_Z * .001)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(SIZE * .001 / MM, 4) @ Matrix.Translation(-Vector(HOLE) * MM)
to_desk = DESK @ LEAN @ plate
end = to_desk @ cam.matrix_basis
turn1, fov1 = end.to_quaternion(), cam.data.angle
END = (DESK.inverted() @ end.to_translation()) * 1000
# second (0 = LCG06 begins), place in mm in the frame of the router: x right, -y front, z up
PLACES = [(-JOIN / RATE, *START), (0, 150, -800, 205), (.9, 400, -700, 240), (1.75, 600, -610, 270), (2.2, 570, -510, 245), (2.55, 410, -450, 205), (2.95, 130, -375, 150), (LONG, *END)]
AIMS = K.track([(-JOIN / RATE, 0, -20, 110), (0, 40, -20, 112), (.95, 6, -70, 106), (1.75, 5, -195, 112), (2.35, 5, -200, 116), (2.9, 0, -175, 122), (LONG, 0, -170, 122)])
ANGLES = K.track([(-JOIN / RATE, math.degrees(fov0)), (0, 42), (.95, 47), (2.35, 47), (2.95, 52), (LONG, math.degrees(fov1))])


def curve(keys):
    """The smoothest curve through all keys, at rest at both ends."""
    n = len(keys)
    a, b = np.zeros((n, n)), np.zeros((n, len(keys[0]) - 1))
    ts, ys = np.array([k[0] for k in keys]), np.array([k[1:] for k in keys], float)
    hs = np.diff(ts)
    a[0, 0] = a[-1, -1] = 1
    for i in range(1, n - 1):
        a[i, i - 1:i + 2] = 1 / hs[i - 1], 2 / hs[i - 1] + 2 / hs[i], 1 / hs[i]
        b[i] = 3 * ((ys[i] - ys[i - 1]) / hs[i - 1] ** 2 + (ys[i + 1] - ys[i]) / hs[i] ** 2)
    m = np.linalg.solve(a, b)

    def go(t):
        i = int(min(n - 2, max(0, np.searchsorted(ts, t, side="right") - 1)))
        s = (t - ts[i]) / hs[i]
        return (2 * s ** 3 - 3 * s * s + 1) * ys[i] + (s ** 3 - 2 * s * s + s) * hs[i] * m[i] + (3 * s * s - 2 * s ** 3) * ys[i + 1] + (s ** 3 - s * s) * hs[i] * m[i + 1]
    return go


place = curve(PLACES)


def pose(n):
    s = (n - JOIN) / RATE
    p, q = at(*place(s)), at(*AIMS(s))
    k = K.ss(-JOIN / RATE, -.15, s)  # out of the opening desk picture
    turn = turn0.slerp((q - p).to_track_quat("-Z", "Y"), k).slerp(turn1, K.ss(2.85, LONG, s))
    d = cam.data
    cam.location, cam.rotation_euler = p, turn.to_euler()
    d.sensor_width, d.lens = 36, 18 / math.tan(math.radians(ANGLES(s)[0]) / 2)
    d.shift_x, d.shift_y = shift0[0] * (1 - k), shift0[1] * (1 - k)
    d.dof.use_dof, d.dof.focus_distance, d.dof.aperture_fstop = True, (q - p).length, 22
    for o, home, far in items:
        late = .75 * (1 - min(1, -far / 400))  # as in enter06.py: the front leaves first
        gone = far * K.ss(.55 + late, 1.35 + late, s) + (-330 * K.ss(2.15, 3.05, s) if far < AWAY else 0)
        o.location = home + Vector((0, gone * .001, 0))
    bpy.context.view_layer.update()


GRID = 32


def in_front(q):
    """GRID x GRID points of the left monitor: 1 where something stands in front of it; None where nothing does."""
    deps, eye = bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation
    a, b, _c, d = live_screens._area(live_screens.SCREENS["left"][0])
    rows, names = [], set()
    for j in range(GRID):
        rows.append("")
        for i in range(GRID):
            u, v = (i + .5) / GRID, (j + .5) / GRID
            p = a + (b - a) * u + (d - a) * v
            hit, _l, _n, _i, o, _m = S.ray_cast(deps, eye, (p - eye).normalized(), distance=(p - eye).length - .012)
            rows[-1] += "1" if hit else "0"
            if hit:
                names.add(o.name)
    if names:
        print("IN FRONT", n, sorted(names)[:4])
    return rows if names else None


os.makedirs(out, exist_ok=True)
quads, masks, cams = {}, {}, {}
to_set = to_desk.inverted()
for n in range(1, LAST + 1):
    pose(n)
    quads[n] = live_screens.corners(S, cam)
    m = to_set @ cam.matrix_world
    cams[n] = [*m.to_translation(), *m.to_quaternion().to_euler(), cam.data.angle, cam.data.shift_y]
    q = quads[n].get("left")
    if q and min(q[0::2]) < 1 and max(q[0::2]) > 0 and min(q[1::2]) < 1 and max(q[1::2]) > 0:
        got = in_front(q)
        if got:
            masks[n] = got
live_screens.save(os.path.join(out, "screens.json"), quads)
json.dump(masks, open(os.path.join(out, "masks.json"), "w"), indent=0)
json.dump(cams, open(os.path.join(out, "cams.json"), "w"))
for n in range(1, LAST + 1) if todo == "all" else map(int, todo.split(",")):
    file = os.path.join(out, f"p_{n:04d}.png")
    if os.path.exists(file):
        continue
    t0 = time.time()
    pose(n)
    S.render.filepath = file
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {n} {time.time() - t0:.1f}s", flush=True)
print("DONE")
