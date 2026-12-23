# Production workflow

The rule throughout is assets first, then the approved master workstation, then components, then transitions, then final renders, then the website. Each unit is developed, previewed, checkpointed and approved on its own.

## 1. Asset (03_Asset_Library/<ID>_<Name>)
1. References: check `01_References/`. If information is missing, write Nano Banana prompts to `02_Visual_References/04_Nano_Banana/Prompts/` and present them to the owner (see section 6).
2. Dimensions: fill `dimensions.json` from verified product data only.
3. Geometry: Sculta script in `02_Sculta/Scripts/` → export GLB to `02_Sculta/Exports/` (named parts, `--scene`).
4. Conditioning: Hullyeah (weld with `preserve_parts=true`, normals, audit, UVs) → `03_Hullyeah/Optimized/`.
5. Previews: P01 geometry → P02 composition → P03 materials (EEVEE) → P04 keyframe (Cycles). Use contact sheets in `08_Previews/Contact_Sheets/`.
6. Blender: import, apply library materials, add connection anchors, then `validate`.
7. Checkpoints A01–A08 with `create_checkpoint.py <ID> <A0x_...>`. Approval only after the owner says so (`--approved --approved-by`, then `update_registry.py status <ID> APPROVED --user-approved`).

Engine commands and the verified tool toolkit: `docs/pipeline/workflow.md` and `production/tools/` (`asset.py`, `blender_preview.py`, `contact_sheet.py`, `glb_inspect.py`).

## 2. Materials (04_Material_Library)
Materials are registered in `material_registry.json`, built once in `Materials_Master.blend` (created when material work starts) and linked into assets. Do not copy them per asset.

## 3. Master workstation (06_Master_Workstation)
Assemble the approved assets (linked collections), layout JSON (positions, rotations, anchors), connectivity JSON, global lighting and cameras. Checkpoints MW01–MW10. **MW10_Final_Approval is required before any LCG animation.** The master never links component files.

## 4. Components and scenes (07_LCG_Production)
Each component links master assets by ID and approved version (`asset_references.json`). Component-only geometry goes in `03_Local_Assets/`. Scenes are created with `create_scene.py <COMPONENT> S01 <Name>` and keep explicit `entry_state.json` / `exit_state.json` for continuity. Checkpoints CP01–CP08 are kept per scene and per component.

## 5. Transitions (08_Transitions)
There are 8 sequential and 7 interactive detail transitions (registered). Return paths and intra-group transitions are created with `create_transition.py`. Each transition records the source and destination state: camera, focal length, focus, lighting, materials, device activation, signal, timing and transforms.

## 6. References (owner-operated, no paid APIs)
- Nano Banana: Claude identifies the missing views (front, rear, sides, top, bottom, 3/4, exploded, internal, material close-up) and writes prompts with perspective and image size. The owner generates the images and Claude inspects them. Images are never treated as technical drawings.
- Google Flow: Claude writes motion prompts in the scene's `02_References`. The owner generates the video. Claude extracts frames (needs FFmpeg) and recreates the motion with Blender keyframes.

## 7. Rendering and website
Final renders are resumable PNG sequences (`11_Renders/11_Image_Sequences`), encoded to `12_Web_Optimized` (needs FFmpeg) and referenced from `12_Website/01_Manifests`. Final renders only run after the relevant checkpoints are approved.

## 8. Changing something approved
Identify the item and its dependants (`03_Dependencies/dependency_graph.json`), checkpoint first, change only the affected definitions, rebuild the affected outputs, compare old and new on a contact sheet, then update registries (`update_registry.py`). Never reuse a version number.
