"""Scene 01 camera from frame 61: a close-up of each chip in turn, then the long view. Plain math, no Blender needed.

Run it directly to print where everything lands in the frame.
"""
import math

HALF_WIDTH = 0.45  # half the picture width divided by distance, for a 40 mm lens on a 36 mm sensor
PLACES = {"TEAM": (-7.8, -3.8), "SYSTEM": (-7.8, 4.6), "INFRASTRUCTURE": (-12.3, 4.6), "MISSION": (-12.3, -3.8),
          "TALENT": (12.3, -3.8), "PRODUCT_ENGINEERING": (12.3, 4.6),
          "AI_PROGRAM_DELIVERY": (7.8, 4.6), "DATA_CENTER_OPERATIONS": (7.8, -3.8)}
# Frame each close-up settles. The capability side starts later because the camera first crosses the processor.
ARRIVE = {"TEAM": 78, "SYSTEM": 108, "INFRASTRUCTURE": 138, "MISSION": 168,
          "TALENT": 216, "PRODUCT_ENGINEERING": 246, "AI_PROGRAM_DELIVERY": 276, "DATA_CENTER_OPERATIONS": 306}
DWELL = 14
FIRST, END = 72, 360
CHIP_X = 0.71  # close-ups sit right of the website text
LONG_VIEW = 348

# frame: heading, downward angle, log distance, subject x, subject y, subject's place across and up the frame
POSES = {60: (12, 39, math.log(12.4), 0, 0, 0.68, 0.5)}
TURN = {"TEAM": 7, "SYSTEM": 4, "INFRASTRUCTURE": 0, "MISSION": -3,
        "TALENT": -3, "PRODUCT_ENGINEERING": 0, "AI_PROGRAM_DELIVERY": 4, "DATA_CENTER_OPERATIONS": 6}
for _name, _frame in ARRIVE.items():
    POSES[_frame] = (TURN[_name] + 1.5, 43, math.log(10.4), *PLACES[_name], CHIP_X, 0.5)
    _stay = DWELL + 2 * (_name == "MISSION")  # the long crossing starts after Mission, so hold it a little longer
    POSES[_frame + _stay] = (TURN[_name] - 1.5, 41, math.log(9.7), *PLACES[_name], CHIP_X, 0.5)
POSES[199] = (-3, 47, math.log(16), 0, -1.0, 0.70, 0.5)
POSES[LONG_VIEW] = (0, 60, math.log(66), 0, 0, 0.70, 0.47)
POSES[LONG_VIEW + 40] = (-4, 61, math.log(74), 0, 0, 0.70, 0.47)  # keeps the camera moving past the end


def _linear(frame):
    frames = sorted(POSES)
    frame = min(max(frame, frames[0]), frames[-1])
    for a, b in zip(frames, frames[1:]):
        if a <= frame <= b:
            t = (frame - a) / (b - a)
            return [p + (q - p) * t for p, q in zip(POSES[a], POSES[b])]


_WEIGHTS = {i: 9 - abs(i) for i in range(-8, 9)}


def _smooth(frame):
    total = sum(_WEIGHTS.values())
    rows = [(w, _linear(frame + i)) for i, w in _WEIGHTS.items()]
    return [sum(w * row[k] for w, row in rows) / total for k in range(7)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _axes(forward):
    flat = math.hypot(forward[0], forward[1])
    right = (forward[1] / flat, -forward[0] / flat, 0.0)
    up = (right[1] * forward[2], -right[0] * forward[2], right[0] * forward[1] - right[1] * forward[0])
    return right, up


def project(cam, aim, point):
    d = math.dist(cam, aim)
    forward = tuple((a - c) / d for a, c in zip(aim, cam))
    right, up = _axes(forward)
    v = tuple(p - c for p, c in zip(point, cam))
    depth = _dot(v, forward)
    return 0.5 + _dot(v, right) / (2 * HALF_WIDTH * depth), 0.5 + _dot(v, up) / (2 * HALF_WIDTH * 9 / 16 * depth)


def camera(frame):
    """Camera and aim positions that put the frame's subject at its planned place in the picture."""
    heading, down, log_distance, x, y, across, height = _smooth(frame)
    t, p, depth = math.radians(heading), math.radians(down), math.exp(log_distance)
    forward = (math.sin(t) * math.cos(p), math.cos(t) * math.cos(p), -math.sin(p))
    right, up = _axes(forward)
    sideways = (across - 0.5) * 2 * HALF_WIDTH * depth
    upward = (height - 0.5) * 2 * HALF_WIDTH * 9 / 16 * depth
    subject = (x, y, 0.36)
    cam = tuple(s - depth * f - sideways * r - upward * u for s, f, r, u in zip(subject, forward, right, up))
    return cam, tuple(c + depth * f for c, f in zip(cam, forward))


def subject(frame):
    """Point the lens should focus on."""
    pose = _smooth(frame)
    return pose[3], pose[4], 0.36


if __name__ == "__main__":
    def box(frame, center, half, z=(0, 0.38)):
        points = [project(*camera(frame), (center[0] + i * half[0], center[1] + j * half[1], k))
                  for i in (-1, 1) for j in (-1, 1) for k in z]
        return "%.2f-%.2f/%.2f-%.2f" % (min(p[0] for p in points), max(p[0] for p in points),
                                        min(p[1] for p in points), max(p[1] for p in points))
    for name, start in ARRIVE.items():
        for frame in (start, start + DWELL // 2, start + DWELL):
            near = [f"{n[:6]} {box(frame, c, (1.5, 1.5))}" for n, c in PLACES.items() if n != name and math.dist(c, PLACES[name]) < 6]
            print(frame, name[:8], box(frame, PLACES[name], (1.5, 1.5)), "neighbour", *near)
    for frame in (186, 192, 199, 206, 212):
        print(frame, "processor", box(frame, (0, 0), (2.35, 2.35)), [round(v, 1) for v in camera(frame)[0]])
    for frame in (322, 328, 334, 340, 344, 348, 352, 356, 360):
        print(frame, "board", box(frame, (0, 0), (15, 12), (0,)), "modules", box(frame, (0, 0.4), (13.8, 5.7)), [round(v, 1) for v in camera(frame)[0]])
    cams = {f: camera(f) for f in range(FIRST, END + 1)}
    print("speed / distance %", [round(100 * math.dist(cams[f][0], cams[f + 1][0]) / math.dist(*cams[f]), 1) for f in range(FIRST, END, 6)])
