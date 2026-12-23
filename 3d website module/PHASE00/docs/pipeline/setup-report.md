# MindPros 3D pipeline: setup and verification report

Date: 2026-12-21. Every value here was measured on this machine during setup. Anything not measured is marked as unavailable.

## 1. Hardware and environment

| Item | Value |
|---|---|
| OS | Windows 11 Pro 10.0.26300, 64-bit |
| CPU | Intel Core Ultra 7 155H (16 cores, 22 threads) |
| RAM | 15.5 GB (only 2.9–3.5 GB free during setup, so build one heavy thing at a time) |
| GPU | NVIDIA GeForce RTX 4050 Laptop, 6 GB, driver 617.14. Intel Arc iGPU also visible to Vulkan |
| Vulkan | 1.4 loader. NVIDIA device API version 1.4.351 |
| Disk | C: about 18 GB free (avoid putting anything here). F: about 174 GB free (all pipeline data lives here) |
| Python | 3.13.17 (Pillow present. No numpy or psutil) |
| Git | 2.53.0 |
| Blender | 5.3.1 at `C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe` |
| Cycles GPU | OptiX on the RTX 4050, verified in a render report (`device=OPTIX: NVIDIA GeForce RTX 4050 Laptop GPU`) |
| VS C++ Build Tools | Not installed and not needed (see the toolchain decision in section 2) |

## 2. Toolchain decisions

