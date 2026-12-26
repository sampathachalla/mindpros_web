"""LCG08 Optical Observatory: every station as a function. Uses the shared film kit of LCG03 (materials, light, camera), only read, never changed.
Lengths in mm, +Z up, front = -Y. Each station function returns a dict of the objects that move later."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
GROUP = HERE.parent
sys.path.insert(0, str(GROUP.parents[2] / "LCG03_Capabilities/_Group/03_Assembly/Film/Scripts"))
import kit as K                                                       # noqa: E402
from kit import MM, M, box_me, card, cyl_me, empty, glow, mat, obj, picture, sheet_me, show, tube, wire   # noqa: E402

K.ART = HERE / "Art"
GOLD_LIGHT, BLUE_LIGHT, AMBER, GREEN = (1, .62, .22), (.18, .48, 1), (1, .30, .03), (.12, 1, .42)
LIBR = {}


def load(*sets):
    """Brings the Sculta parts in as meshes, with the kit's materials. name -> mesh"""
    LIBR.clear()
    for s in sets:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(GROUP / f"Sculta/Exports/{s}.glb"))
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.type != "MESH":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), verts=bm.verts[:], edges=bm.edges[:])      # no sliver triangles on flat faces
            me = bpy.data.meshes.new(o.name.split(".")[0])
            bm.to_mesh(me)
            bm.free()
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(12))          # every flat face stays truly flat, round parts stay round
            me.materials.append(material(o.data.materials[0].name.split(".")[0]))
            t = bpy.data.objects.new("t", me)
            bpy.context.scene.collection.objects.link(t)
            t.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
            flat = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(t)
            LIBR[o.name.split(".")[0]] = flat
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    for host in {n.split("__")[0] for n in LIBR if "__" in n}:             # detail surfaces <part>__<detail> become part of <part>, base material first
        tmp = [bpy.data.objects.new("t", LIBR.pop(n) if "__" in n else LIBR[n]) for n in [host, *[n for n in LIBR if n.startswith(host + "__")]]]
        for o in tmp:
            bpy.context.scene.collection.objects.link(o)
        with bpy.context.temp_override(active_object=tmp[0], object=tmp[0], selected_objects=tmp, selected_editable_objects=tmp):
            bpy.ops.object.join()
        LIBR[host] = tmp[0].data
        bpy.data.objects.remove(tmp[0])
    for m in [m for m in bpy.data.materials if m.name.split(".")[0].isupper()]:
        bpy.data.materials.remove(m)


def material(n):
    if n == "LIGHT":
        return glow()
    if n == "AMBER":
        return mat("F_amber", (.9, .30, .02), .4, 0, .05, .08, emit=.25)
    return M(n.lower())


def P(name, parent=None, at=(0, 0, 0), turn=(0, 0, 0), m=None):
    """One more copy of a part. Copies share the mesh."""
    o = obj(name, LIBR[name], None, parent, at, turn)
    if m:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = m
    if LIBR[name].materials[0].name == "F_glow" and not m:
        o.color = (*BLUE_LIGHT, .5)
    return o


def decal(file):
    """Print with see-through parts."""
    name = "F_decal_" + file
    if name in K.MATS:
        return K.MATS[name]
    m = picture(file).copy()
    m.name = name
    N, L = m.node_tree.nodes, m.node_tree.links
    t = next(n for n in N if n.type == "TEX_IMAGE")
    L.new(t.outputs["Alpha"], N["Principled BSDF"].inputs["Alpha"])
    N["Principled BSDF"].inputs["Emission Strength"].default_value = .25
    L.new(t.outputs["Color"], N["Principled BSDF"].inputs["Emission Color"])
    K.MATS[name] = m
    return m


def coated(name, tint, film):
    """Lens glass with a thin coloured coating."""
    if name in K.MATS:
        return K.MATS[name]
    m = mat(name, tint, .015, 0, 0, 0, trans=1)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["IOR"].default_value = 1.6
    if "Thin Film Thickness" in b:
        b["Thin Film Thickness"].default_value, b["Thin Film IOR"].default_value = film, 1.9
    return m


