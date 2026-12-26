# LCG08: The Optical Observatory

MindPROS / LCG08 People, culture and growth / production guide, written on 2026-12-25 from the owner's scene guide.

One blank badge carries the story. A project needs an owner. Inside the webcam, visitors discover the talent network, explore how MindPROS works and decide whether to join.

**Source.** `LCG08_source_2026-12-25/MindPROS_LCG08_Scene_Guide.pdf` (6 pages). Scenes, timing and copy come from there. Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins. Lines marked **proposal** are not from the owner's guide.

**Owner's instructions, 2026-12-25:** adapt the guide to the project structure, use the Rust tools and Blender for the animation, reach the quality of LCG0102.

**Owner's decision, 2026-12-25:** the form prepares an email draft to hr@mind-pros.com, with the fields of the owner's screenshot (section 7). Building may start, with five test pictures.

**Status, 2026-12-25.** All stations are built in a first version (123 Sculta parts in `WEB-01`, `WEB-03` and `WEB-05`; `Film/Scripts/set08.py` puts them together). The five look-test pictures are in `Film/Stills/v006`; the owner asked for the two weak ones to be fixed (glass: `v007`, Respect: `v008`). **S00 and S01 are animated** (`Film/Scripts/film08.py`); their draft pictures are in `Film/Draft/v001`, **owner review open**. Nothing is on the website. There is no LCG08 code on the website, and Careers has no scene of its own yet.

## 1. How it is made

**LCG08 is a film rendered in Blender, played by scroll, with live web text on top.** This is how LCG01 to LCG04 work.

| Job | Tool |
|---|---|
| Hard parts: lens rings, archive, mechanisms, cartridges, feeder | **Sculta** (Rust) |
| Mesh repair or lighter meshes, only when needed | **Hullyeah** (Rust) |
| The jointed drawing arm, used in S01 and again as the plotting arm in S05C | **BoneDry** (Rust), motion only |
| Quick look at a part, no render | **Jolteon** (Rust, CPU) |
| Rebuilding only what changed | **Goal Planner** (Rust) |
| Glass, paper, cables, assembly, materials, light, cameras, all other movement, pictures | **Blender** (`bpy` scripts) |
| Headlines, labels, links, buttons, the form | **React HTML** |
| Scroll | GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |

- No live 3D in LCG08, and no new packages.
- No text is baked into the pictures. Short print on props is fine: OWNER, 3:00, a tab name.
- No Nano Banana or Flow reference is needed to start.
- The approved desk master is linked, never edited or saved over.

## 2. Rules that must not break

1. **One overview, O-CAM-00** (scene S03). Same position, rotation, lens and focus on every return. Render its rest picture once and reuse it.
2. **The archive only turns forward** in every return clip. It has 30 slots and the tab places repeat every 3, so each clip turns it by a multiple of 36 degrees and it always stops on the same picture. Only when a visitor scrolls back does the film play in reverse.
3. **Each branch has one rest view:** V-CAM-00 for the four values, E-CAM-00 for the five cartridges. Every module starts and ends there, back in its starting state. This makes any order work with the same pictures.
4. **Holds wait for the visitor.** The overview, both branch views, each module's result and the form never leave by themselves.
5. **The badge stays blank** from the first picture to the last. It is never filled in, not even after someone joins.
6. **The same project everywhere.** One phone layout and one gold project mark appear in S01, S02 and all five cartridges. The layout is drawn once as a file and reused.
7. **Gold means attention.** One gold highlight leads the eye. Amber is only for a warning or refusal, green only for the passed test.
8. **No people, faces or avatars.** Papers are anonymous props with no real names, logos or client marks.
9. **Joining is not a job offer.** Neither text nor picture may suggest it.
10. **The feeder never pretends.** The form only opens an email draft and the site cannot know it was sent. So the résumé is never shown being taken in, and nothing says "sent" or "submitted".
11. **Copy exactly as in section 7.** Never invent copy, fields or services.
12. **Every picture can be rendered alone.** Movement depends only on the frame number and a fixed seed, so a render can stop and resume.

## 3. Scene map

53 seconds of core motion, 30 pictures per second. The guide has 55; the 2 seconds after a confirmed submission are left out, because the form opens an email draft.

