# MindPROS — Photorealism Enhancement Pass 02

## Objective

Improve the existing workstation render to achieve premium commercial
product photography quality.

The current composition, lighting direction, exposure and environment
are satisfactory. Focus primarily on material realism, manufacturing
details, reflections and physical interactions between objects.

Inspect the existing Blender scene before making changes.

## 01. Preserve Existing Improvements

- [PASS] Preserve the current camera position and framing.
- [PASS] Preserve all object positions and orientations. (only the two white cables were bent)
- [PASS] Preserve the existing lighting direction.
- [PASS] Preserve the current overall exposure. (5 to 14 % brighter on average)
- [PASS] Preserve the dark cinematic environment.
- [PASS] Preserve the existing MindPROS branding.
- [PENDING] Preserve all animations and interactive functionality. (the website is unchanged and was not tested)
- [PASS] Do not redesign or replace existing devices.
- [PASS] Do not introduce additional decorative objects.

## 02. Monitor Realism — CRITICAL

Current issue:
Both monitors look like perfectly black rectangular surfaces.

Required improvements:

- [FIXED] Implement realistic anti-glare display glass.
- [FIXED] Add subtle environmental reflections.
- [N/A] Add soft reflections of the keyboard and desk. (the keyboard is outside the reflection angle of the main screen; the left screen does reflect the Codex pad and the PC)
- [FIXED] Add physically accurate Fresnel reflections.
- [PENDING] Introduce subtle roughness variation. (added, too faint to see)
- [FIXED] Add realistic display panel depth.
- [FIXED] Improve bezel thickness and edge bevels.
- [PENDING] Add subtle dust visible only at grazing angles. (added, too faint to see)
- [PASS] Preserve deep black levels.
- [PENDING] Ensure reflections remain subtle when screens are active. (needs a check with the screens on)
- [PENDING] Keep the monitors ready for existing website content. (screen surfaces are unchanged; not checked on the website)

Suggested starting values:

- Roughness: 0.15–0.30
- IOR: 1.45–1.52
- Metallic: 0.0

Avoid mirror-like reflections and completely black flat surfaces.

## 03. PC Cabinet Glass — CRITICAL

Current issue:
The glass lacks realistic optical depth and environmental interaction.

Required improvements:

- [FIXED] Implement physically accurate tempered glass.
- [PASS] Add 3–4 mm physical glass thickness where appropriate. (3 mm)
- [FIXED] Implement Fresnel reflections.
- [FIXED] Implement accurate transmission and refraction.
- [FIXED] Add subtle edge tint.
- [FIXED] Reflect surrounding monitors and desk equipment
      wherever physically visible.
- [PENDING] Add subtle roughness variation. (added, too faint to see)
- [PENDING] Add microscopic fingerprints and smudges. (added, too faint to see)
- [FIXED] Improve separation between glass and internal hardware.
- [PASS] Add realistic glass mounting gaps.
- [FIXED] Preserve visibility of internal components.

Suggested starting values:

- Transmission Weight: 1.0
- IOR: 1.50
- Roughness: 0.02–0.08
- Metallic: 0.0

## 04. PC RGB Lighting — CRITICAL

Current issue:
Blue lighting resembles digitally drawn outlines.

Required improvements:

- [FIXED] Replace flat-looking emissive strips with physical
      LED channels and translucent diffusers.
- [FIXED] Add realistic light diffusion.
- [FIXED] Add gradual brightness falloff.
- [PASS] Illuminate nearby internal hardware.
- [PASS] Add subtle blue reflections on glass.
- [FIXED] Add subtle blue light spill onto the desk.
- [PASS] Add reflections on metallic chassis components.
- [FIXED] Improve fan blade visibility.
- [PENDING] Improve fan housing materials. (better lit, but the material is the same)
- [PASS] Separate illuminated components from reflective components.
- [FIXED] Reduce excessive saturation where necessary.

Avoid uniform neon outlines and excessive bloom.

## 05. Starlink Router — HIGH PRIORITY

Current issue:
The router looks like a simple white rectangular block.

Required improvements:

- [FIXED] Improve matte white ABS plastic material.
- [PENDING] Add microscopic plastic grain. (added, too faint to see)
- [PENDING] Add subtle roughness variation. (added, too faint to see)
- [PASS] Improve edge bevels.
- [FIXED] Add realistic manufacturing seams.
- [PENDING] Improve stand thickness and geometry. (only a small bevel added)
- [PENDING] Improve enclosure depth. (depth not changed)
- [PENDING] Add realistic cable connection details. (not changed)
- [FIXED] Improve natural cable curvature.
- [PENDING] Add subtle self-shadowing. (not clearly visible)
- [PASS] Improve separation between the stand and enclosure.
- [PASS] Add controlled edge highlights.

