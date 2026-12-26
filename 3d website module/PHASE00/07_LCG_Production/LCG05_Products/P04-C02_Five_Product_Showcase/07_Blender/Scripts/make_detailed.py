"""LCG05 P04-C02: detailed versions of the devices and story scenes.

  python make_detailed.py [name ...]

Reads the last Sculta source of each item, keeps every part, size, origin and name, and adds
detail parts (screws, ports, vents, castors, labels, clamps, trims). A part called
"<part>__<detail>" is joined into <part> by the Blender build, so it moves with it.
Writes 03_Local_Assets/Sculta/P04C02_<item>_<new version>.sculta and .glb.
"""
import subprocess, sys
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / '03_Local_Assets' / 'Sculta'
EXE = r'F:\3d-stack\sculta\target\release\sculta.exe'

LIB = '''
# === detail added in this version ============================================
def scr(x, y, z, r) = cyl(r, 2, segs=12, axis="y") | move(x, y, z)
def scz(x, y, z, r) = cyl(r, 2, segs=12) | align_z0(z) | move(x, y, 0)
def trimz(cx, cy, w, d, b, h) = box(w + 2 * b, d + 2 * b, h) | align_z0(0) | cut(box(w, d, h * 4), at=(0, 0, 0)) | move(cx, cy, 0)
def framey(w, h, b, t) = box(w + 2 * b, t, h + 2 * b) | cut(box(w, t * 4, h), at=(0, 0, 0))
def discring(r, w, t) = cyl(r, t, segs=48, axis=y) | cut(cyl(r - w, t * 4, segs=48, axis=y), at=(0, 0, 0))
def discringz(r, w, t) = cyl(r, t, segs=48) | cut(cyl(r - w, t * 4, segs=48), at=(0, 0, 0))
'''

DISPLAY = '''
disp_trim = framey(W + 27, H + 27, 4, 24) | move(0, 1, 0) | mat("MP_Alu")
disp_sensor = [box(70, 6, 10) | bevel(all, 2, segs=1) | move(0, -8, -H / 2 - 20), box(24, 2, 3) | move(-W / 2 + 60, -15.4, -H / 2 - 7)] | mat("MP_Speaker")
disp_vents = ([box(W - 500, 2, 5) | move(0, 59.8, H / 2 - 120 - 13 * i) for i in range(10)] + [box(W - 900, 2, 5) | move(0, 59.8, -H / 2 + 90 + 13 * i) for i in range(8)]) | mat("MP_Speaker")
disp_rear_screws = [scr((i % 2 * 2 - 1) * (W / 2 - 80 - 220 * (i // 4)), 60, (i // 2 % 2 * 2 - 1) * (H / 2 - 66), 6) for i in range(12)] | mat("MP_Alu")
disp_mount = [box(46, 10, H * 0.62) | bevel(vertical, 2, segs=1) | move(s * 250, 73, 0) for s in [-1, 1]] | mat("MP_Alu")
disp_bolts = ([cyl(10, 6, segs=6, axis=y) | move((i % 2 * 2 - 1) * 360, 119, (i // 2 * 2 - 1) * (H / 2 - 260)) for i in range(4)] + [cyl(8, 6, segs=6, axis=y) | move((i % 2 * 2 - 1) * 300, 96, (i // 2 * 2 - 1) * (H / 2 - 260)) for i in range(4)] + [cyl(7, 4, segs=6) | align_z0(F + 84) | move((i % 2 * 2 - 1) * 360, 95 + (i // 2 * 2 - 1) * 60, 0) for i in range(4)]) | mat("MP_Alu")
disp_pole_slots = [box(2, 10, 22) | bevel(all, 0.9, segs=1) | move((i % 2 * 2 - 1) * 360 + 35 * (i // 2 % 2 * 2 - 1), 95, F + 500 + 70 * (i // 4)) for i in range(48)] | mat("MP_Speaker")
disp_collars = [box(86, 61, 34) | bevel(vertical, 9, segs=3) | bevel(top_rim, 4, segs=2) | align_z0(F + 82) | move(s * 360, 95, 0) for s in [-1, 1]] | mat("MP_Powder")
disp_foot_caps = [box(84, 10, 49) | bevel(all, 3, segs=2) | move((i % 2 * 2 - 1) * 360, 95 + (i // 2 * 2 - 1) * 380, F + 62) for i in range(4)] | mat("MP_Rubber")
disp_forks = ([box(4, 50, 44) | bevel(all, 1.5, segs=1) | move((i % 2 * 2 - 1) * 360 + (i // 4 * 2 - 1) * 17, 95 + (i // 2 % 2 * 2 - 1) * 330, F + 38) for i in range(8)] + [box(26, 44, 7) | bevel(all, 2, segs=1) | rot(-12, 0, 0) | move(s * 360, -272, F + 50) for s in [-1, 1]]) | mat("MP_SpaceGrey")
disp_hubs = [cyl(13, 41, segs=20, axis=x) | move((i % 2 * 2 - 1) * 360, 95 + (i // 2 * 2 - 1) * 330, F + 32) for i in range(4)] | mat("MP_Alu")
disp_shelf_arms = [box(12, 150, 34) | bevel(all, 3, segs=1) | align_z0(F + 786) | move(s * 235, 180, 0) for s in [-1, 1]] | mat("MP_SpaceGrey")
disp_shelf_lip = [box(520, 5, 26) | align_z0(F + 820) | move(0, 368, 0), box(520, 5, 12) | align_z0(F + 834) | move(0, 73, 0)] | mat("MP_Powder")
disp_shelf_beam = box(700, 20, 26) | align_z0(F + 790) | move(0, 112, 0) | mat("MP_SpaceGrey")
disp_media_detail = ([box(150, 2, 3) | move(-80, 149.6, F + 842 + 6 * i) for i in range(2)] + [box(14, 2, 8) | move(-20 - 20 * i, 310.5, F + 852) for i in range(5)]) | mat("MP_Speaker")
disp_cables = [tube([(-60, 311, F + 852), (-60, 345, F + 850), (60, 350, F + 846), (300, 250, F + 850), (360, 160, F + 900), (360, 142, F + 960)], r=4), tube([(-100, 311, F + 852), (-100, 338, F + 850), (40, 342, F + 844), (290, 238, F + 842), (352, 156, F + 880), (352, 142, F + 940)], r=3), tube([(360, 143, F + 190), (360, 175, F + 120), (380, 300, F + 6), (420, 640, F + 4)], r=4.5)] | mat("MP_Rubber")
disp_clips = [box(48, 6, 16) | bevel(all, 2, segs=1) | move(360, 144, F + 260 + 260 * i) for i in range(5)] | mat("MP_SpaceGrey")
'''

ITEMS = {}
ITEMS['display_std'] = ITEMS['display_ops'] = ('v001', 'v002', [], DISPLAY)

