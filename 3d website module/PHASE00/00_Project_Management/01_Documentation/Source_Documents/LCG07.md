# LCG07: The World Within

MindPROS / LCG07 Government / production guide, adapted on 2026-12-24 for Blender, the Rust tools and React.

The camera enters the left desk monitor through one glowing pixel and finds a digital government city inside. One gold light runs from the client's requirement to delivered work: city, Texas contract, colonnade, four credentials, a project built on the one empty plot, and back out to the desk.

> **Rendered film (owner decision, 2026-12-25).** LCG07 is a Blender film, no longer a live world: 1320 pictures, 15 per story second, from `_Group/03_Assembly/Film/Scripts/film07.py` and `render_film07.ps1`. It reads the same `story.json`, camera path and `LCG07_world` parts, so story, copy and timing are unchanged. The page plays it with `Film.jsx` on the shared `core/rendering/ScrollFilm.jsx`. Where this guide still says live in React, this note wins. The live 3D files (`world/`, `components/*/Scene.jsx`) are kept but not loaded; `world/director.js` still gives the flash and the dip to black.

**Source.** The owner's `LCG07_Claude_Code_Guide.pdf` and its eight attached files are kept unchanged in `LCG07_source_2026-12-24/` (its `CLAUDE.md` is renamed `guide_CLAUDE.md`, so no session loads it as project rules). Story, copy, timing, colours and camera moves come from there. Only the way it is built has changed. This file replaces "The Golden Circuit" (`LCG07_Golden_Circuit_superseded_2026-12-24.md`). Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins.

## 1. How it is built now

| The guide | Here |
|---|---|
| `scene.js` draws everything live with hand-written three.js and shaders | **Sculta** (Rust) makes the hard shapes; **Blender** makes the layout, materials, light, animation, cameras and pictures |
| A simple monitor made of boxes | The real left monitor: DSP-002 (107 parts, v001) in the approved desk |
| `index.html` with captions, scroll and navigation | React components, GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |
| Real-time glow, fog and mirrored copies for reflections | Blender emission, volume or depth fog, real reflections, and glare in the compositor |
| `film.py` (Playwright) for the video | Blender picture sequences, encoded with FFmpeg if a video is wanted |

**Rules for the code**
- LCG07 code never imports `three` and never copies code from `scene.js`. `scene.js` is a reference for numbers: layout, timing, camera.
- **Drafts** show a Blender GLB in React through `@react-three/fiber`, `@react-three/drei` and `@react-three/postprocessing`, which the app already has. These libraries use three.js internally; we only write React components.
- **On the site** the world plays live in React (React Three Fiber) with HTML text on top. Owner, 2026-12-24: no rendering now. Rendered picture sequences can replace it later, only if the owner asks. Reduced motion or no WebGL: the same text in normal page flow.
- **Where** (owner, 2026-12-24): on the home page, in the Government section (`section-3`, `/government`), not on a preview page. The vertical monitor on the opening desk shows the city, and clicking it enters LCG07. The main monitor keeps the LCG05 dashboard and is only background here.

## 2. Rules that must not break

- **Every picture depends only on the time.** Same time, same picture. No simulation, no unseeded random. Scrolling back looks exactly like scrolling forward.
- **Two clocks.** *Story time* (0 to 88 s) is what the visitor sees: captions, credential lights, scroll. *Scene time* (0 to 51 s) drives the world and the cameras. The table `W0` in `scene.js` maps one to the other. To hold a shot longer, change `W0`, not the scene.
- **One meaning per colour.** Gold is the client requirement moving to completion. Everything else is near-black navy, blue or white. No red, no green.
- **The empty plot** is dark and visible from the first city shot until delivery fills it. The city on the monitor at the end is the same city with the plot lit.
- **Joins match exactly** in framing and brightness: desk to pixels, pixels to city, hall to table, city to monitor.
- **Text is live HTML.** The only exception is the short text on the contract sheets.
- No government seals, agency logos or look-alikes of real buildings.
- The approved desk master is linked, never edited.

