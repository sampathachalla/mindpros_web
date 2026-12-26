# LCG09: The Communication Keyboard

MindPROS / LCG09 Connectivity / production guide, adapted on 2026-12-24 for Blender, the Rust tools and React.

Someone has a need they can't quite put into words. One small warm light, the Signal, carries it across a dark keyboard until it becomes a message. Five areas of the keyboard are the five contact components. The story stops at the Enter key, because only the visitor may press it.

**Source.** The owner's `LCG09_Build_Guide_and_Source.pdf` and its eight attached files are kept unchanged in `LCG09_source_2026-12-24/`. Story, copy, timing, colours and camera moves come from there; `CINEMATIC-SCRIPT.txt` has the full shot list. Only the way it is built has changed. Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins.

**Status (2026-12-24).** Phase set to LCG09 by the owner. First complete draft built on branch `lcg09` (not committed, not reviewed by the owner): keyboard with its five symbol labels, all parts, both maps, the live React world with every scene, the form and both endings. Checked with offline Jolteon stills (`_Group/08_Previews/LCG09_story_v001_jolteon.png`), lint and a production build. **Not checked in a browser.** Scenes are registered; no checkpoint is saved or approved yet. Section 10 lists what the owner still has to decide.
## 1. How it is built now

| The guide | Here |
|---|---|
| `main.js` draws everything live with hand-written three.js and shaders | **Sculta** (Rust) makes the hard shapes; **Blender** makes the layout, materials, light and folding movements, and exports GLB files |
| A simple compact keyboard, 75 % size, all graphite | The real desk keyboard: Keychron Q6 Max (AST-006 / PER-001), full size, 108 keys, from the approved desk |
| `scroll.html` with scroll and scene buttons | React components, GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |
| Text drawn on a canvas (`TX`) | Live HTML: headings, links, labels |
| The form is a picture with sample data | A real React form over the 3D view |
| World map drawn in the browser (`d3-geo`, `topojson-client`, two atlas packages) | The map is drawn once, offline, into a texture for Blender. The app gets no new packages |
| `film.py`, `render_all.sh`, `sound.py` | Not used. Kept as reference |

**Rules for the code**
- LCG09 code never imports `three` and never copies code from `main.js`. `main.js` is a reference for numbers.
- The world plays live in React through `@react-three/fiber`, `@react-three/drei` and `@react-three/postprocessing`, which the app already has. This follows the owner's LCG07 decision of 2026-12-24. No Blender render, not even a draft, until the owner says so.
- It sits on the home page in the Contact section (`section-9`, `/contact`). The Hero's "Discuss a project" button already goes there.
- No Nano Banana or Flow references are needed. The guide's stills (PDF pages 6 to 17) are the visual reference.

## 2. Rules that must not break

- **Only the visitor presses Enter.** Until then it is not pressed and not lit, also when the Signal passes near it. Its outline lights for the first time at 95.3 s.
- **The symbols are printed labels** (owner, 2026-12-24). Globe, phone, mail, government and talent are printed on normal keys of the real keyboard, like every other label. The globe takes the place of the left ⌘ (Windows) label; the others take F5 to F8. They light up and press with their key. The keyboard stays in the picture.
- **One warm light leads.** The Signal is amber. Everything else is cool and dim until it is touched, and stays softly lit afterwards.
- **Everything is mechanical.** Things rise, unfold or lock in place. Nothing simply fades in.
- **The picture depends only on the time and the form's state.** Same time and same state, same picture. No simulation, no unseeded random. Scrolling back looks exactly like scrolling forward.
- **Never say "sent".** The site prepares an email draft; the visitor sends it.
- **Text exactly as in section 8.** Never invent copy, addresses or services. The guide's sample visitor (Alex Morgan and the rest) never ships.
- One continuous camera move, no cuts.
- The approved desk master is linked, never edited.

## 3. Scenes

One clock: story time, 0 to 128 s. The component order C01, C05, C02, C03, C04 is intended and matches the registry.