# --- visitorPROS kiosk and speed gate -----------------------------------------------------
ITEMS['kiosk'] = ('v002', 'v003', [], '''
kiosk_gasket = box(510, 410, 4) | align_z0(-1) | mat("MP_Rubber")
kiosk_base_bolts = [cyl(9, 5, segs=6) | align_z0(29) | move((i % 2 * 2 - 1) * 225, (i // 2 * 2 - 1) * 175, 0) for i in range(4)] | mat("MP_Alu")
kiosk_plinth = box(388, 268, 26) | bevel(vertical, 42, segs=6) | bevel(top_rim, 5, segs=2) | align_z0(29) | mat("MP_Powder")
kiosk_reader_frame = [framey(240, 150, 7, 6) | move(0, -131, 880), box(3, 5, 146) | move(24, -124, 880)] | mat("MP_SpaceGrey")
kiosk_frame_screws = [scr((i % 2 * 2 - 1) * 119, -134, 880 + (i // 2 * 2 - 1) * 78.5, 2.2) for i in range(4)] | mat("MP_Alu")
kiosk_scan_marks = [box((i % 2) * 14 + 2, 0.6, (1 - i % 2) * 14 + 2) | move(-50 + (i // 2 % 2 * 2 - 1) * (50 - (i % 2) * 6), -124.8, 884 + (i // 4 * 2 - 1) * (38 - (1 - i % 2) * 6)) for i in range(8)] | mat("MP_LED_Accent")
kiosk_nfc_mark = [discring(9 + 7 * i, 2, 0.8) | cut(box(80, 10, 40), at=(0, 0, -20 + 2 * i)) | cut(box(40, 10, 80), at=(-22 - 1 * i, 0, 0)) | cut(box(40, 10, 80), at=(22 + 5 * i, 0, 0)) | move(72, -125, 872) for i in range(3)] | mat("MP_Badge")
kiosk_slot_frame = [framey(114, 12, 9, 7) | bevel(all, 1, segs=1) | move(0, -131, 735)] | mat("MP_SpaceGrey")
kiosk_slot_light = box(100, 1, 2) | move(0, -135, 745.5) | mat("MP_LED_Status")
kiosk_door = ([box(2, 1, 480) | move(s * 128, -130.4, 340) for s in [-1, 1]] + [box(258, 1, 2) | move(0, -130.4, z) for z in [100, 580]]) | mat("MP_Speaker")
kiosk_lock = [cyl(9, 4, segs=24, axis=y) | move(104, -131, 340), cyl(9, 4, segs=24, axis=x) | move(191, 40, 400)] | mat("MP_SpaceGrey")
kiosk_keyway = [box(2, 1, 9) | move(104, -133.3, 340), box(1, 2, 9) | move(193.3, 40, 400)] | mat("MP_Speaker")
kiosk_side_vents = [box(2, 90, 4) | bevel(all, 0.9, segs=1) | move((i % 2 * 2 - 1) * 190, 30, 200 + 12 * (i // 2)) for i in range(24)] | mat("MP_Speaker")
kiosk_side_seams = [box(1, 2, 860) | move(s * 190.2, 95, 540) for s in [-1, 1]] | mat("MP_Speaker")
kiosk_hinge = [cyl(26, 236, segs=32, axis=x) | move(0, 24, 1104), cyl(18, 250, segs=6, axis=x) | move(0, 24, 1104)] | mat("MP_Alu")
kiosk_head_trim = framey(559, 359, 3.5, 20) | move(0, 4, 0) | rot(-18.3, 0, 0) | move(0, -40, 1200) | mat("MP_Alu")
kiosk_head_vents = [box(300, 2, 4) | move(0, 65, 60 - 12 * i) | rot(-18.3, 0, 0) | move(0, -40, 1200) for i in range(8)] | mat("MP_Speaker")
kiosk_head_screws = [scr((i % 2 * 2 - 1) * 225, 65, (i // 2 * 2 - 1) * 125, 4) | rot(-18.3, 0, 0) | move(0, -40, 1200) for i in range(4)] | mat("MP_SpaceGrey")
kiosk_ir = [cyl(2, 3, segs=12, axis=y) | move(s * 14, -21, 188) | rot(-18.3, 0, 0) | move(0, -40, 1200) for s in [-1, 1]] | mat("MP_LED_Scan")
kiosk_badge__print = [box(26, 30, 0.4) | move(-24, -91, 735.7), box(38, 4, 0.4) | move(16, -82, 735.7), box(30, 2.5, 0.4) | move(12, -90, 735.7), box(24, 2.5, 0.4) | move(9, -96, 735.7), box(14, 3, 0.4) | move(0, -72, 735.7)] | mat("MP_Speaker")
kiosk_badge__band = box(86, 8, 0.4) | move(0, -117, 735.7) | mat("MP_LED_Accent")

gate_seams = [box(1, 3, 900) | move(720 + 760 * (i % 2) + (i // 2 % 2 * 2 - 1) * 80.2, -220 + 740 * (i // 4), 490) for i in range(8)] | mat("MP_Speaker")
gate_sensors = [cyl(8, 2, segs=20, axis=x) | move(800.6 + 598.8 * (i % 2), -420 + 100 * (i // 2 % 11), 420 + 220 * (i // 22)) for i in range(44)] | mat("MP_BlackGlass")
gate_sensor_rims = [cyl(11, 1, segs=20, axis=x) | move(800.4 + 599.2 * (i % 2), -420 + 100 * (i // 2 % 11), 420 + 220 * (i // 22)) for i in range(44)] | mat("MP_Powder")
gate_nose = [box(120, 3, 640) | bevel(vertical, 1, segs=1) | move(x, -501, 560) for x in [720, 1480]] | mat("MP_BlackGlass")
gate_nose_light = [box(70, 1, 5) | move(x, -503, 830) for x in [720, 1480]] | mat("MP_LED_Accent")
gate_nose_bolts = [cyl(4, 2, segs=12, axis=y) | move(720 + 760 * (i % 2) + (i // 2 % 2 * 2 - 1) * 48, -503, 262 + 596 * (i // 4)) for i in range(8)] | mat("MP_Alu")
gate_feet = [box(200, 90, 8) | bevel(vertical, 10, segs=2) | align_z0(0) | move(720 + 760 * (i % 2), -455 + 1210 * (i // 2), 0) for i in range(4)] | mat("MP_Alu")
gate_feet_bolts = [cyl(8, 6, segs=6) | align_z0(7) | move(720 + 760 * (i % 2) + (i // 2 % 2 * 2 - 1) * 90, -455 + 1210 * (i // 4), 0) for i in range(8)] | mat("MP_SpaceGrey")
gate_locks = [cyl(9, 3, segs=24, axis="x") | move(x, 420, 860) for x in [638.8, 1561.2]] | mat("MP_Alu")
gate_posts = [cyl(17, 660, segs=24) | align_z0(320) | move(x, 150, 0) for x in [800, 1400]] | mat("MP_Alu")
gate_reader_mark = [discringz(10 + 8 * i, 2.4, 0.8) | cut(box(90, 40, 10), at=(0, -20 + 2 * i, 0)) | move(1480, -262, 1034.2) for i in range(3)] | mat("MP_LED_Accent")
gate_wing_a__clamps = [box(58, 26, 60) | bevel(all, 5, segs=2) | move(824, 150, z) for z in [400, 880]] | mat("MP_Alu")
gate_wing_b__clamps = [box(58, 26, 60) | bevel(all, 5, segs=2) | move(1376, 150, z) for z in [400, 880]] | mat("MP_Alu")
gate_wing_a__screws = [scr(824 + 14 * (i % 2 * 2 - 1), 136, 400 + 480 * (i // 2 % 2) + 14 * (i // 4 * 2 - 1), 3.5) for i in range(8)] | mat("MP_SpaceGrey")
gate_wing_b__screws = [scr(1376 + 14 * (i % 2 * 2 - 1), 136, 400 + 480 * (i // 2 % 2) + 14 * (i // 4 * 2 - 1), 3.5) for i in range(8)] | mat("MP_SpaceGrey")
gate_wing_a__edge = box(8, 14, 890) | bevel(all, 2, segs=1) | move(1087, 150, 750) | mat("MP_Badge")
gate_wing_b__edge = box(8, 14, 890) | bevel(all, 2, segs=1) | move(1113, 150, 750) | mat("MP_Badge")
''')

# --- eHealthPROS cart ---------------------------------------------------------------------
ITEMS['cart'] = ('v001', 'v002', [], '''
cart_leg_caps = [box(20, 60, 38) | bevel(all, 5, segs=2) | align_z0(63) | move(296, 0, 0) | rot(0, 0, 90 + 72 * i) for i in range(5)] | mat("MP_Rubber")
cart_hub_cap = cyl(72, 14, segs=40) | bevel(top_rim, 6, segs=2) | align_z0(114) | mat("MP_MedWhite")
cart_hub_screws = [scz(62, 0, 127, 4) | rot(0, 0, 36 + 72 * i) for i in range(5)] | mat("MP_Alu")
cart_fork_cheeks = [box(48, 4, 46) | bevel(all, 1.8, segs=1) | move(288, (i // 5 * 2 - 1) * 15, 34) | rot(0, 0, 90 + 72 * (i % 5)) for i in range(10)] | mat("MP_MedGrey")
cart_axles = [cyl(12, 37, segs=20, axis=y) | move(290, 0, 31) | rot(0, 0, 90 + 72 * i) for i in range(5)] | mat("MP_Alu")
cart_brakes = [box(34, 26, 6) | bevel(all, 2, segs=1) | rot(0, 14, 0) | move(326, 0, 56) | rot(0, 0, 90 + 72 * i) for i in [0, 2, 3]] | mat("MP_Rubber")
cart_collars = [cyl(50, 16, segs=40) | bevel(all, 3, segs=2) | scale(1.35, 1, 1) | move(0, 0, z) for z in [136, 750]] | mat("MP_MedGrey")
cart_column_seam = box(2, 1, 560) | move(0, 46, 440) | mat("MP_Speaker")
cart_lever = [box(90, 14, 8) | bevel(all, 3, segs=2) | move(236, -170, 922), box(30, 18, 10) | bevel(all, 4, segs=2) | move(282, -170, 922)] | mat("MP_Alu")
cart_cable = tube([(0, 150, 1262), (0, 168, 1200), (22, 172, 1080), (18, 168, 985), (18, 168, 962)], r=5) | mat("MP_Rubber")
cart_cable_clip = [cyl(28, 12, segs=32) | move(0, 125, z) for z in [1040, 1190]] | mat("MP_MedGrey")
cart_pole_flange = [cyl(46, 8, segs=40) | bevel(top_rim, 3, segs=2) | align_z0(959) | move(0, 125, 0)] | mat("MP_MedGrey")
cart_pole_screws = [scz(35, 0, 966, 4) | rot(0, 0, 45 + 90 * i) | move(0, 125, 0) for i in range(4)] | mat("MP_Alu")
cart_handle_mounts = [box(30, 26, 22) | bevel(all, 5, segs=2) | move(s * 230, -205, 945) for s in [-1, 1]] | mat("MP_MedGrey")
cart_grip = cyl(15.5, 260, segs=24, axis=x) | move(0, -252, 945) | mat("MP_Rubber")
cart_surface_mat = box(430, 190, 2) | bevel(vertical, 14, segs=3) | align_z0(959.5) | move(-20, -92, 0) | mat("MP_MedGrey")
cart_keyboard = box(300, 122, 12) | bevel(vertical, 8, segs=3) | bevel(top_rim, 3, segs=2) | align_z0(961) | move(-70, -92, 0) | mat("MP_MedWhite")
cart_keys = ([box(16, 16, 5) | bevel(top_rim, 1.6, segs=1) | align_z0(972) | move(-70 - 133 + 19 * (i % 15), -92 - 27 + 19 * (i // 15), 0) for i in range(60)] + [box(16, 16, 5) | bevel(top_rim, 1.6, segs=1) | align_z0(972) | move(-203 + 19 * i, -138, 0) for i in [0, 1, 2, 3, 10, 11, 12, 13, 14]] + [box(111, 16, 5) | bevel(top_rim, 1.6, segs=1) | align_z0(972) | move(-79.5, -138, 0)]) | mat("MP_MedGrey")
cart_mouse = box(56, 96, 32) | bevel(all, 13, segs=5) | align_z0(961) | move(142, -92, 0) | mat("MP_MedWhite")
cart_mouse_wheel = [cyl(7, 6, segs=20, axis=x) | move(142, -118, 988), box(1, 34, 2) | move(142, -108, 992.2)] | mat("MP_MedGrey")
cart_scanner_detail = [box(12, 12, 34) | bevel(all, 4, segs=2) | rot(12, 0, 0) | move(312, -88, 958)] | mat("MP_Rubber")
cart_scanner_cord = tube([(312, -34, 880), (312, -10, 850), (300, 20, 840), (276, 40, 862), (262, 60, 905), (250, 70, 929)], r=3.5) | mat("MP_Rubber")
cart_drawer__pull = [box(112, 6, 7) | bevel(all, 2, segs=1) | move(0, -194, 902), box(84, 2, 16) | move(-130, -192.6, 868)] | mat("MP_Alu")
cart_drawer__lock = [cyl(7, 3, segs=24, axis=y) | move(140, -193, 900)] | mat("MP_Alu")
cart_drawer__key = [box(1.6, 1, 7) | move(140, -194.8, 900), box(60, 1, 3) | move(-136, -193.8, 870), box(40, 1, 2) | move(-146, -193.8, 864.5)] | mat("MP_Speaker")
cart_drawer__dividers = ([box(3, 296, 27) | align_z0(882.5) | move(-60 + 120 * i, -10, 0) for i in range(2)] + [box(356, 3, 27) | align_z0(882.5) | move(0, y, 0) for y in [-85, 25]]) | mat("MP_MedGrey")
cart_drawer__boxes = [box(44, 58, 22 + 2 * (i % 3)) | align_z0(883) | move(-150 + 48 * (i % 2) , -120 + 110 * (i // 2), 0) for i in range(4)] | mat("MP_Badge")
cart_drawer__labels = [box(44.6, 14, 1) | align_z0(905 + 2 * (i % 3)) | move(-150 + 48 * (i % 2), -106 + 110 * (i // 2), 0) for i in range(4)] | mat("MP_Cable_Blue")
cart_drawer__vials = [cyl(9, 22, segs=16) | align_z0(883) | move(-42 + 22 * (i % 5), -138 + 24 * (i // 5), 0) for i in range(10)] | mat("MP_Glass_Flap")
cart_drawer__caps = [cyl(9.5, 6, segs=16) | align_z0(904) | move(-42 + 22 * (i % 5), -138 + 24 * (i // 5), 0) for i in range(10)] | mat("MP_LED_Accent")
cart_panel__buttons = [cyl(3, 2, segs=16, axis=y) | move(120 + 16 * i, -27.8, -158) | rot(-10, 0, 0) | move(0, 67.5, 1300) for i in range(5)] | mat("MP_MedGrey")
cart_panel__vents = ([box(320, 2, 4) | move(0, 27.4, 130 - 11 * i) | rot(-10, 0, 0) | move(0, 67.5, 1300) for i in range(6)] + [box(2, 24, 6) | move(270, 4, 60 - 14 * i) | rot(-10, 0, 0) | move(0, 67.5, 1300) for i in range(6)]) | mat("MP_Speaker")
cart_panel__seam = framey(540, 340, 0.6, 1.5) | move(0, 8, 0) | rot(-10, 0, 0) | move(0, 67.5, 1300) | mat("MP_MedGrey")
cart_tilt_bolts = [cyl(13, 122, segs=24, axis=x) | move(0, 122, 1300)] | mat("MP_Alu")
''')

