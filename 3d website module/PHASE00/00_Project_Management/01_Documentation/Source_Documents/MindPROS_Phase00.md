# MindPROS • Phase 00
## Build the master workstation in 3D

Use the launch prompt once in Claude Code from the existing project root. The numbered prompts are executable instructions for the same session. To review each checkpoint yourself, replace “Run all stages” with “Run only 00.01 and wait for the next numbered prompt.” Keep the reference folder beside this document. In a fresh session use the resume prompt at the end.

### Launch prompt

```text
Read MindPROS_Phase00.md completely. Locate its sibling references directory and read 00_master.webp first. Run all stages 00.01 through 00.12 in order. Execute the work in my existing 3D project and create the actual geometry, scripts, previews and Blender files. A written plan alone does not complete a stage.

Use the latest master image for layout. Default to reference_layout with portrait Government left and landscape Products right. Preserve a switch to dual_landscape. Follow the shared instructions and verify each checkpoint before continuing. Fix issues within the current stage. Continue independent work if a tool is missing. Record unresolved work honestly. Stop after Phase 00 review outputs. Leave approval to me.
```

## Shared instructions for every stage

Work as a 3D technical artist and pipeline engineer. Use the existing project conventions and CLAUDE.md. Preserve existing work. Keep all assets in one project with reusable source models and a single assembled scene. Maintain the same asset IDs across the nine logical groups and all 42 future content components.

- Prefer the configured Goal Planner MCP for verified Rust operations. Use Sculta for parametric hard surfaces, Hullyeah for supported inspection or cleanup, and Jolteon for fast still previews where available. BoneDry is optional for testing rigid pivots. Verify each interface locally before use. Do not invent commands. When a feature is missing, use a compatible local exporter or Blender Python and document the fallback.
- Work in this order for each asset: reference inspection, measured blockout, Rust preview, correction, detailed geometry, validation, Blender assembly. Batch related tasks and cache unchanged results. If a Rust preview cannot run, use Blender Workbench and label the result. Use the existing Blender bridge or local background Blender with bpy. Save build scripts alongside the corresponding sources.
- Use meters in Blender, Z up, +X to camera right, +Y toward the wall. Set the floor at Z=0 and the origin below the desk center. Keep product dimensions in millimeters in one configuration and convert once. Interpret coordinates below as initial estimates. Record final values after matching the image.
- Default to a laptop budget of 6 GB VRAM and 16 GB RAM. Use instances, shared materials, modest bevels, proxy collections and 1K working textures. Reserve higher resolutions for visible lettering, screens and close-ups. Keep fine internal details independently switchable. Save before resource-intensive operations.
- Keep approved sources immutable. Update generated objects by stable ID. Never delete an entire existing scene to rebuild one asset. Save versioned checkpoints and a brief progress record with outputs, observed checks, unresolved items and the next stage. Reopen saved work to verify it. Do not assume successful execution from a script exit code alone.
- Use existing directories where equivalent. Otherwise create phase00/ with config/, assets/, scripts/, exchange/, blender/, previews/ and reports/. Keep all paths portable. Use one managed root per asset, local pivots, named sockets and separate materials for independently controllable surfaces. The convention AST_003/Keys/K01 illustrates a hierarchy.
- No production animation, paid API calls, website changes, full Cycles sequences or external publishing. Preserve existing unrelated files and user edits. Do not silently mark anything approved.

## Reference index

The bundle includes the supplied images under readable aliases. Inspect the actual pixels. The source images are visual guides and can contain inconsistent proportions or branding. For unobserved details use conservative geometry and log assumptions.

| File under references/ | What it controls |
|---|---|
| 00_master.webp | Framing, environment, spacing, color balance, relative device placement |
| 01_pc.png | Complete black HYTE-style build, blue fans, GPU, corner screen and CPU cooler |
| 02_codex.webp | White control deck, upper dial, joystick, switches, translucent rim |
| 03_spark.webp | Gold DGX Spark finish, front perforations and recesses |
| 04_displays.webp | Relative panel angles, shared arm and webcam placement |
| 05_keyboard.webp | Full-size Q6 Max key positions, knob and color pattern |
| 06_webcam.webp | Cylindrical lens, body and hinged clip |
| 07_router.webp | White upright wedge, ring design and base |
| 08_mouse.png and 08_mouse_alt.webp | Two references for one graphite mouse |
| 09_logo.webp | Wordmark shape, symbol and color split |

