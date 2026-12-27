# MindPROS · LCG05 — Products & Innovation
Production guide • adapted to the project rules (2026-12-23)

> **Rendered film (owner decision, 2026-12-25).** The five product showcase (P04-C02) is a Blender film, no longer live 3D: 198 pictures per product, 15 per second, from `07_Blender/Scripts/film05.py` (stories first, then the showroom, which shows them on its displays) and `render_film05.ps1`. The page plays it with `ProductFilm.jsx` on the shared `core/rendering/ScrollFilm.jsx`. Story, copy and product order are unchanged. Where this guide still says live 3D for P04-C02, this note wins. The live 3D files (`world/`) are kept but not loaded.
>
> **Drawn graphics replaced (owner decision, 2026-12-26).** The SVG art of the solution categories (P04-C03: `sol01`–`sol03`), the AI network and the four AI capabilities (P04-C05: `net`, `ai01`–`ai04`) is now eight short Blender films that follow the scroll, with parts built in Sculta. Production: `07_LCG_Production/LCG05_Products/_Group/03_Assembly/Film/Scripts/film05b.py` (parts: `make_parts.py`). Site: `cinematic/LCG05/_group/film_v001/`, played by `SectionFilm.jsx`. Where this file still says SVG for these scenes, the films apply.

> **Source and adaptation.** This is the owner's LCG05 production guide, adapted so it agrees with `F:\mindpros\CLAUDE.md` and the documents in `01_Documentation`. The original PDF text is kept unchanged in `LCG05_source_2026-12-23.md`. Story, scenes, copy, palettes and the prompt texts are unchanged; what changed is where files go, the IDs used, the tools, Flow credit use, approvals and testing. Where the guide and the project rules disagreed, the project rules win, and the open choices are listed under "Owner decisions" below.

## Project adaptation

### What changed and why

| Original guide | Adapted | Project rule |
|---|---|---|
| "Start building in this session" | Building starts only once the owner sets the phase. Until then: prompts, records and plans only. | The phase is `PHASE_00_MASTER_WORKSTATION`; only the owner sets the phase. |
| `src/features/lcg05/` | `app/src/experiences/LCG05-Products/` with one 12-file folder per component | `React_Component_Architecture.md` |
| `production/lcg05/…` | `07_LCG_Production/LCG05_Products/<component>/` (12-folder layout) | `production/` is the engine toolkit and is not used for content |
| `public/media/lcg05/` | `app/public/cinematic/LCG05/<component ID>/` (`manifest.json`, `vNNN/`), published with `npm run cinematic:sync -- --scene <ID>` | React architecture, versioned delivery |
| Scenes S00–S07 | Registered components, scenes and transitions (table below). "S01–S07" is kept out because in the project those names are transition types in `TransitionManager`. | Registries; scene IDs `LCG05_P04-C0x_S01` |
| Four content sections (P04-C02 and P04-C04 merged) | Five registered components kept. P04-C02 is the carousel; P04-C04 is its "Explore details" mode, as its own component sharing the same stage and product record. | `component_registry.json` (42 components, independently editable) |
| Flow clips shipped as 720p/1080p masters | Flow clips are **360p motion references only** and never ship. The shipped motion is built as SVG and GSAP from the accepted Nano Banana art (see Owner decision 1). | `Reference_Generation.md`: "Videos never ship", 360p, cheapest model, shortest duration, one variation |
| HyperFrames compositions | Used, on owner decision (2026-12-23): one composition per product animation, run with `npx hyperframes` (no app dependency). The website runs the same SVG and GSAP timeline through each component's `animation.gsap.js`. | Owner decision; reuse `app/src/core/` |
| FFmpeg and ffprobe for inspection, trims, posters, encoding | FFmpeg is not installed. Frame sheets of returned Flow clips are made with the existing local method; posters come from SVG or Blender stills. Install FFmpeg only if the owner agrees. | `CLAUDE.md`: FFmpeg is not installed |
| Run tests; test viewports, screenshots and devices | Tests are written (`Scene.test.jsx`) but run only when the owner asks, through `pros-test-web` or `pros-test-components`. Browser and viewport checks only on request. Lint and production build may run. | Testing rules in the global instructions |
| Mark media accepted or production-ready | Only the owner approves. Status goes to `REVIEW_PENDING`, never `APPROVED`, without explicit approval. | Phase and approvals |
| Camera plates from the workstation | Rendered from separate component or transition scenes that **link** the approved master (the version named in `project_state.json`). The master is never written. Monitor corners come from the existing screen projection (`screenGeometry.js`, `DeskScreens.jsx`, `anchors.json`). | Master never depends on components; linked assets |
| Renders at any quality | L03 playblasts and selected frames during development; EEVEE 1280×720 only when the LCG is complete (L04). | `Rendering_Strategy.md` |
| Checkpoints "per component" | CP01–CP08 per component, versioned, created with `create_checkpoint.py`. | `Checkpoint_Policy.md` |

### Scene and transition map