# --- eDataPROS rack -----------------------------------------------------------------------
ITEMS['rack'] = ('v001', 'v002', [], '''
def ear(i) = scr((i % 2 * 2 - 1) * 233, -437, uz(srv(i // 4)) + 44.45 + (i // 2 % 2 * 2 - 1) * 37.5, 3.6)
rack_screws = ([ear(i) for i in range(28)] + [scr((i % 2 * 2 - 1) * 233, -437, uz(41 - i // 2) + 22, 3.6) for i in range(6)] + [scr((i % 2 * 2 - 1) * 233, -437, uz(16) + 24 + 43 * (i // 2), 3.6) for i in range(8)] + [scr((i % 2 * 2 - 1) * 233, -437, uz(3) + 12 + 64 * (i // 2), 3.6) for i in range(4)]) | mat("MP_Alu")
rack_blank_screws = [scr((i % 2 * 2 - 1) * 233, -436.6, uz(5 + i // 2) + 22, 3.6) for i in range(22)] | mat("MP_Alu")
rack_blank_vents = [box(52, 1, 3.4) | move(-168 + 56 * (i % 7), -436.3, 80 + (5 + 2 * (i // 7 // 3)) * 44.45 + 13 + 9 * (i // 7 % 3)) for i in range(105)] | mat("MP_Speaker")
rack_latches = [box(9, 3, 12) | bevel(top_rim, 1, segs=1) | move(-186.3 + 16.2 * (i % 24), -440.8, 80 + (20 + 2 * (i // 24 + min(1, i // 72))) * 44.45 + 70) for i in range(168)] | mat("MP_Alu")
rack_grilles = [box(10, 1, 28) | move(-186.3 + 16.2 * (i % 24), -440.3, 80 + (20 + 2 * (i // 24 + min(1, i // 72))) * 44.45 + 40) for i in range(168)] | mat("MP_Speaker")
rack_patch_labels = [box(12.5, 1, 4) | move(-200 + 17.4 * i, -436.4, uz(41) + 34) for i in range(24)] | mat("MP_Badge")
rack_patch_ports = [box(10, 1, 8.6) | move(-200 + 17.4 * i, -431, uz(41) + 22) for i in range(24)] | mat("MP_Speaker")
rack_fingers = [box(5, 34, 5) | bevel(all, 1.2, segs=1) | move(-198 + 36 * (i % 12), -452, uz(40) + 5 + 34 * (i // 12)) for i in range(24)] | mat("MP_Powder")
rack_switch_sfp = [box(16, 2, 11) | move(204 + 0 * i, -436.6, uz(39) + 14 + 15 * i) for i in range(2)] | mat("MP_Alu")
rack_storage_latches = [box(34, 3, 7) | bevel(all, 1, segs=1) | move(-148 + 110 * (i % 4), -441, uz(16) + 27 + 44 * floor(i / 4)) for i in range(12)] | mat("MP_Alu")
rack_storage_grilles = [box(2, 1, 26) | move(-196 + 110 * (i % 4) + 6 * (i // 12), -440.4, uz(16) + 27 + 44 * (floor(i / 4) % 3)) for i in range(48)] | mat("MP_Speaker")
rack_ups_buttons = [cyl(5, 3, segs=20, axis=y) | move(196 + 0 * i, -437, uz(3) + 34 + 22 * i) for i in range(2)] | mat("MP_Alu")
rack_ups_text = [box(44 - 12 * i, 0.6, 3) | move(140 - 6 * i, -438.3, uz(3) + 57 - 7 * i) for i in range(3)] | mat("MP_LED_Status")
rack_top_vents = [box(4, 300, 2) | align_z0(1979.5) | move(-210 + 14 * i, -180, 0) for i in range(31)] | mat("MP_Speaker")
rack_top_glands = [cyl(34, 5, segs=32) | align_z0(1979) | move(-150 + 150 * i, 330, 0) for i in range(3)] | mat("MP_Rubber")
rack_top_bolts = [cyl(9, 7, segs=6) | align_z0(1979) | move((i % 2 * 2 - 1) * 280, (i // 2 * 2 - 1) * 480, 0) for i in range(4)] | mat("MP_Alu")
rack_side_latches = [box(4, 26, 70) | bevel(all, 1.5, segs=1) | move((i % 2 * 2 - 1) * 301, (i // 2 % 2 * 2 - 1) * 400, 420 + 1160 * (i // 4)) for i in range(8)] | mat("MP_SpaceGrey")
rack_side_seams = [box(1, 900, 3) | move(s * 300.3, 0, 1000) for s in [-1, 1]] | mat("MP_Speaker")
rack_casters = [cyl(26, 22, segs=24, axis=x) | move((i % 2 * 2 - 1) * 190, (i // 2 * 2 - 1) * 440, 27) for i in range(4)] | mat("MP_Rubber")
rack_feet_nuts = [cyl(12, 18, segs=6) | align_z0(12) | move((i % 2 * 2 - 1) * 250, (i // 2 * 2 - 1) * 440, 0) for i in range(4)] | mat("MP_Alu")
rack_post_frame = [box(3, 3, 1870) | move((i % 2 * 2 - 1) * 261, -500, 1000) for i in range(2)] | mat("MP_Alu")
rack_pdu = box(48, 44, 1500) | bevel(vertical, 3, segs=1) | align_z0(200) | move(-262, 440, 0) | mat("MP_Powder")
rack_pdu_outlets = [box(24, 2, 26) | move(-262, 462.4, 280 + 58 * i) for i in range(24)] | mat("MP_Speaker")
rack_strap = tube([(262, -492, 80), (262, -508, 74), (255, -508, 50), (250, -470, 40)], r=3) | mat("MP_Cable_Yellow")
rack_pull_chassis__screws = ([scr((i % 2 * 2 - 1) * 233, -437, uz(27) + 44.45 + (i // 2 * 2 - 1) * 37.5, 3.6) for i in range(4)] + [scz((i % 2 * 2 - 1) * 206, -390 + 230 * (i // 2), uz(27) + 88, 4) for i in range(8)]) | mat("MP_Alu")
rack_pull_chassis__lid = [box(90, 26, 2) | align_z0(uz(27) + 88) | move(0, 60, 0), box(430, 2, 1) | align_z0(uz(27) + 88.2) | move(0, 20, 0)] | mat("MP_Powder")
rack_pull_chassis__label = [box(70, 46, 0.6) | align_z0(uz(27) + 88.4) | move(-140, 60, 0)] | mat("MP_Badge")
rack_pull_caddies__latches = [box(9, 3, 12) | bevel(top_rim, 1, segs=1) | move(-186.3 + 16.2 * i, -440.8, uz(27) + 70) for i in range(24)] | mat("MP_Alu")
rack_pull_caddies__grilles = [box(10, 1, 28) | move(-186.3 + 16.2 * i, -440.3, uz(27) + 40) for i in range(24)] | mat("MP_Speaker")
rack_pull_rails__holes = [box(2, 26, 6) | move((i % 2 * 2 - 1) * 226, -360 + 70 * (i // 2), uz(27) + 44.45) for i in range(20)] | mat("MP_Speaker")
''')

