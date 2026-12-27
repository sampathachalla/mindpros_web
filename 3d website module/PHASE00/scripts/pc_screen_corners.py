"""Phase 00: where the PC's own screen lies in every published picture that shows it, for the live clock on it.

Reads the cameras of enter_pc.py and crossing_s01.py; the .blend is never saved. fly_to.py writes its own ("live corners").
Usage: blender -b <desk.blend> --factory-startup -P pc_screen_corners.py -- OUT_DIR
Writes desk.json (pictures 0 to 96), overview.json, overview_phone.json, exit.json and exit_phone.json.
Prints every picture in which something other than the glass stands in front of the screen.
"""
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crossing_s01 as C  # noqa: E402
import enter_pc as E  # noqa: E402
import live_screens as L  # noqa: E402

OVERVIEW, CLOSE_UP = 96, 62                 # pictures of enter_pc.py, as in publish_test_pictures.py
out = sys.argv[sys.argv.index("--") + 1]
s = bpy.context.scene
cam = bpy.data.objects.new("CAM_CORNERS", bpy.data.objects["CAM_MASTER"].data.copy())
s.collection.objects.link(cam)
s.camera = cam
for name in E.GLASS:                        # only so that the check below looks through them
    bpy.data.objects[name].hide_viewport = True
tl, tr, br, bl = L._area(L.PC, "UV_Screen", 0)
GRID = [tl.lerp(tr, u).lerp(bl.lerp(br, u), v) for u in (.03, .35, .65, .97) for v in (.02, .15, .3, .45, .6, .75, .9, .98)]


def covered():
    dg, pos, hits = bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, {}
    for p in GRID:
        q = world_to_camera_view(s, cam, p)
        if q.z <= 0 or not (0 <= q.x <= 1 and 0 <= q.y <= 1):
            continue
        d = p - pos
        hit, _loc, _n, _i, ob, _m = s.ray_cast(dg, pos, d.normalized(), distance=d.length - 0.0005)
        if hit:
            hits[ob.name] = hits.get(ob.name, 0) + 1
    return hits


def run(name, count, pose, w, h):
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    quads = {}
    for i in range(count):
        pose(i)
        bpy.context.view_layer.update()
        q = L.corners(s, cam)
        if name != "desk":
            q = {k: v for k, v in q.items() if k == "pc"}
        x, y = q.get("pc", [9] * 8)[::2], q.get("pc", [9] * 8)[1::2]
        if min(x) > 1 or max(x) < 0 or min(y) > 1 or max(y) < 0:
            q.pop("pc", None)               # outside the picture
        if q:
            quads[i] = q
        if "pc" in q and covered():
            print("COVERED", name, i, covered())
    L.save(os.path.join(out, name + ".json"), quads)
    print("CORNERS", name, len(quads), "pictures, pc in", [i for i, q in quads.items() if "pc" in q][-1:])


def enter(phone):
    return lambda i: E.set_cam(cam, (OVERVIEW + i) / 120, phone)


def leave(phone):
    back = OVERVIEW - CLOSE_UP
    return lambda i: E.set_cam(cam, (OVERVIEW - i) / 120, phone) if i <= back else C.set_cam(cam, (i - back) / 120, phone)


run("desk", OVERVIEW + 1, lambda i: E.set_cam(cam, i / 120), 1920, 1080)
run("overview", 25, enter(False), 1280, 720)
run("overview_phone", 25, enter(True), 480, 720)
run("exit", 155, leave(False), 1280, 720)
run("exit_phone", 155, leave(True), 480, 720)
