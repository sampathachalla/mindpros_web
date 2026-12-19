# WEB-CP05 scroll playback

One ScrollTrigger scrubs a normalized playhead over the entire native sticky stage. The configured scroll segments are 300, 300, and 600 viewport heights. The stage is one viewport tall with 1,200 viewport heights of travel. The CSS uses the small viewport unit for stable geometry when mobile browser controls appear or disappear. ScrollTrigger measures the actual height of the section minus the stage height, so the sticky and animation end points coincide.

| Scroll travel | Chapter range | Mapped glTF time |
| --- | --- | --- |
| 0–25% | The Awakening, frames 1–360 | 0.033333 s through the frame-361 boundary at 12.033333 s |
| 25–50% | The Integrated Ecosystem, frames 361–540 | 12.033333 s through the frame-541 boundary at 18.033333 s |
| 50–100% | Operating Intelligence, frames 541–990 | 18.033333 s through 33.000000 s |

The original 6/12/27-second draft was replaced by the production timing measured from the export. Blender frame 1 is glTF time 1/30 s, and the mapping is linear within each segment. Adjacent segments share the next chapter's first frame as an endpoint, with no missing frame interval.

The single mixer evaluates all 134 concurrent clips at absolute time. Each paused, non-looping action clamps to its own duration and the shared mixer evaluates with zero elapsed time. The seek uses Float32 glTF timestamps so STEP tracks agree with their exported key boundaries. The camera hierarchy renders after the mixer, and electrical signals and studio lighting sample the same fractional Blender frame. The 0.18-second scrub settles to the native scroll position. Demand rendering resumes when that position changes.

The stage reserves its scroll travel before the glTF loads. A single ScrollTrigger remains registered during resize. Its measurement refreshes with stage dimensions and font availability, and React's GSAP context removes it on route unmount. The existing HTML chapters follow the active scene. This checkpoint adds no website copy or text-reveal choreography.

Use `/?lcg01-viewer=scroll` in development to inspect the settled scroll percentage, glTF time, fractional Blender frame, scene and step. The independent manual viewer remains at `/?lcg01-viewer=1`. Both inspectors are excluded from the production build.

## Browser validation

Validation used Chrome with software WebGL.

- The stage stayed pinned across 7,200 CSS pixels at a 600 px viewport height and 10,128 CSS pixels at an 844 px viewport height. The scene reached frame 990 at 33 seconds and returned to frame 1 on reverse scroll.
- Captured images at frames **451**, **653.25**, and **877.75** had identical SHA-256 hashes when the same scroll position was approached from either direction. The reverse samples were taken after reaching frame 990.
- Rapid direction changes settled at the requested destination. Slow native wheel scrolling stopped at a fractional frame. The settled image held with zero WebGL draw calls over the observation window.
- Browser reload restored the scroll position and displayed the same frame to within a fraction of a frame. Viewport resize preserved the native scroll position and recomputed the playhead for the new travel distance.
- A direct link to `#section-2` reached the end of LCG01 and left the stage. A route transition and return produced ScrollTrigger counts of **1 → 0 → 1** in the app's Strict Mode configuration.
- With the glTF network request held back, the stage still pinned and the existing chapter changed. On release, the first rendered state was frame 653.25 at the current scroll location.

The production build and lint completed with their existing warnings. No dependencies or original export files changed. This run measured state consistency and idle draws, not hardware frame rate.
