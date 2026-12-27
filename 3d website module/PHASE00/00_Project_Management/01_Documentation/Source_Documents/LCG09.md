# LCG09: The Communication Keyboard

MindPROS / LCG09 Connectivity / production guide, rewritten on 2026-12-25 from the owner's scene guide V1.

One keyboard gives visitors five ways into MindPROS. The first keystrokes introduce the company. After that the visitor follows the scroll or picks any lit section of the keyboard.

**Source.** `LCG09_source_2026-12-25/MindPROS_LCG09_Scene_Guide.pdf` (7 pages). Scenes, timing, keys and copy come from there. Where this file and `F:\mindpros\CLAUDE.md` disagree, `CLAUDE.md` wins.

**Replaces** the Signal story of 2026-12-24, kept in `LCG09_Signal_superseded_2026-12-25.md`. No longer used: the amber Signal, the city, the figures, the arrow-key scenes, the F5 to F8 and ⌘ labels, the globe, and the live 3D world in React.

**Owner's instructions, 2026-12-25:** follow this guide, use the Rust tools and Blender, build the animation in Blender, reach the quality of LCG0102.

**Status (2026-12-25).** All scenes S00 to S06 are rendered and on the local homepage (`phase00`, `/contact`). First version, not approved. The owner authorised the rendering on 2026-12-25. Quality: Cycles, 1280 × 720, 40 samples, 15 pictures per second, 66 s. Scripts, frames and `render.log`: `07_LCG_Production/LCG09_Connectivity/_Group/03_Assembly/Film`; check sheets in `_Group/08_Previews`. The old live 3D version is removed. **Different from this brief:** the folding arms and the paper folder are made with Blender hinges, not BoneDry; the Service field stays hidden (owner, 2026-12-25). Form drafts go to info@mind-pros.com (owner, 2026-12-25). **Not run:** browser tests, phone and keyboard-only checks.

## 1. How it is made

**LCG09 is a film rendered in Blender, played by scroll, with live web text on top.** This is how LCG01 to LCG04 work.

| Job | Tool |
|---|---|
| Hard parts: switches, map pins, mechanisms, symbols | **Sculta** (Rust) |
| Mesh repair or lighter meshes, only when needed | **Hullyeah** (Rust) |
| Two-arm envelope folder (S03) and paper folder (S05) | **BoneDry** (Rust), motion only |
| Quick look at a part, no render | **Jolteon** (Rust, CPU) |
| Rebuilding only what changed | **Goal Planner** (Rust) |
| Assembly, materials, light, cameras, all movement, particles, pictures | **Blender** (`bpy` scripts) |
| Headlines, labels, links, buttons, the form | **React HTML** |
| Scroll | GSAP ScrollTrigger, Lenis and the shared engines in `app/src/core/` |

- No live 3D in LCG09. Its code uses no `three`, `@react-three/*` or new packages.
- No text is baked into the pictures. Print on the keys and parts is fine.
- No Nano Banana or Flow reference is needed. The PDF holds the content references.
- The approved desk master is linked, never edited or saved over.

## 2. Rules that must not break

1. **One home view, K-CAM-00.** Same position, lens, focus and framing between all scenes. The last picture of every return is the same picture, pixel for pixel: render it once and reuse it.
2. **Every scene works alone,** in any order, with no earlier scene seen.
3. **Holds wait for the visitor.** The five offices, the four contacts, the four guidance items and the form never leave by themselves.
4. **Scrolling back** plays the same pictures in reverse.
5. **Everything is mechanical.** Things press, rise, slide, turn, fold or lock. Hard parts never fade in.
6. **Particles are blue-white and brief.** They come from a key, become a letter or land on a key, then dim. Finished text is still and sharp.
7. **Never say "sent".** The site prepares an email draft and the visitor sends it.
8. **Copy exactly as in section 7.** Never invent copy, addresses or services.
9. **Every picture can be rendered alone.** Movement depends only on the frame number and a fixed seed, with no live simulation. This lets a render stop and resume.