| Guide | Project ID | Place | Seconds | Pictures |
|---|---|---|---|---|
| S00 Enter the lens | `TR_LCG07_to_LCG08` | webcam front and barrel | 4 | 120 |
| S01 The project needs an owner | `LCG08_P08-C01_S01` | drawing desk | 6 | 180 |
| S02 The rotating résumé archive | `LCG08_P08-C02_S01` | archive ring | 6 | 180 |
| S03 Shared observatory | `LCG08_P08-C02_S02` (**proposal**: navigation, no component of its own) | O-CAM-00 | 3 | 90 |
| S04 A to D Company values | `LCG08_P08-C04_S01` | left plate | 12 | 360 |
| S05 A to E Areas of expertise | `LCG08_P08-C03_S01` | right housing | 15 | 450 |
| S06 The résumé feeder | `LCG08_P08-C05_S01` | document slot | 3 (guide: 5) | 90 |
| S07 Morning at the workstation | `TR_LCG08_to_LCG09` | barrel to desk | 4 | 120 |
| **Core total** | | | **53** | **1590** |

**Extra clips the guide needs but does not count** (**proposal** for the lengths):

| Clip | Seconds | Pictures |
|---|---|---|
| S03 to V-CAM-00 (plate slides out) and back | 1.0 + 1.5 | 75 |
| S03 to E-CAM-00 (housing opens) and back | 1.0 + 1.5 | 75 |
| Nine modules, each back to its branch view, 0.7 s | 6.3 | 189 |
| "Join the talent network" straight from S01 to the feeder | 1.0 | 30 |
| Feeder closes when the visitor moves on | 1.0 | 30 |
| **Extra total** | **13.3** | **399** |

All together: **1989 pictures**.

**Way through.** Scroll: S00, S01, S02, S03, S04, S03, S05, S03, S06, S07. Clicks: either branch from S03, any module from its branch view, Join from everywhere.

## 4. The webcam

The approved Dell UltraSharp webcam (AST-008), on top of the main monitor in `MW_P00_Master_v051.blend`. Its marks below were measured there, in millimetres in the webcam's own frame (-y towards the viewer, z up).

| Item | Object | Measure |
|---|---|---|
| Body | `AST_008_cam_shell` | 63.6 across, 100.5 long |
| Front glass | `AST_008_cam_lens_glass` | 18.6 across |
| Lens rings | `AST_008_cam_barrel`, `cam_ring_inner`, `cam_ring_outer` | 22, 30 and 39.2 across |
| Opening behind the glass | `AST_008_cam_aperture` | 6.8 across |
| Light | `AST_008_cam_indicator` | on at the end of LCG07 |
| Markers | `LENS_FRONT`, `LENS_AXIS`, `PEOPLE_ENTRY` | on the lens axis, z 43.9. `PEOPLE_ENTRY` is about 25 cm in front of the glass |

Reference picture: `02_Visual_References/02_Workstation/Phase00_References/06_webcam.webp`. The real front has fine ribs around the lens and purple-blue glass coatings. The desk model is simpler and **has nothing behind the opening**, so a detailed front and barrel must be made for S00 and S07. The mechanisms inside are fictional; the outside must stay the approved webcam.

### Two sizes, one move

The space in the real body is only about 6 cm wide. The observatory is therefore a **separate set at ten times the size**, a round room about 86 cm across (as built). It gives room for print, bevels and camera movement.

- **The join** is at 3 seconds of S00, when the camera slips between two glass elements. A dark lens ring fills the picture, and the set starts on a matching picture. S07 uses the same join in reverse.
- **Still inside the webcam:** ribbed barrel walls, large lens rings and one glass element overhead stay visible in the overview. The glass in S04A is that same element.
- **Miniature feel:** shallow focus and small-scale surface marks, as if photographed with a macro lens.

### Layout of the set

| Place | Contents |
|---|---|
| Under the lens, at the entrance | drawing desk with blueprint, arm, stamp and the blank badge |
| Centre, low | round résumé archive with its reader and scanner |
| Left | one plate with the four value mechanisms |
| Right | one housing with the five cartridges |
| Beside the archive, at the front | document slot, rollers, guide rails; the badge stands here in S06 |
| Floor | two copper paths from the archive to left and right, one to the slot |

Everything is present in S03, so stations not in use are **light versions**; the detailed version is loaded only for its own scene. The computer has 6 GB of graphics memory and little free RAM.

## 5. Quality: the LCG0102 level

Same standard as the approved LCG01 and LCG02 pictures. Reuse `LCG01_Identity/_Group/03_Assembly/Scripts/core_set.py` (studio, light cards, camera orbit, Cycles settings) and `kit.py` of the LCG03 film before writing anything new.

