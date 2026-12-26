"""Look test, version 2: look_test_v001 (look agreed by the owner on 2026-12-26) plus the six points that were left:
woven hoses, readable names on the card's fans, whole lettering on the card, memory light with depth, modelled slot clips, trim on the radiator fans.
Same use as v001. Only copies in memory change; nothing is saved to a Blender file.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look_test_v001 as B

calc, node = B.calc, B.node
FLAT = ("Print", "Label", "Gloss", "Silk", "Laser", "Ink", "Mark")   # ink and lettering, about 0.1 mm thick: rounding its edges breaks it up
finish_v1, finish_all_v1 = B.finish, B.finish_all


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs


def own(o):
    o.data = o.data.copy()
    return o.data


def finish(src, edge):
    return src.copy() if any(k in src.name for k in FLAT) else finish_v1(src, edge)


# ---- hoses ----
def weave(m, n=10, around=35.2):
    """Over-and-under braid: n flat threads each way, dark gaps, coolant light only deep in the gaps."""
    N, L = m.node_tree.nodes, m.node_tree.links
    uv, sep = node(N, "ShaderNodeUVMap", uv_map="hose"), node(N, "ShaderNodeSeparateXYZ")
    L.new(uv.outputs[0], sep.inputs[0])
    along = calc(N, L, "MULTIPLY", sep.outputs[0], n / around)
    a, b = (calc(N, L, "ADD", along, calc(N, L, "MULTIPLY", sep.outputs[1], s * n)) for s in (1, -1))

    def side(x, p):                                           # 0 in the middle of a thread, 1 at its edge
        return calc(N, L, "POWER", calc(N, L, "ABSOLUTE", calc(N, L, "SUBTRACT", calc(N, L, "MULTIPLY", calc(N, L, "FRACT", x), 2), 1)), p)

    def thread(x, y):
        fibre = calc(N, L, "MULTIPLY", calc(N, L, "SINE", calc(N, L, "MULTIPLY", x, 5 * 2 * math.pi)), .06)
        return calc(N, L, "ADD", calc(N, L, "MULTIPLY", calc(N, L, "SUBTRACT", 1, side(x, 3)), calc(N, L, "SUBTRACT", 1, calc(N, L, "MULTIPLY", side(y, 2), .55))), fibre, True)
    over = calc(N, L, "FLOORED_MODULO", calc(N, L, "ADD", calc(N, L, "FLOOR", a), calc(N, L, "FLOOR", b)), 2)
    h = calc(N, L, "ADD", calc(N, L, "MULTIPLY", thread(a, b), over), calc(N, L, "MULTIPLY", thread(b, a), calc(N, L, "SUBTRACT", 1, over)))
    i = bsdf(m)
    mix = node(N, "ShaderNodeMix", data_type="RGBA")
    c = [s for s in mix.inputs if s.type == "RGBA"]
    c[0].default_value, c[1].default_value = (.002, .003, .005, 1), (.026, .027, .031, 1)
    L.new(h, mix.inputs[0])
    L.new(next(s for s in mix.outputs if s.type == "RGBA"), i["Base Color"])
    i["Roughness"].default_value = .62
    bump = next(n for n in N if n.type == "BUMP")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1, .0006
    L.new(h, bump.inputs["Height"])
    old = next(x for x in N if x.type == "MATH" and x.operation == "ADD" and not x.inputs[0].is_linked and abs(x.inputs[0].default_value - .012) < 1e-4)
    to = [k.to_socket for k in old.outputs[0].links]
    gap = calc(N, L, "MULTIPLY", calc(N, L, "POWER", calc(N, L, "SUBTRACT", 1, h, True), 3), .30)
    for s in to:
        L.new(gap, s)


# ---- card lettering ----
def lettering(o):
    rotor = "rotor" in o.name
    slots = [k for k, s in enumerate(o.material_slots) if s.material and s.material.name.startswith("HG_Gloss")]
    if not slots:
        return
    if rotor:                                                 # the name on the fan centre: nearly twice as large, dark ink on the metal
        me = own(o)
        ids = {v for p in me.polygons if p.material_index in slots for v in p.vertices}
        for v in ids:
            co = me.vertices[v].co
            if math.hypot(co.x, co.y) < .012:
                co.x, co.y = co.x * 1.8, co.y * 1.8
    name = "MP_Look_Ink_Dark_Print" if rotor else "MP_Look_Ink_Light_Print"
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        i = bsdf(m)
        i["Base Color"].default_value = (.004, .004, .005, 1) if rotor else (.42, .43, .45, 1)
        i["Roughness"].default_value, i["Specular IOR Level"].default_value = (.9, .1) if rotor else (.5, .4)
    for k in slots:
        o.material_slots[k].link, o.material_slots[k].material = "OBJECT", m


# ---- memory light ----
def strips(objects, strength=1.5, leds=10):
    """A frosted bar with small lamps behind it: brightest along the middle of the top, deeper blue to the sides."""
    for o in objects:
        size = [max(p[i] for p in o.bound_box) - min(p[i] for p in o.bound_box) for i in range(3)]
        _thin, wide, long = sorted(range(3), key=lambda i: size[i])
        for sl in o.material_slots:
            if not sl.material.name.startswith(B.LIGHTS):
                continue
            m = sl.material.copy()
            sl.link, sl.material = "OBJECT", m
            N, L, b = m.node_tree.nodes, m.node_tree.links, bsdf(m)
            sep = node(N, "ShaderNodeSeparateXYZ")
            L.new(node(N, "ShaderNodeTexCoord").outputs["Generated"], sep.inputs[0])

            def off(axis, p):
                return calc(N, L, "POWER", calc(N, L, "ABSOLUTE", calc(N, L, "SUBTRACT", calc(N, L, "MULTIPLY", sep.outputs[axis], 2), 1)), p)
            lamp = calc(N, L, "ADD", .66, calc(N, L, "MULTIPLY", calc(N, L, "COSINE", calc(N, L, "MULTIPLY", sep.outputs[long], leds * 2 * math.pi)), -.34))
            core = calc(N, L, "MULTIPLY", calc(N, L, "SUBTRACT", 1, off(wide, 1.3), True), lamp)
            end = calc(N, L, "SUBTRACT", 1, calc(N, L, "MULTIPLY", off(long, 8), .75), True)
            k = calc(N, L, "MULTIPLY", calc(N, L, "MULTIPLY", calc(N, L, "ADD", calc(N, L, "MULTIPLY", core, .50), .07), end), strength)
            e = b["Emission Strength"]
            old = e.links[0].from_socket if e.is_linked else e.default_value
            L.new(calc(N, L, "MULTIPLY", k, old), e)
            mix = node(N, "ShaderNodeMix", data_type="RGBA")
            c = [s for s in mix.inputs if s.type == "RGBA"]
            c[0].default_value, c[1].default_value = (.005, .08, 1, 1), (.045, .30, 1, 1)
            L.new(core, mix.inputs[0])
            L.new(next(s for s in mix.outputs if s.type == "RGBA"), b["Emission Color"])
            print("STRIP", m.name, b["Base Color"].is_linked, [(k, round(b[k].default_value, 2)) for k in ("Metallic", "Coat Weight", "Transmission Weight", "Subsurface Weight", "Sheen Weight")])
            if not b["Base Color"].is_linked:                 # frosted plastic, not white paint
                b["Base Color"].default_value = (.02, .03, .05, 1)
            b["Roughness"].default_value, b["Specular IOR Level"].default_value = .6, .12


# ---- memory slot clips ----
def prism(bm, outline, x0, x1, mat, round_):
    """outline: (outward, up) in mm; extruded from x0 to x1, edges rounded."""
    a, b = ([bm.verts.new((x, y, z)) for y, z in outline] for x in (x0, x1))
    n = len(outline)
    faces = [bm.faces.new(a), bm.faces.new(b[::-1])] + [bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])) for i in range(n)]
    for f in faces:
        f.material_index = mat
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    sharp = [e for e in {e for f in faces for e in f.edges} if e.calc_face_angle(0) > .5]
    bmesh.ops.bevel(bm, geom=sharp, offset=round_, segments=2, profile=.5, affect="EDGES", clamp_overlap=True, material=-1)


def clip_shape(bm, lo, hi, mat):
    """One clip in the space of the old one (5.8 x 7 x 13 mm): a housing, a slimmer lever with a hook over the stick, a thumb tab with three grip ribs."""
    new = bmesh.new()
    prism(new, [(1.2, 0), (5.4, 0), (5.4, 6.2), (4.9, 7.2), (1.2, 7.2)], -2.9, -1.95, mat, .22)          # cheeks left and right of the lever
    prism(new, [(1.2, 0), (5.4, 0), (5.4, 6.2), (4.9, 7.2), (1.2, 7.2)], 1.95, 2.9, mat, .22)
    lever = [(1.5, .3), (4.9, .3), (5.0, 7.0), (5.5, 8.4), (6.5, 9.5), (7.0, 10.3), (6.9, 11.0), (6.2, 11.7), (4.9, 12.5), (3.4, 13.0), (1.9, 12.9), (.7, 12.2), (0, 11.4), (.1, 10.9), (1.2, 10.3), (1.5, 9.4)]
    prism(new, lever, -1.75, 1.75, mat, .28)
    for y, z in ((4.55, 12.55), (5.35, 12.12), (6.15, 11.62)):
        prism(new, [(y - .2, z - .5), (y + .2, z - .6), (y + .2, z + .2), (y - .2, z + .3)], -1.4, 1.4, mat, .08)
    a = lo.y < 0                                              # clips at the near end point the other way
    for v in new.verts:
        x, y, z = v.co
        v.co = Vector(((lo.x + hi.x) / 2 * 1000 + x, hi.y * 1000 - y if a else lo.y * 1000 + y, z)) / 1000
    if a:
        bmesh.ops.reverse_faces(new, faces=new.faces)
    for f in new.faces:
        f.smooth = False
    me = bpy.data.meshes.new("clip")
    new.to_mesh(me)
    new.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def clips(o):
    me = own(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, found = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        part, todo = {v}, [v]
        while todo:
            for e in todo.pop().link_edges:
                for w in e.verts:
                    if w not in part:
                        part.add(w)
                        todo.append(w)
        seen |= part
        lo, hi = (Vector([f(w.co[i] for w in part) for i in range(3)]) for f in (min, max))
        if len(part) == 26 and abs(hi.z - .013) < 1e-4:
            found.append((part, lo, hi, next(iter(v.link_faces)).material_index))
    for part, lo, hi, mat in found:
        bmesh.ops.delete(bm, geom=list(part), context="VERTS")
        clip_shape(bm, lo, hi, mat)
    bm.to_mesh(me)
    bm.free()
    print("CLIPS", o.name, len(found))


# ---- radiator fans ----
def trim(o, r0=.0571, r1=.0580, sides=160):
    """A slim satin metal ring in the mouth of the fan, both sides, so the frame is not one flat plate."""
    me = own(o)
    m = bpy.data.materials.get("MP_Look_Trim")
    if not m:
        m = bpy.data.materials.new("MP_Look_Trim")
        m.use_nodes = True
        i = bsdf(m)
        i["Base Color"].default_value, i["Metallic"].default_value, i["Roughness"].default_value = (.34, .36, .40, 1), 1, .3
    me.materials.append(m)
    k, bm = len(me.materials) - 1, bmesh.new()
    bm.from_mesh(me)
    for s in (1, -1):
        prof = [(r1, .0100), (r1, .0121), (r1 - .0003, .0124), (r0 + .0003, .0121), (r0, .0116), (r0, .0100)]
        rings = [[bm.verts.new((r * math.cos(t), r * math.sin(t), s * z)) for r, z in prof] for t in (2 * math.pi * j / sides for j in range(sides))]
        new = [bm.faces.new((rings[j][q], rings[(j + 1) % sides][q], rings[(j + 1) % sides][(q + 1) % 6], rings[j][(q + 1) % 6])) for j in range(sides) for q in range(6)]
        for f in new:
            f.material_index, f.smooth = k, True
        bmesh.ops.recalc_face_normals(bm, faces=new)
    bm.to_mesh(me)
    bm.free()


def tint(prefix, colour, rough):
    for m in bpy.data.materials:
        if m.name.startswith(prefix) and m.node_tree:
            i = bsdf(m)
            i["Base Color"].default_value, i["Roughness"].default_value = (*colour, 1), rough


def finish_all(objects, edge=.00025):
    objects = list(objects)
    for o in objects:
        if o.type != "MESH":
            continue
        if o.name.startswith(("HW-002__latch", "HW-002__memory_slots")):
            clips(o)
        if o.name.startswith("HW-003_parts__cover") or "rotor" in o.name:
            lettering(o)
        if o.name.startswith("HW-007__frame"):
            trim(o)
    tint("MP_Fan_Frame", (.026, .027, .031), .5)
    tint("MP_Fan_Rubber", (.006, .006, .007), .8)
    tint("MP_Fan_Print", (.66, .67, .70), .55)
    if "MP_Process_Braid" in bpy.data.materials:
        weave(bpy.data.materials["MP_Process_Braid"])
    finish_all_v1(objects, edge)


B.finish, B.finish_all, B.strips = finish, finish_all, strips

if __name__ == "__main__":
    B.main()