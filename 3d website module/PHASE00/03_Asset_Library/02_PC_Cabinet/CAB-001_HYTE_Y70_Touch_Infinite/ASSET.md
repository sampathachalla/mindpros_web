# CAB-001 — HYTE Y70 Touch Infinite

Category: PC Cabinet
Status: PLANNED (see state.json)

Product model, dimensions and design are NOT approved yet. Fill in during VISUAL_ESTABLISHMENT.
Registry entry: 00_Project_Management/02_Registries/asset_registry.json

## PC with the detailed inside, v001 (approved by the owner on 2026-12-23)
- **v002 (`04_Blender/CAB-001_inside_v002.blend`, approved by the owner on 2026-12-23) corrects v001:** the two hose collars at the pump and the anchors CPU_DIE, CPU_ENTRY and PCB_EXIT were out of place. Use v002. Nothing else differs. Previews: `08_Previews/Cycles/inside_v002`.
- On the desk: `MW_P00_Master_v051.blend` (same script with `--desk`).
- `04_Blender/CAB-001_inside_v001.blend`, in the PC tower frame. The approved PC and the desk master are unchanged.
- Build: `blender -b 06_Master_Workstation/02_Assembly/MW_P00_Master_v050.blend --factory-startup -P 05_Blender/02_Scripts/Assets/build_pc_inside.py -- --out vNNN` (the master is only read).
- Case, screen, light strips, SSD and its cover: from the desk. New inside: HW-001 v005, HW-002 v003, HW-003 parts v001, HW-004 closeup v001, HW-006 v001, HW-007 v002 (six), HW-008 radiator v008, pump v001 and tubes v005, HW-015 in_pc v001.
- Meshes stay linked to the asset files: do not move or delete those versions. Parts are separate local objects and can be animated.
- Changed for the fit: riser slot moved 23.3 mm back and 4.5 mm taller; front fans 2.5 mm further in.
- Contacts and overlaps: `12_Logs/build_inside_v001.json`. The lip of the card's bracket goes through the rear wall (hidden). Fan cables and the power supply's cables are not modelled.
- Previews: `08_Previews/Cycles/inside_v001`.