## 3. Scene map

66 seconds of motion, 30 pictures per second. Reading and typing time is extra.

| Guide | Project ID | Keys | Seconds | Pictures |
|---|---|---|---|---|
| S00 Arrival | `TR_LCG08_to_LCG09` | whole keyboard | 3 | 90 |
| S01 Contact introduction | `LCG09_P09-C01_S01` | letters | 8 | 240 |
| S02 Global presence | `LCG09_P09-C05_S01` | spacebar | 14 | 420 |
| S03 Contact channels | `LCG09_P09-C02_S01` | F1 to F4 | 14 | 420 |
| S04 Inquiry guidance | `LCG09_P09-C03_S01` | number pad 1, 2, 3, 4, + | 14 | 420 |
| S05 Contact form | `LCG09_P09-C04_S01` | main Enter | 8 | 240 |
| S06 Return to workstation | `LCG09_P09-C04_S02` (registered for the old ending, reused) | whole keyboard | 5 | 150 |
| **Total** | | | **66** | **1980** |

**Extra short clips** for direct clicks, about 1 second each: from K-CAM-00 straight to F2, F3, F4, 2, 3, 4 and +. F1 and 1 use the start of their scene. Each clip ends on the exact picture of that item's hold in the main film, so scrolling continues from there. Leaving plays the clip backwards.

## 4. The keyboard

The approved Keychron Q6 Max (PER-001 / AST-006), 446 × 138 mm, from `MW_P00_Master_v051.blend`. A working copy with separately moving keys exists: `_Group/03_Assembly/LCG09_keyboard_v002.blend`. For this guide make **v003** from the master with `build_keyboard.py`; never overwrite v002.

Key centres measured in that file, in millimetres from the keyboard's origin (x right, y away from the typist):

| Key | Object | x, y | Cap size | Label now | Label needed |
|---|---|---|---|---|---|
| Spacebar | `AST_006_Keycap_SPACE` | -83.3, -52.3 | 117.9 × 18.6 | none | globe |
| F1 | `…_F1` | -181.0, 47.4 | 17.9 × 18.6 | F1 | phone, with small F1 |
| F2 | `…_F2` | -161.9, 47.4 | same | F2 | mail, with small F2 |
| F3 | `…_F3` | -142.9, 47.4 | same | F3 | government, with small F3 |
| F4 | `…_F4` | -123.8, 47.4 | same | F4 | talent, with small F4 |
| 1, 2, 3 | `…_NUM1`, `NUM2`, `NUM3` | 147.6, 166.7, 185.7, all at -33.3 | same | number | unchanged |
| 4 | `…_NUM4` | 147.6, -14.3 | same | number | unchanged |
| + | `…_NUMPLUS` | 204.8, -4.8 | 17.9 × 37.5 | + | unchanged |
| Main Enter | `…_ENTER` | 50.0, -14.3 | 41.7 × 18.5 | a wide label with no arrow | add a ↵ arrow |

- 4 sits above 1, not beside 3. The + key is two rows tall. Plan the S04 camera for this.
- The symbols are cut slightly into the cap and light shines through them. They stay part of the real key, as the owner asked on 2026-12-24. ⌘ and F5 to F8 get their normal labels back.
- F1 to F4 and the number pad are white, Enter is teal. In the dark studio, white caps read as dim grey-blue until lit.
- Key travel is 3.5 mm at most. Cap, label and stem move together.

### What is missing for close-ups

The desk model was made to be seen from a chair. Inside, these parts are only simple blocks:

