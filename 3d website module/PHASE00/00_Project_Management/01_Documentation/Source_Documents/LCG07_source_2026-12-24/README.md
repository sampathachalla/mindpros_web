# LCG07: The World Within

- `scene.js`: the whole three.js scene (geometry, shaders, camera, timeline, post-processing)
- `index.html`: captions, scroll control, Play button, scene navigation
- `film.py`: renders the scene to video, frame by frame

## View it
    npm start
Open http://localhost:5173. Opening index.html directly will not work, because browsers block modules on file://.
The page loads three.js 0.170.0 from jsDelivr.

## Use it in React
    import { create, DUR } from './scene.js'
    const engine = create(canvas, width, height, pixelRatio)
    engine.render(t)               // t in seconds, 0 to DUR (88)
    engine.size(width, height, pixelRatio)
Every frame depends only on t, so GSAP ScrollTrigger can drive it: tween t from 0 to DUR with scrub and call render on update.
Load it in the browser only (it creates canvases on import). Use one instance per page. There is no dispose method yet.
render() returns the screen positions of the two credential labels during that scene, otherwise null.

## Where to change things in scene.js
| Change | Look for |
|---|---|
| Camera moves | `camB` (district to credentials), `camC` (delivery to reveal), `monitor()` (desk) |
| Pacing (how long each scene holds) | `W0`, pairs of story time and scene time |
| Event timing | `state(t)`, in scene time |
| Credential positions and highlight times | `HX`, `HT` (and `LT` in index.html) |
| Colonnade | the `hall` block |
| Empty plot position | `PLOT` |
| Project buildings and team | the `proj` block |
| Texas outline | `TX` |
| Contract sheet text | `sheetTex(...)` |
| Blue and gold | `COOL` and `GOLD` in `COMMON` |
Captions and their start/end times are in index.html (`data-a`, `data-b`).

## Render the video
Needs Python, ffmpeg, and:
    npm install
    pip install playwright && playwright install chromium
    python film.py film 0 2640 LCG07.mp4
Test single frames (create the shots folder first):
    python film.py test 12.5,31 shots/check
Install the Inter font locally, or the video falls back to Arial.
