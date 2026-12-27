"""Phase 00: the click on the DGX Spark, the router, the webcam and the left monitor, as one
camera move that ends exactly on the first picture of that section's film (fly_to_film.py does
the Codex Micro and the keyboard). The .blend is never saved; finished pictures are kept.
Usage: blender -b MW_P00_Master_v051.blend --factory-startup --python-exit-code 3 -P fly_to_section.py -- spark|router|webcam|monitor-left OUT_DIR WIDTH HEIGHT SAMPLES all|none|N,N
(none: only the camera and how fast it goes, no pictures)
Writes OUT_DIR/<item>/a_0001.png (colours of the desk pictures), b_0001.png (colours of the film)
to _0044, screens.json, cams.json (the camera of every picture) and ring.json (router).
The film starts during the move (left monitor, Spark, webcam), so the camera joins it on the way: from
picture FLOW["join"] on it is the film's own, one story second per second, and never stops.
fly_to_section_film.py renders the end of the webcam and left monitor moves in the set of their
films; fly_to_section_pack.py makes the site's pictures.
"""
import json
import math
import os
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_screens  # noqa: E402

# `rate`: pictures a second; `lead`: seconds of the move before the film's story starts (DeskZoom.jsx uses the same).
FLOWS = {
    "monitor-left": {"count": 64, "join": 54, "rate": 20, "lead": .5},
    "spark": {"count": 78, "join": 69, "rate": 30, "lead": 1.0},
    "webcam": {"count": 84, "join": 75, "rate": 30, "lead": 1.1},
}
LCG03 = r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts"
SPARK_T = 184  # story second of the LCG03 film on which the section starts
RIM = (0.4995, 0.516, 0.4215)  # the round window in the first picture of the LCG06 film: middle, radius (share of the width)

item, out, w, h, samples, todo = sys.argv[sys.argv.index("--") + 1:][:6]
FLOW = FLOWS.get(item)
COUNT = FLOW["count"] if FLOW else 44  # picture 0 would be the opening desk picture
story_at = lambda f: max(0, f / FLOW["rate"] - FLOW["lead"]) if FLOW else 0
out = os.path.join(out, item)
os.makedirs(out, exist_ok=True)
S, O = bpy.context.scene, bpy.data.objects
master = O["CAM_MASTER"]
look0 = S.view_settings.look
hidden = {o.name: o.hide_render for o in O}
sys.path.insert(0, LCG03)
from kit import track  # noqa: E402
film = None
if item == "spark":  # the film's own scene set-up
    script = os.path.join(LCG03, "desk.py")
    source = open(script, encoding="utf-8").read()
    stop = "\nsetup(int(w)"
    assert source.count(stop) == 1
    sys.argv = [script, "--", out, "0", w, h, samples]
    film = {"__name__": "film_desk", "__file__": script}
    exec(compile(source[:source.index(stop)], script, "exec"), film)
    for name, state in hidden.items():
        if name.startswith(("AST_002", "HW-")):
            O[name].hide_render = state
    cam = S.camera
else:
    cam = O.new("FLY", master.data.copy())
    S.collection.objects.link(cam)
    S.camera = cam
data = cam.data
data.clip_start, data.dof.use_dof = .004, True
wide_of = lambda angle: 2 * math.tan(math.radians(angle) / 2) * 16 / 9  # picture width at distance 1, from the vertical angle
look_at = lambda p, q: (q - p).to_track_quat("-Z", "Y")


def film07():
    """The camera of the LCG07 film: its own functions."""
    script = r"F:\mindpros\07_LCG_Production\LCG07_Government\_Group\03_Assembly\Film\Scripts\film07.py"
    source = open(script, encoding="utf-8").read()
    assert source.count("\nmain()\n") == 1
    ns = {"__name__": "film07", "__file__": script}
    exec(compile(source[:source.index("\nmain()\n")], script, "exec"), ns)
    return ns


