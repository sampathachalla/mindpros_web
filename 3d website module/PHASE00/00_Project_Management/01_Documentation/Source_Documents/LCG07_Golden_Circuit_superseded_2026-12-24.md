> **SUPERSEDED on 2026-12-24.** Do not build from this file. The owner replaced this story with The World Within: see `LCG07.md`.

# LCG07 — The Golden Circuit
MindPROS / LCG07 • Government / Production guide • adapted to the project rules (2026-12-23)

> **Source and adaptation.** This is the owner's LCG07 production guide, adapted so it agrees with `F:\mindpros\CLAUDE.md` and the documents in `01_Documentation`. The original PDF text is kept unchanged in `LCG07_source_2026-12-23.md`. Story, scenes, copy, palette and prompt texts are unchanged; what changed is where files go, the IDs used, the tools, Flow credit use, approvals, testing, and how unconfirmed facts are handled. Where the guide and the project rules disagreed, the project rules win, and the open choices are listed under "Owner decisions" below.

## Project adaptation

### What changed and why

| Original guide | Adapted | Project rule |
|---|---|---|
| "Implement and test the feature. Start with a working preview." | Building starts only once the owner sets the phase. Until then: prompts, records and plans only. | The phase is `PHASE_00_MASTER_WORKSTATION`; only the owner sets the phase. |
| "Mount the left Samsung Odyssey OLED G8 G80SD in portrait" | The left monitor is DSP-002 (Government Monitor), already the vertical monitor of the approved desk. Its orientation, arm and webcam are **checked** read-only. If the model, rotation or mount must change, that is a change to the approved master and needs an owner instruction (Owner decision 2). | The master is approved at MW10; never restart approved work. |
| `production/lcg07/…` | `07_LCG_Production/LCG07_Government/<component>/` and `_Group/` (12-folder layout) | `production/` is the engine toolkit |
| Scenes and camera markers S00–S06 | Registered components, scenes and transitions (table below). In code and registries S01–S07 are transition types, so the Blender camera markers are named `LCG07_M00` … `LCG07_M06` instead. | Registries; scene IDs `LCG07_P05-C0x_S01` |
| MON-01 … MON-06 | Kept as local asset names of LCG07 (`_Group/03_Assembly` or each component's `03_Local_Assets`), not registry asset IDs. | `Naming_Conventions.md`, asset registry |
| Flow ambient loop as a 720p master | Flow clips are **360p motion references only** and never ship. The idle loop is built as SVG and GSAP. | `Reference_Generation.md`: "Videos never ship" |
| HyperFrames for wallpaper motion | Not used: HyperFrames is not installed. SVG and GSAP in the component's `animation.gsap.js`. | Use the minimum toolset; reuse `app/src/core/` |
| FFmpeg for encoding | Not installed. Blender writes frame sequences or video directly; install FFmpeg only if the owner agrees. | `CLAUDE.md` |
| "Eevee for group review and Cycles for approved final shots" | L03 playblasts and selected frames while building; EEVEE 1280×720 when LCG07 is complete (L04); Cycles only after the owner approves the complete project (L06). Low-sample Cycles keyframes are allowed for the glass. | `Rendering_Strategy.md` |
| "Run available lint, tests and production build"; "Test both entry routes …" | Lint and production build may run. Tests are written and run only when the owner asks (`pros-test-web`, `pros-test-components`). Browser checks only on request. | Testing rules |
| "Save checkpoints per scene" | CP01–CP08 per component, versioned, with `create_checkpoint.py`. | `Checkpoint_Policy.md` |
| Contract facts and "Verified" badge | Business facts are never invented or asserted. All four credentials and the contract link are withheld from visitors until the owner confirms them (Owner decisions 3 and 4). | "Never fabricate dimensions, approvals …" |
| LCG08 "webcam" | LCG08's device is TBD in the registry. The exit is the registered `TR_LCG07_to_LCG08`; the webcam stays a proposal until the owner confirms it (Owner decision 5). | Unconfirmed devices stay TBD |

### Scene and transition map

| Guide | Project ID | Type | Notes |
|---|---|---|---|
| S00 Phase00 idle | Phase 00 desk, DSP-002 screen content (`app/src/experiences/phase00/DeskScreens.jsx`) | Desk state | Wallpaper MON-01; the desk render stays the approved one |
| S01 Transparent reveal | `TR_LCG06_to_LCG07` (P02-C03 → P05-C01), plus the desk click on the Government monitor | Sequential transition | `08_Transitions/01_Sequential/LCG06_to_LCG07`; both entries join this camera path |
| S02 Government introduction | `LCG07_P05-C01_S01` | Component scene | P05-C01 Government Introduction |
| S03 Featured contract | `LCG07_P05-C02_S01` | Component scene | P05-C02 Featured Contract |
| S04 Credentials | `LCG07_P05-C03_S01` | Component scene | P05-C03 Procurement Credentials |
| S05 Delivery (A–D) | `LCG07_P05-C04_S01` | Component scene | P05-C04 Government Delivery Process |
| S06 Reassembly and exit | `TR_LCG07_to_LCG08` (P05-C04 → P08-C01) | Sequential transition | `08_Transitions/01_Sequential/LCG07_to_LCG08` |
| (not in the guide) | `TR_P07-C02_to_P05` | Interactive detail, incoming | Already registered: from LCG04 P07-C02 into P05-C01. LCG07 has no outgoing branch, as the guide says. |

The camera is one continuous path kept in `_Group/04_Cameras`. Each component scene owns its frame range of that path, so each can be changed and checkpointed on its own, and each `exit_state.json` is the next one's `entry_state.json`.

| Marker | Guide name | Frame (30 fps, editable) | Owner |
|---|---|---|---|
| `LCG07_M00` | S00 | 0 | Desk state |
| `LCG07_M01` | S01 | 75 | TR_LCG06_to_LCG07 |
| `LCG07_M02` | S02 | 150 | P05-C01 |
| `LCG07_M03` | S03 | 240 | P05-C02 |
| `LCG07_M04` | S04 | 330 | P05-C03 |
| `LCG07_M05A` … `LCG07_M05D` | S05-A … S05-D | 420, 480, 540, 600 | P05-C04 |
| `LCG07_M06` | S06 | 720 | TR_LCG07_to_LCG08 |

### Owner decisions

1. **Phase and branch.** LCG07 starts when the owner sets the phase. The code needs a branch the owner names (`phase00` holds Phase 00 only).
2. **Left monitor.** The guide calls it a Samsung Odyssey OLED G8 G80SD in portrait. The registry has DSP-002 "Government Monitor". If the approved desk's left monitor is not already that model in portrait, changing it alters the approved master; this needs an explicit owner instruction and a new master version.
3. **Credentials.** The GSA Schedule (47QTCA21D006N, SIN 54151S), DUNS (080027467) and "Minority-owned small business" all need owner confirmation. The "Verified" badge on the Texas contract needs the listing rechecked. Until confirmed, they show in the dev preview only, marked as awaiting approval, and never to visitors.
4. **Official contract link.** No approved Texas DIR listing URL exists anywhere in the project. "View official contract" stays disabled until the owner supplies it.
5. **LCG08 device.** The guide names a webcam; the registry has LCG08 as TBD. Confirming it is the owner's decision.
6. **Texas outline.** The processor needs "an accurate Texas outline from a reviewed vector asset". Its source (for example a public-domain government boundary file) must be one the owner accepts; it is not drawn freehand.
7. **Product copy.** The copy below is owner-supplied and used word for word, and still needs owner approval before visitors see it (`Content.jsx` stays empty until then).
8. **Shipped wallpaper motion.** Recommended: keep the rule that Flow clips never ship, and build the idle loop in SVG. The alternative is an exception allowing a Flow master to ship.

## Claude Code implementation brief

Build Government & Public Infrastructure inside the left portrait monitor (DSP-002) of the existing MindPROS workstation. Read this whole guide and the repository instructions, inspect the current build, then implement **once the owner sets the phase that starts LCG07**. Start with a working preview. Keep the existing project and preserve unrelated changes.

## The experience

From Phase00, a visitor sees a gold civic building on navy glass. The screen separates into three layers. A single illuminated trace leads down a custom board, revealing a Texas processor, four credential modules and four delivery nodes. The camera pulls back and the same building reforms. The interior is a stylized interpretation of monitor hardware.

## First working session

- Read the session-start files in `CLAUDE.md` (project state, current task, phase, registries). Inspect git status, app layout, Blender source, asset IDs, monitor orientation, render conventions, navigation and the registered transitions (`TR_LCG06_to_LCG07`, `TR_LCG07_to_LCG08`, `TR_P07-C02_to_P05`). Record any missing dependencies (`production/tools/Check-Env.ps1`). Reuse existing components and tools where available.
- Keep the main Products screen (DSP-001) in landscape. Check, without changing the approved master, that the left monitor (DSP-002) is portrait 9:16, and check arm clearance, screen UVs, webcam placement, reflections, framing and click targets. Report any mismatch to the owner (Owner decision 2).
- Once the phase allows it, build a low-cost preview (L02 or L03) of the opening, glass reveal and first reading stop. Use a temporary SVG civic outline if needed. Continue the remaining independent work while awaiting media.
- If any image or video reference is needed, immediately provide the owner with complete, copy-ready prompt records in chat (`Reference_Generation.md`) and save them in the Prompts folders. Do not merely list required assets or ask the owner to invent prompts.
- Deliver a working scene, source assets, preview, reproducible build instructions and the standard report: tools run, files, previews, validation, tests (run or "not run"), temporary assets and remaining issues. Do not claim that a placeholder is a finished render. Status goes to `REVIEW_PENDING`; only the owner approves.

## Navigation contract

Click the Government monitor from Phase 00 or scroll in from LCG06, the Keychron Q6 Max keyboard (`TR_LCG06_to_LCG07`). Both entries join the same camera path. Normal forward exit is `TR_LCG07_to_LCG08` (the guide proposes the webcam; LCG08's device is still TBD). Back to workstation returns to the Phase 00 overview (`NavigationHistory`). The official contract is an external destination. LCG07 has no outgoing internal branch; the registered incoming branch from LCG04 P07-C02 lands on P05-C01 and returns to its source.

## Build contract

- **React:** `app/src/experiences/LCG07-Government/` with `index.jsx`, `group.config.js`, `group.timeline.js`, `components/` and `transitions/`. One 12-file folder per component: `P05-C01-GovernmentIntroduction/`, `P05-C02-FeaturedContract/`, `P05-C03-ProcurementCredentials/`, `P05-C04-GovernmentDeliveryProcess/`. Shared engines stay in `app/src/core/`. `registry.generated.js` is generated; never edit it.
- **Production:** `07_LCG_Production/LCG07_Government/<component>/` (12-folder layout) and `_Group/` for the shared board, glass stack and camera (`03_Assembly`, `04_Cameras`, `05_Lighting`, `07_Continuity`). Blender scripts in each `07_Blender/Scripts`; reusable modules in `05_Blender/02_Scripts/<Area>/` after checking `script_registry.json`. Transitions in `08_Transitions/01_Sequential/LCG06_to_LCG07` and `…/LCG07_to_LCG08`.
- **Delivery:** `app/public/cinematic/LCG07/<component ID>/` (`manifest.json`, `anchors.json`, `vNNN/`), transitions in `app/public/cinematic/transitions/<TR_…>/`. Publish only the changed component with `npm run cinematic:sync -- --scene <ID>`. Unfinished components stay `PENDING` and are never shown to visitors.
- **Facts:** contract and credential values live in one data record with a status per value (`confirmed` or `awaiting owner`). The site shows only confirmed values; review notes are stored separately from public copy.

# Build the portrait environment

## One board, one signal, one camera

Use a single vertical motherboard behind the display. Keep fine detail near the edges and leave a dark, uncluttered area for live text. Frame the board on the right of a wide browser view. On narrow screens, stack the artwork above the text. The physical monitor remains portrait in both layouts.

## Asset inventory

These are local assets of LCG07, kept in `_Group/03_Assembly` (shared) or the owning component's `03_Local_Assets`. DSP-002 itself is the shared library asset and is linked, never copied or edited.

- MON-01 · OLED surface. One 9:16 animated wallpaper shared between Phase00, the introduction and the final reconstruction.
- MON-02 · Transparent display stack. Three planes with subtle edge bevels and restrained reflections. Separate along the screen normal, then slide slightly apart to reveal a route for the camera.
- MON-03 · Contract processor. One brushed metal package with a recessed gold perimeter and an accurate Texas outline from a reviewed vector asset (source to be accepted by the owner, Owner decision 6).
- MON-04 · Credentials. One reusable chip body instanced four times in a 2 × 2 bank. Use distinct document, civic building, ID card and people symbols.
- MON-05 · Delivery. One circular node instanced four times along a vertical route. Use target, connected people, activation and performance symbols.
- MON-06 · Connectivity. One continuous curve network on a navy board. Animate a gold highlight with a soft trailing glow. Keep inactive traces quiet.

## Production choices

Use existing static assets, or Sculta for new hard-surface shapes (processor package, chip body, node), where available. Build missing simple shapes with Blender Python. Assemble materials, bevels, glass, lighting, signal curves and camera in Blender. Geometry Nodes are optional. Keep the circuit in a single coordinate system and attach named anchors to every selectable object.

Suggested palette uses midnight #07172E, brushed silver #B7C4D4, warm gold #E6B75E and off-white #F2F6FC. A soft neutral key defines metal edges. One cool rim separates the glass. Gold marks the current route. Never use color alone to communicate a credential status.

Use fast viewport previews while building (L02 and L03), EEVEE 1280×720 for the completed LCG07 review (L04), and Cycles only after the owner approves the complete project (L06); low-sample Cycles keyframes are allowed in development for the glass. Keep the existing render pipeline. Use SVG and GSAP for wallpaper motion (HyperFrames and FFmpeg are not installed), Blender for frame sequences, and React with GSAP ScrollTrigger for interactive playback and readable overlays.

# S00–S02 · Enter Government

## S00 · Phase 00 desk, DSP-002 idle | MON-01

Create a front-facing civic facade from fine gold lines on midnight blue. Keep the building recognizable at desk scale. Hold its silhouette while one restrained highlight travels through the columns. Loop softly without flashes. Add only these two lines as live type.

> GOVERNMENT
>
> Technology Services

Keep the same wallpaper instance or clock during approach. Preserve the active frame when the visitor clicks the monitor halfway through the loop. Hover or keyboard focus should gently brighten the bezel.

## S01 · TR_LCG06_to_LCG07 — Transparent reveal | MON-01 and MON-02

Rendered from the transition scene, which links the approved master and never writes it. Monitor corners per frame come from the existing screen projection (`screenGeometry.js`, `anchors.json`).

Move the camera toward the left screen and align it with the glass. Fade the idle lettering. Let a few gold strokes break into sparks and reveal the three transparent planes. Ease the planes apart. Guide the camera through the gap without crossing visible geometry. A gold trace ignites at the upper edge of the board.

Keep a faint outline of the building on the inner plane. This gives S02 a continuous visual anchor and avoids a second introductory animation. Use a forward dolly with a small lateral adjustment. Test the reverse move before adding fine detail.

## S02 · P05-C01 | Government introduction (`LCG07_P05-C01_S01`)

Move the outlined building right. Hold the camera while the eyebrow fades in, the headline rises a few pixels and the paragraph appears. Gold light travels from the foundation toward the next stop. Keep the text still while the visitor reads.

> GOVERNMENT TECHNOLOGY SERVICES
>
> Mission delivery with a procurement path.
>
> MindPROS supports state and federal government technology programs as a vendor with IT talent, project leadership, software and AI engineering, infrastructure services, capture support, compliant delivery, subcontractor coordination, and contract performance management.
>
> Explore our contract ↓

Selecting the building restores this introduction. Explore our contract and forward scrolling follow the same trace toward P05-C02. A direct selection must synchronize the next scroll position so the camera does not jump back.

# S03–S04 · Contract and credentials

## S03 · P05-C02 | MON-03 (`LCG07_P05-C02_S01`)

Follow the trace down to the machined processor. Dim the surrounding board, illuminate its gold perimeter, then draw the Texas outline. Hold a stable close view. Click the processor to revisit the details. Use live React copy alongside it.

> FEATURED CONTRACT
>
> Texas DIR / ITSAC
>
> An established route to IT talent.
>
> Texas Department of Information Resources
>
> DIR-CPO-5652
>
> Information Technology Staff Augmentation
>
> Contract-backed staffing for public-sector needs.
>
> The State of Texas Department of Information Resources lists MindPROS, Inc. as an ITSAC vendor under contract DIR-CPO-5652.
>
> The vehicle supports worker-based solicitations, requests for resumes, and statements of work, subject to the contract terms and customer requirements.
>
> View official contract ↗
>
> Official Texas DIR contract listing, including terms, documents, and ordering guidance.

Reuse the approved external listing URL from the project. Check the destination and listing before publication. **No such URL exists in the project yet (checked 2026-12-23)**, so the action stays disabled in preview until the owner supplies it (Owner decision 4). Do not invent a destination or independently assert current contract status.

## S04 · P05-C03 | MON-04 (`LCG07_P05-C03_S01`)

All four values below are withheld from visitors until the owner confirms them (Owner decision 3). The dev preview shows them marked as awaiting approval.

Four short paths illuminate the 2 × 2 bank in reading order. Keep one fixed camera. The active module gains a raised edge and a matching label. Selecting it opens its information beside the bank. Closing restores the overview and focus. Forward scroll can proceed without opening every module.

> COMPANY CREDENTIALS
>
> Procurement details, clearly identified.
>
> Published identifiers are separated from details awaiting owner approval.

- P05-C03-B01 · Document · State contract — Texas DIR-CPO-5652. Official Texas DIR ITSAC listing. The supplied screenshot marks this Verified. Recheck the listing before using that badge.
- P05-C03-B02 · Civic building · GSA Schedule — 47QTCA21D006N. SIN 54151S. Owner review. Confirm current schedule status and identifier.
- P05-C03-B03 · ID card · DUNS — 080027467. Owner review. Check the approved company record. Preserve the leading zero.
- P05-C03-B04 · People · Business classification — Minority-owned small business. Owner review. Confirm wording and supporting records.

# S05–S06 · Delivery and return

## S05 · P05-C04 | MON-05 and MON-06 (`LCG07_P05-C04_S01`)

The four credential traces merge into a single vertical line. Use four stops with one shared text area. Show the section introduction before activating the first node. Keep the current step number and title visible while the supporting copy changes.

> FROM REQUIREMENT TO PERFORMANCE
>
> Structured for public-sector accountability.
>
> Contracting officers and program leaders receive a clear view of scope, procurement path, accountable team, reporting cadence, and performance controls before work begins.

### S05-A · P05-C04-B01 | Target

The signal reaches the center of the target. Two fine rings align and settle.

> 01 — ALIGN · Understand the requirement
>
> Clarify scope, environment, labor category, deliverables, security needs, and success measures.

### S05-B · P05-C04-B02 | Connected people

A short gold fork joins three people symbols. Keep previous nodes faintly lit.

> 02 — RESPOND · Assemble the response
>
> Map qualified people and delivery plans to the solicitation or statement of work.

### S05-C · P05-C04-B03 | Activation

One pulse expands from the activation mark. The next path becomes visible.

> 03 — MOBILIZE · Launch with control
>
> Coordinate onboarding, reporting, risk, communication, and contract obligations.

### S05-D · P05-C04-B04 | Performance

A thin line draws across a miniature chart. All four nodes synchronize once.

> 04 — MANAGE · Track performance
>
> Maintain delivery visibility, resolve issues early, and document outcomes.

## S06 · TR_LCG07_to_LCG08 — Reassembly and exit

Pull back until the processor, four modules and four nodes fit in one portrait composition. Fold the layers back together and match the traces to the opening facade. Restore idle playback as the bezel returns. Continue toward LCG08 (P08-C01; the guide proposes the webcam, device still TBD) or settle at the desk if Back was selected. Reverse scrolling retraces the path. P05-C04's `exit_state.json` is the transition's entry state.

# Owner reference prompts

## Mandatory handoff for Claude

Whenever you need any reference image, texture, video or replacement shot, give the owner a complete prompt in chat before depending on it. Provide separate fenced blocks for Nano Banana and Google Flow when both are needed. State purpose, filename, project-relative return folder, attachment order, aspect ratio, resolution, duration, acceptance checks and the next integration step. Print the resolved local destination as well. Never ask the owner to compose the prompt.

Use the following ready-to-send examples for the opening. Start with the image. Request video only if the owner wants generated motion or the SVG preview needs motion guidance. Continue independent work using procedural geometry and SVG. Do not spend credits on the owner's behalf. Every Flow request asks for 360p (or the lowest offered), the cheapest or fastest model, one variation and the shortest useful duration. Save each prompt record in the matching Prompts folder before giving it to the owner, and register returned files in `02_Visual_References/07_Reference_Index/references.json`.

| Guide ID | Reference ID and filename | Folder (under `07_LCG_Production/LCG07_Government/`) |
|---|---|---|
| REF01 | `REF-P05-C01-01_facade.png` | `P05-C01_Government_Introduction/02_References/Nano_Banana/Generated/` |
| REF02 | `FLOW-P05-C01-01_idle_loop.mp4` | `P05-C01_Government_Introduction/02_References/Google_Flow/Videos/` |
| REF03 | `REF-LCG07-01_board.png` | `_Group/02_References/Nano_Banana/Generated/` |
| REF04 | `FLOW-LCG07-01_reveal_study.mp4` | `_Group/02_References/Google_Flow/Videos/` |

Prompt records go in the sibling `Prompts/` folders with the same names ending `_prompt.md`. Accepted images move from `Generated/` to `Approved/` only after owner approval.

## REF01 · Nano Banana | Opening facade

Return `P05-C01_Government_Introduction/02_References/Nano_Banana/Generated/REF-P05-C01-01_facade.png`. Portrait 9:16, target 1080 × 1920. No attachment needed for the first take.

> Create a single edge-to-edge portrait 9:16 digital wallpaper for a premium technology workstation. Draw a symmetrical, generic American civic building in a straight-on architectural elevation. Use a simple triangular pediment, six evenly spaced columns and three broad steps. Fine brushed-gold linework on a deep midnight navy field, restrained silver accents and a single fine gold circuit trace leaving the center of the bottom step. Center the facade slightly below the midpoint and leave the upper quarter calm for live typography. The silhouette must read clearly at thumbnail size. No words, seals, flags, logos, people, monitor frame, room, UI, typography or watermark.

## REF02 · Google Flow | Ambient loop

Attach the approved REF01 as the start and, if supported, end frame. Request a six-second silent portrait draft at 360p (or the lowest offered), cheapest or fastest model, one variation. Use the nearest supported duration. Return `P05-C01_Government_Introduction/02_References/Google_Flow/Videos/FLOW-P05-C01-01_idle_loop.mp4`. No higher-resolution master is requested: the clip guides the SVG loop and never ships (Owner decision 8).

> Animate this exact gold architectural illustration in one locked portrait shot. Keep every column, step, line and outer edge stationary. One thin highlight moves up the center trace, divides evenly along the base and travels gently through the columns. Let the glow return to the original exposure by the final second. Keep the upper quarter empty. Match the first and last frames. No new architecture, zoom, camera drift, cuts, flashes, moving letters, text, logos or sound.

Reject warped architecture, new symbols or a visible loop seam. If the geometry drifts, retain the still and animate a controlled SVG highlight with GSAP.

# Additional references and integration

## REF03 · Optional Nano Banana board reference

Return `_Group/02_References/Nano_Banana/Generated/REF-LCG07-01_board.png`. Attach REF01 for palette only. This is a modeling reference. Build the actual components in Blender.

> Render a clean 9:16 industrial design concept of a stylized OLED controller board, front view, portrait. Near-black navy substrate, brushed silver edges, generous negative space. Place one square gold processor near the upper center, exactly four smaller identical square modules in a two-by-two bank below, and exactly four round nodes down one central line below the bank. One fine gold trace connects the groups. Keep tiny electronics at the perimeter. Restrained macro product lighting, no readable text, labels, seals, extra hero chips, wires crossing the center or complex scenery.

## REF04 · Optional Google Flow motion study

Return `_Group/02_References/Google_Flow/Videos/FLOW-LCG07-01_reveal_study.mp4`. Use a 4–6 second 9:16 draft at 360p (or the lowest offered), cheapest model, one variation, with REF01 first and REF03 last if supported. Use the motion as direction for CAM01. Preserve precise geometry and hit targets in the Blender render.

> Begin on the attached navy and gold civic facade. A narrow glint reveals three thin transparent display layers. They separate slowly along the depth axis as the camera gently pushes forward. The facade dims into a faint reflection and the portrait board becomes clear behind it. Light only the upper route. End in the supplied board composition. Keep the camera upright, with quiet motion, no spinning, no cuts, no disassembly debris, no extra parts, no typography and no sound.

## Review and file organization

- Inspect every returned file. Verify orientation, dimensions, composition, frame count or duration, style and artifacts. Compare first, middle and last frames. If a take fails, send a revised prompt identifying the exact defect and what must remain unchanged.
- Keep issued prompts, references and Flow drafts in each component's (or `_Group`'s) `02_References`, Blender source and scripts in `07_Blender`, and review renders in `08_Previews`. Track status in `state.json` and the registries (`REVIEW_PENDING` until the owner approves). Keep originals intact.
- Put optimized media and posters in `app/public/cinematic/LCG07/<component ID>/vNNN/` through `cinematic:sync`. Keep essential text, icons, contract identifiers and statuses editable. Store review notes separately from public copy. Preserve the original data in preview. Withhold unconfirmed values and verification badges from publication until approved.

# Implementation and acceptance

## One timeline for scroll and click

Name camera markers `LCG07_M00`, `LCG07_M01`, `LCG07_M02`, `LCG07_M03`, `LCG07_M04`, `LCG07_M05A` through `LCG07_M05D` and `LCG07_M06` (the guide's S00 … S06). As a starting point at 30 fps, use frames 0, 75, 150, 240, 330, 420, 480, 540, 600 and 720 respectively. Treat these as editable animation positions. Set 30 fps before any import. Reading time is unlimited. Keep the idle loop independent of travel.

Export clean plates and per-frame screen coordinates for the building, processor, four chips and four nodes. Use a normalized coordinate system with a documented origin. Adjust coordinates for the actual crop and aspect ratio. Use a separate clean overlay or SVG glow for hover effects on pre-rendered hardware. Disable hidden hotspots. No real-time 3D dependency is required.

Use GSAP ScrollTrigger to map scroll to camera progress through the shared engines (`FrameSequencePlayer`, `ScrollTriggerManager`, `TimelineManager`). Use short optimized sequences for reversible travel and lightweight idle animation at stops. Preload nearby frames. Synchronize direct navigation with scroll. Cancel obsolete tweens on interruption. Keep one source of truth for scene, active block, camera progress, entry origin, focus and pause state.

## Reading and accessibility

- Provide a compact section selector for Introduction, Contract, Credentials and Delivery. Direct selection jumps to the correct camera stop. Offer named keyboard controls for all ten blocks and an accessible text alternative to the visual hardware.
- Pause camera travel when a detail is open. Allow content scrolling. Escape or Close restores the previous selection and keyboard focus. Never require hover, rapid gestures or precise tapping.
- Support reduced motion with still compositions and direct section changes. Keep text available on slow connections. Never lock mobile scrolling when content exceeds the viewport.

## Checks before delivery

- Render checks (always): compare the first and final wallpaper frames; check glass clipping, glare and hotspot alignment in the rendered frames; confirm LCG05, DSP-001 and the other workstation assets are unchanged.
- Browser checks (only when the owner asks; each component alone at `/dev/lcg/07/<ID>`): both entry routes, reverse travel, direct jumps, all four credentials and all four delivery stages, the external link, status gating, return to Phase 00 and onward navigation to LCG08; readable copy and focus at desktop, portrait mobile and increased text size.
- Run lint and the production build. Write tests but run them only through `pros-test-web` or `pros-test-components`, or when the owner asks; otherwise report "not run". Save a CP01–CP08 checkpoint per component. Give the standard report: preview commands, changed files, checked paths, outstanding references and limitations. Provide copy-ready prompts for every remaining media dependency.