# --- eSchoolPROS desk, laptop, phone ------------------------------------------------------
ITEMS['desk'] = ('v001', 'v002', [
    # a real bottom row: four keys, a space bar, five keys
    ('laptop_keys = [box', 'laptop_keys = [box(89.4, 15.4, 1.2) | bevel(vertical, 2, segs=2) | move(-159.5, -45, 758.6)] + [box'),
    ('floor(i / 14), 758.6) for i in range(70)]', 'floor(i / 14), 758.6) for i in range(14, 70)] + [box(15.4, 15.4, 1.2) | bevel(vertical, 2, segs=2) | move(-270.5 + 18.5 * i, -45, 758.6) for i in [0, 1, 2, 3, 9, 10, 11, 12, 13]]'),
], '''
desk_bolts = ([cyl(8, 4, segs=6, axis=x) | move((i % 2 * 2 - 1) * 541, (i // 2 % 2 * 2 - 1) * 255, 60 + 640 * (i // 4)) for i in range(8)] + [cyl(6, 3, segs=16, axis=y) | move((i % 2 * 2 - 1) * 470, 263, 430 + 240 * (i // 2)) for i in range(4)]) | mat("MP_Alu")
desk_brackets = [box(60, 5, 60) | bevel(vertical, 2, segs=1) | move(s * 470, 262, 550) for s in [-1, 1]] | mat("MP_MedGrey")
desk_foot_caps = [box(44, 14, 29) | bevel(all, 3, segs=2) | move((i % 2 * 2 - 1) * 520, (i // 2 * 2 - 1) * 280, 12.5) for i in range(4)] | mat("MP_Rubber")
desk_grommet = discringz(34, 8, 4) | bevel(all, 1, segs=1) | move(400, 215, 751) | mat("MP_Powder")
desk_grommet_hole = cyl(26, 1, segs=40) | align_z0(749.6) | move(400, 215, 0) | mat("MP_Speaker")
desk_hook = [box(8, 60, 8) | bevel(all, 2, segs=1) | move(545, -120, 640), box(8, 8, 40) | bevel(all, 2, segs=1) | move(568 - 0, -120, 652), box(30, 8, 8) | bevel(all, 2, segs=1) | move(556, -120, 636)] | mat("MP_Alu")
desk_tray = [box(700, 2, 40) | move(0, 180, 690), box(700, 90, 2) | move(0, 220, 671)] | mat("MP_MedGrey")

laptop_legends = ([box(2.4, 3, 0.2) | move(-150 - 120.5 + 18.5 * (i % 14) - 2.4, -45 + 18.5 * floor(i / 14) + 2.4, 759.3) for i in range(14, 70)] + [box(5, 1.6, 0.2) | move(-270.5 + 18.5 * i, -45, 759.3) for i in [0, 1, 2, 3, 9, 10]]) | mat("MP_Badge")
laptop_grille = [cyl(0.8, 0.4, segs=6) | move(-150 + (i % 2 * 2 - 1) * (143 + 3 * (i // 2 % 2)), -56 + 5 * (i // 4), 759) for i in range(80)] | mat("MP_Speaker")
laptop_hinges = [cyl(4, 54, segs=20, axis=x) | move(-150 + s * 96, 66.5, 758) for s in [-1, 1]] | mat("MP_SpaceGrey")
laptop_ports = ([box(1, 9, 3) | bevel(all, 0.4, segs=1) | move(1.8, -60 + 14 * i, 754) for i in range(2)] + [cyl(1.8, 1, segs=16, axis=x) | move(1.8, -28, 754), box(1, 13, 4.6) | move(1.8, 0, 754)]) | mat("MP_Speaker")
laptop_power = box(3, 5, 1) | move(-303.4, -38, 756.4) | mat("MP_LED_Status")
laptop_plug = [box(18, 9, 6) | bevel(all, 2, segs=2) | move(-311, -36, 754)] | mat("MP_Pad")
laptop_cable = tube([(-318, -36, 754), (-336, -36, 752.6), (-352, 0, 752.6), (-352, 120, 752.6), (-300, 210, 752.6), (-120, 236, 752.6), (180, 232, 752.6), (340, 226, 752.6), (392, 216, 754), (400, 214, 745)], r=2) | mat("MP_Pad")
laptop_lid__gasket = framey(296, 204, 2, 0.5) | move(0, -1.2, 108) | rot(-20, 0, 0) | move(-150, 66, 759) | mat("MP_Rubber")
laptop_lid__mics = [cyl(0.6, 0.4, segs=8, axis=y) | move(s * 9, -1.2, 206) | rot(-20, 0, 0) | move(-150, 66, 759) for s in [-1, 1]] | mat("MP_Speaker")
laptop_lid__mark = [box(26, 0.6, 5) | move(0, 5.7, 118), box(5, 0.6, 26) | move(-10.5, 5.7, 107), box(5, 0.6, 26) | move(10.5, 5.7, 107)] | rot(-20, 0, 0) | move(-150, 66, 759) | mat("MP_SpaceGrey")

phone_buttons = [box(1.6, 3, 20) | bevel(all, 0.6, segs=1) | move(36.2, 0, 26) | rot(-25, 0, 0) | move(190, -50, 825), box(1.6, 3, 12) | bevel(all, 0.6, segs=1) | move(-36.2, 0, 40) | rot(-25, 0, 0) | move(190, -50, 825), box(1.6, 3, 12) | bevel(all, 0.6, segs=1) | move(-36.2, 0, 24) | rot(-25, 0, 0) | move(190, -50, 825)] | mat("MP_PhoneTi")
phone_lens_rings = [cyl(5.6, 1.6, segs=24, axis=y) | move(-22 + 12 * (i % 2), 6.6, 46 + 12 * (i // 2)) | rot(-25, 0, 0) | move(190, -50, 825) for i in range(3)] | mat("MP_Alu")
phone_lenses = [cyl(4.2, 2, segs=24, axis=y) | move(-22 + 12 * (i % 2), 6.8, 46 + 12 * (i // 2)) | rot(-25, 0, 0) | move(190, -50, 825) for i in range(3)] | mat("MP_Lens")
phone_pads = [box(60, 3, 3) | move(190, -88.5, 768.4), box(50, 2, 40) | move(0, -4, 6) | rot(-25, 0, 0) | move(190, -52.2, 804)] | mat("MP_Rubber")
phone_cable = tube([(190, -14, 754), (190, 20, 752.6), (230, 110, 752.6), (330, 190, 752.6), (394, 208, 754), (402, 210, 745)], r=1.8) | mat("MP_Rubber")
''')

# --- AN01 Partner Dashboard ---------------------------------------------------------------
ITEMS['story_an01'] = ('v001', 'v002', [], '''
slot_trim = trimz(0, 20, 664, 64, 12, 2.4) | mat("MP_SpaceGrey")
slot_screws = [cyl(3.4, 1, segs=12) | align_z0(2.2) | move((i % 2 * 2 - 1) * (338 - 169 * (i // 4)), 20 + (i // 2 % 2 * 2 - 1) * 38, 0) for i in range(8)] | mat("MP_Alu")

q_screws = ([scz(-640 + (i % 2 * 2 - 1) * 190, 360 + (i // 2 * 2 - 1) * 104, 25, 4) for i in range(4)] + [scr(-540 - 200 * i, 244.6, 14, 3) for i in range(1)]) | mat("MP_SpaceGrey")
q_rollers = [cyl(1.6, 46, segs=10, axis=y) | move(-640 + 14 * (i % 12), 298 + 62 * (i // 12), 14.4) for i in range(36)] | mat("MP_Alu")
q_sensors = ([box(12, 9, 14) | bevel(all, 2, segs=2) | align_z0(25) | move(-446, 298 + 62 * i, 0) for i in range(2)] + [box(12, 9, 14) | bevel(all, 2, segs=2) | align_z0(25) | move(-640, 329 + 62 * i, 0) for i in range(2)]) | mat("MP_SpaceGrey")
q_eyes = ([cyl(2.6, 1.4, segs=14, axis=y) | move(-446, 293 + 62 * i, 32) for i in range(2)] + [cyl(2.6, 1.4, segs=14, axis=y) | move(-640, 324 + 62 * i, 32) for i in range(2)]) | mat("MP_Glow_Q")
q_labels = [box(16, 26, 1) | align_z0(25.6) | move(-832, y, 0) for y in [298, 360, 422]] | mat("MP_Track")
q_feet = [cyl(13, 6, segs=20) | align_z0(-2) | move(-640 + (i % 2 * 2 - 1) * 175, 360 + (i // 2 * 2 - 1) * 90, 0) for i in range(4)] | mat("MP_SpaceGrey")
q_alert_base = [cyl(17, 5, segs=32) | bevel(top_rim, 2, segs=1) | align_z0(24) | move(-470, 450, 0)] | mat("MP_SpaceGrey")
q_gland = discringz(12, 6, 4) | move(-560, 540, 1.5) | mat("MP_Alu")
q_cable = tube([(-560, 474, 12), (-560, 488, 12), (-560, 534, 9), (-560, 540, -8)], r=5) | mat("MP_SpaceGrey")
q_plug = box(30, 18, 14) | bevel(all, 3, segs=2) | move(-560, 480, 12) | mat("MP_SpaceGrey")
''' + ''.join(f'''tok_{i}__label = [box(24, 3, 0.8) | align_z0(31.8) | move({x} + 3, {y} + 5, 0), box(16, 2.4, 0.8) | align_z0(31.8) | move({x} - 1, {y} - 1, 0), cyl(3, 0.8, segs=14) | align_z0(31.8) | move({x} - 13, {y} + 4, 0)] | mat("MP_Card")
''' for i, (x, y) in enumerate([(-790, 298), (-734, 298), (-678, 298), (-790, 360), (-734, 360), (-678, 360), (-790, 422), (-734, 422)])) + '''
cal_frame = framey(352, 242, 3, 4) | move(640, 359, 195) | mat("MP_Alu")
cal_head_marks = [box(20, 1, 3) | move(528 + 56 * i, 355, 283) for i in range(5)] | mat("MP_Card")
cal_tile_marks = [box(26, 1, 3) | move(528 + 56 * (i % 5) - 4, 353.8, 268 - 56 * (i // 5 % 3) - 9 * (i // 15)) for i in range(30)] | mat("MP_Track")
cal_bolts = ([scz(640 + (i % 2 * 2 - 1) * 92, 390 + (i // 2 * 2 - 1) * 62, 13, 5) for i in range(4)] + [cyl(7, 78, segs=6, axis=x) | move(640, 395, 48)]) | mat("MP_SpaceGrey")
cal_buttons = [cyl(4, 4, segs=16, axis=x) | move(831, 380, 240 - 18 * i) for i in range(3)] | mat("MP_Alu")
cal_hi_0__mark = [box(26, 1, 4) | move(584, 347.6, 262), box(16, 1, 3) | move(579, 347.6, 252)] | mat("MP_Card")
cal_hi_1__mark = [box(26, 1, 4) | move(584, 347.6, 206), box(16, 1, 3) | move(579, 347.6, 196)] | mat("MP_Card")
cal_hi_2__mark = [box(26, 1, 4) | move(584, 347.6, 150), box(16, 1, 3) | move(579, 347.6, 140)] | mat("MP_Card")

res_screws = [scz(-620 + (i % 2 * 2 - 1) * 210, -240 + (i // 2 * 2 - 1) * 119, 21, 4) for i in range(4)] | mat("MP_SpaceGrey")
res_rims = [box(116, 156, 2) | align_z0(21.2) | cut(box(110, 150, 10), at=(0, 0, 22)) | move(x, -225, 0) for x in [-755, -620, -485]] | mat("MP_SpaceGrey")
res_lamp_rims = [discringz(13, 3, 3) | move(x, -335, 23) for x in [-755, -620, -485]] | mat("MP_SpaceGrey")
res_names = [box(60, 5, 1) | align_z0(21.6) | move(x + 48 - 0, -335, 0) for x in [-755, -620, -485]] | mat("MP_Track")
res_feet = [cyl(13, 6, segs=20) | align_z0(-2) | move(-620 + (i % 2 * 2 - 1) * 190, -240 + (i // 2 * 2 - 1) * 100, 0) for i in range(4)] | mat("MP_SpaceGrey")
''' + ''.join(f'''res_card_{i}__person = [cyl(6, 1, segs=20) | align_z0(24.6) | move({x} - 30, -243, 0), cyl(11, 1, segs=24) | align_z0(24.6) | cut(box(30, 14, 6), at=(0, -9, 25)) | move({x} - 30, -262, 0), box(44, 4, 1) | align_z0(24.6) | move({x} + 14, -246, 0), box(34, 4, 1) | align_z0(24.6) | move({x} + 9, -256, 0)] | mat("MP_CardInk")
res_card_{i}__clip = [box(30, 12, 5) | bevel(all, 1.6, segs=2) | align_z0(24) | move({x}, -163, 0), cyl(3, 34, segs=12, axis=x) | move({x}, -168, 29)] | mat("MP_Alu")
''' for i, x in enumerate([-755, -620, -485])) + '''
wl_collars = [cyl(35, 10, segs=40) | bevel(top_rim, 3, segs=2) | align_z0(29) | move(620 + x, -240, 0) for x in [-135, -45, 45, 135]] | mat("MP_SpaceGrey")
wl_ticks = [box(12 - 5 * min(1, i // 4 % 5), 1, 1.6) | move(485 + 90 * (i % 4) + 16 , -266.5, 52 + 12 * (i // 4)) for i in range(80)] | mat("MP_Track")
wl_caps_detail = ([cyl(9, 8, segs=6) | align_z0(303) | move(485 + 90 * i, -240, 0) for i in range(4)] + [box(272, 10, 6) | bevel(all, 2, segs=1) | align_z0(296) | move(620, -204, 0)]) | mat("MP_SpaceGrey")
wl_rods = [cyl(3.5, 266, segs=14) | align_z0(30) | move(x, -204, 0) for x in [530, 620, 710]] | mat("MP_Alu")
wl_bolts = [scz(620 + (i % 2 * 2 - 1) * 186, -240 + (i // 2 * 2 - 1) * 44, 29, 4) for i in range(4)] | mat("MP_SpaceGrey")
wl_feet = [cyl(12, 6, segs=20) | align_z0(-2) | move(620 + s * 170, -240, 0) for s in [-1, 1]] | mat("MP_SpaceGrey")

con_frame = framey(604, 382, 3, 4) | move(0, -5, 200) | mat("MP_Alu")
con_screws = [scr((i % 2 * 2 - 1) * 311, -5, 200 + (i // 2 * 2 - 1) * 200, 3.4) for i in range(4)] | mat("MP_Alu")
con_dial = [discring(99, 2.4, 3) | move(170, -8, 200), discring(70, 2, 3) | move(170, -8, 200)] | mat("MP_Alu")
con_dial_ticks = [box(2, 2, 7) | move(0, 0, 60) | rot(0, 30 * i, 0) | move(170, -8, 200) for i in range(12)] | mat("MP_Track")
con_scale = [box(8, 2, 1.6) | move(-245 + 62 * (i % 4) + 26, -8, 50 + 22 * (i // 4)) for i in range(44)] | mat("MP_Track")
con_labels = ([box(30, 2, 4) | move(-250 + 52 * i, -8, 301) for i in range(6)] + [box(24, 2, 4) | move(-245 + 62 * i, -8, 36) for i in range(4)] + [box(70, 2, 5) | move(170, -8, 82), box(44, 2, 4) | move(170, -8, 70)]) | mat("MP_Track")
con_side_vents = [box(1.6, 22, 4) | move((i % 2 * 2 - 1) * 320, 22, 90 + 10 * (i // 2)) for i in range(24)] | mat("MP_Track")
con_top = [box(60, 12, 2) | move(0, 20, 400.6), cyl(4, 2, segs=20, axis=y) | move(0, -6, 397)] | mat("MP_BlackGlass")
''')

