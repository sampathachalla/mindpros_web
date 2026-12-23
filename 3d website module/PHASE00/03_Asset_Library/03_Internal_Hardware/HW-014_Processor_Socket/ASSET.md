# HW-014 Processor Socket

Status: approved by the owner on 2026-12-23 (v002). See state.json.
Current: v002 (`04_Blender/HW-014_v002.blend`, GLB `11_Exports/GLB/HW-014_v002.glb`). v001 is superseded.

- v002: contacts, keys and load plate matched to the processor HW-001 v004 (v001 was 0.02 mm off per contact and the plate sat above the lid).

- Processor socket, open: contacts, frame, load plate and lever. Plate and lever are separate objects with their origin on the hinge.
- Size: 70.03 x 93.68 x 63.66 mm. Standard sizes: contacts, keys and opening follow the processor of this project (HW-001 v004: 40 x 40 mm, 0.9 mm pitch).
- Estimates: contact count and pitch 0.88 mm, frame, load plate, lever, screws.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: contacts, lever, load_plate, retention, socket_body.
- Anchors: CPU_SEAT, CPU_PLATE_HINGE, CPU_LEVER_HINGE.
- Triangles: 46,656.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-014 --out vNNN --glb-out`; previews `render_hw.py`.