def lathe(name, prof, m, parent=None, at=(0, 0, 0), turn=(0, 0, 0), seg=192, a0=0., a1=360., sharp=28):
    """Turns a profile [(radius, z)] about Z."""
    bm = bmesh.new()
    n = seg if a1 - a0 >= 360 else seg + 1
    rings = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / seg)
        rings.append([bm.verts.new((r * math.cos(a) * MM, r * math.sin(a) * MM, z * MM)) for r, z in prof])
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(len(prof) - 1):
            if prof[j][0] < 1e-6 and prof[j + 1][0] < 1e-6:
                continue
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    return obj(name, me, m, parent, at, turn)


def lens(name, r, front, back, edge, m, parent=None, at=(0, 0, 0), rim=None):
    """Glass element: front and back are the bulge of each side in mm (minus = hollow). Origin at the middle of the edge."""
    k = 28
    f = [(r * i / k, edge / 2 + front * (1 - (i / k) ** 2)) for i in range(k + 1)]
    b = [(r * i / k, -edge / 2 - back * (1 - (i / k) ** 2)) for i in range(k, -1, -1)]
    o = lathe(name, f + b, m, parent, at, seg=160, sharp=40)
    lathe(name + "_rim", [(r + .02, -edge / 2), (r + .02, edge / 2)], M("matte"), o, seg=160)
    return o


# ---------------------------------------------------------------- light
def calm_glass(*through):
    """Light panels are mirrored in the glass but not seen through it (bent images of them were bright specks). `through` stay visible."""
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT":
            o.visible_transmission = o in through


def feature(roots, rest=.2, lights=None):
    """Full light on the subject, `rest` of it on everything else: every light gets a weaker twin for the surroundings."""
    S = bpy.context.scene
    mine, others = bpy.data.collections.new("lit_subject"), bpy.data.collections.new("lit_rest")
    inside = {c for r in roots for c in (r, *r.children_recursive)}
    for o in S.objects:
        if o.type in ("MESH", "CURVE"):
            (mine if o in inside else others).objects.link(o)
    for l in lights or [o for o in S.objects if o.type == "LIGHT"]:
        w = l.copy()
        w.data = l.data.copy()
        w.data.energy *= rest
        S.collection.objects.link(w)
        l.light_linking.receiver_collection, w.light_linking.receiver_collection = mine, others