| Guide | Project ID | Type | Device or route |
|---|---|---|---|
| S00 Phase00 and opening montage | Phase 00 desk, DSP-001 screen content (`app/src/experiences/phase00/DeskScreens.jsx`) | Desk state | Samsung Odyssey OLED G8 32-inch G80SD (DSP-001); the Government monitor (DSP-002) stays unchanged |
| S01 Camera entry | `TR_LCG04_to_LCG05` (P11-C03 → P04-C01), plus the desk click on the monitor | Sequential transition | `08_Transitions/01_Sequential/LCG04_to_LCG05` |
| S02 Products introduction | `LCG05_P04-C01_S01` | Component scene | P04-C01 Products Introduction |
| S03 Solution categories | `LCG05_P04-C03_S01` | Component scene | P04-C03 Solution Categories |
| S04 Transforming carousel | `LCG05_P04-C02_S01` (carousel) and `LCG05_P04-C04_S01` (Explore details) | Component scenes | P04-C02 Five Product Showcase, P04-C04 Detailed Product Showcase |
| S05 AI product capabilities | `LCG05_P04-C05_S01` | Component scene | P04-C05 AI Product Capabilities |
| S06 Branch to P11 | `TR_P04-C05_to_P11` with its return path | Interactive detail transition | NVIDIA DGX Spark (DEV-002), LCG04 P11-C01 |
| S07 Exit | `TR_LCG05_to_LCG06` (P04-C05 → P06-C01) | Sequential transition | Keychron Q6 Max (PER-001) |

The registered order inside LCG05 is P04-C01 → P04-C03 → P04-C02 → P04-C04 → P04-C05, which matches the guide. The scenes are not registered yet; they are created with `create_scene.py` once the owner starts LCG05.

AN01–AN05 (product animations) and TR01–TR06 (product morphs) stay as internal IDs inside P04-C02 (TR05 inside P04-C05). They are not registry transitions.

### Owner decisions

**Decided by the owner on 2026-12-23:**
- **Phase:** set to `PHASE_01_LCG05_PRODUCTS` on owner instruction. LCG05 is `IN_PROGRESS`; scenes `LCG05_P04-C01_S01`, `LCG05_P04-C03_S01`, `LCG05_P04-C02_S01`, `LCG05_P04-C04_S01` and `LCG05_P04-C05_S01` are registered.
- **Decision 1 (product motion):** SVG and GSAP, as recommended, **together with HyperFrames** for the animated feel. Each product animation is written once as a HyperFrames composition (HTML, SVG and a GSAP timeline, seekable and deterministic), kept in `P04-C02_Five_Product_Showcase/06_Animation/HyperFrames/`. The website runs the same SVG and timeline live; HyperFrames is used to preview the compositions and render the montage and review MP4s. Flow clips stay 360p motion references and never ship. HyperFrames rendering needs FFmpeg, which is not installed yet; preview works without it.
- **Decision 4 (branch):** LCG05 code goes on `phase00`.
- **References (decision 2 and the Nano Banana and Flow steps):** LCG05 uses **no Nano Banana stills and no Flow videos**, because outside generations break continuity. All artwork and motion are drawn in-house as SVG and GSAP, previewed with HyperFrames. The AN02 prompt records already written are withdrawn. The reference-generation steps in this guide (S04 "Reference workflow", the REF and FLOW filenames) no longer apply to LCG05.
- **Animation stories (owner brief, 2026-12-23): `LCG05_Product_Stories_2026-12-23.md`** in this folder, kept word for word, is the authority for AN01–AN05 and the transitions between them. It replaces the earlier directions (detailed real-world scenes, the studio stage and the per-product rooms). In short: premium enterprise 2D motion graphics on midnight navy with each product's accent light; generic conceptual objects only (no people, product screenshots, embedded text, narration or invented interfaces); 8 s per product, then ambient motion while the copy is read.

  | Product | Primary visual object | Dominant motion | Morph out (to the next product) |
  |---|---|---|---|
  | AN01 Partner Dashboard | operations console | coordination and balancing | task card → visitor invitation |
  | AN02 visitorPROS | smartphone and reception kiosk | registration and confirmation | QR scanning line → ECG waveform |
  | AN03 eHealthPROS | protected patient record | integration and protection | ECG waveform → trend line |
  | AN04 eDataPROS | data processing environment | collection and transformation | bar chart → progress report |
  | AN05 eSchoolPROS | academic information system | organization and communication | academic calendar → operational schedule |
- **Decision 6 (FFmpeg):** installed (FFmpeg 9.1, winget `Gyan.FFmpeg`) on the owner's instruction to install what is needed.

Decisions 3 and 5 below are still open.

1. **Shipped product motion.** *(Decided: see above.)* The project rule says Flow videos are motion references and never ship. Recommended: keep the rule. Flow at 360p shows the motion; the delivered animation is rebuilt as SVG and GSAP, which is sharper, reversible and seekable. The alternative is an LCG05-only exception allowing Flow masters (720p or 1080p, eight seconds each) to ship, which uses more Flow credits and needs FFmpeg. **Until the owner decides, the rule stands.**
2. **Whether Nano Banana stills may ship** as the artwork layer (contain-fitted on midnight blue), or are only references for redrawn SVG art. Recommended: references only, the same rule as decision 1.
3. **Product copy.** The copy below is owner-supplied and used word for word. It still needs owner approval before it appears to visitors (`Content.jsx` stays empty until then). The S03 line "Keep the original solution themes, but connect them to scoped delivery…" reads like an instruction and needs an editorial decision.
4. **Branch.** *(Decided: `phase00`.)*
5. **Request walkthrough destination.** No inquiry or contact flow exists yet; an integration hook is exposed and reported, and no submission is faked.
6. **Installing FFmpeg**, if the owner wants encoding and exact frame extraction locally.