The reference shows an upright router. Earlier notes named Starlink Gen 3. Use the pictured silhouette for this version and label its precise model unverified. Keep dragon imagery out of the final screens. Use replaceable original enterprise graphics in the same framing. Preserve the original screen artwork only in the supplied comparison images.

## 00.01 — Inspect the workspace and test the pipeline

```text
Read the project instructions, current asset registry, active environment configuration and existing scripts. Locate the 11 reference images using the index. If the files retain their original names, match them by image content. Record file paths, dimensions, hashes, intended asset IDs and any ambiguities. Do not create duplicate physical objects from alternate views.

Check Blender version, available integration, Rust binaries, supported import/export formats, GPU access and free disk space. Run a tiny round trip using a 100 × 60 × 20 mm beveled test object, an off-center child and a material. Export by a verified route, import into an isolated Blender test scene, and check dimensions, axes, child transforms and material assignment. Render one low-cost test still. Keep test objects out of the production scene.

Create phase00/config/scene.json or its project equivalent with units, device dimensions, layout preset, camera settings, quality profile and reference paths. Record working commands, tool versions, test results and fallbacks. If a file or capability is unavailable, identify the exact gap and continue feasible work.
```

## 00.02 — Match the master camera before adding detail

```text
Use 00_master.webp as a 2048 × 1152 reference. Build a 16:9 scene with real 3D proxy objects for every visible item. Place the reference only in a comparison view or non-rendering camera background. Never project the whole image onto a plane as the workstation.

Start with a 2.40 m wide, 0.95 m deep desk at 0.75 m top height. Start CAM_MASTER at (0, -2.65, 1.29) m aimed toward (0, 0.15, 1.07) m with a 36 mm sensor and 40 mm lens. These are estimates. Tune camera distance, focal length, height, shift and aim against the reference. Keep the front edge horizontal, wall slats vertical and roll at zero. Preserve object scale and use camera shift before distorting geometry.

Use these approximate image-space landmarks, measured from the top-left as percentages of frame width and height:
• Logo center near (50%, 16%).
• Left monitor occupies x 19–36%, y 24–74%.
• Products monitor occupies x 36–65%, y 34–65%.
• Webcam centered near (50%, 31%).
• Tower occupies x 70–96%, y 38–86%.
• Router center near (12%, 72%), Spark near (64%, 75%).
• Codex near (30%, 85%), keyboard near (50%, 84%), mouse near (70%, 85%).
• Front desk edge near y 95%.

Render a 960 × 540 neutral preview and a comparison overlay. Check projected bounds and correct the largest discrepancies. Aim within roughly 3% of frame size for major landmarks where physical dimensions allow. Document conflicts instead of stretching devices. Save camera data and a blockout checkpoint. Use the same camera for all future master comparisons.
```

## 00.03 — Construct the room, desk and wall sign

```text
Replace only environment proxies. Build AST-012 desk with a 40 mm graphite top, fine bevels, dark front fascia and concealed supporting frame. Add AST-013 charcoal mat with rounded corners, fine woven normal detail and a narrow stitched edge. Place it flat with a visible border around the input devices. Add AST-017 under-desk cable tray, rear openings and mounting clearance.

Build AST-015 from a central charcoal wall panel and instanced black vertical acoustic slats on both sides. Match the clear center width and side shadows in the master. Model real slat depth. Build AST-014 as raised white and blue MindPROS lettering. Use the supplied symbol and preserve the exact shape of the tie. Prefer the project logo vector if available. Otherwise trace the reference cleanly or use a temporary masked decal. Keep the tagline THE PROFESSIONAL MINDS as separate editable lettering, matching the master. Verify spelling and avoid a white rectangle behind the sign.

Produce a frontal preview and an oblique detail view showing depth and contact shadows. Verify that the monitor silhouettes remain clear of the sign. Save this environment without baking the lighting into the textures.
```

## 00.04 — Build the dual monitor assembly

```text
Construct one reusable flat Samsung Odyssey OLED G8 G80SD 32-inch panel model. Use a 16:9 active display, fine black bezel, silver edge, separate back shell, rear lighting ring, mounting recess and connector panel. Use a 0.70 × 0.394 m active area as a starting estimate. Model the display plane separately with clean 0–1 UVs.

Instantiate AST-005 Products at center and AST-007 Government on the left. Share the housing geometry but give each display separate editable screen materials. Use AST-011 for the dual arm. Build a single desk clamp, central support, independent hinged arms, swivel joints, mounting plates and cable guides. Seat the plates against the backs of the panels and verify that the clamp grips the desk.

In reference_layout rotate the left display 90 degrees around its local screen normal and correct its content orientation. Keep Products landscape. Add dual_landscape as a reversible preset using the same objects. Reposition the arms and left panel to prevent overlap, adjust framing only in a separate alternate camera if necessary. Save a test still for each layout, then restore reference_layout.

Fit a temporary upright grid and circle to both screens to test orientation, proportions and UVs. Add independent screen anchors for P04-C05 and P05-C01. Save front and rear previews showing the mount, clearance and cable paths.
```