## 3. Scenes

The guide's six sections fit the registered components and transitions one to one.

| Guide section | Project ID | Story time (s) | Scene time (s) | Pictures (start value) |
|---|---|---|---|---|
| Monitor | `TR_LCG06_to_LCG07` | 0 to 7.6 | 0 to 7.06 | 120 |
| District | `LCG07_P05-C01_S01` Government Introduction | 7.6 to 20.6 | 7.06 to 17.01 | 120 |
| Contract | `LCG07_P05-C02_S01` Featured Contract | 20.6 to 37 | 17.01 to 22.92 | 90 |
| Credentials | `LCG07_P05-C03_S01` Procurement Credentials | 37 to 54.3 | 22.92 to 30.20 | 120 |
| Delivery | `LCG07_P05-C04_S01` Government Delivery Process | 54.3 to 76 | 30.20 to 40.61 | 120 |
| Reveal | `TR_LCG07_to_LCG08` | 76 to 88 | 40.61 to 51 | 150 |

- The guide starts Delivery at 53.8. It moves to 54.3 here so the fade from hall to table (53.0 to 54.3) stays inside one component.
- Each scene's last picture is the next scene's first picture (`JoinedSection`), and each `exit_state.json` is the next `entry_state.json`.
- Pictures are spaced evenly in **scene** time. The manifest's `pace` list carries the holds: for story time `T`, the pair is `[(T-T0)/(T1-T0), (scene(T)-s0)/(s1-s0)]`, one pair every 0.5 s. This way an 8-second reading stop costs only a few pictures.

> **Scene0000, the upright monitor on the desk (owner, 2026-12-26).** While the desk is in view the monitor plays the contract and the credentials in an endless round, as the main monitor plays the products: Texas builds itself, then the document, the building, the card and the people each turn into their light, 5 s each. Pictures: `Film/Scripts/scene0000.py` (world of `film07.py`, 300 pictures, 432 x 768), served from `_group/scene0000_v001/`. Page: `LCG07-Government/Scene0000.jsx`, words from the P05-C02 and P05-C03 content files. Unconfirmed credentials are left out for visitors. A click fades it to the city picture, with which the film starts.

### What happens

1. **Monitor.** From the desk, the camera pushes into the left screen until its pixels show as three-part tiles in the picture's own blue, white and gold. It flies between enormous glowing pixel blocks and comes out above the city, in the same framing as the picture on the screen. The gold light sits at the exact centre, so we enter through it.
2. **District.** About 200 low glass buildings, one invented civic hall with an open colonnade, streets of thin light. The gold light travels up the avenue, turns and stops at the edge of the empty plot. Then the camera follows it through the hall and under a curved ribbon cable.
3. **Contract.** On a round plaza, hundreds of blue blocks rise and assemble into Texas; a gold line draws the border. A contract sheet slides out and becomes the HTML panel. The panel holds for about 8 seconds, then Texas bursts apart and the camera flies through.
4. **Credentials.** The sheet splits into four that fly ahead. Stone columns rise on both sides as the gold light passes, beams drop into place, and short light lines write themselves like clauses. In the hall, each sheet becomes an object on a platform: signed document, small civic building, ID card, group of three people. Four gold paths light them one at a time.
5. **Delivery.** The same city now sits on a giant round operations table. *Align:* gold blueprint lines draw on the plot. *Respond:* nine simple figures arrive and lines connect them. *Mobilize:* buildings rise from the blueprint. *Manage:* their windows light up in gold and white.
6. **Reveal.** A wave of light spreads from the plot across the city and the streets turn gold. The camera returns to the opening view, the city breaks into pixels and becomes the picture on the monitor, now with the plot lit. Pull back to the desk and finish on the webcam as its light turns on.

## 4. Measurements

**Axes.** `scene.js` has Y up; Blender has Z up. Convert every point with **(x, y, z) becomes (x, -z, y)**.

