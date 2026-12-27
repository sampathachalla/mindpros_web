# Phase 00 progress: master workstation

Brief: `00_Project_Management/01_Documentation/Source_Documents/MindPROS_Phase00.md` (SHA-256 7A3BADF47635…; the two attached copies were identical).
Phase set on owner instruction: `PHASE_00_MASTER_WORKSTATION` (2026-12-22). Active layout: `reference_layout`. Nothing is approved.

| Stage | Status | Checkpoint |
|---|---|---|
| 00.01 Inspect workspace and test pipeline | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v001 |
| 00.02 Match the master camera (blockout) | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v002 |
| 00.03 Room, desk and wall sign | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v003 |
| 00.04 Dual monitor assembly | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v004 |
| 00.05 HYTE tower and processor | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v005 |
| 00.06 Codex Micro and DGX Spark | **COMPLETE, verified** (owner asked to run 00.06–00.12 in one pass) | MASTER_WORKSTATION WIP/v006 |
| 00.07 Keyboard and mouse | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v007 |
| 00.08 Webcam and router | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v008 |
| 00.09 Signal paths and cables | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v009 |
| 00.10 Assemble the master scene | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v010 |
| 00.11 Light, compare and correct | **COMPLETE, verified** | MASTER_WORKSTATION WIP/v011 |
| 00.12 Verify, checkpoint and hand off | **READY FOR REVIEW** (requirements 1–9 PASS; not approved) | MASTER_WORKSTATION WIP/v012 |

## 00.01: Inspect the workspace and test the pipeline (2026-12-22)

### References (11 of 11 found, matched by content)
Stored in `02_Visual_References/02_Workstation/Phase00_References/` and registered in `07_Reference_Index/references.json`. Manifest with full hashes: `reference_manifest.json`.

| Alias | Pixels | SHA-256 (first 12) | Phase 00 ID | Registry ID |
|---|---|---|---|---|
| 00_master.webp | 2048×1152 RGB | f26f6adbcf7a | all | MASTER_WORKSTATION |
| 01_pc.png | 2048×2048 RGBA | 11ecca20a603 | AST-002, AST-001 | CAB-001, HW-001 |
| 02_codex.webp | 2048×2048 RGBA | c29d626a9eac | AST-003 | DEV-001 |
| 03_spark.webp | 2048×2048 RGBA | 48f85e8e0711 | AST-004 | DEV-002 |
| 04_displays.webp | 2048×1152 RGBA | fedc113a2d77 | AST-005, -007, -011, -008 | DSP-001, DSP-002, DSP-003 |
| 05_keyboard.webp | 2048×1152 RGBA | 998043bab4e3 | AST-006 | PER-001 |
| 06_webcam.webp | 2048×2048 RGBA | 337765f10e6c | AST-008 | proposed PER-006 |
| 07_router.webp | 2048×2048 RGBA | 5f68a0479ed4 | AST-009 | proposed PER-007 |
| 08_mouse.png | 2048×2048 RGBA | af90f0b324ff | AST-010 | PER-002 |
| 08_mouse_alt.webp | 2048×2048 RGBA | 57fcfc438548 | AST-010 (same object) | PER-002 |
| 09_logo.webp | 2048×1152 RGBA | 9e468706df68 | AST-014 | proposed ENV-007 |

Ambiguities and observations:
- Phase 00 uses AST-001…AST-017; the registry uses ENV/CAB/HW/DEV/DSP/PER/CON IDs. Mapping in `06_Master_Workstation/01_Layout/scene.json` (`asset_id_map`). Registry IDs stay authoritative. AST IDs become the `mp_ast_id` property on each root.
- Webcam, router and wall sign have no registry entry. Proposed: PER-006, PER-007, ENV-007, created at their build stages.
- The two mouse images show one object (one asset). They are near-identical top views, so the side profile is unobserved and will be a conservative assumption.
- 00_master: the Codex Micro sits left of the keyboard, the Spark sits behind the mouse area left of the tower, and the router has a rear kickstand (07_router). The screens show dragon artwork, which is excluded from final screens per the brief.
- 01_pc shows third-party marks (MSI dragon, ASUS/GeForce text, OneDrive). These are not reproduced; replaced with neutral or MindPROS graphics.
- 09_logo: the tie replaces the "i" stem in "MindPROS", with blue collar wings. The tagline is "THE PROFESSIONAL MINDS" under a thin rule.
- Router model unverified (the reference shows an X-style mark). The brand mark is not reproduced; the model-name field stays editable.

### Tools and capabilities (verified this session)
| Item | Result |
|---|---|
| Blender | 5.3.1, headless and GUI; blenderwright MCP connected on 9877 (read-only `get_scene_info` OK) |
| Goal Planner MCP | connected; `achieve` ran Sculta and Jolteon this stage |
| Rust | rustc 1.100.1; Sculta 0.4.8-dev, Hullyeah 0.4.0, Jolteon 0.1.0 (CPU only), BoneDry 0.2.0 |
| Blender I/O operators | glTF in/out, FBX in/out, OBJ in/out, USD in/out, STL, PLY, SVG import, Alembic export present |
| Sculta exports | .glb .step .3mf .stl .obj .svg .blend .png |
| GPU | RTX 4050 Laptop 6 GB, driver 617.14; Cycles OptiX verified 2026-12-21. Jolteon Vulkan unusable (upstream bug), CPU used |
| Disk / RAM | F: 173.6 GB free, C: 18.2 GB free; **RAM 3.0 GB free of 15.5 GB** (tight: one heavy job at a time) |
| Missing | FFmpeg, Git/LFS (not needed for 00.01–00.10) |

### Round trip (test objects only, outside the production scene)
Folder: `05_Blender/11_Tests/Phase00_RoundTrip/`
- Source: Sculta, `units("mm")`, 100×60×20 mm box with 2 mm 2-segment bevel, material `RT_Body`; off-centre child cylinder r8 h10 at (+30, +15) on top, material `RT_Child`; `group("RT_TEST/rt_child")`, `pivot("base")`. Lint: 0 findings; body/child contact: CONTACT.
- Route: Goal Planner → Sculta → `rt_sculta.glb` → Blender 5.3.1 glTF importer (fps set to 30 first), isolated factory scene.
- Checks (`roundtrip_check.py`, report `roundtrip_report.json`): **8/8 PASS after import, 8/8 PASS after save and reopen.**
  - body 0.100 × 0.060 × 0.020 m (X long, Z up, base on Z=0); child centre (0.030, 0.015), Z 0.020–0.030; hierarchy RT_TEST ▸ rt_body, RT_TEST ▸ rt_child (empty) ▸ mesh; materials kept on the right objects.
- Stills (inspected): Sculta preview `rt_sculta_preview.png` (480 px), Jolteon CPU `rt_jolteon_cpu.png` (960×540, 0.17 s, strict PASS), Blender Workbench `rt_blender_workbench.png` (480×270).
- Findings to apply in later stages:
  1. A Sculta `group()` path creates **empty parent nodes**. If the group leaf has the same name as the part, Blender renames the mesh (`rt_child.001`). Rule: never reuse a part's name as its group leaf (for example group `AST_003/Keys`, part `K01`).
  2. `pivot("base")` survives as the mesh's local origin (child location 0.03, 0.015, 0.02), so local pivots for keys, fans and hinges can be authored in Sculta.
  3. Jolteon DSL needs `ground()` and `hero()` with parentheses.

### Configuration written
- `06_Master_Workstation/01_Layout/scene.json`: units, coordinates, layout presets, CAM_MASTER estimate and landmarks, device dimensions (mm, brief estimates), AST↔registry map, quality profile, reference and output paths.
- `coordinate_system.json` and `Coordinate_System.md`: origin changed to the brief's convention (floor Z=0 below the desk centre, +X right, +Y toward the wall).

### Working commands
- References: `python 09_Automation/03_Asset_Generation/Phase00/ingest_references.py <source_dir>`
- Round trip: `blender -b --factory-startup --python 05_Blender/11_Tests/Phase00_RoundTrip/roundtrip_check.py -- <glb> <out_dir>`
- Environment: `powershell -File production/tools/Check-Env.ps1`

### Unresolved
- Asset IDs for webcam, router and sign (proposed above).
- RAM headroom of about 3 GB free: keep the GUI Blender scene light; run heavy assembly headless with nothing else open.

### Next stage
00.02: match the master camera with real 3D proxies (960×540 preview and overlay).

## 00.02: Match the master camera before adding detail (2026-12-22)

