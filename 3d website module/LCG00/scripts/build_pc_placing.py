"""The finished computer goes from the end of LCG02's film to its place on the desk, in one shot: it starts with the film's
own camera and lights on black; the camera rises to the desk's view while the room's lights come up.
blender -b LCG00_desk_parts_v003.blend -P build_pc_placing.py -- film_end.json OUT.blend   (frames 888-950 of v003)"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

END, OUT = sys.argv[-2:]
FIRST, LAST = 888, 950
CAMERA_DONE, LIGHT_DONE = 938, 920
SIZE = 0.9                      # the page shows LCG02's film at 0.9 of the screen (story.js, middle)
FILM = Path(__file__).resolve().parents[2] / "LCG01/blend/LCG01_LCG02_one_film_v002.blend"
film = json.load(open(END))
s = bpy.context.scene
soft = lambda t: t * t * (3 - 2 * t)
part_way = lambda f, last: soft(min(1, max(0, (f - FIRST) / (last - FIRST))))

s.frame_set(FIRST)
dg = bpy.context.evaluated_depsgraph_get()
to_desk = bpy.data.objects["AST_002_case_left_glass"].evaluated_get(dg).matrix_world @ Matrix(film["part"]).inverted()

for o in s.objects:             # the cable guides are helpers, not things on the desk
    if o.name.startswith(("G_", "GUIDE_")):
        o.hide_viewport = True

# What the scene does in these frames, before anything is changed.
old = s.camera
lights = {o.data for o in s.objects if o.type == "LIGHT"}
seen = {}
for f in range(FIRST, LAST + 1):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    e = old.evaluated_get(dg)
    seen[f] = (e.matrix_world.copy(), e.data.lens, {d: d.evaluated_get(dg).energy for d in lights})

cam = bpy.data.objects.new("CAM_PLACING", bpy.data.cameras.new("CAM_PLACING"))
s.collection.objects.link(cam)
cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = old.data.sensor_width, 0.05, 1000
cam.rotation_mode = "QUATERNION"
p0, q0, _ = (to_desk @ Matrix(film["camera"])).decompose()
for f, (matrix, lens, _) in seen.items():
    k = part_way(f, CAMERA_DONE)
    p1, q1, _ = matrix.decompose()
    cam.location, cam.rotation_quaternion = p0.lerp(p1, k), q0.slerp(q1, k)
    cam.data.lens = film["lens"] * SIZE * (1 - k) + lens * k
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
s.camera = cam

for d in lights:                # the room: from dark to what it was
    d.animation_data_clear()
    for f, (_, _, energy) in seen.items():
        d.energy = energy[d] * part_way(f, LIGHT_DONE)
        d.keyframe_insert("energy", frame=f)

computer = bpy.data.collections.new("PLACING_COMPUTER")     # the film's lights shine on the computer only
for o in bpy.data.objects["ITEM_PC"].children_recursive:
    if o.type == "MESH":
        computer.objects.link(o)
with bpy.data.libraries.load(str(FILM)) as (src, dst):
    dst.lights = [x["data"] for x in film["lights"]]
glass = bpy.data.objects["AST_002_case_left_glass"]
s.frame_set(FIRST)
with bpy.data.libraries.load(str(FILM)) as (src, dst_inside):
    dst_inside.lights = [x["data"] for x in film["inside"]]
for x, d in zip(film["inside"], dst_inside.lights):     # they end as bright as the desk's own ones, which stand at the end place
    twin = bpy.data.objects.get(x["name"])
    last = seen[LAST][2].get(twin.data, 0) if twin else 0
    if twin:
        twin.data.animation_data_clear()
        twin.data.energy = 0
    d.animation_data_clear()
    d.color = x["color"]
    o = bpy.data.objects.new("FILM_" + x["name"], d)
    s.collection.objects.link(o)
    o.parent = glass
    o.matrix_parent_inverse = glass.matrix_world.inverted()
    o.matrix_basis = to_desk @ Matrix(x["matrix"])
    o.light_linking.receiver_collection = computer
    for f in seen:
        k = part_way(f, LAST)
        d.energy = x["energy"] * (1 - k) + last * k
        d.keyframe_insert("energy", frame=f)
    print("INSIDE", x["name"], round(x["energy"], 2), "->", round(last, 2))
for x, d in zip(film["lights"], dst.lights):
    d.animation_data_clear()
    d.color = x["color"]
    o = bpy.data.objects.new("FILM_" + x["data"], d)
    s.collection.objects.link(o)
    o.matrix_world = to_desk @ Matrix(x["matrix"])
    o.light_linking.receiver_collection = computer
    for f in seen:
        d.energy = x["energy"] * (1 - part_way(f, LIGHT_DONE))
        d.keyframe_insert("energy", frame=f)

s.frame_start, s.frame_end = FIRST, LAST
s.frame_set(FIRST)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, "camera from", [round(v, 2) for v in p0], "to", [round(v, 2) for v in seen[LAST][0].translation])
