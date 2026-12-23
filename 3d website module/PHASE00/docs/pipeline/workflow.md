# MindPros 3D production workflow

This is how assets go from an idea to an approved part of the single connected MindPros world. Read [setup-report.md](setup-report.md) for tool versions, measurements and limitations.

## Layout

```
F:\3d-stack\                      engines (sculta, hullyeah, jolteon, bonedry) + toolchain\mingw64 + _integration-test\
F:\mindpros\.mcp.json             project MCP servers: goal-planner, blenderwright
F:\mindpros\production\
  assets\registry.json            one line per asset (name, LCG, version, approvals, deps, dimensions)
  assets\<ID>\def.json            asset definition + version history + approval records
  assets\<ID>\<ID>.sculta         editable source (the only file you change)
  assets\<ID>\versions\vNNN\      immutable outputs: source copy, model.glb, conditioned.glb, preview_L*.png
  materials\                      shared material definitions (Blender library .blend + notes)
  scenes\                         Blender master scene(s); checkpoint before risky edits
  references\                     Nano Banana images and Google Flow videos (see below)
  checkpoints\                    zipped definition snapshots + .blend copies
  cache\goal-planner\             Goal Planner session folders (disposable)
  logs\                           full engine output; bench.jsonl; gp_selftest.json
  tools\                          scripts below
```

## Asset identity and naming

- ID: `MP-<GROUP>-<CATEGORY>-<NNN>`. GROUP is `SH` for shared, or `L01`…`L09`. Examples: `MP-SH-CPU-001`, `MP-L03-RAM-002`.
- Blender object names: `<ID>__<part>`. Collections: `LCG0n_<name>`. Cameras: `CAM_<LCG>_<shot>`. Lights: `LGT_<role>`. Materials: `MAT_<family>_<variant>` (for example `MAT_metal_brushed_alu`).
- Units: author in mm (`units("mm")` in Sculta). Engines and Blender work in metres, with Z-up in Sculta, Hullyeah and Blender, and Y-up inside glTF files (converted automatically).
- `def.json` holds the ID, name, LCG, source, dependencies, conditioning pipe, materials, dimensions, current version, the version list with hashes and approvals, and per-stage status.

## Everyday commands (run from `F:\mindpros\production\tools`)

| Need | Command |
|---|---|
| Health and MCP check | `powershell -File Check-Env.ps1` |
| New asset | `python asset.py new MP-SH-CPU-001 --name "Processor package" --lcg SH` |
| Build or update geometry, with L1 preview | `python asset.py build MP-SH-CPU-001` (reuses the build if the source is unchanged; otherwise creates a new `vNNN`) |
| Optimise or condition | `python asset.py condition MP-SH-CPU-001` (pipe taken from `def.json` → `condition`) |
| L2, L3 or L4 preview | `python asset.py preview MP-SH-CPU-001 2` / `3` / `4` |
| Approve a stage | `python asset.py approve MP-SH-CPU-001 geometry` (stages: geometry, material, scene, camera, animation, final) |
| Status | `python asset.py status` |
| Checkpoint | `python asset.py checkpoint before-lcg01-lighting --file ..\scenes\master.blend` |
| Import into Blender, preview frames, save a .blend | `blender -b --factory-startup --python blender_preview.py -- --glb X.glb --out DIR --engine workbench\|eevee\|cycles --res 1280x720 --frames 1,45,90 --save X.blend` |
| Motion preview | `... blender_preview.py -- --glb X.glb --out DIR --engine workbench --res 854x480 --orbit-seconds 3 --step 3` |
| Contact sheet | `python contact_sheet.py sheet.png a.png b.png c.png --cols 3` |
| GLB summary (nodes, materials, clips) | `python glb_inspect.py X.glb` |
| Multi-engine goal from a script | `python gp_client.py achieve request.json`, or `catalog <engine>` |
| Benchmark one command | `powershell -File Measure-Run.ps1 -Label L -Exe X.exe -ArgList @(...)` → `logs\bench.jsonl` |
| Integration tests (only on request) | `powershell -File Run-IntegrationTests.ps1` |

## Preview levels

| Level | Engine | Resolution | Purpose |
|---|---|---|---|
| L1 geometry | Sculta quad render | 512² | shape, dimensions, placement |
| L2 realtime | Jolteon realtime CPU (single asset) / Blender Workbench (scene) | 960×540 | composition, framing |
| L3 material | Blender EEVEE (authoritative) / Jolteon fast CPU (quick GLB check) | 1280×720 | materials, lights, reflections |
| L4 keyframe | Blender Cycles OptiX, 16–32 spp, denoised | 1280×720 | realism, metal, glass, depth of field |
| L5 animation | Blender Workbench → EEVEE, every 2nd–3rd frame first | 854×480 / 720p | timing, camera, continuity |
| L6 final | Blender Cycles OptiX, 64–128 spp, adaptive sampling, denoising, AgX | 1920×1080 @ 30 fps | final frames (never during setup) |

Escalate a level only after the level below is approved. Compare variants on one contact sheet instead of opening many images.

## Engine roles

