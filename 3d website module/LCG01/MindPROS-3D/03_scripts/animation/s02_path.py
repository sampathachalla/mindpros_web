"""Scene 02 camera. It continues the Scene 01 path and adds eased changes on top, so the join has no jump.

Plain math, no Blender needed. Run it directly to print where everything lands in the frame.
"""
import math

import s01_tour_path as s01

JOIN = s01.END
# start, end, change in: heading, downward angle, log distance, subject x, subject y, place across and up the frame.
# Each move runs past its step's last frame, so the camera is still moving when the next step begins.
MOVES = [
    (JOIN, 406, (-14, -10, 0.02, 0, 0, -0.45, 0.03)),  # Step 01: orbit right and slide the hardware to the left
    # Step 02: move closer, lean toward the requirement chips, then follow the signals across to the capabilities
    (395, 450, (-6, -3, -0.17, 0, 0, 0, 0)),
    (395, 423, (-4, 0, 0, 0, 0, 0, 0)),  # keeps the orbit from slowing too quickly
    (395, 419, (0, 0, 0, 0, 0, 0.03, 0)),
    (409, 445, (0, 0, 0, 0, 0, -0.02, 0)),
    # Step 03: rise to a higher view while the orbit continues
    (435, 505, (-7, 13, 0.06, 0, 0, 0, 0)),
    # Step 04: straighten up and settle almost directly above the board
    (490, 552, (27, 20, 0.03, 0, 0, 0.033, 0)),
]


def pose(frame):
    values = s01._smooth(frame)
    for start, end, change in MOVES:
        t = min(max((frame - start) / (end - start), 0), 1)
        eased = t * t * (3 - 2 * t)
        values = [v + eased * c for v, c in zip(values, change)]
    return values


def camera(frame):
    heading, down, log_distance, x, y, across, height = pose(frame)
    t, p, depth = math.radians(heading), math.radians(down), math.exp(log_distance)
    forward = (math.sin(t) * math.cos(p), math.cos(t) * math.cos(p), -math.sin(p))
    right, up = s01._axes(forward)
    sideways = (across - 0.5) * 2 * s01.HALF_WIDTH * depth
    upward = (height - 0.5) * 2 * s01.HALF_WIDTH * 9 / 16 * depth
    cam = tuple(s - depth * f - sideways * r - upward * u for s, f, r, u in zip((x, y, 0.36), forward, right, up))
    return cam, tuple(c + depth * f for c, f in zip(cam, forward))


if __name__ == "__main__":
    def box(frame, spots, half):
        points = [s01.project(*camera(frame), (x + i * half[0], y + j * half[1], 0.2)) for x, y in spots for i in (-1, 1) for j in (-1, 1)]
        return "%.2f-%.2f/%.2f-%.2f" % (min(p[0] for p in points), max(p[0] for p in points),
                                        min(p[1] for p in points), max(p[1] for p in points))
    for frame in (360, 361, 365, 370, 375, 380, 385, 390, 395, 400, 405, 410, 415, 420, 425, 430, 435, 440, 445, 450, 455, 460, 465, 470, 475, 480, 485, 490, 495, 500, 505, 510, 515, 520, 525, 530, 535, 540):
        cam, aim = camera(frame)
        print(frame, "board", box(frame, [(0, 0)], (15, 12)), "chips", box(frame, s01.PLACES.values(), (1.5, 1.5)), "CPU", box(frame, [(0, 0)], (2.35, 2.35)),
              [round(v, 1) for v in cam], "down %.0f" % pose(frame)[1], "cm/frame %.2f" % math.dist(cam, camera(frame - 1)[0] if frame > 360 else s01.camera(359)[0]))
    print("JOIN GAP", math.dist(camera(360)[0], s01.camera(360)[0]))