## 00.05 — Build the HYTE tower and processor

```text
Use 01_pc.png and the right-hand silhouette in 00_master.webp. Build AST-002 as a complete black HYTE Y70 Touch Infinite assembly. Begin near 0.32 m wide × 0.47 m deep × 0.47 m high. Orient it so the broad side glass, angled touchscreen and front fan chamber are visible together. Give the glass physical thickness, subtle roughness and restrained reflections. Separate the glass panels, corner screen, steel chassis, filters, vents, feet, I/O and removable covers.

Build the motherboard, socket, heatsinks, RAM, expansion connectors, vertical triple-fan GPU, riser, cooling tubes, pump, radiator, front and roof fans, power compartment and braided cable bundles. Match visible density in the reference. Use instanced fans with separate rotors and correctly centered pivots. Avoid intersecting tubes, fan blades and GPU geometry. Keep hidden electronics lightweight.

Make AST-001 a separate child assembly on the motherboard with CPU package, socket, lid, thermal interface and cooler. Put the visible MindPROS identity on the cooler face. Preserve access to the actual chip by hiding the cooler in a diagnostic view. Add CPU_ENTRY, CPU_DIE, PCB_EXIT and CASE_EXIT transforms with clearly documented forward axes for the future LCG01–02 handoff.

Give the corner touchscreen its own portrait UV and replaceable dark-blue operations dashboard. Render the assembled case, a side inspection with glass hidden and a macro of the CPU assembly. Confirm the CPU sits inside this single case and the full build reads clearly in CAM_MASTER.
```

## 00.06 — Build Codex Micro and DGX Spark

```text
Construct AST-003 using 02_codex.webp. Preserve the actual pictured layout, including translucent keys, white controls, joystick, dial, exposed fasteners, soft translucent edge and subtle mint illumination. Identify six individually controllable keys for capabilities. Do not simplify the entire unit to a generic 3 × 2 keypad. Create separate keycaps, switches, controller board and rear connector. Assign distinct selectable IDs for AI Services and IT Staffing. Leave the other four mappings configurable until confirmed. Keep key motion aligned to local switch axes.

Build AST-004 from 03_spark.webp as the separate champagne-gold NVIDIA DGX Spark. Start at 150 × 150 × 50.5 mm. Model the compact body, rounded edges, end recesses, dark grille, metallic perforations, connectors and feet. Use a repeating mask or normal texture for distant perforations, with real geometry only where needed for a close-up. Match its position immediately left of the tower behind the mouse and keyboard.

Inside the Spark, create a removable cover and lightweight conceptual board, processor and connector proxies. Label unseen internals as conceptual. Reserve space for Technology Perspectives and the P11 AI Services experience. Keep the staffing destination inside Codex Micro.

Create named anchors CODEX_OVERVIEW, CODEX_AI, CODEX_STAFF, CODEX_USB, STAFF_ENTRY, SPARK_IO, INSIGHTS_HUB and AI_ENTRY. Check each model from above and at desk height. Verify the two case sizes against the keyboard and keep both unobstructed.
```

## 00.07 — Build the keyboard and mouse

```text
Model AST-006 Keychron Q6 Max using 05_keyboard.webp. Start with a 446 × 137 mm footprint. Preserve the full layout, number pad, navigation cluster, rotary knob, carbon-black housing, white and dark keycaps and teal accent keys. Trace the layout row by row. Define key widths in keyboard units. Reuse sculpted keycap meshes by row and size while preserving an independent local transform and legend for every key. Add a separate plate, switch stems, PCB, underside and simplified stabilizers. Use a consistent mechanism for hiding the top or exposing the circuitry.

Reserve 43 distinct normal-size keys for the future client showcase in a configurable key map. Verify uniqueness and leave assignments provisional until the client list is approved. Keep ordinary legends in the master. Add anchors KEYBOARD_WIDE, KEY_FIELD, PCB_MACRO and NUMPAD_STATS. Verify that replacing one key's artwork does not alter neighboring keys.

Model one AST-010 Logitech MX Master 4 Graphite from both mouse references. Use a curved asymmetric shell, thumb rest, separate buttons and metallic wheels. Position it beside the keyboard on the right, with the same contact shadow and viewing angle as the master. Render one overhead input-device view and one close-up of a key, switch and mouse wheel. Restore all controls to their rest position.
```