# --- AN02 visitorPROS ---------------------------------------------------------------------
_P2 = '| rot(-15, 0, 0) | move(-600, 70, 215)'
_K2 = '| rot(-15, 0, 0) | move(0, 50, 470)'
_H2 = '| rot(-12, 0, 0) | move(420, 450, 230)'
ITEMS['story_an02'] = ('v001', 'v002', [], f'''
slot_trim = trimz(0, -25, 330, 270, 11, 2.4) | mat("MP_SpaceGrey")
slot_screws = [cyl(3.4, 1, segs=12) | align_z0(2.2) | move((i % 2 * 2 - 1) * 170.5, -25 + (i // 2 * 2 - 1) * 140.5, 0) for i in range(4)] | mat("MP_Alu")

ph_buttons = [box(3, 6, 44) | bevel(all, 1.2, segs=1) | move(90.5, 0, 60) {_P2}, box(3, 6, 26) | bevel(all, 1.2, segs=1) | move(-90.5, 0, 90) {_P2}, box(3, 6, 26) | bevel(all, 1.2, segs=1) | move(-90.5, 0, 56) {_P2}] | mat("MP_Alu")
ph_frame = framey(166, 344, 2, 3) | move(0, -6.8, 0) {_P2} | mat("MP_Alu")
ph_camera = [cyl(3.4, 1.6, segs=20, axis=y) | move(0, -8.6, 160) {_P2}, box(30, 1, 3) | move(0, -8.4, 168) {_P2}] | mat("MP_Track")
ph_dock = ([cyl(8, 176, segs=20, axis=x) | move(-600, 104, 24)] + [scz(-600 + (i % 2 * 2 - 1) * 104, 90 + (i // 2 * 2 - 1) * 74, 13, 5) for i in range(4)]) | mat("MP_SpaceGrey")
ph_pads = [box(26, 12, 5) | bevel(all, 1.6, segs=1) | align_z0(38) | move(-600 + s * 70, 10, 0) for s in [-1, 1]] | mat("MP_Ink")
ph_gland = discringz(12, 6, 4) | move(-600, 235, 1.5) | mat("MP_Alu")
ph_cable = tube([(-600, 178, 9), (-600, 192, 9), (-600, 229, 6), (-600, 235, -8)], r=4.5) | mat("MP_Ink")
ph_apps = [box(20, 1, 20) | bevel(vertical, 0.4, segs=1) | move(-54 + 36 * (i % 4), -9, -80 - 34 * (i // 4)) {_P2} for i in range(8)] | mat("MP_Glow_A")
ph_invite__ink = [box(76, 1, 7) | move(-12, -12, 34) {_P2}, box(92, 1, 4) | move(-4, -12, 20) {_P2}, box(64, 1, 4) | move(-18, -12, 10) {_P2}, box(44, 1, 14) | move(28, -12, -14) {_P2}] | mat("MP_White")

pass_card__clip = [box(34, 8, 2.4) | bevel(all, 0.8, segs=1) | align_z0(3.4) | move(-560, -174, 0), box(18, 22, 3) | bevel(all, 1, segs=1) | align_z0(3.6) | move(-560, -164, 0), cyl(5, 6, segs=18) | align_z0(3) | move(-560, -156, 0)] | mat("MP_Alu")
pass_card__edge = [box(150, 1.6, 0.6) | align_z0(3.9) | move(-600, -252, 0), box(26, 5, 0.6) | align_z0(3.9) | move(-622, -180, 0)] | mat("MP_Track")
pass_photo__person = [cyl(7, 1, segs=22) | align_z0(5.2) | move(-660, -204, 0), cyl(14, 1, segs=28) | align_z0(5.2) | cut(box(40, 18, 8), at=(0, -11, 6)) | move(-660, -228, 0)] | mat("MP_White")

kiosk_seams = ([box(1, 1, 250) | move(s * 40, -20.4, 130) for s in [-1, 1]] + [box(81, 1, 1.4) | move(0, -20.4, z) for z in [30, 240]]) | mat("MP_Ink")
kiosk_vents = [box(40, 1, 2.4) | bevel(all, 0.4, segs=1) | move(0, -20.4, 60 + 7 * i) for i in range(8)] | mat("MP_Ink")
kiosk_lock = ([cyl(5, 3, segs=20, axis=y) | move(28, -21, 200)] + [scz((i % 2 * 2 - 1) * 100, -60 + (i // 2 * 2 - 1) * 56, 293, 2.6) for i in range(4)]) | mat("MP_SpaceGrey")
kiosk_reader_rim = [box(198, 118, 2.4) | align_z0(293.4) | cut(box(190, 110, 12), at=(0, 0, 294)) | move(0, -60, 0)] | mat("MP_Alu")
kiosk_reader_marks = [box((i % 2) * 14 + 2, (1 - i % 2) * 14 + 2, 0.6) | align_z0(295.8) | move((i // 2 % 2 * 2 - 1) * (84 - (i % 2) * 6), -60 + (i // 4 * 2 - 1) * (46 - (1 - i % 2) * 6), 0) for i in range(8)] | mat("MP_Glow_B")
kiosk_hinge = [cyl(12, 84, segs=24, axis=x) | move(0, 62, 414), cyl(8, 94, segs=6, axis=x) | move(0, 62, 414)] | mat("MP_Alu")
kiosk_head_frame = framey(280, 180, 2.4, 3) | move(0, -12.4, 0) {_K2} | mat("MP_Alu")
kiosk_camera = [cyl(5, 5, segs=20, axis=y) | move(0, -13, 95.5) {_K2}] | mat("MP_Track")
kiosk_dots = ([cyl(2, 1, segs=12, axis=y) | move(-120 + 10 * i, -14.4, 70) {_K2} for i in range(3)] + [box(120, 1, 5) | move(0, -14.4, -70) {_K2}]) | mat("MP_Glow_B")
kiosk_foot = box(150, 150, 14) | bevel(vertical, 14, segs=3) | align_z0(-20) | move(0, 40, 0) | mat("MP_SpaceGrey")

gate_plinths = [box(100, 390, 10) | bevel(vertical, 18, segs=3) | align_z0(0) | move(x, 20, 0) for x in [520, 760]] | mat("MP_Alu")
gate_sensors = [cyl(4, 1.6, segs=16, axis=x) | move(565.6 + 148.8 * (i % 2), -130 + 50 * (i // 2 % 7), 100 + 150 * (i // 14)) for i in range(28)] | mat("MP_BlackGlass")
gate_nose = [box(64, 2, 190) | move(x, -171, 170) for x in [520, 760]] | mat("MP_BlackGlass")
gate_nose_light = [box(40, 1, 3) | move(x, -172.6, 246) for x in [520, 760]] | mat("MP_Glow_C")
gate_seams = [box(1, 1.6, 270) | move(520 + 240 * (i % 2) + (i // 2 % 2 * 2 - 1) * 45.2, -90 + 220 * (i // 4), 155) for i in range(8)] | mat("MP_Ink")
gate_posts = [cyl(6, 226, segs=20) | align_z0(56) | move(x, 20, 0) for x in [565, 715]] | mat("MP_Alu")
gate_reader_mark = [discringz(8 + 6 * i, 1.8, 0.8) | cut(box(60, 30, 8), at=(0, -15 + 2 * i, 0)) | move(520, -70, 324.4) for i in range(3)] | mat("MP_Glow_C")
gate_lamp_rims = [box(58, 48, 2) | align_z0(313.6) | cut(box(50, 40, 10), at=(0, 0, 314)) | move(x, -130, 0) for x in [520, 760]] | mat("MP_SpaceGrey")
gate_wing_a__clamps = [box(20, 14, 24) | bevel(all, 3, segs=2) | move(574, 20, z) for z in [105, 235]] | mat("MP_Alu")
gate_wing_b__clamps = [box(20, 14, 24) | bevel(all, 3, segs=2) | move(706, 20, z) for z in [105, 235]] | mat("MP_Alu")

host_frame = framey(304, 194, 2.4, 3) | move(0, -8, 0) {_H2} | mat("MP_Alu")
host_buttons = [box(3, 7, 26) | bevel(all, 1.2, segs=1) | move(160.5, 0, 70 - 34 * i) {_H2} for i in range(2)] | mat("MP_Alu")
host_camera = [cyl(3, 2, segs=18, axis=y) | move(0, -8.6, 100.6) {_H2}] | mat("MP_Track")
host_hinge = ([cyl(12, 70, segs=24, axis=x) | move(420, 462, 134)] + [scz(420 + (i % 2 * 2 - 1) * 94, 440 + (i // 2 * 2 - 1) * 62, 13, 5) for i in range(4)]) | mat("MP_SpaceGrey")
host_rows = ([box(180 - 30 * (i % 2), 1, 5) | move(-14 - 15 * (i % 2), -10, -14 - 14 * i) {_H2} for i in range(3)] + [cyl(5, 1, segs=16, axis=y) | move(-116, -10, -14 - 14 * i) {_H2} for i in range(3)]) | mat("MP_Glow_D")
host_note__ink = [cyl(11, 1, segs=24, axis=y) | move(-96, -13, 20) {_H2}, box(120, 1, 7) | move(-14, -13, 29) {_H2}, box(90, 1, 5) | move(-29, -13, 14) {_H2}] | mat("MP_White")
''')

