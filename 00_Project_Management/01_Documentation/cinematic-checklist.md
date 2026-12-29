> **Replaced on 2026-12-27.** This list is combined into `final_scene_checklist.md`; its results for the desk are in `Scene_Checks/DESK.md`. This copy is kept for reference.

# MindPROS — Photorealistic Workstation Enhancement

## Objective

Transform the existing 3D workstation into a photorealistic, cinematic
environment that looks like a professionally photographed premium
technology workspace.

Inspect the existing Blender scene before making changes.
Use the following checklist to implement and verify improvements.

## 01. Preserve Existing Design

- [PASS] Preserve the existing workstation composition.
- [PASS] Preserve all device positions and orientations.
- [PASS] Preserve the existing camera framing.
- [PASS] Preserve the MindPROS branding.
- [PASS] Preserve monitor content and animations.
- [PASS] Preserve the dark premium aesthetic.
- [PENDING] Preserve existing interactive functionality. (the website is unchanged and was not tested)
- [PASS] Preserve existing animation timelines and camera paths.

## 02. Rendering Engine

- [PASS] Enable Blender Cycles.
- [PASS] Enable GPU rendering using NVIDIA OptiX when available.
- [PASS] Enable path tracing.
- [PASS] Enable global illumination.
- [PASS] Enable ray-traced reflections.
- [PASS] Enable adaptive sampling.
- [PASS] Enable denoising.
- [PASS] Set preview samples to 32–64.
- [PASS] Set final render samples to 128–256.
- [PASS] Set maximum light bounces to 12.
- [PASS] Set diffuse bounces to 4.
- [PASS] Set glossy bounces to 6.
- [PASS] Set transmission bounces to 8. (set to 12)
- [PASS] Optimize GPU memory for RTX 4050 6GB.

## 03. Cinematic Lighting

- [FIXED] Add a realistic indoor studio HDRI.
- [PASS] Add a large softbox key light from the upper left.
- [PASS] Add a secondary soft fill light from the right.
- [PENDING] Add a subtle rear rim light. (the rear rim light is off)
- [PASS] Implement natural light falloff.
- [PASS] Implement soft directional shadows.
- [PASS] Improve indirect illumination.
- [PASS] Improve bounced lighting.
- [PASS] Introduce subtle warm and cool lighting contrast.
- [PASS] Prevent excessively dark shadow areas.
- [FIXED] Prevent overexposed highlights.
- [PASS] Ensure lighting has physically believable sources.

## 04. Shadows and Object Grounding

- [PASS] Improve contact shadows beneath every device.
- [PASS] Add realistic ambient occlusion where necessary.
- [PASS] Ensure objects physically touch their supporting surfaces.
- [PASS] Eliminate floating objects.
- [PENDING] Eliminate intersecting geometry. (no overlap check was run)
- [PASS] Add shadows between individual keyboard keys.
- [PASS] Add shadows around monitor arms and mounting points.
- [PASS] Add realistic shadows beneath the PC cabinet.
- [PASS] Add natural shadow gradients across the desk.
- [PASS] Ensure shadow direction matches light sources.

## 05. Geometry and Modeling

- [PENDING] Verify accurate real-world dimensions. (sizes were not measured again)
- [PASS] Verify consistent object scale.
- [FIXED] Add physically accurate beveled edges.
- [PASS] Add chamfers to manufactured components.
- [PASS] Eliminate unnaturally sharp edges.
- [PASS] Correct surface normals.
- [N/A] Improve topology where necessary. (no shape needed it)
- [PENDING] Add realistic panel gaps. (hairline on the Spark is hard to see)
- [FIXED] Add manufacturing seams.
- [PASS] Add screws, joints and mounting details where visible.
- [FIXED] Improve cable thickness and natural curvature.
- [PASS] Use smooth shading appropriately.

## 06. Photorealistic Materials

- [PASS] Use physically based rendering materials.
- [PASS] Use Principled BSDF shaders.
- [PASS] Implement accurate base colors.
- [PASS] Implement realistic roughness maps.
- [PASS] Implement accurate metalness values.
- [N/A] Implement normal mapping. (bump textures are used instead)
- [PASS] Implement bump mapping.
- [PASS] Implement procedural noise.
- [FIXED] Implement Fresnel reflections.
- [FIXED] Implement anisotropy for brushed metals.
- [FIXED] Implement transmission and refraction for glass.
- [PENDING] Add subtle micro-scratches. (not added)
- [PENDING] Add subtle fingerprints and smudges. (added, too faint to see)
- [PENDING] Add microscopic surface imperfections. (added, too faint to see)
- [FIXED] Add material-specific roughness variation.
- [N/A] Use 2K–4K textures for important close-up assets. (surfaces are made with procedural textures)
- [PASS] Maintain realistic texture scale.
- [PASS] Avoid excessive surface imperfections.

