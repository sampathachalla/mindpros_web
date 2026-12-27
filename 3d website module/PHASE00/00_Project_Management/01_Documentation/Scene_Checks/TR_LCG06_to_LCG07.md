# TR_LCG06_to_LCG07 Into the vertical monitor: scene check

- **Chat working on it:** LCG07 chat (film render)
- **Started:** 2026-12-26
- **Status:** WAITING FOR OWNER (Set A and Set B checked with film07_v002; next step: the owner decides about the full film)
- **Pictures in the scene:** 114 (0 to 113)
- **Set A:** 0, 6, 21, 29, 42, 47, 59, 77, 82, 101, 110, 113
- **Set B:** 0, 9, 12, 27, 36, 45, 65, 73, 85, 94, 109, 113
- **Pictures of the fixes:** `F:\mindpros\07_LCG_Production\LCG07_Government\_Group\03_Assembly\Film\Test\set_a_v002\before_after_TR_LCG06_to_LCG07.jpg`

## Rounds

| Round | Blender version | Set | Mistakes found | Fixed |
|---|---|---|---|---|
| 0 (first check, 2026-12-26) | LCG07_world_v004, film07.py, film v001 (1280x720, 16 samples) | A | 3 scene mistakes, see below | none yet |
| 1 and 2 (2026-12-26) | film07_v002.py, trial pictures | part of A | too bright plot light, flat blocks, dark credentials | corrected in round 3 |
| 3 (2026-12-26) | LCG07_world_v004, film07_v002.py, 960x540, 16 samples; gold line and team changed once more, only 10 film pictures made again after that (212, 281, 299, 309, 366, 753, 978, 1009, 1061, 1118) | A | 3 mistakes: none left. Very faint grain in the dark blocks at film 101 when enlarged | see the pictures |
| 4 (2026-12-26) | film07_v002.py, 960x540, 16 samples | B | None new | - |

## Shared parts changed

| Part | New version | Other scenes to check again |
|---|---|---|

## First check, 2026-12-26 (Set A)

1. The lower fifth of the city picture on the monitor is empty black with a hard curved edge (film 0 to 50)
2. Flight between the pixels: large flat brown slabs without surface or glow (film 86 to 101)
3. Wall and desk left of the monitor almost black (film 0 to 47)

In all LCG07 scenes: no glow on lamps and light lines; only 8-bit pictures are saved.
Not checked: playing the scene, the website, a real phone, mesh quality and real sizes. The phone view was only cut out of the pictures.

## The 77 techniques

Mark: Good, Fix, Not needed or Not checked.