| Item | Setting |
|---|---|
| Final pictures | Cycles OptiX, 1920 × 1080, 128 samples, denoised, 30 fps |
| Phone pictures | own camera, subject in the upper part, 720 × 1080 |
| Website files | WebP, quality 84 |
| Colour | AgX, "Medium High Contrast" |
| Light, S00 to S06 | nearly black room in deep blue; two or three narrow soft strips draw the metal edges; **one** gold highlight |
| Light, S07 | the blue slowly gives way to warm morning light |
| Surroundings | 7 to 25 % of the subject's light |
| Lens | 60 to 90 mm for close-ups; about 50 mm for O-CAM-00 |
| Focus | shallow, the described part always sharp |
| Movement | one move at a time, slow start and stop, no bounce, spin or shake |
| Surfaces | slightly uneven gloss, very fine scratches, small bevels, real thickness, never dirty |
| Text area | dark and calm behind the text, 4.5:1 contrast |

**A shot is good enough when**
- it stands beside an approved LCG0102 picture without looking plainer;
- a visitor knows at sight what each object is: a stamp, a calendar, a server rack, a vault;
- edges, gaps, layers and contact shadows are visible at full size;
- no part passes through another: check start, middle and end with `overlap_check.py`;
- no flicker, no crawling noise in the glass, no jump at a join.

## 6. Scenes

Times are seconds inside each scene. **Hold** means the story waits for the visitor.

### S00 Enter the lens · `TR_LCG07_to_LCG08` · 4 s · no titles

| Time | Picture |
|---|---|
| 0–1 | Approach the webcam from the desk. A gold reflection slides across the front glass |
| 1–3 | The barrel separates along its axis. Follow the reflection past the lens rings, the focus carriage and the sensor |
| 3–4 | Slip between two glass elements. A tiny drawing arm comes into focus below the lens |

- **Start:** LCG07 already ends on the webcam with its light on. The first picture must match that view. Visitors from the desk or the menu start from the same picture.
- **As built:** the first camera is LCG07's last one (`director.js`), measured in the webcam's own frame: (-5.8, -342, 74.3) mm looking at (0.2, -43.2, 44.3), 26° high. If LCG07 changes its ending, change the first key of `s00()` too. The approved body stays on the monitor; only its front is replaced by WEB-01. At 3 s the spacer ring `w1_spacer_a` fills the picture; shot 01 starts on the same part at ten times the size, with the same light and speed.
- **LCG07 is live 3D and LCG08 is a film.** Match camera, size and light, and hide the change behind a short dissolve while the camera rests.
- **Build:** rings, spacers, carriage and sensor from Sculta; the glass elements in Blender, with thin coloured coatings. The sensor swings aside so the camera has a real way through.

### S01 The project needs an owner · P08-C01 · 6 s

| Time | Picture |
|---|---|
| 0–2 | Track alongside a blueprint as it unrolls. The drawing arm traces a phone application layout |
| 2–4 | A stamp marks REQUIREMENTS and DELIVERABLES complete and stops at the empty OWNER field. First headline line |
| 4–6 | Focus shifts to the blank badge. Second line, then the button. **Hold.** The gold reflection leads on to the archive ring |

- **Build:** the sheet unrolls with a rolling bend in Blender. The line appears exactly under the pen tip: both use the same curve.
- **Click:** the button plays the direct clip to S06.

### S02 The rotating résumé archive · P08-C02 · 6 s

| Time | Picture |
|---|---|
| 0–2 | A plate with the same project drawing slides into a reader. Track the edge of the round archive as it turns |
| 2–4 | The scanner passes over the skill tabs. Matching folders catch gold light, the others stay blue |
| 4–6 | A second plate lights a different set. Rise above the archive and settle at O-CAM-00. Hold the two paragraphs over the archive before the choices appear |

- **Build:** one folder from Sculta, placed as linked copies in equal slots, all alike apart from the three tab places (rule 2). Tab print is general skills only, taken from the S05 lines, never names.
- **As built:** the tabs carry three repeating words from the S05 lines: Engineering, Analytics, Operations. A scanned tab turns gold as a whole (card colour plus a weak glow); gold light alone washes out on white card. The second plate has its own drawing (`plate_b`). The overview is perfectly still from 17 s. Clips that return to it must leave the archive in the same position with the same folders lit, so the shared rest picture matches.

### S03 One shared viewpoint · navigation · 3 s · O-CAM-00

