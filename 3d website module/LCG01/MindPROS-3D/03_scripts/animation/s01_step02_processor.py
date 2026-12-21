"""Scene 01, Step 02: the processor wakes and is revealed, frames 31-60. Run after build_processor.py.

Existing curves are only extended, so frames 1-30 keep their motion. Saves to the path after "--".
"""
import math
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utilities"))
from mp_build import animate, drive, mirror_property, put

target = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if os.path.exists(target):
    raise SystemExit(f"Refusing to overwrite {target}")

scene, objects = bpy.context.scene, bpy.data.objects
root, strip, pulse = objects["CTRL_PROCESSOR"], objects["PROC_LIGHT_CHANNEL"], objects["CTRL_PULSE"]
BLUE = (0.06, 0.32, 1.0)
half = strip["path_length"]

# ---------- electrical activation ----------

mirror_property(strip, "perimeter_head", root)
mirror_property(objects["PROC_CONTACTS_PERIMETER"], "contact_head", root)
for ob in objects:
    if ob.name.startswith("LOGO_"):
        mirror_property(ob, "logo_strength", root)

speed = (5.3 - 0.5) / 19  # same speed as Step 01
animate(pulse, '["head"]', {40: 5.3 + speed * 10}, "LINEAR")
animate(pulse, '["strength"]', {34: 1.0, 38: 0.0}, flow=False)
# The pulse runs past the end of its path at frame 34. Hold its light there while it fades.
next(d for d in objects["LIGHT_PULSE"].animation_data.drivers
     if d.data_path.endswith("offset_factor")).driver.expression = "min(head / length, 0.999)"
animate(root, '["contact_head"]',{1: -0.2, 36: -0.2, 50: 9.4}, "LINEAR")
animate(root, '["perimeter_head"]', {1: -0.2, 40: -0.2, 50: half + 0.2}, "LINEAR")
animate(root, '["logo_strength"]', {1: 0.0, 51: 0.0, 60: 1.0}, flow=False)

# Small lights in the channel follow the strip, so the glow also falls on the metal beside it.
mesh = strip.data
position = {round(a.value, 5): v.co for a, v in zip(mesh.attributes["trace_s"].data, mesh.vertices) if v.co.x >= 0}
for number, fraction in enumerate((0.125, 0.375, 0.625, 0.875)):
    distance = half * fraction
    a = max(s for s in position if s <= distance)
    b = min(s for s in position if s > distance)
    spot = position[a].lerp(position[b], (distance - a) / (b - a))
    centered = 1.64 / max(abs(spot.x), abs(spot.y))  # keep the light over the middle of the strip
    for side, label in ((1, "R"), (-1, "L")):
        data = bpy.data.lights.new(f"LIGHT_CHANNEL_{label}{number + 1}", "POINT")
        data.color, data.shadow_soft_size, data.energy = BLUE, 0.07, 0
        ob = put(objects.new(data.name, data), "ELECTRICAL_EFFECTS", objects["PROC_LAYER_LIGHT_CHANNEL"])
        ob.location = (side * spot.x * centered, spot.y * centered, 0.45)
        drive(data, "energy", f"0.3 * min(max((head - {distance:.3f}) / 0.6, 0), 1)", head=(root, '["perimeter_head"]'))

# ---------- studio reflection ----------

data = bpy.data.lights.new("LIGHT_SWEEP", "AREA")
data.shape, data.size, data.size_y, data.color = "RECTANGLE", 2.2, 10, (1.0, 0.97, 0.93)
data.energy = 0
sweep = put(objects.new("LIGHT_SWEEP", data), "LIGHTING")
track = sweep.constraints.new("TRACK_TO")
track.target, track.track_axis, track.up_axis = root, "TRACK_NEGATIVE_Z", "UP_Y"
animate(sweep, "location", {1: (-2.5, 15, 12), 48: (-2.5, 15, 12), 60: (9.5, 14.5, 12)}, "LINEAR")
animate(data, "energy", {1: 0.0, 46: 0.0, 53: 200.0, 60: 200.0}, flow=False)
animate(objects["CTRL_LIGHTING"], '["master_intensity"]', {40: 0.62, 50: 0.50, 60: 0.50})

# ---------- camera ----------

animate(objects["CTRL_CAMERA"], "location", {40: (-1.65, -8.4, 3.9), 50: (-3.0, -9.0, 6.4), 60: (-4.4, -9.9, 8.6)})
animate(objects["CTRL_CAMERA_TARGET"], "location", {40: (-1.5, -2.2, 0.2), 50: (-1.75, -1.0, 0.55), 60: (-2.4, -0.5, 0.8)})

# Focus leaves the pulse and settles on the processor. The object sits at the origin while the constraint is full.
focus = objects["CTRL_FOCUS"]
animate(focus, "location", {1: (0, -0.2, 0.95)})
name = focus.constraints[0].name
animate(focus, f'constraints["{name}"].influence', {1: 1.0, 35: 1.0, 48: 0.0}, flow=False)

scene.frame_set(31)
bpy.ops.wm.save_as_mainfile(filepath=target, check_existing=False, relative_remap=True)
print("SAVED", target)