| No. | Group | Technique | Mark | Note |
|---|---|---|---|---|
| 1 | Modeling and surface | Accurate real-world scale | Good | Sizes compared: city model, figures, doors, lamps |
| 2 | Modeling and surface | Beveled edges and chamfers | Good | Edges catch light |
| 3 | Modeling and surface | Clean topology | Good | Parts checked; only touching parts share edges, nothing visible |
| 4 | Modeling and surface | UV unwrapping | Good | No stretched texture seen |
| 5 | Modeling and surface | Procedural noise | Good |  |
| 6 | Modeling and surface | Normal mapping | Good |  |
| 7 | Modeling and surface | Bump mapping | Good |  |
| 8 | Modeling and surface | Micro-scratches | Not needed |  |
| 9 | Modeling and surface | Surface imperfections | Good | Fixed in film07_v002 |
| 10 | Photorealistic materials | Physically based rendering (PBR) | Good |  |
| 11 | Photorealistic materials | Base color / albedo map | Good |  |
| 12 | Photorealistic materials | Roughness map | Good |  |
| 13 | Photorealistic materials | Metalness map | Good |  |
| 14 | Photorealistic materials | Fresnel reflections | Good |  |
| 15 | Photorealistic materials | Transmission and refraction | Not needed |  |
| 16 | Photorealistic materials | Emissive materials | Good | Fixed in film07_v002 |
| 17 | Cinematic lighting | HDRI environment lighting | Good | Evening sky picture |
| 18 | Cinematic lighting | Three-point lighting | Good | Fixed in film07_v002 |
| 19 | Cinematic lighting | Large softbox area lights | Not needed |  |
| 20 | Cinematic lighting | Soft directional shadows | Good |  |
| 21 | Cinematic lighting | Contact shadows | Good |  |
| 22 | Cinematic lighting | Global illumination | Good |  |
| 23 | Cinematic lighting | Rim lighting | Good |  |
| 24 | Cinematic lighting | Ray-traced reflections | Good |  |
| 25 | Cinematic camera | Cinematic composition | Good | Fixed in film07_v002 |
| 26 | Cinematic camera | Realistic focal lengths | Good |  |
| 27 | Cinematic camera | Shallow depth of field | Good | Slight |
| 28 | Cinematic camera | Rack focus | Not needed |  |
| 29 | Cinematic camera | Rule of thirds | Good |  |
| 30 | Cinematic camera | Negative space | Good | Room for the text |
| 31 | Cinematic camera | Macro detail shots | Not needed |  |
| 32 | Cinematic camera | Dolly movement | Good |  |
| 33 | Cinematic camera | Camera orbit | Not needed |  |
| 34 | Cinematic camera | Camera tracking | Not needed |  |
| 35 | Cinematic camera | Camera fly-through | Good |  |
| 36 | Cinematic camera | Parallax | Good |  |
| 37 | Cinematic camera | Smooth acceleration and deceleration | Not checked | Must be played |
| 38 | Cinematic camera | Continuous camera transitions | Good | All neighbours measured; no jump outside the planned cuts |
| 39 | Animation | Mechanical animation | Not needed |  |
| 40 | Animation | Exploded-view animation | Not needed |  |
| 41 | Animation | Assembly animation | Not needed |  |
| 42 | Animation | Procedural animation | Not needed |  |
| 43 | Animation | Geometry Nodes | Not needed |  |
| 44 | Animation | Secondary motion | Not needed |  |
| 45 | Animation | Light propagation | Not needed |  |
| 46 | Animation | Material animation | Not needed |  |
| 47 | Animation | Electrical signal animation | Not needed |  |
| 48 | Animation | Pixel transformation | Good | Picture turns into pixels cleanly |
| 49 | Animation | Seamless transitions | Good |  |
| 50 | Animation | Match transitions | Not needed |  |
| 51 | Animation | Seamless ambient loops | Not needed |  |
| 52 | Animation | Reversible scroll animation | Good | Every picture depends only on the scroll position |
| 53 | Rendering | Path tracing | Good | Cycles |
| 54 | Rendering | Ray tracing | Good |  |
| 55 | Rendering | Adaptive sampling | Good |  |
| 56 | Rendering | GPU OptiX rendering | Good |  |
| 57 | Rendering | Denoising | Good | 16 samples: draft quality |
| 58 | Rendering | High dynamic range rendering | Fix | film07_v002 can save 16-bit EXR (hdr); use it for the final render |
| 59 | Rendering | AgX tone mapping | Good |  |
| 60 | Rendering | Temporal consistency | Good | Flicker measured on 4 places only |
| 61 | Cinematic post-processing | Subtle emissive bloom | Good | Soft glow added in film07_v002 |
| 62 | Cinematic post-processing | Cinematic color grading | Good |  |
| 63 | Cinematic post-processing | Controlled contrast | Good |  |
| 64 | Cinematic post-processing | Highlight preservation | Good |  |
| 65 | Cinematic post-processing | Shadow detail preservation | Good | Fixed in film07_v002 |
| 66 | Interactive website animation | Scroll-synchronized animation | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page |
| 67 | Interactive website animation | Reversible playback | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page; same picture when scrolling back |
| 68 | Interactive website animation | Scroll-driven camera movement | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page |
| 69 | Interactive website animation | Smooth scrolling | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page; steady wheel over film 45 to 145, no jumps |
| 70 | Interactive website animation | Direct component navigation | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page |
| 71 | Interactive website animation | Seamless camera continuity | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page |
| 72 | Interactive website animation | Interactive object selection | Not needed |  |
| 73 | Interactive website animation | Hover micro-interactions | Not needed |  |
| 74 | Interactive website animation | Responsive composition | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page |
| 75 | Interactive website animation | Progressive asset loading | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page; no film picture is loaded before arriving |
| 76 | Interactive website animation | Optimized video delivery | Good | Hidden browser, 390x844 and 1440x810, 2026-12-26, with film v001 on the page; about 80 KB per picture, none failed |
| 77 | Interactive website animation | Reduced-motion support | Good | Reduced motion shows one picture and the text per scene |
