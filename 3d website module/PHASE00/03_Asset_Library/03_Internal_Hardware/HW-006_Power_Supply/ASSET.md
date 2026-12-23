# HW-006 Power Supply

Status: approved by the owner on 2026-12-23 (v001). See state.json.
Current: v001 (`04_Blender/HW-006_v001.blend`, GLB `11_Exports/GLB/HW-006_v001.glb`).

- ATX power supply with modular panel, mains socket, switch, honeycomb air outlet, fan and wire grille. The rotor is a separate object and spins about local Z.
- Size: 150.3 x 145.27 x 88.62 mm. Standard sizes: ATX power supply 150 x 86 mm, here 140 mm deep.
- Estimates: socket layout, fan grille, honeycomb, labels; 1000 W is a placeholder.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: back, case, fan_frame, grille, modular_sockets, panel, panel_print, rotor, screws, side_label, switch.
- Anchors: PSU_FAN, PSU_PANEL, PSU_MAINS.
- Triangles: 125,728.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-006 --out vNNN --glb-out`; previews `render_hw.py`.
