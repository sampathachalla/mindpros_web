"""Viewport render of the placing shot, two pictures for each frame. Never saves the .blend. Pictures already there are skipped.
blender LCG00_pc_placing_v001.blend -P render_pc_placing.py -- OUT_FOLDER [picture,picture,...]"""
import sys
import time
import traceback
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(args[0])
OUT.mkdir(parents=True, exist_ok=True)
log = open(OUT / "log.txt", "a", buffering=1)


def run():
    try:
        s = bpy.context.scene
        r = s.render
        room = [o for o in s.objects if o.type == "LIGHT" and not o.name.startswith("FILM_")]
        s.frame_set(s.frame_end)
        keep = sorted(room, key=lambda o: -o.data.energy)[:3]       # as in render_viewport_low_shadows.py
        # Of the film's lights the strongest outer ones keep theirs: without them the inside of the case turns white.
        s.frame_set(s.frame_start)
        film = sorted((o for o in s.objects if o.type == "LIGHT" and o.name.startswith("FILM_")), key=lambda o: -o.data.energy)
        keep += film[:int(args[2]) if len(args) > 2 else 3]
        for o in s.objects:
            if o.type == "LIGHT":
                o.data.use_shadow = o in keep
        win = bpy.context.window_manager.windows[0]
        area = max((a for a in win.screen.areas if a.type == "VIEW_3D"), key=lambda a: a.width * a.height)
        sp = area.spaces.active
        sp.region_3d.view_perspective, sp.shading.type = "CAMERA", "RENDERED"
        sp.overlay.show_overlays = sp.show_gizmo = False
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
        r.image_settings.file_format = "PNG"
        count = 2 * (s.frame_end - s.frame_start) + 1
        t = time.time()
        for i in map(int, args[1].split(",")) if len(args) > 1 else range(count):
            path = OUT / f"f_{i:04}.png"
            if path.exists():
                continue
            s.frame_set(s.frame_start + i // 2, subframe=(i % 2) / 2)
            r.filepath = str(path)
            with bpy.context.temp_override(window=win, area=area, region=next(x for x in area.regions if x.type == "WINDOW")):
                bpy.ops.render.opengl(write_still=True, view_context=True)
        log.write(f"DONE {time.strftime('%H:%M:%S')} {(time.time() - t) / 60:.1f} minutes, shadows kept on {[o.name for o in keep]}\n")
    except Exception:
        log.write("Error\n" + traceback.format_exc())
    log.close()
    bpy.ops.wm.quit_blender()


bpy.app.timers.register(run, first_interval=5)