### Method
- Measured device edges on `00_master.webp` against a 5% grid (about ±0.5% reading precision). Every vertical in the reference is vertical, so CAM_MASTER is **level (pitch 0, roll 0)** and frames with **lens shift**, as the brief requires.
- `09_Automation/03_Asset_Generation/Phase00/camera_fit.py` (numpy, Levenberg-Marquardt) fits the camera together with the device placements. Devices keep their physical sizes (brief/estimate). Only devices of unknown size (Codex, mouse, router) get a fitted uniform scale, reported as image-derived and unverified.
- `05_Blender/02_Scripts/Assets/phase00_blockout.py` builds the real 3D proxies, one root per asset (custom properties `mp_ast_id`, `mp_registry_id`), in the master collection hierarchy. The reference is attached **only as a non-rendering camera background**. The script renders the 960×540 Workbench preview and measures projected bounds with Blender's own `world_to_camera_view`, independently of the fit model.

### CAM_MASTER (fitted, not approved)
| | Brief estimate | Fitted |
|---|---|---|
| Location (m) | (0, -2.65, 1.29) | (0.003, -1.198, 1.034) |
| Aim | toward (0, 0.15, 1.07) | level, looking +Y (rotation 90, 0, 0) |
| Lens / sensor | 40 mm / 36 mm | **20.04 mm** / 36 mm, sensor fit horizontal |
| Shift | none | shift_x 0, **shift_y +0.039** |

### Landmarks (Blender projection of the saved scene vs brief): 11/11 within 3%
logo centre 1.73% · Government bounds 0.69% · Products bounds 0.60% · webcam 0.66% · tower bounds 1.37% · router 0.81% · Spark 0.40% · Codex 0.63% · keyboard 0.50% · mouse 0.20% · front desk edge 0.85%.
Fit residuals on the finer targets (panel corners, device boxes, tower corner, wall line): RMS 0.84%, worst Spark box 2.2%, desk/wall line 1.7%.

### Conflicts documented (devices not stretched)
1. **Lens and distance.** With real sizes (keyboard 446 mm vs 32-inch panels) the reference only fits a wide lens close to the desk: about 20 mm at 1.2 m from the desk centre, not 40 mm at 2.65 m. The brief values are kept in `scene.json` as `CAM_MASTER_brief_estimate`.
2. **Desk depth.** Letting the desk depth float gives a 0.68 m desk and a 13.2 mm lens (`camera_fit_free_desk.json`, RMS 0.78%). The brief's 0.95 m desk was kept and held fixed. The desk/wall line then misses by 1.7%. **Owner may choose between the two.**
3. **Mouse.** The reference mouse is about 35% smaller than a full-size MX Master footprint at the fitted depth (fitted 56×82 mm in the free fit, 65×95 mm in the 0.95 m fit). It is kept at the image size for the blockout and flagged for 00.07.
4. **Unknown sizes (image-derived, unverified).** Codex about 119 mm square, router about 131 × 49 × 222 mm, wall sign about 0.66 × 0.44 m. The desk mat back edge is hidden; a 0.40 m depth is assumed.
5. Logo centre 1.7% high/large: the proxy uses 3 blocks for the wordmark; it is refined at 00.03 with real lettering.

### Outputs
- Blender: `06_Master_Workstation/02_Assembly/MW_P00_Blockout_v002.blend` (v001 kept: first build, superseded after the tower-corner landmark was added). Reopened: same 96 objects, 15 asset roots, CAM_MASTER active; both displays share **one panel mesh** (Government rotated 90° about its screen normal, separate screen object).
- Previews (inspected): `06_Master_Workstation/09_Previews/Front/P00-02_blockout_v002.png`, `P00-02_v002_overlay.png`, `P00-02_v002_side_by_side.png`.
- Camera data: `06_Master_Workstation/05_Global_Cameras/CAM_MASTER.json`, `01_Layout/scene.json` (v2), `01_Layout/device_positions.json`, fits `01_Layout/camera_fit_desk095.json` (used) and `camera_fit_free_desk.json` (alternative).
- Report: `06_Master_Workstation/08_Validation/Scale/P00-02_camera_match_v002.json`.

### Fixes made inside the stage
- Vertical lens-shift sign: the fit originally used the opposite convention from Blender (all landmarks were 13% high). It now stores Blender's convention, re-fitted and re-verified.
- Tower orientation: the first fit put the tower at yaw 116° (a slab). A landmark for the corner touchscreen (nearest vertical edge at about 82%) gives yaw 8.6°: side glass face left, corner screen, fan face front, as in the reference.

