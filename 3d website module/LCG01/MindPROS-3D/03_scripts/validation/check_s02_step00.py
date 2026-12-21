"""Check that the Scene 02 copy matches the approved Scene 01 and save the state at the join. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_s02_step00.py -- <Scene 02 .blend> <Scene 01 final> <state.json>
"""
import json
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, drivers, finish, problems
from scene_state import capture
from blend_ops import externals, inventory

JOIN = 360
new, approved, out = sys.argv[sys.argv.index("--") + 1:]
if os.path.exists(out):
    raise SystemExit(f"Refusing to overwrite {out}")


def describe(path):
    bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    state = capture(JOIN)
    return state, inventory(), (bpy.context.scene.frame_start, bpy.context.scene.frame_end), externals()


old_state, old_items, old_range, old_files = describe(approved)
new_state, new_items, new_range, new_files = describe(new)
for section in old_state:
    a, b = old_state[section], new_state[section]
    differing = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)) if isinstance(a, dict) else []
    check(a == b, f"{section} differs at frame {JOIN}: {differing[:5]}")
    if isinstance(a, dict):
        print(f"{section.upper()}: {len(a)} recorded, {len(differing)} different")
changed = sorted(k for k in set(old_items) | set(new_items) if old_items.get(k) != new_items.get(k))
print(f"CONTENTS: {len(old_items)} objects, materials, images, node groups and actions; {len(changed)} different")
check(not changed, f"contents differ: {changed[:8]}")
check(old_range == (1, 360) and new_range == (1, 540), f"timeline is {new_range}, Scene 01 was {old_range}")
print("OUTSIDE FILES NEEDED:", old_files or "none", "|", new_files or "none")
check(not old_files and not new_files, "the scene depends on outside files")
compare(approved, new, JOIN)
drivers()
camera = old_state["camera"]
print("CAMERA AT JOIN", camera)
if not problems:
    Path(out).write_text(json.dumps(old_state, indent=1) + "\n", encoding="utf-8")
finish()
