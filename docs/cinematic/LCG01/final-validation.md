# WEB-CP13 · LCG01 production validation

## Scope and architecture

LCG01 is the first section of the existing React/Vite homepage, under `app/src/section/LCG01/` at `#section-1`. LCG01 has no independent route. All three chapters share one pinned stage, one demand-rendered React Three Fiber canvas, one ScrollTrigger, one absolute playhead and one mixer for the imported scene. The model and signal sidecar are preloaded together once the lazy canvas module loads. The loader cache is shared with the render path. Shared canvas, loading, error boundary and context recovery components remain outside LCG01, alongside media-query and animation utilities.

The root master instructions and phase evidence were reviewed against the current implementation. The working source is the separately exported glTF package. Measured export timing supersedes storyboard timings. The [checkpoint history](checkpoints.json), [asset inspection](gltf-inspection.md), [scroll validation](scroll-validation.md), [render and performance measurements](performance-report.md) and [visual review](visual-validation.md) provide the phase evidence. A standalone WEB-CP10 archive is absent. The responsive behavior was tested at WEB-CP12 and again here. The earlier section migration had already removed the legacy page implementations from the working tree. WEB-CP13 preserves that migration while restoring the eight incoming URLs as redirects to their matching homepage anchors. Those anchors still await LCG02–LCG09 content. Footer and header navigation remain present.

The development inspector is compiled out of production and remains available in Vite development with `?lcg01-viewer=1` for manual inspection or `?lcg01-viewer=scroll` for scroll telemetry. The production code retains no visible inspector or hero CTA.

## Content verification

| Chapter or principle | Exact label and heading |
| --- | --- |
| Hero | MINDPROS INC. — ENTERPRISE + PUBLIC SECTOR · Technology that earns its place. |
| About | ABOUT MINDPROS · Accountable technology delivery, across the work. |
| Operating philosophy | THE OPERATING IDEA · Connect the people, system, and program. |
| Clarity | 01 / CLARITY · Define the result |
| Fit | 02 / FIT · Use the right delivery model |
| Continuity | 03 / CONTINUITY · Stay through operation |

The semantic HTML paragraph copy, in reading order:

1. Build the team, system, or infrastructure your mission requires — without adding unnecessary complexity.
2. MindPROS brings talent, product engineering, AI, program delivery, and data-center operations together under one accountable partner.
3. Founded in January 2013, MindPROS brings together technical talent, product engineering, AI-enabled systems, project leadership, infrastructure operations, and public-sector contract delivery for organizations that need clarity from requirement through operation.
4. Technology work often crosses organizational boundaries. MindPROS is structured to reduce the gaps between staffing, solution design, implementation, governance, and ongoing support.
5. Translate the request into a shared outcome, an accountable owner, and visible measures of progress.
6. Apply an individual specialist, an integrated team, or a managed program according to the need.
7. Carry context from planning into implementation, knowledge transfer, support, and improvement.

## Export, animation and renderer

The 30 FPS export runs from frame 1 at 0.033333 s through frame 990 at 33.000 s. The sampled interval spans 32.966667 s. Its 134 concurrent clips contain 147 independent transforms: 26 translations, two rotations and 119 scales. The mixer clamps individual actions on the absolute clock. The same reference drives 258 authored signal curves, the original `CTRL_CAMERA → CAM_MAIN` rig and the HTML captions. The single perspective lens is approximately 28.4° vertical FOV with a 16:9 gate and clipping planes at 0.05 and 2,000.

| Chapter | Export frames and sample times | Scroll share | Storyboard step starts in the export |
| --- | --- | --- | --- |
| The Awakening | 1–360, 0.033–12.000 s | 300vh, first 25% | 1 awakening, 31 processor activation, 61 requirements, 208 capabilities, 321 motherboard hold |
| The Integrated Ecosystem | 361–540, 12.033–18.000 s | 300vh, next 25% | 361 exploration, 396 processor communication, 436 delivery, 491 unified ecosystem |
| Operating Intelligence | 541–990, 18.033–33.000 s | 600vh, last 50% | 541 approach, 586 expansion, 661 silicon die, 721 Clarity, 796 Fit, 871 Continuity, 946 unified hold |

The 16 storyboard steps include the internal world handoff at export frame 687 as an additional diagnostic marker within the silicon-die step. Linear piecewise mapping and 0.18 s scrub preserve the end frame and work in reverse. Caption fades intentionally cross the chapter boundaries before the next copy appears.

The renderer uses antialiasing, logarithmic depth, AgX tone mapping, studio environment, restrained ambient lighting and no full-screen postprocessing. Wide DPR is capped at 1.5 and compact at 1.25. Environment resolutions are 128 and 64. `VITE_LCG01_QUALITY=economy` caps DPR at 1. The static profile, reduced-motion preference and short-height fallback offer an HTML-and-poster presentation.

## Performance and Blender limitations

The original live scene payload is 10,601,535 bytes, including a 9,455,724-byte binary and 33 JPEGs. Image allocation is estimated at 45 MiB for base RGBA8 or 60 MiB including mipmaps. The current build reports 396.64 kB shell JavaScript and 1,053.95 kB lazy 3D JavaScript, minified. Estimated gzip sizes are 135.83 and 285.98 kB. WEB-CP11 measured 184 draws / 598,044 triangles at the wide 37.5% position, 53 / 55,832 at 75%, and 96 / 70,216 at the final hold, with zero rendering passes after settling. These are software WebGL measurements. Physical-device FPS, GPU memory and deployment transfer compression remain unverified.

