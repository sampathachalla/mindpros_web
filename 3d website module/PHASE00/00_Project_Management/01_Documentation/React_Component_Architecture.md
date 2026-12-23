# React component architecture

Owner rule (2026-12-22): **the development unit is one complete content component, from 3D construction through to React presentation.** Every component exists in three places that share the same LCG and component IDs, and each one can be built, previewed, changed, checkpointed and approved on its own.

## The three locations for each component

| Location | Path (example: LCG03, P03-C02) | Contents |
|---|---|---|
| Production source (Rust and Blender) | `07_LCG_Production/LCG03_Capabilities/P03-C02_Six_Core_Capabilities/` | The existing 12-folder component layout (see the table below) |
| Web export (written by Blender) | `…/P03-C02_Six_Core_Capabilities/11_Exports/Web/{desktop,mobile}/` | `still.png`, or `frames/*.png`, or `video/*.mp4`, plus optional `export.json` and `anchors.json`; optional `model/<name>.glb` (real-time 3D, from `05_Blender/02_Scripts/Assets/export_web_glb.py`; needs the desktop still as its loading and fallback image) |
| React implementation | `app/src/experiences/LCG03-Capabilities/components/P03-C02-SixCoreCapabilities/` | 12 files (see "Component files" below) |
| Browser-ready assets | `app/public/cinematic/LCG03/P03-C02/` | `manifest.json`, `anchors.json`, and published version folders `vNNN/` |

Each `component.json` carries a `web` block that links these paths. The full map is in `12_Website/01_Manifests/react_structure_map.json`.

The proposed `production/LCGxx/<ID>/` tree was not created, because the existing component layout already covers each of its folders:

| Proposed | Existing equivalent |
|---|---|
| `references/`, `prompts/` | `02_References/` (Nano_Banana and Google_Flow, each with a `Prompts` folder) |
| `rust/geometry` | `03_Local_Assets/Sculta`, `03_Local_Assets/Hullyeah` |
| `rust/materials` | `04_Materials/` |
| `blender/*` | `05_Scenes`, `06_Animation`, `07_Blender` |
| `renders/preview`, `renders/eevee`, `renders/cycles` | `08_Previews/Jolteon`, `08_Previews/Eevee`, `08_Previews/Cycles` |
| `exports/` | `11_Exports/` (web exports in `11_Exports/Web`) |
| `checkpoints/` | `09_Checkpoints/` |

The `production/` folder at the project root keeps its existing job as the engine toolkit.

Transitions follow the same pattern:
- `08_Transitions/<type>/<name>/11_Exports/Web` → `app/public/cinematic/transitions/<S0x | TR_…>/`
- Phase 00 uses `06_Master_Workstation/09_Previews/Web` → `app/public/cinematic/phase00/`

## Component files

| File | Responsibility |
|---|---|
| `index.jsx` | Entry point. Wraps the component in `SceneProvider` and renders a `<section>` with `data-component-id`. |
| `Scene.jsx` | Media. Passes the component's config to the shared `SceneStage`. |
| `Content.jsx` / `content.js` | Editable business copy, rendered as semantic HTML. It stays empty until the owner approves the copy. |
| `Overlay.jsx` | Text overlays, placed in the render's normalised coordinates. |
| `Interactions.jsx` | Clickable device regions. They appear only once the pathway's transition and its destination are both rendered. |
| `scene.config.js` | IDs, status, public folder, fit mode, focal point and loading priority. |
| `animation.gsap.js` | The component's GSAP timeline, run inside a scoped context. |
| `scroll.config.js` | ScrollTrigger distance, pin and scrub settings. A distance of `null` means the value comes from the manifest; when nothing is rendered it is 0. |
| `transitions.js` | Incoming and outgoing sequential and interactive transitions, taken from the registries. |
| `styles.module.css` | Component-only styles. |
| `Scene.test.jsx` | A vitest test for the component on its own (`npm test`). |

Each group folder (`LCGxx-Name/`) holds:
- `index.jsx`, which lazy-loads each component;
- `group.config.js` and `group.timeline.js`;
- `components/` and `transitions/`.

## Shared engines (built once, never copied into components)

