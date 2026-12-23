# HW-008: Liquid Cooling

Category: Internal Hardware
Status: approved by the owner on 2026-12-23 (radiator_v008, tubes_v005, pump_v001). See state.json.

## Variants
- **PC (approved master v039):** plain radiator box and pump inside the PC. Unchanged.
- **360 radiator close-up, v008 (approved by the owner on 2026-12-23):** standalone, for LCG02 scene 08. Link it into shot files only.
  - Build: `04_Blender/Scripts/build_radiator.py -- --out vNNN --glb-out`. It never overwrites a version.
  - Frame parts (rails, tank, end cap, fittings): `02_Sculta/Scripts/HW-008_radiator_v002.sculta`.
  - Core: 12 flat tubes, folded fins with U loops at 20 FPI, 0.09 mm stock, black-painted.
  - Size 129 x 390.5 x 34.7 mm without hoses; 142.6 x 390.5 x 144.2 mm with them. Placed in the PC tower frame by translating (-45, 20, 445) mm.
  - Hoses (separate object HW-008R__hoses): the approved PC tube route, seated in the fittings and ending in the pump's top collars. Hide them when the scene 03 bendable tubes are used.
  - Anchors: RAD_INLET, RAD_OUTLET, RAD_FIN_ENTRY, RAD_FIN_EXIT, RAD_FAN_SIDE, HOSE_PUMP_IN, HOSE_PUMP_OUT.
  - Preview only: three HW-007 fans 3.6 mm below the rails, with their cables routed down the frame on the -x side (the HW-007 asset is unchanged).
  - Previews: `08_Previews/Cycles/radiator_v008`. v008: narrow rim with screw tabs, open zigzag fins at 16 per inch (estimate, was 20) with bare metal edges, light from behind. v001 to v007 are superseded.
  - Reference: `01_References/Nano_Banana/REF-HW-008-01_radiator_fins.png`.
- **Bendable tubes, v005:** for LCG01 P01-C01 (prompt 03, the pump lifts off the processor), in the PC tower frame.
  - Build: `04_Blender/Scripts/build_tubes.py -- --out vNNN --glb-out`; route and sleeve shared with the radiator in `hw008_common.py`.
  - Move the empty `HW-008T__pump_lift` along -x (up to 36 mm) and the hose ends follow; the radiator ends stay seated in their collars.
  - In a shot file, hide the approved PC's `AST_002_cooler_tubes` and `AST_002_cooler_collars`; this asset has both collar sets.
  - Checked at 0, 18 and 36 mm: the hoses touch only the pump fittings. Length grows up to 4.9 % at full lift.
  - Previews: `08_Previews/Cycles/tubes_v005` (`*_sheet.jpg` shows 0, 18 and 36 mm side by side).
- **Pump close-up, v001 (`HW-008_pump_v001`):** LCG01 pump scenes: lit edge, display, copper plate; the whole pump can lift off the processor together with the bendable tubes v005.
  - In the PC it sits 2.35 mm higher than the plain pump of the approved PC, because it rests on the real processor and socket. The approved PC is unchanged.
  - Size 94.2 x 94.2 x 46.0 mm. Standard sizes: none. Estimates: all sizes: those of the approved pump (radius 41 mm, measured in the PC reference), studs, springs, power socket and ribs are added detail.
  - Parts: bezel, body, bracket, coldplate, display, display_glass, fittings, light_ring, light_side, screws. Lit parts follow the object property `mp_glow` (0 = off).
  - Anchors: PUMP_PLATE, PUMP_DISPLAY, PUMP_EDGE, PUMP_FITTING_IN, PUMP_FITTING_OUT.
  - Build: `05_Blender/02_Scripts/Assets/build_hw.py -- --asset HW-008_pump --out vNNN --glb-out`. Previews: `08_Previews/Cycles/pump_v001`.
  - Fit with the board, processor, memory, card and hoses: `05_Blender/02_Scripts/Assets/check_hw_fit.py`.

Registry entry: 00_Project_Management/02_Registries/asset_registry.json
