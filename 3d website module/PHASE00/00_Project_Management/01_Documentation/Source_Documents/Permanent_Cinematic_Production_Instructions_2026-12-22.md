# MINDPROS — PERMANENT CINEMATIC PRODUCTION INSTRUCTIONS
<!-- Verbatim owner instructions received 2026-12-22. Authoritative source for CLAUDE.md and the supporting
     documents in 00_Project_Management/01_Documentation/. Do not edit; add newer instructions as new files. -->

Your current task is to establish persistent production
instructions for the MindPROS cinematic 3D website.

Read the existing project structure, project configuration,
CLAUDE.md and production documentation.

Carefully update the root CLAUDE.md to incorporate the
following permanent instructions.

Preserve existing valid instructions and project progress.

Where detailed documentation would make CLAUDE.md too large,
create supporting Markdown documentation under:

00_Project_Management/01_Documentation/

Reference those documents from CLAUDE.md and specify when
they must be read.

These instructions must guide future development sessions.

Do not start generating production assets or animation
during this configuration task.

============================================================
1. PERMANENT PROJECT CONTEXT
============================================================

The MindPROS cinematic website contains:

- One authoritative master workstation.
- One shared asset library.
- One shared material library.
- Nine logical component groups.
- Forty-two independently editable components.
- Multiple scenes within individual components.
- Sequential and interactive transitions.
- Independent checkpoints.
- Pre-rendered cinematic website playback.

Development is performed incrementally:

Asset by asset.
Component by component.
Scene by scene.
Checkpoint by checkpoint.

Maintain continuity throughout the production process.

============================================================
2. PERMANENT SESSION INITIALIZATION
============================================================

When beginning a new Claude Code session:

1. Read the root CLAUDE.md.
2. Read project_state.json.
3. Read current_task.json.
4. Identify the active production phase.
5. Identify the active LCG, component and scene.
6. Inspect the latest relevant checkpoint.
7. Load only the necessary asset manifests.
8. Inspect relevant dependencies.
9. Verify the required tools are available.
10. Continue from the last valid production state.

Do not repeatedly read all nine logical groups or all
42 component directories.

Do not restart approved work.

If I provide a new scene construction prompt, identify
its exact LCG, component and scene before execution.

============================================================
3. PERMANENT TOOL SELECTION RULES
============================================================

Select tools according to the actual requirements of
the supplied scene prompt.

Do not execute every available engine automatically.

------------------------------------------------------------
GOAL PLANNER MCP
------------------------------------------------------------

Use Goal Planner as the preferred gateway for coordinating
supported Rust engine operations.

Use it for:

- Native engine orchestration.
- Geometry generation dependencies.
- Mesh processing dependencies.
- Preview generation.
- Reusable intermediate outputs.
- Incremental rebuilding.
- Output validation.

Use the achieve tool where supported.

Use plan_only for complex dependency planning.

Reuse matching cached results within the same connection.

Maintain separate persistent manifests for future sessions.

Do not assume that Goal Planner's revision history or cache
survives a connection restart.

Do not assume Goal Planner directly controls Blender.

------------------------------------------------------------
SCULTA
------------------------------------------------------------

Use Sculta when:

- New hard-surface geometry is required.
- Additional mechanical components are required.
- Existing procedural geometry requires modification.
- Additional electronic structures are necessary.
- New parametric assets must be created.
- A lightweight scene blockout is required.

Examples:

- Processor engraving.
- Additional circuit structures.
- Electronic chips.
- Mechanical enclosures.
- Device internals.
- Switches.
- Custom keycaps.
- Connectors.

Do not regenerate approved physical assets when existing
geometry satisfies the scene requirements.

------------------------------------------------------------
HULLYEAH
------------------------------------------------------------

Use Hullyeah when supported operations are needed for:

- Mesh inspection.
- Geometry repair.
- Mesh simplification.
- UV generation.
- Optimization.
- Texture baking.
- Export preparation.

Preserve the original source geometry.

Do not simplify high-detail geometry unnecessarily.

Validate the output before replacing any working reference.

------------------------------------------------------------
JOLTEON
------------------------------------------------------------

Use Jolteon as the preferred initial visual preview engine
when compatible with the current asset and scene.

