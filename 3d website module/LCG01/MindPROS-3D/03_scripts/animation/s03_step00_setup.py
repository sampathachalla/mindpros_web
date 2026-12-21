"""Scene 03 setup: extend the Scene 02 copy to frame 990 and add empty collections. Nothing else is changed.

blender -b --factory-startup --python-exit-code 1 --python s03_step00_setup.py -- <Scene 03 working .blend>

Anything added to these collections later must stay hidden (hide_render and hide_viewport keyed) until its reveal.
"""
import os
import sys

import bpy

path = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
folder = os.path.join("LCG_01", "Scene_03", "working")
if os.path.basename(path) != "LCG01_S03_WORKING_v001.blend" or folder not in path:
    raise SystemExit(f"This is not the Scene 03 working copy: {path}")
bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
if os.path.normcase(bpy.data.filepath) != os.path.normcase(path):
    raise SystemExit(f"Blender has {bpy.data.filepath} open instead")
print("WORKING IN", bpy.data.filepath)

scene = bpy.context.scene
if scene.frame_end != 540:
    raise SystemExit(f"Expected Scene 02 to end at frame 540, found {scene.frame_end}")

# PROCESSOR_INTERNALS (internal layers) and SEMICONDUCTOR_WORLD (microscopic environment) already exist and are empty.
for parent, names in (("FUNCTIONAL_UNITS", ("UNIT_CLARITY", "UNIT_FIT", "UNIT_CONTINUITY")),
                      ("CIRCUIT_PATHWAYS", ("INTERNAL_CIRCUIT_PATHWAYS",)),
                      ("LIGHTING", ("INTERNAL_LIGHTING",)), ("CAMERAS", ("INTERNAL_CAMERA_CONTROLS",))):
    for name in names:
        bpy.data.collections[parent].children.link(bpy.data.collections.new(name))

scene.frame_end = 990
scene.frame_set(541)
bpy.ops.wm.save_mainfile(check_existing=False)
print("SAVED", bpy.data.filepath, scene.frame_start, scene.frame_end)
