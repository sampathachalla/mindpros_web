"""Viewport Render Animation through the film camera. Changes nothing in the .blend file.
blender FILE --python viewport_film.py -- OUT_FOLDER LOOK STEP [first-last,first-last]"""
import sys, bpy, time, traceback
from pathlib import Path
a = sys.argv[sys.argv.index("--") + 1:]
out, look, step = Path(a[0]), a[1], int(a[2])
s = bpy.context.scene
parts = [tuple(map(int, p.split("-"))) for p in a[3].split(",")] if len(a) > 3 else [(s.frame_start, s.frame_end)]
out.mkdir(parents=True, exist_ok=True)
log = open(out / "log.txt", "w", buffering=1)

def run():
    try:
        win = bpy.context.window_manager.windows[0]
        area = max((x for x in win.screen.areas if x.type == "VIEW_3D"), key=lambda x: x.width * x.height)
        sp = area.spaces.active
        sp.region_3d.view_perspective = "CAMERA"
        sp.overlay.show_overlays = False
        sp.show_gizmo = False
        sp.shading.type = look
        if look == "SOLID":
            sp.shading.color_type = "MATERIAL"
        r = s.render
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
        r.image_settings.file_format = "PNG"
        region = next(x for x in area.regions if x.type == "WINDOW")
        for first, last in parts:
            s.frame_start, s.frame_end, s.frame_step = first, last, step
            r.filepath = str(out / "f_")
            t = time.time()
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.render.opengl(animation=True, view_context=True)
            n = len(range(first, last + 1, step))
            log.write(f"{look} {first}-{last}: {n} pictures, {(time.time() - t) / n:.2f} s each\n")
        log.write("DONE\n")
    except Exception:
        log.write("Error\n" + traceback.format_exc())
    log.close()
    bpy.ops.wm.quit_blender()

bpy.app.timers.register(run, first_interval=5)