Use it to evaluate:

- Geometry.
- Camera framing.
- Object placement.
- Composition.
- Basic materials.
- Lighting direction.
- Shadows.
- Reflections.
- Selected preview frames.

Use available GPU acceleration when verified.

Prefer lightweight preview resolutions.

Do not assume Jolteon reproduces every Blender material,
modifier, procedural effect or compositor operation.

If scene transfer is unreliable or slower than Blender,
use the validated Blender preview alternative.

Do not rebuild an entire existing Blender environment
solely to preview it in Jolteon.

------------------------------------------------------------
BONEDRY
------------------------------------------------------------

Use BoneDry when supported rigging and animation operations
provide a measurable production advantage.

Potential use cases:

- Mechanical assemblies.
- Moving device components.
- Rigged electronic mechanisms.
- Hinges.
- Reusable mechanical motion.
- Procedural animation.

Prefer simple Blender keyframes for straightforward
movements such as a single button press.

Avoid unnecessary rigging.

------------------------------------------------------------
BLENDER MCP
------------------------------------------------------------

Use Blender MCP for:

- Connecting to Blender.
- Inspecting the current Blender environment.
- Executing Blender Python scripts.
- Loading linked asset collections.
- Inspecting scene contents.
- Updating individual scene elements.
- Requesting visual previews.
- Saving valid checkpoints.

Maintain the existing functioning Blender MCP connection.

------------------------------------------------------------
BLENDER PYTHON
------------------------------------------------------------

Blender Python is the authoritative production
implementation environment for cinematic scenes.

Use bpy for:

- Scene assembly.
- Asset linking.
- Physical object placement.
- Local overrides.
- Camera rigs.
- Camera trajectories.
- Object animation.
- Lighting.
- Shader control.
- Geometry Nodes.
- Animation curves.
- Constraints.
- Depth of field.
- Motion blur.
- Visual effects.
- Compositing.
- Rendering configuration.
- Checkpoint generation.

Write reusable scripts instead of repeatedly executing
large temporary code blocks.

Global reusable scripts belong in:

05_Blender/02_Scripts/

Asset-specific scripts belong in the corresponding
asset Blender directory.

Component-specific scripts belong in the corresponding
component Blender directory.

Scene-specific scripts belong in the corresponding
scene Blender directory.

Maintain clear separation of responsibilities.

------------------------------------------------------------
BLENDER GEOMETRY NODES
------------------------------------------------------------

Use Geometry Nodes where appropriate for:

- Procedural circuit structures.
- Repeated electronic components.
- Signal paths.
- Energy propagation geometry.
- Procedural particles.
- Device surface patterns.
- Animated curves.
- Reusable procedural effects.

Keep reusable node groups centrally organized.

Avoid excessive geometry generation or unnecessary
realization of instances.

------------------------------------------------------------
BLENDER SHADER NODES
------------------------------------------------------------

Use Shader Nodes for:

- PBR materials.
- Animated emission.
- Circuit illumination.
- Device activation.
- Glass.
- Metals.
- Plastics.
- Screen materials.
- Surface imperfections.
- Procedural surface effects.

Preserve shared approved materials.

Use local material overrides where a scene requires
unique animated behavior.

------------------------------------------------------------
BLENDER COMPOSITOR
------------------------------------------------------------

Use the Blender Compositor for:

- Controlled glare.
- Bloom-like effects.
- Color grading.
- Exposure refinement.
- Denoising.
- Render-pass integration.
- Final image enhancement.

Keep effects subtle and physically motivated.

------------------------------------------------------------
FFMPEG
------------------------------------------------------------

Use FFmpeg for:

- Preview encoding.
- Frame extraction.
- Contact sheets.
- Image sequence conversion.
- Video compression.
- MP4 generation.
- WebM generation.
- Web delivery preparation.

Do not repeatedly re-encode approved source material
when unchanged outputs are available.

============================================================
4. PERMANENT SCENE EXECUTION WORKFLOW
============================================================

Whenever I provide a new scene construction prompt,
follow this execution sequence.

STEP 01 — UNDERSTAND THE SCENE

Extract:

