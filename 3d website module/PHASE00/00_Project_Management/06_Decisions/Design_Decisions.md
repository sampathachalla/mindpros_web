# Design decisions

No design decisions are approved yet. Proposals awaiting the owner:
- Subassembly parents inferred from names (for example CAB-002..007 under CAB-001, DEV-003 under DEV-002, PER-004/005 under PER-001): `project_definition.json` → `proposed_subassemblies`.
- World origin at the desk top front-edge centre, with the viewer looking toward +Y (`Coordinate_System.md`).
- Duplicate sub-collection names are prefixed with their parent (`CODEX_MICRO.ENCLOSURE`), because Blender collection names are unique per file.
- Detail links enter P10, P11, P03 and P05 at their first component (P10-C01, P11-C01, P03-C01, P05-C01).
