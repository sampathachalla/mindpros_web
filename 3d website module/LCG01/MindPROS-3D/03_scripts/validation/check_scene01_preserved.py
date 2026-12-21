"""Check that Scene 01 (frames 1-360) is unchanged in a later file. Nothing is rendered.

blender -b --factory-startup --python-exit-code 1 --python check_scene01_preserved.py -- <later .blend> <approved Scene 01 .blend>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mp_checks import check, compare, finish, graph_at

import bpy

later, approved = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=approved, use_scripts=False)
before = {o.name: (o.type, o.hide_render, o.hide_viewport) for o in bpy.data.objects}
compare(approved, later, 360)
after = {o.name: (o.type, o.hide_render, o.hide_viewport) for o in bpy.data.objects}
check(before == after, "objects or visibility changed since Scene 01 was approved")

# Scene 02 added these controls to existing materials. Each must be neutral throughout Scene 01.
NEUTRAL = {"pulse_gain": 1.0, "response": 0.0, "selected": 0.0}
for frame in range(1, 361):
    graph = graph_at(frame)
    for ob in bpy.data.objects:
        for key, value in NEUTRAL.items():
            if key in ob.keys():
                check(ob.evaluated_get(graph)[key] == value, f"{ob.name} {key} is active at frame {frame}")
finish()