- LCG identifier.
- Component identifier.
- Scene identifier.
- Narrative objective.
- Required physical devices.
- Existing asset references.
- New asset requirements.
- Duration.
- Frame rate.
- Camera instructions.
- Lighting instructions.
- Animation instructions.
- Effects.
- Entry state.
- Exit state.
- Interactive destinations.

Store the supplied production brief in the appropriate
scene or component documentation directory.

STEP 02 — INSPECT EXISTING WORK

Inspect:

- Approved master workstation.
- Relevant shared assets.
- Previous scene checkpoint.
- Existing component scripts.
- Material references.
- Camera and lighting configurations.
- Relevant dependency manifests.

Classify required work into:

- Reuse.
- Modify.
- Generate.
- Validate.

STEP 03 — SELECT TOOLS

Determine the minimum appropriate toolset.

Do not invoke Sculta when no new geometry is required.

Do not invoke Hullyeah when no mesh processing is required.

Do not invoke BoneDry when simple keyframes are sufficient.

Do not invoke external AI services unnecessarily.

Prefer verified, efficient execution paths.

STEP 04 — ESTABLISH REFERENCES

Inspect available reference material.

If necessary references are missing, generate detailed
copy-ready Nano Banana prompts.

Save each prompt in the relevant Nano Banana Prompts
directory.

For each requested reference, provide:

- Reference ID.
- Filename.
- Purpose.
- Required image dimensions.
- Required viewing angle.
- Copy-ready generation prompt.
- Destination directory.

If motion references are needed, generate a Google Flow
prompt using the same structured approach.

I will generate these images and videos manually.

Do not configure paid API access.

Continue independent work while awaiting references.

Pause dependent work only when missing references
materially prevent correct implementation.

STEP 05 — RUST-BASED CONSTRUCTION

Use Goal Planner to coordinate necessary Rust operations.

Generate only missing or modified geometry.

Use Sculta for supported geometry construction.

Use Hullyeah for required mesh preparation.

Use BoneDry for supported mechanical rigging when useful.

Maintain individual product definitions so unaffected
assets can be reused.

Save native scripts and source definitions.

STEP 06 — INITIAL VISUAL PREVIEW

Use Jolteon where compatible to produce lightweight
visual previews.

Evaluate:

- Geometry accuracy.
- Proportions.
- Placement.
- Material direction.
- Camera composition.
- Lighting direction.
- Visual consistency.

Generate selected preview frames instead of complete
animation renders.

Correct identifiable technical errors before presenting
the preview.

STEP 07 — BLENDER ASSEMBLY

Use Blender MCP and Blender Python.

Load the approved master environment.

Link approved shared assets.

Import approved newly generated geometry.

Preserve device positions and environmental continuity.

Apply:

- Blender-native materials.
- Shader systems.
- Lighting.
- Camera rigs.
- Required modifiers.
- Local geometry overrides.
- Mechanical constraints.

Validate:

- Units.
- Scale.
- Orientation.
- Origin points.
- Normals.
- Object hierarchy.
- Texture references.
- Material assignments.
- Asset dependencies.

STEP 08 — CINEMATIC DEVELOPMENT

Implement the approved scene instructions using
Blender Python.

Develop independently:

1. Camera choreography.
2. Object animation.
3. Mechanical movement.
4. Lighting animation.
5. Material animation.
6. Signal propagation.
7. Geometry Node effects.
8. Shader effects.
9. Depth of field.
10. Focus transitions.
11. Compositing.
12. Entry and exit continuity.

Use reusable modules.

Avoid combining all scene operations into one enormous
Python script.

STEP 09 — LIGHTWEIGHT VALIDATION

During individual component development:

- Inspect selected frames.
- Use viewport previews.
- Use lightweight playblasts.
- Check camera paths.
- Check collisions.
- Check animation timing.
- Check lighting continuity.
- Check object movement.
- Inspect reference frames where necessary.

Avoid unnecessary full Eevee animation renders.

Avoid unnecessary full Cycles animation renders.

STEP 10 — CHECKPOINT

Save the relevant checkpoint.

Update:

- scene.json
- state.json
- dependencies.json
- entry_state.json
- exit_state.json
- Current script versions.
- Referenced asset versions.
- Preview locations.
- Validation results.

