"""LCG05: look at one section film of film05c.py in Blender, without rendering. Builds the film's scene and
moves its pose and camera with the timeline (frame 0 to the film's last picture, 30 fps), in the camera view
with material preview. Press Space to play, or drag the timeline.
  blender --factory-startup -P view05c.py -- sol01      (sol01..sol03, net, ai01..ai04)"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film05c as M  # noqa: E402

# In the open window a script's context has no selection: film05b reads the view layer's instead (here only).
_src = Path(M.B.__file__).read_text(encoding="utf-8")
_src = _src.replace("bpy.context.selected_objects", "[o for o in bpy.context.view_layer.objects if o.select_get()]")
_src = _src.replace("bpy.context.object", "bpy.context.view_layer.objects.active")
exec(compile(_src, M.B.__file__, "exec"), M.B.__dict__)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAME = args[0] if args else "sol01"
(W, H), N = M.B.SIZE[NAME[:3]], M.B.COUNT[NAME[:3]]

def show():
    """Once the window is open (the build needs its context): build, camera view, material preview, play."""
    win = bpy.context.window_manager.windows[0]
    view = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in view.regions if r.type == "WINDOW")
    with bpy.context.temp_override(window=win, screen=win.screen, area=view, region=region):
        pose = getattr(M, NAME)()
        M.K.setup(W, H, 16)
        S = M.K.S
        S.render.film_transparent = True
        cam = M.fitted(NAME, pose, W / H)
    S.frame_start, S.frame_end, S.render.fps = 0, N - 1, 30

    def step(scene, *_):
        p = min(1, max(0, scene.frame_current / (N - 1)))
        pose(p)
        cam(p)

    bpy.app.handlers.frame_change_post.append(step)
    S.frame_set(0)
    step(S)
    bpy.app.timers.register(play, first_interval=0.5)


def play():
    """The build can reset the window: find it again, then camera view, material preview and play."""
    win = bpy.context.window_manager.windows[0]
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.shading.type = "MATERIAL"
            space.overlay.show_overlays = False
            with bpy.context.temp_override(window=win, area=area):
                bpy.ops.screen.animation_play()
            break
    print(f"VIEW {NAME}: {N} pictures, playing", flush=True)


bpy.app.timers.register(show, first_interval=1.5)
