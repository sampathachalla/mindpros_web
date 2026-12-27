# MindPROS-3D: Claude Code project instructions

> **Branch note (`phase00`):** this branch holds the Phase 00 desk (master workstation) only, not the LCG01 motherboard section. This file is a copy of `F:\mindpros\CLAUDE.md`. Folders it names that are not in this repository (project state, registries, automation, visual references) exist only in `F:\mindpros` on the owner's PC.

Cinematic 3D website, pre-rendered in Blender and played back on scroll in the existing React + GSAP site (web build rules: `AGENTS.md` on the `main` branch). The project has **one** authoritative master workstation, **one** shared asset library and **one** shared material library, **9 LCGs**, **42** independently editable components with multiple scenes each, sequential and interactive transitions, and independent checkpoints. Work proceeds **asset by asset, component by component, scene by scene, checkpoint by checkpoint**, keeping continuity throughout. The permanent owner instructions (verbatim) are in `00_Project_Management/01_Documentation/Source_Documents/Permanent_Cinematic_Production_Instructions_2026-12-22.md`.

## Session start (in order, minimal reading)
1. This file. 2. `00_Project_Management/04_Project_State/project_state.json`. 3. `current_task.json` (same folder).
4. Production phase: read `phase`. **If it is null, report "not set" and do not infer or set it.** 5. Active LCG, component and scene (`current_task.json`, `project_state.json`).
6. The latest relevant checkpoint: `state.json` → `current_checkpoint` of the active item, then its `checkpoint.json`. 7. Only the asset manifests (`asset.json`) that the task references. 8. Only those items' `dependencies.json`.
9. Tools: `powershell -File production/tools/Check-Env.ps1` (and `claude mcp list` for the MCP state) when engines or Blender are needed. 10. Continue from the last valid state.
Never read all 9 LCGs or all 42 component folders (use the registries in `00_Project_Management/02_Registries/`). Never restart approved work. For a new scene prompt, first identify its exact LCG, component and scene (`LCG03_P03-C02_S01`).

## Supporting documents: read them at these moments (all in `00_Project_Management/01_Documentation/`)
| Document | Read when |
|---|---|
| `Scene_Execution_Workflow.md` | a scene construction prompt arrives, or you resume a scene (Steps 01–10, standard report) |
| `Tool_Selection.md` | before running any engine or tool (workflow Step 03) |
| `Reference_Generation.md` | references are missing (Step 04): Nano Banana and Flow prompt format and folders |
| `Rendering_Strategy.md` | before any preview or render (Steps 06 and 09, LCG, project or final renders) |
| `final_scene_checklist.md` | refining, checking or improving the look, camera or movement of any scene (the method, and the rules for several chats) |
| `Checkpoint_Policy.md` | saving a checkpoint (Step 10), modification requests, restores |
| `Scene_Continuity.md` | starting a scene (predecessor exit state), finishing a scene, any transition |
| `Performance_Optimization.md` | heavy work (assembly, renders, simulations) and low memory or disk |
| `Production_Workflow.md`, `Naming_Conventions.md`, `Asset_Standards.md`, `Coordinate_System.md`, `Quality_Standards.md` | creating or changing assets, files or names |
| `Tool_Responsibilities.md` and `docs/pipeline/setup-report.md` | checking what is installed or verified, or engine limitations |
| `React_Component_Architecture.md` | any React, web export, sync or website task |
| `text_style.md` | changing the style, size, colour or animation of any website text |
| `Source_Documents/LCG0102.md` | scenes 00–13 (Phase 00 → PC → LCG01 and LCG02 components → Codex Micro): shot timing, public copy, navigation |
| `Source_Documents/LCG06.md` | any LCG06 Clients task (desk router, statistics, sectors, client logos): scenes, tools, copy, logo rules, open owner decisions |

## Phase and approvals (owner only)
- **The owner sets the phase.** Change it only with `update_registry.py phase <PHASE> --owner-instructed` after an explicit instruction.
- **Only the owner approves.** Never mark anything approved automatically. Use `update_registry.py status <ID> APPROVED --user-approved` and `create_checkpoint.py … --approved --approved-by <owner>` only after explicit approval.
- LCG animation requires the master workstation at **MW10_Final_Approval**. The master never depends on component files.