### Rebuild commands
- `"<blender>\5.3\python\bin\python.exe" 09_Automation/03_Asset_Generation/Phase00/camera_fit.py 06_Master_Workstation/01_Layout/scene.json 06_Master_Workstation/01_Layout/camera_fit_desk095.json --desk-depth 0.95`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_blockout.py -- --fit 06_Master_Workstation/01_Layout/camera_fit_desk095.json --out 06_Master_Workstation/02_Assembly/MW_P00_Blockout_vNNN.blend --preview 06_Master_Workstation/09_Previews/Front/P00-02_blockout_vNNN.png --report 06_Master_Workstation/08_Validation/Scale/P00-02_camera_match_vNNN.json`
- `python 09_Automation/03_Asset_Generation/Phase00/make_overlay.py <00_master.webp> <preview.png> <report.json> 06_Master_Workstation/09_Previews/Front P00-02_vNNN`

### Not done in this stage (by design)
No Rust preview: the blockout is a Blender scene, and the project rule says scenes are not rebuilt for Jolteon, so a Workbench preview was used. No cables (00.09). No lighting or materials (00.10–00.11).

### Next stage
00.03: room, desk and wall sign (replace environment proxies only).

## 00.03: Room, desk and wall sign (2026-12-22)

### What was built (environment proxies only were replaced; devices untouched)
| Brief | Registry | Built with | Key dimensions |
|---|---|---|---|
| AST-012 desk | ENV-001 | Sculta v003 | 2.40 × 0.95 m, 40 mm graphite top at 0.75 m, fine bevels, dark fascia 70 × 18 mm set back 25 mm, concealed frame (legs, rails, crossbars), rear cable slots 320 × 50 mm, monitor-arm clamp zone |
| AST-013 mat | ENV-002 | Sculta v003 + Blender woven normal | 3 mm charcoal, 15 mm corner radius, stitched edge (1.2 mm tube), lies flat with a border around keyboard, Codex and mouse |
| AST-017 cable tray | CON-006 | Sculta v003 | 1.40 × 0.14 × 0.11 m, 5 mm wall, under the rear edge, 15 mm clear of the arm clamp jaw, below the rails |
| AST-015 wall | ENV-005 | Sculta v003 | charcoal centre panel; 90 black slats 27 mm wide × 21 mm deep at 44 mm pitch, instanced (one shared mesh); clear centre between 27.8 % and 72.2 % of the master frame |
| AST-014 sign | ENV-007 (new) | project logo SVG → Blender curves | raised letters 20 mm deep on 10 mm standoffs, white M/tie/n/d, blue horns/PROS; exact tie shape from the vector; rule and tagline THE PROFESSIONAL MINDS as separate editable text (Century Gothic Bold, packed); no backing plate |
| floor | ENV-003 | Sculta v003 | 6 × 4 m |

The logo source is the project vector `F:\3Dassetgenerator\mindpros_web\app\src\assets\mindpros-logo.svg`, copied into `02_Visual_References/01_Art_Direction/Branding/` and the ENV-007 references folder. Lighting is not baked into any texture: materials are flat parameters, plus a procedural woven normal on the mat.

### Verification (30/30 PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-03_environment_v005.json`)
- Proxies replaced for desk, mat, wall and sign; slats share one mesh (90).
- Sign: 12 parts; tagline spelling correct; width 0.591 m against the measured 0.5906 m; font packed; no backing plate; letters 5 mm in front of the panel.
- Wordmark in CAM_MASTER spans 36.85–63.41 % x with its top at 7.49 % (reference 36.87–63.38 %, 7.64 %).
- Monitors clear of the sign: 2D overlap 0 for both; the sign sits 0.231 m above the Products top and 0.058 m above the Government top. Monitor backs are 0.152 m in front of the slats.
- Desk top at 0.750 m; mat bottom at 0.750 m; keyboard, Codex and mouse on the mat; tray clear of the clamp (0.015 m) and below the rails (0.71 m).
- Reopen: 158 objects, roots AST-001..015 and 017 unchanged, no missing files, no temporary validation objects, CAM_MASTER active.
- Visual inspection of the three previews: the front matches the master layout; the oblique shows letter depth and contact shadows, and the tie overlaps the tagline as it does in the reference.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v005.blend` (current). v003 and v004 are kept as superseded runs: v003 had a wrong tagline size, v004 had wrong check bounds.
- Previews in `06_Master_Workstation/09_Previews/Front/`: `P00-03_front_workbench_v005.png`, `P00-03_oblique_sign_slats_eevee_v005.png`, `P00-03_oblique_desk_mat_tray_eevee_v005.png`. The oblique views use a temporary validation light, removed before saving. The `_v001` and `_v004` previews are superseded.
- Rust previews: per-asset Sculta and Jolteon CPU images in each asset's `08_Previews/`, plus the contact sheet `03_Asset_Library/01_Environment/ENV-005_Walls/08_Previews/Contact_Sheets/P00-03_environment_rust_previews.png`.
- Sculta sources, parameters and GLBs in each asset's `02_Sculta/` (v003 current; v001 and the desk v002 superseded); `06_Master_Workstation/01_Layout/environment_params.json`.
- Checkpoint MASTER_WORKSTATION WIP/v003.

### Fixes during the stage
- Reused Sculta material names rendered grey, so full material parameters are now passed on every use (v003).
- The desk rails intersected the crossbars, so the rails were shortened (desk v002).
- Tagline size: the first run measured the extrude depth instead of the cap height (local Y), which produced 29 m text; fixed.
- Check bounds: in Blender 5.3 the evaluated bound_box of curve objects is padded to about ±1 m, so the checks now use original-data bounds, which match the evaluated mesh.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_environment.py --version N [--only ENV-001,...]`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_environment.py -- --base 06_Master_Workstation/02_Assembly/MW_P00_Blockout_v002.blend --out 06_Master_Workstation/02_Assembly/MW_P00_Master_vNNN.blend --glb-version v003 --previews 06_Master_Workstation/09_Previews/Front --report 06_Master_Workstation/08_Validation/Geometry/P00-03_environment_vNNN.json`

### Open items (owner)
- Desk depth 0.95 m (20 mm lens) against 0.68 m (13 mm lens): 0.95 m is still the working assumption.
- The Government monitor top is only 58 mm below the sign. This is clear, but tight if the arm height changes.
- Proposed IDs PER-006 (webcam) and PER-007 (router).

### Next stage
00.04 (done, see below).

## 00.04: Dual monitor assembly (2026-12-22)

### What was built (display and arm proxies only were replaced)
| Brief | Registry | Built with | Notes |
|---|---|---|---|
| Panel model (one, reused) | DSP-001 | Sculta v001 | outer 714 x 408 x 32 mm (estimate), 2 mm silver edge, 5 mm black bezel, separate back shell with VESA 100 recess and 4 holes, rear lighting ring (per-display material, emission-ready), connector pocket with 5 ports, small bottom tab |
| Active display plane | DSP-005 surface | Blender | separate 0.700 x 0.394 m quad per display; `UV_Panel` (physical, exactly 0-1) and `UV_Content` (upright content, 0-1); own material each: `MP_Screen_Products`, `MP_Screen_Government` |
| AST-005 Products, AST-007 Government | DSP-001 / DSP-002 | shared housing mesh data | Government = the same housing objects rotated 90 deg about the screen normal (panel EMPTY `AST_007_Panel`); its bottom tab ends up on the left edge, as in `04_displays` |
| AST-011 dual arm | DSP-003 | Sculta v002 (v001 superseded) | desk clamp (top plate, spine, jaw, screw, rubber pad), base hub, central pole; per side 7 joints: J1 swivel, J2 lift, J3 head level, J4 head swivel, J5 pan, J6 tilt, J7 rotate; gas arm 450 mm, hinge offset 35 mm, head link 120 mm, two cable guides; shoulders stacked 50 mm apart |
| Sockets and anchors | | Blender EMPTYs | per display: `SOCKET_VESA`, `SOCKET_Connectors`, `SOCKET_Top` (webcam); screen anchors `ANCHOR_P04-C05_Screen` (Products) and `ANCHOR_P05-C01_Screen` (Government): X = content right, Z = content up, with content px, size and orientation properties |
| Cable route guides | (for 00.09) | Blender curves | `GUIDE_CableRoute_*` in VALIDATION_HELPERS, not rendered: connector socket -> arm guides -> base -> desk edge -> tray |

Joint angles for each layout are solved, not hand-placed: `09_Automation/03_Asset_Generation/Phase00/build_displays.py` writes `06_Master_Workstation/01_Layout/display_params.json` (fixed link lengths, plate seated on the VESA recess).

### Layout presets (same objects)
- `reference_layout` (active, saved): Government portrait at 18.2 deg yaw, Products landscape (00.02 positions).
- `dual_landscape`: Government landscape, same yaw, tops level with Products, at x -0.754 / y 0.247. It was brought 50 mm forward because the angled landscape panel otherwise swings into its own arm. Both panels stay inside CAM_MASTER (3.96–35.09 % and 35.59–65.01 % x, no overlap), so no alternate camera was needed.
- Test stills of both were rendered, then `reference_layout` was restored; after reopening, the Government transforms match to 5e-7.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-04_displays_v008.json`)
- VESA plates seated on both panels in both layouts (gap 0.0 mm), parallel and rotated with the panel.
- Content upright in both layouts (up . Z = 1.0); test card aspect matches each display within 1.5 % (circle stays round): landscape 1.7778 vs 1.7766, portrait 0.5625 vs 0.5629.
- No intersections: panel vs panel, each arm vs both panels, arm vs arm. Displays and arm are 36 mm clear of the wall slats; panels sit above the desk (Government bottom 50 mm above the top). The sign is clear of both panels in CAM_MASTER.
- Clamp: pad top at 0.710 (desk underside), top plate at 0.750, spine on the back edge at 0.475; the jaw does not penetrate the desk and is clear of the cable tray.
- Housing mesh shared between both displays; screens are separate meshes and materials; active plane 0.700 x 0.394 m; both `UV_Panel` maps exactly 0-1; anchors for P04-C05 and P05-C01 present.
- CAM_MASTER vs brief landmarks: Government 18.75–35.65 % x, 23.46–73.31 % y (max error 0.69 %); Products 35.59–65.01 % x, 34.51–65.05 % y (max error 0.51 %).
- Reopen: 214 objects, roots AST-001..015 and 017 unchanged, no missing files, no validation objects saved, CAM_MASTER active.
- Visual inspection: front, dual-landscape test, rear (wall hidden), clamp detail and front-left oblique views were checked.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v008.blend` (current). Superseded runs v006 (arm collisions, dual overlap) and v007 (Government arm into its landscape panel) are kept.
- Previews in `06_Master_Workstation/09_Previews/Front/`: `P00-04_front_reference_layout_v008.png`, `P00-04_test_dual_landscape_v008.png`, `P00-04_rear_mount_cables_v008.png`, `P00-04_clamp_detail_v008.png`, `P00-04_oblique_front_left_v008.png`. All are Workbench; the rear views hide the wall and sign.
- Sculta sources, parameters, GLBs and Sculta/Jolteon previews are under each asset's `02_Sculta/` and `08_Previews/` (DSP-001 v001, DSP-003 v001 and v002). The Jolteon rear view of DSP-001 is refused by its strict visibility check (the bezel is hidden from behind), so the Blender rear preview is used instead.
- Test cards: `03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures/TEST_screen_grid_{landscape_1024x576,portrait_576x1024}.png` (temporary; no dragon artwork).
- Checkpoint MASTER_WORKSTATION WIP/v004.

### Fixes during the stage
- Sculta comments must use `#`, not `//`.
- The two arms collided at the pole, so I added a 35 mm hinge offset and stacked the shoulders 50 mm apart (arm v002).
- dual_landscape overlapped Products in CAM_MASTER, so the panel is now placed by the projected gap (0.5 % of frame width) as well as a 30 mm physical gap.
- The landscape Government panel swung into its own arm, so it is held 40 mm in front of the arm line.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_displays.py --version N [--only DSP-001,DSP-003] [--params-only]`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_displays.py -- --base 06_Master_Workstation/02_Assembly/MW_P00_Master_v005.blend --out 06_Master_Workstation/02_Assembly/MW_P00_Master_vNNN.blend --glb-version v001 --arm-version v002 --previews 06_Master_Workstation/09_Previews/Front --report 06_Master_Workstation/08_Validation/Geometry/P00-04_displays_vNNN.json`

