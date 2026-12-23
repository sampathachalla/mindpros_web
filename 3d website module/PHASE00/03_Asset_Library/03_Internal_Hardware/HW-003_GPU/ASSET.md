# HW-003: Graphics card

Category: Internal Hardware
Status: approved by the owner on 2026-12-23 (internals_v003, parts_v001). See state.json.

## Variants
- **PC (approved master v039):** the closed card shell, fans and prints. Unchanged.
- **Internals close-up, v003:** for LCG02 P06-C05 (prompt 09), in the PC tower frame, inside the approved shell.
  - Build: `04_Blender/Scripts/build_gpu_internals.py -- --out vNNN --glb-out`; previews with `render_gpu_internals.py`.
  - Board against the backplate; GPU package (stiffener, substrate, die), 8 memory chips, power stage (14 chokes, 14 MOSFETs, 24 capacitors),
    520 small parts, data-trace bundles, thermal pads, base plate, nickel cold plate, 6 heatpipes, 155-plate fin stack.
  - 16-pin socket on a small riser board, landing in the approved PC's power port (anchor GPU_POWER_SOCKET for the HW-015 plug).
  - Cutaway: `HW-003I__cut_R1..R3` slide +x by 110 mm to open R1 (power stage), R2 (GPU and memory), R3 (data traces).
  - Glow: `mp_glow` on `HW-003I__traces` and `HW-003I__gpu_die`.
  - In a shot file, hide the approved `AST_002_gpu_fins`, `AST_002_gpu_pipes` and `AST_002_gpu_power_port`; add the cutaway boolean to the shell and fans.
  - Deviation to confirm: the approved PC's gold contacts and riser stay at mid-thickness (x -54); a real board sits against the backplate.
  - Previews: `08_Previews/Cycles/internals_v003` (`_sheet.jpg`). v001 and v002 are superseded.
  - Reference: `01_References/Nano_Banana/REF-HW-003-01_gpu_internals.png`.
- **Divided card, v001 (`HW-003_parts_v001`):** the whole card as 31 separate parts, for exploded and single-part views.
  - Parts: backplate, base_plate, board, capacitors, coils, cold_plate, control_chips, cover, cover_screws, data_lines, display_sockets, fan_1_frame, fan_1_rotor, fan_2_frame, fan_2_rotor, fan_3_frame, fan_3_rotor, fan_plugs, fins, graphics_chip, graphics_chip_die, graphics_chip_frame, heatpipes, memory_chips, power_chips, power_socket, slot_bracket, slot_contacts, small_parts, spring_plate, thermal_pads.
  - Fans turn about their own local z. `mp_explode_mm` on each object is its move in the exploded view. `mp_glow` on data_lines lights the data lines (0 = off).
  - Cover, backplate and cover screws are the approved shapes; the MINDPROS name is smaller so that it no longer runs over the fan openings.
  - Card frame to PC tower frame (mm): x = -31.5 - Z, y = 67.5 - X, z = Y + 126.4.
  - Deviation to confirm: slot contacts sit on the board; in the approved PC they are 22.5 mm further forward, in the riser.
  - Build: `05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-003_parts --out vNNN --glb-out`. Previews: `08_Previews/Cycles/parts_v001`.

Registry entry: 00_Project_Management/02_Registries/asset_registry.json
