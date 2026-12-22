# Checkpoint policy

**Read when:** saving a checkpoint (workflow Step 10), handling a modification request, or restoring.
Tools: `09_Automation/06_Checkpoint_Manager/` (`create_checkpoint.py`, `validate_checkpoint.py`, `restore_checkpoint.py`, `compare_checkpoints.py`). In Blender: `05_Blender/02_Scripts/Utilities/save_checkpoint.py` (a versioned `.blend` copy).

## Component and scene checkpoints
| Checkpoint ID (registered) | Meaning |
|---|---|
| `CP01_Concept_Approved` | concept and references |
| `CP02_Geometry_Approved` | geometry and composition |
| `CP03_Materials_Approved` | materials and textures |
| `CP04_Lighting_Approved` | lighting |
| `CP05_Camera_Approved` | camera choreography |
| `CP06_Animation_Approved` | object animation |
| `CP07_Effects_Approved` | effects and compositing |
| `CP08_Final_Approved` | final validation |

The `_Approved` suffix is the registered ID and **does not mean approved**. Approval is only the `approved` flag, set with `--approved --approved-by <owner>` after the owner explicitly approves, followed by `update_registry.py status <ID> APPROVED --user-approved`. Assets use A01–A08 and the master workstation uses MW01–MW10 (`project_definition.json`).

## Every checkpoint contains
Source definitions, relevant Python scripts, dependency versions (`dependency_versions.json`), the essential Blender state (`.blend` stored once by hash in `13_Archive/Checkpoint_Store` when it exceeds 2 MB), preview references (`previews/`), validation results and completion status (`notes.md`), and pending design decisions (`notes.md`). Each is a versioned folder `<CP_ID>/vNNN`, never overwritten. Approved checkpoints are read-only. Use `WIP` for intermediate saves.

## Modification requests
1. Find the **earliest affected checkpoint** (for example, a camera change means CP05).
2. Keep every checkpoint before it, and keep later ones unless they depend on the change.
3. Snapshot the current state (`create_checkpoint.py <ID> WIP`, or `restore` does it automatically).
4. Change only the affected operation (for example, the camera script), then re-validate the dependent effects (depth of field, focus, compositing, continuity).
5. Regenerate only the affected previews, save a new version of the affected checkpoint, and compare with `compare_checkpoints.py`.
6. Never restart the whole component. Never mark anything approved automatically.
