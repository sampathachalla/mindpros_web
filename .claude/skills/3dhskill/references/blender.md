# Blender notes

Run headless: `blender -b BASE.blend --factory-startup --python-exit-code 3 -P build.py -- args`. With `--factory-startup`, turn OptiX on in the script through the Cycles add-on preferences.

## Build script

- Work in the asset's own space with small frames (left side, front, top, angled corner) so parts can be placed with flat (u, v) numbers read from the measurements.
- Move parts that belong together by one number, so they cannot drift apart.
- Add outlines as polygons measured in the photo, then a small bevel.
- Remove near-duplicate points before turning a polyline into a ribbon; they create long mitre spikes.
- Link images with a path relative to the `.blend`. An absolute path fails the project check.

## Materials

- Match the real material: plastic, coated metal, bare metal, glass, fabric and wood differ mostly in roughness and highlight shape, less in colour.
- Light surfaces: keep white around 0.7 to 0.8; pure 1.0 looks flat and burns out.
- Add fine texture at the real scale (powder coat, brushed lines, wood grain, weave), barely visible.
- Black plastic and powder coat: base colour about 0.004 to 0.012, roughness 0.35 to 0.5. True 0 looks like a hole, 0.03 already looks grey.
- Black parts that still look washed out usually have a specular or metallic problem, not a colour problem. Lower Specular IOR Level (0.05 to 0.3) and set Metallic to 0.
- Brushed round metal: metallic, anisotropic, radial tangent, dark base (about 0.25).
- Thin glass: mix Transparent with a sharp mirror by Fresnel (IOR 1.5), mirror reduced to about a third for coated glass. Real refraction on 4 mm glass adds noise and hides lamps badly.

## Light

The values here suit a dark scene with coloured light. For a bright or daylight look, follow the reference: one main direction, soft fill, clear contact shadows.

- For a dark look: many small lights, little general light. Deep blacks between them make the picture feel cinematic.
- AgX turns strong blue pale. Use a deeper blue and a lower strength (for example colour 0, 0.27, 1 at 0.85) instead of raising brightness.
- Light strips: dark housing, soft coloured diffuser, thin brighter core.
- Use light linking so inside lamps light only the asset, not its glass and not the surroundings. Surfaces behind the parts should receive very little.
- Lamps should not be visible to the camera or through glass.
- Tune colour and light on a saved copy with a short script (about 10 seconds a try), then move the final values into the build script.

## Renders while working

- Shape: Workbench. Light: one EEVEE frame. Glass and materials: one Cycles frame, 1280 px at most, 16 to 32 samples, denoised.
- One GPU render at a time. CPU checks can run beside it.
- For an inspection view, hide other items from camera and glossy rays, so they do not reflect in the glass. Say so when you show the picture.
