# HW-007 Cooling Fans (120 mm case fan)

Status: APPROVED by the owner on 2026-12-22 (v002, checkpoint A08_Final_Asset_Approved/v001).
Current: v002 (`04_Blender/HW-007_v002.blend`, GLB `11_Exports/GLB/HW-007_v002.glb`). v001 superseded: shading streaks on the frame corners.

- Standard size: frame 120 x 120 x 25 mm (25.6 with rubber pads), 4.3 mm holes on a 105 mm square, 4-pin PWM plug at 2.54 mm pitch.
- Estimates: hub, blades, bore, struts, pads, cable and plug.
- Same 7-blade black design as the fans in the approved PC (CAB-001 v034). The PC is not changed.
- Parts: frame, rubber pads, rotor (hub, 7 curved blades and cap with MindPROS print; one object, origin on the axis, spins about local Z, clockwise from the front), rear label, braided cable (shared MPL_Braided_Cable), plug.
- Anchors: FAN_FRONT, FAN_HUB, FAN_BACK, FAN_AIR_OUT, FAN_PLUG.
- Build: `blender -b --factory-startup --python-exit-code 3 -P 04_Blender/Scripts/build_fan.py -- --glb v002 --out vNNN --glb-out`; previews `render_fan.py`.
- Checks (12_Logs/build_v002.json): blades clear of each other, 1.16 mm tip clearance, rotor clear of the frame at every angle over one blade pitch, cable and plug clear.