- **Sculta**: hard-surface parametric parts (boards, chips, connectors, enclosures, fans, ports). Use `--scene` so each part stays a named node. Strict mode rejects approximate Booleans.
- **Hullyeah**: weld with `preserve_parts=true`, fix normals, audit (contacts and self-intersection), UV pack, bake maps, LODs, decimate. Run it on every Sculta output before it enters Blender.
- **BoneDry**: rigid mechanical motion (hinges, sliders, fans). Its GLB loses UVs, so take **motion only** from it. Bind it onto the conditioned mesh with the Goal Planner rigid-stack `animated` goal, or re-key it in Blender.
- **Jolteon**: CPU-only quick asset previews. The Vulkan backend is broken on this machine (see the setup report).
- **Goal Planner (`achieve`)**: chains engines with dependency ordering and caching inside one MCP connection. Use `plan_only:true` to inspect a plan and `receipt:"changed"` for incremental updates. Its cache is lost on reconnect, so the definitions in `production/assets` are the durable source.
- **Blender (authoritative)**: master scene assembly, Blender-native PBR, procedural, glass and emissive materials, lighting, camera paths and keyframes, depth of field, motion blur, compositing, and final rendering. Link assets from versioned GLBs and keep Blender materials in a shared library .blend, applied after import. Do not rely on glTF material round trips.

## Blender integration rules

1. Set the scene to 30 fps **before** importing animated glTF.
2. Import from `versions\vNNN\conditioned.glb`. Never edit those files, and record the version in the Blender object's custom property `mp_version`.
3. Check: dimensions against `def.json`, origin and transforms (apply none blindly), hierarchy names, UV layers present, normals, material slots, and animation clips (`glb_inspect.py` before import).
4. Replace imported placeholder materials with library materials. glTF loses procedural shaders, glass dispersion, emission strength and similar settings.
5. Use instancing (linked duplicates or collection instances) for repeated parts such as RAM chips, capacitors and pins.
6. Use 1K textures during development and 2K+ only for approved hero assets.
7. Checkpoint the master .blend before major edits (`asset.py checkpoint <label> --file <blend>`), and never overwrite an approved checkpoint.

## Modifying an approved asset

1. Find the asset (`asset.py status`) and its dependants (`depends_on` in `registry.json`).
2. Edit only `<ID>.sculta` (or `def.json` → `condition`).
3. Run `asset.py build ID`. This creates `vNNN+1`, the old version stays, and the stage approval is reset while its history remains in `versions[]`.
4. Run `condition`, then the preview levels needed, and compare old and new on one contact sheet.
5. Rebuild only the dependants that consume this asset, re-import into Blender, then approve and checkpoint.

## Continuity across the nine LCGs

- One master Blender scene (or one per LCG, linking a shared `world.blend`) keeps every group in the same physical world and scale.
- Shared assets (`SH`) are linked, not copied. Each LCG references them by ID and version.
- Every LCG camera path starts where the previous one ends, so record the hand-off camera transform in that LCG's notes.
- The shared material library and lighting rig set the visual language, so restyle by changing the library rather than per-asset materials.

## Manual Nano Banana workflow (reference images)

1. Claude lists the needed references for a task and writes one prompt each in `production/references/<ID or LCG>/prompts.md`. Each prompt covers the subject, camera angle, lens, lighting, materials, background and "orthographic or 3/4 view, product photography, no text".
2. You generate the images in Nano Banana and save them next to the prompts as `ref_<nn>_<short>.png`.
3. Claude inspects them, notes measurable features (proportions, part layout, materials) in `notes.md`, and builds editable geometry with Sculta and Blender. Images are references only and never final textures unless you approve that.

## Manual Google Flow workflow (motion references)

1. Claude writes the Flow prompt (shot length, camera move, speed curve, subject, transitions) into `production/references/<LCG>/flow_prompts.md`.
2. You generate the clip and save it as `flow_<nn>.mp4` in the same folder.
3. When asked, Claude extracts frames to a contact sheet (Blender's video sequencer or ffmpeg if installed), describes the motion, and recreates it as Blender camera and object keyframes at 30 fps. The video itself is never used in the final website.

No Gemini or Veo APIs are configured, and none should be without your approval.

## Token-saving rules

- Use `asset.py` and the scripts instead of retyping engine commands. They print one line, and full logs go to `production/logs/`.
- Return paths, never image data or mesh dumps. Look at contact sheets, not single frames.
- Use `glb_inspect.py` or `asset.py status ID` instead of reading GLBs or whole .blend data.
- With Blender MCP, query only the named objects and never dump the whole scene.
- Prefer Goal Planner `plan_only` and `receipt:"changed"` within one connection.
- Do not rebuild approved assets. `build` skips unchanged sources automatically.

## Recovery

- Engine missing or broken: run `Check-Env.ps1`, then rebuild that engine (commands in the setup report).
- A bad asset version: approvals and older `versions\vNNN` folders remain, so reference the previous version and fix the source.
- Lost definitions: unzip the latest `production/checkpoints/*.zip` over `production/` (it contains defs, sources and registry).
- Blender scene damaged: copy the latest `checkpoints/*_<name>.blend` back to `scenes/`.
- Goal Planner session lost: re-send the same definitions. Deterministic outputs will match the earlier SHA-256.