# --- AN03 eHealthPROS ---------------------------------------------------------------------
_D3 = '| rot(-12, 0, 0) | move(580, 215, 200)'
ITEMS['story_an03'] = ('v001', 'v002', [], f'''
slot_trim = trimz(0, -20, 340, 80, 11, 2.4) | mat("MP_SpaceGrey")
slot_screws = [cyl(3.4, 1, segs=12) | align_z0(2.2) | move((i % 2 * 2 - 1) * 175.5, -20 + (i // 2 * 2 - 1) * 45.5, 0) for i in range(4)] | mat("MP_Alu")

ecg_frame = framey(910, 270, 3, 4) | move(0, 424, 190) | mat("MP_Alu")
ecg_rows = [box(860, 0.8, 0.8) | move(0, 422.6, 90 + 40 * i) for i in range(6)] | mat("MP_Track")
ecg_ticks = [box(1.4, 1, 6) | move(-440 + 20 * i, 422.5, 62) for i in range(45)] | mat("MP_Track")
ecg_screws = [scr((i % 2 * 2 - 1) * 463, 424.6, 190 + (i // 2 * 2 - 1) * 142, 3) for i in range(4)] | mat("MP_Alu")
ecg_knobs = [cyl(11, 12, segs=28, axis=y) | bevel(all, 2, segs=1) | move(-420 + 46 * i, 390, 20) for i in range(3)] | mat("MP_SpaceGrey")
ecg_knob_marks = [box(2, 1, 8) | move(-420 + 46 * i, 383.6, 23) for i in range(3)] | mat("MP_White")
ecg_sockets = [cyl(8, 4, segs=24, axis=y) | move(260 + 34 * i, 394, 20) for i in range(5)] | mat("MP_SpaceGrey")
ecg_plugs = [cyl(6, 18, segs=18, axis=y) | move(260 + 34 * i, 384, 20) for i in range(3)] | mat("MP_White")
ecg_leads = [tube([(260 + 34 * i, 376, 20), (260 + 34 * i, 350, 14), (262 + 32 * i, 334, 8), (264 + 30 * i, 322, 3), (264 + 30 * i, 318, -8)], r=2.6) for i in range(3)] | mat("MP_White")
ecg_glands = [discringz(9, 5, 4) | move(264 + 30 * i, 318, 1.5) for i in range(3)] | mat("MP_Alu")
ecg_handles = [box(12, 26, 120) | bevel(all, 5, segs=3) | move(s * 477, 440, 190) for s in [-1, 1]] | mat("MP_Alu")
ecg_vents = [box(60, 1, 3) | move(-130 + 80 * (i % 4), 394.6, 14 + 7 * (i // 4)) for i in range(12)] | mat("MP_Ink")

it0_clip = [box(80, 24, 6) | bevel(all, 2, segs=2) | align_z0(14) | move(-590, -136, 0), cyl(5, 66, segs=16, axis=x) | move(-590, -128, 20), box(44, 14, 4) | bevel(all, 1.5, segs=1) | align_z0(20) | move(-590, -142, 0)] | mat("MP_Alu")
it0_cross = [box(26, 8, 1) | align_z0(14) | move(-516, -222, 0), box(8, 26, 1) | align_z0(14) | move(-516, -222, 0)] | mat("MP_Accent")
it0_table = ([box(170, 1.4, 0.8) | align_z0(14) | move(-568, -181 - 22 * i, 0) for i in range(4)] + [box(34, 5, 0.8) | align_z0(14) | move(-496, -192 - 0 * i, 0) for i in range(1)]) | mat("MP_Track")
it0_edge = [box(212, 5, 7) | bevel(all, 1.5, segs=1) | align_z0(0) | move(-580, -300, 0)] | mat("MP_SpaceGrey")

it1_rims = [discringz(18.5, 2.5, 3) | move(-580 + 44 * (i - 2), 200, 50.6) for i in range(5)] | mat("MP_SpaceGrey")
it1_labels = [box(20, 1.4, 34) | move(-580 + 44 * (i - 2), 184.8, 150) for i in range(5)] | mat("MP_White")
it1_codes = ([box(1 + (i // 5 % 2), 0.8, 12) | move(-580 + 44 * (i % 5 - 2) - 7 + 2.6 * (i // 5), 183.9, 144) for i in range(30)] + [box(12, 0.8, 2.4) | move(-582 + 44 * (i - 2), 183.9, 160) for i in range(5)]) | mat("MP_Ink")
it1_marks = [box(7, 1, 1) | move(-588 + 44 * (i % 5 - 2), 185.4, 70 + 10 * (i // 5)) for i in range(30)] | mat("MP_Track")
it1_cap_ribs = [box(2, 1.6, 11) | move(16, 0, 0) | rot(0, 0, 45 * (i // 5)) | move(-580 + 44 * (i % 5 - 2), 200, 202) for i in range(40)] | mat("MP_Accent")
it1_plate = ([box(70, 1.6, 14) | move(-580, 159.6, 24)] + [scr(-580 + s * 104, 159.6, 25, 4) for s in [-1, 1]]) | mat("MP_SpaceGrey")

it2_foil = [box(188, 118, 0.8) | bevel(vertical, 0.3, segs=1) | align_z0(7.8) | move(620, -230, 0)] | mat("MP_Track")
it2_cells = [discringz(17, 2, 3) | move(560 + 40 * (i % 4), -260 + 50 * (i // 4), 9.6) for i in range(8)] | mat("MP_Alu")
it2_scores = ([box(1.4, 116, 1) | align_z0(8.4) | move(580 + 40 * i, -230, 0) for i in range(3)] + [box(186, 1.4, 1) | align_z0(8.4) | move(620, -235, 0)]) | mat("MP_Ink")
it2_cap_ribs = [box(3, 3, 22) | bevel(all, 0.9, segs=1) | move(58, 0, 0) | rot(0, 0, 15 * i) | move(650, -105, 164) for i in range(24)] | mat("MP_SpaceGrey")
it2_label_ink = [box(40, 1, 5) | move(650, -161.4, 88), box(30, 1, 3) | move(645, -161.4, 78), box(34, 1, 3) | move(647, -161.4, 70), box(24, 1, 3) | move(642, -161.4, 62)] | mat("MP_White")
it2_neck = cyl(50, 6, segs=40) | align_z0(147) | move(650, -105, 0) | mat("MP_Track")

it3_frame = framey(284, 184, 2.4, 3) | move(0, -8, 0) {_D3} | mat("MP_Alu")
it3_hinge = ([cyl(12, 82, segs=24, axis=x) | move(580, 230, 104)] + [scz(580 + (i % 2 * 2 - 1) * 104, 200 + (i // 2 * 2 - 1) * 68, 13, 5) for i in range(4)]) | mat("MP_SpaceGrey")
it3_buttons = [cyl(3, 2, segs=14, axis=y) | move(98 + 12 * i, -8.4, -96.4) {_D3} for i in range(4)] | mat("MP_Alu")
it3_lines = [box(250, 0.8, 1) | move(0, -9.6, -40 + 30 * i) {_D3} for i in range(4)] | mat("MP_Track")
it3_probe = [cyl(9, 60, segs=24, axis=y) | bevel(all, 3, segs=2) | move(724, 160, 12), box(26, 20, 16) | bevel(all, 6, segs=3) | move(724, 122, 12)] | mat("MP_White")
it3_probe_cord = tube([(724, 190, 12), (724, 220, 6), (700, 250, 5), (660, 262, 6), (600, 262, 10)], r=3) | mat("MP_Ink")

pr_frame = framey(276, 376, 2.4, 3) | move(0, -35.4, 180) | mat("MP_Alu")
pr_person = [cyl(10, 1, segs=24, axis=y) | move(-90, -40, 340), cyl(19, 1, segs=30, axis=y) | cut(box(50, 6, 24), at=(0, 0, -15)) | move(-90, -40, 309)] | mat("MP_White")
pr_slot_frames = [framey(240, 40, 1.6, 2) | move(0, -37.6, 255 - 60 * i) for i in range(4)] | mat("MP_Alu")
pr_lamp_rims = [discring(13, 2, 3) | move(-90 + 60 * i, -37.4, 30) for i in range(4)] | mat("MP_Alu")
pr_vents = [box(1.6, 14, 4) | move((i % 2 * 2 - 1) * 150, -20, 60 + 10 * (i // 2)) for i in range(20)] | mat("MP_Ink")
''' + ''.join(f'''card_{i}__ink = [cyl(9, 1, segs=22, axis=y) | move(-98, -42.8, {z}), box(96, 1, 6) | move(-24, -42.8, {z} + 6), box(70, 1, 4) | move(-37, -42.8, {z} - 6), box(24, 1, 14) | move(92, -42.8, {z})] | mat("MP_White")
''' for i, z in enumerate([255, 195, 135, 75])) + '''
rep_0_frame = ([framey(244, 164, 2, 3) | move(-400, -208.4, 250)] + [cyl(8, 60, segs=20, axis=x) | move(-400, -190, 164)]) | mat("MP_Alu")
rep_1_frame = ([framey(244, 164, 2, 3) | move(400, -208.4, 250)] + [cyl(8, 60, segs=20, axis=x) | move(400, -190, 164)]) | mat("MP_Alu")
rep_0_grid = ([box(214, 0.8, 1) | move(-400, -210.2, 179 + 28 * i) for i in range(5)] + [box(70, 1, 5) | move(-470, -210.2, 320)]) | mat("MP_Track")
rep_1_grid = ([box(214, 0.8, 1) | move(400, -210.2, 179 + 28 * i) for i in range(5)] + [box(70, 1, 5) | move(330, -210.2, 320)]) | mat("MP_Track")
rep_0_screws = [scz(-400 + (i % 2 * 2 - 1) * 66, -200 + (i // 2 * 2 - 1) * 46, 9, 4) for i in range(4)] | mat("MP_SpaceGrey")
rep_1_screws = [scz(400 + (i % 2 * 2 - 1) * 66, -200 + (i // 2 * 2 - 1) * 46, 9, 4) for i in range(4)] | mat("MP_SpaceGrey")
''')

