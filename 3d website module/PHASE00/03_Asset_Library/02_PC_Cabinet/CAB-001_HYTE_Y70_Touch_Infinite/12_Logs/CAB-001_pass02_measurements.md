# CAB-001 pass 02: camera match and measurements (Stage 1)

Camera solved from 16 case corners in `01_pc.png`. With a free fit the error is 2.5 px in a 2048 px image. That fit gives a corner cut at 45.8 deg and 127 mm wide. The same corner lands within 1 px (across) of the corner edges in `00_master.webp`. Part positions below are in case space (y = depth from the front, z = height), read from the photo; accuracy is a few mm.

| Part | Reference | v030 | Cause | Fix |
|---|---|---|---|---|
| Corner angle / width | 45.8 deg / 127 mm | 27 deg / 116 mm | geometry | new corner, both views improve |
| Screen | behind the corner glass, clear window to its right | flush, fills the corner | geometry | 97.4 x 365.7 mm panel behind glass, 19 mm window |
| Screen apparent width | 360 px | about 190 px | geometry; the photo's panel is wider than the real product | real size (owner rule), will stay narrower |
| Base top edge | z 45 mm | z 54 to 61 mm | geometry | lower base, taller opening |
| CPU / cooler centre | z 274 mm, radius 41 mm | z 345 mm, 37 mm | geometry | board group down 71 mm, larger pump |
| Board top edge | z 360 mm | z 435 mm | geometry | as above |
| Memory | z 206 to 336 mm | z 280 to 413 mm | geometry | follows the board |
| GPU | y -83 to 218, z 72 to 180 mm | y -170 to 150, z 84 to 212 mm | geometry | move to the rear bracket and down, slimmer |
| GPU fans | radius 47 mm, z 124 mm | radius 51 mm, z 147 mm | geometry | match |
| Roof fans | outer face 109 mm from centre line, first fan ends y 212 mm | 132 mm, y 188 mm | geometry | move in and back |
| Front fan strips | visible beside the screen | hidden | corner geometry | fans closer to the front glass, side strips like the roof fans |
| View height and turn | 72 mm lens, camera at z 0.21 m | 62 mm, z 0.13 m | camera | camera replaced |

## Stage 5: positions measured again (px in a 960 px view, same solved camera; offset from the photo as right, down)

| Part | v030 offset | v033 offset | What remains and why |
|---|---|---|---|
| Cooler centre | +12, -107 | +12, 0 | about 4 to 10 mm further from the front in the photo; only a vertical move was approved |
| Board top front corner | +23, -109 | +23, -2 | same reason, and the board keeps its standard size |
| Memory, both modules | -13, -118 | -2, -10 | about 4 mm high; the slots keep their standard place on the board |
| GPU fans | +118 to +149, -37 | +9, -2 | about 3 mm; the card already touches the rear bracket |
| Screen left / right edge | +142 / +62 | +54 / +25 | the photo's panel is wider than the real product; real size kept |
| Screen top / bottom | -13 / -22 | -7 / +4 | small |
| Power button | +32, -11 | +3, -5 | small |
| Main power cable, right edge | +12 | -2 | small |
| Case left / right edge | -6 / +1 | -6 / +1 | small |