| Time | Picture |
|---|---|
| 0–1 | Rise above the archive. Four mechanisms on the left, five cartridges on the right |
| 1–3 | A pulse runs down both copper paths. "Company values" and "Areas of expertise" appear at the same time. **Hold** |

- Hover or keyboard focus lights that side: two extra light pictures laid over the rest picture, no video.
- Both choices stay available on every return, seen or not. "Join the talent network" is always there.

### S04 What matters at MindPROS · P08-C04 · 12 s

Move left. The four mechanisms slide out on one plate, with the heading above. Each shot starts at V-CAM-00, follows one action and settles on the result. **Hold** on each result.

| Shot, 3 s | Picture |
|---|---|
| **A Clarity**, blueprint alignment | Through the glass from above. Three offset sheets: ROLE, CLIENT CONTEXT, EXPECTED RESULT. Pins engage and the sheets align into one readable plan |
| **B Respect**, two scheduling dials | An invitation tab moves towards 3:00. A blocked calendar stops it. Two dials turn to a shared 4:00 and lock |
| **C Growth**, skills lift | Up with a small platform. A training book opens, a certificate plate locks into place, the lift reaches a more complex drawing. Earlier levels stay visible below |
| **D Accountability**, milestone track | A marker stalls before a deadline. An amber flag rises, a report tab slides out. A lever resets the track and the marker reaches its original destination |

- **Build:** the sheets are clear film with print, so the three layers can really be read as one. The certificate is blank apart from a simple seal shape. In D the deadline itself never moves; that is the point of the shot.
- **End:** the plate goes back in as the camera returns to O-CAM-00.

### S05 Areas of expertise · P08-C03 · 15 s

Move right. The housing opens and shows five cartridges. One app travels through all five, with the same gold mark. Each shot starts at E-CAM-00. **Hold** on each result.

| Shot, 3 s | Picture |
|---|---|
| **A Software + Product** | Code plates feed into a small phone rig. The screen layers match the S01 blueprint. A probe taps the main control, the app responds, a green light ends the test |
| **B Cloud + Infrastructure** | Along a server rack as drives seat and fans start. Two fibre connectors engage. A pulse goes from the phone to the rack and back |
| **C Data + AI** | A database cylinder releases points into clear channels, through a processing core. The arm draws a forecast curve on the glass; the raw points stay visible |
| **D Delivery Leadership** | Down on a task board. Blocks move from planned to active. A gear holds the release until testing finishes. The last block clicks into the completed column |
| **E Cybersecurity** | Two test cards on a rail. The first opens the vault. The door closes and the bolts engage **before** the second card arrives. An amber refusal; the bolts stay in place |

- **Any order must make sense.** Opened alone, B still shows the phone with the gold mark, and so on.
- **Build:** phone, rack and vault are plain invented designs with no brand. Check the LCG03 film's own parts first (server, rack); do not use the PC parts of LCG01 and LCG02. Data points follow fixed paths, with no simulation.
- **End:** pull up to all five, the housing closes, back to O-CAM-00.

### S06 The résumé feeder · P08-C05 · 5 s

| Time | Picture |
|---|---|
| 0–2 | Follow the copper path to the slot. Rollers turn, the guide rails open. The blank badge stands beside the intake |
| 2–3 | The camera stops. The live form appears in the clear space beside the feeder. **Hold** while the visitor types |

- **The button** opens the visitor's email app with a draft to `hr@mind-pros.com`: name, email address and area of expertise filled in. The visitor attaches the résumé there and presses Send.
- **The chosen résumé file never leaves the computer.** A website cannot attach a file to an email draft; the introduction above the form says so.
- **Entries stay visible** after the draft opens, and also when no email app opens, so the visitor can press the button again.
- **Moving on**, with or without a draft: the feeder closes and no archive slot lights up.
- **Scroll** pauses while a field is being edited.
- The answers are never stored or sent anywhere by the site.

### S07 Morning at the workstation · `TR_LCG08_to_LCG09` · 4 s

| Time | Picture |
|---|---|
| 0–1 | The S03 view. Sunrise sweeps across both sides as they retract |
| 1–3 | Out through the front lenses; each mounting ring passes the edge of the picture. The webcam closes |
| 3–4 | Follow the gold reflection down to the mechanical keyboard. End just before the first keystroke |