| Part | In the model today | Needed |
|---|---|---|
| Switch | plain 14 × 14 × 2.5 mm block | housing with clear top, stem with rails, spring, two copper contact leaves, pins |
| Stabilizer (space, Enter, +) | simple shape | wire, clips, housings, a little grease shine |
| Circuit board | flat plate | layered edge, tracks, solder joints, small parts, print. Reuse the LCG02 board parts (HW-010 to HW-013) |
| Plate and case, inside | flat | bevels, cut-outs, screws, foam layer, fine machining marks |
| Keycap, underside | not checked | walls, ribs, stem socket, slight plastic translucency |

Build these once, as **PER-001 close-up parts**. Use them only for the keys the camera comes near: Space, F1 to F4, 1 to 4, +, Enter and the first letter key.

### The chambers

The real gap under a key is only a few millimetres. S02, S04 and S05 therefore play in **separate sets** built at the same scale and joined to the keyboard at a dark moment: the camera passes the stabilizer or spring, the housing fills the picture, and the set starts on a matching picture. It must look like one move. The set keeps the same walls, copper, light direction and underside of the key overhead, so the visitor still feels inside the keyboard.

## 5. Quality: the LCG0102 level

Same standard as the approved LCG01 and LCG02 pictures. Reuse `LCG01_Identity/_Group/03_Assembly/Scripts/core_set.py` (studio, light cards, camera orbit, Cycles settings) before writing anything new.

| Item | Setting |
|---|---|
| Final pictures | Cycles OptiX, 1920 × 1080, 128 samples, denoised, 30 fps |
| Phone pictures | own camera, subject in the upper part; rendered 720 × 1080, 480 × 720 on the site |
| Colour | AgX, "Medium High Contrast" |
| Studio | nearly black; two or three narrow soft strips draw the metal edges; cool from behind and right, neutral from the left |
| Surroundings | 7 to 25 % of the subject's light |
| Lens | 60 to 90 mm for close-ups; about 50 mm for K-CAM-00 |
| Focus | shallow, the described part always sharp |
| Movement | one move at a time, slow start and stop, no bounce, spin or shake |
| Surfaces | slightly uneven gloss, very fine scratches, small bevels, real thickness, never dirty |
| Text area | dark and calm behind the text, 4.5:1 contrast |

**A shot is good enough when**
- it stands beside an approved LCG0102 picture without looking plainer;
- edges, gaps, layers and contact shadows are visible at full size;
- no part passes through another: check start, middle and end with `overlap_check.py`;
- no flicker, no crawling noise, no jump at a join.

## 6. Scenes

Times are seconds inside each scene. **Hold** means the story waits for the visitor.

### S00 Arrival · `TR_LCG08_to_LCG09` · 3 s

| Time | Picture |
|---|---|
| 0–2 | From the webcam or the Phase 00 desk, glide down to the keyboard. The monitors soften, the aluminium frame comes into focus |
| 2–3 | Settle at K-CAM-00. A text cursor blinks before the first key drops |

**K-CAM-00:** raised three-quarter view, the whole keyboard at about 78 % of the picture width, room above for the headline. Starting value for the test: 50 mm lens, about 0.8 m away. Solve the exact position by script from the keyboard's corners, then lock it in `story.json`.

LCG08 has no brief yet, so the default start is the Phase 00 desk (`CAM_MASTER`).

### S01 Energy becomes language · P09-C01 · 8 s · camera stays at K-CAM-00

> **Changed on the website (owner, 2026-12-26):** S01 no longer types its text and shows no particles. The keyboard stands still, its keys light up in one melt (pictures 39 and 164 of the film), and the text comes in like every other section (`text_style.md`, section 5). The names beside the keys and the button "Find the right contact" are gone too: a key shows its name when it is pointed at. The rest of this scene description is kept as history.

| Time | Picture |
|---|---|
| 0–1 | The first letter, C, is pressed. A fine blue-white burst escapes the seam between stem and housing; the first particles draw the letter beside the cursor |
| 1–2 | Faster keystrokes. Small streams arc from the matching keys and form CONTACT MINDPROS |
| 2–4 | "Start with the need," in white, then "not the solution." in blue. Several letters form at once. Each key springs back before it is struck again |
| 4–7 | The paragraph appears in short word groups. Particles dim as it fills |
| 7–8 | The cursor blinks twice. Four streams land on the spacebar, F1 to F4, the number pad and Enter. **Hold**, with the four names beside their keys |

