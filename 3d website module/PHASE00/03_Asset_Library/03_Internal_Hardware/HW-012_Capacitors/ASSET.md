# HW-012 Capacitors

Status: v002 approved by the owner (2026-12-23).
Current: v002 (`04_Blender/HW-012_v002.blend`, GLB `11_Exports/GLB/HW-012_v002.glb`). v001 is superseded.

- v002: more realistic at the owner's request: wrapped metal ends, solder, printed tops, drawn metal, on a piece of circuit board. The sample board is a separate object and can be hidden.

- Set of capacitors: three metal cans, one tantalum block, three ceramic sizes, one resistor.
- Size with the sample board: 45.02 x 29.12 x 12.05 mm. Standard sizes: SMD sizes 1210, 0805, 0402 (3.2x2.5, 2.0x1.25, 1.0x0.5 mm); cans 6.3, 8 and 10 mm; tantalum 7.3x4.3 mm.
- Estimates: heights, can groove, base shape, sample board, print.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: ceramic_0402, ceramic_0805, ceramic_1210, polymer_can_10mm, polymer_can_6mm, polymer_can_8mm, resistor_0805, sample_board, tantalum_block.
- Anchors: CAP_MAIN.
- Triangles: 68,284.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-012 --out vNNN --glb-out`; previews `render_hw.py`.