**Two Blender scenes, two scales**
- *World* (city, plaza, hall, table): 1 guide unit = 1 m.
- *Desk*: real size. The guide's screen is 9 x 16 units; ours is 394 x 700 mm, so 1 guide unit = 43.8 mm. The monitor stands upright (portrait), as in the approved desk.

**Main places (Blender coordinates, m)**

| Place | Position |
|---|---|
| City | circle of radius 62 around 0, 0 |
| Empty plot | centre 16, -14; 16 x 16 |
| Civic hall | centre 0, 17 |
| Texas | centre 3, 120, 8.6 |
| Colonnade | 11 pairs at x = ±5.8, from y = 138, every 4.7 |
| Credential platforms | x = -8.4, -2.8, 2.8, 8.4 at y = 210 |

**Camera.** Fields of view are vertical: set the Blender camera to `sensor_fit = 'VERTICAL'` and `angle_y` to the value below. Between the keys use the guide's own smoothing (`track()` in `scene.js`: cubic, no overshoot), ported to Python and baked per frame. Don't use Blender's default easing, it changes the moves.

City to credentials (`camB`):

| Scene s | Story s | Camera | Looks at | FOV |
|---|---|---|---|---|
| 6.7 | 7.2 | 0, -112, 40 | 0, -26, 0 | 16.8 |
| 8.9 | 9.6 | -6, -58, 20 | 4, -14, 0 | 32 |
| 11.4 | 13.0 | -7, -39, 17 | 5, -9, 0 | 39 |
| 13.6 | 17.2 | -5, -34, 12.5 | 4.5, -6, 1 | 40 |
| 15 | 18.7 | 0, -7, 3.2 | 0, 20, 4 | 46 |
| 16.2 | 19.8 | 0, 24, 3.2 | 0, 62, 4.6 | 46 |
| 17.4 | 21.0 | -0.6, 60, 5 | 0, 110, 8.4 | 46 |
| 19 | 22.6 | -5.4, 90, 7.4 | -1.2, 120, 8 | 41 |
| 20.6 | 25.9 | -4.8, 92, 7.3 | -0.8, 120, 7.9 | 40 |
| 21.4 | 28.0 | 8.2, 91, 7.2 | 12.4, 120, 7.7 | 41 |
| 22.5 | 36.0 | 9.4, 93, 7.5 | 13.2, 120, 7.7 | 40 |
| 24 | 39.0 | 0, 124, 5 | 0, 160, 4.8 | 48 |
| 25.5 | 41.4 | 0, 160, 4.2 | 0, 205, 4.4 | 48 |
| 26.9 | 43.6 | 0, 187, 6 | 0, 210, 1.2 | 42 |
| 30.2 | 54.3 | 0, 188.6, 5.7 | 0, 210, 1.2 | 41 |

Delivery to reveal (`camC`):

| Scene s | Story s | Camera | Looks at | FOV |
|---|---|---|---|---|
| 29.2 | 52.6 | -24, -132, 92 | 0, 0, -6 | 42 |
| 31.7 | 59.6 | -6, -51, 27 | 9, -14, 1.5 | 36 |
| 36 | 67.1 | 2, -49, 23 | 9.4, -14, 2.6 | 35 |
| 40.2 | 75.4 | 10, -46, 20 | 10.5, -13, 3 | 35 |
| 42.2 | 78.0 | 4, -70, 26 | 4, -18, 1 | 30 |
| 44.3 | 80.4 | 0, -112, 40 | 0, -26, 0 | 16.8 |

The *wallpaper camera* (the picture on the monitor) stands still at 0, -112, 40, looks at 0, -26, 0, vertical FOV 50, format 9:16. The desk and pixel moves are in `monitor()` and `through()`.

**Colours.** Text #EEF4FF, soft text #B4C5E4, gold #FFC56B, sky blue #93BCFF, page background #03050B. In 3D: blue light 0.42, 0.66, 1.0; gold light 1.0, 0.56, 0.16.

## 5. Which tool makes what

Make each shape once and place copies as linked instances. Reuse before building.