## Tool selection (summary; details in `Tool_Selection.md`)
Use the minimum toolset the scene needs, and never run every engine automatically.
- **Goal Planner MCP** (`achieve`): coordinates Rust operations and incremental rebuilds (`plan_only` for complex plans, `receipt:"changed"`). Its cache and revisions are lost on reconnect, so persist manifests in `09_Automation/02_Goal_Planner/Manifests`. It does not control Blender.
- **Sculta**: only for new or modified hard-surface geometry or blockouts. **Hullyeah**: only for mesh work (keep the source and validate before replacing). **BoneDry**: only for real rigs or mechanisms, with simple moves as Blender keyframes and its GLB used for motion only.
- **Jolteon**: preferred first preview for GLB-level content, but **CPU only** (Vulkan broken on this GPU). It is not for material approval, and Blender scenes are never rebuilt for it. Fallback: Workbench, or EEVEE selected frames.
- **Blender MCP** (blenderwright 3.1.1, **port 9877** (Blender Lab MCP auto-starts on 9876); client set via `BLENDERWRIGHT_PORT` in `.mcp.json`; Blender must be open with Start Server pressed; raw Python only if "Allow raw Python" is ticked) for live inspection, edits, previews and checkpoints. **bpy is authoritative** for scenes: assembly, linking, cameras, animation, lights, shaders, Geometry Nodes (`05_Blender/06_Geometry_Nodes`), the compositor (subtle, physically motivated), depth of field, motion blur and render configuration. Set 30 fps **before** importing animated glTF.
- Script homes: global `05_Blender/02_Scripts/<Area>/` (check `script_registry.json` first), asset `…/04_Blender/Scripts`, component `…/07_Blender/Scripts`, scene `…/03_Blender/Scripts`, and orchestration in `09_Automation/`. Write reusable modules, not giant one-off blocks.
- **FFmpeg** is for encoding and frame extraction, but it is **not installed**. Never re-encode unchanged approved output.

## References: Nano Banana and Google Flow (owner-run, manual; details in `Reference_Generation.md`)
- Claude has **no connection** to Gemini Nano Banana or Google Flow: no API, no browser control. Never configure paid Gemini or Veo APIs.
- Whenever an image (Nano Banana) or video (Flow) reference is needed: save the prompt record to its Prompts folder **and give the owner the full, detailed, copy-ready prompt in the reply**. Include the reference ID, filename, purpose, size or aspect, view, lens, lighting, materials and background. Flow prompts also need duration, 30 fps, camera move, speed curve, and start and end framing. Tell the owner exactly which folder to save the result in.
- **Save Flow credits:** videos are only motion references, so ask for **low resolution (target 360p)**, or the lowest Flow offers, plus the cheapest or fastest model and the shortest duration that shows the motion (a few seconds). Ask for one variation at a time, and only when the motion really can't be described any other way. Never ask for high-quality or upscaled video.
- The owner pastes the prompt, generates the result and returns it. Claude then inspects it, records what it shows and registers it, and keeps doing independent work while waiting.

## Staged rendering (details in `Rendering_Strategy.md`)
- **L01** asset construction (Sculta, Hullyeah).
- **L02** first scene preview: Jolteon CPU at 960×540, or 1280×720 enhanced (fallback: Workbench or EEVEE frames).
- **L03** component development: viewport playblasts, selected frames, camera paths and low-res motion only, with no full EEVEE renders.
- **L04** completed LCG: EEVEE at 1280×720, 30 fps.
- **L05** whole project: EEVEE at 1920×1080 where possible.
- **L06** final: Cycles OptiX at 1080p30, 64–128 spp, resumable sequences in batches, encoded with FFmpeg, **only after owner approval of the complete project**.

Exception: low-sample Cycles **keyframes** may be used in development for critical materials, glass, reflections or light.

## Checkpoints and continuity (details in `Checkpoint_Policy.md`, `Scene_Continuity.md`)
- Component and scene checkpoints:

  | ID | Covers |
  |---|---|
  | CP01 | concept and references |
  | CP02 | geometry and composition |
  | CP03 | materials |
  | CP04 | lighting |
  | CP05 | camera |
  | CP06 | object animation |
  | CP07 | effects and compositing |
  | CP08 | final validation |

  The registered IDs are `CP0x_<Name>_Approved`; the suffix does **not** mean approved. Assets use A01–A08 and the master workstation uses MW01–MW10. Checkpoints are versioned and never overwritten.
