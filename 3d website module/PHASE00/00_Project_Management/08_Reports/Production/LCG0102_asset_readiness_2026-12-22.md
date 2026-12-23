# Scenes 00–13 (LCG0102.md): asset readiness, 2026-12-22

Source: `01_Documentation/Source_Documents/LCG0102.md`. Audit: read-only object list of `MW_P00_Master_v039.blend` (AST_002_PC_Tower, 317 objects). The approved PC v034 / desk v039 are not changed: detailed parts go into the LCG shot files only.

| Scene | Needs | In the approved PC | Verdict |
|---|---|---|---|
| 00 Workstation | desk, spinning fans, glass bevel | all present, fan rotors separate | READY |
| 01 Entering the PC | corner display, glass, interior | present; desk-to-PC zoom exists (fly_to.py, web v009 zoom/pc) | READY (camera work only) |
| 02 PC overview | pump, RAM, board, loop, GPU, power lead legible up close | board = plain plate (284 tris), radiator = box (56 tris) | BUILD board detail, radiator |
| 03 Pump lift | pump, tubes with slack, lid engraving | pump 7.3k tris OK; tubes static mesh | BUILD curve tubes with hooks |
| 04 CPU layers | lid, die, substrate up close | boxes (12–44 tris each) | BUILD HW-001 v002 |
| 05 Socket | lever, load plate, frame, contacts, rig | socket 64 tris, lever 12 tris | BUILD HW-014 (v001 exists, unreviewed) + rig |
| 06 Signal routes | board traces to RAM, GPU, pump, power | none on the board | BUILD HW-002 / HW-011 (v001 exist, unreviewed) |
| 07 Memory | RAM edge, three light zones | HW-004 v001, 11 objects | READY (emission zones) |
| 08 Cooling loop | pump inlet, tube flow, radiator fins, roof fans | radiator box | BUILD radiator; fans: HW-007 approved |
| 09 GPU regions | shroud, fans, cutaway internals | shell only, no board, chip or memory | BUILD GPU internals |
| 10 Power | 16-pin plug, pins, braided leads, PSU optional | power port 108 tris; braided bundles OK; PSU 12 tris | BUILD 16-pin plug/socket (HW-015 v001 exists, unreviewed); PSU optional |
| 11 Exit | reuse 01/02 | — | READY after 02 |
| 12 Crossing | desk, Codex | approved | READY |
| 13 Codex | DEV-001, six keys | approved | READY |

Unreviewed v001 files of HW-002, HW-006, HW-009 to HW-015 (built 22:04–22:08 by another process) are candidates; they need the owner's review before use.

References requested: REF-PCINT-01, REF-HW-001-01, REF-HW-003-01, REF-HW-008-01, REF-HW-015-02 (new) plus REF-HW-002-01/02, REF-HW-010-01, REF-HW-014-01, REF-HW-015-01 (earlier); motion FLOW-P01-C01-01 (pump lift), FLOW-P02-C02-01 (socket).
