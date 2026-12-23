# Tool responsibilities and verified status

Verified 2026-12-21 (`docs/pipeline/setup-report.md`). Configuration: `01_Tools/04_Configuration/`.

| Tool | Responsibility | Status |
|---|---|---|
| Claude Code | controller, automation, inspection, checkpoints | active |
| Goal Planner MCP | Rust engine orchestration, caching (`achieve`) | verified standalone; **project MCP approval pending** |
| Sculta 0.4.8-dev | parametric hard-surface geometry | verified |
| Hullyeah 0.4.0 | inspection, repair, UVs, bakes | verified (CPU) |
| Jolteon 0.1.0 | quick asset previews | **CPU only**: the Vulkan backend is broken on this GPU |
| BoneDry 0.2.0 | rigid mechanical motion | verified. GLB drops UVs, so use it for motion only |
| Blender 5.3.1 + bpy | assembly, materials, lights, cameras, animation, compositing, rendering | verified headless. Cycles uses OptiX |
| Blender MCP (blenderwright 3.1.1) | Claude to Blender control | configured. **Approval pending and not tested end to end** |
| EEVEE / Cycles | development previews / keyframes and final | verified |
| Nano Banana, Google Flow | references, operated manually by the owner | no API configured (intended) |
| Poly Haven | HDRIs, materials, textures (register credits in `source_credits.json`) | not used yet |
| FFmpeg | encoding, frame extraction | **missing**, needed before frame extraction or encoding |
| React + GSAP | website playback | app folder `F:/mindpros/app` **not present** at setup |