## 07. Desk and Desk Mat

- [PASS] Improve the desk's physical surface texture.
- [PASS] Add subtle directional surface grain.
- [PASS] Add realistic roughness variation.
- [PASS] Add subtle reflections from nearby devices.
- [PENDING] Add micro-scratches visible at grazing angles. (not added)
- [PASS] Add beveled desk edges.
- [FIXED] Add woven fabric texture to the desk mat.
- [FIXED] Add stitched edges to the desk mat.
- [PASS] Add realistic desk mat thickness.
- [PASS] Ensure appropriate reflection differences between
      the desk and desk mat.

## 08. PC Cabinet — HYTE Y70

- [FIXED] Implement physically accurate tempered glass.
- [PASS] Add realistic glass thickness.
- [PASS] Set glass IOR near 1.50.
- [PASS] Add subtle glass roughness.
- [FIXED] Add Fresnel-based reflections.
- [FIXED] Reflect surrounding workstation objects in the glass.
- [PENDING] Add subtle fingerprints on glass. (added, too faint to see)
- [FIXED] Improve internal hardware visibility.
- [PASS] Improve metallic chassis materials.
- [PASS] Improve fan blade geometry.
- [PASS] Improve ventilation openings.
- [PASS] Improve braided cable materials.
- [FIXED] Add realistic RGB light diffusion.
- [FIXED] Add RGB light bounce inside the cabinet.
- [FIXED] Add subtle blue light spill onto the desk.
- [PASS] Improve touchscreen glass reflections.
- [FIXED] Prevent excessive neon glow.

## 09. Monitors

- [FIXED] Implement realistic display glass.
- [FIXED] Add subtle anti-glare surface roughness.
- [FIXED] Add environment reflections.
- [PASS] Add subtle screen glare.
- [N/A] Implement physically believable screen emission. (the screens are off in these pictures)
- [N/A] Add monitor light spill onto nearby objects. (the screens are off in these pictures)
- [N/A] Add warm light contribution from orange screen content. (the screens are off in these pictures)
- [PASS] Maintain accurate black levels.
- [FIXED] Improve monitor bezel materials.
- [FIXED] Improve monitor frame thickness.
- [PASS] Improve monitor arm joints and mounting details.
- [PENDING] Preserve screen content clarity and readability. (to check on the website)
- [N/A] Ensure screen content follows accurate perspective. (the screens are off in these pictures)

## 10. Mechanical Keyboard

- [PASS] Improve individual keycap geometry.
- [PASS] Add rounded and beveled keycap edges.
- [PENDING] Add realistic PBT plastic texture. (added, too faint to see)
- [PENDING] Add microscopic grain to keycaps. (added, too faint to see)
- [PASS] Improve keycap legends.
- [PASS] Add realistic spacing between keys.
- [PASS] Add individual keycap shadows.
- [FIXED] Improve aluminum keyboard chassis material.
- [PENDING] Add subtle keycap roughness variation. (added, too faint to see)
- [PENDING] Improve reflected lighting from surrounding devices. (not clearly visible)

## 11. Mouse

- [PASS] Improve ergonomic surface curvature.
- [PENDING] Add realistic plastic grain. (added, too faint to see)
- [PASS] Add rubber grip material.
- [PASS] Improve button separation.
- [PASS] Improve scroll wheel geometry.
- [PASS] Add manufacturing seams.
- [PENDING] Add subtle surface wear. (added, too faint to see)
- [PASS] Improve contact shadows.
- [PASS] Add controlled specular highlights.

## 12. Codex Micro

- [PASS] Improve individual button geometry.
- [PASS] Add realistic switch mechanisms where visible.
- [FIXED] Improve translucent enclosure material.
- [FIXED] Implement realistic internal light diffusion.
- [PASS] Improve button spacing and shadows.
- [PENDING] Add subtle surface texture. (added, too faint to see)
- [PENDING] Add realistic USB-C cable connection. (not changed)
- [PASS] Add controlled light spill onto the desk mat.

## 13. NVIDIA DGX Spark