| Guide scene | Project ID | Keys | Time (s) |
|---|---|---|---|
| 00 The dark keyboard | `TR_LCG08_to_LCG09` | whole keyboard | 0 to 10 |
| 01 The need finds words | `LCG09_P09-C01_S01` Contact Introduction | letters | 10 to 30 |
| 02 The words find a world | `LCG09_P09-C05_S01` Global Presence | globe key | 30 to 50 |
| 03 The world opens a door | `LCG09_P09-C02_S01` Contact Channels | F5 to F8 | 50 to 72 |
| 04 The need finds direction | `LCG09_P09-C03_S01` Inquiry Guidance | arrow keys | 72 to 94 |
| 05 The visitor takes over | `LCG09_P09-C04_S01` Contact Form | Enter | 94 to 116 |
| Final: the keyboard wakes | `LCG09_P09-C04_S02` | whole keyboard | 116 to 128 |

- The final scene belongs to P09-C04 because its ending depends on that form. LCG09 is the last group, so no transition is registered after it.
- Each scene's `exit_state.json` is the next scene's `entry_state.json`.

### What happens

1. **Dark keyboard.** Extreme close-up in the dark. At 1.5 s the M key presses itself and the Signal lights under it. It runs beneath the keys past all five areas (2.6 to 8.9 s). Wide shot: Enter is the one special key still dark.
2. **Words.** Keys press in an uneven rhythm and spell WE NEED HELP (10.5 to 13.9 s). Each releases a glowing letter; the letters gather and turn around the Signal. One figure rises on the H key (18.2 s), then six more on nearby keys, linked by light. Seen from above they become a network (22.3 to 25 s). Keys climb on lit towers and form a city (25.1 to 28 s). The letters stream to the globe key.
3. **World.** The globe is the label on the left ⌘ key (the guide had a small Earth in a metal collar). The Signal lands, the globe key presses (32.5 s). **The scene plays inside the keyboard** (owner, 2026-12-24): the camera drops through the globe key, the keys lift overhead like a ceiling (33.5 to 35.3 s), and the globe rises from the lit circuit board (34.2 s). It turns until North America faces us. Five offices rise: Baltimore HQ first and tallest (39.4 s), Baton Rouge (40.8), Columbia (42.1), Toronto (43.4), Quebec City (44.7). Seven arcs of light connect them. The offices and the globe go (47.2 to 48.3 s), the keys come down, and the camera runs on along the board (to 50 s).
4. **Door.** Four keys press in turn and their labels light. The moving objects below come from the guide; decision 4 settles how they appear with printed labels. *Phone* (52.3 s): warm rings go out; after a pause cool rings come back. *Mail* (56.3 s): the flap opens, a letter slides up and back, the flap seals. *Government* (60.3 s): the building lifts apart and locks together, and a document enters through three closing rings. *Talent* (64.3 s): four people rise around the first, linked by light. All four in view, then light runs to the arrows.
5. **Direction.** *Up* (74.2 s): a landscape unfolds and a lit path grows to a flag. *Left* (78.2 s): the key opens like a toolbox; the right person and tools come forward. *Right* (82.2 s): calendar, clock, location marker, office and home. *Down* (86.2 s): a clear enclosure closes around a server, with lock, documents and boundary lines; it should feel like protection, not a cage. All four press together (90.45 s) and four streams form one document, which slides to Enter.
6. **Visitor.** Enter's outline lights (95.3 s). The key separates into cap, frame, light plate, base and springs (97 to 98.6 s). A document rises and opens into the form (98.9 to 101.8 s). The camera stops completely and the story waits.
7. **Keyboard wakes.** The camera rises. The five areas light in story order, one per second from 119.2 s, and one line of light joins them.

**If the build must be cut down,** protect these first: the first key press in the dark, one person becoming a city, pressing the globe, four arrows pressing as one, the visitor pressing Enter.

## 4. Measurements

### From the guide's keyboard to ours

`make_story.py` does this conversion and writes `story.json`: camera, Signal route, key presses, light levels. **Use its numbers; do not convert by hand.**