### Open items (owner)
- Panel and arm dimensions are estimates: there is no manufacturer drawing for the G80SD or for the arm in the project. If exact values matter, supply them.
- In the master image the arm reads as a V of two gas arms rising from the base below the Products screen. Our arms attach at the VESA centres, so most of their length is hidden behind the panels and only the pole and base show below Products.
- The Government bottom edge is 50 mm above the desk and its top is 58 mm below the sign (fit from 00.02).
- Still pending from earlier stages: desk depth (0.95 m), and IDs PER-006 and PER-007.

### Next stage
00.05 (done, see below).

## 00.05: HYTE tower and processor (2026-12-22)

### What was built (tower and CPU proxies only were replaced)
- **AST-002 / CAB-001**, Sculta v004 (v001–v003 superseded). The design is an original HYTE-style case.
  - **Size and placement:** 320 x 476 x 470 mm including front and rear I/O, placed at the 00.02 fit (yaw 8.6 deg).
  - **Orientation:** broad side glass on the -X side (toward the desk centre); corner touchscreen on a 24.7 deg panel at the front-left corner; front fan chamber with three 120 mm intake fans behind the front glass. This matches the right-hand silhouette in `00_master`.
  - **Separate parts:** 4 mm side and front glass (removable covers), steel chassis with plinth, roof and rear panel, solid right panel with vents, roof and bottom dust filters, feet, front I/O (power, USB, LED) and rear I/O, light strips (roof bar, front bar, hex rings around the front fans).
  - **Internals:** 360 radiator with three roof fans. All six fans are instanced frames with separate instanced rotors, each with its origin on the fan axis.
  - **Lightweight motherboard:** PCB, VRM heatsinks, chipset, M.2, PCIe x16 and x4, ATX 24-pin, EPS 8-pin, DIMM slots, two RAM sticks with light bars.
  - **GPU:** vertical, triple-fan (instanced rotors in shroud recesses), with backplate, bracket and riser.
  - **Power compartment:** tray with grommets; PSU behind the tray.
  - **Braided bundles:** 8-strand ATX bundle and 3-strand GPU bundle, using parallel-transport frames and mitred bends.
- **AST-001 / HW-001**, Sculta v001: a separate child assembly parented to the motherboard PCB at the socket.
  - **Package:** socket with lever, substrate, silicon die (14 x 12 mm) in a lid cavity, nickel lid, thermal paste.
  - **Cooler (`AST_001_Cooler`):** copper cold plate, pump with cyan ring light and dark cap, X bracket, fittings, two 12 mm AIO tubes to the radiator tank. The tubes are routed behind the board edge so they clear the fans, heatsinks and RAM.
  - **Logo:** the MindPROS symbol and wordmark from the project vector sit on the pump cap. This replaces the reference's GPU readout.
  - **Diagnostic chip view:** `set_cpu_diagnostic(True, lid=True)` in `phase00_tower.py` hides the cooler, paste and lid.
- **Corner touchscreen:** separate portrait quad, 100 x 350 mm (estimate), `UV_Screen` 0-1.
  - Replaceable original dark-blue operations dashboard, `CAB-001.../06_Textures/AST002_corner_dashboard_360x1260.png`: time tiles, ring gauges, load chart, status rows and dock.
  - No third-party marks; the OneDrive tile and pixel mascot from the reference were not reproduced.
- **Handoff transforms (LCG01–02):** `CPU_ENTRY` (18 mm in front of the pump cap), `CPU_DIE`, `PCB_EXIT` (back of the board), `CASE_EXIT` (outer right panel).
  - Forward = local -Z and up = local +Y (camera convention). In the tower frame, forward = +X: from the window side, through the chip, out of the right panel.
  - Properties on each EMPTY document this; values are recorded in `06_Master_Workstation/01_Layout/tower_params.json`.
- **Not reproduced:** third-party marks (MSI dragon, ASUS/GeForce/PRIME, OneDrive) and the dragon art.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-05_tower_v010.json`)
- Size 320 x 476 x 470 mm; feet on the desk at 0.750. The CPU die is inside this single case (tower frame 0.036, 0.095, 0.345 m). AST-001 is a child of the motherboard, with the package seated on the board (0 mm gap).
- Fans: 6 frames share one mesh and 6 rotors share one mesh; 3 GPU rotors share one mesh. Rotor origins are on the fan axis (max 0.5 mm bbox asymmetry, from the 7 blades). Blades are clear of their frames.
- No intersections between:
  - AIO tubes and fans, GPU, board parts or RAM;
  - GPU and fans or motherboard;
  - cables and GPU, fans, RAM or board parts;
  - cooler and RAM or board parts;
  - tower and the Products monitor or the wall;
  - cable strands (none touch each other).
- Corner screen UV is exactly 0-1, and the dashboard aspect matches (360 x 1260 vs 100 x 350 mm).
- Handoff frames all point along tower +X, in order ENTRY < DIE < PCB_EXIT < CASE_EXIT. The logo sits within the 33 mm cap radius (26.65 mm).
- CAM_MASTER: the tower spans 69.14–96.87 % x and 38.86–83.88 % y (brief 70–96 / 38–86, max error 2.1 %). The corner screen spans 80.3–86.3 % x and 43.3–77.3 % y; measured on the master it is about 78.6–85.4 % and 42–79 %.
- Reopen: 319 objects, roots unchanged, no missing files, no validation objects, cooler visible (diagnostic view off), CAM_MASTER active, handoff frames present.
- Visual inspection of all six previews; the full build reads clearly in CAM_MASTER.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v010.blend` (current). v009 is kept: same geometry, but its EEVEE glass rendered speckled grey.
- Previews in `06_Master_Workstation/09_Previews/Front/`:
  - `P00-05_front_master_workbench_v010.png`, `P00-05_front_master_eevee_v010.png` (assembled case in CAM_MASTER);
  - `P00-05_tower_oblique_eevee_v010.png`;
  - `P00-05_side_inspection_glass_hidden_v010.png` (monitors, arm and Spark also hidden);
  - `P00-05_cpu_macro_v010.png`;
  - `P00-05_cpu_macro_diagnostic_v010.png` (cooler, paste and lid hidden).
  - EEVEE stills use temporary validation lights, removed before saving; no production lighting yet.
- Glass: physical transmission 1.0, roughness 0.04, specular 0.35, dithered with ray-traced refraction. This was chosen over two alpha variants in a three-way test in the scratchpad.
- Sculta sources, parameters, GLBs and previews in each asset's `02_Sculta/` and `08_Previews/`. The Jolteon strict check fails on the closed case, because interior parts are occluded by design; the HW-001 Jolteon preview passes.

### Fixes during the stage
- **Bundle strands crossed at bends:** frames are now parallel-transported with mitred joints.
- **Fan blades detached from hubs:** the blades now overlap the hub.
- **RAM clashed with the roof fans and radiator:** the roof stack moved 10 mm toward the glass.
- **Small contacts:** side glass vs screen panel, roof filter, VRM heatsinks, I/O, bottom filter vs feet.
- **The riser crossed the x4 slot:** the riser was moved.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_tower.py --version N [--only CAB-001,HW-001] [--params-only]`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_tower.py -- --base 06_Master_Workstation/02_Assembly/MW_P00_Master_v008.blend --out 06_Master_Workstation/02_Assembly/MW_P00_Master_vNNN.blend --cab-version v004 --cpu-version v001 --previews 06_Master_Workstation/09_Previews/Front --report 06_Master_Workstation/08_Validation/Geometry/P00-05_tower_vNNN.json`

### Open items (owner)
- The internal layout and screen size are estimates from `01_pc.png`; there is no HYTE drawing in the project.
- The motherboard and GPU are generic, with no brands.
- The corner dashboard is a replaceable placeholder; production content will be set per component.

### Next stage
00.06: Codex Micro and DGX Spark, after owner go-ahead.

## 00.06: Codex Micro and DGX Spark (2026-12-22)

### What was built (Codex and Spark proxies only were replaced)
- **AST-003 / DEV-001 Codex Micro**, Sculta v007 (v001–v006 superseded), 121.9 x 121.9 x 33.05 mm. Layout measured on `02_codex.webp`.
  - Parts: translucent mint base (shell), rubber feet, white top plate with 4 hex screws, status LEDs, ringed sensor well; internal controller board and USB-C connector (rear, +Y).
  - 12 keys, each with a stable ID (`K_R1C2` … `K_R4C4`): keycap, switch housing and stem. Caps are instanced per kind (frosted, white, 2u). Each stem is parented to its cap. Press axis local -Z, 2 mm travel without collision.
  - Dial `KNOB_R1C1` (origin on its rotation axis) and joystick `JOY_R1C4` (origin at the tilt pivot).
  - Capability keys (provisional, owner may move them): `K_R3C1` = CAP_AI_SERVICES, `K_R3C2` = CAP_IT_STAFFING; `K_R3C3`, `K_R3C4`, `K_R4C23`, `K_R4C4` configurable (CAP_3…CAP_6).
  - Printed text and branding from the reference not reproduced.