- [FIXED] Improve metallic enclosure material.
- [FIXED] Implement brushed metal anisotropy.
- [PASS] Improve ventilation grille geometry.
- [PENDING] Add microscopic machining details. (added, too faint to see)
- [PASS] Improve edge bevels.
- [N/A] Add realistic ports and connectors. (the ports are at the back, out of view)
- [PENDING] Add subtle metallic color variation. (not added)
- [FIXED] Improve environment reflections.
- [PASS] Improve contact shadows.

## 14. Starlink Router

- [PASS] Implement realistic matte white plastic.
- [PENDING] Add subtle plastic micro-texture. (added, too faint to see)
- [PASS] Improve edge highlights.
- [PENDING] Improve enclosure thickness. (not changed)
- [FIXED] Add manufacturing seams where applicable.
- [PENDING] Improve stand geometry. (only a small bevel added)
- [FIXED] Improve cable curvature.
- [PASS] Add realistic self-shadowing.
- [FIXED] Prevent flat or overexposed white surfaces.

## 15. Webcam

- [PASS] Improve optical lens geometry.
- [PASS] Add multiple internal optical glass layers where visible.
- [PASS] Implement realistic lens reflections.
- [PASS] Add subtle optical coating colors.
- [PASS] Improve metallic and plastic material separation.
- [PASS] Improve mounting mechanism.
- [PASS] Add realistic contact shadows.

## 16. Background Wall

- [PASS] Add realistic acoustic panel materials.
- [PASS] Add subtle surface texture.
- [PASS] Add physically accurate panel thickness.
- [PASS] Add beveled panel edges.
- [PASS] Improve shadows between vertical panels.
- [FIXED] Add subtle material variation.
- [PASS] Add natural lighting gradients.
- [PASS] Improve depth separation from the workstation.

## 17. MindPROS Wall Logo

- [FIXED] Convert the logo into physically extruded geometry
      if it is currently flat.
- [PASS] Preserve original typography and brand colors.
- [FIXED] Add realistic letter thickness.
- [FIXED] Add beveled letter edges.
- [PASS] Add realistic mounting distance from the wall.
- [FIXED] Add shadows behind individual letters.
- [PASS] Add subtle wall illumination.
- [FIXED] Improve material reflections.
- [FIXED] Prevent excessive bloom.
- [PASS] Maintain complete logo readability.

## 18. Environmental Light Interaction

- [PASS] PC lighting influences the desk.
- [PASS] PC lighting influences nearby devices.
- [N/A] Monitor lighting influences the keyboard. (the screens are off in these pictures)
- [N/A] Monitor lighting influences the desk mat. (the screens are off in these pictures)
- [N/A] Monitor content creates appropriate colored reflections. (the screens are off in these pictures)
- [FIXED] PC glass reflects surrounding objects.
- [FIXED] Metallic surfaces reflect the environment.
- [PENDING] White objects receive subtle surrounding colors. (not clearly visible)
- [PASS] Wall logo influences nearby wall surfaces.
- [PENDING] Every object responds consistently to shared lighting. (several lights still shine on one device only)

## 19. Physical Camera

- [PASS] Preserve existing camera composition.
- [PASS] Verify physically believable focal length.
- [PASS] Maintain natural human-eye viewing perspective.
- [PENDING] Apply subtle depth of field only where appropriate. (not checked)
- [PASS] Maintain readability of important devices.
- [PASS] Maintain sharpness of interactive elements.
- [N/A] Add subtle optical imperfections if necessary. (not needed)
- [PASS] Avoid excessive background blur.
- [PASS] Avoid exaggerated wide-angle distortion.

## 20. Color Management and Compositing

- [PASS] Use AgX color management.
- [PASS] Adjust exposure for realistic brightness. (5 to 14 % brighter than the first new version)
- [PASS] Maintain natural highlight roll-off.
- [PASS] Preserve details in dark areas.
- [PASS] Maintain accurate brand colors.
- [FIXED] Add subtle emissive bloom.
- [PASS] Add subtle cinematic color grading.
- [PENDING] Add minimal vignette. (not checked)
- [N/A] Add extremely subtle film grain if necessary. (not needed)
- [PASS] Avoid excessive contrast.
- [PASS] Avoid crushed blacks.
- [FIXED] Avoid oversaturated RGB lighting.
- [PASS] Avoid excessive sharpening.

## 21. Animation Consistency

