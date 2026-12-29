"""LCG07 film, v003 (owner, 2026-12-27): the camera goes through the glass of the monitor, and behind it the board is built
part by part: plates and boards rise out of the dark, the parts land from the edges inwards, the chip last. Only story
seconds 0 to 8.6 are new; from there the pictures of v002 go on (the board is complete). The board is no picture on the
screen any more: it stands behind the glass and is seen from where the camera is, so it moves against the frame.
Opens World/LCG07_monitor_world_v001.blend and never saves it.
  blender -b --factory-startup --python-exit-code 3 -P monitor_film_v003.py -- reveal OUT FRAMES H SAMPLES     T 0 to 5, wall_##### for monitor_desk_v002.py
  ... -- world OUT FRAMES W H SAMPLES                                                                           T 5 to 8.6
  ... -- explode OUT all/2/76.3/80.5 W H SAMPLES                                                                the monitor closes, its screen dark
FRAMES as in monitor_film_v002.py. Pictures already there are kept."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
code = (HERE / "monitor_film_v002.py").read_text(encoding="utf-8").split("# ================================================================\nOUT = ")[0]
__file__ = str(HERE / "monitor_film_v002.py")
for a, b in (("row.default_value = 1 - 1.12 * ss(76.4, 79.4, T)", "row.default_value = 9"), ("line.default_value = 6 * (1 - ss(78.8, 79.8, T))", "line.default_value = 0")):
    assert code.count(a) == 1, a
    code = code.replace(a, b)                                    # the monitor closes with a dark screen: the website plays the signs on it
exec(compile(code, __file__, "exec"))                             # everything of v002 but its last part

DONE_AT, GLASS = 8.6, 150.                                       # the board is complete; mm from the first camera inside to the glass
CHIP = Vector((0, 62, 0))
WITH_BOARD = ("traces", "vias", "signal", "outline", "glow_", "plate_screws", "DSP-002__board_posts", "DSP-002__screws_boards", "DSP-002__port_plate")
BOARDS = ("main_board", "power_board", "tcon_board", "source_boards", "source_standoffs", "wifi_board", "wifi_posts", "stick_board", "stick_standoff")
PLATES = ("heat_plate", "graphite_sheet", "heat_pipe", "rear_posts", "mount_posts")


def builder():
    """Every part with the time it sets off, how long it takes and where it comes from."""
    dice, plan = random.Random(7), []
    bpy.context.view_layer.update()                              # the lid of the chip has only just been placed
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE") or o.name == "ledge" or (o.hide_render and o.name != "cover"):
            continue
        b = [o.matrix_world @ Vector(v) for v in o.bound_box]
        lo, hi = Vector(map(min, zip(*b))), Vector(map(max, zip(*b)))
        mid, n = (lo + hi) / 2, o.name.replace("DSP-002__", "")
        if n in PLATES:
            job = 2.3, 1.7, -150
        elif n in BOARDS or o.name.startswith(WITH_BOARD):
            job = 2.6, 1.8, -75
        elif o.name.startswith("dust"):
            job = 8.2, .1, 0
        elif abs(mid.x) < 16.6 and abs(mid.y - 62) < 16.6 and hi.x - lo.x < 40 and not o.name.startswith(("p.", "DSP")):
            job = 6.9, 1.2, 60
        else:
            far = clamp((mid - CHIP).to_2d().length / 125)
            start = mix(5.9, 3.4, far) + (dice.uniform(-.22, .22) if o.name.startswith("p.") else 0)
            job = start, .75, 38 if start < 5 else 70
        plan.append((o, o.matrix_world.copy(), *job))

    def at(T):
        for o, home, start, long, high in plan:
            if T < start:
                o.hide_render = True
                continue
            if o.name.startswith(("DSP-002__cable_panel_right", "cover")):
                pass                                             # the pose has said already whether it is there
            else:
                o.hide_render = False
            k = 1 - (1 - clamp((T - start) / long)) ** 3
            o.matrix_world = Matrix.Translation((0, 0, high * (1 - k))) @ home
    return at


def new_pose():
    old, build = poser(), builder()
    scan = bpy.data.objects["scan"]
    sky = [n.inputs["Strength"] for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"]
    full = [v.default_value for v in sky]

    def pose(T, state=None):
        s = T if state is None else state
        seen = old(T, state)
        build(s)
        for o in bpy.data.objects["RIG"].children:               # nothing is lit until the camera comes to the glass
            o.data.energy *= ss(2.1, 5.2 if o.name == "rig_rim" else 7.8, s) / open_at(o.name, s)
        scan.location = (0, mix(-190, 175, ss(2.3, 7.4, s)), 85)
        scan.data.energy = 95000 * ss(2.3, 3.2, s) * (1 - ss(6.4, 8.2, s))
        for v, k in zip(sky, full):
            v.default_value = k * ss(3, 8, s)
        return seen
    return pose


OUT = Path(A[1])
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(WORLD))
if MODE == "reveal":
    zoom, h = Zoom(STORY), int(A[3])
    S = setup(100, 100, int(A[4]))
    pose = new_pose()
    p0, q0, _ = cam1(JOIN)[:3], cam1(JOIN)[3:6], 0
    p0, q0 = Vector(p0), Vector(q0)
    ahead = (q0 - p0).normalized()
    right = ahead.cross(Vector((0, 0, 1))).normalized()
    half_high = GLASS * math.tan(math.radians(STORY["wall"]["fov"]) / 2)
    near = zoom.camera(JOIN)[0][2]
    for i in frames(A[2], 0, JOIN):
        if (OUT / f"wall_{i:05}.png").exists():
            continue
        t, T = time.time(), i / FPS
        v, u = zoom.part(T)
        S.render.resolution_x, S.render.resolution_y = round(h * 9 / 16 * u / v), h
        pose(JOIN, T)
        (x, _, z), _, _ = zoom.camera(T)
        d = GLASS * z / near                                     # how far the eye is from the glass, and beside its middle
        side = x / z * d
        eye = p0 - ahead * (d - GLASS) + right * side
        aim(eye, eye + ahead * (d - GLASS + (q0 - p0).length), math.degrees(2 * math.atan(half_high * v / d)), .3)
        cam = S.camera.data
        cam.shift_x, cam.clip_start = -side / (2 * half_high * v), d * .97
        bpy.ops.render.render()
        save(OUT / f"wall_{i:05}")
        print(f"PICTURE wall {i} {time.time() - t:.1f}s", flush=True)
elif MODE == "explode":                                          # only from 76.3 s on, before that the pictures of v002 stay
    setup(*map(int, A[3:6]))
    explode(OUT, [i for i in frames(A[2], STACK, T_DESK) if not (OUT / f"f_{i:05}.png").exists()])
else:
    todo = [i for i in frames(A[2], JOIN, DONE_AT) if not (OUT / f"f_{i:05}.png").exists()]
    setup(*map(int, A[3:6]))
    render(OUT, todo, new_pose())
print("DONE", flush=True)