# ---------------------------------------------------------------- WEB-01: the webcam taken apart along its axis (real size)
def webcam(spread=1., at=(0, 0, 0), turn=(0, 0, 0)):
    """spread 0 = closed, 1 = apart."""
    a = empty("webcam_axis", at=at, turn=turn)
    z = lambda closed, apart: closed + (apart - closed) * spread
    D = {"axis": a, "slide": {"lens_1": (18.6, 51), "lens_2": (12.4, 29.5), "lens_3": (5.6, 1), "lens_4": (-3, -23.4)}}          # places along the axis: closed, apart
    for n, c, o in (("w1_lip", 23.2, 104), ("w1_face", 21.6, 96), ("w1_step_ring", 18.8, 76), ("w1_front_ring", 18.4, 63), ("w1_spacer_a", 14.6, 40), ("w1_spacer_b", 9.8, 19), ("w1_stop", 7.6, 11), ("w1_retainer", 2.2, -8),
                    ("w1_carriage", -4, -24), ("w1_coil", -4, -24), ("w1_bushes", -4, -24), ("w1_rods", -7, -28), ("w1_magnets", -4, -24), ("w1_frame", -24, -46), ("w1_frame_screws", -24, -46), ("w1_board", -31, -64), ("w1_sensor_frame", -31, -64),
                    ("w1_sensor_pads", -31, -64), ("w1_board_parts", -31, -64), ("w1_shell", 5, -98)):
        D[n] = P(n, a, (0, 0, z(c, o)))
        D["slide"][n] = (c, o)
    lit = glow()
    e = obj("w1_light", cyl_me(.95, 1.2, lit, bev=.1), None, D["w1_face"], (-24.5, 0, -.3))
    e.color = (1, 1, 1, 1.2)
    blue, violet, clear = coated("F_coat_a", (.80, .86, 1), 330), coated("F_coat_b", (.93, .85, 1), 420), coated("F_coat_c", (.90, 1, .97), 260)
    D["lens_1"] = lens("lens_1", 9.3, 3.4, -.8, 1.8, blue, a, (0, 0, z(18.6, 51)))
    D["lens_2"] = lens("lens_2", 8.5, 1.0, 1.9, 1.5, violet, a, (0, 0, z(12.4, 29.5)))
    D["lens_3"] = lens("lens_3", 7.7, -1.0, 2.2, 2.6, clear, a, (0, 0, z(5.6, 1)))
    D["lens_4"] = lens("lens_4", 8.7, 1.5, -.9, 2.0, violet, a, (0, 0, z(-3, -23.4)))
    die = mat("F_die", (.05, .10, .16), .12, .7, 0, 0, coat=.8)
    b = die.node_tree.nodes["Principled BSDF"].inputs
    if "Thin Film Thickness" in b:
        b["Thin Film Thickness"].default_value, b["Thin Film IOR"].default_value = 520, 1.8
    obj("w1_die", box_me(13.2, 10.2, .3, die, 0), None, D["w1_board"], (0, 0, 1.35))
    return D


# ---------------------------------------------------------------- WEB-03: drawing desk
SHEET_X = -8                                                          # the sheet sits a little left, beside the stamp rail
FIELD = {"REQUIREMENTS": (57, 14.5), "DELIVERABLES": (57, -6.5), "OWNER": (52, -33)}          # places on the sheet, from art.py


def arm_pose(x, y, a=74., b=62.):
    """Angles (upper, fore) in degrees that bring the pen to (x, y) from the arm's base."""
    d = min(a + b - .01, math.hypot(x, y))
    q = math.acos((a * a + d * d - b * b) / (2 * a * d))
    u = math.atan2(y, x) + q
    ex, ey = a * math.cos(u), a * math.sin(u)
    return math.degrees(u), math.degrees(math.atan2(y - ey, x - ex) - u)