The scene has no exported Blender lights, depth of field or compositor graph. The web renderer approximates reflections and light falloff, and the supplied sidecar reproduces the authored electrical cues. Scene 03 export frames 684–696 briefly fill the view with the copper pad in both the approved Blender render and the browser. If smoother entry is desired, keep a visible pad edge and match projected path direction across frames 686/687, preserve camera keys outside that span, and provide a matching glTF export and reference render. No Blender-side correction is required for the existing asset to load or play.

## LCG02 integration

1. Implement LCG02 under `app/src/section/LCG02/` and replace the empty `section-2` slot immediately after LCG01 in the homepage composition. Keep its ID stable for navigation and legacy links.
2. Keep the LCG02 source export together under `app/public/cinematic/LCG02/original/`. Use Vite base-relative URLs and validate the asset against its own export timing.
3. Reuse the cinematic canvas, loading and error boundaries, media-query hooks and sampling utilities. Give LCG02 its own configuration and playhead. Lazy-load its renderer near entry and suspend or release inactive WebGL resources. Keep HTML readable in static modes.
4. Keep the existing LCG01 final pose on forward exit. Test LCG02 entry and reverse movement across the boundary once LCG02 is implemented.

## WEB-CP13 file changes

- Modified `app/src/App.jsx` to provide base-aware navigation and legacy URL redirects. Modified `app/index.html` so the existing favicon loads under the configured base.
- Created this report, the LCG01 progress tracker and production screenshot evidence.
- Updated `checkpoints.json` and saved the scoped local WEB-CP13 snapshot.
- Dependencies installed in WEB-CP13: none. Original export files were preserved.

## Production browser results

- **Build and preview.** Vite production builds passed at the configured root base and at the test base `/mindpros/`. The [root preview](http://127.0.0.1:4193/) and [nested preview](http://127.0.0.1:4194/mindpros/) run locally. No remote deployment base was supplied. Configure the host to serve the SPA entry for direct legacy links and honor the same build base. Dependency resolution and lint passed. Lint retains three existing warnings in PageHeading and the untouched public export reference. The build retains the large 3D chunk warning. The repository has no configured type checker or automated test suite. The explicit Chrome automation served as the production smoke and playback test.
- **Assets and console.** All 36 required requests returned HTTP 200 at each base, including the glTF, binary buffer, 33 textures and signal sidecar. The poster brought the total to 37 cinematic requests. No Draco, Meshopt or KTX2 decoder was requested or required. The favicon initially returned 404. WEB-CP13 now declares the existing Vite-base-relative icon, verified as HTTP 200 in Chrome at both bases. Three.js emitted the dependency-level Clock deprecation. Forcing WebGL unavailable emitted the expected renderer initialization error and activated the fallback. No failed cinematic resource requests were recorded.
- **Motion.** Scheduled production scroll exercised 17 representative positions covering the 16 storyboard steps and the extra die handoff marker. It tested the outgoing chapter holds over exported boundaries 360/361 and 540/541, reverse seeks through earlier chapters, final frame 990 and release into the area before the existing footer. The last frame held across idle captures. The reverse revisit at exported frame 780 reproduced the forward screenshot byte-for-byte, with the same mounted canvas. The screenshots show the authored camera compositions and aligned electrical, model and caption states. WEB-CP12 supplies the native wheel, touch, resize and mid-scroll refresh evidence.
- **Copy and responsive.** Chrome exposed all 19 exact strings in the static presentation. The rendered checks used 1440 × 900 desktop, 820 × 1180 tablet and 390 × 844 emulated mobile. Compact and tablet checks found no horizontal overflow. Reduced motion exposed all three chapters without a canvas or a glTF request. Disabling WebGL context creation also showed the poster and all chapters. The production inspector flags exposed no controls.
- **Cold local load.** Desktop scene-ready took 3.28 s from navigation. Cinematic assets including the poster transferred 11,034,690 bytes before local HTTP compression. The latest cinematic resource response ended at 689 ms for the root preview and 614 ms for the nested preview. This is one SwiftShader smoke run, not a hardware throughput benchmark.
- **Navigation.** All eight former page URLs reached their corresponding homepage anchors at the root. The nested preview verified the navigation href and Contact redirect. `/LCG01` correctly uses the site's 404. Future sections are empty placeholders, so the release into actual LCG02 content remains to be tested when it exists.

Production captures: [landing](visual-tests/production-landing.jpg), [motherboard](visual-tests/production-desktop-frame-350.jpg), [About](visual-tests/production-desktop-frame-530.jpg), [silicon entry](visual-tests/production-desktop-frame-677.jpg), [Clarity](visual-tests/production-desktop-frame-780.jpg), [reverse match](visual-tests/production-reverse-frame-780.jpg), [Fit](visual-tests/production-desktop-frame-852.jpg), [final hold](visual-tests/production-desktop-frame-990.jpg), [mobile](visual-tests/production-mobile-clarity.jpg), [tablet](visual-tests/production-tablet-fit.jpg), [reduced motion](visual-tests/production-reduced-motion.jpg), and [WebGL unavailable](visual-tests/production-webgl-unavailable.jpg).
