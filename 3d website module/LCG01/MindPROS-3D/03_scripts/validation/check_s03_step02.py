"""Check Scene 03 Step 02 and compare frames 1-585 with the previous checkpoint. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step02.py -- <new .blend> <previous .blend>
"""
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, screen

new, previous = sys.argv[sys.argv.index("--") + 1:]
FIRST, LAST = 586, 660
SEATED = ("PROC_CARRIER_LANDING", "PROC_CONTACT_PLATE")  # new parts that belong to the substrate and the contacts
LAYERS = {  # top to bottom: the part that moves, and the parts that show the layer
    "cover": ("PROC_LAYER_HEAT_SPREADER", ["PROC_SPREADER_BODY", "PROC_SPREADER_SURFACE"]),
    "thermal": ("PROC_MOUNT_THERMAL_INTERFACE", ["PROC_THERMAL_LAYER"]),
    "die": ("PROC_MOUNT_SILICON_DIE", ["PROC_DIE_BODY"]),
    "carrier": ("PROC_MOUNT_DIE_SUBSTRATE", ["PROC_CARRIER", "PROC_DIE_UNDERFILL", "PROC_CARRIER_CAPACITORS", "PROC_DIE_LANDING"]),
    "frame": ("PROC_LAYER_FRAME", ["PROC_FRAME", "PROC_GASKET", "PROC_CHANNEL_FLOOR", "PROC_LIGHT_CHANNEL"]),
    "substrate": ("PROC_LAYER_SUBSTRATE", ["PROC_SUBSTRATE", "PROC_CONTACTS_PERIMETER", "PROC_CARRIER_LANDING"]),
    "contacts": ("PROC_LAYER_CONTACTS", ["PROC_CONTACTS_UNDERSIDE", "PROC_CONTACT_PLATE"]),
}
ALL = ["TEAM", "SYSTEM", "INFRASTRUCTURE", "MISSION", "TALENT", "PRODUCT_ENGINEERING", "AI_PROGRAM_DELIVERY",
       "DATA_CENTER_OPERATIONS"]


def contents():
    return {o.name: (o.type, o.hide_render, o.hide_viewport, o.parent and o.parent.name) for o in bpy.data.objects}


bpy.ops.wm.open_mainfile(filepath=previous, use_scripts=False)
before = contents()
names = compare(previous, new, FIRST - 1)
objects, scene = bpy.data.objects, bpy.context.scene
for frame in (1, 300, 540, FIRST - 1):
    graph_at(frame)
    now = contents()
    check(all(now[n] == before[n] for n in names), f"earlier objects or visibility changed at frame {frame}")
added = [o for o in objects if o.name not in names]
inside = [o.name for o in added if o.name in bpy.data.collections["PROCESSOR_INTERNALS"].objects]
for curve_owner in added:
    if curve_owner.type != "LIGHT":
        for frame in range(1, FIRST):
            scene.frame_set(frame) if frame in (1, 200, 400, 585) else None
            if frame in (1, 200, 400, 585):
                check(curve_owner.hide_render and curve_owner.hide_viewport, f"{curve_owner.name} is visible at frame {frame}")
print("ADDED", len(added), "INSIDE", len(inside), inside)

# ---------- fit of the closed processor ----------

graph = graph_at(600)


def span(name):
    points = corners(name, graph)
    return [f(p[i] for p in points) for i in range(3) for f in (min, max)]


for name in inside + ["PROC_SPREADER_BODY", "PROC_SUBSTRATE", "PROC_GASKET", "PROC_COVER_SEAM"]:
    print("SIZE", name, [round(v, 4) for v in span(name)])
for name in inside:
    x0, x1, y0, y1, z0, z1 = span(name)
    check(name in SEATED or max(-x0, x1, -y0, y1) < 1.43, f"{name} does not fit in the opening")
    check(name in SEATED or 0.46 <= z0 and z1 <= 0.7601, f"{name} is outside the cavity: {z0:.4f} to {z1:.4f}")
    axis = objects[name].evaluated_get(graph).matrix_world.translation
    check(math.hypot(axis.x, axis.y) < 1e-5, f"{name} does not turn around the shared axis")
    if not name.startswith(("PROC_DIE_REGION", "PROC_DIE_MEMORY")):  # these fill one corner of the die each
        check(abs(x0 + x1) < 2e-3 and abs(y0 + y1) < 2e-3, f"{name} is off the shared axis")
