# Staged rendering strategy

**Read when:** before generating any preview or render, at workflow Steps 06 and 09, and before any LCG, project or final render.
Goal: minimum GPU time and no unnecessary rendering. Hardware: RTX 4050 with 6 GB VRAM and about 3 GB free RAM (`Performance_Optimization.md`).

| Level | When | Tools | Resolution | What it validates |
|---|---|---|---|---|
| L01 Asset construction | building or changing an asset | Sculta, Hullyeah, Blender where needed (Sculta quad render for shape) | 256–512 | geometry, mesh preparation, inspection |
| L02 Initial scene preview | first look at a scene or asset arrangement | **Jolteon CPU** for GLB-level content. Fallback: Blender Workbench, or EEVEE selected frames | 960×540, enhanced 1280×720 | composition, basic materials, lighting, placement |
| L03 Component development | while building a component's scenes | Blender MCP, bpy, Geometry Nodes, Shader Nodes | viewport and low-res | viewport playblasts, selected frames, camera paths, low-res motion previews. **No automatic full EEVEE render of every frame** |
| L04 Completed LCG preview | all components of one LCG developed and combined | Blender EEVEE | 1280×720 at 30 fps | the whole group animation, component transitions, camera and light continuity, activation timing, storytelling, content placement, entry and exit states. Saved to `11_Renders/04_Animation_Previews/<LCG>` for review |
| L05 Complete project preview | all 9 LCGs and the required transitions done | Blender EEVEE | 1920×1080 where hardware permits (otherwise 1280×720, recorded) | the full cinematic experience before final rendering |
| L06 Final production | **after owner approval of the complete project** | Blender Cycles with OptiX | 1920×1080 at 30 fps | final frames: 64–128 samples (tuned after tests), adaptive sampling, denoising, motion blur, depth of field, AgX colour management, compositing, resumable PNG sequences in batches per component and transition, then FFmpeg encoding |

**Exception:** selected low-sample Cycles keyframes (16–32 spp at 720p) may be rendered during development to validate critical materials, glass, reflections or lighting. Full Cycles animation renders are reserved for approved final production unless the owner explicitly asks.

Rules:
- Selected representative frames come before sequences, and contact sheets before many single images.
- Never re-render or re-encode unchanged approved output. Check manifests first.
- Run one heavy GPU job at a time.

Measured reference (test asset, 720p, single frame, 2026-12-21): Jolteon CPU 0.5–2.7 s; Workbench 2.2 s (0.14 s per later frame); EEVEE 6.1 s; Cycles OptiX at 32 spp 14.7 s warm. Details: `docs/pipeline/setup-report.md`. Machine-readable profiles: `01_Tools/04_Configuration/render_profiles.json` (`rendering_levels`) and `preview_profiles.json`.
