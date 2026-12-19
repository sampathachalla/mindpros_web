# LCG01 application foundation

## WEB-CP02

The homepage mounts LCG01 at the existing `section-1` anchor. Its three chapters share one viewport-height sticky stage, one React Three Fiber canvas, one HTML content layer and one GSAP ScrollTrigger playhead. The three chapter scroll distances are configurable in `LCG01Config.js`. The model mixer and signal shaders use the same absolute frames 1–990, with chapter transitions at 361 and 541.

The section loads the original glTF and signal sidecar from Vite's configured base path. It retains the exported camera hierarchy and widens the vertical field of view when the canvas is narrower than the authored 16:9 composition. A local environment supplies reflections. The stage requests rendering on demand and caps device pixel ratio. The poster and semantic chapters remain available in static mode for reduced motion, short viewports or WebGL failure. Copy is carried forward from the existing MindPROS hero and About content.

The first integration uses chapter-level content changes and preliminary text placement. Browser review is still needed for framing, individual cue timing, scroll behavior, shader fidelity, loading and fallback behavior, and device performance.

## Validation

The npm lockfile and installed dependencies already provided React 19.3.1, Three.js 0.187.0, React Three Fiber 9.8.2, Drei 10.7.9, GSAP 3.15.1 and @gsap/react 2.1.2. No dependencies were installed.

Production builds succeeded. The final build under `/mindpros-preview/` emitted the expected non-root asset URL and all 37 original export files matched the WEB-CP01 checksums. Vite reported a main bundle above its chunk-size threshold. Lint completed with zero errors and three warnings in existing files (`PageHeading.jsx` and the original exported `LCG01Scene.jsx`). `git diff --check` passed. Browser preview and tests were not run.