def desk(parent=None, stamped=("REQUIREMENTS", "DELIVERABLES"), stamp_at="OWNER", stamp_up=5., pen=(-40, -28), badge=True, light=False):
    e = empty("desk", parent)
    D = {"desk": e}
    for n in ("w3_desk", "w3_desk_edge", "w3_feet"):
        P(n, e)
    top = 10.0
    sheet = obj("blueprint", sheet_me(150, 105, picture("blueprint", rough=.62)), None, e, (SHEET_X, -2, top + .12))
    obj("blueprint_edge", box_me(150, 105, .1, M("paper"), 0), None, e, (SHEET_X, -2, top))
    for x, y in ((-76, 48), (58, 48), (-76, -52), (58, -52)):
        c = P("w3_clip", e, (x, y + (4 if y > 0 else -1.5), top + .2), (0, 0, 0 if y > 0 else 180))
        P("w3_screw", c, (0, 2, 2.5))
    for s in stamped:
        x, y = FIELD[s]
        obj("stamp_" + s, sheet_me(21, 8.75, decal("stamp")), None, e, (x + SHEET_X - 7, y - 2.4, top + .2), (0, 0, 7))
    if light:
        return D
    # arm: base at the back left corner of the desk
    bx, by = -86 + 14, 78
    b = P("w3_arm_base", e, (bx, by, top - 10))
    lift = empty("arm_lift", b, (0, 0, 21))
    u, f = arm_pose(pen[0] + SHEET_X - bx, pen[1] - 2 - by)
    up = P("w3_arm_upper", lift, (0, 0, 0), (0, 0, u))
    P("w3_arm_pin", lift, (0, 0, -1.2))
    fore = P("w3_arm_fore", up, (74, 0, 4.6), (0, 0, f))
    P("w3_arm_pin", up, (74, 0, 3.4))
    P("w3_pen", fore, (62, 0, top + .3 - (top - 10 + 21 + 4.6)))
    D.update(arm=up, fore=fore)
    tube("arm_cable", [(0, 0, 4), (18, 5, 8), (45, -4, 9), (68, 3, 9), (76, 0, 12)], .8, M("cable"), up)
    # stamp: two rods in front of the field column, carriage above the field
    fx, fy = FIELD[stamp_at]
    y0 = fy - 2
    rx, fx = 79.6, fx + SHEET_X
    for y in (50, -52):
        P("w3_stamp_post", e, (rx, y, top), (0, 0, 90))
    for k in (-3.6, 3.6):
        obj("stamp_rod", cyl_me(1.95, 114, M("steel"), z0=-57, axis="y"), None, e, (rx + k, -1, top + 27.1))
    c = P("w3_stamp_carriage", e, (rx, y0, top + 27.1), (0, 0, 90))
    arm = obj("stamp_arm", box_me(rx - fx + 3, 9, 5, M("graphite"), .8, z0=6.6, at=(-(rx - fx) / 2, 0)), None, e, (rx, y0, top + 27.1))
    P("w3_stamp_arm", arm)
    P("w3_sleeve_ring", obj("stamp_sleeve", cyl_me(6.4, 9, M("alu"), 72, .7), None, e, (fx, y0, top + 31.6)), (0, 0, 4.7))
    s = empty("stamp", e, (fx, y0, top + .2 + stamp_up))
    for n in ("w3_stamp_plunger", "w3_stamp_head", "w3_stamp_pad"):
        P(n, s)
    D.update(carriage=c, stamp=s)
    if badge:
        D["badge"] = blank_badge(e, (50, 75, 0), (0, 0, -14))
    return D


def blank_badge(parent, at, turn=(0, 0, 0)):
    b = empty("badge", parent, at, turn)
    for n in ("w3_badge_card", "w3_badge_frame", "w3_badge_clip", "w3_badge_stand"):
        P(n, b)
    return b


# ---------------------------------------------------------------- WEB-04: archive
def archive(parent=None, at=(0, 0, 0), lit=(), turned=0.):
    e = empty("archive", parent, at)
    P("w4_base", e)
    r = empty("archive_turn", e, turn=(0, 0, turned))
    for n in ("w4_teeth", "w4_turntable"):
        P(n, r)
    P("w4_hub", e)
    P("w4_hub_cap", e)
    folders = []
    for i in range(30):                                               # tab places repeat every 3 slots: a turn by 36 degrees gives the same picture
        f = P("w4_folder", r, turn=(0, 0, 12 * i))
        P("w4_papers", f)
        f.material_slots[0].link = "OBJECT"
        f.material_slots[0].material = mat("F8_folder", (.012, .05, .16), .42, 0, .05, .08)
        g = P("w4_tab", f, (30 + 10 * (i % 3), 0, 44), m=glow() if i in lit else None)
        if i in lit:
            g.color = (*GOLD_LIGHT, .9)
        folders.append(f)
    P("w4_reader", e, (0, -92, 0))
    P("w4_reader_lip", e, (0, -92, 0))
    a = empty("scan", e, turn=(0, 0, -62))
    P("w4_scan_arch", a, (43, 0, 0))
    show(P("w4_scan_light", a, (38, 0, 0)), 1.1, BLUE_LIGHT)
    pl = P("w4_plate", e, (0, -113, 28.1))
    obj("plate_print", sheet_me(19.4, 19.4, picture("plate")), None, pl, (0, -3, 1.5))
    return {"root": e, "turn": r, "folders": folders, "plate": pl}


# ---------------------------------------------------------------- WEB-05: the four values
def base5(parent, at, turn=(0, 0, 0)):
    e = empty("module", parent, at, turn)
    P("w5_base", e)
    P("w5_base_screws", e)
    return e


