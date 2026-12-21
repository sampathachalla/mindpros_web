"""Scene 03, Step 03 camera: from the open processor down to the die, then into the microscopic world.

The whole move is one continuous path in die space (cm, from the center of the die surface). Up to SWAP it is shown on
the real die. After SWAP it is shown on the microscopic world, which is the same space SCALE times larger. Both sides
share one path, so direction, speed and framing match by construction. Plain math, no Blender needed.
"""
import math

import s01_tour_path as s01
from s03_path import pose

START, SWAP, SETTLE = 660, 686, 726   # SETTLE is past this step, so the camera is still moving at frame 720
SURFACE = (0.0, 0.0, 3.122)           # die surface in the open processor
SCALE, ORIGIN = 20.0, (0.0, 0.0, -1500.0)
DIAGONAL = math.sqrt(0.5)
PAD, PAD_TOP = 0.62, 0.009            # landing pad: distance from the die center along the pathway, height above the die
SPEED = 0.013                         # forward travel along the pathway per frame
CLOSE, CLOSE_DOWN = 0.125, 52.0       # distance and downward angle at the swap
WIDE, WIDE_DOWN = 3.3, 30.0          # and at SETTLE


def ease(frame, start, end):
    t = min(max((frame - start) / (end - start), 0), 1)
    return t * t * (3 - 2 * t)


def subject(frame):
    """The point on the pathway that the camera follows. It moves steadily from the die's front corner to the core."""
    r = (PAD - SPEED * (frame - SWAP)) * DIAGONAL
    return (-r, -r, PAD_TOP)


def shot(frame):
    """Camera position, view direction, distance and subject in die space."""
    heading, down, log_distance, x, y, across, height = pose(frame)
    away, near = ease(frame, SWAP, SETTLE), ease(frame, START, SWAP)
    mix = lambda a, b, e: a + (b - a) * e
    heading = mix(mix(heading, 45, near), 48, away)
    down = mix(mix(down, CLOSE_DOWN, near), WIDE_DOWN, away)
    log_distance = mix(mix(log_distance, math.log(CLOSE), near), math.log(WIDE), away)
    across, height = mix(across, 0.5, near), mix(mix(height, 0.5, near), 0.22, away)
    depth = math.exp(log_distance)
    # Slide from the old subject to the pathway in proportion to the distance, so nothing swings through the frame.
    keep = (1 - near) * depth / math.exp(pose(frame)[2])
    path = subject(frame)
    old = (x - SURFACE[0], y - SURFACE[1], 0.36 - SURFACE[2])
    first = subject(START)
    point = tuple(p + keep * (o - f) for p, o, f in zip(path, old, first))
    if frame == START:
        point = old
    t, p = math.radians(heading), math.radians(down)
    forward = (math.sin(t) * math.cos(p), math.cos(t) * math.cos(p), -math.sin(p))
    right, up = s01._axes(forward)
    sideways = (across - 0.5) * 2 * s01.HALF_WIDTH * depth
    upward = (height - 0.5) * 2 * s01.HALF_WIDTH * 9 / 16 * depth
    eye = tuple(s - depth * f - sideways * r - upward * u for s, f, r, u in zip(point, forward, right, up))
    return eye, forward, depth, path


def to_world(point, frame):
    if frame <= SWAP:
        return tuple(p + s for p, s in zip(point, SURFACE))
    return tuple(p * SCALE + o for p, o in zip(point, ORIGIN))


def camera(frame):
    """Camera and aim in the scene."""
    eye, forward, depth, _ = shot(frame)
    return to_world(eye, frame), to_world(tuple(e + depth * f for e, f in zip(eye, forward)), frame)


def footprint(frame, height=PAD_TOP):
    """Where the frame corners meet the pad plane: distance along the pathway and sideways from it."""
    eye, forward, _, _ = shot(frame)
    right, up = s01._axes(forward)
    result = []
    for i in (-1, 1):
        for j in (-1, 1):
            ray = [f + i * s01.HALF_WIDTH * r + j * s01.HALF_WIDTH * 9 / 16 * u for f, r, u in zip(forward, right, up)]
            t = (height - eye[2]) / ray[2]
            x, y = eye[0] + t * ray[0], eye[1] + t * ray[1]
            result.append((-(x + y) * DIAGONAL, (x - y) * DIAGONAL))
    return result


if __name__ == "__main__":
    from s03_path import camera as old
    print("JOIN", [round(math.dist(a, b), 6) for a, b in zip(camera(START), old(START))])
    before = None
    for frame in range(659, 722):
        eye, forward, depth, path = shot(frame) if frame >= START else (tuple(c - s for c, s in zip(old(frame)[0], SURFACE)), None, None, None)
        if forward:
            flat = lambda p: tuple(round(v, 2) for v in s01.project(eye, tuple(e + f for e, f in zip(eye, forward)), p))
            turn = math.degrees(math.acos(min(1, sum(a * b for a, b in zip(forward, before[1]))))) if before[1] else 0
            print(frame, "d %.3f z %.3f" % (depth, eye[2]), "travel %.1f%%" % (100 * math.dist(eye, before[0]) / depth), "turn %.2f" % turn,
                  "path", flat(path), "core", flat((0, 0, 0)), "corners F", flat((-.9, -.9, 0)), "L", flat((-.9, .9, 0)), "R", flat((.9, -.9, 0)), "rear", flat((.9, .9, 0)))
        before = (eye, forward)
    for f in range(SWAP - 2, SWAP + 4):
        print("FOOTPRINT", f, [(round(a - PAD, 3), round(b, 3)) for a, b in footprint(f)])