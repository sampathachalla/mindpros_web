"""AST-008 webcam after 06_webcam.webp: layered lens with coloured coating, calmer lens ring, satin metal body that reads against the wall.

LGT_Webcam_Side and LGT_Webcam_Top light the webcam only. Shapes of the body, neck and clip, names and anchors stay.

blender -b <v045.blend> --factory-startup --python-exit-code 3 -P phase00_webcam_look.py -- --out <v046.blend>
An existing --out file is never overwritten. Sizes in mm in the asset's own space (the lens looks to -y).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = (HERE / "phase00_items_detail.py").read_text(encoding="utf-8")
exec(compile(SRC[:SRC.index("# ================================================================== Codex Micro")], "items_detail_helpers", "exec"))   # shared helpers, reads --out

R = "AST_008_Webcam"
up = Vector((0, 0, 43.9))
SIDE, TOP = 4.0, 0.6                                       # watts, judged in the desk scene
mat("MP_Webcam_Body", (0.085, 0.087, 0.093), 0.34, metal=0.9, grain=0.12, scale=3000)
mat("MP_Webcam_Face", (0.0065, 0.0065, 0.0075), 0.20, spec=0.5)
mat("MP_Webcam_Clip", (0.022, 0.022, 0.0245), 0.42, spec=0.45, grain=0.12)
ringm = mat("MP_Webcam_Ring", (0.009, 0.009, 0.0105), 0.42, spec=0.22)
pill = mat("MP_Webcam_Sensor", (0.012, 0.012, 0.014), 0.30, spec=0.5)


def teeth(i, r, t):                                        # soft scallops, strongest in the middle of the ring
    k = max(0.0, 1 - ((r - 17.3) / 2.2) ** 2)
    return r, t + 0.55 * k * (0.5 + 0.5 * math.cos(TAU * i / 8))


prof = [(19.6, -46.6)] + [(19.4 - j * 0.5, -46.5 + j * 0.27) for j in range(9)] + [(15.0, -44.2)]
put(R, "AST_008_cam_ring_outer", moved(lathe(prof, 416, "Y", 35, teeth), up), ringm)
O["AST_008_cam_ring_inner"].data.materials[0] = O["AST_008_cam_barrel"].data.materials[0] = ringm
put(R, "AST_008_cam_mic", join(moved(plate(circ(0, 43.9 + 24.5, 0.55), [], 0.1, 0.02), (0, -46.68, 0), RX90),
                               moved(plate([(x, z + 43.9 - 25.0) for x, z in ring(7.5, 1.3, 1.3, 6)], [], 0.1, 0.02), (0, -46.66, 0), RX90)), pill)

# ---- lens: coloured coating with the edges of the inner elements, under a thin clear dome
coat = mat("MP_Webcam_Coating", (0.004, 0.004, 0.006), 0.24, spec=0.30)
nt = coat.node_tree
N, L = nt.nodes, nt.links
p = next(n for n in N if n.type == "BSDF_PRINCIPLED")


def ramp(sock, stops):
    cr = N.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    while len(e) > 1:
        e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1)
    for x, c in stops[1:]:
        e.new(x).color = (*c, 1)
    L.new(sock, cr.inputs[0])
    return cr.outputs[0]


def op(kind, a_, b_=0.0, c_=None):
    m = N.new("ShaderNodeMath")
    m.operation = kind
    for i, v in enumerate((a_, b_, c_)):
        if v is None:
            continue
        if isinstance(v, bpy.types.NodeSocket):
            L.new(v, m.inputs[i])
        else:
            m.inputs[i].default_value = v
    return m.outputs[0]


tc, sx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
L.new(tc.outputs["Generated"], sx.inputs[0])
x, z = sx.outputs["X"], sx.outputs["Z"]
dist = lambda cx, cz: op("SQRT", op("ADD", op("POWER", op("SUBTRACT", x, cx), 2.0), op("POWER", op("SUBTRACT", z, cz), 2.0)))
g = lambda v: (v, v, v)
outer = ramp(op("MULTIPLY", dist(.5, .5), 2.0), [(0, g(0)), (.40, g(.015)), (.58, g(.10)), (.80, g(.62)), (.92, g(1)), (.97, g(.35)), (1, g(.02))])
inner = ramp(op("MULTIPLY", dist(.545, .49), 2.0), [(0, g(.95)), (.035, g(.5)), (.06, g(.03)), (.13, g(.05)), (.19, g(.55)), (.215, g(.06)), (.30, g(.05)), (.36, g(.12)), (.385, g(.34)), (.405, g(.03)), (.50, g(0))])
turn = op("ADD", op("MULTIPLY", x, .80), op("MULTIPLY", op("SUBTRACT", 1.0, z), .20))          # violet upper left, teal lower right
hue = ramp(turn, [(.10, (.34, .17, .62)), (.36, (.10, .16, .55)), (.60, (.02, .18, .36)), (.88, (.01, .26, .25))])
side = ramp(turn, [(.05, g(1)), (.45, g(.55)), (.70, g(.35)), (.95, g(.75))])
amount = op("ADD", op("MULTIPLY", outer, side), inner)
mul = N.new("ShaderNodeMix")
mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
mul.inputs[0].default_value = 1
L.new(hue, mul.inputs[6])
L.new(amount, mul.inputs[7])
L.new(mul.outputs[2], p.inputs["Emission Color"])
p.inputs["Emission Strength"].default_value = 0.62
glass = mat("MP_Webcam_Front_Glass", (1, 1, 1), 0.1)      # fully clear: the soft reflection sits on the coating, which renders without sparkle
nt = glass.node_tree
nt.nodes.clear()
nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
dome = [(9.3 * math.sin(math.radians(t)), -42.6 - 3.6 * math.cos(math.radians(t))) for t in range(90, -1, -6)]
put(R, "AST_008_cam_coating", moved(lathe([(r * 0.985, -42.6 + (y + 42.6) * .35 + .6) for r, y in dome], 128), up), coat)
put(R, "AST_008_cam_lens_glass", moved(lathe(dome, 128), up), glass)
put(R, "AST_008_cam_aperture", moved(lathe([(0, -41.6), (2.6, -41.5), (3.4, -41.4)], 64), up), M["MP_Aperture_Black"])   # behind the coating

# ---- light for the webcam only
mw = O[R].matrix_world
C = mw @ (up * .001)
link = bpy.data.collections.new("LINK_Webcam_Only")
for o in O[R].children_recursive:
    if o.type == "MESH":
        link.objects.link(o)
home = next(o for o in O if o.type == "LIGHT" and o.name.startswith("LGT_")).users_collection
for name, off, sx_, sy_, w in (("LGT_Webcam_Side", (.30, .15, .10), .16, .50, SIDE), ("LGT_Webcam_Top", (.05, -.10, .45), .50, .14, TOP)):
    la = bpy.data.lights.new(name, "AREA")
    la.shape, la.size, la.size_y, la.energy, la.color = "RECTANGLE", sx_, sy_, w, (0.90, 0.94, 1.0)
    ob = O.new(name, la)
    for c in home:
        c.objects.link(ob)
    d = (mw.to_3x3().normalized() @ Vector(off))
    ob.matrix_world = Matrix.Translation(C + d) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    ob.visible_camera = False
    ob.light_linking.receiver_collection = link

bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("CAM saved", a.out)