| Part | Made with | Animated in Blender by |
|---|---|---|
| Monitor, inside and out | DSP-002 v001, linked. Its ribbon and board parts dress the way between city and plaza | camera only |
| Desk, main monitor, webcam | approved master, linked | webcam light |
| Building kit: four building shapes in the guide's proportions, with roof edges and base slabs | Sculta | light wave |
| Civic hall: steps, columns, beams, roofs | Sculta | none |
| Windows | Blender material: a grid of small lit panes, random per building from a seed | brightness |
| Floor of pixel tiles | Blender material on one plane; real reflections, no mirrored copy | slow twinkle |
| Streets, blueprint, team links, clause lines | Blender thin strips with emission | draw-on from start to end |
| Gold light and its trail | Blender curve (`bevel_factor_end`) plus a small light that really lights its surroundings | position along the curve |
| Pixel blocks | Sculta three-part tile; live instances in a grid of 69 x 41, coloured from the city picture | camera only |
| Texas blocks | Sculta bevelled block; live instances with a seeded delay per block | assemble, burst |
| Texas border, plaza rings | Blender curve; Sculta rings | draw-on |
| Contract sheets | Sculta thin plate, Blender text | slide, split, fly |
| Colonnade: base, column, capital, beam | Sculta | rise and drop as the light passes |
| Four credential objects, platforms | Sculta | light up, slow turn |
| Nine people | Sculta turned figure (reused in the "three people" object) | arrive one after another |
| Project buildings | the building kit | rise, windows light |
| Operations table | Sculta | lowers at the reveal |
| Drifting particles | drei `Sparkles` | the time |

**Rust tools:** Sculta for all shapes above. Hullyeah only if a mesh needs repair. Jolteon (CPU) for a quick look at a part. Goal Planner only to rebuild what changed. BoneDry is not needed: nothing here has a mechanism.

**Same city as the guide.** Port the seeded generator `rng(seed)` to Python and use the same seeds (city 11, Texas 77, hall 31, bridge 4). For seed 11 the first three numbers must be 0.5115870486, 0.5299464082, 0.6081185641. If they differ, the city will differ too.

**Real materials.** The guide's surfaces are flat colours because they had to run live. Here glass, stone, metal and floor get real roughness, bevels and reflections. Keep the composition, colours and light balance of the guide's pictures (PDF pages 1 and 2).

## 6. Where files go

| What | Where |
|---|---|
| Shared world, building kit, cameras, light | `07_LCG_Production/LCG07_Government/_Group/` (`03_Assembly`, `04_Cameras`, `05_Lighting`, `07_Continuity`) |
| Story data: clocks, camera keys, caption times, seeds | `_Group/03_Assembly/story.json`, the single source for Blender and React |
| Parts of one scene | `<component>/03_Local_Assets/Sculta/{Scripts,Exports}` |
| Scene files and scripts | `<component>/07_Blender/` |
| Transitions | `08_Transitions/01_Sequential/LCG06_to_LCG07` and `LCG07_to_LCG08` |
| React | `app/src/experiences/LCG07-Government/` with `components/P05-C0x-Name/` (12 files each) and `transitions/`, on branch `lcg07` |
| Pictures for the site | `app/public/cinematic/LCG07/<ID>/vNNN/`, through `cinematic:sync` |

The earlier parts MON-02 to MON-06 belong to the Golden Circuit story and are not used here. Keep them; the owner decides whether they go.

## 7. React