def clarity(parent=None, at=(0, 0, 0), aligned=1.):
    e = base5(parent, at)
    P("w5a_frame", e)
    P("w5a_pins", e)
    out = (1 - aligned)
    for i, (f, dx, dy) in enumerate((("sheet_a", -7, 3), ("sheet_b", 6, 5), ("sheet_c", 3, -8))):
        z = 7.8 + 1.5 * i + 5 * out
        c = P("w5a_carrier", e, (dx * out, dy * out, z), (0, 0, (4, -6, 5)[i] * out))
        obj(f, sheet_me(33.6, 33.6, decal(f)), None, c, (0, 0, .1))
    obj("back_light", box_me(32.4, 32.4, .8, mat("F_lightbox", (.10, .22, .38), .5, emit=.35), .2), None, e, (0, 0, 4.7))
    for s in (-1, 1):
        P("w5a_post", e, (s * 22.2, 17 + 0, 5))
    lathe("clarity_glass", [(0, 1.8), (12, 1.5), (21.6, .5), (21.6, -.5), (12, -1.5), (0, -1.8)], M("glass"), e, (0, 0, 40), seg=128)
    P("w5a_ring", e, (0, 0, 40))
    return {"root": e}


def respect(parent=None, at=(0, 0, 0), hour=4., tab=12.):
    e = base5(parent, at)
    P("w5b_panel", e)
    D = {"root": e}
    for i in (0, 1):
        d = empty("dial", e, (-10.6 + 21.2 * i, 10.6, 25))
        P("w5b_dial", d)
        P("w5b_ticks", d)
        P("w5b_bezel", d, (0, -.6, 0))
        D[f"hour_{i}"] = P("w5b_hour", d, turn=(0, hour * 30, 0))
        D[f"minute_{i}"] = P("w5b_minute", d)
    P("w5b_rail", e)
    for k, x in enumerate((-12, 0, 12)):
        P("w5b_slot", e, (x, 0, 0))
        K.text(("2:00", "3:00", "4:00")[k], 2.5, M("ink"), e, (x, -13.15, 17.2), (90, 0, 0))
    P("w5b_block", e, (0, 0, 0))
    P("w5b_block", e, (-12, 0, 0))
    D["tab"] = P("w5b_tab", e, (tab, -3.7, 0), m=M("paper"))
    for s in (-1, 1):
        obj("flap", box_me(4.7, .16, .32, M("gold"), 0), None, D["tab"], (s * 2, -9.68, 13.1), (0, s * 32, 0))
    lamp = obj("lock_light", box_me(5, .8, 1.1, glow(), .2), None, e, (0, 11.2, 35.4))
    show(lamp, .6, GREEN if tab == 12 else AMBER)
    return D


def growth(parent=None, at=(0, 0, 0), level=2.):
    e = base5(parent, at)
    P("w5c_masts", e)
    P("w5c_head", e)
    w = P("w5c_wheel", e, (0, 6.4, 78))
    z = [12, 31, 50]
    for i, h in enumerate(z):
        P("w5c_level", e, (0, 3, h))
    p = P("w5c_platform", e, (0, -14.6, z[0] + 1 + 19 * level))
    for s in (-1, 1):
        obj("lift_cable", cyl_me(.35, 78 - (z[0] + 19 * level) - 2, M("steel"), 12, 0), None, e, (s * 15, -6.6, z[0] + 19 * level + 4))
    # level 1 a book, level 2 the certificate, level 3 the larger drawing
    for s in (-1, 1):
        obj("book", box_me(8.6, 11, 1.3, M("paper"), .35), None, e, (s * 4.4, 2, 14.2), (0, s * -9, 0))
        obj("cover", box_me(9.2, 11.8, .5, M("blue"), .2), None, e, (s * 4.7, 2, 13.7), (0, s * -9, 0))
    c = P("w5c_cert", e, (0, 4, 37.2), (-12, 0, 0))
    obj("cert_paper", box_me(10.6, .3, 7.6, M("paper"), 0, z0=-3.8), None, c, (0, -.25, 0))
    obj("cert_seal", cyl_me(1.3, .4, M("gold"), 32, .1, axis="y"), None, c, (2.8, -.7, -1.8))
    obj("drawing", sheet_me(22, 15.4, picture("blueprint")), None, e, (0, 5, 59.4), (72, 0, 0))
    return {"root": e, "platform": p, "wheel": w}