Suggested starting values:

- Roughness: 0.40–0.60
- Metallic: 0.0
- IOR: 1.46

## 06. NVIDIA DGX Spark — HIGH PRIORITY

Current issue:
The device appears like a basic rectangular metallic box.

Required improvements:

- [FIXED] Improve brushed aluminum material.
- [FIXED] Implement directional anisotropic reflections.
- [FIXED] Add microscopic machining lines.
- [PASS] Improve ventilation grille geometry.
- [PASS] Improve recessed openings.
- [PENDING] Add realistic panel gaps. (hairline added, hard to see at this size)
- [PASS] Add accurate edge chamfers.
- [FIXED] Improve metallic reflection gradients.
- [PENDING] Add subtle surface imperfections. (added, too faint to see)
- [PASS] Improve contact shadows.
- [PASS] Preserve the existing product color and design.

Suggested starting values for exposed metal:

- Metallic: 1.0
- Roughness: 0.25–0.40
- Anisotropy: 0.30–0.60

## 07. Mechanical Keyboard

- [PASS] Improve individual keycap bevels.
- [PENDING] Add realistic PBT plastic micro-texture. (added, too faint to see)
- [PENDING] Add subtle keycap roughness variation. (added, too faint to see)
- [PASS] Improve keycap surface curvature.
- [PASS] Improve individual keycap legends.
- [PASS] Add realistic shadows between keys.
- [FIXED] Improve aluminum chassis material.
- [PASS] Improve separation between keys and chassis.
- [PENDING] Add subtle environmental color reflections. (not clearly visible)
- [PASS] Preserve the original keyboard layout.

## 08. Mouse

- [PASS] Improve ergonomic surface curvature.
- [PENDING] Add microscopic plastic texture. (added, too faint to see)
- [PASS] Differentiate rubber, plastic and metallic materials.
- [PASS] Improve scroll wheel details.
- [PASS] Add realistic button separation.
- [PASS] Improve manufacturing seams.
- [PENDING] Add subtle contact-area wear. (added, too faint to see)
- [PASS] Improve specular highlights.
- [PASS] Improve grounding on the desk mat.

## 09. Codex Micro

- [FIXED] Improve translucent enclosure material.
- [PASS] Add realistic refraction and internal reflections.
- [PASS] Improve button geometry.
- [PASS] Add individual button shadows.
- [FIXED] Improve internal light diffusion.
- [PENDING] Add subtle plastic surface texture. (added, too faint to see)
- [PENDING] Improve USB-C connection details. (not changed)
- [FIXED] Reduce any unnatural glowing appearance.

## 10. Desk and Desk Mat

### Desk

- [PASS] Add subtle directional surface grain.
- [PASS] Improve roughness variation.
- [PENDING] Add microscopic surface imperfections. (not clearly visible)
- [PASS] Add subtle reflections from nearby devices.
- [PASS] Improve reflections beneath the PC cabinet.
- [PASS] Avoid excessive glossiness.

### Desk Mat

- [PASS] Add realistic woven fabric texture.
- [PASS] Implement fine fabric normal mapping.
- [FIXED] Add stitched border geometry.
- [PASS] Add realistic edge thickness.
- [PENDING] Add subtle fabric roughness variation. (added, too faint to see)
- [PASS] Improve contact shadows around the perimeter.
- [PASS] Ensure the material appears physically different from the desk.

Suggested fabric roughness: 0.70–0.90.

## 11. Background Wall

- [FIXED] Add subtle material variation between panels.
- [PASS] Improve acoustic panel surface texture.
- [PASS] Add small edge bevels.
- [PASS] Improve shadow depth between panels.
- [PASS] Introduce natural reflection gradients.
- [PASS] Preserve the existing architectural alignment.
- [FIXED] Avoid perfectly uniform material response.

## 12. MindPROS Wall Logo

- [FIXED] Improve physical extrusion depth.
- [FIXED] Add realistic beveled letter edges.
- [FIXED] Improve metallic and painted material separation.
- [FIXED] Add subtle mounting shadows behind letters.
- [FIXED] Improve interaction with wall lighting.
- [PASS] Preserve exact typography and branding.
- [FIXED] Avoid excessive illumination and glow.

## 13. Environmental Interaction

