"""Scene 03 camera. It continues the Scene 02 path, so the join has no jump. Plain math, no Blender needed.

Run it directly to print where everything lands in the frame.
"""
import math

import s01_tour_path as s01
from s02_path import MOVES, camera, pose

JOIN = 540
# Same format as in s02_path.py. Scene 03 moves start after frame 540, so Scene 02 is not affected.
MOVES.extend([
    # Step 01: travel down to the processor and tilt to show its thickness. It sits low, below the title.
    (JOIN, 591, (3, -31, -1.74, 0, 0, 0.215, -0.07)),
    # Step 02: pull back and lower while the layers separate, then close in on a three-quarter view of the die
    (585, 640, (13, -11, 0.32, 0, 0, 0.06, -0.09)),
    (618, 680, (30, 1, -0.26, 0, 0, 0.15, -0.03)),
])

if __name__ == "__main__":
    def box(frame, spots, half, heights=(0.2,)):
        points = [s01.project(*camera(frame), (x + i * half[0], y + j * half[1], z)) for x, y in spots for i in (-1, 1) for j in (-1, 1) for z in heights]
        return "%.2f-%.2f/%.2f-%.2f" % (min(p[0] for p in points), max(p[0] for p in points),
                                        min(p[1] for p in points), max(p[1] for p in points))
    for frame in (539, 540, 541, 545, 550, 555, 560, 565, 570, 575, 580, 585, 590, 595, 600, 605, 610, 615, 620, 625, 630, 635, 640, 645, 650, 655, 660):
        cam, aim = camera(frame)
        distance = math.exp(pose(frame)[2])
        print(frame, "processor", box(frame, [(0, 0)], (2.35, 2.35), (0.3, 0.46)), "cover", box(frame, [(0, 0)], (1.56, 1.56), (0.95,)),
              "rear chips", box(frame, [(-7.8, 4.6), (7.8, 4.6)], (1.5, 1.5)), [round(v, 1) for v in cam],
              "down %.0f distance %.1f, %.1f%% per frame" % (pose(frame)[1], distance, 100 * math.dist(cam, camera(frame - 1)[0]) / distance))
