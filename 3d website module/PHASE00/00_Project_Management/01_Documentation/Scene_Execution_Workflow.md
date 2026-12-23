# Scene execution workflow (Steps 01–10)

**Read when:** the owner gives a scene construction prompt, or you resume a scene that's in progress. Read `Tool_Selection.md` at Step 03, `Reference_Generation.md` at Step 04, `Rendering_Strategy.md` at Steps 06 and 09, and `Checkpoint_Policy.md` with `Scene_Continuity.md` at Step 10.

**Gate before Step 01:** identify the exact LCG, component and scene (`LCG03_P03-C02_S01`). If the prompt is ambiguous, resolve it from `component_registry.json` (narrative order). Ask only if two readings stay plausible. If the scene folder doesn't exist, create it with `python 09_Automation/01_Project/create_scene.py <COMPONENT> <SNN> <Name>`. LCG animation requires the master workstation at MW10 approval: if it isn't approved, say so and limit the work to what's allowed (references, blockouts, scripts).

| Step | Do | Output |
|---|---|---|
| 01 Understand | Extract LCG, component, scene, narrative goal, devices, existing and new assets, duration, fps (30), camera, lighting, animation, effects, entry and exit state, interactive destinations | Save the brief verbatim to `<scene>/01_Storyboard/production_brief_vNNN.md` (never overwrite) and a structured summary in `scene.json` |
| 02 Inspect | Look at the approved master workstation, the relevant shared assets (manifests first), the previous scene's checkpoint and `exit_state.json`, existing component scripts, materials, camera and light configurations, dependencies | A Reuse / Modify / Generate / Validate list recorded in `<scene>/dependencies.json` |
| 03 Select tools | Choose the minimum toolset (`Tool_Selection.md`). No Sculta without new geometry, no Hullyeah without mesh work, no BoneDry for simple keyframes, no external AI unless it's needed | The tool list in the task notes (`current_task.json`) |
| 04 References | Check the available references, and write copy-ready Nano Banana or Flow prompts for gaps (`Reference_Generation.md`). Continue independent work. Pause only work that truly depends on the reference | Prompt files plus a list presented to the owner |
| 05 Rust construction | Goal Planner coordinates Sculta, Hullyeah and BoneDry for **missing or modified** geometry only. Keep one product definition per part so unaffected parts are reused | Native scripts in the asset's `02_Sculta/Scripts` (or the component's `03_Local_Assets/Sculta`), a manifest in `09_Automation/02_Goal_Planner/Manifests` |
| 06 First preview | Jolteon CPU (960×540, 1280×720 enhanced) for GLB-level checks, otherwise Blender Workbench or EEVEE selected frames. Selected frames only. Fix technical errors before showing anything | Previews in `<scene>/09_Previews`, plus a contact sheet |
| 07 Blender assembly | Blender MCP plus bpy: load the approved master, link approved assets, import newly approved geometry, keep device positions. Apply materials, shaders, lights, camera rigs, modifiers, overrides, constraints. Validate units, scale, orientation, origins, normals, hierarchy, textures, materials, dependencies | `<scene>/03_Blender/Scene.blend` (created through Blender) plus scripts in `03_Blender/Scripts` |
| 08 Cinematic development | Build each part independently with reusable modules: camera, objects, mechanics, light animation, material animation, signals, Geometry Nodes, shaders, depth of field, focus, compositing, entry and exit continuity. No single giant script | Scene scripts (`setup_scene`, `setup_camera`, `setup_lighting`, `animate_objects`, `animate_camera`, `validate_scene`, plus effect modules) |
| 09 Light validation | Selected frames, viewport playblasts, camera-path checks, collisions, timing, light continuity, motion. No full EEVEE or Cycles animation renders (`Rendering_Strategy.md`) | Validation notes in `<scene>/12_Logs`, previews |
| 10 Checkpoint | Save the matching CP checkpoint (`Checkpoint_Policy.md`). Update `scene.json`, `state.json`, `dependencies.json`, `entry_state.json`, `exit_state.json`, script versions, asset versions, preview paths, validation results, then `project_state.json` and `current_task.json` | `create_checkpoint.py <SCENE_ID> CP0x_...`, plus the standard report |

## Standard report after each scene or checkpoint
```
LCG:            Component:          Scene:
Current checkpoint:                 Status:
Tools used:              (only tools actually executed)
Assets reused:           Assets generated or modified:
Files created or modified: (paths)
Preview outputs:         (paths)
Validation:  Geometry / Materials / Lighting / Camera / Animation / Continuity (each: result, or "not checked")
Pending decisions:       (only items that need the owner)
Next recommended checkpoint:
```
Never report success without verifying it, and never claim visual inspection of a preview you didn't look at.

## Decisions: Claude vs owner
Claude decides on its own: scripting, geometry, material implementation, routine fixes, dependencies, tool choice, render configuration, validation and checkpoint creation. Ask the owner about: missing creative references, significant design changes, conflicting visual requirements, major deviations from approved assets, creative checkpoint approval, any paid service, and the production phase.
