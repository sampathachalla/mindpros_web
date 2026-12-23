# HW-004 — RAM

Category: Internal Hardware
Status: approved by the owner on 2026-12-23 (closeup_v001). See state.json.

Product model, dimensions and design are NOT approved yet. Fill in during VISUAL_ESTABLISHMENT.## Variants
- **Memory close-up, v001 (`HW-004_closeup_v001`):** LCG02 memory scenes: front cover slides off, chips and signal tracks can light in four groups.
  - Only a close-up of the approved PC memory stick; the approved PC is unchanged.
  - Size 154.0 x 8.96 x 42.23 mm. Standard sizes: DDR5 module board 1.2 mm thick. Estimates: module 133 x 7 mm and slot as in the approved PC, chips 10 x 11 mm, contact pitch, tracks and spreaders, 32 GB and 6400 are placeholders.
  - Parts: bank_1, bank_2, bank_3, bank_4, light_bar, pcb, signal_in, signal_out, slot, small_parts, spreader_back, spreader_front. Lit parts follow the object property `mp_glow` (0 = off).
  - Anchors: RAM_INPUT, RAM_BANK_1, RAM_BANK_2, RAM_BANK_3, RAM_BANK_4, RAM_OUTPUT, RAM_LIGHT_BAR.
  - Build: `05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-004_closeup --out vNNN --glb-out`. Previews: `08_Previews/Cycles/closeup_v001`.
  - Fit with the board, processor, memory, card and hoses: `05_Blender/02_Scripts/Assets/check_hw_fit.py`.

Registry entry: 00_Project_Management/02_Registries/asset_registry.json