def film08():
    """The camera of the LCG08 film, second 0 to 3: its own keys. (time, place, look-at point, angle, f-stop, focus point)"""
    source = open(r"F:\mindpros\07_LCG_Production\LCG08_People\_Group\03_Assembly\Film\Scripts\film08.py", encoding="utf-8").read()
    a = source.index("cam = K.camera([(0, (-5.8,") + len("cam = K.camera(")
    keys = eval(source[a:source.index("], 0)", a) + 1])
    return track([(k[0], *k[1], *k[2], k[3], k[4], *k[5]) for k in keys])


def goal(T=0):
    """Place, turn, width at distance 1, shift x and y, focus and f-stop of the film at story second T."""
    if item == "spark":
        film["pose"](SPARK_T + T)
        data.shift_y = 0  # the film never sets it, and place() changes it on this same camera
        bpy.context.view_layer.update()
        return cam.location.copy(), cam.rotation_euler.to_quaternion(), data.sensor_width / data.lens, data.shift_x, data.shift_y, data.dof.focus_distance, data.dof.aperture_fstop
    if item == "webcam":  # film08.py, s00(), in the webcam's own frame
        v = film(T)
        p, q, f = (Vector(v[i:i + 3]) / 1000 for i in (0, 3, 8))
        far = (q - p).length
        sway = lambda a, b: (math.sin(T * a) + math.sin(T * a * 1.7 + b)) * .0012 * far  # as in kit.py, camera()
        p = p + Vector((sway(.7, 1), 0, sway(.9, 2)))
        root = O["AST_008_Webcam"].matrix_world.translation
        return root + p, look_at(p, q), wide_of(v[6]), 0, 0, (f - p).dot((q - p).normalized()), v[7]
    if item == "monitor-left":  # film07.py at story second T, in the frame of the left screen
        view, p, q, fov, far = film["view_at"](T, film["warp"](T))
        assert view == "desk"
        p, q, m = film["w3"](p), film["w3"](q), left_frame()
        wide = wide_of(fov)
        return m @ p, look_at(m @ p, m @ q), wide, 0, 0, far, 36 / wide / 1000 / (far * .012)
    # router: straight at the ring on its cover, as large as the round window of the film
    c, r, normal = ring()
    wide = wide_of(34)
    far = r / (RIM[2] * wide)
    turn = (-normal).to_track_quat("-Z", "Y")
    lower = (RIM[1] - .5) * 9 / 16 * wide * far
    return c + normal * far + turn @ Vector(((.5 - RIM[0]) * wide * far, lower, 0)), turn, wide, 0, 0, far, 4


def left_frame():
    sc = O["AST_007_Screen"]
    c = sum((sc.matrix_world @ Vector(v) for v in sc.bound_box), Vector()) / 8
    return Matrix.Translation(c) @ Matrix.Rotation(O["AST_007_Display_Government"].matrix_world.to_euler().z, 4, "Z")


def ring():
    """Middle, radius and direction of the outer ring on the router's cover."""
    o = O["AST_009_router_mark_outer"]
    v = [o.matrix_world @ p.co for p in o.data.vertices]
    back = O["AST_009_Router"].matrix_world.translation
    c = sum(v, Vector()) / len(v)
    a = v[0] - c
    n = max((a.cross(p - c) for p in v), key=lambda x: x.length).normalized()
    front = Vector((0, -1, 0))
    front.rotate(O["AST_009_Router"].matrix_world.to_quaternion())
    n = n if n.dot(front) > 0 else -n
    radii = [(p - c).length for p in v]
    print("RING", c[:], min(radii), max(radii), n[:], "router", back[:])
    return c, max(radii), n