- **Rust 1.100.1 with the `x86_64-pc-windows-gnu` host**, installed by the official rustup-init (SHA-256 verified) into `%USERPROFILE%\.cargo` with a minimal profile. `.cargo\bin` was added to the user PATH. I chose the GNU host because MSVC would need a multi-GB Visual Studio Build Tools install on C: (18 GB free) and a UAC prompt. All four engines are pure Rust.
- **Portable MinGW-w64 (WinLibs GCC 16.2.0 / binutils 2.47)** at `F:\3d-stack\toolchain\mingw64`, SHA-256 verified. Only `dlltool.exe` is needed: the `libloading` crate (used by Jolteon's Vulkan loader `ash`) calls it on the GNU target. It is **not** on the global PATH. Append it only while building Jolteon with the GPU feature:
  `$env:PATH += ';F:\3d-stack\toolchain\mingw64\bin'`

## 3. Installed engines

Clones are siblings under `F:\3d-stack` (the Goal Planner's default `STACK_REPOS` is the parent of the Sculta checkout).

| Engine | Commit | Version | Build | Binaries (`target\release`) | Status |
|---|---|---|---|---|---|
| Sculta | `729f70e` (2026-12-21) | 0.4.8-dev | `cargo build --release -p sculta-cli -p sculta-mcp` (5m06s) | `sculta.exe`, `sculta-mcp.exe` | INSTALLED AND VERIFIED |
| Hullyeah | `8f1f97c` (2026-12-21) | 0.4.0 | `cargo build --release -p hullyeah-cli -p hullyeah-mcp` (2m22s). Its `gpu` feature is Apple Metal only, so it is not used | `hullyeah.exe`, `hullyeah-mcp.exe` | INSTALLED AND VERIFIED |
| Jolteon | `211fdc4` (2026-12-11) | v0.1.0 | `cargo build --release --features gpu -p jolteon-cli --bin jolteon --bin jolteon-mcp` (2m02s) | `jolteon.exe` (CPU and Vulkan), `jolteon-mcp.exe` (CPU only: the MCP binary has no GPU code path) | INSTALLED BUT PARTIALLY VERIFIED (CPU verified, Vulkan broken, see section 8) |
| BoneDry | `d9e3474` (2026-12-15) | 0.2.0 | `cargo build --release -p bonedry-cli` (2m53s) | `bonedry.exe` (`bonedry mcp` is its MCP server) | INSTALLED AND VERIFIED |

To update an engine: `git -C F:\3d-stack\<engine> pull`, then rebuild with the same command, one engine at a time because of the RAM limit. After that, run `Run-IntegrationTests.ps1`.

## 4. MCP configuration

Everything is in the project-scoped `F:\mindpros\.mcp.json`. No user-scope servers existed and none were added.

| Server | Command | Status |
|---|---|---|
| `goal-planner` | `python F:\3d-stack\sculta\examples\goal-planner\gateway.py --output F:\mindpros\production\cache\goal-planner`, env `STACK_REPOS`, `PATH` = 4 release folders + `${PATH}` | Config parsed by Claude Code 2.1.353 (`claude mcp get`). Gateway handshake and all checks pass when launched outside Claude Code. **Waiting for your one-time project approval in Claude Code.** |
| `blenderwright` | `uvx blenderwright==3.1.1`, env `BLENDERWRIGHT_TOOLSETS=auto` | Pinned to the installed add-on version (3.1.1). The README says a mismatched protocol version is refused. `auto` avoids the roughly 48k-token full tool schema. **REQUIRES ATTENTION:** waiting for project approval, and Blender must be running with the N-panel server started. |

Why the gateway needs the PATH entry: `stack.py:command_for` looks for `target/release/<name>` without `.exe`. On Windows that check misses, and it falls back to `shutil.which`, which resolves `.exe`. Upstream code was not modified.

Existing Blender integrations found: Blender Lab "MCP" add-on 1.0.3 and blenderwright 3.1.1, both in Blender 5.3. **Neither was connected to Claude Code or Claude Desktop** (no MCP entries anywhere) and no client bridge was installed. Both default to port 9876, so run only one at a time. The Blender Lab page (blender.org/lab/mcp-server) refuses automated fetches, so its client could not be documented. It was left untouched.

## 5. Integration tests (isolated in `F:\3d-stack\_integration-test`)

| Test | Result | Evidence |
|---|---|---|
| 01 Sculta: device with rounded, beveled enclosure, recessed screen, 3 buttons and a side key as 6 named parts. GLB export | PASS | Every part watertight and manifold. 70×140×12 mm body. Eval 11 ms. `out/test_device.glb`, `out/test_device_quad.png` |
| 02 Hullyeah: inspect, weld (keeping parts), fix normals, contact audit, UV pack, assert watertight | PASS | Import: `WT=open B=800` (glTF split vertices). After: `WT=ok`, 6 parts, 1 island, 0 self-intersections, UV coverage 72.8% with no overlap. 54 ms |
| 03 Jolteon: realtime, fast, path tracing | CPU PASS, GPU FAIL | CPU renders are correct in all modes. Vulkan has wrong materials (realtime, fast) plus NaN bloom (fast), and path tracing errors with `invalid Vulkan pass layout`. `out/jolteon/_sheet_modes.png` |
| 04 BoneDry: rigid button-press rig (2 sliders, 3 fixed joints). 1 s at 30 fps | PASS (with caveats) | Strict lint passed. GLB has a `press` clip with 12 TRS channels. Caveats: the export **drops UVs and tangents** and duplicates materials per mesh. `--out` is resolved relative to the script's folder |
| 05 Goal Planner | PASS | Upstream: 9/9 goal-planner and 6/6 rigid-stack tests. MindPros self-test (`gp_selftest.py`) results below |
| 06 Blender: import, hierarchy, dimensions, materials, 3 s orbit camera, frames and motion preview | PASS (with a finding) | Hierarchy `device` → 6 named meshes, size 71.98×140×13.5 mm (Z-up). The action imports at the scene fps, so **set 30 fps before importing** (fixed in the tool). Orbit preview of 30 frames at 854×480 rendered. `test_scene.blend` saved. `out/_sheet_engines.png`, `out/_sheet_motion.png` |
| 06b Blender MCP | NOT RUN | Needs project approval and a running Blender with the add-on server started |
| 07 Cross-session | PASS | Results below |

Goal Planner self-test (`production/logs/gp_selftest.json`):

| Step | Ran | Time |
|---|---|---|
| `plan_only` | none, plan `device(sculta)` → `preview(jolteon)` | 4 ms |
| first build | device, preview | 262 ms |
| repeat, unchanged | none (cache) | 8 ms |
| camera angle only | preview | 205 ms |
| one component (button radius) | device, preview | 261 ms |
| syntax error in a producer | rejected: `sculta-mcp.EXE: ERR: line 16: expected ')'` | 34 ms |
| retry previous definitions | none: the failure did not corrupt the cache | 7 ms |
| `receipt:"changed"` | preview, with only the changed receipt returned | 189 ms |
| request only `device` | none | 4 ms |
| **new connection**, same definitions | device, preview (cold) | 326 ms |

Cross-session findings:

- The in-memory revision history and cache are lost when the MCP connection closes, and each connection creates a new `goal-planner-*` session folder.
- Output files persist on disk.
- Renders are deterministic: the same preview SHA-256 `d35b1d…` came out of separate sessions.
- So continuity relies on the on-disk definitions in `production/assets/*/def.json` and their versioned outputs. Rebuilding a cold session is cheap (hundreds of ms).

## 6. Benchmarks

Test asset: the conditioned test device (792 triangles, 6 parts), 1280×720, one frame. "Wall" is the whole process, including start-up. "Render" is the engine's own render time. RAM is the peak working set. VRAM is the rise in nvidia-smi total memory.used over the baseline (WDDM has no per-process figure). The scene is tiny, so these numbers mostly measure fixed overhead.

| Engine and mode | Wall | Render | Peak RAM | VRAM Δ | Output |
|---|---|---|---|---|---|
| Sculta eval + GLB + quad PNG | 109 ms | 11 ms eval | n/m | 0 | correct |
| Hullyeah conditioning | 280 ms | 54 ms | n/m | 0 | correct |
| BoneDry rig + clip + export | 211 ms | n/a | n/m | 0 | correct (UVs lost) |
| Jolteon realtime, CPU | 489 ms | n/a | <100 MB (exited before the sampler) | 0 | correct |
| Jolteon fast, CPU (cold / warm) | 856 / 926 ms | n/a | 88 MB | 0 | correct. Emissive screen not tinted |
| Jolteon path tracing, CPU, 32 spp | 2,680 ms | n/a | 95 MB | 0 | correct, slightly noisy |
| Jolteon realtime, Vulkan | 8,264 ms | n/a | 325 MB | +109 MB | **wrong materials** |
| Jolteon fast, Vulkan | 2,082 ms | n/a | 247 MB | +109 MB | **wrong, NaN pixels** |
| Jolteon path tracing, Vulkan | fails | n/a | 195 MB | +14 MB | **error** |
| Blender Workbench | 5,409 ms | 2.19 s first frame, then 0.14 s | 538 MB | +247 MB | correct (no emission, as expected) |
| Blender EEVEE, 32 samples | 9,556 ms | 6.14 s | 749 MB | +1,225 MB | correct, emissive screen |
| Blender Cycles OptiX, 32 spp, denoised (cold / warm) | 23.8 / 19.0 s | 19.0 / 14.7 s | 1.4 GB | +703 MB | correct, best fidelity |
| Blender Workbench motion: 30 frames at 854×480 (every 3rd of 90) | 9.4 s | 5.5 s total | 536 MB | +226 MB | correct |
| Goal Planner full build / cached | 262 ms / 7 ms | n/a | n/a | n/a | n/a |

n/m means not measured (process too short-lived for the sampler). Not run: EEVEE motion preview and a final-quality 1080p Cycles render (deliberately skipped during setup). Blender import overhead was 0.35 s; Blender start-up is roughly 3 s for every headless call.

## 7. Recommended engine per task (from these results)

| Task (preview level) | Use | Why |
|---|---|---|
| L1 geometry, dimensions, proportions | Sculta quad render (`asset.py build`) | About 0.1 s, zero GPU, and comes with the build |
| L2 standalone asset framing | Jolteon realtime CPU (`asset.py preview ID 2`) | About 0.5 s |
| L2 master-scene composition and camera | Blender Workbench | Cameras live in Blender. 0.14 s per frame after start-up |
| L3 materials and lighting | **Blender EEVEE** (final look). Jolteon fast CPU only for quick GLB PBR sanity checks | Jolteon ignored the emissive tint, and Blender materials are authoritative |
| L4 cinematic keyframes | Blender Cycles OptiX at 16–32 spp, denoised (`asset.py preview ID 4` for single assets) | Only engine with the reference fidelity. Jolteon path tracing on Vulkan is broken |
| L5 animation preview | Blender Workbench (timing) → EEVEE (look) | Fast, and the camera and animation are native |
| L6 final | Blender Cycles OptiX at 1920×1080, 30 fps, 64–128 spp, adaptive sampling and denoising | n/a |

As the brief predicted, Rust rendering is not automatically faster in practice. The Jolteon CPU is the fastest *standalone-asset* preview, and Blender wins for anything in the master scene.

## 8. Known limitations

1. **Jolteon Vulkan backend is broken on this GPU and driver** (commit `211fdc4`, driver 617.14). Realtime and fast produce wrong materials and NaNs, and path tracing fails at `crates/jolteon-gpu/src/vulkan/compute.rs:230` (`args.len() != pso.count`). This is an upstream bug. Do not use `--backend gpu`. The persistent Vulkan `eval-worker` was therefore **not enabled**, because it only helps the GPU path. Recheck after a Jolteon update with `jolteon render <glb> --mode fast --backend gpu`.
2. **jolteon-mcp is CPU-only**, so Goal Planner renders are CPU renders.
3. **BoneDry GLB export drops `TEXCOORD_0` and `TANGENT`** and writes one material per mesh, which Blender imports as `name.001`… copies. Use BoneDry for motion only. Bind the motion onto the Hullyeah-conditioned mesh (the Goal Planner rigid-stack `animated` goal does this) or re-key it in Blender.
4. **glTF animation → Blender frames depends on the scene fps at import time.** Set 30 fps first (`blender_preview.py` does this). The clip starts at frame 0.
5. Jolteon CPU does not reproduce the emissive tint, and its tone and look differ from Blender. Do not use it for material approval.
6. The Goal Planner cache does not survive reconnects. Session folders accumulate in `production/cache/goal-planner`, and it is safe to delete old `goal-planner-*` folders.
7. Hullyeah needs `preserve_parts=true` on `weld` to keep named parts.
8. Free RAM is about 3 GB with the usual apps open. Avoid running Blender Cycles and a Rust build at the same time.
