"""Check that the Scene 03 copy matches the approved Scene 02 and save the state at the join. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s03_step00.py -- <Scene 03 .blend> <Scene 02 final> <state.json>
"""
import json
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, corners, drivers, finish, graph_at, problems
from scene_state import capture
from blend_ops import externals, inventory

JOIN = 540
PREPARED = ["PROCESSOR_INTERNALS", "SEMICONDUCTOR_WORLD", "UNIT_CLARITY", "UNIT_FIT", "UNIT_CONTINUITY",
            "INTERNAL_CIRCUIT_PATHWAYS", "INTERNAL_LIGHTING", "INTERNAL_CAMERA_CONTROLS"]
new, approved, out = sys.argv[sys.argv.index("--") + 1:]
if os.path.exists(out):
    raise SystemExit(f"Refusing to overwrite {out}")


def describe(path):
    bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    state = capture(JOIN)
    scene = bpy.context.scene
    return state, inventory(), (scene.frame_start, scene.frame_end), externals(), {c.name for c in bpy.data.collections}


old_state, old_items, old_range, old_files, old_groups = describe(approved)
new_state, new_items, new_range, new_files, new_groups = describe(new)
for section in old_state:
    a, b = old_state[section], new_state[section]
    differing = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)) if isinstance(a, dict) else []
    check(a == b, f"{section} differs at frame {JOIN}: {differing[:5]}")
    if isinstance(a, dict):
        print(f"{section.upper()}: {len(a)} recorded, {len(differing)} different")
changed = sorted(k for k in set(old_items) | set(new_items) if old_items.get(k) != new_items.get(k))
print(f"CONTENTS: {len(old_items)} objects, materials, images, node groups and actions; {len(changed)} different")
check(not changed, f"contents differ: {changed[:8]}")
check(old_range == (1, 540) and new_range == (1, 990), f"timeline is {new_range}, Scene 02 was {old_range}")
check(old_groups <= new_groups and new_groups - old_groups <= set(PREPARED), "unexpected collections")
for name in PREPARED:
    group = bpy.data.collections.get(name)
    check(group is not None and not group.objects and group in bpy.context.scene.collection.children_recursive, f"{name} is missing or not empty")
    print("COLLECTION", name, "ready" if group is not None and not group.objects else "PROBLEM")
print("OUTSIDE FILES NEEDED:", old_files or "none", "|", new_files or "none")
check(not old_files and not new_files, "the scene depends on outside files")
compare(approved, new, JOIN)
drivers()
print("CAMERA AT JOIN", old_state["camera"])

# Room inside the assembled processor, for planning the interior
graph = graph_at(JOIN)
for o in bpy.data.objects:
    if o.name.startswith("PROC_MOUNT"):
        print("MOUNT", o.name, "height", round(o.evaluated_get(graph).matrix_world.translation.z, 3))
for name in ("PROC_CHANNEL_FLOOR", "PROC_FRAME", "PROC_GASKET", "PROC_SPREADER_BODY"):
    points = corners(name, graph)
    print("OPENING", name, "half width", round(min(max(abs(p.x), abs(p.y)) for p in points), 3))

if not problems:
    Path(out).write_text(json.dumps(old_state, indent=1) + "\n", encoding="utf-8")
finish()