## Claude Code execution brief

Read this entire file, then implement LCG05 in the existing MindPROS project **once the owner sets the phase that starts it**. Until then, prepare prompts, records and plans. The owner will generate reference images in Nano Banana and motion-reference clips in Google Flow using prompts you supply. You own the code, editing, integration and verification. Never claim the media exists until you inspect the returned files.

### First response and first working session

1. Read the session-start files in `CLAUDE.md` (project state, current task, phase, registries). Inspect git status, the component structure, the Phase 00 camera and the DSP-001 screen projection, the dev routes, LCG04 and LCG06 entry points (`TR_LCG04_to_LCG05`, `TR_LCG05_to_LCG06`), contact flow, asset conventions and installed tools (`production/tools/Check-Env.ps1`). Preserve unrelated changes. Work within the existing React application. Keep the Samsung Odyssey OLED G8 32-inch G80SD (DSP-001), its desk position and the adjacent Government monitor (DSP-002) intact. Never write the approved master.
2. Give the owner the visitorPROS AN02 prompt pack in chat immediately, in the project prompt-record format (Reference ID, filename, purpose, dimensions, view, prompt, destination). Print the complete start image, end image and Google Flow motion prompts in separate copyable blocks. Include which reference to attach, duration, 360p, cheapest or fastest model, one variation, and the return folder. Save each record in the component's Prompts folder. Never just point to this file. AN02 is the pilot because its invitation, pass and scan line test the hardest continuity requirements. The public montage still begins with AN01.
3. Once the phase allows it, build the shared stage and a working AN02 slice using editable SVG stand-ins while media is pending. Continue with the other scenes, hooks, tests (written, not run) and fallbacks. If the owner requests all prompts, print all five packs together. Otherwise deliver the next pack when its inputs are available. Keep every issued prompt and revision in the project.
4. Review each returned frame and clip for shape drift, palette, timing, unwanted text, crop and motion. Record observations and register the files in `02_Visual_References/07_Reference_Index/references.json`. Provide a specific corrected prompt for any failed shot. Reuse good frames. Report the exact missing file and affected scene if further work depends on it. Never spend generation credits automatically.
5. After the pilot, prioritize AN03 and TR02 to test the scan-to-ECG transformation. Then finish AN01, AN04, AN05 and remaining transitions. Show the owner an integrated preview as soon as possible. Track reference, draft, review-pending and approved media separately; only the owner approves.

## Build contract

Use the existing component-level layout (`React_Component_Architecture.md`). Print the actual resolved paths for the owner. Source references and Flow clips stay outside the shipped bundle.

- **React:** `app/src/experiences/LCG05-Products/`
  - `index.jsx`, `group.config.js`, `group.timeline.js`, `components/`, `transitions/`.
  - One 12-file folder per component: `components/P04-C01-ProductsIntroduction/`, `P04-C03-SolutionCategories/`, `P04-C02-FiveProductShowcase/`, `P04-C04-DetailedProductShowcase/`, `P04-C05-AIProductCapabilities/`.
  - The shared product stage, product records and SVG artwork live in the group folder and are imported by the components, never duplicated. Shared engines stay in `app/src/core/` (`SceneStage`, `TimelineManager`, `ScrollTriggerManager`, `LenisProvider`, `NavigationHistory`, `TransitionManager`).
  - `app/src/config/registry.generated.js` is generated; never edit it.
- **Production:** `07_LCG_Production/LCG05_Products/<component>/`
  - `02_References/Nano_Banana/{Prompts,Generated,Approved}` and `02_References/Google_Flow/{Prompts,Videos,Keyframes}`.
  - `01_Concept` for the product record and storyboard, `06_Animation` for timing records, `07_Blender/Scripts` for camera work, `08_Previews` for review sheets, `09_Checkpoints`, `11_Exports/Web/{desktop,mobile}` for web exports, `12_Logs`.
  - Group-wide material (montage timing, palette, morph anchors) goes in `LCG05_Products/_Group/`.
  - Transitions go in `08_Transitions/01_Sequential/LCG04_to_LCG05`, `…/LCG05_to_LCG06` and `08_Transitions/02_Interactive/P04-C05_to_P11`.
- **Delivery:** `app/public/cinematic/LCG05/<component ID>/` with `manifest.json`, `anchors.json` and `vNNN/` folders; transitions in `app/public/cinematic/transitions/<TR_…>/`. Publish only the changed component with `npm run cinematic:sync -- --scene <ID>`. Unfinished components stay `PENDING` and are never shown to visitors.
- Record source, block IDs, prompt version, filenames, dimensions, frame rate, duration, highlight, reading frame, focal point, palette, transition anchors, status and fallback for each asset in the component's manifest and `asset_references.json`. A new approved version should require a manifest update (`asset_version`) without editing component code.
- Maintain one canonical record per product with both original IDs, all copy, CTA target, theme, artwork and miniature. Keep all 18 original blocks addressable by their `P04-C0x-B0y` IDs.
- Check installed tools with `production/tools/Check-Env.ps1` before scripting. Use the repository's existing dependencies and lockfile (GSAP, ScrollTrigger and Lenis are already in the app). Document exact preview, build and publish commands. No additional 3D products or Sculta work is planned.

## Production workflow

