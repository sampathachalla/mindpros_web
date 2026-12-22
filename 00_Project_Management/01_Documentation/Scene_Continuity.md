# Scene continuity

**Read when:** starting a scene (read the predecessor's `exit_state.json`), finishing a scene (write `exit_state.json`), and building any transition.

The exit state of a scene is the entry state of its continuous successor. Successors follow the narrative order in `component_registry.json`, and across LCGs they go through the sequential transitions in `transition_registry.json`.

## Recorded in `entry_state.json` / `exit_state.json` (and transition `source_state.json` / `destination_state.json`)
| Field | Content |
|---|---|
| `camera_position`, `camera_rotation` | world transform of the active camera (metres, quaternion or Euler XYZ in degrees) |
| `focal_length_mm`, `focus_distance_m`, `aperture_fstop` | lens state |
| `object_transforms` | transforms of every object whose state differs from the master workstation |
| `device_activation_state` | which devices or screens are on, and their illumination levels |
| `material_state` | animated material parameters (emission strength, colours) |
| `lighting_state` | per-light energy and colour, and the world strength |
| `signal_state` | signal and pulse activation and progress |
| `simulation_state` | particle or simulation frame and cache reference, where relevant |
| `environment_version` | master workstation version or checkpoint used |
| `asset_versions` | `{asset_id: version}` of the referenced assets |
| `animation_timing` | frame range, fps, and the frame where the state is sampled |

Set `"defined": true` once the values are filled from Blender (sample them with bpy at the exit frame and do not type them by hand). A successor whose entry state doesn't match its predecessor's exit state fails continuity validation.

## Interactive navigation
- Each detail link has its own transition (`TR_<source>_to_<page>`) but reuses the single destination component (P10-C01…, P11-C01…). AI Services and IT Staffing are never duplicated.
- Each transition keeps the source context and `return_path` (`returns_to`, `retain_source_context`) so the return animation goes back to the original source state.
- Return transitions are created with `create_transition.py RETURN <dest> <source>`.