- **Build:** key presses and particles in Blender. Letter shapes for the particles come from the site font (Inter), placed by `anchors.json`. The sharp web letter appears as its particles arrive.
- **Click:** "Find the right contact" opens S03. Scrolling goes to S02. The letter area replays the introduction.

### S02 A map beneath the spacebar · P09-C05 · 14 s

> **Changed on the website (owner, 2026-12-26):** the office names stand as a list on the left, not beside the pins. Each comes as its pin rises. Pointing at an office raises its pin, pointing at a pin lights up its office, and a click on either shows the full address in the list. At the hold the last ring first runs out, then the five pins stand alone: `Film/Scripts/ring_end.py` draws these pictures (`ring_01` to `ring_10`) and the way out without the ring (`f_00331` to `f_00335`). Raw pictures: `Film/Ring_v001`. **A new render of the map must draw them again.**

| Time | Picture |
|---|---|
| 0–2 | Camera goes down to the spacebar. The bar sinks evenly. Follow its light through the gap beside the stabilizer wire |
| 2–4 | Past the housing and spring. The copper contacts meet; a thin pulse runs along the circuit board into the open space under the bar |
| 4–6 | Metal pins rise in waves and form the continents above sunken oceans. "Our Global Presence" over the wide map, then move toward eastern North America |
| 6–11 | One click per second: Baltimore HQ, Baton Rouge, Columbia, Toronto, Quebec City rise. Particles spell each label. Short lines separate near offices |
| 11 | **Hold** on the five offices |
| 11–14 | Widen to the world, climb past the spring, clear the rising spacebar, settle at K-CAM-00 |

- **Build:** one pin from Sculta, thousands of copies placed by Geometry Nodes. Land or sea comes from the map files already in `_Group/03_Assembly/Maps/`. Pins are finer around eastern North America. Baltimore has a taller pin and an HQ label.
- **Click:** a marker shows its address. Return to the five-office view before leaving.

### S03 Four ways to connect · P09-C02 · 14 s · the camera stays above the keyboard

> **Changed on the website (owner, 2026-12-26):** the header link "Contact channels" and the F1 key play all four channels one after the other, stop 1.5 seconds at each to read it, and end on the list of all four. F2, F3 and F4 start at their own channel and play on to the same list. A scroll, click or key stops it. The header links "Global presence" and "Contact form" work the same way: each starts at the first picture of its own scene and plays to its last text. "Inquiry guidance" plays only about 1.5 seconds, the board coming together, and ends on "Tell us what you're working toward." (owner, 2026-12-26). At the list of all four channels, pointing at a text or at its key makes the key rise and the text light up (no blue light on the key); there the key is the same link as the text.

Each function key builds one small object on its own surface. Earlier objects stay in place.

| Time | Key | Picture |
|---|---|---|
| 0–2 | all | Frame the four keys. Their symbols light under "The right conversation starts here." |
| 2–4 | F1 Phone | Two diaphragms exchange a visible wave. The returning wave settles into a receiver |
| 4–6 | F2 Email | A thin sheet rises from the key. Two arms fold it into an envelope |
| 6–8 | F3 Government | Metal columns rise. A contract slides between them and stops at the entrance |
| 8–10 | F4 Talent | A résumé slides into an archive with its profile tab visible |
| 10–12 | all | Pull back just enough to show all four. **Hold** |
| 12–14 | all | The objects sink into the caps, the symbols stay lit, return to K-CAM-00 |

