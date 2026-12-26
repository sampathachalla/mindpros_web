"""Writes WC_v001.sculta (The World of Connectivity). Only the fourteen rings are generated; everything else is plain Sculta.
python make_WC.py            then: sculta eval --scene --unit mm --smooth 32 -o ../Exports/WC_v001.glb WC_v001.sculta"""
from pathlib import Path

HEAD = '''units("mm")
# LCG06 The World of Connectivity, set size. Each part stands on z = 0 (top of the board) around its own origin, front = -Y. LCG06.md section 9.

# ============ WC-01 inner shielding: a large plate with one round way through, seen from both sides
w1_shield = box(1700,1500,14) | bevel(vertical,20,segs=4) | cut(cyl(230,60,segs=160)) | cut([cyl(11,60,segs=28) | move(-780+60*(i%27),-690+60*(i//27),0) for i in range(162)]) | cut([cyl(11,60,segs=28) | move(-780+60*(i%27),390+60*(i//27),0) for i in range(162)]) | mat("STEEL")
w1_collar = pipe(252,232,34,segs=160) | bevel(all,3,segs=3) | cut([box(6,20,60) | move(252,0,0) | rot(0,0,10*i) for i in range(36)]) | mat("GOLD")

# ============ WC-02 capacitor towers of the landscape
w2_tower = cyl(46,190,segs=96) | bevel(all,5,segs=4) | cut(pipe(60,43.5,7,segs=96) | move(0,0,-68)) | cut(box(64,2.4,4) | move(0,0,95)) | cut(box(2.4,64,4) | move(0,0,95)) | move(0,0,109) | mat("ALU")
w2_tower_base = box(104,104,14) | bevel(vertical,14,segs=2) | bevel(all,1.6,segs=2) | move(0,0,7.4) | mat("BLACK")
w2_tower_feet = [box(12,30,4) | bevel(all,0.8) | move(-24+48*i,-56,2.2) for i in range(2)] | mat("GOLD")

# ============ WC-04 transmission assembly: fourteen rings that turn inside one another, and their cradle
RINGS
w4_cradle = box(560,150,190) | bevel(all,6,segs=3) | cut(cyl(354,260,axis=y,segs=200) | move(0,0,275)) | cut([box(6,200,40) | move(-250+20*i,0,-95) for i in range(26)]) | move(0,0,97) | mat("GRAPHITE")
w4_rail = pipe(354,347,118,segs=200) | rot(90,0,0) | cut(box(900,300,900) | move(0,0,246)) | move(0,0,372) | mat("GOLD")
w4_feet = [box(46,40,20) | bevel(all,2,segs=2) | move(-262+524*(i%2),-92+184*(i//2),10.4) for i in range(4)] | mat("DARK_STEEL")

# ============ WC-05 receiver of the fields (small), and of a client (blank pale panel)
w5_base = cyl(20,8,segs=48) | bevel(all,1.4,segs=2) | cut([box(3,8,20) | move(20,0,0) | rot(0,0,30*i) for i in range(12)]) | move(0,0,4.3) | mat("GRAPHITE")
w5_mast = cyl(3.2,40,segs=24) | add(cyl(6,5,segs=32) | move(0,0,-14)) | move(0,0,28) | mat("GOLD")
w5_dish = cone(4,19,9,segs=56) | cut(cone(2.4,17.4,9.4,segs=56) | move(0,0,1.5)) | add(cyl(1.1,13,segs=16) | move(0,0,6)) | rot(28,0,0) | move(0,-3,53) | mat("ALU")
w5_foot = box(74,44,16) | bevel(all,2.4,segs=3) | cut(cyl(10.6,30,segs=48)) | cut([box(3,6,20) | move(-30+7.5*i,-22,0) for i in range(9)]) | move(0,0,8.4) | mat("GRAPHITE")
w5_pins = [box(4,14,4) | bevel(all,0.7) | move(-30+7.5*(i%9),-27+54*(i//9),2.4) for i in range(18)] | mat("GOLD")
w5_sleeve = pipe(10.4,7.4,30,segs=48) | bevel(all,0.8,segs=2) | move(0,0,24) | mat("GOLD")
w5_post = cyl(6.6,400,segs=40) | move(0,0,-200) | mat("STEEL")
w5_neck = box(26,8,14) | bevel(all,1.6,segs=2) | add(cyl(7,16,segs=40) | move(0,0,-8)) | move(0,5,2) | mat("DARK_STEEL")
w5_frame = box(130,9,82) | bevel(all,3,segs=3) | cut(box(121,6,73) | bevel(vertical,1) | move(0,-3,0)) | move(0,0,48) | mat("DARK_STEEL")
w5_face = box(119.6,3,71.6) | bevel(all,0.9,segs=2) | move(0,-2.6,48) | mat("FROST")

# ============ WC-06 routing switch: housing, toothed rotor with one channel, contacts, sliding gate
_teeth = [box(7,6,12) | bevel(vertical,1) | move(75,0,0) | rot(0,0,9*i) for i in range(40)]
w6_house = box(196,196,20) | bevel(all,3,segs=3) | cut(cyl(82,20,segs=128) | move(0,0,5)) | cut([box(60,24,12) | move(92,0,8) | rot(0,0,90*i) for i in range(4)]) | move(0,0,10.4) | mat("GRAPHITE")
w6_rotor = cyl(73,14,segs=128) | bevel(all,1.6,segs=2) | cut(box(170,18,9) | move(0,0,5)) | cut([cyl(9,30,segs=40) | move(46*(1-2*(i%2)),40*(1-2*(i//2)),0) for i in range(4)]) | add(_teeth) | move(0,0,14.6) | mat("STEEL")
w6_track = [box(142,2.6,2.4) | move(0,-5.2+5.2*i,18.6) for i in range(3)] | mat("COPPER")
w6_hub = pipe(15,10,10,segs=64) | bevel(all,1,segs=2) | move(0,0,25) | cut(box(60,18,30) | move(0,0,20)) | mat("GOLD")
w6_contacts = [box(20,3,3) | bevel(all,0.6) | move(88,-6+6*(i%3),16) | rot(0,0,90*(i//3)) for i in range(12)] | mat("GOLD")
w6_post = [box(12,16,62) | bevel(all,1.4,segs=2) | cut(box(5,6,58) | move(-6,0,4)) | rot(0,0,180*i) | move(26-52*i,0,31.4) for i in range(2)] | mat("DARK_STEEL")
w6_gate = box(38,4,34) | bevel(all,0.8,segs=2) | cut([box(4,8,20) | move(-12+8*i,0,0) for i in range(4)]) | move(0,0,18) | mat("ALU")

# ============ WC-07 protected chamber, signal along X at z 74: floor, back wall, roof ribs, arches, end gates
w7_floor = box(640,250,14) | bevel(all,3,segs=3) | cut([box(600,4,6) | move(0,-90+20*i,7) for i in range(10)]) | move(0,0,7.4) | mat("GRAPHITE")
w7_back = box(640,14,168) | bevel(all,2.4,segs=2) | cut([cyl(6,40,axis=y,segs=28) | move(-280+20*(i%29),0,-50+20*(i//29)) for i in range(174)]) | move(0,118,98) | mat("STEEL")
w7_ends = [box(16,250,168) | bevel(all,2.4,segs=2) | cut(cyl(36,40,axis=x,segs=96) | move(0,0,-24)) | cut(box(5,118,120) | move(0,0,-24)) | move(-312+624*i,0,98) for i in range(2)] | mat("STEEL")
w7_ribs = [box(12,240,10) | bevel(all,1.6,segs=2) | move(-250+100*i,0,187) for i in range(6)] | mat("DARK_STEEL")
w7_leaf = cyl(34,3.6,axis=x,segs=96) | cut(box(20,80,80) | move(0,-40,0)) | cut([box(20,3,60) | move(0,8+8*i,0) for i in range(3)]) | mat("ALU")
w7_arch = pipe(62,50,16,segs=128) | bevel(all,1.6,segs=3) | cut([box(5,14,30) | move(62,0,0) | rot(0,0,15*i) for i in range(24)]) | rot(0,90,0) | mat("ALU")
w7_arch_inner = pipe(49.4,45.4,10,segs=128) | bevel(all,0.8,segs=2) | rot(0,90,0) | mat("GOLD")
w7_arch_foot = box(26,70,20) | bevel(all,2,segs=2) | cut(cyl(63,60,axis=x,segs=128) | move(0,0,58)) | move(0,0,24) | mat("DARK_STEEL")

# ============ WC-08 processing module that rises through its frame; connector blocks that slide out
w8_frame = box(168,168,12) | bevel(all,2.4,segs=3) | cut(box(134,134,40)) | cut([box(40,3,6) | move(84-3,0,6) | rot(0,0,90*i) for i in range(4)]) | move(0,0,6.4) | mat("GRAPHITE")
w8_body = box(128,128,60) | bevel(all,4,segs=3) | cut([box(140,4,5) | move(0,0,-18+12*i) for i in range(1)]) | cut([box(3,140,10) | move(-50+10*i,0,30) for i in range(11)]) | move(0,0,30) | mat("DARK_STEEL")
w8_core = box(56,56,6) | bevel(all,1.4,segs=2) | move(0,0,62) | mat("GOLD")
w8_plug = box(30,64,18) | bevel(all,1.8,segs=2) | cut([box(40,4,7) | move(4,-24+8*i,0) for i in range(7)]) | mat("BLACK")
w8_pins = [box(26,2.6,3) | bevel(all,0.5) | move(12,-24+8*i,0) for i in range(7)] | mat("GOLD")

# ============ WC-09 transmission core: stepped foot, finned column, two rings, crown
w9_foot = cyl(210,16,segs=160) | bevel(all,3,segs=3) | move(0,0,8.4) | add(cyl(150,18,segs=160) | bevel(all,3,segs=3) | move(0,0,25)) | cut([box(8,60,60) | move(0,196,10) | rot(0,0,10*i) for i in range(36)]) | mat("GRAPHITE")
w9_column = cyl(44,330,segs=96) | cut([pipe(60,38,9,segs=96) | move(0,0,-140+22*i) for i in range(13)]) | bevel(all,1.4,segs=2) | move(0,0,199) | mat("DARK_STEEL")
w9_fins = [box(56,5,250) | bevel(all,1.2) | move(74,0,170) | rot(0,0,45*i) for i in range(8)] | mat("COPPER")
w9_ring = pipe(142,124,18,segs=192) | bevel(all,2.4,segs=3) | cut([cyl(4.6,60,segs=28) | move(133,0,0) | rot(0,0,12*i) for i in range(30)]) | mat("ALU")
w9_ring_teeth = pipe(120,112,10,segs=192) | bevel(all,1,segs=2) | cut([box(16,4,30) | move(112,0,0) | rot(0,0,6*i) for i in range(60)]) | mat("GOLD")
w9_crown = cone(62,24,46,segs=96) | bevel(all,1.4,segs=2) | move(0,0,387) | add(cyl(9,60,segs=40) | move(0,0,430)) | mat("GOLD")

# ============ the plinth all four industry structures share
wp_plinth = box(560,300,26) | bevel(all,4,segs=3) | cut(box(500,240,8) | bevel(vertical,6,segs=2) | move(0,0,12)) | cut([box(5,12,40) | move(-260+20*i,-150,0) for i in range(27)]) | move(0,0,13.4) | mat("GRAPHITE")
wp_pins = [box(8,24,5) | bevel(all,1) | move(-260+20*(i%27),-160+320*(i//27),3) for i in range(54)] | mat("GOLD")

# ============ WC-10 Government: upright board with the institution in copper
w10_slab = box(400,14,330) | bevel(all,3,segs=3) | cut([cyl(5,40,axis=y,segs=32) | move(-184+368*(i%2),0,-149+298*(i//2)) for i in range(4)]) | move(0,0,187) | mat("BLACK")
w10_feet = [box(60,70,40) | bevel(all,3,segs=3) | cut(box(80,14.4,60) | move(0,0,8)) | move(-150+300*i,0,42) for i in range(2)] | mat("DARK_STEEL")
w10_roof = extrude2d([(-150,248),(150,248),(150,262),(0,326),(-150,262)],-3,3) | cut(extrude2d([(-104,266),(104,266),(0,309)],-9,9)) | rot(90,0,0) | move(0,-9,0) | mat("COPPER")
w10_beam = box(284,6,12) | move(0,-9,238) | mat("COPPER")
w10_columns = [box(20,6,118) | cut(box(3,20,104) | move(-4,-6,0)) | cut(box(3,20,104) | move(4,-6,0)) | add(box(30,6,7) | move(0,0,57)) | add(box(30,6,7) | move(0,0,-57)) | move(-120+48*i,-9,170) for i in range(6)] | mat("COPPER")
w10_steps = [box(292+26*i,6,10) | move(0,-9,102-13*i) for i in range(3)] | mat("COPPER")

# ============ WC-11 Healthcare: four shells around a cross
_shell = pipe(156,142,280,segs=192) | cut(box(400,400,400) | move(0,-200,0)) | cut(box(400,400,400) | move(-200,0,0)) | cut(box(2,400,400) | move(0,0,0)) | cut([cyl(7,400,axis=y,segs=28) | rot(0,0,-(18+18*(i%4))) | move(0,0,-96+48*(i//4)) for i in range(20)])
w11_shell = _shell | move(0,0,170) | mat("STEEL")
w11_shell_lip = pipe(161,140,10,segs=192) | cut(box(400,400,400) | move(0,-200,0)) | cut(box(400,400,400) | move(-200,0,0)) | move(0,0,315) | mat("GOLD")
w11_seat = cyl(166,18,segs=192) | bevel(all,2.4,segs=3) | cut(cyl(110,10,segs=128) | move(0,0,8)) | move(0,0,31) | mat("DARK_STEEL")
w11_cross = box(56,30,168) | add(box(168,30,56)) | bevel(all,3,segs=3) | move(0,0,172) | mat("FROST")
w11_cross_rim = box(68,20,180) | add(box(180,20,68)) | cut(box(57,60,169)) | cut(box(169,60,57)) | move(0,0,172) | mat("GOLD")
w11_stem = cyl(9,60,segs=48) | move(0,0,58) | mat("GOLD")

# ============ WC-12 Financial Services: relays, verification rings, graph columns
w12_relay = box(54,86,18) | bevel(all,2,segs=2) | add(box(10,20,34) | move(-17,18,22)) | add(box(10,20,34) | move(17,18,22)) | cut(cyl(3.2,80,axis=x,segs=28) | move(0,18,33)) | move(0,0,9.4) | mat("GRAPHITE")
w12_coil = cyl(12,24,segs=64) | cut([pipe(16,11,1.2,segs=64) | move(0,0,-9+3*i) for i in range(7)]) | move(0,-22,30) | mat("COPPER")
w12_arm = box(20,82,6) | bevel(all,1,segs=2) | add(cyl(5,23,axis=x,segs=40) | move(0,18,0)) | cut(cyl(3.3,60,axis=x,segs=28) | move(0,18,0)) | move(0,-18,0) | mat("STEEL")
w12_axle = cyl(3,48,axis=x,segs=28) | mat("GOLD")
w12_ring = pipe(26,17,10,segs=96) | bevel(all,1.2,segs=2) | cut([box(3,8,20) | move(26,0,0) | rot(0,0,30*i) for i in range(12)]) | rot(0,90,0) | mat("GOLD")
w12_tower = box(46,120,150) | bevel(all,3,segs=3) | cut([cyl(10,80,axis=x,segs=48) | move(0,-36+24*(i%4),40) for i in range(4)]) | cut([box(80,100,3) | move(0,0,-50+10*i) for i in range(6)]) | move(0,0,101) | mat("DARK_STEEL")
w12_bar = box(38,30,200) | bevel(all,1.6,segs=2) | cut([box(60,3,3) | move(0,-15,-90+12*i) for i in range(16)]) | move(0,0,-100) | mat("COPPER")

# ============ WC-13 Enterprise Technology: rack, blades that rise into it, bridges
w13_rack = [box(16,220,300) | bevel(all,2.4,segs=2) | cut(box(40,170,250)) | move(-214+428*i,0,176) for i in range(2)] | mat("DARK_STEEL")
w13_rails = [box(444,12,14) | bevel(all,1.6,segs=2) | cut([box(14,40,8) | move(-182+52*k,0,5) for k in range(8)]) | move(0,-96+192*i,34) for i in range(2)] | mat("STEEL")
w13_blade = box(40,176,250) | bevel(all,2.4,segs=3) | cut([box(26,8,5) | move(0,-88,-100+11*i) for i in range(12)]) | cut(box(24,8,60) | move(0,-88,76)) | move(0,0,125) | mat("GRAPHITE")
w13_blade_front = box(22,3,56) | bevel(all,0.8) | move(0,-86.4,201) | mat("BLACK")
w13_blade_pins = [box(3,3,14) | move(-12+6*(i%5),-60+24*(i//5),-6) for i in range(30)] | mat("GOLD")
w13_bridge = box(66,26,12) | bevel(all,2,segs=2) | cut([box(80,2.6,4) | move(0,-8+4*i,6) for i in range(5)]) | mat("COPPER")
'''

