# Performance and token optimization

**Read when:** starting heavy work (assembly, renders, simulations), when memory or disk is tight, and as a reminder at session start.

## Hardware (verified 2026-12-21)
RTX 4050 Laptop with 6 GB VRAM (OptiX verified), 15.5 GB RAM with typically **about 3 GB free**, Core Ultra 7 155H. Disk: F: about 170 GB free (all project data); C: about 18 GB free (never put project data there). Check with `powershell -File production/tools/Check-Env.ps1`. Measure with `production/tools/Measure-Run.ps1` (wall time, peak RAM, VRAM delta).

## Use
Linked assets and collection instances, geometry instances (keep Geometry Nodes instances unrealised), selective subdivision (render level ≤1 in development), lightweight viewport proxies, 1K textures in development with 2K+ only for approved hero assets (`05_Blender/01_Configuration/quality_profiles.json`), controlled simulation caches in `10_Cache/Blender/Simulations`, and the GPU only where it's verified (Cycles OptiX yes, Jolteon Vulkan no).

## Avoid
Two heavy GPU processes at once (for example Cycles plus EEVEE, or Cycles plus a Rust build), loading unneeded high-resolution assets, duplicated geometry, repeated full-scene renders, and keeping extra Blender scenes or files open.

## Token and execution discipline
- Load only the relevant context: state → current task → the one manifest → its dependencies. Read manifests before large files. Never scan all 42 components or all 9 LCGs.
- Reuse existing modules (`script_registry.json`). Parameterise. Edit scripts incrementally and never regenerate whole scripts.
- No raw geometry, no base64 images, no full scene dumps (use `05_Blender/02_Scripts/Utilities/scene_inspector.py --objects <filter>`).
- Keep logs on disk (`12_Logs`) and summaries short. Compare on contact sheets and inspect representative frames.
- Reuse matching Goal Planner outputs (same connection) and track changes through source definitions and manifests (hashes).
- Avoid unnecessary MCP calls and engine start-ups. Batch compatible operations (one headless Blender run for several frames).
