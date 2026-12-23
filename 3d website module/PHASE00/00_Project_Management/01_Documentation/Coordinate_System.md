# Coordinate system and units

| Item | Convention | Status |
|---|---|---|
| Up axis | +Z (Blender, Sculta, Hullyeah) | fixed |
| Units | metres in Blender (scale 1.0). Sculta scripts declare `units("mm")` | fixed |
| glTF interchange | Y-up metres, converted automatically on import and export | verified |
| Frame rate | 30 fps. Set the scene to 30 fps **before** importing animated glTF | verified |
| World origin | floor Z=0, directly below the desk centre; +X camera right, +Y toward the wall (Phase 00 brief, 2026-12-22) | **SET BY OWNER BRIEF** |
| Viewer direction | the default camera looks toward +Y | **PROPOSED** |
| Asset origins | at the physical base or mounting point of each asset | **PROPOSED** |

Proposed items are confirmed when the workstation layout is approved, and recorded in `06_Master_Workstation/01_Layout/coordinate_system.json`.