## 00.08 — Build the webcam and router

```text
Build AST-008 Dell UltraSharp WB7022 from 06_webcam.webp. Separate the cylindrical aluminum shell, optical barrel, concentric retaining rings, coated lens surfaces, aperture, indicator and hinged monitor clip. Keep optical coatings subtle. Center the clip on the Products monitor and parent it to the display housing. Confirm that moving the assembly carries the clip correctly. Add LENS_FRONT, LENS_AXIS and PEOPLE_ENTRY anchors along the optical axis.

Build AST-009 from 07_router.webp. Match the upright white silhouette, slightly inclined face, subtle concentric markings, stand and rear cable exit. Place it at the far left with a clear gap before the Government display. Treat this reference as the design target and keep an editable model-name field. Add ROUTER_IN and GLOBAL_EXIT. Leave the satellite and global network for LCG09.

Check both silhouettes in CAM_MASTER and inspect the webcam from the side to catch floating or intersecting clamp geometry. Save front, side and macro stills.
```

## 00.09 — Establish physical cables and seven future signal paths

```text
Build AST-016 from editable curves with real connector ends, plausible cable thickness, gentle bend radii, slack at joints and clearance through AST-017. Route power, USB, Ethernet and display cables behind devices and along arm guides. Keep the foreground clean. Identify any proposed dock or switch as a provisional routing choice. Expose named cable endpoints and check that they touch the correct ports.

Maintain two data layers. The physical cable map describes the hardware. The navigation map describes which experience a click opens. Do not imply that a monitor sends user clicks backwards through its display feed. The future camera may follow a display route in reverse as a storytelling device. Store the route direction separately.

Create a signal manifest with exactly these seven entries. The link and destination page IDs are from the project architecture. The anchors and S numbers are production choices.

S01  P03-C02-I01  P10  CODEX_STAFF → STAFF_ENTRY
S02  P03-C02-I02  P11  CODEX_AI → CODEX_USB → SPARK_IO → AI_ENTRY
S03  P07-C02-I02  P10  INSIGHTS_HUB → SPARK_IO → CODEX_USB → STAFF_ENTRY
S04  P07-C02-I03  P03  INSIGHTS_HUB → SPARK_IO → CODEX_USB → CODEX_OVERVIEW
S05  P07-C02-I01  P11  INSIGHTS_HUB → AI_ENTRY
S06  P07-C02-I04  P05  INSIGHTS_HUB → SPARK_IO → GOVERNMENT_SCREEN
S07  P04-C05-I01  P11  PRODUCTS_AI → SPARK_IO → AI_ENTRY

Create or alias GOVERNMENT_SCREEN and PRODUCTS_AI to the correct display anchors. Store anchor orientation, intended camera forward direction and framing. Use one reusable guide for the shared keyboard-to-Spark path, reversed where appropriate. All three P11 entries converge on one transform. Both P10 entries converge on one transform. S04 reveals the entire control deck. Verify all routes resolve and no duplicate entry rooms exist.

Keep guide curves and debug arrows in a hidden, non-rendering collection. Produce one separate debug preview showing routes. No final light pulses, animated travel or component storytelling during Phase 00.
```

## 00.10 — Assemble the master Blender scene

```text
Consolidate the checked sources into a versioned Blender master. Use the established scene coordinates and approved camera. Retain editable source assets and link or instance them so later corrections can propagate. Use overrides only where needed for independent control. Organize the scene into environment, devices, physical cables, lights, cameras, route guides and diagnostic proxies. Use a consistent per-asset root. Do not duplicate the PC under the two LCG collections or create two independent monitor source models.

Create a reusable material library. Include matte graphite, black anodized metal, champagne gold, brushed silver, white polymer, textured PBT, braided cable, woven textile, tempered glass, optical glass, LED and emissive screen surfaces. Use fine bevel highlights and correctly scaled roughness. Ensure normals, material slots, UV orientation and imported transforms remain valid.

Build replaceable original screen textures. Government shows a restrained blue map and infrastructure overview. Products shows five software previews. The tower shows operational indicators. Keep composited content editable and avoid invented government credentials, numerical claims or fabricated customer logos. Preserve the supplied reference as a comparison only.

Set up preview and detail visibility presets. Preview hides unseen circuitry and expensive microgeometry. Detail enables only the device being inspected. Keep the remaining device transforms fixed. Verify that a second assembly run preserves object counts, key IDs, material overrides, cameras and sockets. Save the master and close/reopen a test copy.
```