m = master.data
film = {"monitor-left": film07, "webcam": film08}.get(item, lambda: film)()
end = goal()
start = (master.matrix_world.translation.copy(), master.matrix_world.to_quaternion(), 36 / m.lens, m.shift_x, m.shift_y)
subject = {"spark": None, "webcam": "AST_008_Webcam", "monitor-left": "AST_007_Screen", "router": "AST_009_router_mark_outer"}[item]
subject = O[subject].matrix_world.translation.copy() if subject else end[0] + end[1] @ Vector((0, 0, -end[5]))
if item == "router":
    subject = ring()[0]
far0, far1 = (subject - start[0]).length, (subject - end[0]).length


END, start_focus = end, far0
ease = lambda t: t * t * t * (t * (6 * t - 15) + 10)


def place(f):
    t = min(1, f / (FLOW["join"] if FLOW else COUNT))
    e = ease(t)
    mix = lambda a, b: a + (b - a) * e
    T = story_at(f)
    end = goal(T) if FLOW else END
    if item == "monitor-left":
        k = e
        near = start_focus * (1 - e) + end[5] * e
    else:
        far = (subject - end[0]).length
        near = far0 ** (1 - e) * far ** e  # an even zoom: no rush at the end
        k = (far0 - near) / (far0 - far)
        near = near / far * end[5]
    if item == "spark":
        for i, pad in enumerate(film["pads"]):
            film["show"](pad, film["glow_at"](SPARK_T + T, i) * e)
    q = start[1].slerp(end[1], k)
    cam.location, cam.rotation_euler = start[0].lerp(end[0], k), q.to_euler()
    data.sensor_width = 36
    data.lens, data.shift_x, data.shift_y = 36 / mix(start[2], end[2]), mix(start[3], end[3]), mix(start[4], end[4])
    data.dof.focus_distance, data.dof.aperture_fstop = near, 22 * (end[6] / 22) ** e
    bpy.context.view_layer.update()


import kit as K  # noqa: E402
K.S = S
K.setup(int(w), int(h), int(samples))
S.render.use_compositing = False
look1 = S.view_settings.look
live_screens.turn_off()
quads, cams, rings = {}, {}, {}
for f in range(1, COUNT + 1):
    place(f)
    quads[f] = live_screens.corners(S, cam)
    cams[f] = {"matrix": [list(r) for r in cam.matrix_world], "lens": data.lens, "shift": [data.shift_x, data.shift_y], "focus": data.dof.focus_distance, "stop": data.dof.aperture_fstop, "T": story_at(f)}
    if todo == "none":
        v = world_to_camera_view(S, cam, subject)
        print(f"SEEN {f} {v.x:.4f} {1 - v.y:.4f} {1 / (v.z * 36 / data.lens):.4f}")
    if item == "router":
        c, r, n = ring() if f == 1 else (c, r, n)
        side = n.cross(Vector((0, 0, 1))).normalized()
        q = [world_to_camera_view(S, cam, p) for p in (c, c + side * r, c - side * r)]
        rings[f] = [q[0].x, 1 - q[0].y, abs(q[1].x - q[2].x) / 2]
frame = left_frame() if item == "monitor-left" else Matrix.Translation(O["AST_008_Webcam"].matrix_world.translation)
json.dump({"frame": [list(r) for r in frame], "cams": cams}, open(os.path.join(out, "cams.json"), "w"))
live_screens.save(os.path.join(out, "screens.json"), quads)
if rings:
    json.dump(rings, open(os.path.join(out, "ring.json"), "w"))
for f in range(1, COUNT + 1) if todo == "all" else map(int, todo.split(",")) if todo != "none" else ():
    a, b = (os.path.join(out, f"{k}_{f:04d}.png") for k in "ab")
    if os.path.exists(b) or (item == "monitor-left" and f > FLOW["join"]):  # after that only the film's own set is seen
        continue
    t0 = time.time()
    place(f)
    S.view_settings.look = look0
    S.render.filepath = a
    bpy.ops.render.render(write_still=True)
    S.view_settings.look = look1
    bpy.data.images["Render Result"].save_render(b, scene=S)
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", item)