check(span("PROC_THERMAL_LAYER")[4] >= max(span(n)[5] for n in inside if n.startswith("PROC_DIE")), "the thermal layer cuts into the die")
check(span("PROC_THERMAL_LAYER")[5] <= span("PROC_SPREADER_BODY")[4] + 1e-4, "the thermal layer cuts into the cover")
check(span("PROC_CARRIER")[5] <= span("PROC_DIE_BODY")[4] + 1e-4, "the carrier cuts into the die")


def tree(name, graph):
    item = objects[name].evaluated_get(graph)
    mesh = item.to_mesh()
    result = BVHTree.FromPolygons([item.matrix_world @ v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])
    item.to_mesh_clear()
    return result


def overlaps(graph, label):
    trees = {layer: [(n, tree(n, graph)) for n in parts] for layer, (_, parts) in LAYERS.items()}
    trees["socket"] = [(n, tree(n, graph)) for n in ("SOCKET_BASE", "SOCKET_CONTACTS", "RESISTORS")]
    order = list(trees)
    resting = height(graph, "substrate") - rest["substrate"] < 1e-4  # it touches the socket and contacts until it lifts
    hits = [(a, b) for i, upper in enumerate(order) for lower in order[i + 1:] for a, ta in trees[upper] for b, tb in trees[lower]
            if not (resting and upper == "substrate") and ta.overlap(tb)]
    check(not hits, f"layers cut into each other at {label}: {hits}")

under, _, _, _ = tree("PROC_SPREADER_BODY", graph).ray_cast((0.4, 0.3, 0.6), (0, 0, 1))
print("COVER UNDERSIDE at", under and round(under.z, 3))
check(under and under.z < 0.8, "the cover has no closed underside")

# ---------- every frame ----------

def height(graph, layer):
    return objects[LAYERS[layer][0]].evaluated_get(graph).matrix_world.translation.z


def seen(points, graph, eye):
    """Share of the points the camera can see, inside the frame and not covered."""
    count = 0
    for p in points:
        way, spot = p - eye, world_to_camera_view(scene, scene.camera, p)
        count += 0 < spot.x < 1 and 0 < spot.y < 1 and not scene.ray_cast(graph, eye, way.normalized(), distance=way.length - 0.02)[0]
    return count / len(points)


rest = {layer: height(graph, layer) for layer in LAYERS}
pairs = [("PROC_LAYER_FRAME", "PROC_LAYER_LIGHT_CHANNEL"), ("PROC_LAYER_SUBSTRATE", "PROC_CONTACTS_PERIMETER")]
track, empty, heights, seam = [], [], [], []
values = {}
for frame in range(580, LAST + 1):
    graph = graph_at(frame)
    camera = scene.camera.evaluated_get(graph)
    eye, turn = camera.matrix_world.translation.copy(), camera.matrix_world.to_quaternion()
    track.append((eye, turn, eye.length))
    for key, value in [("signal_glow", objects["CTRL_LIGHTING"].evaluated_get(graph)["signal_glow"])] + [
            (k, objects["CTRL_PROCESSOR"].evaluated_get(graph)[k]) for k in ("response", "seam_level")] + [
            ("die light / 220", objects["LIGHT_DIE_REFLECTION"].evaluated_get(graph).data.energy / 220)] + [
            (n, objects[f"CTRL_MODULE_{n}"].evaluated_get(graph)["selected"]) for n in ALL if "selected" in objects[f"CTRL_MODULE_{n}"]]:
        values.setdefault(key, []).append(value)
    if frame < FIRST:
        continue
    check(camera.data.lens == 40, f"the lens zooms at frame {frame}")
    lifts = [height(graph, layer) - rest[layer] for layer in LAYERS]
    heights.append((frame, *lifts))
    check(frame > 600 or max(map(abs, lifts)) < 1e-5, f"a layer moves before frame 601 ({frame})")
    check(all(a >= b - 1e-5 for a, b in zip(lifts, lifts[1:])), f"a layer catches up with the one above at frame {frame}")
    check(abs(lifts[-1]) < 1e-5, f"the lower contacts move at frame {frame}")
    for a, b in pairs:
        a, b = (objects[n].evaluated_get(graph).matrix_world.translation.z for n in (a, b))
        check(abs(a - b) < 1e-5, f"{pairs} separate at frame {frame}")
    if frame >= 600:
        check(all(not objects[n].hide_render for n in inside), f"internals are hidden at frame {frame}")
    if frame in (600, 601, 606, 621, 623, 626, 629, 632, 636, 640, 645, 650, LAST):
        overlaps(graph, frame)
    lit = 0
    for n in ALL:
        o = objects[f"SIGNAL_{n}"].evaluated_get(graph)
        end, head, way = objects[f"PATHWAY_{n}"]["path_length"], o["pulse_head"], o["pulse_direction"]
        lit += max(0.0, min(end, max(head, head - way * 2.4)) - max(0.0, min(head, head - way * 2.4))) > 0.3
    if not lit:
        empty.append(frame)
    if frame in (586, 600, 601, 605, 610, 615, 620, 625, 630, 635, 640, 645, 650, 655, LAST):
        share = seen([p for n in ("PROC_DIE_FRAMES", "PROC_DIE_PADS") for p in corners(n, graph)][::23], graph, eye) if frame >= 600 else 0
        line = f"FRAME {frame} lifts {[round(v, 2) for v in lifts]} die {share:.0%}"
        if frame >= 625:
            views = {layer: (screen(parts, graph), seen([p for n in parts for p in corners(n, graph)][::7], graph, eye)) for layer, (_, parts) in LAYERS.items()}
            for layer, (b, part) in views.items():
                line += f"\n   {layer} {b[0]:.2f}-{b[1]:.2f}/{b[2]:.2f}-{b[3]:.2f} seen {part:.0%}"
                check(frame != 645 or part > 0.03, f"the {layer} layer can't be seen at frame {frame}")
        ahead = -camera.matrix_world.to_3x3().col[2]
        print(line, f"down {math.degrees(math.asin(-ahead.z)):.0f} heading {math.degrees(math.atan2(ahead.x, ahead.y)):.0f} distance {eye.length:.1f}")
        check(frame > 601 or share == 0, f"the die can be seen at frame {frame}, before the cover opens")
        check(frame < 650 or share > 0.9, f"the die is covered at frame {frame}: {share:.0%}")
