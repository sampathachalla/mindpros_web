# HW-015 Internal Cables

Status: approved by the owner on 2026-12-23 (v001, in_pc_v001). See state.json.
Current: v001 (`04_Blender/HW-015_v001.blend`, GLB `11_Exports/GLB/HW-015_v001.glb`).

- Three braided cables with plug and combs: 24-pin board, 8-pin processor, 16-pin graphics card. Short display pieces.
- Size: 191.48 x 145.25 x 11.5 mm. Standard sizes: power plugs at 4.2 mm pitch (24 and 8 pins), 16-pin plug at 3.0 mm pitch.
- Estimates: plug bodies, sleeve thickness, length (short display pieces), combs.
- Look: the board, heat sinks and cables of the approved PC (CAB-001); no outside picture and no generated picture used. The PC and the desk are not changed.
- Parts: cable_24pin, cable_24pin_combs, cable_24pin_plug, cable_cpu_8pin, cable_cpu_8pin_combs, cable_cpu_8pin_plug, cable_gpu_16pin, cable_gpu_16pin_combs, cable_gpu_16pin_plug.
- Anchors: CABLE_ATX24_PLUG, CABLE_CPU_PLUG, CABLE_GPU_PLUG.
- Triangles: 303,000.
- Build (from the project folder): `blender -b --factory-startup --python-exit-code 3 -P 05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-015 --out vNNN --glb-out`; previews `render_hw.py`.

## Variants
- **Cables on their route inside the PC, v001 (`HW-015_in_pc_v001`):** LCG02 cable scenes: 24-pin, two 8-pin and 16-pin cables, each plug seated in its socket.
  - Placed in the motherboard frame; the ends go behind the board tray.
  - Size 113.54 x 253.61 x 218.8 mm. Standard sizes: plug pitch 4.2 mm; graphics card plug 3.0 x 3.2 mm as the socket of HW-003. Estimates: route: that of the approved PC, plugs, combs, sleeves.
  - Parts: cable_24pin, cable_24pin_combs, cable_cpu_1, cable_cpu_1_combs, cable_cpu_2, cable_cpu_2_combs, cable_gpu, cable_gpu_combs, plug_24pin, plug_cpu_1, plug_cpu_2, plug_gpu. Lit parts follow the object property `mp_glow` (0 = off).
  - Anchors: CABLE_ATX24_PLUG, CABLE_CPU_PLUG, CABLE_GPU_PLUG, CABLE_ENTRY.
  - Build: `05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-015_in_pc --out vNNN --glb-out`. Previews: `08_Previews/Cycles/in_pc_v001`.
  - Fit with the board, processor, memory, card and hoses: `05_Blender/02_Scripts/Assets/check_hw_fit.py`.