# --- AN04 eDataPROS -----------------------------------------------------------------------
_S4 = '| rot(-20, 0, 0) | move(-600, -200, 106)'
ITEMS['story_an04'] = ('v001', 'v002', [], f'''
slot_trim = trimz(0, 60, 260, 260, 11, 2.4) | mat("MP_SpaceGrey")
slot_screws = [cyl(3.4, 1, segs=12) | align_z0(2.2) | move((i % 2 * 2 - 1) * 135.5, 60 + (i // 2 * 2 - 1) * 135.5, 0) for i in range(4)] | mat("MP_Alu")

db_slots = [box(34, 4, 26) | bevel(all, 1.4, segs=1) | move(0, -109.4, 0) | rot(0, 0, -72 + 24 * (i % 7)) | move(-600, 280, 45 + 62 * (i // 7)) for i in range(21)] | mat("MP_BlackGlass")
db_handles = [box(18, 3, 4) | bevel(all, 1, segs=1) | move(0, -112, 6) | rot(0, 0, -72 + 24 * (i % 7)) | move(-600, 280, 45 + 62 * (i // 7)) for i in range(21)] | mat("MP_Alu")
db_leds = [box(4, 2, 3) | move(-9, -112, -7) | rot(0, 0, -72 + 24 * (i % 7)) | move(-600, 280, 45 + 62 * (i // 7)) for i in range(21)] | mat("MP_Glow_A")
db_top = [discringz(92, 4, 3) | move(-600, 280, 195), discringz(60, 3, 3) | move(-600, 280, 195), cyl(24, 6, segs=36) | bevel(top_rim, 2, segs=1) | align_z0(193) | move(-600, 280, 0)] | mat("MP_Alu")
db_bolts = ([cyl(5, 4, segs=6) | align_z0(193) | move(76, 0, 0) | rot(0, 0, 60 * i) | move(-600, 280, 0) for i in range(6)] + [scz(113, 0, 13, 3.4) | rot(0, 0, 22.5 + 45 * i) | move(-600, 280, 0) for i in range(8)]) | mat("MP_SpaceGrey")
db_glands = [discringz(11, 5, 4) | move(-560 + 24 * i, 440, 1.5) for i in range(2)] | mat("MP_Alu")
db_cable = [tube([(-560 + 24 * i, 392, 30), (-560 + 24 * i, 420, 28), (-560 + 24 * i, 438, 14), (-560 + 24 * i, 440, -8)], r=4) for i in range(2)] | mat("MP_Ink")

nas_frame = [framey(238, 152, 3, 4) | move(600, 168.6, 105)] | mat("MP_Alu")
nas_handles = [box(8, 6, 70) | bevel(all, 2, segs=2) | move(528 + 60 * i, 164, 80) for i in range(4)] | mat("MP_Alu")
nas_grilles = [box(26, 1, 2.4) | move(503 + 60 * (i % 4), 165.6, 44 + 7 * (i // 4)) for i in range(56)] | mat("MP_Track")
nas_panel = ([cyl(6, 3, segs=24, axis=y) | move(706, 169, 16), box(14, 2, 7) | move(684, 169.4, 16)] + [scr(488, 169.4, 16, 3)]) | mat("MP_Alu")
nas_top_vents = [box(150, 3, 1) | align_z0(199.6) | move(600, 230 + 9 * i, 0) for i in range(12)] | mat("MP_Ink")
nas_feet = [cyl(14, 6, segs=20) | align_z0(-2) | move(600 + (i % 2 * 2 - 1) * 105, 280 + (i // 2 * 2 - 1) * 85, 0) for i in range(4)] | mat("MP_Ink")
nas_gland = discringz(12, 6, 4) | move(640, 440, 1.5) | mat("MP_Alu")
nas_cable = tube([(640, 388, 40), (640, 420, 38), (640, 438, 20), (640, 440, -8)], r=4) | mat("MP_Ink")

sheet_frame = framey(286, 186, 2.4, 3) | move(0, -9.6, 0) {_S4} | mat("MP_Alu")
sheet_glass = box(286, 1, 186) | move(0, -10, 0) {_S4} | mat("MP_BlackGlass")
sheet_heads = [box(40, 2, 9) | move(-110 + 44 * i, -11, 82) {_S4} for i in range(6)] | mat("MP_Track")
sheet_values = [box(16 + 6 * (i * 7 % 3), 1, 3) | move(-114 + 44 * (i % 6), -12.4, 60 - 30 * (i // 6)) {_S4} for i in range(24)] | mat("MP_White")
sheet_tabs = [box(34, 2, 7) | move(-112 + 40 * i, -11, -84) {_S4} for i in range(3)] | mat("MP_Track")
sheet_stand = ([box(120, 14, 150) | bevel(all, 3, segs=1) | rot(16, 0, 0) | move(-600, -150, 82), cyl(9, 140, segs=20, axis=x) | move(-600, -182, 150)] + [scz(-600 + (i % 2 * 2 - 1) * 136, -220 + (i // 2 * 2 - 1) * 86, 11, 5) for i in range(4)]) | mat("MP_SpaceGrey")

ent_frame = framey(140, 290, 3, 4) | move(620, -340.6, 165) | mat("MP_Alu")
ent_grille = [box(120, 1, 2) | move(620, -342.4, 46 + 6.6 * i) for i in range(36)] | mat("MP_Track")
ent_blades = [box(126, 2, 2.4) | move(620, -342.8, 80 + 40 * i) for i in range(5)] | mat("MP_Alu")
ent_handles = [box(6, 12, 40) | bevel(all, 2.4, segs=2) | move(620 + s * 60, -346, 285) for s in [-1, 1]] | mat("MP_Alu")
ent_power = [cyl(6, 3, segs=24, axis=y) | move(620, -343, 292)] | mat("MP_Glow_D")
ent_side = [box(1.4, 150, 3) | move(620 + (i % 2 * 2 - 1) * 80, -170, 90 + 12 * (i // 2)) for i in range(28)] | mat("MP_Ink")
ent_top = ([scz(620 + (i % 2 * 2 - 1) * 66, -200 + (i // 2 * 2 - 1) * 126, 319, 4) for i in range(4)] + [box(100, 14, 5) | bevel(all, 2, segs=2) | align_z0(319) | move(620, -140, 0)]) | mat("MP_Alu")
ent_feet = [cyl(13, 6, segs=20) | align_z0(-2) | move(620 + (i % 2 * 2 - 1) * 62, -200 + (i // 2 * 2 - 1) * 120, 0) for i in range(4)] | mat("MP_Ink")

core_rods = [cyl(5, 152, segs=18) | align_z0(179) | move(99, 0, 0) | rot(0, 0, 45 + 90 * i) | move(0, 60, 0) for i in range(4)] | mat("MP_Alu")
core_rings = [discringz(106, 14, 7) | bevel(all, 1.5, segs=1) | move(0, 60, z) for z in [186, 328]] | mat("MP_SpaceGrey")
core_nuts = [cyl(9, 6, segs=6) | align_z0(z0) | move(99, 0, 0) | rot(0, 0, 45 + 90 * i) | move(0, 60, 0) for i in range(4)] | mat("MP_SpaceGrey")
core_posts = [cyl(12, 30, segs=24) | align_z0(180) | move(0, 60, 0), cyl(12, 30, segs=24) | align_z0(301) | move(0, 60, 0)] | mat("MP_Alu")
core_fins = [box(150, 3, 3) | move(0, -50.6, 40 + 9 * i) for i in range(12)] | mat("MP_SpaceGrey")
core_ports = [box(22, 4, 14) | bevel(all, 1.4, segs=1) | move(-54 + 36 * i, -50.6, 20) for i in range(4)] | mat("MP_BlackGlass")
core_cap_vents = [box(3, 34, 1.4) | move(0, 52, 0) | rot(0, 0, 20 * i) | move(0, 60, 344.4) for i in range(18)] | mat("MP_Track")

trend_frame = framey(696, 236, 3, 4) | move(0, 527, 160) | mat("MP_Alu")
trend_grid = ([box(520, 0.8, 0.8) | move(-60, 525.8, 105 + 35 * i) for i in range(5)] + [box(2, 1, 6) | move(-300 + 500 * i / 9, 525.6, 66) for i in range(10)] + [box(12, 1, 3) | move(-332, 525.6, 72 + 35 * i) for i in range(6)]) | mat("MP_Track")
trend_title = [box(120, 1, 6) | move(-258, 525.6, 264), box(60, 1, 4) | move(260, 525.6, 246), box(30, 1, 8) | move(260, 525.6, 160)] | mat("MP_Track")
trend_screws = ([scr((i % 2 * 2 - 1) * 354, 527.4, 160 + (i // 2 * 2 - 1) * 123, 2.6) for i in range(4)] + [scz(s * 350, 512, 29, 5) for s in [-1, 1]]) | mat("MP_SpaceGrey")
'''.replace('align_z0(z0)', 'align_z0(189)'))