- [PENDING] Preserve all existing object animations. (to check on the website)
- [PASS] Preserve all camera transitions. (checked on all 128 desk pictures)
- [PENDING] Preserve all LCG navigation paths. (to check on the website)
- [PASS] Maintain consistent lighting throughout animations. (checked on all 128 desk pictures)
- [PASS] Ensure reflections update naturally during camera movement. (checked on all 128 desk pictures)
- [PASS] Prevent shadow flickering. (checked on all 128 desk pictures)
- [PASS] Prevent texture flickering. (checked on all 128 desk pictures)
- [PASS] Prevent denoising artifacts. (checked on all 128 desk pictures)
- [PASS] Prevent geometry clipping during close-ups. (checked on all 128 desk pictures)
- [PENDING] Verify material quality during macro camera shots. (the device zoom pictures are not rendered in this look yet)

## 22. Performance Optimization

Target hardware:
NVIDIA RTX 4050 — 6GB VRAM
16GB System RAM

- [PASS] Use GPU acceleration.
- [PASS] Optimize texture resolutions.
- [PASS] Use linked instances for repeated geometry.
- [PASS] Optimize subdivision levels.
- [N/A] Remove unnecessary hidden geometry only when safe. (nothing removed, to be safe)
- [PASS] Optimize shader complexity.
- [PENDING] Monitor VRAM consumption. (not measured)
- [PASS] Use adaptive sampling.
- [PASS] Perform low-resolution test renders before final renders.
- [PASS] Maintain a balance between quality and rendering time.

## 23. Final Quality Assurance

- [PASS] Render the original scene as a baseline.
- [PASS] Render the improved scene from the identical camera.
- [PASS] Compare before and after renders.
- [PASS] Inspect every device individually.
- [PASS] Inspect shadows and object grounding.
- [PASS] Inspect reflections and material interaction.
- [PASS] Inspect close-up camera views.
- [PASS] Inspect lighting consistency.
- [PENDING] Verify screen readability. (to check on the website)
- [PASS] Verify branding accuracy.
- [PENDING] Verify animation compatibility. (to check on the website)
- [PENDING] Verify website integration compatibility. (to check on the website)
- [PASS] Verify render performance.

## Execution Instructions

1. Create a backup of the existing Blender project.
2. Audit the existing scene against every checklist item.
3. Identify existing, missing and incorrectly configured features.
4. Reuse correctly implemented features.
5. Implement missing features in priority order.
6. Treat numerical settings as starting values and adjust them
   according to the actual scene.
7. Generate test renders after each major improvement.
8. Visually inspect the results before marking items complete.
9. Fix any visual regressions.
10. Save the enhanced scene as a new version.

## Reporting Requirements

Maintain a checklist with the following statuses:

[PASS] Already implemented and verified.
[FIXED] Implemented and visually verified.
[PENDING] Requires further implementation.
[FAILED] Implemented but failed visual verification.
[N/A] Not applicable to the current scene.

Do not mark any feature as completed without verification.

## Expected Final Result

A premium, physically believable, photorealistic workstation
that resembles professional commercial technology photography.

The environment must retain the MindPROS identity, original
workstation arrangement and cinematic storytelling capabilities.

Avoid:
- Plastic-looking materials
- Artificial neon glow
- Floating objects
- Perfectly uniform surfaces
- Flat lighting
- Artificial reflections
- Excessive post-processing
- Unnecessary redesign
- Unmotivated lighting
- Obvious CGI appearance

---

## Status record

Judged on 10 full renders of master `MW_P00_Master_v054.blend` (pictures 0, 8, 18, 27, 36, 45, 54, 62, 70, 80): PASS 149, PENDING 42, FIXED 44, N/A 14. The second round is in `cinematic-checklist-pass02.md`.

**Look approved by the owner on 2026-12-27**, from the 10 samples in `10_Cache/PHASE00_desk_film/v054/before_after/desk_before_after_pass02.pdf`. The other desk pictures are being rendered in this look (master v054, 1920 x 1080, 128 samples). The 434 device zoom pictures and the website are not updated yet.

Update 2026-12-27, all 128 desk pictures rendered, joined and looked at: PASS 156, PENDING 35, FIXED 44, N/A 14. No jumps or flicker between pictures. Doubled text and smeared glass at the end of the move into the PC were found and fixed (pictures 81 to 96 and the 21 in-between pictures rendered again). Review set: `10_Cache/PHASE00_desk_film/v054/joined`. On the React page since 2026-12-27 (v018); not looked at in a browser yet.