## 00.11 — Light, compare and correct

```text
Match 00_master.webp with a broad soft key above camera left, gentle fill on the right, a controlled blue rim through the PC glass, grazing light on the acoustic slats and a restrained halo behind the raised logo. Preserve readable dark surfaces, neutral whites, warm gold and the small mint keypad accent. Screens should illuminate nearby materials without clipping. Use restrained local area lights for screen spill when the preview engine needs help. Name and group them separately.

Keep CAM_MASTER sharp across all major devices with minimal depth of field. Use a consistent color transform and exposure. Create static inspection cameras for PC internals, keyboard/keypad, DGX, webcam, router, rear cable routing and overhead layout. Save each camera transform. Do not animate them.

Use quick Rust or Workbench previews during revision. At the assembled Phase 00 checkpoint, produce one 1920 × 1080 Eevee still if supported. If GPU limits prevent it, save a lower-resolution validation still and report the actual settings. Also export a 960 × 540 side-by-side comparison or equal-sized pair and an overlay. Compare object boundaries and silhouette landmarks separately from changed screen content.

Inspect logo readability, monitor alignment, device scale, panel clearance, glass reflections, keyboard legibility, desk contact, front crop and shadow detail. Fix geometry and framing before adjusting lights. Apply corrections to the underlying asset or configuration and regenerate only affected outputs. Leave CAM_MASTER active in reference_layout.
```

## 00.12 — Verify, checkpoint and hand off

```text
Create and run a validation script against the saved file in a fresh Blender process if available. Report PASS, FAIL or UNVERIFIED with evidence for each requirement.

1. All 17 logical asset IDs resolve exactly once to their intended roots. AST-001 belongs inside AST-002. Two display instances share one panel model.
2. The camera, 16:9 aspect, layout preset, desk proportions, image orientation and logo match the chosen brief. List any unresolved differences with a screenshot.
3. Both display layouts load without clipping or stretched material UVs. The reference layout is restored after testing.
4. Every external dependency resolves. No missing textures, accidental absolute external paths, untracked temporary file dependencies or missing linked libraries.
5. Test one fan rotation, one key press, one knob rotation, one independent display swap and one cooler visibility change in a disposable copy. Confirm correct pivots and no changes to the master.
6. Validate seven unique routes, five cross-device and two internal. Confirm two entries into P10 and three into P11. No hidden helpers appear in render output.
7. Inspect rear cable continuity, monitor-arm articulation, floating objects and visible intersections. Distinguish intentional mating surfaces from errors.
8. Save the master, reopen and reproduce a low-cost still from CAM_MASTER. Check all 17 roots and route targets again. Log available performance measurements only.
9. Rebuild one component from its saved source and confirm unrelated objects retain their positions and materials.

Deliver the versioned .blend file and all required dependencies, source geometry, tool scripts, scene configuration, asset and signal manifests, inspection stills, comparison and validation report. Provide exact paths, working rebuild commands and a concise list of assumptions. If Blender was unavailable, distinguish generated scripts from an executed scene. Do not label unrun outputs as complete.

Mark the result READY FOR REVIEW only when the verified evidence supports it. Otherwise mark PARTIAL and list the exact remaining work. Keep the last working checkpoint. After the user approves, preserve that revision as the Phase 00 baseline and reference it from future LCG scenes. End before LCG01 animation or final Cycles rendering.
```

## Resume prompt

```text
Read MindPROS_Phase00.md and the latest progress report. Inspect actual outputs and verify the last completed checkpoint. Resume the first incomplete stage with the existing configuration, stable IDs and camera. Do not repeat verified work unless an input changed. Repair only affected assets, rerun dependent checks and continue through 00.12. Report actual file paths and open issues.
```

## Optional layout override

```text
Use dual_landscape as the active Phase 00 layout. Keep the original reference_layout available. Preserve the two identical 32-inch panels, Products on the right and Government on the left. Refit arm joints, cables and the left side of the composition. Preserve the tower, keyboard, logo and desk alignment as closely as possible. Save both camera configurations and compare both previews. Use dual_landscape for the final review still.
```
