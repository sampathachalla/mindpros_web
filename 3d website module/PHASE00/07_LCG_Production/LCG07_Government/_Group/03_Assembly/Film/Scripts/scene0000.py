"""LCG07 Scene0000: the contract and the credentials on the upright desk monitor (app: LCG07-Government/Scene0000.jsx).
The world, surfaces and lamps of film07.py, filmed upright. Five shots of 60 pictures, 15 per second:
Texas building itself, then the document, the building, the card and the people, each turning into its light.
  blender -b --factory-startup -P scene0000.py -- OUT W H SAMPLES all|50,110|0-119
Finished pictures are kept, so a stopped render goes on where it was. film07.py is only read."""
import math
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve()
source = (HERE.parent / "film07.py").read_text(encoding="utf-8")
assert source.count("\nmain()\n") == 1
exec(compile(source.replace("\nmain()\n", "\n"), "film07.py", "exec"))

SHOT = 60                      # pictures per shot
MIDDLE = .6                    # height in the picture at which the thing stands: the words are above it
out = lambda k: 1 - (1 - k) ** 3


def camera(pos, middle, fov, height):
    """Upright camera at pos that shows the point `middle` at the height MIDDLE."""
    c = S.camera
    far = math.dist(pos, middle)
    look = (middle[0], middle[1] + (MIDDLE - .5) * height, middle[2])
    p, q = w3(pos), w3(look)
    c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    c.data.sensor_fit, c.data.angle = "VERTICAL", fov * RAD
    c.data.clip_start, c.data.clip_end = .3, 900
    c.data.dof.use_dof, c.data.dof.focus_distance = True, far
    c.data.dof.aperture_fstop = c.data.lens / 1000 / (far * .003)


def frame(pose, n):
    shot, k = n // SHOT, (n % SHOT) / (SHOT - 1)
    if shot == 0:
        pose(20 + n / FPS, mix(18.1, 20.29, out(k)))
        for o in S.objects:
            if o.name.startswith("ribbon"):
                o.hide_render = True
        far, fov = mix(33, 30.5, out(k)), 50
        turn = mix(-.2, .05, out(k))
        camera((TX + math.sin(turn) * far, 7.5, TZ + math.cos(turn) * far), (TX, TY, TZ), fov, 2 * far * math.tan(fov * RAD / 2))
        return
    i = shot - 1
    # The object lights up in the first second and stays lit.
    pose(STORY["ht"][i] - .2 + min(1.9, k * 4), 27.8)
    e = bpy.data.objects["credential" if i == 0 else f"credential.{i:03}"]
    place(e, (STORY["hx"][i], 3.05, STORY["hallZ"]), (0, mix(-1.0, .16, out(k)), 0), mix(1., 1.06, out(k)))
    far, fov = mix(13.6, 12.4, out(k)), 36
    camera((STORY["hx"][i], 4.1, STORY["hallZ"] + far), (STORY["hx"][i], 3.05, STORY["hallZ"]), fov, 2 * far * math.tan(fov * RAD / 2))


def run_all():
    folder, w, h, samples, times = sys.argv[sys.argv.index("--") + 1:][:5]
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if times == "all":
        todo = range(SHOT * 5)
    elif "-" in times:
        a, b = map(int, times.split("-"))
        todo = range(a, b + 1)
    else:
        todo = map(int, times.split(","))
    todo = [n for n in todo if not (folder / f"f_{n:05}.png").exists()]
    read_objects()
    a = time.time()
    pose = build_city()
    K.setup(int(w), int(h), int(samples))
    S.cycles.transparent_max_bounces = 24
    S.cycles.adaptive_threshold = 1.6 / int(samples)
    print(f"BUILT in {time.time() - a:.0f} s, {len(todo)} pictures", flush=True)
    for n in todo:
        a = time.time()
        frame(pose, n)
        bpy.ops.render.render()
        save(folder, f"f_{n:05}", False)
        print(f"PICTURE {n} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


run_all()
