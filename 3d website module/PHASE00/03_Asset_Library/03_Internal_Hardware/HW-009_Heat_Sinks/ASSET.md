# HW-009 Heat Sinks

Status: approved by the owner on 2026-12-23 (v001). See state.json.
Current: v001 (`04_Blender/HW-009_v001.blend`, GLB `11_Exports/GLB/HW-009_v001.glb`).

- Heat sinks and covers of the board: left and top power sinks with heat pipe, two SSD covers, chipset cover.
- Size: 213.0 x 292.5 x 16.55 mm. Standard sizes: none.
- Estimates: all sizes; outlines and heights are those of the approved PC board.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: chipset_cover, heat_pipe, m2_cover_mid, m2_cover_top, vrm_left, vrm_top.
- Anchors: HS_VRM_LEFT, HS_VRM_TOP, HS_CHIPSET, HS_PIPE.
- Triangles: 16,900.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-009 --out vNNN --glb-out`; previews `render_hw.py`.