die = screen(["PROC_DIE_BODY"], graph)
check(die[0] > 0.45, "the die reaches into the text space")
point = objects["PROC_DIE_BODY"].evaluated_get(graph).matrix_world.translation.copy()
point.z += 0.06 + 0.02
lamp = objects["LIGHT_DIE_REFLECTION"].evaluated_get(graph).matrix_world
look = point - eye
look.z = -look.z
off = math.degrees(look.angle(lamp.translation - point))
aimed = math.degrees((point - lamp.translation).angle(-lamp.to_3x3().col[2]))
blocked = scene.ray_cast(graph, point, look.normalized(), distance=15)[0]
print(f"REFLECTION off by {off:.1f} degrees, light aimed within {aimed:.1f} degrees, blocked {blocked}")
check(off < 2 and aimed < 2 and not blocked, "the die does not mirror the soft light into the camera")
ramp = next(n for n in bpy.data.materials["MAT_DIE_SILICON"].node_tree.nodes if n.type == "VALTORGB").color_ramp
print("SILICON COLORS", [(round(e.position, 2), [round(v, 3) for v in e.color[:3]]) for e in ramp.elements])
check(len(ramp.elements) == 5 and max(max(e.color[:3]) for e in ramp.elements) < 0.5, "the silicon color ramp is wrong")
print("DIE WIDTH", round((die[1] - die[0]) * 1920), "px")
for i, label in enumerate(LAYERS, 1):
    speed = [b[i] - a[i] for a, b in zip(heights, heights[1:])]
    change = max(abs(b - a) for a, b in zip(speed, speed[1:]))
    print(f"{label.upper()} fastest {max(speed):.3f} cm/frame, largest change {change:.3f}")
    check(min(speed) > -1e-5, f"the {label} moves back down")
    check(change < 0.05, f"the {label} starts or stops abruptly")
print("FRAMES WITHOUT A SIGNAL", empty)
check(len(empty) <= 3, "the board goes quiet")
for key, v in values.items():
    step = max(abs(b - a) for a, b in zip(v, v[1:]))
    check(step < 0.45, f"{key} changes abruptly ({step:.2f} in one frame)")
    print("LEVEL", key, "range", round(min(v), 2), round(max(v), 2), "fastest", round(step, 3))
pace = [100 * (b[0] - a[0]).length / a[2] for a, b in zip(track, track[1:])]
turns = [a[1].rotation_difference(b[1]).angle * 57.2958 for a, b in zip(track, track[1:])]
print("CAMERA % of distance per frame from 580", [round(v, 1) for v in pace])
print("CAMERA degrees per frame from 580", [round(v, 2) for v in turns])
for label, v, limit in (("speed", pace, 0.6), ("rotation", turns, 0.2)):
    jump = max(abs(b - a) for a, b in zip(v, v[1:]))
    print(f"LARGEST {label} change {jump:.2f}")
    check(jump < limit, f"camera {label} jumps by {jump:.2f}")
drivers()
finish()