- **Scroll.** One section per scene. Length: about 26 % of the screen height per story second (2300 % for the whole film), light smoothing from Lenis.
- **Captions.** A data array in each component's `content.js`: text, start, end. Progress in the component = (T - T0) / (T1 - T0). Text fades in over 0.6 s and out over 0.45 s.
- **Contract panel.** HTML on the right; it opens with a slight turn and grows out of the sheet in the picture.
- **Credential labels.** They sit under the platforms. Export the platform positions per picture to `anchors.json`; never place them by eye.
- **Controls.** Play and Pause (plays the 88 seconds by moving the scroll; any wheel, touch or arrow key pauses it), section navigation, and a contract link that is always visible.
- **Readable text.** Dark gradient behind text. Inter font, white headlines, light blue eyebrow labels and highlights, gold step numbers.
- **Phones.** Separate portrait pictures with a wider view (the guide's rule in `setCam`), one credential at a time, no sideways scrolling at 390 px, panel at the bottom.
- **Reduced motion.** Six still pictures, one per scene, with the same text.
- **Detail (owner, 2026-12-24: more photorealistic, more detailed parts).** `make_details.py` (Sculta) and `build_detail.py` (Blender) add window frames, rooftop and street parts, trees, cars, human figures and textures: `LCG07_world_v002.blend`, web files in `_group/v002/`. The desk picture is taken from the live city.
- **Logo (owner, 2026-12-24).** The approved MindPROS wall-sign letters stand on the empty plot and sink into the ground when the project is built (`build_logo.py`).
- **Realistic buildings (owner, 2026-12-24; replaces the four-shape building kit and the hardware-shaped blocks).** Glass, stone, concrete and brick buildings on the same lots, with ground floors, entrances, setbacks, roofs and offices behind the lit windows: `make_buildings.py` (Sculta: hall and shared parts), `build_buildings.py` (Blender), `LCG07_world_v003.blend`, web files in `_group/v003/`. The team shrinks to true scale as the project buildings rise.
- **At rest.** Scrolling sets the story; pulses, sparkles and the slow turn of the credential objects run on their own clock, so the picture never freezes.
- Never lock scrolling. Keyboard focus stays visible, and all text is available without the pictures.

## 8. On-screen text

Use word for word. Times are story seconds. *Italic* marks the light blue highlight.

| Time | Scene | Text |
|---|---|---|
| 0.5 to 3.3 | Monitor | Government *Technology Services* |
| 9.3 to 17.3 | P05-C01 | **Government technology services** / Mission delivery with a *procurement path.* / MindPROS supports state and federal government technology programs as a vendor with IT talent, project leadership, software and AI engineering, infrastructure services, capture support, compliant delivery, subcontractor coordination, and contract performance management. (The link "Explore our contract" was removed by the owner, 2026-12-26.) |
| 22.2 to 26.3 | P05-C02 | **Featured contract** / Texas DIR / *ITSAC* / An established route to IT talent. |
| 27.6 to 36.2 | P05-C02 panel, left | **Texas Department of Information Resources** / DIR-CPO-5652 / Information Technology Staff Augmentation / Active on official DIR listing |
| 27.6 to 36.2 | P05-C02 panel, right | Contract-backed staffing for public-sector needs. / The State of Texas Department of Information Resources lists MindPROS, Inc. as an ITSAC vendor under contract DIR-CPO-5652. / The vehicle supports worker-based solicitations, requests for resumes, and statements of work, subject to the contract terms and customer requirements. / Button: View official contract |
| 42.9 to 53 | P05-C03 | **Company credentials** / Procurement details, *clearly identified.* / Published identifiers are separated from details awaiting owner approval. |
| 44 to 53 | P05-C03 | State contract / Texas DIR-CPO-5652 / Official Texas DIR ITSAC listing. / Tag: Verified |
| 45.9 to 53 | P05-C03 | GSA Schedule / 47QTCA21D006N / SIN 54151S. Supplied company reference. / Tag: Owner review |
| 47.8 to 53 | P05-C03 | DUNS / 080027467 / Company-provided identifier. / Tag: Owner review |
| 49.7 to 53 | P05-C03 | Business classification / Minority-owned small business / Company-provided description. / Tag: Owner review |
| 54.4 to 59.6 | P05-C04 | **From requirement to performance** / Structured for *public-sector accountability.* / Contracting officers and program leaders receive a clear view of scope, procurement path, accountable team, reporting cadence, and performance controls before work begins. |
| 59.8 to 63.7 | P05-C04 | 01 **Align** / Understand the requirement / Clarify scope, environment, labor category, deliverables, security needs, and success measures. |
| 63.8 to 67.7 | P05-C04 | 02 **Respond** / Assemble the response / Map qualified people and delivery plans to the solicitation or statement of work. |
| 67.8 to 71.7 | P05-C04 | 03 **Mobilize** / Launch with control / Coordinate onboarding, reporting, risk, communication, and contract obligations. |
| 71.8 to 75.9 | P05-C04 | 04 **Manage** / Track performance / Maintain delivery visibility, resolve issues early, and document outcomes. |
| 82.8 to 85.6 | Reveal | Mission delivery with a *procurement path.* |

Contract link: https://dir.texas.gov/contracts/dir-cpo-5652

Until the owner confirms a value (section 10), it shows on the development server only, with its "Owner review" tag, and is left out of the public site. Never mark one verified, and never invent a UEI.

## 9. Build steps

Owner, 2026-12-24: build it without waiting for a review after each step. No Blender render, not even a draft one, until the owner says so.

1. **Story data and foundation.** Write `story.json` (clocks, camera keys, captions, seeds) and the shared Blender module that reads it: generator, smoothing, axis change, camera bake. Check: the seed 11 numbers match, and the scene boundaries match section 3.
2. **City.** Sculta building kit and civic hall; Blender layout, window and floor materials, streets, empty plot. Then the gold light. Draft in React: the city with the P05-C01 camera and text.
3. **Monitor and pixels.** The city picture on the DSP-002 screen, the push-in, the pixel flight, the match into the city. The move starts from the last picture of the site's existing `zoom/monitor-left` sequence, so the desk click flows straight in. The left screen on the desk must show the same city picture (`draw_wallpaper.py`; asked for by the owner on 2026-12-24). The earlier picture `left.webp` is kept.
4. **Texas and the contract.** Plaza, blocks, border, sheet, HTML panel, burst.
5. **Colonnade and credentials.** Rising columns, clause lines, hall, four objects, gold paths, labels.
6. **Delivery.** Operations table, then the four steps.
7. **Reveal.** Light wave, return to the opening view, pixels, desk, webcam. The camera ends on the webcam where it stands in the approved desk.
8. **Whole flow in React.** All six scenes joined, controls, phone layout, reduced motion. The owner approves the flow.
9. **Final pictures.** After approval: one test picture per scene first, look at them, measure the time per picture, tell the owner the total, then render the sequences in batches that can be resumed. Final Cycles quality only after the owner approves the complete project (`Rendering_Strategy.md`).

**Check at every step**
- Look at stills at each moment the change touches.
- At each join, compare the last and first picture side by side, and step through in 0.1 s steps.
- Play the same scene backwards: identical pictures.
- No camera goes through a surface, except where the story does (screen, Texas).
- Browser checks (390 px and 1280 px, console errors) and tests only when the owner asks. Otherwise report "not run".
- Save the checkpoint (CP01 to CP08) for each component.

## 10. Owner decisions

1. **GSA Schedule 47QTCA21D006N.** The guide says it was awarded in March 2021 and needs confirming that it was extended past March 2026.
2. **DUNS 080027467.** Federal systems replaced DUNS with the Unique Entity ID in April 2022. Supply the UEI to use instead, or drop the item.
3. **Business classification.** Approve the wording "Minority-owned small business".
4. **Texas contract.** The guide says the DIR listing shows a term date of 02/25/27. Confirm the renewal, and recheck the listing before "Verified" and "Active on official DIR listing" go public.
5. **Fewer than four credentials?** If any are dropped, the platforms, light times and sheets are spaced again before step 5.
6. **Texas outline.** The guide's outline is a simplified shape of about 60 points. Good for drafts. For the final pictures, a US Census boundary file (public domain) would be more accurate.
7. **Phase.** The project phase is still set to LCG05. Only the owner changes it.
8. **Webcam as the LCG08 device.** The guide ends on it; the registry still says "to be decided".