Update project_state.json and current_task.json.

Provide a concise completion summary.

============================================================
5. PERMANENT RENDERING STRATEGY
============================================================

Our rendering strategy is deliberately staged to minimize
GPU usage and unnecessary production work.

LEVEL 01 — ASSET CONSTRUCTION

Tools:

- Sculta.
- Hullyeah.
- Blender where necessary.

Purpose:

- Geometry generation.
- Mesh preparation.
- Asset inspection.

LEVEL 02 — INITIAL SCENE PREVIEW

Preferred tool:

- Jolteon.

Initial resolution:

960 × 540.

Enhanced preview resolution:

1280 × 720.

Use supported lightweight modes.

Purpose:

- Composition.
- Materials.
- Lighting.
- Object placement.

Fallback:

- Blender Workbench.
- Blender Eevee selected frames where necessary.

LEVEL 03 — COMPONENT DEVELOPMENT

Tools:

- Blender MCP.
- Blender Python.
- Geometry Nodes.
- Shader Nodes.

Validation:

- Viewport playblasts.
- Selected frames.
- Camera path inspection.
- Low-resolution motion previews.

Do not automatically render every frame with Eevee.

LEVEL 04 — COMPLETED LCG PREVIEW

When all components belonging to an LCG have been developed
and combined:

Use Blender Eevee.

Resolution:

1280 × 720.

Frame rate:

30 FPS.

Validate:

- Complete group animation.
- Component transitions.
- Camera continuity.
- Lighting continuity.
- Object activation timing.
- Visual storytelling.
- Content placement.
- Entry and exit states.

Save the complete LCG preview for review.

LEVEL 05 — COMPLETE PROJECT PREVIEW

After all nine LCGs and required transitions are completed:

Use Blender Eevee.

Target resolution:

1920 × 1080 where hardware permits.

Validate the complete cinematic experience before expensive
final rendering.

LEVEL 06 — FINAL CINEMATIC PRODUCTION

After approval of the complete project:

Use Blender Cycles.

Preferred acceleration:

NVIDIA OptiX where supported.

Target resolution:

1920 × 1080.

Frame rate:

30 FPS.

Initial sample range:

64–128, adjusted after visual tests.

Use:

- Adaptive sampling.
- Denoising.
- Physically appropriate reflections.
- Motion blur.
- Depth of field.
- Color management.
- Compositing.
- Resumable image sequences.

Render components and transitions in manageable batches.

Use FFmpeg for final encoding.

IMPORTANT EXCEPTION:

Selected low-sample Cycles keyframes may be rendered
during development to validate critical materials,
glass, reflections or lighting.

Full Cycles animation rendering must remain reserved
for approved final production unless explicitly requested.

============================================================
6. COMPONENT AND SCENE CHECKPOINT POLICY
============================================================

Maintain the following checkpoints:

CP01 — Concept and references.
CP02 — Geometry and composition.
CP03 — Materials and textures.
CP04 — Lighting.
CP05 — Camera choreography.
CP06 — Object animation.
CP07 — Effects and compositing.
CP08 — Final validation.

For each checkpoint:

- Save source definitions.
- Save relevant Python scripts.
- Save dependency versions.
- Save essential Blender state.
- Save preview references.
- Save validation results.
- Record completion status.
- Record pending design decisions.

Do not automatically mark work as approved.

When I request a modification, determine the earliest
affected checkpoint.

Preserve unaffected checkpoints.

Rebuild only affected operations and dependent outputs.

Example:

If camera movement requires modification:

- Preserve approved geometry.
- Preserve approved materials.
- Preserve approved lighting unless affected.
- Modify the camera animation.
- Validate dependent effects.
- Regenerate the affected previews.

Do not restart the complete component unnecessarily.

============================================================
7. SCENE CONTINUITY POLICY
============================================================

The final state of one scene serves as the initial state
for its continuous successor.

Record:

- Camera position.
- Camera orientation.
- Focal length.
- Focus distance.
- Aperture.
- Object transformations.
- Device illumination.
- Material states.
- Lighting states.
- Signal activation.
- Particle and simulation state where relevant.
- Environment version.
- Referenced asset versions.

Store these in entry_state.json and exit_state.json.

