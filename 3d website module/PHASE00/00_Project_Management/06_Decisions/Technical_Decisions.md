# Technical decisions

- 2026-12-22 Project root is `F:/mindpros` (the existing approved directory). The brief's `MindPROS-3D` is the project name, not a new folder.
- 2026-12-22 The Rust engines stay at `F:/3d-stack` (verified builds). `01_Tools/01_Rust` references them (`01_Tools/04_Configuration/tool_paths.json`) instead of duplicating or re-cloning them.
- 2026-12-22 The verified setup toolkit `production/tools` and the docs in `docs/pipeline` are kept as they are and reused (the script registry marks them `implemented_by`). No duplicate implementations.
- 2026-12-22 The Goal Planner session cache moved to `10_Cache/Goal_Planner` (`.mcp.json`, `gp_client.py`). The old `production/cache` is disposable.
- 2026-12-22 One data file (`09_Automation/01_Project/project_definition.json`) drives all generated structure. The initializer only adds and never overwrites. Registries are merged by ID.
- 2026-12-22 Empty folders are not padded with `.gitkeep` files. Git does not track empty folders, and `initialize_project.py` recreates them deterministically.
- 2026-12-22 Checkpoints are versioned folders. Files up to 2 MB are copied, and larger files are stored once by SHA-256 in `13_Archive/Checkpoint_Store` (deduplicated). Approved checkpoints are read-only.
- 2026-12-22 The phase is not set. On the owner's instruction, `project_state.phase` is null until the owner sets it.
- 2026-12-22 No `.blend` files were created during foundation work. Blender files are created by `05_Blender/02_Scripts/Core/initialize_project.py` when the related work is authorised.
- 2026-12-22 Storage: the project is not a Git repository yet, and Git LFS is not installed. Recommendation: `git init` plus Git LFS for `*.blend *.glb *.exr *.png(approved) *.mp4 *.webm` and `13_Archive/Checkpoint_Store/**` once the owner agrees. No remote and no pushes.
- 2026-12-21 Rust uses the GNU toolchain (no Visual Studio on C:), and Jolteon runs CPU-only. Details are in `docs/pipeline/setup-report.md`.
