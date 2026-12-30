"""Quick preview of the PC build with real pictures between the frames, so the page can play it slowly without steps.
The .blend is only read. Picture n is frame n / PARTS. The camera stays where it is at frame HOLD: the move into the
PC after it is not played. Existing pictures are kept.

  blender -b LCG01_pc_build_v004.blend --factory-startup -P render_between.py -- OUT
"""
import sys
from pathlib import Path

import bpy

PARTS, LAST, HOLD = 3, 269, 262

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
s.frame_set(HOLD)
cam = s.camera
place, lens = cam.matrix_world.copy(), cam.data.lens
for n in range(LAST * PARTS + 1):
    path = out / f"frame_{n:04}.png"
    if path.exists():
        continue
    frame, part = divmod(n, PARTS)
    if n > HOLD * PARTS and (cam.animation_data or cam.constraints):
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        for c in list(cam.constraints):
            cam.constraints.remove(c)
        cam.parent = None
        cam.matrix_world, cam.data.lens = place, lens
    s.frame_set(frame, subframe=part / PARTS)
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
print("DONE", len(list(out.glob("frame_*.png"))))