- **AST-004 / DEV-002 DGX Spark**, Sculta v007, 150 x 150 x 50.5 mm. Grille end faces the user (-Y), I/O at the rear (+Y).
  - Champagne-gold chassis; **removable top cover** (`AST_004_cover`, separate from the body); front grille with two rounded recess slots; rear panel with USB-C, LAN, two QSFP, HDMI and power button (all conceptual); feet.
  - Conceptual internals (board, SoC, heatsink, I/O block) marked `mp_conceptual`.
  - Reserved volumes (hidden, non-rendering): `RESERVE_P07-C02_Technology_Perspectives` and `RESERVE_P11_AI_Services`, above the heatsink and below the cover.
  - No NVIDIA badge. Grille perforation is left to the 00.10 material pass (procedural mask, not geometry).
- **Anchors** (camera convention: forward local -Z, up local +Y), in `CONNECTION_ANCHORS`:
  - `CODEX_OVERVIEW` (160 mm above the Codex), `CODEX_AI` and `CODEX_STAFF` (on top of K_R3C1 and K_R3C2), `STAFF_ENTRY` (inside the Codex at board level): all look down.
  - `CODEX_USB` and `SPARK_IO`: point outward (+Y).
  - `INSIGHTS_HUB` and `AI_ENTRY`: inside the Spark at the two reserve centres; look down.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-06_devices_v012.json`)
- Sizes within tolerance; Codex on the mat (z 0.753), Spark on the desk (z 0.750).
- 12 keys/switches/stems, 6 capability keys (2 assigned); 3 keycap meshes; every key presses 2 mm without collision; caps do not touch.
- No intersections: Codex vs keyboard and Government monitor; Spark vs Products monitor, arm and tower; Spark cover vs internals.
- CAM_MASTER: Codex and Spark tops unobstructed (3 rays each). Codex spans 25.9–35.4 % x, 81.4–87.8 % y; Spark 60.4–67.9 % x, 72.6–78.0 % y.
  - One check was re-run read-only on the saved v012 (`phase00_recheck.py`): the first ray stopped 10 mm past its target and reported "no hit" between two keys. With the ray extended it passes. The original result is kept in the report.
- Anchors inside their devices, on their keys (0 mm xy offset), with the stated directions.
- Reopen: 402 objects, 16 roots, no missing files, no validation objects, CAM_MASTER active, all 8 anchors present.
- Visual inspection: Codex top and desk views, Spark front, rear and open-cover views, CAM_MASTER Workbench. EEVEE validation lighting was dim; a camera-following fill was added for later stages.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v012.blend` (current). v011 is superseded (two failed checks: Spark ports protruded 1.35 mm; cover split at 14 mm touched the grille).
- Previews `06_Master_Workstation/09_Previews/Front/P00-06_*_v012.png`: front_master_workbench, codex_top_eevee, codex_desk_height_eevee, spark_desk_height_eevee, spark_rear_io_eevee, spark_cover_removed_eevee.
- Parameters `06_Master_Workstation/01_Layout/devices_params.json`.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_devices.py --only DEV-001,DEV-002 --version N`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_devices.py -- --stage 06 --base …v010.blend --out …vNNN.blend --versions DEV-001=v007,DEV-002=v007 --previews 06_Master_Workstation/09_Previews/Front --report …/P00-06_devices_vNNN.json`

### Open items (owner)
- Codex size is the 00.02 fit, not a product drawing; Spark ports and internals are conceptual.
- Which Codex keys carry AI Services and IT Staffing is a provisional choice.
## 00.07: Keyboard and mouse (2026-12-22)

