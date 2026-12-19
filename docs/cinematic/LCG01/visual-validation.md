# LCG01 visual validation

The WEB-CP04 Blender comparison is preserved below. The final browser QA and fixes are recorded under [WEB-CP12](#web-cp12--full-visual-qa).

## Camera and composition

The export contains one perspective camera, `CAM_MAIN`, parented to `CTRL_CAMERA`. Its baked rotation and parent translation are evaluated together by the existing mixer before rendering. The renderer updates the camera world matrix after evaluation and fits the authored 16:9 frame into the full-viewport canvas. The authored camera retains its approximately 28.41° vertical FOV and its 0.05–2,000 clipping planes. The compact layout places the entire image higher in the canvas, above the copy. That placement preserves the framing within the authored image. There is no second production camera or camera-switch schedule.

## Materials and light

The glTF supplies the matte-black board, titanium processor, ceramic and metallic modules, copper and gold, and textured silicon. Three.js loads the three base-color texture definitions as sRGB. The 27 packed metallic-roughness definitions and three normal definitions are non-color data. The export has no occlusion or emissive texture slots; colored emission comes from material factors and the companion signal shaders. Existing material assignments, anisotropy, texture transforms, and shader timing remain in place.

The Blender export contains no lights. The Blender checkpoint records provided the key, fill, and rim directions for the browser studio rig. Broad virtual softboxes produce filtered environment reflections for the whole scene, including the enlarged micro world. A modest directional key, pale fill, and cool rim preserve readable shadows. Environment and key intensity follow the existing master playhead, with a darker opening and restrained highlights inside the die. Blender light power values were used as reference evidence rather than copied as Three.js intensities, since the implementations and falloff differ.

The environment is generated locally with HDR light values. No external HDRI or extra asset request is needed. The compact profile uses a 64-pixel environment and a DPR cap of 1.25. The wide profile uses a 128-pixel environment and a DPR cap of 1.5. Both use renderer antialiasing and one AgX tone-mapping pass with sRGB output.

## Effects decisions

| Effect | Review and decision |
| --- | --- |
| Selective bloom | The blue pathways read in the sampled frames with the existing emissive animation, especially in the opening and internal units. Blender has softer spread in some shots. Retain the current shader for this pass to preserve thin copper traces and keep the same emission behavior on mobile. |
| Ambient occlusion and contact shadows | Blender has more local contact shadowing around some layers and components. The export has no baked AO slot. Screen-space occlusion and synthetic contact planes would require further tuning across the macro and enlarged micro scales. The current studio keeps this pass on a single render. |
| Depth of field | Blender's changing focus is visible in close-ups. The glTF carries the animated focus reference but no aperture or lens blur settings. Preserve sharp browser imagery until there is a verified focus and aperture reconstruction. |
| Antialiasing and color grade | Hardware MSAA is requested in the canvas. The render uses AgX once, with the studio and emissive levels doing the visual work. A separate color-grade pass would duplicate that treatment. |

## Matched compositions

The WebGL captures are from Chrome at 960 × 540 with the HTML overlay hidden for image comparison. The matching reference frames come from the approved 960 × 540, 33-second Blender preview, `LCG01_CP07_v002_preview_0001-0990.mp4`. The standalone Blender stills at frames 360 and 540 also confirm the board compositions. Each comparison sheet places Blender on the left and WebGL on the right.

| Frame | Composition | Observation |
| ---: | --- | --- |
| 18 | [Motherboard awakening](visuals/WEB-CP04/01-motherboard-awakening.jpg) | The low board-level view and signal pulse align. Blender has a softer halo and a darker background around the pulse. |
| 56 | [MindPROS logo reveal](visuals/WEB-CP04/02-mindpros-logo-reveal.jpg) | The processor is in the same position and perspective. The browser titanium highlights are cleaner and broader. |
| 360 | [Complete motherboard](visuals/WEB-CP04/03-complete-motherboard.jpg) | The right-weighted composition and all eight modules remain visible. Blender has crisper local shadows under the components. |
| 540 | [Overhead motherboard](visuals/WEB-CP04/04-overhead-motherboard.jpg) | The left-weighted overhead view retains its authored angle. The connector highlights differ from Blender's area lights. |
| 638 | [Processor expansion](visuals/WEB-CP04/05-processor-expansion.jpg) | The raised cover and processor layers align. Blender brings more local separation to the stack. |
| 672 | [Silicon die](visuals/WEB-CP04/06-silicon-die.jpg) | The die grid, gold contacts and copper paths remain visible. The monitor-scale image has less depth separation than Blender's focus treatment. |
| 721 | [Internal semiconductor environment](visuals/WEB-CP04/07-internal-semiconductor-environment.jpg) | The camera brings the enlarged micro world into view with the same shape relationships. Browser reflections are more even. |
| 780 | [Clarity](visuals/WEB-CP04/08-clarity.jpg) | The lower-right internal unit carries the focus of the shot. Local light falloff remains a Blender difference. |
| 852 | [Fit](visuals/WEB-CP04/09-fit.jpg) | The foreground unit and copper channels read. Reflections are less localized than in the reference. |
| 929 | [Continuity](visuals/WEB-CP04/10-continuity.jpg) | The return path and layout align. The signal halo is tighter in the browser. |

[Frames 18–638 comparison](visuals/WEB-CP04/comparison-01.jpg) · [Frames 672–929 comparison](visuals/WEB-CP04/comparison-02.jpg) · [Compact overhead with page copy](visuals/WEB-CP04/compact-overhead-motherboard.jpg)

The differences in focus, contact shading, and moving local illumination derive from features outside the glTF. The studio reflections, overall contrast, tone mapping, and frame placement are browser-side controls. The compact board appears smaller because the full authored composition remains visible.

The browser loaded all 36 model and signal resources successfully. A runtime material audit found no color-space mismatches across three color-map, 32 metalness-map, 32 roughness-map and three normal-map bindings. The binding counts include shared textures. Chrome used software WebGL, so this comparison gives no hardware performance measurement. The production build and lint completed with the existing bundle-size and lint warnings. All original export files still match the WEB-CP01 checksums.

## WEB-CP12 · Full visual QA

The browser audit used the running Vite app in Chrome with software WebGL. The manual viewer waited for the scene, fonts, selected frame and two browser render ticks. Final scroll tests used the native scroll path. The nineteen requested storyboard frames map to the approved 990-frame export as shown below. The longer Scene 01 tour changes the mapping for its later beats. Later scenes retain the 180-frame offset.

| Storyboard | Export | Rendered state |
| ---: | ---: | --- |
| 1 | 1 | [Visible hero title and motherboard opening](visual-tests/planned-1-export-1.jpg) |
| 30 | 30 | [Awakening pulse](visual-tests/planned-30-export-30.jpg) |
| 60 | 60 | [Processor logo and completed hero heading](visual-tests/planned-60-export-60.jpg) |
| 100 | 168 | [Mission module and requirements copy](visual-tests/planned-100-export-168.jpg) |
| 145 | 306 | [Data center module and capabilities copy](visual-tests/planned-145-export-306.jpg) |
| 180 | 360 | [Full-board hero hold](visual-tests/planned-180-export-360.jpg) |
| 181 | 361 | [Hero-to-introduction handoff](visual-tests/planned-181-export-361.jpg) |
| 215 | 395 | [Company title opposite the board](visual-tests/planned-215-export-395.jpg) |
| 255 | 435 | [Full company heading and electrical paths](visual-tests/planned-255-export-435.jpg) |
| 310 | 490 | [Company paragraph and module delivery](visual-tests/planned-310-export-490.jpg) |
| 360 | 540 | [Overhead board and company copy hold](visual-tests/planned-360-export-540.jpg) |
| 361 | 541 | [Company copy begins to hand off](visual-tests/planned-361-export-541.jpg) |
| 405 | 585 | [Processor approach and Operating Idea title](visual-tests/planned-405-export-585.jpg) |
| 480 | 660 | [Exposed die and philosophy heading](visual-tests/planned-480-export-660.jpg) |
| 540 | 720 | [Die exit clears the philosophy copy before Clarity](visual-tests/planned-540-export-720.jpg) |
| 615 | 795 | [Clarity on the left, active decoder on the right](visual-tests/planned-615-export-795.jpg) |
| 690 | 870 | [Fit on the right, active scheduler on the left](visual-tests/planned-690-export-870.jpg) |
| 765 | 945 | [Continuity opposite the feedback controller](visual-tests/planned-765-export-945.jpg) |
| 810 | 990 | [Three connected units and the Continuity hold](visual-tests/planned-810-export-990.jpg) |

Reviewed the full set for readability, margins, camera placement, important geometry, contrast and text timing. The dark opening and text-free transition holds follow their authored cues. Desktop copy remained clear of the featured processor or active unit in the sampled holds. The [first storyboard sheet](visual-tests/review-storyboard-01.jpg), [second storyboard sheet](visual-tests/review-storyboard-02.jpg), and [two](visual-tests/review-transitions-01.jpg) [transition sheets](visual-tests/review-transitions-02.jpg) collect all 19 requested captures and 22 additional cue samples.

### Corrections and comparisons

| Issue | Affected scene and frames | Cause and correction | Comparison |
| --- | --- | --- | --- |
| Portrait copy overlapped the image | LCG01 at 320 × 568, most visible during the Scene 02 hold around export 490–554 and Scene 03 die entry around 660–702 | The fixed viewport center left the bottom of the fitted camera image in the text area. The renderer now fits the same lens and scene into a higher gate on short portrait screens. At 320 × 568 the fitted image ends at 180 px and the earliest measured caption began at 188 px. | [Before at 540](visual-tests/compact-desktop-export-540.jpg) · [After at 540](visual-tests/compact-corrected-export-540.jpg) · [Neighbor at 550](visual-tests/compact-corrected-export-550.jpg) · [Before at 675](visual-tests/compact-desktop-export-675.jpg) · [After at 675](visual-tests/compact-corrected-export-675.jpg) |
| Compact poster cropped the processor | Initial loading or static fallback, most visible at narrow portrait widths | `object-fit: cover` clipped the right-weighted subject. The compact poster now fits the entire source frame above the text. The glTF was deliberately delayed for both captures. | [Cropped poster](visual-tests/compact-poster-before.jpg) · [Full poster](visual-tests/compact-poster-corrected.jpg) |
| Short-viewport rotation could skip the current scene or show the canvas early | Any in-progress chapter when the viewport crosses the short-height fallback | The old canvas's readiness survived unmount, and collapsed static scroll travel could anchor the page near the end. Canvas cleanup now clears readiness. Returning to the same anchor restores the saved progress before the pin resumes. | [Before progress restoration](visual-tests/rotation-before-resume.jpg) · [Corrected rotation](visual-tests/rotation-corrected.jpg) |

The [compact review sheet](visual-tests/review-compact-corrected.jpg) covers twelve corrected frames, including the scene boundaries and neighboring die frames.

### Export findings and Blender requests

In Scene 03, exported frames **684–688** bring the camera almost flush with the copper pad before the scale handoff at 686/687. The pad fills the image in the [approved Blender frame 687](visual-tests/reference-export-687.jpg) and the [web frame 687](visual-tests/transition-export-687.jpg). The temporary loss of other geometry comes from the source camera move. To make the dive easier to follow, request a Blender review of Scene 03, frames **684–696**. Keep a recognizable copper-pad edge in view through the macro-to-micro handoff, match the projected path direction on either side of 686/687, preserve the camera keys outside that window, and supply a revised preview and matching glTF export. No Blender edit is required for the current website to function.

The earlier export limitations still apply. Blender depth of field, local shadows and lighting falloff are approximated in the browser. Browser QA used software WebGL and emulated touch, so physical-device smoothness and color reproduction remain unverified.
### Motion verification

Chrome wheel input advanced from exported frame 404.200 to 421.000 and reversed back to 404.200. Fast native scroll jumps and rapid reversals settled at 624.564. The frame held when scrolling stopped and returned to 624.564 after a mid-section refresh. The pin engaged on entry, reached frame 990, and released into the following content while the final frame remained selected. See the [mid-section hold](visual-tests/native-pause-midway.jpg) and [pin exit](visual-tests/native-release-after-pin.jpg).

Emulated touch at 390 × 844 moved forward from frame 411.403 to 435.929 and reversed to 416.379. Resizing through the short landscape fallback restored frame 416.379 at the same scroll offset. The recreated stage showed the fallback until the new canvas drew. See the [touch capture](visual-tests/native-mobile-touch.jpg) and [restored portrait](visual-tests/rotation-corrected.jpg).

The browser reported zero failed asset requests. The existing favicon 404 and Three.js clock deprecation appeared in the console. The production build and lint completed with existing warnings. All 37 original asset hashes matched the manifest. No dependencies were installed.