# --- AN05 eSchoolPROS ---------------------------------------------------------------------
_R5 = '| rot(-14, 0, 0) | move(-580, -170, 112)'
_F5 = '| rot(-15, 0, 0) | move(0, 400, 180)'
_A5 = lambda k: f'| rot(0, 0, {-10 + 10 * k}) | move({520 + 60 * k}, {-200 + 10 * k}, 0)'
ITEMS['story_an05'] = ('v001', 'v002', [], f'''
slot_trim = trimz(0, -60, 340, 80, 11, 2.4) | mat("MP_SpaceGrey")
slot_screws = [cyl(3.4, 1, segs=12) | align_z0(2.2) | move((i % 2 * 2 - 1) * 175.5, -60 + (i // 2 * 2 - 1) * 45.5, 0) for i in range(4)] | mat("MP_Alu")

srec_frame = framey(284, 184, 2.4, 3) | move(0, -8, 0) {_R5} | mat("MP_Alu")
srec_person = [cyl(11, 1, segs=24, axis=y) | move(-90, -12, 52) {_R5}, cyl(22, 1, segs=30, axis=y) | cut(box(60, 6, 28), at=(0, 0, -18)) | move(-90, -12, 14) {_R5}] | mat("MP_White")
srec_ends = ([cyl(4, 2, segs=16, axis=y) | move(116, -9.8, -15 - 25 * i) {_R5} for i in range(3)] + [box(22, 1.4, 4) | move(-118, -9.8, -15 - 25 * i) {_R5} for i in range(3)]) | mat("MP_Track")
srec_buttons = [box(3, 7, 22) | bevel(all, 1.2, segs=1) | move(150.5, 0, 60 - 30 * i) {_R5} for i in range(2)] | mat("MP_Alu")
srec_stand = ([box(90, 12, 120) | bevel(all, 3, segs=1) | rot(20, 0, 0) | move(-580, -124, 68), cyl(8, 110, segs=20, axis=x) | move(-580, -148, 120)] + [scz(-580 + (i % 2 * 2 - 1) * 106, -180 + (i // 2 * 2 - 1) * 62, 13, 4) for i in range(4)]) | mat("MP_SpaceGrey")

cal_frame = framey(352, 242, 3, 4) | move(-560, 359, 195) | mat("MP_Alu")
cal_days = [box(20, 1, 3) | move(-672 + 56 * i, 355, 283) for i in range(5)] | mat("MP_White")
cal_dates = [box(7, 1, 7) | move(-688 + 56 * (i % 5), 353.8, 271 - 56 * (i // 5)) for i in range(15)] | mat("MP_White")
cal_bolts = ([scz(-560 + (i % 2 * 2 - 1) * 92, 390 + (i // 2 * 2 - 1) * 62, 13, 5) for i in range(4)] + [cyl(7, 78, segs=6, axis=x) | move(-560, 395, 48)]) | mat("MP_SpaceGrey")

att_rims = [discringz(14, 3, 3) | move(410 + 75 * (i % 5), 210 + 60 * (i // 5), 25) for i in range(20)] | mat("MP_SpaceGrey")
att_names = [box(30, 5, 1) | align_z0(23.6) | move(410 + 75 * (i % 5), 233 + 60 * (i // 5), 0) for i in range(20)] | mat("MP_Track")
att_screws = [scz(560 + (i % 2 * 2 - 1) * 180, 300 + (i // 2 * 2 - 1) * 110, 23, 4) for i in range(4)] | mat("MP_SpaceGrey")
att_feet = [cyl(13, 6, segs=20) | align_z0(-2) | move(560 + (i % 2 * 2 - 1) * 160, 300 + (i // 2 * 2 - 1) * 90, 0) for i in range(4)] | mat("MP_Ink")
''' + ''.join(f'''asg_{k}__holes = [cyl(3.2, 0.6, segs=14) | align_z0({3 * k + 2.8}) | move(-66, -60 + 60 * i, 0) {_A5(k)} for i in range(3)] + [box(0.8, 190, 0.4) | align_z0({3 * k + 2.8}) | move(-56, 0, 0) {_A5(k)}] | mat("MP_Track")
asg_{k}__title = [box(64, 9, 0.6) | align_z0({3 * k + 2.8}) | move(-18, 82, 0) {_A5(k)}, box(26, 16, 0.6) | align_z0({3 * k + 2.8}) | move(52, 82, 0) {_A5(k)}] | mat("MP_Ink")
''' for k in range(3)) + f'''asg_clip = [box(38, 12, 14) | bevel(all, 3, segs=2) | move(8, 100, 7) {_A5(1)}, cyl(2, 34, segs=12, axis=x) | move(8, 112, 12) {_A5(1)}] | mat("MP_SpaceGrey")
asg_pen = [cyl(4, 130, segs=6, axis=y) | rot(0, 0, 24) | move(802, -230, 4)] | mat("MP_SpaceGrey")
asg_pen_ends = [cyl(4.2, 14, segs=18, axis=y) | rot(0, 0, 24) | move(772.8, -164.4, 4.2)] | mat("MP_Alu")

rpt_frame = framey(276, 356, 2.4, 3) | move(0, -72.4, 170) | mat("MP_Alu")
rpt_rows = [box(236, 1, 24) | move(0, -74.2, 320 - 50 * i) for i in range(5)] | mat("MP_Track")
rpt_seal_ring = discring(34, 3, 3) | move(90, -74.6, 50) | mat("MP_Alu")
rpt_sign = [box(100, 1, 2) | move(-50, -74.4, 40), box(60, 1, 4) | move(-70, -74.4, 60)] | mat("MP_Track")
rpt_vents = [box(1.6, 12, 4) | move((i % 2 * 2 - 1) * 150, -60, 60 + 10 * (i // 2)) for i in range(20)] | mat("MP_Ink")

pho_frame = framey(138, 288, 2, 3) | move(0, -6, 0) {_F5} | mat("MP_Alu")
pho_buttons = [box(3, 6, 36) | bevel(all, 1.2, segs=1) | move(75.5, 0, 50) {_F5}, box(3, 6, 22) | bevel(all, 1.2, segs=1) | move(-75.5, 0, 76) {_F5}, box(3, 6, 22) | bevel(all, 1.2, segs=1) | move(-75.5, 0, 46) {_F5}] | mat("MP_Alu")
pho_camera = [cyl(3, 1.4, segs=18, axis=y) | move(0, -8.8, 134) {_F5}] | mat("MP_Track")
pho_dock = ([cyl(7, 146, segs=20, axis=x) | move(0, 428, 20)] + [scz((i % 2 * 2 - 1) * 86, 420 + (i // 2 * 2 - 1) * 60, 11, 4) for i in range(4)]) | mat("MP_SpaceGrey")
pho_gland = discringz(12, 6, 4) | move(0, 550, 1.5) | mat("MP_Alu")
pho_cable = tube([(0, 494, 8), (0, 508, 8), (0, 544, 5), (0, 550, -8)], r=4) | mat("MP_Ink")
pho_note__ink = [cyl(8, 1, segs=20, axis=y) | move(-44, -12, 90) {_F5}, box(66, 1, 6) | move(6, -12, 97) {_F5}, box(50, 1, 4) | move(-2, -12, 85) {_F5}] | mat("MP_White")
''')


def build(name):
    old, new, swaps, extra = ITEMS[name]
    src = (DIR / f'P04C02_{name}_{old}.sculta').read_text(encoding='utf-8')
    for a, b in swaps:
        assert src.count(a) == 1, (name, a, src.count(a))
        src = src.replace(a, b)
    out = DIR / f'P04C02_{name}_{new}'
    out.with_suffix('.sculta').write_text(src + LIB + extra, encoding='utf-8')
    return name, new, subprocess.Popen([EXE, 'eval', '--scene', '--unit', 'mm', '--smooth', '32', '-o', str(out) + '.glb', str(out) + '.sculta'],
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')


if __name__ == '__main__':
    for name, new, p in [build(n) for n in (sys.argv[1:] or ITEMS)]:
        txt = p.communicate()[0]
        lines = txt.splitlines()
        bad = [l for l in lines if 'WT=' in l and 'WT=ok' not in l]
        print(name, new, 'exit', p.returncode, 'parts', sum('WT=' in l for l in lines), 'not watertight', len(bad))
        for l in bad[:4]:
            print('   ', l[:160])
        if p.returncode:
            print('\n'.join(lines[-12:])[:900])