- **The last picture is LCG09's home view, K-CAM-00.** LCG09.md also has a 3 second way in from the webcam under the same transition ID. **Proposal:** S07 replaces it for visitors from LCG08; the LCG09 version stays for visitors from the desk.
- **Light:** LCG09 opens in a nearly black studio, not in morning light. **Proposal:** the sunrise is strongest inside the webcam and fades during the last second, leaving one warm edge on the keyboard that also shows in the first LCG09 picture.

## 7. On-screen text

From the guide. Use word for word.

| Scene | Text |
|---|---|
| S01 | Careers at MindPROS |
| | Do work that has an owner / and an outcome. *(two lines; the break is a proposal)* |
| | Join a talent network built for professionals who value clear expectations, direct communication, and meaningful technology work across enterprise and government environments. |
| | Button: Join the talent network |
| S02 | Stay connected / Stay close to the next right role. |
| | MindPROS connects technology professionals with enterprise and government work across delivery, engineering, data, infrastructure, and program leadership. |
| | You can join our talent network at any time, even when no specific role is open. |
| S03 | Company values · Areas of expertise |
| S04 | Company values / What matters at MindPROS |
| | **Clarity.** Understand the role, client environment, and expected result before the work begins. |
| | **Respect.** Communicate directly, protect candidate time, and treat every interaction professionally. |
| | **Growth.** Match assignments to capability while creating room to deepen expertise. |
| | **Accountability.** Own the work, surface risk early, and keep commitments visible. |
| S05 | Areas of expertise / Where you can contribute |
| | **Software + Product.** Engineering · UX · QA |
| | **Cloud + Infrastructure.** Systems · Network · Data center |
| | **Data + AI.** Analytics · ML · Automation |
| | **Delivery Leadership.** PM · BA · Scrum · PMO |
| | **Cybersecurity.** Architecture · Operations · GRC |
| S06 | TALENT NETWORK / Tell us about your experience |
| | Prefer to fill in your details first? Use this form to prepare an email to our talent team. Your resume must be attached manually in your email application. |
| | Full name * |
| | Email address * |
| | Area of expertise * (Select expertise). Options, **proposal**: the five areas of S05 |
| | Resume (PDF, DOC, DOCX; max 5 MB) * |
| | Checkbox: I consent to MindPROS processing the details I choose to email for talent-network consideration, as described in the Privacy Policy. I understand that opening an email draft does not submit my information. *("Privacy Policy" is a link)* |
| | Button: Draft talent-network email (with the "opens elsewhere" icon) |
| Controls | Back · Overview · Join the talent network |

The form text is from the owner's screenshot of 2026-12-25. It has no success or error messages. Missing or wrong entries therefore use the browser's own messages, and no success message is shown.

## 8. Parts to build

Search the libraries first; make each shape once and place linked copies. New Sculta sets go in `_Group/03_Assembly/Sculta/{Scripts,Exports}` in millimetres, one named part per material, all watertight.

| Set | Contents | Tool | Moves by |
|---|---|---|---|
| WEB-01 | detailed webcam front: ribs, rings, spacers, focus carriage, sensor, glass elements | Sculta; glass in Blender | slides along the lens axis |
| WEB-02 | room: ribbed walls, large rings, floor, copper paths | Sculta; paths in Blender | light only |
| WEB-03 | drawing desk, jointed arm, stamp, blank badge, blueprint | Sculta; paper in Blender | arm from BoneDry; roll, press |
| WEB-04 | archive ring, folder, reader, scanner, project plates | Sculta | turn, slide |
| WEB-05 | common plate; pins and sheets; dials and calendar; lift, book, certificate; track, flag, lever | Sculta; paper in Blender | slide, turn, rise |
| WEB-06 | housing; phone rig and probe; rack, drives, fans, fibre plugs; cylinder, channels, core; task board and gear; rail, cards, vault | Sculta; clear channels in Blender | slide, turn; arm from WEB-03 |
| WEB-07 | document slot, rollers, guide rails | Sculta | turn, slide |
| Artwork | phone layout, project mark, sheet print, tab print | Python with Pillow | none |

## 9. Files

| What | Where |
|---|---|
| Set, parts, light, shared scripts | `07_LCG_Production/LCG08_People/_Group/03_Assembly/` |
| Film scripts and finished pictures | `_Group/03_Assembly/Film/{Scripts,Stills,Frames}`, laid out like the LCG03 film |
| Times, cameras, holds, clips | `_Group/03_Assembly/Film/story.json`: one source for Blender and React |
| Screen positions of modules, choices and the form area | `anchors.json`, written by Blender. Never place a label or click area by eye |
| Scene checkpoints | each component's own folder |
| React | `app/src/experiences/LCG08-People/`, branch `lcg08` |
| Transitions | `08_Transitions/01_Sequential/LCG07_to_LCG08` and `LCG08_to_LCG09` |
| Pictures for the site | `app/public/cinematic/LCG08/<component>/<version>/`, WebP |