| Folder | Modules |
|---|---|
| `app/src/core/rendering/` | `CinematicRenderer` (chooses static, frames or video; a published GLB model is shown in real time over its still), `ModelRenderer` (lazy three.js view through the exported Blender camera and lights, drag to orbit, zoom and pan off), `StaticRenderer`, `FrameSequencePlayer` (canvas, bounded LRU cache, direction-aware prefetch), `VideoPlayer`, `SceneStage`, `SceneContext`, `InteractionLayer` |
| `app/src/core/animation/` | `GSAPController` (registers plugins once), `AnimationManager` (the single `gsap.ticker` loop), `TimelineManager` (one `gsap.context` per scene) |
| `app/src/core/scrolling/` | `ScrollManager` (progress outside React state), `ScrollTriggerManager`, `LenisProvider` (one Lenis instance driven by `gsap.ticker`) |
| `app/src/core/navigation/` | `SceneManager`, `TransitionManager` (S01–S07), `NavigationHistory` (origin scene, component and scroll, kept in sessionStorage) |
| `app/src/core/loading/` | `AssetLoader`, `FrameCache`, `PreloadManager` |
| `app/src/core/responsive/` | `ViewportManager` (fit and anchor projection), `DeviceProfile` |

Supporting folders:
- `services/manifestService.js` loads and validates the manifests.
- `config/registry.generated.js` is generated from the registries; never edit it by hand.
- `transitions/TransitionPlayer.jsx` plays transitions.
- `devtools/` holds the dev routes, the control panel and the anchor overlay.

## Development preview routes (dev server only; excluded from the production build)

| Scope | URL |
|---|---|
| Index of everything | `/dev` |
| Master workstation | `/dev/workstation` |
| One group | `/dev/lcg/03` |
| One component (loads nothing else) | `/dev/lcg/03/P03-C02` |
| One transition | `/dev/transition/S02`, `/dev/transition/TR_LCG01_to_LCG02` |
| Whole website | `/dev/experience` |

Open the dev panel with `?devtools=1` or Shift+D. It offers:
- live runtime stats;
- reload manifest and assets;
- show or hide anchors;
- a mobile preview;
- a reset of the experience.

## Commands (run in `app/`)

| Command | What it does |
|---|---|
| `npm run cinematic:structure` | Regenerates the structure from the registries. It is safe to re-run because it never overwrites existing component files. |
| `npm run cinematic:sync -- --scene P03-C02` | Publishes one scene: validates, converts to WebP, writes a new `vNNN`, then writes the manifest last. `--lcg LCG03` publishes one group; `--all` publishes every scene. |
| `npm run cinematic:watch` | Publishes each finished render automatically. Exports marked with `RENDERING.lock` are skipped. |
| `npm run cinematic:validate` | Checks the three locations, the manifests and every referenced file. |
| `npm run dev` | Starts the dev server. Republished manifests reload in the open preview without a full page refresh. |

The scripts live in `09_Automation/13_Web_Integration/`. The Blender and FFmpeg paths come from `project.config.json` (`external`).

## Workflow for every future component task

1. Rust-based construction where it applies: Sculta, then Hullyeah.
2. A lightweight first preview: Jolteon on CPU, or Workbench.
3. Blender assembly and animation.
4. Browser asset export to `11_Exports/Web`, then `cinematic:sync --scene <ID>`.
5. The React component implementation, in that component's folder only.
6. GSAP and ScrollTrigger configuration (`animation.gsap.js`, `scroll.config.js`).
7. Independent browser validation at `/dev/lcg/<nn>/<ID>`, run only when the owner asks for browser checks.
8. A checkpoint.

At the completion of each LCG, run an integrated EEVEE validation. After the owner approves the complete website animation, render the final Cycles frames, export them to the same `11_Exports/Web` folders, and sync them. Final renders replace the preview delivery assets through `asset_version` with no change to the React architecture.

## Status rules

- Every component, transition and group is registered with web status `PENDING`. A manifest becomes `ACTIVE` only when the sync tool publishes real rendered media.
- `owner_approved` is always `false` in manifests. Approval is recorded only in the registries, by the owner.
- Visitors never see a scene unless its manifest is `ACTIVE`. Pending scenes render nothing in production, and in development they show a labelled frame.