For interactive navigation:

- Maintain independent transition animation.
- Preserve the source context.
- Reuse the same destination component.
- Maintain return navigation information.

Avoid duplicating AI Services or IT Staffing components
for different incoming navigation paths.

============================================================
8. CLAUDE TOKEN AND EXECUTION OPTIMIZATION
============================================================

Always follow these practices:

- Load only relevant project context.
- Read manifests before inspecting large files.
- Use existing Python modules.
- Use parameterized generators.
- Use incremental script updates.
- Avoid repeated complete script generation.
- Avoid reading unrelated components.
- Avoid raw geometry output.
- Avoid base64 image dumps in conversation.
- Save detailed logs on disk.
- Use concise execution summaries.
- Prefer contact sheets for visual comparisons.
- Inspect selected representative frames.
- Reuse matching Goal Planner outputs.
- Track changes using source definitions and manifests.
- Avoid unnecessary MCP calls.
- Batch compatible operations.
- Avoid unnecessary engine initialization.

Maintain visual quality and correctness throughout.

============================================================
9. HARDWARE MANAGEMENT
============================================================

Optimize for the available hardware.

Expected hardware:

NVIDIA RTX 4050.
6 GB VRAM.
16 GB RAM.

Use:

- Linked assets.
- Geometry instances.
- Selective subdivision.
- Lightweight viewport proxies.
- Development-resolution textures.
- Selective high-resolution textures.
- Controlled simulation caches.
- GPU acceleration where verified.

Avoid:

- Multiple simultaneous heavy GPU renderers.
- Loading unnecessary high-resolution assets.
- Excessive geometry duplication.
- Repeated full-scene rendering.
- Unnecessary memory-intensive processes.

Monitor available disk space, RAM and GPU memory.

============================================================
10. CREATIVE DECISION POLICY
============================================================

I am responsible for the overall creative vision and
design approval.

Claude Code is responsible for technical implementation
and execution.

Claude should autonomously handle:

- Technical scripting.
- Geometry construction.
- Material implementation.
- Routine error correction.
- Dependency management.
- Tool selection.
- Rendering configuration.
- Validation.
- Checkpoint creation.

Request my input when required for:

- Missing creative references.
- Significant design changes.
- Conflicting visual requirements.
- Major deviations from approved assets.
- Creative checkpoint approval.
- Additional paid services.

Avoid asking me about routine implementation decisions.

============================================================
11. STANDARD RESPONSE AFTER EACH DEVELOPMENT TASK
============================================================

After completing a scene or checkpoint, provide:

LCG:
Component:
Scene:
Current checkpoint:
Status:

Tools used:

- List the tools actually executed.

Assets reused:

- List relevant existing assets.

Assets generated or modified:

- List affected assets.

Files created or modified:

- Provide relevant paths.

Preview outputs:

- Provide generated preview paths.

Validation:

- Geometry.
- Materials.
- Lighting.
- Camera.
- Animation.
- Continuity.

Pending decisions:

- List only decisions that require my input.

Next recommended checkpoint:

- Identify the next production task.

Do not report an operation as successful without
verification.

Do not claim visual inspection when no preview
was inspected.

============================================================
12. PERMANENT DOCUMENTATION REQUIREMENTS
============================================================

Update or create supporting documents:

00_Project_Management/01_Documentation/
├── Tool_Selection.md
├── Scene_Execution_Workflow.md
├── Rendering_Strategy.md
├── Checkpoint_Policy.md
├── Scene_Continuity.md
├── Reference_Generation.md
└── Performance_Optimization.md

Maintain concise permanent instructions in CLAUDE.md.

Include explicit references to the supporting documents
and when to load them.

Avoid duplicating the complete documentation inside
every asset, component or scene directory.

After completing this configuration:

1. Show the updated CLAUDE.md summary.
2. List the supporting documentation created.
3. Confirm the stored tool selection rules.
4. Confirm the staged rendering strategy.
5. Confirm the checkpoint strategy.
6. Confirm the session recovery procedure.
7. Identify any conflicts with existing instructions.
8. Report missing tool integrations if detected.

Do not start production asset generation or animation.

Complete the permanent configuration and report readiness
for the first scene construction prompt.