- Modification: find the **earliest affected checkpoint**, keep unaffected ones, rebuild only the affected operations and dependants, and regenerate only the affected previews. Never restart a whole component.
- A scene's `exit_state.json` is its successor's `entry_state.json`, covering camera, lens, aperture, transforms, device illumination, materials, lights, signals, simulation, environment version and asset versions. Each detail link has its own transition, reuses the single destination component (P10 and P11 are never duplicated) and keeps the return context.

## Component-level React development (permanent; details in `React_Component_Architecture.md`)
- The development unit is **one complete content component, from 3D construction to React presentation**. Each of the 42 components has three locations with the same LCG and component IDs:
  1. production source in `07_LCG_Production/<LCG>/<ID_Name>/`, with web exports in its `11_Exports/Web`;
  2. React code in `app/src/experiences/<LCGxx-Name>/components/<ID-Name>/`, which holds 12 files;
  3. delivery assets in `app/public/cinematic/<LCGxx>/<ID>/`.
- The React app is `app/` (Vite, React, Tailwind, GSAP, Lenis). The shared engines live in `app/src/core/` and are never duplicated inside a component. `app/src/config/registry.generated.js` is generated; never edit it by hand.
- Every component task covers these steps in order:
  1. Rust construction where it applies;
  2. a lightweight preview;
  3. Blender assembly and animation;
  4. browser asset export, then `npm run cinematic:sync -- --scene <ID>`;
  5. the React component;
  6. GSAP and ScrollTrigger configuration;
  7. independent browser validation at `/dev/lcg/<nn>/<ID>`, only when the owner asks for browser checks;
  8. a checkpoint.
- When an LCG is complete, run an integrated EEVEE validation. Final Cycles renders come only after the owner approves the full website animation. They replace the preview assets through `asset_version` with no change to the React architecture.
- Republish only the changed scene with `cinematic:sync --scene <ID>`; never rebuild other components. Unfinished scenes stay `PENDING` and are never shown to visitors.

## Decisions
Decide on your own: scripting, geometry, material implementation, routine fixes, dependencies, tool choice, render configuration, validation and checkpoints. Ask the owner only about: missing creative references, significant design changes, conflicting visual requirements, major deviations from approved assets, creative checkpoint approval, paid services, and the phase. Never fabricate dimensions, approvals, benchmarks or paths. Unconfirmed devices (LCG08, LCG09) stay TBD.

## After each scene or checkpoint: standard report
Report: LCG, component, scene, current checkpoint and status; tools actually executed; assets reused and assets generated or modified; file paths; preview paths; validation (geometry, materials, lighting, camera, animation, continuity); pending owner decisions only; the next recommended checkpoint. Never claim success without verification, or visual inspection of an image you didn't look at.

## Hardware and tokens (details in `Performance_Optimization.md`)
- Hardware: RTX 4050 with 6 GB VRAM and about 3 GB free RAM, with project data on F:. Run one heavy GPU job at a time; use linked assets, instances, proxies, 1K development textures and selective subdivision.
- Tokens: load only the relevant context, manifests before large files, existing modules, incremental edits, contact sheets and representative frames. No raw geometry or base64 images. Keep logs on disk and summaries short, and batch operations.

## Directories and commands
- `00` management, `01` tools and configuration, `02` references, `03` assets, `04` materials, `05` Blender, `06` master workstation, `07` LCGs, components and scenes, `08` transitions, `09` automation, `10` cache, `11` renders, `12` website, `13` archive (see `README.md`).
- Verified engine toolkit: `production/tools/`. `asset.py` still uses the older layout and must be adapted before asset production.
- Commands:
  - Structure (safe to rerun): `python 09_Automation/01_Project/initialize_project.py`
  - Validate: `python 09_Automation/01_Project/validate_structure.py --quiet`
  - Status: `update_registry.py status <ID> <STATUS> --note "…"`
  - Scene: `create_scene.py P03-C02 S01 Name`
  - Transition: `create_transition.py RETURN <SRC> <DST>`
  - Asset: `create_asset.py HW-017 Name --category-dir 03_Internal_Hardware`
  - Checkpoints: `09_Automation/06_Checkpoint_Manager/{create,validate,restore}_checkpoint.py`, `compare_checkpoints.py`
  - Blender, headless: `blender -b --factory-startup --python 05_Blender/02_Scripts/Core/initialize_project.py -- --check`
  - Scene report: `blender -b X.blend --python 05_Blender/02_Scripts/Utilities/scene_inspector.py -- --objects <filter>`