def accountability(parent=None, at=(0, 0, 0), marker=16., flag=1.):
    e = base5(parent, at)
    P("w5d_track", e)
    m = P("w5d_marker", e, (marker, -4, 7.2))
    P("w5d_gate", e, (16.5, -4, 4.8))
    P("w5d_flag_pole", e, (2, 5, 5))
    P("w5d_flag", e, (2, 5, 9 + 9 * flag))
    P("w5d_lever_box", e, (-13, 11, 5))
    P("w5d_lever", e, (-13, 11, 9), (0, 24, 0))
    r = P("w5d_report", e, (13, 11, 8.2), (18, 0, 0))
    for k in range(4):
        obj("report_line", box_me(8 - 1.6 * (k % 2), .7, .12, M("ink_dark"), 0), None, r, (-.6, 5 - 2.6 * k, .4))
    return {"root": e, "marker": m}


# ---------------------------------------------------------------- WEB-06: the five cartridges
def base6(parent, at):
    e = empty("cartridge", parent, at)
    P("w6_shell", e)
    P("w6_contacts", e)
    return e


def phone(parent, at, turn=(0, 0, 0), k=1.):
    p = P("w6_phone", parent, at, turn)
    P("w6_phone_keys", p)
    s = obj("screen", sheet_me(18, 39.6, picture("screen", 1.0)), None, p, (0, -.78, 0), (90, 0, 0))
    s.color = (1, 1, 1, k)
    return p


def software(parent=None, at=(0, 0, 0)):
    e = base6(parent, at)
    P("w6a_stand", e)
    phone(e, (0, 4, 29), (0, 0, 0))
    P("w6a_feed", e, (-15.5, 3, 0))
    code = [P("w6a_code", e, (-15.5, -9 + 4 * i, 17), m=None) for i in range(7)]
    for i, c in enumerate(code):
        for j in range(4):
            obj("code_line", box_me((3.6, 2.4, 4.4, 3)[(i + j) % 4], .15, .55, M("ink"), 0), None, c, (-.5, -.56, 3.6 - 1.9 * j))
    b = empty("probe", e)
    P("w6a_tip", b, (4, -.95, 14.4))
    obj("probe_link", box_me(12.4, 2.4, 2.4, M("alu"), .4), None, b, (9.8, -5.6, 13.2))
    obj("probe_drop", box_me(3, 3, 13, M("alu"), .5), None, b, (15.5, -5.6, 5))
    show(obj("test_light", cyl_me(1.5, 1, glow(), 32, .2), None, e, (15.5, -16, 5)), .7, GREEN)
    return {"root": e, "probe": b}


def cloud(parent=None, at=(0, 0, 0), spin=0.):
    e = base6(parent, at)
    P("w6b_cabinet", e)
    for r in range(5):
        u = P("w6b_unit", e, (0, 4.5, 12.4 + 7.2 * r))
        for i in range(4):
            P("w6b_drive", u, (-9.6 + 6.4 * i, -10.6, 0))
            show(P("w6b_led", u, (-9.6 + 6.4 * i + 1.7, -13.2, 1.3)), 1.4, BLUE_LIGHT)
    for s in (-1, 1):
        f = P("w6b_fan_frame", e, (s * 7, -7.4, 52.6))
        P("w6b_fan", f, turn=(0, spin, 0))
        P("w6b_fibre", e, (s * 5, -15, 9.2))
        tube("fibre", [(s * 5, -23, 9.2), (s * 6, -27, 7.4), (s * 11, -26, 6)], .55, M("cable_blue"), e)
    return {"root": e}


