# HW-001 Processor

Status: v005 approved by the owner on 2026-12-23 (close-up version for LCG01 scenes 03-05). The approved PC (CAB-001 v034, desk v039) keeps v001 unchanged.
Current: `04_Blender/HW-001_v005.blend`, GLB `11_Exports/GLB/HW-001_v005.glb`, shapes `02_Sculta/Exports/HW-001_v002.glb`.
v005: same geometry as v004; dark laser print, finer brushing and calmer preview light, so the lid text reads.
Superseded: v004 (lid too bright), v002 and v003 (preview light too strong, glow too bright, die colour), same geometry.

- Frame: z = 0 at the contact plane, +z away from the board. PC v001 frame = Rot_Y(-90 deg) of this frame (z -> -x); origins coincide.
- Kept from v001: 40 x 40 x 1.2 substrate, lid top at 5.2 mm, 32 x 32 lid top. Estimates: lid flange and ears, cavity, die 18 x 16, sheet, 1,642 contact pads at 0.9 mm, 32 capacitors (0402) in the lid notches.
- Separate layers for the exploded view: lid (brushed nickel, MindPROS engraving), tim (sheet), die (with underfill), substrate. Preview explode offsets in the root property mp_explode_mm (lid 22, tim 14, die 7 mm).
- Die light zones: custom properties glow_1..glow_6 on HW-001__die (3 columns x 2 rows, zone 1 at -x/-y), project blue, for the six expertise areas in scene 04.
- Anchors: CPU_LID_TOP, CPU_LID_ENGRAVING, CPU_DIE, CPU_DIE_TOP, CPU_CONTACTS, CPU_SEAT.
- Build: `blender -b --factory-startup --python-exit-code 3 -P 04_Blender/Scripts/build_cpu.py -- --glb v002 --out vNNN --glb-out`; previews `render_cpu.py`.
- Checks (12_Logs/build_v005.json): only bonded layers touch; no capacitor under the lid or off the board.