| Stage | Responsibility |
|---|---|
| Nano Banana (owner-run) | Original 2D start and end artwork as references. Use the accepted AN02 art as a style reference across products. |
| Google Flow (owner-run) | 360p motion references between the supplied frames. Never shipped. |
| SVG and GSAP | Rebuild each product animation from the accepted references as deterministic, seekable timelines; ambient reading motion; the six morphs; SOL01–03 and AI01–05. |
| HyperFrames | Author and preview each product animation as a composition; render the montage and review MP4s once FFmpeg is installed. |
| React and Tailwind | Readable live copy, controls, expanded content, focus and navigation state. |
| Blender (bpy, headless or Blender MCP) | Camera entry, exit and DGX travel from separate transition scenes that link the approved master; monitor corner tracking exported as `anchors.json`. |
| FFmpeg | Not installed. Only if the owner agrees to install it. |

### Media specifications

- Target 16:9 at 1920 × 1080 and 30 fps for the stage. SVG artwork scales to any size, so no upscaling is needed. Check results at full viewport size when the owner asks for browser checks.
- **Flow references:** 360p (or the lowest Flow offers), the cheapest or fastest model, one variation, and the shortest duration that shows the whole motion (up to eight seconds). Silent, text-free. No product screenshots, fabricated UI, real data, logos, legible QR codes, claims of specific integrations or photorealistic scenes.
- For each product animation, plan 0–1 s entrance, 1–5 s concept, 5–6 s settle and 6–8 s quiet hold. Select a clean representative five-second highlight for the desk montage. In P04-C02 play the concept once, then stay on the settled composition indefinitely with soft SVG motion. Never loop the arrival, scan, heartbeat introduction or entire ad while someone reads.
- Keep background edges a uniform midnight blue (#071329). Each illustration is centered and self-contained. Fit it into the right stage with contain sizing and feathered edges over a matching gradient. Compose copy separately in React. Use the same artwork, movement and crop rules in the montage and carousel.
- Each animation accepts a shared timing record. Make effects seekable and deterministic, seed particles, and avoid wall-clock randomness. Keep animated text in the live application.
- Use one playback clock per mode. During the Phase 00 approach keep the same running montage and live label layer. Do not advance the montage with camera scroll. In P04-C02 separate scroll-driven morph progress from the once-only animation and idle motion.

## S00 · Phase 00 desk, DSP-001 opening montage

The workstation shows the actual opening composition from the first visible frame. Only the product name and tagline appear over the art. High contrast, large clean type, no browser chrome, header or desktop icons. Reserve bottom space for controls after entry.

| Seconds | Source | Product | Tagline |
|---|---|---|---|
| 00–05 | AN01 | Partner Dashboard | Shared operations, visible |
| 05–10 | AN02 | visitorPROS | A better arrival experience |
| 10–15 | AN03 | eHealthPROS | Healthcare workflows connected |
| 15–20 | AN04 | eDataPROS | Operational data made useful |
| 20–25 | AN05 | eSchoolPROS | One operating layer for education |

Fit transitions inside the five-second slots. At 30 fps the full loop is 750 frames. TR06 connects AN05 to AN01. Verify two full loops. Keep active index and labels synchronized across wraparound. The montage is the live SVG and GSAP layer on the DSP-001 screen surface, with a still poster as the reduced-motion and loading fallback. Pause background work when hidden. The desk render itself stays the approved one; only the screen layer changes.

## S01 · TR_LCG04_to_LCG05 — Camera entry

Enter by clicking the main monitor in Phase 00 (the existing desk click-to-zoom) or scrolling from LCG04 (P11-C03). Resume saved context on return (`NavigationHistory`). CAM01 approaches the screen, aligns face-on, removes reflections and lets the bezels leave the frame. Suggested duration 2.6 seconds, adjustable to the existing camera.

Render the camera plate from the transition scene in `08_Transitions/01_Sequential/LCG04_to_LCG05`, which links the approved master and never writes it. Export the four visible panel corners per camera frame in consistent screen coordinates (`anchors.json`), plus occlusion and reflection layers where needed. Project the same React montage surface onto that quadrilateral with the existing screen projection (`screenGeometry.js`, CSS matrix3d). Adjust coordinates for object-fit and viewport crop. Fade reflections as the projection approaches the full viewport. Reuse the same DOM layer and clock through takeover. Do not bake an independently timed copy into the desk render. If a tracked plate is missing, implement a labeled development fallback and list the missing camera output.

Before removing the projection, reconcile the monitor aspect ratio with the browser using a matched frame and gradual responsive reflow. Preserve product, time, scale, label position and background. Entry halfway through each product and across a product boundary is checked when the owner asks for browser checks. Show Back to workstation, previous/next, five named indicators, pause/resume and Scroll to explore after takeover. Arrows preview slots. Selecting an indicator opens that product in P04-C02. Scrolling begins P04-C01.

## S02 · P04-C01 — Products introduction (`LCG05_P04-C01_S01`)

Shrink the active artwork into its matching miniature. Introduce the remaining four around the outer edges, leaving a calm center. Return to midnight blue. Fade in the eyebrow with slight tracking, raise the first line, reveal the second in a blue gradient, then show supporting copy and CTA. Keep movement gentle during reading.

> MINDPROS PRODUCTS & ACCELERATORS
>
> Configurable starting points.
>
> Built for your workflow.
>
> MindPROS presents these offerings as configurable accelerators, not one-size-fits-all software. Modules, integrations, security controls, deployment, and implementation scope are validated during discovery.
>
> Explore the accelerators ↓

The CTA goes directly to P04-C02. Normal scrolling reveals P04-C03.

## S03 · P04-C03 — Solution categories (`LCG05_P04-C03_S01`)

> HOW WE SHAPE SOLUTIONS
>
> More than a product screen.
>
> Keep the original solution themes, but connect them to scoped delivery rather than assuming every capability is available out of the box.

Preserve the supplied line above in the content source. Flag it for editorial review because it reads like an instruction (Owner decision 3). Display three horizontal illustrations, stacked on small screens. Reveal progressively. Hover and keyboard focus activate subtle motion. Click or tap expands each category with its supplied description. Merge the illustrations into the carousel entrance as scrolling continues.

### P04-C03-B01 · SOL01 — AI-enabled workflows

Animate a document separating into connected nodes, a workflow forming and a human approval symbol completing it.

> Assistants, document workflows, and automation can be evaluated for a specific use case, source set, and human review model.

### P04-C03-B02 · SOL02 — Government digital services

Draw blueprint lines into a civic building, connecting departments, reporting and controls.

> Plan appropriate integrations, controls, reporting, and delivery processes for public-sector requirements.

### P04-C03-B03 · SOL03 — Enterprise applications

Connect independent modules through operational paths, permission symbols and communication signals.

> Connect operational processes, permissions, dashboards, and support into a defined implementation scope.

## S04 · P04-C02 + P04-C04 — Transforming carousel (`LCG05_P04-C02_S01`, `LCG05_P04-C04_S01`)

P04-C02 owns the carousel (summary state). P04-C04 owns the Explore details state. Both are separate registered components that share one pinned stage and the same product records, so each can be changed and checkpointed on its own.

> FIVE CONFIGURABLE STARTING POINTS
>
> Products shaped around real operations.
>
> Choose a starting point, then validate fit, integration, and delivery scope with the MindPROS team.

Pin one shared stage on desktop. Back to workstation sits top left, 01 / 05 top right, live text left 40%, moving artwork right 60%, five labeled miniature controls bottom center. Change palette and transform a shared object across products. Avoid a row of sliding rectangular cards. Use the following copy exactly. The first paragraph is the summary. Place Explore details → and Request walkthrough → after it. Show the remaining paragraphs and About this accelerator heading only in expanded mode.

### S04-A · P04-C02-B01 + P04-C04-B01 · AN01

**OPS / 01 · Partner Dashboard**

Shared operations, visible

A centralized workspace for service queues, schedules, workloads, and operational decisions across partner teams.

Centralize partner-facing operational context, coordinate service queues and workloads, and make routine decisions easier to track.

**About this accelerator**

Partner Dashboard is a centralized platform designed to help organizations monitor operations, manage resources, and streamline internal workflows. It provides a unified interface for collecting and analyzing information that supports better operational decisions.

The platform enables teams to track schedules, manage service queues, and coordinate tasks efficiently. By providing real-time visibility into activities and workloads, Partner Dashboard helps organizations optimize productivity and improve operational transparency.

### S04-B · P04-C02-B02 + P04-C04-B02 · AN02

**FAC / 02 · visitorPROS**

A better arrival experience

Visitor registration, secure check-in, host notifications, and facility oversight across desktop and mobile environments.

Support guest registration, arrival workflows, host notification, and facility visibility, with the specific access model defined during discovery.

**About this accelerator**

VisitorPROS is a modern visitor management solution developed by MindPROS to streamline employee and guest check-in processes across organizations. Designed for both desktop and mobile environments, the system provides automated visitor registration, secure access control, and real-time notifications.

The platform enhances the visitor experience while improving workplace security and operational efficiency. Employees receive instant alerts when visitors arrive, enabling faster response times and more organized front-desk management.

### S04-C · P04-C02-B03 + P04-C04-B03 · AN03

**HLT / 03 · eHealthPROS**

Healthcare workflows connected

A foundation for patient information, clinical workflows, reporting, and secure access to operational data.

Bring relevant patient and operational information into a defined workflow, with integration, privacy, and regulatory controls scoped to the environment.

**About this accelerator**

eHealthPROS is an advanced healthcare technology platform designed to support digital transformation within healthcare organizations. The system provides tools for managing patient records, streamlining clinical workflows, and improving the accessibility of medical data.

With a focus on security, compliance, and usability, eHealthPROS helps healthcare providers improve patient care while maintaining strict regulatory standards. The platform integrates modern analytics and reporting capabilities to assist medical teams in making informed decisions.

### S04-D · P04-C02-B04 + P04-C04-B04 · AN04

**DAT / 04 · eDataPROS**

Operational data made useful

Bring information from multiple systems into dashboards, reports, and decision-ready views.

Connect appropriate data sources, define reliable metrics, and present information in reports and dashboards tailored to the users and decisions.

**About this accelerator**

eDataPROS is an enterprise data management and analytics platform designed to transform operational data into actionable insights. It allows organizations to collect, organize, and analyze large volumes of information across multiple systems.

The platform delivers interactive dashboards, reporting tools, and data visualization capabilities that support better decision making. By enabling organizations to leverage data effectively, eDataPROS helps improve operational efficiency and strategic planning.

### S04-E · P04-C02-B05 + P04-C04-B05 · AN05

**EDU / 05 · eSchoolPROS**

One operating layer for education

Support student information, academic processes, administrative workflows, and school communication.

Connect student, academic, administrative, and communication workflows around the institution’s priorities and existing systems.

**About this accelerator**

eSchoolPROS is a comprehensive digital platform developed to support modern educational institutions. It provides tools for managing student information, academic processes, administrative workflows, and communication between educators and students.

The platform simplifies academic management while improving transparency and collaboration within educational environments. By integrating digital tools into everyday operations, eSchoolPROS helps institutions deliver more efficient and effective learning experiences.

## Interaction contract

- Use ScrollTrigger for position and reversible edge timelines. Store group, scene, active product, local progress, playback time, pause state, details state, return origin and focus target. Keep scroll position synchronized with direct selections. Stop obsolete tweens and ignore late media events when users change direction rapidly.
- Scroll forward or back through adjacent transformations. A settled product plays once then idles. Never auto-advance the carousel. If scrolling interrupts playback, transition from the visible composition using a short matching overlay. Nonadjacent clicks use a shared light sweep and crossfade directly to the target. Avoid displaying intermediate products.
- Explore details freezes carousel navigation, shrinks and shifts the art right, and expands the live text. Allow internal reading scroll. Escape or Close restores prior layout, focus and scroll position. Ambient motion continues unless paused. Use an accessible dialog or disclosure with correct focus behavior.
- Request walkthrough opens the existing inquiry experience with the selected product ID and name. Preserve a return target. No inquiry experience exists yet, so expose an integration hook and report it (Owner decision 5). Never invent a successful form submission.
- Provide keyboard arrows, focus-visible controls, horizontal swipes without hijacking vertical touch scroll, and labeled buttons. On short or narrow screens stack art and text and release pinning if content would clip. Respect reduced motion with stills, direct navigation, no forced camera travel and readable content even without video.

## S05 · P04-C05 — AI product capabilities (`LCG05_P04-C05_S01`)

TR05 closes the book and brings all five miniatures around AI05, a central illustrated intelligence network. Change gold back to MindPROS blue. Send small pulses inward, then reveal four labeled illustrations. Keep labels stable and readable.

> AI AS A PRODUCT CAPABILITY
>
> Build the assistant around the work.
>
> Offer AI bots as focused, governed products: grounded on approved information, connected to defined workflows, measured against a business outcome, and designed with human escalation.
>
> Explore an AI use case →

| ID | Live label | SVG action |
|---|---|---|
| P04-C05-B01 · AI01 | Approved information | Documents enter a validated collection. |
| P04-C05-B02 · AI02 | Defined workflows | Decision pathways assemble. |
| P04-C05-B03 · AI03 | Measurable outcomes | Indicators resolve into a compact chart. |
| P04-C05-B04 · AI04 | Human oversight | A person reviews and approves the workflow. |

## S06 · P04-C05-I01 — Optional branch to P11 AI Services (`TR_P04-C05_to_P11`)

On Explore an AI use case, save the P04-C05 state, intensify the network and place the current frame back onto the monitor. CAM02 pulls back and follows an illuminated signal to the NVIDIA DGX Spark (DEV-002). Enter the existing LCG04 P11-C01 experience; P11 is never duplicated. On return (registered return path to P04-C05, source context retained) restore P04-C05, scroll, composition, focus, ambient progress and pause state. Avoid a navigation loop. Ordinary forward scroll skips this branch. The camera move is rendered from `08_Transitions/02_Interactive/P04-C05_to_P11`, linking the master.

## S07 · TR_LCG05_to_LCG06 — Exit

Hold the current composition on the display as the bezel and reflections return. Reverse CAM01 where geometry permits. Resume the montage only once the camera has pulled away. Continue toward the LCG06 Keychron Q6 Max keyboard (PER-001, P06-C01) on normal forward travel. Explicit Back to workstation from any scene returns to the Phase 00 overview. Preserve the Government monitor and other device states. P04-C05's `exit_state.json` is the transition's entry state.

## Owner prompt packs

### Instructions for Claude

For each AN asset issue three complete copyable prompts as project prompt records (`Reference_Generation.md`). Concatenate the common art direction with each specific image prompt and the common motion direction with each specific motion prompt. Use concrete filenames in the instructions to the owner. Never ask the owner to assemble fragments. Adapt prompts to the actual accepted art if it changes. Provide the exact attachment order, expected files, acceptance criteria and requested next upload. Save each record before giving it to the owner.

All product references belong to P04-C02: `07_LCG_Production/LCG05_Products/P04-C02_Five_Product_Showcase/02_References/`.

1. **Nano Banana start frame** → `Nano_Banana/Generated/REF-P04-C02-<NN>_<AN>_start.png`. For starts after the pilot, attach the accepted AN02 start as a style reference only.
2. **Nano Banana end frame** → `Nano_Banana/Generated/REF-P04-C02-<NN>_<AN>_end.png`. Attach the corresponding start frame as the composition and style reference.
3. **Google Flow** → select a mode supporting both frames, attach start first, end last. If unavailable, guide from the start image. Ask for 360p (or the lowest offered), the cheapest or fastest model, one variation and the shortest duration that shows the whole motion. Return `Google_Flow/Videos/FLOW-P04-C02-<NN>_<AN>.mp4` (use the actual downloaded extension). No higher-resolution take is requested; Flow clips never ship (Owner decision 1).
4. For each returned clip check a frame sheet at start, 1 s, 3 s, 5 s, 6 s and last frame, saved to `Google_Flow/Keyframes/`. Show the owner the selected highlight and reading pose. If a shot fails, describe the observed problem and give an updated paste-ready prompt preserving accepted elements. Accepted images move from `Generated/` to `Approved/` only after owner approval.

| AN | Product | Start image | End image | Flow reference |
|---|---|---|---|---|
| AN01 | Partner Dashboard | `REF-P04-C02-01_AN01_start.png` | `REF-P04-C02-02_AN01_end.png` | `FLOW-P04-C02-01_AN01.mp4` |
| AN02 (pilot) | visitorPROS | `REF-P04-C02-03_AN02_start.png` | `REF-P04-C02-04_AN02_end.png` | `FLOW-P04-C02-02_AN02.mp4` |
| AN03 | eHealthPROS | `REF-P04-C02-05_AN03_start.png` | `REF-P04-C02-06_AN03_end.png` | `FLOW-P04-C02-03_AN03.mp4` |
| AN04 | eDataPROS | `REF-P04-C02-07_AN04_start.png` | `REF-P04-C02-08_AN04_end.png` | `FLOW-P04-C02-04_AN04.mp4` |
| AN05 | eSchoolPROS | `REF-P04-C02-09_AN05_start.png` | `REF-P04-C02-10_AN05_end.png` | `FLOW-P04-C02-05_AN05.mp4` |

Images are 1920 × 1080 (16:9), head-on view. Prompt records go in `Nano_Banana/Prompts/` and `Google_Flow/Prompts/` with the same names ending `_prompt.md`.

### Common image direction

Create one 16:9 landscape keyframe for a premium illustrated enterprise commercial. Use polished flat 2D vector shapes, consistent rounded edges, fine linework, restrained gradient fills and soft luminous accents. Deep midnight #071329 at every edge. A single strong focal object and a few subordinate symbols form a clear silhouette at monitor size. Keep all essential shapes in the central 70 percent with breathing space around them. Head-on composition, no perspective camera, 3D render, realism, text, letters, numbers, logos, watermark, screens, browser frames, invented software UI or photographic people.

### Common Google Flow direction

Animate the attached frames as one continuous silent 16:9 two-dimensional motion-design shot. Low resolution (360p or the lowest available), fastest or cheapest model, one variation. Target eight seconds, or the shortest duration offered that shows the whole motion. Follow the reference silhouettes, line weights, palette, spacing and final pose. Keep the camera locked. Use smooth acceleration, overlapping motion and a clean settle. Finish the main action by five seconds, settle by six and hold through eight with only subtle light movement. No cuts, invented objects, text, numerals, logos, interfaces, camera shake, photorealism, narration or repeated main action. Preserve the dark outer field.

### AN02 · visitorPROS · Violet #A879FF · Pilot

**Start image.** A violet folded invitation with a small circular seal floats between two slim parallel doorway pillars. Place the invitation just left of the doorway center. Use a pale lavender rim and one fine horizontal line of light. Keep the doorway closed and the invitation immediately recognizable.

**End image.** Keep the same composition and violet folds. Unfold the invitation into a rounded visitor pass with a small abstract, non-scannable mosaic and a confirmation tick. Open the doorway to a soft pool of lavender light. Add one tiny host notification dot beyond the entrance. Retain the thin horizontal light line for the next scene.

**Google Flow video.** The seal lifts, the paper unfolds into a single pass and abstract tiles align. One violet scan line travels down the pass. As the line reaches its lower edge the doorway opens smoothly and one light pulse reaches the host dot. Rest with pass and doorway both visible. Do not repeat the scan or generate a functional QR code.

**Reading pose — Float the pass a few pixels with one gentle rim glow. Leave the entrance open.**

### AN03 · eHealthPROS · Mint #54E2B2

**Start image.** A single thin mint waveform spans the middle of the field. One soft peak hints at a heart shape. Two quiet blank record sheets sit at opposite sides of the composition. Use the same curved corners and gentle glow as the violet reference.

**End image.** Turn the waveform into a clean stylized heart outline at center, still crossing the scene. Arrange the sheets and two simple person symbols around it with curved mint paths and a small shield. Keep the heart dominant and the sheets blank.

**Google Flow video.** A mint light travels along the line, drawing a heart in one stroke. Blank records gently fan out. Two people and a small shield resolve from simple shapes. One soft signal connects the records to the heart. End with a steady readable silhouette. Avoid clinical measurements and alarms.

**Reading pose — Gentle heart pulse, very faint moving line highlight.**

### AN01 · Partner Dashboard · Electric blue #429BFF

**Start image.** Arrange a few disconnected blank task slips, an abstract calendar grid without numbers and three rounded team symbols around an empty center. Establish a confident electric-blue circular rhythm with restrained pale-blue edges.

**End image.** Keep the same symbols and count. Align the calendar and task slips into one organized central cluster. Three curved paths lead evenly to the team symbols. Keep one rounded task card clearly visible for the next invitation transition.

**Google Flow video.** Let scattered requests follow clean curved paths into a shared calendar. Align slips into orderly time slots and distribute three small task markers toward the team symbols. Settle into a balanced connected arrangement. Preserve one visible task card. No dashboard screenshot.

**Reading pose — Faint traveling signals and subtle calendar edge light.**

### AN04 · eDataPROS · Orange #FF914D

**Start image.** Three small clusters of orange dots and line fragments approach a central horizontal signal from separate directions. Keep a thin line matching the outgoing mint waveform. Arrange the particles as deliberate groups with crisp edges.

**End image.** Resolve the particles into five rounded vertical bars and one smooth rising line, with a few evenly spaced points. Keep the bars isolated from any software frame. Give each a thin pale edge so it can become a book spine.

**Google Flow video.** Guide the three clusters along curved channels. Sort dots into neat columns, merge them into five bars and draw a single elegant trend line. Let the chart settle as a simple symbol of usable information. Preserve bar count and avoid axes, labels and financial figures.

**Reading pose — Slow drifting sparks and a soft highlight along the line. Keep values visually stable.**

### AN05 · eSchoolPROS · Gold #FFD05B

**Start image.** A small stack of golden books with rounded spines sits in the center. The top cover lifts slightly. Use a delicate pale page edge and a quiet halo behind the books. Match the proportions of the orange bar shapes.

**End image.** The upper book lies open. A simple graduation cap floats above its fold. Surround it with two person symbols, a tiny blank calendar and a speech bubble connected by gold arcs. Keep the cover, spine and page edges identifiable.

**Google Flow video.** Open the cover and let pages fan once. Academic symbols rise naturally from the center crease. Connect the educator, student, calendar and speech bubble with a fine ribbon of light. The cap settles above them. Finish with the book open. Keep pages free of writing.

**Reading pose — Gentle page-edge illumination and slight tassel movement.**

## Transition production and prompts

Use the same six morphs across the specified modes. These are internal to P04-C02 (TR05 to P04-C05), not registry transitions. Build them as SVG paths and GSAP timelines, which are reversible and frame-accurate when scrubbed. Take both anchors from the accepted references or the actual rendered AI composition. Where a motion reference would help, give the owner a complete Google Flow prompt using the template and the specific row below, with the same 360p and credit rules; save it as `FLOW-P04-C02-<NN>_<TR>.mp4` (numbers 06 onward; TR05 under P04-C05). Supply actual start and end PNG files and exact names. Do not generate a second independent style. Review generated bridges for shape drift.

### Prompt template

Use the two attached frames as the exact opening and closing compositions of a single smooth 2D match transition. [Insert the row's transformation in full.] Keep a single identifiable shape continuous throughout. Lock the camera and preserve the midnight outer field. Ease into the destination palette and land on the supplied final silhouette. No cuts, flashes, camera moves, text, logos or extra symbols. Keep the transformation centered in time with short holds on both ends for editing.

| ID | Route | Transformation |
|---|---|---|
| TR01 | AN01 → AN02 | Stack the blue task slips and fold the leading one into a violet invitation as team paths become doorway pillars. |
| TR02 | AN02 → AN03 | Extend the violet scan line, dissolve the pass behind it and bend the line into a mint ECG peak. |
| TR03 | AN03 → AN04 | Straighten the mint heartbeat into an orange trend line as the records separate into organized dots. |
| TR04 | AN04 → AN05 | Rotate the orange bars into golden book spines as the trend line becomes a page edge. |
| TR05 | AN05 → AI05 | Close and shrink the gold book, restore all five miniature symbols and connect them to a blue network. Use only on the AI route. |
| TR06 | AN05 → AN01 | Turn gold pages into blue task slips and the academic symbols into a calendar and team. Match the opening frame of the montage. |

For a missing still anchor, first supply a Nano Banana prompt describing the exact adjacent composition, shared object, line position and palette. For SOL01–03 and AI01–05 construct the simple motion directly in SVG. If additional generated art is needed, supply the same three-part owner pack before depending on it.

## Verification and delivery

- Inspect each returned Flow clip (duration, frame rate, resolution) and keep the original. Flow clips stay in `02_References` and never ship. Shipped camera footage comes from Blender (frames or video through the existing `CinematicRenderer`); posters come from settled SVG or Blender stills. Preload the next likely component and avoid decoding everything at once.
- Checklist for when the owner asks for browser checks: all 25 montage seconds, loop seam, label changes, paused entry, camera reversal, direct selection, rapid scrolling, reading for 60 seconds, Escape, full copy at increased font size, mobile swipe, reduced motion and slow or unavailable media; no duplicate audio, active timers or ScrollTriggers after unmount.
- Also on request: P04-C01 shortcut, all three category expansions, five walkthrough targets, all five detail views, the P11 round trip and the LCG06 exit. Viewports 1920×1080, 1366×768 and a portrait mobile viewport. Compare screenshots immediately before and after takeover for jumps. Each component can be checked on its own at `/dev/lcg/05/<ID>`.
- Confirm inventory of five product animations, six morphs, three solution illustrations, four AI capabilities, one central network and the camera paths of the three registered transitions. Derive miniature icons, previews and idle poses from the same artwork.
- Run lint and the production build. Write tests but run them only through `pros-test-web` or `pros-test-components`, or when the owner asks; report them as "not run" otherwise. Report actual results, files changed, preview command, pending media and integration gaps in the standard report. Save a CP01–CP08 checkpoint per component. Never mark draft references, placeholders or unchecked camera paths approved; only the owner approves.

## Technical references

- Google Flow generation and frame controls
- Flow model features
- HyperFrames compositions (not installed; not used in this project)