def data(parent=None, at=(0, 0, 0)):
    e = base6(parent, at)
    for i in range(3):
        P("w6c_disc", e, (-9, 12, 8.6 + 7.4 * i))
        if i:
            show(P("w6c_disc_light", e, (-9, 12, 8.6 + 7.4 * i - 3.7)), 1., BLUE_LIGHT)
    P("w6c_core", e, (9.5, 13, 9.6))
    P("w6c_glass_frame", e, (0, -10, 19.4))
    obj("data_glass", box_me(31, .8, 24, M("glass"), 0, z0=-12), None, e, (0, -10, 19.4))
    import random
    R = random.Random(8)
    f = lambda x: 4 + 10 * (x / 28) + 5.5 * (x / 28) ** 2
    dot = cyl_me(.42, .3, glow(), 16, 0, axis="y")
    for i in range(34):
        x = R.uniform(1, 21)
        show(obj("point", dot, None, e, (-14 + x, -10.6, 8.6 + f(x) + R.gauss(0, 1.8))), .9, BLUE_LIGHT)
    c = wire("forecast", [(-14 + x * .5, -10.75, 8.6 + f(x * .5)) for x in range(57)], .32, glow(), e)
    show(c, 1.3, GOLD_LIGHT)
    for k in range(5):
        tube("channel", [(-3, 8 + 2 * k, 11 + k), (0, 9 + 1.6 * k, 12 + .5 * k), (3.5, 10 + 1.3 * k, 11.5)], .5, M("glass"), e)
    return {"root": e, "curve": c}


def delivery(parent=None, at=(0, 0, 0)):
    e = base6(parent, at)
    b = P("w6d_board", e, (0, 6, 25), (-14, 0, 0))
    for i, t in enumerate(("PLANNED", "ACTIVE", "DONE")):
        K.text(t, 2.0, M("ink"), b, (-11.6 + 11.6 * i, -1.62, 17.6), (90, 0, 0))
    for c, r, m in ((0, 0, None), (1, 0, None), (1, 1, M("blue")), (2, 0, M("blue")), (2, 1, M("blue")), (2, 2, M("gold"))):
        P("w6d_block", b, (-11.6 + 11.6 * c, -2.0, 11.6 - 7 * r), m=m)
    P("w6d_gear", e, (12, -13, 14))
    obj("gear_axle", cyl_me(1.3, 12, M("steel"), 32, .2, axis="y"), None, e, (12, -13, 14)).location.y -= .006
    obj("gear_post", box_me(5, 4, 11, M("dark_steel"), .6), None, e, (12, -8.5, 4.5))
    return {"root": e, "board": b}


def security(parent=None, at=(0, 0, 0), closed=1., cards=(-9., 8.)):
    """End state: door shut, bolts in, the second card refused."""
    e = base6(parent, at)
    v = P("w6e_body", e, (0, 12, 25.1))
    P("w6e_seat", v, (0, -8.4, 0))
    h = empty("hinge", v, (-13, -7, 0), (0, 0, -100 * (1 - closed)))
    d = P("w6e_door", h, (13, 0, 0))
    P("w6e_wheel", d, (0, -3.6, 0))
    for i in range(6):
        a = 60 * i + 30
        r = 12.2 if closed == 1 else 8.6
        P("w6e_bolt", d, (r * math.sin(math.radians(a)), -3.4, r * math.cos(math.radians(a))), (0, a, 0))
    P("w6e_rail", e, (0, -13, 6))
    for i, x in enumerate(cards):
        c = P("w6e_card", e, (x, -13, 10.6), m=None if i else M("blue"))
        obj("card_mark", cyl_me(1.1, .3, M("gold"), 32, .05, axis="y"), None, c, (-2.8, -.35, .6))
        for j in range(2):
            obj("card_line", box_me(4, .15, .5, M("ink_dark"), 0), None, c, (1.6, -.45, .6 - 1.5 * j))
    P("w6e_reader", e, (14, -13, 11.5))
    show(obj("refuse", box_me(5.4, .6, 1.3, glow(), .2), None, e, (14, -16.1, 15)), .8, AMBER)
    show(obj("refuse_strip", box_me(20, .6, .9, glow(), .2), None, e, (0, 3.8, 43)), .7, AMBER)
    return {"root": e, "hinge": h}


