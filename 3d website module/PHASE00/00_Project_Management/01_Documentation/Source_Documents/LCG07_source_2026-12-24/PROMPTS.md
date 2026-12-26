# Claude Code prompts for LCG07

Paste one at a time. Check the result before moving on.

## Work with the finished code

### 1. Open the project and run it

```text
Read CLAUDE.md, README.md, index.html and scene.js. Run npm start and tell me the local address. Then explain in plain language how story time, W0 and the camera tracks work together. Don't change anything yet.
```

### 2. Turn it into a React component

```text
Create a React component called WorldWithin from this project, in TypeScript.
- Reuse scene.js. Don't rewrite the scene.
- Mount it in useEffect with a canvas ref, and load it only in the browser.
- Drive t from 1.1 to 88 with GSAP ScrollTrigger: pin the section, scrub: 1, about 2300% scroll distance.
- Move the captions into a typed data array with the same text and timings.
- Add a dispose() method to scene.js that frees geometries, materials, textures and render targets. Call it on unmount.
- Handle resizing and React StrictMode's double mount.
- For visitors who prefer reduced motion, show six still frames with the same text.
Then run it, scroll through it, and show me screenshots at 390 px and 1280 px wide.
```

### 3. Make it faster on phones

```text
Profile this page at phone size. Report the frame time and the three most expensive parts. Then add a quality setting chosen at start: high for desktops; low for phones, with a lower pixel ratio, no floor reflections, fewer particles and cheaper glow. The camera, timing and captions must stay the same. Show me before and after numbers. Tell me what you couldn't measure without a real phone.
```

### 4. Swap in approved credentials

```text
Update the credentials scene. Show me the exact lines before you change them.
- Replace DUNS with Unique Entity ID: [PASTE YOUR UEI]
- GSA Schedule: [CONFIRMED / REMOVE IT]
- Business classification wording: [PASTE APPROVED WORDING]
Remove the "Owner review" tag only from items I confirmed here. If fewer than four remain, re-space the platforms evenly and update HX, HT, LT and the sheet labels in sheetTex together.
```

### 5. Change the pacing

```text
Hold the contract panel for two more seconds and shorten the opening by one second. Change W0, DUR, HT, LT, the caption times, the page's navigation times and the film.py frame count so they stay in step. Render stills at each scene change and check that no caption overlaps the next shot.
```

### 6. Export a new video

```text
Render the full film at 1920x1080, 30 fps. First render one still per scene and check them. Then render the video in two halves in parallel, join them, and compress the result to under 70 MB. Tell me its length, size and frame count.
```

## Rebuild it from scratch

Start in an empty folder with STORYBOARD.md and CLAUDE.md in it. The result will be close to the original, not identical.

### 1. Foundation

```text
Build a cinematic scroll page in plain three.js 0.170.0 with no model files. Create scene.js, index.html, package.json and CLAUDE.md.

Architecture:
- scene.js exports DUR (88 seconds) and create(canvas, width, height, pixelRatio), which returns render(t) and size().
- render(t) is a pure function of t. No clocks, no Math.random. Use a seeded generator for layout.
- Camera paths are keyframe tracks with position, look-at and field of view, smoothed without overshoot.
- A warp table maps story time to scene time, so I can hold a shot without re-timing the scene.
- Finish with glow, filmic tone mapping, a soft vignette and light dithering.

Look: near-black navy, cool blue-white light, and one gold accent. Gold only ever means the client requirement moving to completion. No red or green.

Start with an empty floor of tiny blue pixel tiles, fog and a test camera move. Show me still frames.
```

### 2. The city

```text
Build the government district inside a circle about 62 units in radius.
- About 200 low glass buildings on a grid, taller at the back, with small lit windows drawn in the shader.
- One invented civic hall with an open colonnade. The main avenue runs straight through it. It must not resemble any real building.
- Streets are thin light lines with pulses travelling along them.
- Faint mirrored reflections in the floor and slow drifting particles.
- Leave one square plot empty and completely dark, with a thin gold outline. Keep the buildings in front of it low so it is always visible.

Use instancing. Then add a gold light that travels up the avenue, turns, and stops at the edge of the plot. Show me stills from above and from street level.
```

### 3. The monitor and the pixel

```text
Add a desk scene with a portrait 9:16 monitor, a wooden desk, a dark wide monitor beside it and a webcam on top. The portrait screen shows the live city, rendered by a second camera.

Opening move, 0 to 8 seconds: the camera pushes into the screen until its pixels appear as three-part tiles in the picture's own blue, white and gold. Then it flies between enormous glowing pixel blocks and comes out above the city, in the same framing as the picture on the screen.

The gold light must sit at the exact center of the screen, so we enter through it. Match framing and brightness at both joins. Render frames every 0.1 seconds across each join and check them.
```

### 4. Texas and the contract

```text
After the city, the camera follows the gold light through the civic hall, under a curved ribbon cable, to a round plaza.
- Hundreds of small blue blocks rise from the floor and assemble into Texas. A gold line draws its border.
- A contract sheet slides out from behind it. The camera turns so Texas sits on the left.
- The sheet becomes an HTML panel on the right with the full DIR-CPO-5652 text and a link to the official listing.
- Hold that panel for about 8 seconds so it can be read.

Then the panel closes, Texas bursts apart and the camera flies through it.
```

### 5. The colonnade and credentials

```text
The contract sheet splits into four sheets that fly ahead of the camera.
- As the gold light moves forward, stone columns rise from the floor on both sides and beams drop into place above them.
- Between the columns, short horizontal light lines write themselves like clauses in a contract.
- The colonnade opens into a hall with four platforms. Each sheet becomes an object: a signed document, a small civic building, an ID card and a group of three people.
- Four gold paths run across the floor and light the platforms one at a time, about two seconds apart. Each credential's text appears below its platform as it lights.

On phones, show one credential's text at a time.
```

### 6. Delivery and the reveal

```text
Fade from the hall to the same city, now sitting on a giant round operations table. The camera moves down to the empty plot. Four steps, about 4 seconds each:
1. Align: gold blueprint lines draw on the plot.
2. Respond: nine simple figures arrive and take positions, and lines connect them.
3. Mobilize: buildings rise from the blueprint.
4. Manage: their windows light up in gold and white.

Then a wave of light spreads from the plot across the whole city and the streets turn gold. The camera rises to the exact view from the opening. The city breaks into pixels and becomes the picture on the monitor again, with the plot now lit. Pull back to the desk and finish on the webcam as its light turns on.
```

### 7. Captions and controls

```text
Finish index.html. Use Inter, white headlines, light blue eyebrow labels and highlights, and gold step numbers. Use the storyboard text and timings exactly.
- Scrolling moves through the story, with light smoothing.
- Add a Play/Pause button, scene navigation, and a contract link that is always visible.
- Put a dark gradient behind text so it stays readable.
- Make it work at 390 px wide with no sideways scrolling.
- If WebGL is unavailable, show a clear message.

Then write film.py, which steps t frame by frame in headless Chromium and pipes the frames to ffmpeg.
```