- **Build:** every object fits a 17.9 × 18.6 mm key top and rises through a neat opening in the cap. Check beside the old parts `KEY-02_parts_v002` (receiver, envelope, letter, columns, roof, sheet) before making new ones; they were made for a simpler look and will need more detail. The folding arms are the BoneDry job; the paper follows with Blender hinges.
- **Government object:** invented, with no seals, logos or real buildings.
- **Click:** each key opens its own item. The contact link is a separate button, so playing the animation never starts a call or an email.

### S04 Four details make an inquiry · P09-C03 · 14 s

| Time | Key | Picture |
|---|---|---|
| 0–2 | 1 2 3 4 + | Approach, the five keys light, go down between them. "Give the team enough to act." |
| 2–4 | 1 Outcome | A marker moves along a track to a fixed destination. The first plate is stamped |
| 4–6 | 2 Capability | A tool carousel turns until one tool fits the open socket |
| 6–8 | 3 Timing | A calendar wheel, a location dial and an engagement selector line up |
| 8–10 | 4 Constraints | Adjustable stops narrow the working area. The carriage adapts to the limits |
| 10–12 | + | Four rails guide the plates into one document. Follow it upward. **Hold** with all four items beside "Draft an inquiry" |
| 12–14 | | The document lowers, back to K-CAM-00. If the visitor chose the draft, go on from there to Enter |

- **Build:** four mechanisms and one shared plate design in Sculta. Each finished plate stays visible until + brings them together. The existing tools, gears and calendar parts may serve as a start.
- **Click:** 1 to 4 open their item, + shows the whole list. The form can be opened without the four steps.

### S05 Prepare an email inquiry · P09-C04 · 8 s

| Time | Picture |
|---|---|
| 0–2 | Particles run along the Enter arrow. The key sinks. Slip beside the stabilizer and through the spring |
| 2–4 | A document platform rises. **The camera locks before the form appears.** Text left, form right |
| 4–5 | **Hold** while the visitor types; the press answers each field |
| 5–6 | On "Prepare email inquiry" the parts line up and the sheet folds into an envelope. The email draft opens. The envelope stays until the visitor leaves |
| 6–8 | "Back to keyboard": rise through the spring as Enter releases. Back at K-CAM-00 with the answers kept |

**The answers to the fields** are small separate clips, because visitors fill the form in any order. The camera is locked, so each mechanism has its own area of the picture that no other one touches. Each area is one cropped clip over the same background picture:

| Field | Clip |
|---|---|
| Full name | a name plate slides in |
| Email address | an email strip lines up |
| Phone number (optional) | rollers turn |
| Service (optional) | the service dial turns |
| Message | the document moves forward |

No light or shadow may cross from one area into another. Before the fold, the five parts go back to one fixed position, so a single folding clip fits every combination. These clips are extra to the picture count in section 3.

- **Rules:** full name, email and message are required. Scroll movement pauses while editing. If no mail app opens, the answers stay in the form. Visitors who skip the form leave the same way.
- **Answers are never stored or sent anywhere by the site.**

### S06 Return to the workstation · 5 s

| Time | Picture |
|---|---|
| 0–1 | **Hold** at K-CAM-00 with all four destinations and the replay. The exit starts only when the visitor scrolls on or picks "Return to workstation" |
| 1–2 | One quiet wave across the letters, like the first keystroke. The four sections go back to desk light |
| 2–5 | Pull back to the seated Phase 00 view (`CAM_MASTER`). Monitors, webcam and PC come into focus. The desk controls return when the camera stops |

The last picture must match the Phase 00 desk picture already on the site.

## 7. On-screen text

From the guide's content pictures. Use word for word.