### What was built (keyboard and mouse proxies only were replaced)
- **AST-006 / PER-001 keyboard** (Q6 Max style), Sculta v003 (v001–v002 superseded), 446 x 137 x 34.2 mm.
  - Layout traced row by row from `05_keyboard.webp` in keyboard units (1 u = 19.05 mm): 108 keys (main 15 u, nav 3 u, numpad 4 u with 2 u tall + and enter), plus the rotary knob. Key data, legends and positions: `06_Master_Workstation/01_Layout/input_params.json`.
  - Carbon-black case; white, dark and teal (esc, enter) caps.
  - Separate plate, PCB (with controller and radio chips), switch housings and stems, simplified stabilisers under every key of 2 u or more, knob with shaft, feet. The deck is tilted 2 deg (estimate).
  - Keycaps reuse one mesh per row/size/colour class (16 meshes) with an independent transform per key; each key has its ID (`AST_006_Keycap_<ID>`), its stem as a child, and its own legend object (`AST_006_Legend_<ID>`, 107 legends; the space bar has none).
  - **Client showcase map:** 43 distinct 1 u keys (A–Z, 0–9, - = [ ] ; ' ,) reserved as `CLIENT_01…43` in `06_Master_Workstation/01_Layout/keyboard_client_map.json`. All PROVISIONAL with no client assigned; ordinary legends stay in the master.
- **AST-010 / PER-002 mouse** (MX Master style, graphite), Sculta v005 (v001–v004 superseded), 64.6 x 95.0 x 38.0 mm (00.02 fit).
  - Asymmetric shell lofted from an outline traced on `08_mouse_alt.webp`, thumb shelf, separate left/right buttons (origins on the rear hinge edge), metallic main wheel and thumb wheel (origins on their axes), side buttons, sole. No logo.
- **Exposure mechanism (one for all devices):** each root lists its layers from the outside in (`mp_expose_layers`); `set_exposure(root, n)` in `phase00_devices.py` hides the first n, and 0 restores. Keyboard: keycaps, knob, switches, stabilisers, plate. Spark: cover. Codex: keycaps, controls, plate, switches.
- **Anchors:** `KEYBOARD_WIDE` (front-high, whole keyboard), `KEY_FIELD` (alphanumeric field), `PCB_MACRO` (between plate and PCB at the controller; use exposure level 5), `NUMPAD_STATS` (number pad). Camera convention, each aimed at its target.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-07_input_v014.json`)
- Sizes; keyboard and mouse on the mat (z 0.753).
- 108 keys, each with exactly one cap, switch and stem (matched within 0.008 mm).
- Replacing K_G's legend text and material left K_F, K_H, K_T, K_B, K_Y and K_V unchanged (text, material, transform, cap mesh); restored afterwards.
- Every key presses 3.5 mm without collision and returns to rest; no keycaps touch.
- Mouse sits 77.5 mm right of the keyboard. No intersections: keyboard vs Codex, mouse, Products monitor.
- Exposure mechanism tested on keyboard, Spark and Codex (full exposure leaves only the inner parts; level 0 restores).
- CAM_MASTER: keyboard and mouse unobstructed (5 rays). Keyboard spans 35.9–63.9 % x, 81.0–88.2 % y; mouse 66.9–72.7 % x, 81.5–88.1 % y.
- Reopen: 868 objects, roots unchanged, no missing files, no validation objects, nothing left hidden.
- Visually inspected: overhead input view, key/switch/wheel close-up (one key hidden to show its switch), exposed PCB. The overhead and PCB views are over-exposed by the temporary validation fill (reduced for later stages).

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v014.blend` (current). v013 superseded (keys of 2 u or more hit their stabilisers when pressed; mouse 3 mm short after smoothing).
- Previews `06_Master_Workstation/09_Previews/Front/P00-07_*_v014.png`: front_master_workbench, input_overhead_eevee, key_switch_wheel_macro_eevee, keyboard_pcb_exposed_eevee.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_input.py --version N [--only PER-001,PER-002]`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_devices.py -- --stage 07 --base …v012.blend --out …vNNN.blend --versions PER-001=v003,PER-002=v005 --previews 06_Master_Workstation/09_Previews/Front --report …/P00-07_input_vNNN.json`

### Open items (owner)
- Mouse size is the camera fit; a real MX Master 4 is larger (about 128 mm long). Keep the fit, or scale to the product?
- Keyboard heights and the 2 deg tilt are estimates. F-row icon legends are simplified to text (F1…F12, snap, mic, light; o ^ [] x on the macro keys).
- The mouse sole edge shows below the smoothed shell in close-ups (cosmetic; scheduled as the 00.12 rebuild test).

## 00.08: Webcam and router (2026-12-22)

### What was built (webcam and router proxies only were replaced)
- Sources are under `03_Asset_Library/06_Peripherals/_Proposed/` (AST-008_Webcam, AST-009_Router) because the registry IDs PER-006 and PER-007 are still proposals awaiting the owner. Parameters: `06_Master_Workstation/01_Layout/periph_params.json`.
- **AST-008 webcam** (WB7022 style), Sculta v003 (v001–v002 superseded). Body from the 00.02 fit (diameter 63.8 x 76.6 mm; a real WB7022 is slimmer).
  - Separate parts: anodised cylindrical shell with front recess and optical bore, gloss face ring, outer and inner retaining rings, optical barrel, lens glass (subtle optical material), black aperture, white indicator, neck.
  - **Hinged clip** measured against the built monitor: top plate seated on the 12 mm housing edge, front lip, two hinge knuckles; rear leg with its own knuckle (origin on the hinge axis).
  - The root is parented to `AST_005_Panel` (Products display housing), centred on the monitor (0.0 mm x offset).
  - Anchors on the optical axis, forward +Y (into the lens): `PEOPLE_ENTRY` (250 mm in front), `LENS_FRONT`, `LENS_AXIS` (sensor plane).
- **AST-009 router**, Sculta v005 (v001–v004 superseded), 131.3 x 221.5 mm (fit).
  - Upright white panel leaning back 6 deg, inset face, subtle raised concentric markings (original arrangement), white LED, front stand with the panel slot, rear kickstand, rear cable port. The third-party mark is not reproduced.
  - **Editable model-name field** `AST_009_Model_Name` (Blender text, value UNVERIFIED, hidden from render until the owner confirms the model).
  - Anchors `ROUTER_IN` (rear port, outward +Y) and `GLOBAL_EXIT` (top, forward +Z). Satellite and global network are left for LCG09.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-08_periph_v016.json`)
- Webcam: no penetration of the Products monitor (resting contact allowed, tested with a 0.1 mm lift); clip plate seated on the edge (3 rays, 0.0 mm); centred; moving the Products assembly carries the webcam and clip exactly, then restored; the clip leg swings 8 deg toward the monitor without collision; the 3 anchors are on one axis.
- Router: size; on the desk at 0.750; no intersection with the Government monitor, desk or wall; CAM_MASTER gap to the Government display 1.7 % of the frame width.
- CAM_MASTER silhouettes vs the fitted proxies: webcam 0.04 % max deviation, router 0.28 %. Lens and router face unobstructed.
- Reopen: 899 objects, 16 roots, no missing files, nothing left hidden.
- Visually inspected: webcam side (clip on the edge, leg clear behind, no floating parts), lens close-up, router front.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v016.blend` (current). v015 superseded: the router lost 3 mm of height to edge rounding, and the webcam checks counted its own parts as monitor parts after parenting.
- Previews `06_Master_Workstation/09_Previews/Front/P00-08_*_v016.png`: front_master_workbench, webcam_side_eevee, webcam_front_eevee, webcam_lens_macro_eevee, router_front_eevee, router_side_eevee, router_face_macro_eevee.

### Commands
- `python 09_Automation/03_Asset_Generation/Phase00/build_periph.py --version N [--only AST-008,AST-009]`
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_devices.py -- --stage 08 --base …v014.blend --out …vNNN.blend --versions AST-008=v003,AST-009=v005 --previews 06_Master_Workstation/09_Previews/Front --report …/P00-08_periph_vNNN.json`

### Open items (owner)
- Registry IDs PER-006 (webcam) and PER-007 (router), and the router model name.
- Webcam body size follows the camera fit, not the product.

## 00.09: Signal paths and physical cables (2026-12-22)

### What was built
- **Physical layer** (root `AST_016_Cables`, anchors CON-001..005), 10 cables C01–C10 with plug boots, each ending exactly on a named port:
  - C01 USB-C Codex -> Spark; C02 Ethernet Spark -> router; C03 Ethernet tower -> router; C04/C05 DisplayPort tower GPU -> Products / Government (along each arm); C06 USB webcam -> tower; C07–C10 power Spark / Products / Government / PSU -> strip.
  - Every cable runs over the desk's rear edge with a 28 mm+ drape, down into its own lane in the AST-017 tray, and back out. No cable crosses the foreground in front of the Codex.
  - **PROVISIONAL_POWER_STRIP** (4 sockets) in the tray: no strip exists in the references, so this is an owner decision.
  - Keyboard and mouse are treated as **wireless (PROVISIONAL)**: the reference shows no cable, and a wired run would cross the foreground.
  - Router rebuilt as AST-009 **v006** (two LAN ports at ROUTER_IN ±7 mm); everything else is unchanged.
  - Map: `06_Master_Workstation/03_Connectivity/physical_cable_map.json` (ports, kinds, radii, lengths 0.92–2.96 m).
- **Navigation layer** (no geometry in renders): `ROUTE_GUIDES` (hidden, non-rendering) with 10 reusable guides; aliases `GOVERNMENT_SCREEN` and `PRODUCTS_AI`; `FRAMING_S04_CONTROL_DECK`.
  - Routes S01–S07 as in the brief: 5 cross-device and 2 internal; 2 P10 entries converge on STAFF_ENTRY and 3 P11 entries on AI_ENTRY. The Codex–Spark guide is reused by S02 (forward) and by S03 and S04 (reverse).
  - Manifest: `06_Master_Workstation/03_Connectivity/signal_manifest.json`.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-09_signals_v018.json`)
- Physical:
  - endpoints on ports (< 0.5 mm);
  - every cable passes through the tray;
  - minimum bend radius 12.8 mm on every cable (limit 12 mm);
  - no contact with devices, desk, tray or wall;
  - plug boots clear except their own device;
  - no cable passes through another;
  - foreground is clean.
- Navigation:
  - exactly S01–S07;
  - all anchors resolve (0.0 mm gaps);
  - route types and entry convergence as specified;
  - no duplicate entry rooms;
  - S04 framing holds the whole deck at 35 mm (12.7–88.2 % x, 42.3–63.4 % y);
  - guides hidden.
- Reopen: 968 objects, 17 roots, no missing files, no temporary objects, CAM_MASTER active.
- Visually inspected: front master (no cables visible in the hero view), rear drape, debug route colours, tray cutaway.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v018.blend` (current). v017 superseded (first routing failed collision, bend, crossing and framing checks).
- Previews in `06_Master_Workstation/09_Previews/Front/` (all `_v018.png`):
  - `P00-09_front_master_workbench`
  - `rear_cables_eevee`
  - `tray_underside_eevee` (cutaway with the desk top hidden for that render only; re-rendered from the saved file, which was not resaved)
  - `debug_routes`

### Commands
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_signals.py -- --stage 09 --base …v016.blend --out …vNNN.blend --versions AST-009=v006 --previews 06_Master_Workstation/09_Previews/Front --report …/P00-09_signals_vNNN.json` (set `MP_DRY=1` for a diagnostic dry run).

### Open items (owner)
- The provisional power strip, and wireless keyboard and mouse.
- Cable colours: white for data to the white devices, black otherwise.

## 00.10: Assemble the master Blender scene (2026-12-22)

### What was done (no geometry or transforms changed)
- **Organisation.** One root per asset (17). Router and webcam moved under `07_PERIPHERALS/ROUTER` and `07_PERIPHERALS/WEBCAM`; the empty import collection `mindpros-logo.svg` was removed. Every object lives in exactly one collection: environment, devices, physical cables, lights, cameras, route guides and diagnostics.
  - One PC tower; AST-001 sits inside AST-002; both displays share one panel model.
  - Record: `06_Master_Workstation/01_Layout/scene_organisation.json`.
- **Shared material library.** `04_Material_Library/MP_Material_Library_v002.blend` (manifest `.json`, contact sheet `04_Material_Library/11_Material_Previews/MP_Material_Library_v002_sheet.png`), built by `05_Blender/02_Scripts/Materials/mp_material_library.py`.
  - 13 procedural materials: matte graphite, black anodized metal, champagne gold, brushed silver, white polymer, textured PBT, braided cable, woven textile, tempered glass, optical glass, LED, emissive screen, and the Spark grille with the `MPL_Perforation_Mask` node group. There are no external textures.
  - v001 is kept but superseded; v002 lowers textile sheen.
  - The master **links** the library by relative path. 11 duplicate or same-family local materials were remapped to 9 library materials (for example, two anodized blacks and two braided cables became one each; the Spark grille is now perforated). The other 85 local materials keep their per-asset tuning and are tagged with their library family.
  - Record: `06_Master_Workstation/01_Layout/material_map.json`.
  - Bevel nodes are included for Cycles (L06). EEVEE uses the Sculta geometric bevels.