rings = []
for i in range(14):
    ri, ro = 72 + 20 * i, 86 + 20 * i
    n = 24 + 6 * i
    base = f"pipe({ro},{ri},16,segs={96 + 12 * (i // 2)}) | bevel(all,1.4,segs=2)"
    if i % 3 == 0:
        cut, m = f"cut([box(5,10,6) | move({ro},0,8) | rot(0,0,{360 / n:.4f}*i) for i in range({n})])", "ALU"
    elif i % 3 == 1:
        cut, m = f"cut([cyl(2.6,40,segs=20) | move({ro - 7},0,0) | rot(0,0,{360 / n:.4f}*i) for i in range({n})])", "GOLD"
    else:
        cut, m = f"cut(pipe({ro - 4.5},{ri + 4.5},4,segs={96 + 12 * (i // 2)}) | move(0,0,8)) | cut([box(3,30,30) | move({ro},0,14) | rot(0,0,30*i) for i in range(12)])", "STEEL"
    rings.append(f'w4_ring_{i + 1:02} = {base} | {cut} | rot(90,0,0) | mat("{m}")')
out = Path(__file__).with_name("WC_v001.sculta")
out.write_text(HEAD.replace("RINGS", "\n".join(rings)), "utf-8")
print(out, len(out.read_text("utf-8").splitlines()), "lines")
