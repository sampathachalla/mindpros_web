# Tool selection rules

**Read when:** planning any scene, asset or modification (workflow Step 03), before you run an engine.
Source: owner instructions, 2026-12-22 (`Source_Documents/Permanent_Cinematic_Production_Instructions_2026-12-22.md`). Verified tool status: `Tool_Responsibilities.md`.

**Principle:** use the minimum toolset the scene actually needs. Never run every engine automatically.

| Tool | Use it when | Do not use it when | Verified constraints on this machine |
|---|---|---|---|
| Goal Planner MCP (`achieve`) | Coordinating Rust operations: geometry dependencies, mesh processing, previews, reusable intermediates, incremental rebuilds, output validation. Use `plan_only:true` for complex graphs and `receipt:"changed"` on updates | Controlling Blender (it cannot), or for single trivial engine calls where the CLI is simpler | The cache and revision history are lost on reconnect, so persist definitions in the asset folder and in `09_Automation/02_Goal_Planner/Manifests`. Project approval is pending |
| Sculta | New or changed hard-surface geometry, mechanical and electronic parts (engraving, chips, enclosures, internals, switches, keycaps, connectors), parametric assets, lightweight blockouts | Existing approved geometry already satisfies the scene | Use `--scene` for named parts, author in mm, strict mode on |
| Hullyeah | Inspection, repair, simplification, UVs, baking, export preparation | No mesh processing is needed, or the simplification would lose required detail | CPU only. `weld(preserve_parts=true)`. Never overwrite the source, and validate before replacing a working reference |
| Jolteon | First lightweight previews of a GLB asset or blockout: geometry, framing, placement, composition, basic materials, light direction, shadows, reflections, selected frames | The scene lives in Blender (do not rebuild a Blender environment for Jolteon), material approval is needed, or transfer is slower or less reliable than Blender | **CPU only (`--backend cpu`)**: Vulkan output is broken (driver 617.14, commit 211fdc4). It does not reproduce the emissive tint, Blender modifiers or the compositor. The `.blend` import path is not verified. Fallback: Blender Workbench or EEVEE selected frames |
| BoneDry | Rigged mechanisms, hinges, multi-joint assemblies, reusable or procedural mechanical motion with a measurable benefit | Simple moves (a single button press or slide), which should be Blender keyframes | Its GLB export drops UVs and tangents and splits materials, so take the **motion only** (re-key it in Blender or bind it with the rigid-stack recipe) |
| Blender MCP (blenderwright 3.1.1) | Connecting to the running Blender, inspecting the scene, running project scripts, linking collections, updating individual elements, preview requests, saving checkpoints | Batch work that headless `blender -b --python` does more cheaply | Needs Blender open and N-panel → Start Server (port 9876). Raw Python (`execute_blender_code`) stays off until "Allow raw Python" is ticked for the session. `BLENDERWRIGHT_TOOLSETS=auto`. **Pending approval and not tested end to end** |
| Blender Python (bpy) | The authoritative implementation of scenes: assembly, linking, placement, overrides, camera rigs and paths, animation, lighting, shaders, Geometry Nodes, curves, constraints, depth of field, motion blur, effects, compositing, render configuration, checkpoints | n/a | Write reusable scripts instead of large one-off blocks. Set 30 fps **before** importing animated glTF |
| Geometry Nodes | Procedural circuits, repeated components, signal paths, energy propagation, particles, surface patterns, animated curves, reusable effects | Where it would realise huge instance counts | Store reusable node groups in `05_Blender/06_Geometry_Nodes` and keep instances unrealised |
| Shader Nodes | PBR, animated emission, circuit illumination, device activation, glass, metal, plastic, screens, imperfections | n/a | Shared approved materials stay untouched. Animated variants use local overrides. Presets go in `05_Blender/07_Shader_Nodes` |
| Compositor | Subtle glare and bloom, grading, exposure, denoising, render passes | Heavy stylisation | Node setups go in `05_Blender/08_Compositing_Nodes`. Keep effects physically motivated |
| FFmpeg | Preview encoding, frame extraction, image-sequence conversion, MP4/WebM, web delivery | Re-encoding approved outputs that haven't changed | **Not installed**. Contact sheets currently use `production/tools/contact_sheet.py` (Pillow) |
| Nano Banana / Google Flow | Missing visual or motion references (see `Reference_Generation.md`) | Information that is already available | Operated manually by the owner. No paid APIs |

## Script locations (one responsibility each)
- Global reusable bpy: `05_Blender/02_Scripts/<Area>/` (one implementation per function; check `script_registry.json` first)
- Asset-specific: `03_Asset_Library/<cat>/<asset>/04_Blender/Scripts/`
- Component-specific: `07_LCG_Production/<LCG>/<component>/07_Blender/Scripts/`
- Scene-specific: `.../05_Scenes/<SNN_Name>/03_Blender/Scripts/`
- Orchestration (non-bpy): `09_Automation/`