| Scene | Text |
|---|---|
| S01 | CONTACT MINDPROS |
| | Start with the need, / not the solution. *(second line blue)* |
| | Share the constraint, requirement, or outcome. MindPROS can respond with the right next step — whether that is one specialist, a delivery team, an AI use case, or an infrastructure program. |
| | Button: Find the right contact ↓ |
| | Key names: Global presence · Contact channels · Inquiry guidance · Contact form |
| S02 | OUR LOCATIONS / Our Global Presence |
| | Baltimore HQ: 21 Governors Ct, Suite 180 |
| | Baton Rouge: 301 N Main St |
| | Columbia, SC: 1501 Main St, Suite 501 |
| | Toronto: Canada Office |
| | Quebec City: Canada Office |
| S03 | GET IN TOUCH / The right conversation starts here. / Choose the contact route that best matches your need. |
| | PHONE / +1 (410) 775-5999 / Speak with the MindPROS team |
| | EMAIL / info@mind-pros.com / General inquiries and project discussions |
| | GOVERNMENT / Contract inquiry / Email the team about public-sector requirements |
| | TALENT / hr@mind-pros.com / Career and talent network inquiries |
| S04 | A USEFUL FIRST MESSAGE / Give the team enough to act. / A short, specific note gets to the right person faster. Include: |
| | 01 The business or mission outcome |
| | 02 The capability or role you may need |
| | 03 Timing, location, and engagement model |
| | 04 Constraints such as security, procurement, or technology |
| | READY WHEN YOU ARE / Tell us what you're working toward. / Use a guided email draft to share the essentials. You can edit everything before sending. / Button: Draft an inquiry → |
| S05 | SEND AN INQUIRY / Tell us about your requirements. |
| | Share a few details and we'll help route your inquiry to the right team. You can also call +1 (410) 775-5999 or email info@mind-pros.com. |
| | Submitting this form opens your email app with the details filled in. Review the draft and press Send to deliver your message. |
| | Fields: * Full name (Your full name) · * Email address (you@company.com) · Phone number (Optional) · Service required (Select a service (optional)) · * Message (Describe your needs, timeline, and any important constraints) |
| | Button: Prepare email inquiry → / Your message is not sent automatically. |
| Controls | Back to keyboard · Return to workstation |

- **Full addresses:** the site footer already lists all five. Clicking a marker shows that full address from the same shared source, so map and footer never differ.
- **Links:** `tel:+14107755999`, `mailto:info@mind-pros.com`, `mailto:hr@mind-pros.com`. Contract inquiry also opens `mailto:info@mind-pros.com` (owner, 2026-12-25).

## 8. Parts to build

Search the libraries first; make each shape once and place linked copies. New Sculta sets go in `_Group/03_Assembly/Sculta/{Scripts,Exports}` in millimetres, one named part per material, all watertight.

| Set | Contents | Tool | Moves by |
|---|---|---|---|
| KEY-01 v003 | globe, phone, mail, government, talent and Enter arrow symbols | Sculta (`make_symbols.py`) | with the key |
| KEY-03 | detailed switch, stabilizer, spring, contact leaves | Sculta; spring in Blender | press |
| KEY-04 | map pin, office pins, HQ pin, map frame | Sculta | Geometry Nodes rise |
| KEY-05 | diaphragms, receiver, folding arms, columns, contract, archive, résumé | Sculta; paper in Blender | rise, slide; arms from BoneDry |
| KEY-06 | track and marker, tool carousel, three dials, stops and carriage, stamped plate, rails | Sculta | slide, turn |
| KEY-07 | document platform, name plate, email strip, phone rollers, service dial, folder | Sculta; paper in Blender | slide, turn; folder from BoneDry |
| Chambers | space, number pad and Enter sets | Blender, from KEY-03 and the board parts | none |
| Particles | bursts, streams, letters | Blender Geometry Nodes, fixed seed | frame number |

## 9. Files

