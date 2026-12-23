# HW-002 Motherboard

Status: v003 approved by the owner on 2026-12-23 (`04_Blender/HW-002_v003.blend`, approved close-up capacitors and chips at the same places). v002 was approved before it.
Current: v002 (`04_Blender/HW-002_v002.blend`, GLB `11_Exports/GLB/HW-002_v002.glb`). v001 is superseded.

- v002: new socket HW-014 v002, capacitors and small parts moved clear of the pump screws.

- Full ATX board: tracks, socket, four memory slots, three expansion slots, power stages, capacitors, chips, ports, armour with the MindPROS sign.
- Size: 248.91 x 305.02 x 20.2 mm. Standard sizes: ATX board 305 x 244 mm; slot lengths 89 and 39 mm; plug pitch 4.2 mm; pin pitch 2.54 mm.
- Estimates: layout and heatsinks (as in the approved PC), chips, ports, small parts.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: battery, board, capacitors, chips, chipset_cover, choke, contacts, edge_ports, heat_pipe, lever, load_plate, m2_cover_mid, m2_cover_top, memory_slots, pads, pcie, pin_headers, power_24pin, power_cpu, power_stages, rear_ports, retention, silkscreen, small_parts, socket_body, traces, vias, vrm_left, vrm_top.
- Anchors: MB_CPU, MB_MEMORY, MB_PCIE_1, MB_CHIPSET, MB_ATX24, MB_CPU_POWER, MB_REAR_PORTS.
- Triangles: 1,475,956.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-002 --out vNNN --glb-out`; previews `render_hw.py`.
