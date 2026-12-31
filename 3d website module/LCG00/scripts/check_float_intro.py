"""Measures the new start of LCG00 v003 against v002. Reads only, renders nothing.
blender -b v003.blend --factory-startup -P check_float_intro.py -- v002.blend"""
import sys
import bpy
import numpy as np
N = 510
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print(("OK   " if ok else "BAD  ") + text)


def state(f):
    S = bpy.context.scene
    S.frame_set(f)
    bpy.context.view_layer.update()
    obs = [o for o in S.objects if o.type in ("MESH", "CURVE", "FONT", "CAMERA", "LIGHT")]
    return {o.name: (np.array(o.matrix_world), o.hide_render, o.hide_viewport, o.data.energy if o.type == "LIGHT" else o.data.bevel_factor_end if o.type == "CURVE" else 0) for o in obs}


LOOKS = (1, 60, 300, 575, 900, 1300, 2000, 2700, 3100, 3556)
new = {f: state(N + f) for f in LOOKS}
last = state(N)
off, who = max((np.abs(last[n][0] - new[1][n][0]).max(), n) for n in last if not last[n][2] and not new[1][n][2])
say(off < 1e-5, f"picture {N} is the first picture of v002 (off by {off * 1000:.4f} mm, {who})")
S = bpy.context.scene
parts = [o for o in S.objects if o.name.startswith("PART_") and not o.name.endswith("_finished")]
fast, before, turn = {}, None, {}
for f in range(1, N + 2, 3):
    S.frame_set(f)
    now = {o.name: (np.array(o.matrix_world.translation), o.matrix_world.to_quaternion()) for o in parts}
    now["camera"] = (np.array(S.camera.matrix_world.translation), S.camera.matrix_world.to_quaternion())
    if before:
        for n in now:
            v = np.linalg.norm(now[n][0] - before[n][0]) * 10
            fast[n] = max(fast.get(n, (0, 0)), (v, f))
            a = np.degrees(now[n][1].rotation_difference(before[n][1]).angle)
            turn[n] = max(turn.get(n, (0, 0)), (min(a, 360 - a) * 10, f))
    before = now
top = sorted(((v[0], n, v[1]) for n, v in fast.items()), reverse=True)[:5]
say(top[0][0] < 2.2, "fastest (m/s): " + ", ".join(f"{n} {v:.2f} at {f}" for v, n, f in top))
top = sorted(((v[0], n, v[1]) for n, v in turn.items()), reverse=True)[:3]
say(top[0][0] < 200, "turns fastest (degrees/s): " + ", ".join(f"{n} {v:.0f} at {f}" for v, n, f in top))
marks = {m.name: m.frame for m in S.timeline_markers}
end = S.frame_end
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
S = bpy.context.scene
say(end == S.frame_end + N, f"{end} frames, {N} new")
say(all(marks.get(m.name) == m.frame + N for m in S.timeline_markers), "all marks moved with it")
for f in LOOKS:
    old = state(f)
    a = max(np.abs(old[n][0] - new[f][n][0]).max() for n in old)
    b = [n for n in old if old[n][1:3] != new[f][n][1:3] or abs(old[n][3] - new[f][n][3]) > 1e-3]
    say(a < 1e-4 and not b and set(old) == set(new[f]), f"picture {f} of v002 = {f + N} of v003 (off by {a * 1000:.4f} mm) {b[:3]}")
print("RESULT", "all good" if not bad else f"{bad} bad")
