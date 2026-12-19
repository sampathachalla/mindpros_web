# WEB-CP07 · Scene 02 Company Introduction

P02-C01 uses the exported Scene 02 interval, frames **361–540 at 30 FPS**. The Blender production timeline added 180 frames to Scene 01, moving the planned 181–360 interval forward by 180 frames. The last available checkpoint was WEB-CP05. No WEB-CP06 archive or checkpoint record was present, so the handoff uses the existing Scene 01 hero from WEB-CP05.

The hero fades out over exported frames 361–375. ABOUT MINDPROS fades in over 376–395, after the hero has cleared. The heading reveals in three masked lines over 396–435 as the paths carry signals between the processor and the eight modules. The paragraph fades in with a short upward movement over 436–486. All three elements hold through the overhead board view at frame 540. Each opacity, position, and visibility value is calculated directly from the shared Blender-equivalent frame. The canvas, imported scene, camera rig, mixer, and signal tracks are shared across the transition.

The camera starts with the board on the right and carries it left during the handoff. The company introduction occupies the empty space on the right once the board has moved. The contrast gradient follows the handoff, and the narrower desktop layout limits copy width so the processor and module paths stay visible. On compact screens the copy sits below the cinematic image. Reduced-motion content is visible in reading order.

| Planned frame | Exported frame | Capture |
| ---: | ---: | --- |
| 180 | 360 | [Scene 01 hero and complete board](visuals/WEB-CP07/planned-180-export-360.png) |
| 181 | 361 | [Handoff begins with the final hero state](visuals/WEB-CP07/planned-181-export-361.png) |
| 215 | 395 | [ABOUT MINDPROS title](visuals/WEB-CP07/planned-215-export-395.png) |
| 255 | 435 | [Full heading and processor signals](visuals/WEB-CP07/planned-255-export-435.png) |
| 310 | 490 | [Full paragraph and delivery pathways](visuals/WEB-CP07/planned-310-export-490.png) |
| 360 | 540 | [Full text hold and overhead board](visuals/WEB-CP07/planned-360-export-540.png) |

[Hero fade mid-transition](visuals/WEB-CP07/hero-exit-export-369.png) · [Heading mid-reveal](visuals/WEB-CP07/heading-reveal-export-412.png) · [Compact overhead view](visuals/WEB-CP07/mobile-export-540.png)

Chrome rendered all six capture points pixel-identically in forward and reverse order. Native reverse scrolling restored the hero. The same canvas remained mounted during the chapter transition, with one set of 36 requests for the scene, its dependencies, and the signal sidecar. The paragraph fit within the 390 × 844 viewport, and the right-hand heading and paragraph fit at 1,024 × 768. The compact board remains smaller because it retains the original composition. Reduced-motion mode displayed the complete introduction.

The production build and lint completed with their existing warnings. The browser reported no failed scene requests. The source export matched all 37 checksums recorded in WEB-CP01.