Reuse from the LCG03 film: `kit.py`, `render_all.ps1` (can stop and resume) and `pack.py`. In React, `LCG03-Capabilities/Film.jsx` is the pattern.

## 10. React

- **Place on the site:** the Careers section (`section-7`, `/careers`). It comes just before Contact, which is LCG09.
- **From the desk:** the webcam is not clickable yet. Add it in `DeskZoom.jsx` when the scenes are ready. Other sessions share that file, so change only that one entry.
- Scroll chooses the picture. Holds are extra scroll distance on one picture, never a locked page.
- The two branches are side routes. After a click, the scroll position moves to that place in the story, so scrolling continues from there.
- Load only the pictures of the current and next scene.
- Click areas come from `anchors.json` and show only when the camera rests. The same choices exist as normal buttons for keyboard and screen readers, with visible focus. Escape goes back one level.
- Reduced motion: one still per hold, with all text and the form.
- Phones: text and form below the picture, no sideways scrolling at 390 px, touch areas at least 44 px.
- Unfinished scenes stay `PENDING` and are not shown to visitors.

## 11. Build order

The five test pictures are approved to render. Sequences need the owner's go-ahead after that (section 12).

0. **Records:** webcam as the LCG08 device, and the order C01, C02, C04, C03, C05 in the registries. Then create the scenes with `create_scene.py`.
1. **Parts:** WEB-01 to WEB-04, the set in simple form, O-CAM-00 solved. Check with Jolteon.
2. **Look test, five stills:** the open lens, the stamp at the empty OWNER field, O-CAM-00, one value mechanism, one cartridge. Put each beside an approved LCG0102 picture. **The owner approves the look before any sequence.**
3. **S00 and S01,** which settle the size change and the entrance.
4. **S02 and S03,** then **S04,** then **S05,** then **S06,** then **S07** and the extra clips.
5. For each scene: parts, movement check in Blender, draft pictures on the React page, owner review, checkpoint.
6. **Whole flow** reviewed by the owner on the site.
7. **Final pictures** at the settings of section 5, in batches that can resume, overnight.

**Draft pictures:** 1280 × 720, 40 samples, every second picture (about 995 instead of 1989). Glass makes LCG08 slower than the LCG03 film, so time one picture of each scene first and tell the owner the total before starting.

**Checks for every scene**
- First and last pictures match the neighbouring scene. Every return equals its rest picture, including the archive.
- Every module opened first, last and alone shows the right pictures.
- The badge is blank and the phone layout is the same in every shot.
- S05E: the bolts are closed before the second card arrives.
- The feeder never takes a résumé in, and no text says "sent".
- Backwards scrolling works, and copy matches section 7.
- Browser checks and tests only when the owner asks. Otherwise report "not run".

## 12. Owner decisions

**Settled**

1. **Start rendering.** *(Owner, 2026-12-25: start. This covers the five test pictures of step 2.)* *(Owner, 2026-12-25, "ok fix it": fix the two weak pictures, then animate S00 and S01 and render their drafts. Full-quality pictures and the other scenes are not covered.)* *(Owner, 2026-12-25, "ok go ahead": animate S02 and S03 and render their drafts. Full-quality pictures and S04 to S07 are not covered.)*
2. **How the form is submitted.** *(Decided by the owner, 2026-12-25: email draft to hr@mind-pros.com.)*
3. **Form fields and button.** *(Decided by the owner, 2026-12-25: the screenshot, section 7.)*

**Needed before the page goes public**

4. **Privacy Policy (P16).** The form links to it, but the site footer has only the word "Privacy", with no page behind it.

**Can wait; the assumption is used until the owner says otherwise**

5. **Order.** The registry has values before the talent network (C01, C04, C02, C03, C05). Assumed: the guide's order (C01, C02, C04, C03, C05).
6. **Join between S07 and LCG09,** and its light. Assumed: the two proposals in S07.
7. **Sound.** The guide names a motor hum, clicks, a chime and fans. Assumed: silent, with sound possible later as an option the visitor switches on.
