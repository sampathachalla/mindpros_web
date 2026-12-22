# Quality standards

- Geometry: watertight and manifold where solid (Sculta strict mode, Hullyeah `assert watertight`), named parts, real-world dimensions from verified sources, no hidden self-intersections (Hullyeah `audit`), sensible density (no unnecessary subdivision).
- Interchange: GLB checked with `production/tools/glb_inspect.py`. Blender import is checked for hierarchy, dimensions, UVs, normals and material slots.
- Materials: library materials only, physically plausible values, 1K textures in development and 2K+ only for approved hero assets.
- Previews: the right profile for the question (P01–P05). Use contact sheets for comparisons, with outputs saved by path.
- Approvals: only the owner approves. Checkpoints are marked approved only with `--approved-by`, and approved checkpoints are read-only.
- Renders: no final rendering before the relevant approvals. Final frames are validated for missing frames, NaNs and black frames before encoding.
- Data: all JSON validates (`validate_structure.py`), with no fabricated dimensions, approvals, benchmarks or paths.