| What | Where |
|---|---|
| Keyboard, chambers, light, shared scripts | `07_LCG_Production/LCG09_Connectivity/_Group/03_Assembly/` |
| Film scripts and finished pictures | `_Group/03_Assembly/Film/{Scripts,Stills,Frames}`, laid out like the LCG03 film |
| Times, cameras, presses, holds | `_Group/03_Assembly/Film/story.json`: one source for Blender and React |
| Screen positions of keys, offices and letters | `anchors.json`, written by Blender. Never place a label or click area by eye |
| Scene checkpoints | each component's own folder |
| React | `app/src/experiences/LCG09-Connectivity/`, branch `lcg09` |
| Pictures for the site | `app/public/cinematic/LCG09/<component>/<version>/`, WebP |

Reuse from the LCG03 film: `kit.py` (materials, light, camera helpers), `render_all.ps1` (can stop and resume) and `pack.py` (WebP). In React, `Film.jsx` and its story clock are the pattern.

## 10. React

- Scroll chooses the picture. Holds are extra scroll distance on one picture, never a locked page.
- Load only the pictures of the current and next scene.
- Clickable key areas come from `anchors.json` and show only when the camera rests. The same choices exist as normal buttons for keyboard and screen readers, with visible focus.
- On wide screens the text scales with the picture so particles and letters meet. On phones the text sits below the picture and the particles fade before reaching it.
- Reduced motion: one still per hold, with all text and the form.
- Phones: no sideways scrolling at 390 px, touch areas at least 44 px, form as a normal full-width block.

**The form, contact links and copy already in React can be kept** and updated to section 7. The live 3D files (`world/` and each `Scene.jsx`) are removed only when the film replaces them.

## 11. Build order

Rendering needs the owner's go-ahead (section 12, decision 1).

1. **Parts:** KEY-01 v003 and KEY-03, keyboard v003, K-CAM-00 solved. Check with Jolteon.
2. **Look test, five stills:** K-CAM-00, under the spacebar, F1 to F4 with objects, one number mechanism, the Enter press. Put each beside an approved LCG0102 picture. **The owner approves the look before any sequence.**
3. **S01 with S00:** settles particles, letters and text together.
4. **S02,** then **S03,** then **S04,** then **S05** with its field clips, then **S06** and the direct-click clips.
5. For each scene: parts, movement check in Blender, draft pictures on the React page, owner review, checkpoint.
6. **Whole flow** reviewed by the owner on the site.
7. **Final pictures** at the settings of section 5, in batches that can resume, overnight.

**Draft pictures:** 1280 × 720, 40 samples, every second picture (990 instead of 1980). The LCG03 film took about 1.5 seconds per picture at this setting. LCG09 may be slower, so time one picture of each scene first and tell the owner the total before starting.

**Checks for every scene**
- First and last pictures match the neighbouring scene. Every return equals K-CAM-00: compare keyboard edges, labels and click areas.
- Direct entry to every item works from the overview, in any order.
- Backwards scrolling shows the same pictures.
- Copy matches section 7.
- Browser checks and tests only when the owner asks. Otherwise report "not run".

## 12. Owner decisions

**Needed first**

1. **Start rendering.** Done: the owner authorised it on 2026-12-25.
2. **F1 to F4: on top or inside?** *(Decided by the owner, 2026-12-25: stay above the keys.)* This replaces the 2026-12-24 request to go inside.

**Needed before the page goes public**

3. **Address for "Contract inquiry".** *(Decided by the owner, 2026-12-25: info@mind-pros.com. Talent stays hr@mind-pros.com.)*
4. **List of services** for the form. Until then the field stays out of the public site.
5. **Address the form's draft goes to.** Assumed: info@mind-pros.com, the general inquiries address.

**Can wait**

6. **The same keyboard is the LCG06 Clients device.** Which one does a click on the desk keyboard open? Assumed: LCG06 on the desk, LCG09 through the Contact section and after the webcam. The registry still says "to be decided" for LCG09.
7. **Start from the webcam.** Depends on the LCG08 brief.

**Settled by the new guide:** the introduction paragraph, the submit label ("Prepare email inquiry"), number pad instead of arrows, no sound mentioned, and the three unapproved lines of the old version are gone.
