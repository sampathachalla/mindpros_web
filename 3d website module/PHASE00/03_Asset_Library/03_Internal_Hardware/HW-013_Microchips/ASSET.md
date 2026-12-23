# HW-013 Microchips

Status: v002 approved by the owner (2026-12-23).
Current: v002 (`04_Blender/HW-013_v002.blend`, GLB `11_Exports/GLB/HW-013_v002.glb`). v001 is superseded.

- v002: more realistic at the owner's request: moulded bodies with parting line, laser marks, bent legs with solder, mirror die with sealant edge, on a piece of circuit board. The sample board is a separate object and can be hidden.

- Set of chips: controller with legs, chipset with bare die, memory chip, three small chips.
- Size with the sample board: 56.02 x 44.32 x 3.75 mm. Standard sizes: leg pitches 0.5, 0.95 and 1.27 mm, ball pitch 0.8 mm; SO8 3.9x4.9 mm, QFP 14x14 mm.
- Estimates: chipset layout, body heights, print, sample board.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: bios_so8, chipset, memory_bga, power_controller, qfp_controller, regulator_sot, sample_board, small_parts.
- Anchors: CHIP_MAIN.
- Triangles: 294,302.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-013 --out vNNN --glb-out`; previews `render_hw.py`.
