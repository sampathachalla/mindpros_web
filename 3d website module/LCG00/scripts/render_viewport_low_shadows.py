"""Viewport render of LCG00 for checking the movement: only the strongest lights keep their shadows. Never saves the .blend.
blender LCG00_desk_parts_v002.blend -P render_viewport_low_shadows.py -- OUT_FOLDER KEEP
KEEP = how many lights keep a shadow. Frames already in the folder are skipped, so run it again to continue."""
import ctypes
import sys
import time
import traceback
from pathlib import Path

import bpy

OUT, KEEP = Path(sys.argv[-2]), int(sys.argv[-1])
OUT.mkdir(parents=True, exist_ok=True)
log = open(OUT / "log.txt", "a", buffering=1)


def run():
    try:
        s = bpy.context.scene
        r = s.render
        first, last = s.frame_start, s.frame_end
        lights = [o for o in s.objects if o.type == "LIGHT"]
        peak = dict.fromkeys(lights, 0)
        for f in range(first, last + 1, 60):        # the light strengths are animated
            s.frame_set(f)
            for o in lights:
                peak[o] = max(peak[o], o.data.energy)
        keep = sorted(lights, key=lambda o: -peak[o])[:KEEP]
        for o in lights:
            o.data.use_shadow = o in keep
        win = bpy.context.window_manager.windows[0]
        area = max((a for a in win.screen.areas if a.type == "VIEW_3D"), key=lambda a: a.width * a.height)
        sp = area.spaces.active
        sp.region_3d.view_perspective, sp.shading.type = "CAMERA", "RENDERED"
        sp.overlay.show_overlays = sp.show_gizmo = False
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
        r.image_settings.file_format = "PNG"
        r.use_overwrite = False
        r.filepath = str(OUT / "f_")
        s.frame_step = 1
        log.write(f"START {time.strftime('%H:%M:%S')} frames {first}-{last}, shadows kept on {[o.name for o in keep]} of {len(lights)} lights\n")
        t = time.time()
        with bpy.context.temp_override(window=win, area=area, region=next(x for x in area.regions if x.type == "WINDOW")):
            bpy.ops.render.opengl(animation=True, view_context=True)
        log.write(f"DONE {time.strftime('%H:%M:%S')} {(time.time() - t) / 60:.1f} minutes\n")
    except Exception:
        log.write("Error\n" + traceback.format_exc())
    log.close()
    bpy.ops.wm.quit_blender()


ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # no sleep while this runs
bpy.app.timers.register(run, first_interval=5)