- **Replaceable original screen content** (no text, logos, credentials or numerical claims):
  - Government: `SCR_Government_Overview_v001_576x1024.png`, a restrained blue map with a network and infrastructure tiles.
  - Products: `SCR_Products_Software_v001_1024x576.png`, with five software previews (analytics, AI assistant, code editor, project board, staffing).
  - Both are in `03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures/`.
  - The tower dashboard from 00.05 is kept. The 00.04 test cards stay on disk.
  - Manifest: `06_Master_Workstation/01_Layout/screen_content.json`.
- **Visibility presets** (`05_Blender/02_Scripts/Core/visibility_presets.py`; definitions in the scene and in `06_Master_Workstation/01_Layout/visibility_presets.json`):
  - `full`: the saved state.
  - `preview`: hides 149 unseen objects (key switches, stabilizers, keyboard PCB, Codex switches and internals, Spark internals, CPU under the cooler).
  - `detail:<root>`: only the inspected device shows its hidden parts.
  - Presets change visibility only.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-10_consolidate_v020.json`)
- A second assembly run gives identical counts, IDs, material assignments, cameras, sockets and collections. No transform changed.
- One collection per object; 17 IDs, each once; shared panel model.
- Library: linked by a relative path that resolves; remapped materials are gone and their targets are used; no empty material slots.
- Closed meshes face outward (23 checked); no zero or mirrored scale.
- Screen UVs: up = world up, right = +x. Content sizes match the screen aspects.
- The reference image is comparison only.
- Presets: preview, detail and full behave as specified, with transforms fixed. The preview preset changes 0.066 % of CAM_MASTER pixels.
- Reopen: 968 objects, 17 roots. A test copy was closed and reopened: library and textures resolve, all paths are relative, and the copy was deleted afterwards.
- Visually inspected: front master, screens, Spark grille macro, keycap macro.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v020.blend` (current). v019 superseded: two screen textures were stored with absolute paths, and library v001 had high textile sheen.
- Previews in `06_Master_Workstation/09_Previews/Front/` (all `_v020.png`): `P00-10_front_master_eevee`, `screens_eevee`, `spark_grille_macro_eevee`, `keycaps_macro_eevee`.

### Commands
- Library: `blender -b --factory-startup --python 05_Blender/02_Scripts/Materials/mp_material_library.py -- --out 04_Material_Library/MP_Material_Library_vNNN.blend --sheet 04_Material_Library/11_Material_Previews/MP_Material_Library_vNNN_sheet.png`
- Stage: `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_consolidate.py -- --stage 10 --base …v018.blend --out …vNNN.blend --previews 06_Master_Workstation/09_Previews/Front --report …/P00-10_consolidate_vNNN.json`

### Carried to 00.11
- Screen reflectance: the screens read milky under the temporary validation lights. Tune them against the real light rig.
- Desk mat tone under the key light.

## 00.11: Light, compare and correct (2026-12-22)

### What was done
- **Light rig** (`10_GLOBAL_LIGHTING`, every light named; energies in the report). The world is near black (0.002). Colour: AgX, look None, exposure 0 (as `render_profiles.json`).
  - `LIGHTS_KEY_FILL`:
    - `LGT_Key_Soft`: 1.8 x 1.2 m area above camera left, 90 W, 50 deg spread.
    - `LGT_Fill_Right`: 16 W.
  - `LIGHTS_ACCENT`:
    - `LGT_Rim_Blue_PC`: above and behind the tower, 45 W. Transmission is off, so it never shows through the glass (the first dry run blew out the front glass).
    - `LGT_Slat_Graze_L` and `_R`: thin lights grazing down the slat fields.
    - `LGT_Logo_Halo`: between the sign and the wall, facing the wall, no specular.
  - `LIGHTS_SCREEN_SPILL`: `LGT_Screen_Spill_Products` and `_Government`, diffuse only, coloured from the average of the screen content.
  - Screen surfaces: roughness 0.3, specular 0.15.
- **CAM_MASTER:** framing unchanged, depth of field off (every device sharp), active, `reference_layout`.
- **Inspection cameras** (static, `11_GLOBAL_CAMERAS/INSPECTION`; transforms in `06_Master_Workstation/05_Global_Cameras/CAM_INSPECT_*.json`): PC_Internals, Keyboard_Keypad, DGX_Spark, Webcam, Router, Rear_Cables, Overhead.

### Verification (all PASS; report `06_Master_Workstation/08_Validation/Geometry/P00-11_lighting_v021.json`)
- Each inspection camera hits its target, frames it, is saved and is not animated. Lights are grouped and not animated.
- Screens light the scene with 0 % clipped pixels (whole frame and each screen).
- Geometry comparison against the brief, separate from screen content, in `06_Master_Workstation/08_Validation/Scale/P00-11_camera_match_v021.json`. Error as a share of the frame:

  | Landmark | Error |
  |---|---|
  | Logo | 0.76 % |
  | Government monitor | 0.69 % |
  | Products monitor | 0.51 % |
  | Webcam | 2.42 % |
  | Tower | 2.12 % |
  | Router | 0.95 % |
  | Spark | 0.32 % |
  | Codex | 0.63 % |
  | Keyboard | 0.59 % |
  | Mouse | 0.20 % |
  | Desk edge | 0.85 % |

  The first run measured meshes only and missed the sign letters, which are curves. It was re-checked read-only on the saved file, and the superseded value is kept in the report.
- Reopen: 983 objects, 17 roots, nothing hidden from render.
- Visual inspection of the 1920 still:
  - The logo is readable with a soft halo; the slats graze.
  - Monitors are aligned, and device scale matches the overlay.
  - Panel clearance is fine, and the tower glass reflects without blowing out.
  - Keyboard legends are legible in the keycap macro.
  - Devices sit on the desk; the front crop matches the reference; shadows keep detail.
  - The visible Codex and router cables correspond to the cables in the reference.
  - The reference's dragon artwork is not reproduced; the screens carry the original content.

### Outputs
- `06_Master_Workstation/02_Assembly/MW_P00_Master_v021.blend` (current).
- Stills in `06_Master_Workstation/09_Previews/Front/`:
  - `P00-11_master_still_1920x1080_v021.png`: EEVEE, 1920x1080, 64 samples, 7.5 s on the RTX 4050.
  - `P00-11_master_960x540_v021.png`
  - `P00-11_compare_v021_side_by_side.png` and `P00-11_compare_v021_overlay.png`
  - `P00-11_inspect_{pc_internals,keyboard_keypad,dgx_spark,webcam,router,rear_cables,overhead}_v021.png`

### Commands
- `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_lighting.py -- --stage 11 --base …v020.blend --out …vNNN.blend --previews 06_Master_Workstation/09_Previews/Front --report …/P00-11_lighting_vNNN.json` (`MP_DRY=1` renders one 960x540 still and exits)
- `python 09_Automation/03_Asset_Generation/Phase00/make_overlay.py 02_Visual_References/02_Workstation/Phase00_References/00_master.webp <960 still> <camera_match json> 06_Master_Workstation/09_Previews/Front P00-11_compare_vNNN`

### Open (owner, creative)
- Overall exposure is slightly brighter than the reference on the wall and mat; this is easy to lower via `RIG` in the script.

## 00.12: Verify, checkpoint and hand off (2026-12-22)

### Correction before validation
- `MW_P00_Master_v022.blend`: the sign tagline was a live text object using `C:/Windows/Fonts/GOTHICB.TTF`, an absolute system-font dependency. It was converted to curve outlines in place (same name, transform and material; text kept in `mp_text`). The CAM_MASTER picture is unchanged (0 % pixels differ).
  - Report: `06_Master_Workstation/08_Validation/Geometry/P00-12_finalize_v022.json`.
- `phase00_devices.finish_mouse()`: the mouse pivot step of 00.07 was moved into a function so that a rebuild replays it exactly. Stage 07 calls the same code.

### Validation: fresh Blender process, read-only on the master (`06_Master_Workstation/08_Validation/P00-12_phase00_validation_v022.json`)
Tests that change the scene ran on a disposable copy, which was deleted. The master's SHA-256 (`ba648817a200538a…`) is identical before and after.

