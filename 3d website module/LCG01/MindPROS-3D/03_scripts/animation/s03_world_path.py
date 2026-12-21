"""Scene 03 camera inside the microscopic world, from frame 720 on. It continues s03_dive_path.py without a jump.

Positions are in cm around CTRL_MICRO_WORLD. Plain math, no Blender needed. Run it to print where everything lands.
"""
import math

import s01_tour_path as s01
from s03_dive_path import CLOSE, CLOSE_DOWN, ORIGIN, SCALE, SETTLE, SWAP, WIDE, WIDE_DOWN, ease, shot, subject

JOIN = 720
UNITS = {"CLARITY": (11.45, -11.45), "FIT": (-11.45, 11.45), "CONTINUITY": (11.45, 11.45)}
LEVEL = 1.0  # height of the working surface of a functional unit
# start, end, then the framing to arrive at. None keeps the current value. The subject is a point in the world.
# heading, downward angle, distance, subject, place across and up the frame
MOVES = [
    # Step 04: close in on the Clarity unit, on the right, and turn until the way to Fit opens up behind it
    (JOIN, 756, (None, None, 36.0, (*UNITS["CLARITY"], LEVEL), 0.70, 0.42)),
    (JOIN, 804, (-5.0, 28.0, None, None, None, None)),
    # Step 05: follow the signal along the pathway to Fit, on the left, while the way to Continuity opens up
    (795, 823, (None, 36.0, 37.0, (*UNITS["FIT"], LEVEL), 0.28, 0.45)),
    (799, 882, (48.0, None, None, None, None, None)),
    (846, 888, (None, 32.0, 40.0, None, None, 0.42)),  # ease back so the outgoing signal and Continuity stay in view
    # Step 06: follow the signal to Continuity, on the right, then rise until all three units and their loop are in view
    (870, 894, (None, 36.0, 37.0, (*UNITS["CONTINUITY"], LEVEL), 0.70, 0.45)),
    (870, 950, (-28.0, None, None, None, None, None)),
    (901, 939, (None, 48.0, 78.0, None, 0.79, 0.69)),
    # Step 07: drift back and up to the closing view of the whole architecture, and come to rest
    (945, 990, (-34.0, 52.0, 90.0, None, None, 0.67)),
]


def pose(frame):
    away = ease(frame, SWAP, SETTLE)
    mix = lambda a, b, e: a + (b - a) * e
    values = [mix(45, 48, away), mix(CLOSE_DOWN, WIDE_DOWN, away), mix(math.log(CLOSE), math.log(WIDE), away) + math.log(SCALE),
              tuple(v * SCALE for v in subject(frame)), 0.5, mix(0.5, 0.22, away)]
    for start, end, goal in MOVES:
        e = ease(frame, start, end)
        for i, new in enumerate(goal):
            if new is None:
                continue
            if i == 2:
                new = math.log(new)
            values[i] = tuple(mix(a, b, e) for a, b in zip(values[i], new)) if i == 3 else mix(values[i], new, e)
    return values


def look(frame):
    """Camera position, view direction, distance and subject, in cm around the world's origin."""
    heading, down, log_distance, point, across, height = pose(frame)
    t, p, depth = math.radians(heading), math.radians(down), math.exp(log_distance)
    forward = (math.sin(t) * math.cos(p), math.cos(t) * math.cos(p), -math.sin(p))
    right, up = s01._axes(forward)
    sideways = (across - 0.5) * 2 * s01.HALF_WIDTH * depth
    upward = (height - 0.5) * 2 * s01.HALF_WIDTH * 9 / 16 * depth
    eye = tuple(s - depth * f - sideways * r - upward * u for s, f, r, u in zip(point, forward, right, up))
    return eye, forward, depth, point


def camera(frame):
    """Camera and aim in the scene."""
    eye, forward, depth, _ = look(frame)
    return tuple(e + o for e, o in zip(eye, ORIGIN)), tuple(e + depth * f + o for e, f, o in zip(eye, forward, ORIGIN))


def on_screen(frame, point):
    eye, forward, _, _ = look(frame)
    return s01.project(eye, tuple(e + f for e, f in zip(eye, forward)), point)


if __name__ == "__main__":
    print("JOIN", math.dist(look(JOIN)[0], [v * SCALE for v in shot(JOIN)[0]]))
    before = None
    for frame in range(719, 991):
        eye, forward, depth, _ = look(frame)
        if before and (frame % 5 == 0 or frame in (721, 722, 723)):
            turn = math.degrees(math.acos(min(1, sum(a * b for a, b in zip(forward, before[1])))))
            print(frame, "d %.1f heading %.0f" % (depth, pose(frame)[0]), "travel %.1f%%" % (100 * math.dist(eye, before[0]) / depth), "turn %.2f" % turn,
                  *("%s(%.2f,%.2f)" % (n[:3], *on_screen(frame, (*c, LEVEL))[:2]) for n, c in UNITS.items()), "core(%.2f,%.2f)" % on_screen(frame, (0, 0, 0.5))[:2],
                  "input corner(%.2f,%.2f)" % on_screen(frame, (14.7, -14.7, 0.8))[:2], "region L %.2f R %.2f" % (on_screen(frame, (5.2, -5.2, 0.6))[0], on_screen(frame, (14.8, -5.2, .6))[0]))
        before = (eye, forward)