"""Scene 02 setup: extend the Scene 01 copy to frame 540. Nothing else is changed. Saves the working copy in place.

blender -b --factory-startup --python-exit-code 1 --python s02_step00_setup.py -- <Scene 02 working .blend>
"""
import os
import sys

import bpy

path = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
folder = os.path.join("LCG_01", "Scene_02", "working")
if os.path.basename(path) != "LCG01_S02_WORKING_v001.blend" or folder not in path:
    raise SystemExit(f"This is not the Scene 02 working copy: {path}")
bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
if os.path.normcase(bpy.data.filepath) != os.path.normcase(path):
    raise SystemExit(f"Blender has {bpy.data.filepath} open instead")
print("WORKING IN", bpy.data.filepath)

scene = bpy.context.scene
if scene.frame_end != 360:
    raise SystemExit(f"Expected Scene 01 to end at frame 360, found {scene.frame_end}")
scene.frame_end = 540
scene.frame_set(361)
bpy.ops.wm.save_mainfile(check_existing=False)
print("SAVED", bpy.data.filepath, scene.frame_start, scene.frame_end)