- [PENDING] Ensure all objects share the same lighting environment. (several lights still shine on one device only)
- [PASS] Improve indirect diffuse illumination.
- [PASS] Improve physically accurate color bleeding.
- [FIXED] Improve reflections between nearby objects.
- [FIXED] Ensure PC illumination influences surrounding surfaces.
- [N/A] Ensure active monitors illuminate nearby equipment. (the screens are off in these pictures)
- [PASS] Improve contact shadows wherever physically necessary.
- [PASS] Preserve natural shadow softness.
- [FIXED] Use reflection cards where necessary to create
      professional product photography highlights.

## 14. Micro-Surface Realism

Apply according to material type and physical scale.

- [PASS] Procedural noise.
- [PASS] Roughness maps.
- [N/A] Normal maps. (bump textures are used instead)
- [PASS] Bump maps.
- [PENDING] Micro-scratches. (not added)
- [PENDING] Subtle fingerprints. (added, too faint to see)
- [PENDING] Fine dust particles. (added, too faint to see)
- [PENDING] Manufacturing imperfections. (not clearly visible)
- [PASS] Material-specific specular response.
- [PASS] Accurate texture scale.
- [FIXED] Fresnel edge reflections.

All imperfections must remain extremely subtle.
Maintain a clean, premium, professionally maintained workstation.

## 15. Final Rendering and Verification

- [PASS] Use Cycles path tracing.
- [PASS] Use NVIDIA OptiX GPU acceleration when available.
- [PASS] Enable adaptive sampling.
- [PASS] Enable high-quality denoising.
- [PASS] Use AgX color management.
- [PASS] Render a 1920 × 1080 test image.
- [PENDING] Render individual close-ups of important devices. (the close-ups are enlarged parts of the full pictures, not their own renders)
- [PASS] Compare against the previous render.
- [PASS] Check material response at different viewing angles.
- [PASS] Check reflection consistency during camera movement. (checked on all 128 desk pictures)
- [PASS] Check for noise and denoising artifacts.
- [PASS] Optimize for RTX 4050 with 6GB VRAM.

## Implementation Rules

1. Audit existing materials and geometry before modifying them.
2. Create a backup of the existing Blender project.
3. Reuse correctly implemented features.
4. Treat all suggested numerical values as starting points.
5. Use physically accurate material properties.
6. Prioritize changes visible from the primary camera.
7. Use additional geometry for close-up assets where necessary.
8. Avoid unnecessary increases in rendering time.
9. Do not simulate realism using excessive post-processing.
10. Save the improved project as a separate version.

## Execution Priority

Phase 01 — Monitor glass and PC glass
Phase 02 — PC RGB diffusion and internal lighting
Phase 03 — Router and DGX Spark material improvements
Phase 04 — Keyboard, mouse and Codex Micro details
Phase 05 — Desk and fabric materials
Phase 06 — Environmental reflections and interactions
Phase 07 — Background and wall logo refinement
Phase 08 — Final rendering and visual verification

## Completion Report

For every checklist item, provide one of the following statuses:

[PASS]    Already implemented and verified.
[FIXED]   Improved and visually verified.
[PENDING] Requires additional work.
[FAILED]  Did not achieve the expected visual result.
[N/A]     Not applicable.

Do not mark an item as complete solely because a shader,
texture or setting has been added. Verify its visible contribution
in the rendered image.

## Final Visual Target

The final image should resemble a professionally photographed
premium technology workstation captured using a full-frame
camera in a controlled architectural photography studio.

Maintain realistic materials, subtle imperfections, believable
reflections, accurate physical scale and natural light interaction.

The viewer should struggle to distinguish the rendered
environment from an actual photograph.

---

## Status record

2026-12-27, master `MW_P00_Master_v054.blend`, judged on 10 full renders (pictures 0, 8, 18, 27, 36, 45, 54, 62, 70, 80) and 8 close-ups. PASS 74, PENDING 32, FIXED 42, N/A 3.

**Look approved by the owner on 2026-12-27**, from the 10 samples in `10_Cache/PHASE00_desk_film/v054/before_after/desk_before_after_pass02.pdf`. The other desk pictures are being rendered in this look (master v054, 1920 x 1080, 128 samples). The 434 device zoom pictures and the website are not updated yet.

Update 2026-12-27, all 128 desk pictures rendered, joined and looked at: PASS 75, PENDING 31, FIXED 42, N/A 3. No jumps or flicker between pictures. Doubled text and smeared glass at the end of the move into the PC were found and fixed (pictures 81 to 96 and the 21 in-between pictures rendered again). Review set: `10_Cache/PHASE00_desk_film/v054/joined`. On the React page since 2026-12-27 (v018); not looked at in a browser yet.