# ---------------------------------------------------------------- WEB-07 and the room
def feeder(parent=None, at=(0, 0, 0), turn=(0, 0, 0)):
    e = empty("feeder", parent, at, turn)
    for n in ("w7_body", "w7_tray", "w7_rails", "w7_rollers", "w7_roller_ends"):
        P(n, e)
    show(P("w7_lamp", e), .8, GOLD_LIGHT)
    return e


def room(r=430):
    """Ribbed barrel wall behind, stepped floor rings, copper paths."""
    prof = []
    for i in range(34):
        z = i * 11
        prof += [(r, z), (r, z + 7), (r - 6, z + 8), (r - 6, z + 10)]
    lathe("wall", prof, M("shell"), a0=5, a1=175, seg=256)
    lathe("floor", [(0, 0), (150, 0), (150, -1), (152, -1), (152, 0), (300, 0), (300, -1), (303, -1), (303, 0), (r - 24, 0), (r - 24, 4), (r - 6, 4), (r - 6, 9), (r + 4, 9)], FLOOR(), seg=256)
    lathe("floor_ring", [(r - 40, .1), (r - 40, 3), (r - 30, 3), (r - 30, .1)], M("dark_steel"), seg=256)
    for i, (z, w) in enumerate(((120, 16), (240, 22))):
        lathe(f"wall_ring_{i}", [(r - 7, z), (r - w, z), (r - w, z + 9), (r - 7, z + 9)], M(("copper", "dark_steel")[i]), a0=5, a1=175, seg=256)


def path(name, pts, k=.7):
    for dy in (-2.4, 0, 2.4):
        wire(name, [(x, y + dy, .5) for x, y in pts], .55, M("copper"))
    show(wire(name + "_pulse", [(x, y, .9) for x, y in pts], .5, glow()), k, GOLD_LIGHT)


def FLOOR():
    """Darker and calmer than the kit's floor: the room must stay nearly black."""
    return mat("F8_floor", (.0035, .0045, .007), .34, 0, .03, .01)


VALUES = (clarity, respect, growth, accountability)
AREAS = (software, cloud, data, delivery, security)


def observatory():
    """Everything, as seen from O-CAM-00."""
    room()
    archive(at=(0, 30, 0), lit=(3, 4, 11, 17, 22))
    d = desk(badge=False)
    d["desk"].location = Vector((-108, -176, 0)) * MM
    d["desk"].rotation_euler.z = math.radians(10)
    paths()
    stations()


def stations():
    """Everything around the archive and the desk: values, areas, feeder, badge."""
    left = empty("values", at=(-196, 20, 0), turn=(0, 0, 12))
    P("w5_plate", left)
    for i, f in enumerate(VALUES):
        f(left, (-78 + 52 * i, 0, 1.6))
    right = empty("areas", at=(200, 20, 0), turn=(0, 0, -12))
    P("w6_housing", right)
    for i, f in enumerate(AREAS):
        f(right, (-86 + 43 * i, 0, 1.6))
    feeder(at=(104, -168, 0), turn=(0, 0, -14))
    b = blank_badge(None, (168, -172, 0), (0, 0, -20))
    return {"values": left, "areas": right, "badge": b}


def paths():
    """Copper paths on the floor, from the archive to both sides and to the feeder."""
    path("path_left", [(-74, 30), (-100, 30), (-120, 10)])
    path("path_right", [(74, 30), (100, 30), (112, 10)])
    path("path_slot", [(40, -44), (40, -90), (84, -134)])
