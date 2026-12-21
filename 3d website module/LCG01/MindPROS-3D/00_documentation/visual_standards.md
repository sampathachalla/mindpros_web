# Visual standards

The palette, quality targets and things to avoid are in `master_instructions.md`.

## Fixed by the user

| Setting | Value |
|---|---|
| Units | Metric |
| Frame rate | 30 FPS |
| Full timeline | Frames 1–990 (33 seconds) |
| Scene 01 | Frames 1–360 (12 seconds) |
| Scene 02 | Frames 361–540 (6 seconds) |
| Scene 03 | Frames 541–990 (15 seconds) |
| Final resolution | 1920 × 1080 |
| Previews | 960 × 540 (50%), Eevee |

## Working defaults, open to change

| Setting | Value |
|---|---|
| Scale | 1 Blender unit = 1 cm. A real motherboard is about 30 units wide |
| Color | sRGB display, AgX view transform, no look, exposure 0, gamma 1 |
| Eevee samples | 32 |
| Camera | 50 mm lens, depth of field off until shots are composed |
| World | Very dark blue-gray |

## Controllers

- `CTRL_CAMERA`: move or rotate to travel or orbit. `CAM_MAIN` is its child.
- `CTRL_CAMERA_TARGET`: the point the camera looks at and focuses on.
- `CTRL_LIGHTING`: `master_intensity` scales all three lights. Change one light with its own `base_energy` property.

## Not decided yet

- Final render engine, to be chosen after comparative quality testing.
- Exact color values for the palette.
- Final approval of the logo on the central processor. CP02 uses the rebuilt "MindPROS" wordmark with the necktie and horns, without the tagline, recessed in polished silver and logo blue.

## Logo

Source: `01_references/original_branding/mindpros_logo_v001.png` (245 × 96 pixels, opaque background). It is too small to use as a texture or trace precisely.

Decided by the user on 2026-12-18: rebuild the logo as clean, editable curves in Blender during the central processor step (NB-02). Show the rebuilt logo beside the original for the user's approval before putting it on the processor. The lettering might not match exactly.

- "Mind" in white and "PROS" in blue. The "i" is a white necktie with a blue horned shape above it.
- Tagline below: "THE PROFESSIONAL MINDS", in white.
- Sampled colors: blue `#00ABEC`, white `#FFFFFF`, navy background `#0A122B`.
