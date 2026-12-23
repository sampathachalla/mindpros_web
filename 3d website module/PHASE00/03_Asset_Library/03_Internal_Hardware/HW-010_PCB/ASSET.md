# HW-010 PCB

Status: approved by the owner on 2026-12-23 (v002). See state.json.
Current: v002 (`04_Blender/HW-010_v002.blend`, GLB `11_Exports/GLB/HW-010_v002.glb`). v001 is superseded.

- v002: socket moved 2 mm to the pump centre of the approved PC, four pump screw holes added.

- Bare circuit board: copper layers visible at the edge, tracks, vias, pads, print.
- Size: 244.02 x 305.02 x 1.74 mm. Standard sizes: ATX board 305 x 244 mm, 1.6 mm thick.
- Estimates: hole places (as in the approved PC), track plan, pads.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: board, pads, silkscreen, traces, vias.
- Anchors: PCB_CPU, PCB_CHIPSET.
- Triangles: 587,964.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-010 --out vNNN --glb-out`; previews `render_hw.py`.
