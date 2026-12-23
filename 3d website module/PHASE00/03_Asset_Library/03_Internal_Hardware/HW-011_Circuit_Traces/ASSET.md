# HW-011 Circuit Traces

Status: approved by the owner on 2026-12-23 (v002). See state.json.
Current: v002 (`04_Blender/HW-011_v002.blend`, GLB `11_Exports/GLB/HW-011_v002.glb`). v001 is superseded.

- v002: socket moved 2 mm to the pump centre of the approved PC, tracks kept clear of the pump screws.

- Copper tracks alone, one object per signal group, for the later signal animation. Start and end anchors for each group.
- Size: 240.69 x 303.08 x 0.09 mm. Standard sizes: none.
- Estimates: track widths 0.13 to 0.7 mm, track plan (same as HW-010 and HW-002), copper thickness enlarged to 0.07 mm so that it reads on camera.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: tracks_chipset_to_edge, tracks_chipset_to_slots, tracks_cpu_to_chipset, tracks_cpu_to_memory, tracks_cpu_to_pcie, tracks_fill, tracks_power_in, vias.
- Anchors: SIG_CPU_TO_MEMORY_START, SIG_CPU_TO_MEMORY_END, SIG_CPU_TO_PCIE_START, SIG_CPU_TO_PCIE_END, SIG_CPU_TO_CHIPSET_START, SIG_CPU_TO_CHIPSET_END, SIG_CHIPSET_TO_SLOTS_START, SIG_CHIPSET_TO_SLOTS_END, SIG_CHIPSET_TO_EDGE_START, SIG_CHIPSET_TO_EDGE_END, SIG_POWER_IN_START, SIG_POWER_IN_END.
- Triangles: 250,448.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-011 --out vNNN --glb-out`; previews `render_hw.py`.