- World unit: 1 = one key pitch = 19.05 mm. x right, y up, z towards the typist.
- The key rows rise 5 degrees (0.0875 mm per mm). The world takes that slope out: x = X / 19.05, y = (Z - 0.0875 × Y - 22.45) / 19.05, z = -Y / 19.05, from the keyboard's own millimetres.
- Every key top is then at about y = 0.70, the plate at 0, the top of the circuit board at -0.34. The camera passes between them at about -0.24.

The full-size board has its areas in slightly different places, so each area has its own shift (key units, added to the guide's position):

| Area | Guide key → our key | dx | dz |
|---|---|---|---|
| Letters and Enter | same keys | -3.25 | 0.726 |
| Globe | `@` → `K_LCMD` (left ⌘) | -2.0 | 0.722 |
| Phone, mail, government, talent | `*0` to `*3` → `K_F5` to `K_F8` | -3.875, -4.125, -4.375, -4.625 | 0.792 |
| Arrows | same arrows | -1.0 | 0.726 |

- Wide shots (8.9 to 9.9 s and from 118.8 s) are 1.5 times further away instead of shifted, because our keyboard is wider (446 mm).
- None of these keys is one of the 43 keys reserved for the LCG06 clients, except the letters, which keep their normal legends here.
- Key positions come from the real keyboard file. Never place a key by eye.

### Camera

The camera is the `camera` list in `story.json`: time, position, target, aperture, vertical field of view. Between keys use the guide's own smoothing, `pch()` (cubic, no overshoot). Narrow screens open the view instead of cutting the sides.
### Light and colour

- Signal and lit keys: amber, linear RGB 1.0, 0.52, 0.17. Reply and globe light: blue, linear RGB 0.32, 0.55, 1.0. Amber is the guide's proposal, not a brand colour.
- Room light, Signal strength and Signal size over time: `AMB`, `SI`, `SS` in `main.js` (lines 2216 to 2292).
- Our keycaps are white, navy and teal, not graphite. In a dark, cool room they should read as dim grey-blue until the Signal reaches them. Judge this first, in build step 2.
- Legends must be able to glow amber. Ours are printed ink, so LCG09 uses its own copy of the legend material; the shared material stays untouched.

### Same random numbers as the guide

Port `h1(n) = fract(sin(n × 127.1 + 11.7) × 43758.5453)` to Python and JavaScript. Check: h1(0) = 0.7068252, h1(1) = 0.6855896, h1(2) = 0.5511562, h1(3) = 0.0823170. If they differ, the network and the city will differ too. Compute these once in Python and store the results in `story.json`.

## 5. Which tool makes what

Make each shape once and place copies as linked instances. Reuse before building.

| Part | Made with | Moves by |
|---|---|---|
| Keyboard: case, plate, switches, stems, circuit board, keycaps | AST-006 from the approved master, linked | key travel 3.5 mm at most |
| Five symbol labels | **Done.** Sculta inlays (`make_symbols.py`, KEY-01 v002), laid into the key tops in Blender (`build_keyboard.py`) | press with their key, light up |
| Globe for the office scene | Blender sphere with the map texture, after decision 4 | turn |
| Five offices | Sculta small towers, Blender lit windows | rise |
| Phone handset | Sculta | with its key |
| Envelope, letter, document (one set for scenes 03, 04, 05 and the end) | Sculta thin plates with a hinged flap | flap, slide |
| Government building: steps, columns, roof, dome | Sculta. Invented building. Look first at the LCG07 civic hall | lifts apart, locks |
| Human figure (one model for scenes 01, 03, 04 and 05) | Reuse the LCG07 turned figure if its shape suits; otherwise Sculta | rise, turn |
| City towers under the keys | Sculta block, Blender window material (reuse from LCG07) | rise |
| Landscape, path, flag | Blender | unfold |
| Toolbox key, tools, gears | Sculta | lid, slide |
| Calendar, clock, marker, office, home | Sculta | unfold, drop |
| Enclosure, server, lock | Sculta; Blender glass | close, lock |
| Enter layers: cap, frame, light plate, base, springs | Sculta for frame and plate, our own keycap, Blender springs | separate |
| Form symbols: waveform, service symbol | Sculta | light up |
| Glowing letters and the four words | Blender text turned into mesh | fly, gather |
| Links, arcs, rings, trail | Blender curves | draw-on |
| Signal | small light plus glow in React | position along the route |

**Rust tools.** Sculta for the hard shapes (`--scene`, millimetres, strict mode). Hullyeah only if a mesh needs repair or is too heavy for the browser. Jolteon (CPU) for a quick look at a part. Goal Planner only to rebuild what changed. BoneDry is not needed: every movement is a simple press, hinge or slide.

**Blender** assembles the parts on the real keyboard, sets materials and light, animates the folding parts, and exports GLB with `05_Blender/02_Scripts/Assets/export_web_glb.py`. Set 30 fps first. Check early that this script exports animation clips; if not, extend it.

**React** moves everything that is a plain position, turn or brightness (keys, Signal, camera, figures) from `story.json`, and scrubs the folding clips to the same time.

**Government look.** No seals, agency logos or look-alikes of real buildings.

## 6. Where files go

| What | Where |
|---|---|
| Shared keyboard scene, cameras, light, shared parts | `07_LCG_Production/LCG09_Connectivity/_Group/` (`03_Assembly`, `04_Cameras`, `05_Lighting`, `07_Continuity`) |
| Story data: camera, Signal route, presses, captions, light levels | `_Group/03_Assembly/story.json`, the single source for Blender and React |
| Parts of one scene | `<component>/03_Local_Assets/Sculta/{Scripts,Exports}` |
| Scene files and scripts | `<component>/07_Blender/` |
| Way in | `08_Transitions/01_Sequential/LCG08_to_LCG09` |
| React | `app/src/experiences/LCG09-Connectivity/` with `components/P09-C0x-Name/` and `transitions/`, laid out like LCG07 (`story/`, `world/`, `ui/`), on branch `lcg09` |
| Files for the site | `app/public/cinematic/LCG09/` |

Work on `lcg09` in its own worktree, as LCG07 does, so other sessions are not disturbed.

## 7. React

- **Scroll.** Start with LCG07's length, about 26 % of the screen height per story second. Time 104 to 113 s is only the guide's typing demo and is left out. In its place the time stands still at 104 s for an extra stretch of scroll, about 150 %. This is a pause in the story, not a locked page.
- **Clicking an area** moves the Signal there in about 1 second, then plays that scene from its first shot. Each of the four channel keys can be used on its own, in any order. Every scene must make sense alone.
- **Links.** Phone: `tel:+14107755999`. Mail: `mailto:info@mind-pros.com`. Talent: `mailto:hr@mind-pros.com`. Government: no link until the address is supplied. "Draft an inquiry →" is a real button that goes to the form.
- **Form.** Real HTML over the 3D view: full name, email, phone number, service, message. The camera is still and nothing moves unless the visitor acts. Small answers at the edge of the picture, never in front of the form:

  | Field | Answer |
  |---|---|
  | Full name | the figure lights |
  | Email | the envelope lights |
  | Phone number | the waveform lights |
  | Service | a service symbol lights |
  | Message | letter keys pulse softly |

- **Submit.** Check the fields, play 113 to 116 s (layers close, Enter goes down, a wave of light crosses the board, an envelope folds shut on the key), and open an email draft filled with the answers. If no mail app opens, the answers stay in the form. Enter inside the message box makes a new line; it never submits.
- **Two endings.** The page remembers only one fact, `drafted` yes or no. Answers are never stored or sent anywhere.
  - *Draft prepared:* all five areas light. "Your message is ready to send."
  - *Scrolled past:* the form closes without a press, four areas light, Enter pulses gently and links back to the form. "Your move." The guide never built this ending.
- **Captions.** Data in each component's `content.js`: text, start, end. White on a darkened lower-left corner, Inter font. Office labels follow the offices with a thin line.
- **Skip to form** link from the first moment.
- **Keyboard and screen readers.** Every area, link and field can be reached; focus stays visible; all text exists without the 3D view.
- **Reduced motion or no WebGL.** One still per scene with its full text, in normal page flow, and the form.
- **Phones.** Lower resolution, simpler glow and blur, wider view, form as a normal full-width block. No sideways scrolling at 390 px.
- **Loading.** Load the 3D view only when the section is near, and stop drawing when it is out of view. LCG07 also runs a live world, so never run both at once.

## 8. On-screen text

Use word for word. Times are story seconds.

| Time | Scene | Text |
|---|---|---|
| 6.9 to 9.7 | Way in | Every connection starts with a key. *(new line, needs approval)* |
| 10.6 to 12.9 | P09-C01 | Start with the need |
| 13.2 to 15.9 | P09-C01 | Not the solution |
| 16.0 to 18.0 | P09-C01, 3D letters | SPECIALIST |
| 17.0 to 19.1 | P09-C01 | One specialist |
| 19.1 to 21.9 | P09-C01, 3D letters | DELIVERY TEAM |
| 19.4 to 21.9 | P09-C01 | A delivery team |
| 22.2 to 24.9 | P09-C01, 3D letters | AI USE CASE |
| 22.5 to 24.9 | P09-C01 | An AI use case |
| 25.4 to 28.2 | P09-C01, 3D letters | INFRASTRUCTURE |
| 25.8 to 28.3 | P09-C01 | An infrastructure program |
| 30.8 to 35 | P09-C05 | Our Global Presence |
| 39.5 to 47.6 | P09-C05, label | Baltimore HQ |
| 40.9 to 47.6 | P09-C05, label | Baton Rouge |
| 42.2 to 47.6 | P09-C05, label | Columbia, SC |
| 43.5 to 47.6 | P09-C05, label | Toronto |
| 44.8 to 47.6 | P09-C05, label | Quebec City |
| 51.7 to 53.1 | P09-C02 | The right conversation starts here |
| 53.3 to 56 | P09-C02, phone | +1 (410) 775-5999 / Speak with the MindPROS team. |
| 56.9 to 60 | P09-C02, mail | info@mind-pros.com / General inquiries and project discussions. |
| 60.9 to 64 | P09-C02, government | Contract inquiry / Email the team about public-sector requirements. |
| 64.9 to 68 | P09-C02, talent | hr@mind-pros.com / Career and talent network inquiries. |
| 68.4 to 70.8 | P09-C02 | The right conversation starts here |
| 72.1 to 74.2 | P09-C03 | Give the team enough to act |
| 74.9 to 78.1 | P09-C03, up | What are you trying to achieve? / Business or mission outcome |
| 78.9 to 82.1 | P09-C03, left | What expertise do you require? / Capability or role |
| 82.9 to 86.1 | P09-C03, right | When, where and how should the work happen? / Timing, location and engagement |
| 86.9 to 90.1 | P09-C03, down | What limitations must be considered? / Constraints |
| 91 to 93 | P09-C03, document | Tell us what you’re working toward. / Use a guided email draft to share the essentials. You can edit everything before sending. / Button: Draft an inquiry → |
| 95.2 to 98.8 | P09-C04 | Tell us about your requirements |
| from 99, until submitted or passed | P09-C04, form | Tell us about your requirements / Full name / Email / Phone number / Service / Message / Button: Prepare inquiry *(placeholder label)* |
| 124.2 to 128 | End, draft prepared | Your message is ready to send. *(new line, needs approval)* |
| 124.2 to 128 | End, scrolled past | Your move. *(new line, needs approval)* |

**Office addresses.** The guide says they were not supplied, but the site footer (`SiteFooter.jsx`) already shows all five. Use those, from one shared place, so footer and globe can never differ:

- Baltimore HQ: 21 Governors Ct, Suite 180, Baltimore, MD 21244 USA
- Baton Rouge: 301 N Main St, Suite 2200, Baton Rouge, LA 70825 USA
- Columbia, SC: 1501 Main St, Suite 501, Columbia, SC 29201 USA
- Toronto: 100 King Street West, Suite 6600, Toronto, Canada
- Quebec City: 1020 Bouvier Street, Suite 400, Quebec City, Canada

New lines awaiting approval show on the development server only.

## 9. Build steps

Building starts when the owner sets the phase for LCG09. Each step ends with a draft on the React page.

1. **Story data.** Script that reads the numbers from `main.js`, applies section 4 and writes `story.json`. Check: the four random numbers match, and every camera target lands on its key.
2. **Keyboard in the dark.** Export the real keyboard for the browser with separately moving keys. Signal, key presses, glowing legends, the full camera move. **Show the owner this step first:** it settles whether the white keycaps work.
3. **Symbol keys.** Labels are done. Still to do: pressing and lighting them in React.
4. **P09-C01.** Letters, words, figures, network, city.
5. **P09-C05.** Map, offices, arcs, labels, dive into the case.
6. **P09-C02.** The four channel actions and links.
7. **P09-C03.** The four arrow scenes and the document.
8. **P09-C04.** Enter layers, real form, submit, both endings.
9. **Whole flow.** Way in from LCG08, direct clicks, skip link, phones, reduced motion. The owner approves the flow.
10. **Final pictures** only if the owner asks for them (`Rendering_Strategy.md`).

**Check at every step**
- Look at stills at each moment the change touches, beside the guide's stills.
- Play the scene backwards: identical pictures.
- Enter stays dark and unpressed before 95.3 s.
- No camera goes through a surface, except the dive into the case.
- Browser checks and tests only when the owner asks. Otherwise report "not run".
- Save the checkpoint (CP01 to CP08) for each component.

## 10. Owner decisions

**Needed before building**
1. **Phase.** *(Decided 2026-12-24: LCG09.)*
2. **Keyboard as the LCG09 device.** The registry says "to be decided". The same keyboard is also the LCG06 Clients device, so decide which one a click on the desk keyboard opens. This guide assumes LCG06 on the desk click and LCG09 through the Contact section.
3. **Keyboard look.** This guide assumes the approved white, navy and teal keyboard in a dark room. The other choice is a graphite version of the same keyboard for LCG09 only, closer to the guide's stills but different from the desk.
4. **What the labels do when pressed.** **Decided (owner, 2026-12-24): when a key is pressed or clicked, the camera goes inside through it and its scene plays inside the keyboard, on the circuit board under a ceiling of keys.** This holds for the globe, phone, mail, government, talent and all four arrows. The earlier choices, kept for the record: The guide opens the envelope, lifts the building apart and raises five offices on a globe. With printed labels, this guide assumes: the label stays on the key, and a small picture made of light appears just above it only while its scene plays. The other choice is to light the label only, with no picture above it; the five offices would then be shown as text.
   **Desk:** the approved desk still shows F5 to F8 and ⌘. This guide assumes the symbol labels exist only inside LCG09.

**Needed before the page goes public**

5. **Three new lines:** "Every connection starts with a key.", "Your message is ready to send.", "Your move."
6. **Supporting paragraph for scene 01.** The guide says the live site has one. It is not in this repository.
7. **List of services** for the form. Until then the field is left out of the public site.
8. **Address for government inquiries**, and the address the form's draft goes to. This guide assumes info@mind-pros.com for the form.
9. **Label of the submit button.** "Prepare inquiry" is a placeholder.
10. **MindPros or MindPROS.** The supplied text uses both. This guide uses MindPROS, as in the text on screen.

**Can wait**

11. **Arrow scenes.** They rise out of the keys. Keep them, or make them flat key faces like the four channel keys?
12. **Sound.** The script describes key clicks and one musical note per scene, muted by default. Left out unless the owner wants it.
13. **LCG08.** It has no brief yet, so the first picture of the way in is still open. Until then LCG09 starts from black.
