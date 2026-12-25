# LCG07: The World Within

A scroll-driven 3D story for the MindPROS Government page. The camera enters a desk monitor through one glowing pixel, finds a digital government city inside, and follows one gold light from requirement to delivered work.

## Files
- `scene.js`: the whole three.js scene. Geometry, shaders, camera, timeline, post-processing. No model or texture files.
- `index.html`: captions, scroll control, Play button, scene navigation.
- `film.py`: renders the scene to an MP4, frame by frame (Playwright + ffmpeg).

## Commands
- View: `npm start`, then open http://localhost:5173. Never open index.html from disk.
- Still frames: `mkdir -p shots && python film.py test 12.5,31 shots/check`
- Full video: `python film.py film 0 2640 LCG07.mp4` (88 seconds at 30 fps)

## Rules that must not break
- `render(t)` is a pure function of story time `t` (0 to 88 seconds). Never use Date.now, Math.random or per-frame accumulation. Scrolling backwards must look the same as forwards.
- Random layout comes only from the seeded `rng(seed)` helper.
- Two clocks: story time (what the viewer sees, captions, `HT`, `LT`) and scene time (`state(t)`, `camB`, `camC`). `W0` maps one to the other. To hold a shot longer, change `W0`, not the scene.
- One visual meaning per color. Gold is the client requirement moving to completion. Everything else is navy, blue or white. No red or green.
- The empty plot is visible, dark, from the first city shot until delivery fills it. The city on the monitor at the end is the same city with the plot lit.
- The monitor-to-pixels and city-to-monitor hand-overs must match exactly in framing and brightness. Check them after any camera change.
- All text stays in HTML, never baked into 3D or video. The contract sheets are the only exception.
- No government seals, agency logos, or look-alikes of real buildings.
- Pin three.js to 0.170.0 unless asked to upgrade.

## Facts
- Contract: DIR-CPO-5652, Texas DIR / ITSAC, Information Technology Staff Augmentation, vendor MindPROS, Inc.
- Link: https://dir.texas.gov/contracts/dir-cpo-5652
- GSA Schedule 47QTCA21D006N, DUNS 080027467 and the business classification are awaiting owner review. Do not mark them verified, and do not invent a UEI.

## Before calling a change done
1. Render still frames at every moment the change touches and look at them.
2. Check the page at 390 px and 1280 px wide.
3. Confirm there are no console errors.
