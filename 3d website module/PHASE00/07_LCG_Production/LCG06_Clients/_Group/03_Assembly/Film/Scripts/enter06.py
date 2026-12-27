"""LCG06, the way in (LCG06-ENTER): the desk router opens part by part, like the webcam of LCG08, and the camera goes through its inner shield onto the board of world06.py.
Called by world06.py, mode `enter`. e = seconds of the entrance, 0 to LONG. The router stands in the frame of the set, about 14 times enlarged,
so that its shield IS the shield of the set (w1_shield) and the last camera is the set's own camera at T = 3.4: no jump.
Parts: AST-009 internals_v002 (69 Sculta parts, real size); marks of the cover and the monitor from the desk master (read only)."""
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

LONG, FPS = 3.6, 15
SIZE = .07                                                            # set -> router
ASSET = Path(r"F:\mindpros\03_Asset_Library\06_Peripherals\_Proposed\AST-009_Router\04_Blender\AST-009_internals_v002.blend")
MASTER = Path(r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend")
FLY = Path(r"F:\mindpros\06_Master_Workstation\09_Renders\fly_to_section_v001\router\cams.json")          # the click on the desk; its picture 20 is our first
DESK = Matrix.Translation((-.7681, -.0417, .7501)) @ Matrix.Rotation(math.radians(18), 4, "Z")               # the router on the desk
LEAN = Matrix.Translation((0, -.0226, .005)) @ Matrix.Rotation(math.radians(-6), 4, "X")
PLATE_Y, PLATE_Z, HOLE = 8.2, 95, (0, -1880, 1250)                      # shield in the closed router, mm; its middle in the set
# how far each layer stands forward when open, mm. The rear housing and the stand stay on the desk. First match counts.
APART = (("shell_front", -400), ("mark", -400), ("led_front", -400), ("carrier_screws", -345), ("push_pin", -330), ("antenna_carrier", -272), ("antenna", -305), ("coax_sockets", -95), ("coax", -300),
         ("heatsink_spacers", -250), ("heatsink", -290), ("thermal_pad", -235), ("light_pipe", -235), ("shield_plate", -190), ("shield_ring", -190), ("radio_shield_lids", -125), ("soc_lid", -115), ("print_lid", -115),
         ("board_screws", -140), ("shell", 0))
BOARD = -95
AWAY = -215                                                           # from here on forward everything leaves the way of the camera
TONE = {"Shell": (.60, .61, .63), "Face": (.66, .67, .69), "Rubber": (.03, .03, .03), "Pcb": (.012, .04, .05), "Chip": (.045, .05, .058), "Substrate": (.02, .10, .08), "Solder": (.50, .51, .53), "Nickel": (.52, .53, .55),
        "Ceramic": (.36, .24, .14), "Gold": (.72, .47, .16), "Copper": (.68, .30, .13), "Plastic": (.05, .053, .06), "Ferrite": (.10, .10, .11), "Aluminium": (.40, .43, .47), "Pad": (.18, .32, .50), "Steel": (.48, .49, .52),
        "Cable": (.05, .05, .055), "Carrier": (.09, .10, .115), "Print": (.05, .06, .12), "Link": (.1, .8, .3), "Led": (.9, .95, 1), "Lightpipe": (.62, .74, .85), "Trace": (.05, .20, .21), "Silk": (.55, .58, .60)}


def build(w):
    """w: the module world06.py. Returns pose(e)."""
    K, X, mix, ss = w.K, w.X, w.mix, w.ss
    MM = X.MM
    real = lambda d: (d * .001)
    plate = Matrix.Translation((0, real(PLATE_Y - 190), real(PLATE_Z))) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(SIZE * .001 / MM, 4) @ Matrix.Translation(-Vector(HOLE) * MM)
    to_desk = DESK @ LEAN @ plate                                     # set -> desk
    to_set = to_desk.inverted()
    room = K.empty("room")
    room.matrix_world = to_set
    router = K.empty("router", room)
    router.matrix_local = DESK @ LEAN
    link = bpy.context.scene.collection.objects.link
    items = []

    def add(o, name, keep):
        o.parent, o.matrix_parent_inverse = router, Matrix()
        o.matrix_local = keep
        d = next((v for k, v in APART if k in name), BOARD)
        items.append((o, o.location.copy(), d))

    with bpy.data.libraries.load(str(ASSET)) as (a, b):
        b.objects = [n for n in a.objects if n.startswith("AST_009_") and n != "AST_009_Internals"]
    for o in b.objects:
        link(o)
        m = o.matrix_basis.copy()
        add(o, o.name.removeprefix("AST_009_"), m)
        k = (o.data.materials[0].name.split(".")[0].removeprefix("MP_RouterInt_")) if o.data.materials and o.data.materials[0] else "Chip"
        o.color = (*TONE.get(k, (.3, .3, .3)), 1)
    # the approved print of the cover
    with bpy.data.libraries.load(str(MASTER)) as (a, b):
        b.objects = [n for n in a.objects if n.startswith(("AST_009_router_mark", "AST_009_router_led", "AST_007_"))]
    got = [o for o in b.objects if o]
    for o in got:
        link(o)
    bpy.context.view_layer.update()
    place = {o: o.matrix_world.copy() for o in got}
    for o in got:
        if o.type not in ("MESH", "CURVE", "FONT") or "cable" in o.name:
            o.hide_render = True
            continue
        if o.name.startswith("AST_009"):
            add(o, "mark" if "mark" in o.name else "led_front", Matrix.Translation((0, -.0007, 0)) @ (DESK @ LEAN).inverted() @ place[o])          # just in front of the cover, or it flickers
            o.color = (.9, .95, 1, 1) if "led" in o.name else (.13, .14, .16, 1)
        else:
            o.parent, o.matrix_parent_inverse = room, Matrix()
            o.matrix_local = place[o]
            o.color = (.012, .014, .018, 1) if "creen" in o.name or "isplay" in o.name else (.10, .11, .13, 1)
    # the inner shield: the same part and tone as in the set
    for n in ("w1_shield", "w1_collar"):
        o = X.P(n, K.empty("shield_plate", router))
        e = o.parent
        e.matrix_local = Matrix.Translation((0, real(PLATE_Y), real(PLATE_Z))) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(SIZE * .001 / MM, 4) @ Matrix.Translation(-Vector((HOLE[0], HOLE[1], HOLE[2])) * MM)
        o.location = Vector((0, w.LAND[1] + 20, 1250)) * MM
        items.append((e, e.location.copy(), -190))
        c = o.data.materials[0]
        tone = w.TONE.get(c.name.split(".")[0])
        if tone is None:
            p = c.node_tree.nodes.get("Principled BSDF")
            tone = tuple(p.inputs["Base Color"].default_value)[:3] if p and not p.inputs["Base Color"].is_linked else (.42, .46, .52)
        o.color = (*(.75 * v for v in tone), 1)
    # desk and wall, quiet
    def slab(n, size, at, rgb):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name, o.parent = n, room
        o.scale, o.location, o.color = size, at, (*rgb, 1)
        return o
    slab("desk", (16, 1.0, .03), (-3, .03, .735), (.020, .021, .024))
    slab("wall", (16, .02, 6), (-3, .60, 1.2), (.006, .007, .009))
    first = slab("slat", (.022, .02, 6), (-9, .552, 1.2), (.022, .024, .028))
    for i in range(1, 330):
        o = first.copy()
        link(o)
        o.location.x = -9 + .034 * i

    # camera: keys in the router's own frame (mm: x right, -y front, z up, on the desk), first the click's picture 20, last the set's camera
    shot = json.loads(FLY.read_text())["cams"]["20"]
    M0 = Matrix(shot["matrix"])
    cam = K.S.camera
    w.set_camera(3.4)
    cam.data.clip_start, cam.data.clip_end = .08, 600                 # the desk is 14 times enlarged here
    bpy.context.view_layer.update()
    end = to_desk @ cam.matrix_basis
    q1, p1 = end.to_quaternion(), end.to_translation()
    f0, f1 = 2 * math.atan(18 / shot["lens"]), cam.data.angle
    at = lambda *v: DESK @ (Vector(v) * .001)
    keys = [(.95, at(170, -500, 185), at(6, -70, 104), 47), (1.75, at(560, -575, 275), at(5, -195, 112), 47), (2.35, at(520, -610, 262), at(5, -200, 116), 47),
            (2.83, at(215, -430, 170), at(0, -170, 122), 50), (3.12, at(48, -318, 134), at(0, -170, 122), 54)]
    look = lambda p, q: (q - p).to_track_quat("-Z", "Y")
    path = [(0, M0.to_translation(), M0.to_quaternion(), f0)] + [(t, p, look(p, q), math.radians(a)) for t, p, q, a in keys] + [(LONG, p1, q1, f1)]
    for i in range(1, len(path)):                                      # the short way round
        if path[i][2].dot(path[i - 1][2]) < 0:
            path[i] = (path[i][0], path[i][1], -path[i][2], path[i][3])
    track = K.track([(t, *p, *q, a) for t, p, q, a in path])

    def pose(e):
        for o, home, d in items:
            late = .75 * (1 - min(1, -d / 400))                        # the front leaves first, so the gaps only grow
            s = ss(.55 + late, 1.35 + late, e)
            far = d * s + (-330 * ss(2.15, 3.05, e) if d < AWAY else 0)
            o.location = home + Vector((0, far * .001, 0))
        v = track(e)
        c = to_set @ (Matrix.Translation(v[0:3]) @ (lambda q: q.normalized())(__import__("mathutils").Quaternion(v[3:7])).to_matrix().to_4x4())
        cam.location, cam.rotation_euler = c.to_translation(), c.to_quaternion().to_euler()
        cam.data.sensor_width, cam.data.angle = 36, v[7]
        cam.data.shift_x, cam.data.shift_y = 0, shot["shift"][1] * (1 - ss(0, .9, e))
        return cam
    return pose
