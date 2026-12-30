"""LCG01 with the object in the middle of the picture, so the title stands left of it and the text right of it.
The approved films (parts_apart.py, company_s01.py, philosophy_s01_v002.py) with another framing; their files are only read.

  blender -b <MW_P00_Master.blend> --factory-startup -P centered.py -- parts OUT desktop SCALE% SAMPLES FRAMES
  blender -b --factory-startup -P centered.py -- company|philosophy OUT desktop SCALE% SAMPLES FRAMES
FRAMES: "0,20,40" or "84-140". Existing pictures are kept. The page uses 40-119, 84-140 and 45-157.
"opening" (called like "parts", 0-218): nothing is taken apart, the metal lid stays on the processor.
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SCENES = Path(r"F:\mindpros\07_LCG_Production\LCG01_Identity")
sys.path[:0] = [
    str(Path(__file__).resolve().parent),
    str(SCENES / "_Group/03_Assembly/Scripts"),
    str(SCENES / "P01-C01_Hero/05_Scenes/S01_Hero/03_Blender/Scripts"),
    str(SCENES / "P02-C01_Company_Introduction/05_Scenes/S01_Company_Introduction/03_Blender/Scripts"),
    str(SCENES / "P02-C02_Operating_Philosophy/05_Scenes/S01_Operating_Philosophy/03_Blender/Scripts"),
]

# The parts as one loose group in the middle; they leave up and down, clear of the text on both sides.
# part: place, turn, turn while it drifts, where it goes (added to its place)
GROUP = {
    "board": ((.0, .03, -.22), (10, 24, 5), (6, -14, 4), (-.05, .85, .2)),
    "radiator": ((.02, .245, -.10), (62, -14, -8), (10, 10, 4), (.10, .55, .2)),
    "power": ((-.225, -.205, -.08), (16, 38, -8), (6, 12, 4), (-.30, -.60, .2)),
    "card": ((.075, -.20, .06), (-20, -24, 8), (8, 14, -5), (.05, -.65, .3)),
    "pump": ((-.150, .000, .16), (-20, 26, 6), (10, -18, 4), (-.10, -.75, .4)),
    "fan": ((.215, .045, .02), (70, 0, 30), (8, 8, 5), (.70, .30, .3)),
    "ram_a": ((.155, .165, .16), (0, 78, 98), (8, 14, 5), (.50, .40, .3)),
    "ram_b": ((-.118, .160, .16), (0, 74, 84), (8, 16, 7), (-.02, .60, .3)),
    "cpu": ((.108, -.080, .28), (-24, -18, 12), (0, 0, 0), (0, 0, 0)),
}
CPU_END = ((.0, -.012, 1.40), (-54, 0, 32))
BRIGHT = {"left": 1.3, "front": 1.6}              # opening: share of the light that is left at the end
OPENING = (.36, .86, 219)                          # opening: part of the parts film, in so many pictures
LENS = .86                                         # wider than the approved films: room for text on both sides
LENS_AT, SHIFT_AT = 7, 8                           # places in a camera key (FLAT)


def centre(scene):
    scene.FLAT = [tuple(0 if i == SHIFT_AT else v * LENS if i == LENS_AT else v for i, v in enumerate(key)) for key in scene.FLAT]


def opening(scene):
    pose = scene.pose
    first, last, count = OPENING
    scene.LID, scene.COUNT = {}, count             # the lid stays on
    # The light stays on the metal when the processor comes forward.
    scene.LAMPS = {name: (*lamp[:4], BRIGHT.get(name, lamp[4])) for name, lamp in scene.LAMPS.items()}
    scene.pose = lambda parts, cam, kind, t: pose(parts, cam, kind, first + (last - first) * t)


def main():
    at = sys.argv.index("--") + 1
    film = sys.argv.pop(at)
    if film in ("parts", "opening"):
        import parts_apart as scene
        scene.PLACES["desktop"], scene.CPU_END["desktop"] = GROUP, CPU_END
        if film == "opening":
            opening(scene)
    elif film == "company":
        import company_s01 as scene
        centre(scene)
    else:
        import philosophy_s01_v002 as scene
        centre(scene)
    scene.main()


main()