| # | Requirement | Result | Evidence |
|---|---|---|---|
| 1 | 17 IDs on their roots; AST-001 in AST-002; one shared panel model | PASS | each ID exactly once; parent chain; 6/6 panel meshes shared |
| 2 | camera, 16:9, layout, desk, orientation, logo | PASS | CAM_MASTER = fitted record; 960x540; reference_layout; desk 2.40 x 0.95 m, top 0.75; logo reads L to R; all 11 landmarks within 3 % |
| 3 | both layouts without clipping or stretched UVs; reference restored | PASS | dual_landscape and reference_layout: panels clear, in frame, UV aspect error < 1.5 %, VESA seated; transform drift 0 after restore |
| 4 | dependencies | PASS | 5 external files, all relative, inside the project: material library v002, 3 screen textures and the reference image (comparison only) |
| 5 | fan, key, knob, display swap, cooler (disposable copy) | PASS | fan centroid shift 0.127 mm; key 2.000 mm along Codex -Z with its stem; knob 0.055 mm; Products swapped and Government untouched; cooler only |
| 6 | 7 routes (5 cross-device, 2 internal), 2 into P10, 3 into P11, no helpers in render | PASS | manifest and scene anchors; CAM_MASTER render identical with all helpers forced hidden |
| 7 | cables, arm articulation, floating objects, intersections | PASS | 10 cables join their plug boots and the boots sit on the ports (< 0.5 mm); J1 pivots in place carrying all segments; VESA plates seated; no floating object (ray-cast support, -0.05 to +0.05 mm); no unintended intersections (intentional mating listed); resting assets clear after a 1 mm lift |
| 8 | reopen, still, roots and targets, performance | PASS | `09_Previews/Front/P00-12_reopen_still_eevee_960x540_v022.png` in 1.04 s; 17 roots; entry targets present |
| 9 | rebuild one component | PASS | mouse rebuilt from `PER-002_v005.glb` plus `finish_mouse`: same parts, positions and materials; 976 unrelated objects unchanged |

Performance: file 1.42 MB, opens in 0.16 s, 983 objects (689 meshes, 215 mesh datablocks), 82,378 triangles, 94 materials. The 1920x1080 EEVEE still took 7.5 s (00.11). VRAM and RAM peaks are not available from Python and were not logged.

The validator itself was corrected twice during the run. Both were measurement errors, not scene faults: cable ends are now measured to the plug boot rather than the port, and floating supports are found by ray cast rather than the mat's bounding box, which includes the stitching.

### Status
**READY FOR REVIEW.** Nothing is approved. On owner approval, preserve `MW_P00_Master_v022.blend` and checkpoint WIP/v012 as the Phase 00 baseline.

### Handoff: current files
- **Master:** `06_Master_Workstation/02_Assembly/MW_P00_Master_v022.blend`. Superseded masters (v001–v021) are kept.
- **Material library:** `04_Material_Library/MP_Material_Library_v002.blend` (and `.json`).
- **Screen textures:** `03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures/SCR_*_v001_*.png` and `03_Asset_Library/02_PC_Cabinet/CAB-001_HYTE_Y70_Touch_Infinite/06_Textures/AST002_corner_dashboard_360x1260.png`.
- **Source geometry:** Sculta GLBs under each asset's `02_Sculta/Exports/`.
- **Configuration:** `06_Master_Workstation/01_Layout/*.json`:
  - scene, display, environment, devices, input, peripherals and tower params;
  - `material_map`, `screen_content`, `visibility_presets`, `scene_organisation`.
- **Manifests:** `06_Master_Workstation/03_Connectivity/physical_cable_map.json` and `signal_manifest.json`.
- **Cameras:** `06_Master_Workstation/05_Global_Cameras/CAM_MASTER.json` and `CAM_INSPECT_*.json`.
- **Validation:** `06_Master_Workstation/08_Validation/` (Geometry, Scale, P00-12).
- **Stills and comparison:** `06_Master_Workstation/09_Previews/Front/P00-11_*`, `P00-12_*`.
- **Checkpoints:** `06_Master_Workstation/10_Checkpoints/WIP/v001–v012`.

### Handoff: rebuild commands (each stage refuses to overwrite its output)
- 00.06–00.08: `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_devices.py -- --stage 06|07|08 …`
- 00.09: `… phase00_signals.py -- --stage 09 --base …v016.blend --out …vNNN.blend --versions AST-009=v006 …`
- 00.10: `… phase00_consolidate.py -- --stage 10 --base …v018.blend …`; library: `… Materials/mp_material_library.py -- --out 04_Material_Library/MP_Material_Library_vNNN.blend --sheet …`
- 00.11: `… phase00_lighting.py -- --stage 11 --base …v020.blend …`; then `python 09_Automation/03_Asset_Generation/Phase00/make_overlay.py …`
- 00.12: `… phase00_finalize.py -- --stage 12 --base …v021.blend --out …vNNN.blend …`; validate: `blender -b --factory-startup --python 05_Blender/02_Scripts/Assets/phase00_validate.py -- --master <blend> --report <json> --previews 06_Master_Workstation/09_Previews/Front`
- Single read-only re-check: `blender -b <blend> --python 05_Blender/02_Scripts/Assets/phase00_recheck.py -- --check codex_rays|landmarks_11 --report <json>`

### Assumptions (not verified against real products)
- Codex, mouse (64.6 x 95 x 38 mm; the real product is about 128 mm long), webcam and router sizes follow the camera fit.
- Router model unverified (name field hidden).
- Desk depth 0.95 m.
- Keyboard and mouse wireless.
- Provisional 4-socket power strip in the tray.
- 43-key client map provisional.
- Capability keys K_R3C1 = AI Services and K_R3C2 = IT Staffing.
- PER-006 and PER-007 IDs proposed.
- Cables are fitted to reference_layout only.
- Display roots follow the arm through the layout preset, not by parenting; LCG animation needs a constraint.

### Owner decisions open
- Approval of Phase 00.
- Desk depth (0.95 vs 0.68).
- PER-006 and PER-007 IDs.
- Router model name.
- Estimated device sizes.
- Arm look.
- Capability key assignment.
- Wireless input.
- Provisional power strip.
- Client key map.
- Overall exposure (slightly brighter than the reference).

## PC refinement (look match step 3, v027 to v029)
- Stage 1: size confirmed on the HYTE page (320 x 470 x 470 mm); defect list in CAB-001 `12_Logs`.
- Stage 2 (v027): pump HW-008 v001 and graphics card HW-003 v001 built in Sculta; roof fans 21 mm higher with the radiator in the roof frame; tubes from the top of the pump; MOSFETs, CMOS battery, printed markings, M.2 screws; three-layer light strips.
- Stage 3 (v028): thin-pane glass (IOR 1.5, coated), deeper blacks, cyan-blue light on the PC parts only, neutral light on the graphics card.
- Stage 4 (v029): overlaps removed (CPU power cable, memory, tube), final balance.
- Tools: Sculta, Blender. Not used: Jolteon, Hullyeah, BoneDry. All three versions: READY FOR REVIEW. Nothing approved.
- Open: the reference board sits lower; `--board-drop 48` shows it but moves the CPU anchors, so it is a study only.
- Stage 4, second pass (v030): deeper blacks behind the parts, bluer light, richer strips. READY FOR REVIEW. Nothing approved.

## PC pass 02 (owner request, 2026-12-22)
- Stage 1: camera solved from `01_pc.png`, measurement table in CAB-001 `12_Logs`.
- Stages 2 and 3 (v031): new 45.8 deg front corner, base, roof edge, feet, tray, rear grille; board group and the four signal anchors 71 mm lower; pump HW-008 v002 and GPU HW-003 v002 (Sculta). Validator: 1 failure (absolute texture path).
- Stage 4 (v031 and v032): corner screen artwork by `phase00_corner_screen_art.py`, light and colours, path and small contacts fixed. READY FOR REVIEW.
- Stage 5 (v033): positions measured again, cooler display corrected. READY FOR REVIEW. Nothing approved.
- v034 (owner request): memory, slots and latches rebuilt from Sculta (HW-004 v001), light bars measured from the photo, GPU cable slightly lower so the slots stay visible. READY FOR REVIEW. Nothing approved.
- PC v034 (CAB-001) APPROVED as final by the owner on 2026-12-22. PC only; the master workstation is not approved.

## 2026-12-26: live PC corner screen (website)
- The corner screen now shows the visitor's date and time, and years and months of experience (counted from January 2013), over an 8 s Blender loop. NOT approved, not checked in a browser.
- Film: `05_Blender/02_Scripts/Assets/phase00_pc_screen_layer.py` and `phase00_pc_screen_film.py`. Screen positions: `pc_screen_corners.py` and `fly_to.py ... live corners` (repo, PHASE00/scripts). Master v051 unchanged.
- Site: `PcScreen.jsx`, `DeskScreens.jsx`, `public/cinematic/phase00/pc-screen/v001`. The start date is `SINCE` in `PcScreen.jsx`.
