"""Look test for final_scene_checklist.md: single pictures of a scene before and after the finish, same camera, size and samples.
  blender -b [desk.blend] --factory-startup --python-exit-code 3 -P look_test_v001.py -- SCENE OUT SCALE% SAMPLES FRAMES [before|after|both]
SCENE: philosophy | delivery | engagement | process | client | relationship (relationship needs the desk file; it is only read)
Nothing is saved: scene scripts, part files and website pictures stay as they are.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

L1, L2 = r"F:\mindpros\07_LCG_Production\LCG01_Identity", r"F:\mindpros\07_LCG_Production\LCG02_Operational_Engine"
S3 = r"\03_Blender\Scripts"
sys.path[:0] = [L1 + r"\P02-C02_Operating_Philosophy\05_Scenes\S01_Operating_Philosophy" + S3,
                L2 + r"\P01-C02_Connected_Delivery_System\05_Scenes\S01_Connected_Delivery_System" + S3,
                L2 + r"\P03-C03_Engagement_Model\05_Scenes\S01_Engagement_Model" + S3,
                L2 + r"\P01-C06_Engagement_Process\05_Scenes\S01_Engagement_Process" + S3,
                L2 + r"\P06-C05_Client_Delivery_Capabilities\05_Scenes\S01_Client_Delivery_Capabilities" + S3,
                L2 + r"\P06-C06_Working_Relationship\05_Scenes\S01_Working_Relationship" + S3,
                L1 + r"\_Group\03_Assembly\Scripts", L1 + r"\P01-C01_Hero\05_Scenes\S01_Hero" + S3]
WHITE, SKY = (1, .97, .93), (.75, .87, 1)
RADIAL = ("HW_Pump_Metal", "HG_Hub", "MP_Fan_Hub")          # turned metal: the grain runs round the axis
LIGHTS = ("HW_RAM_LED", "HW_RAM_Edge")


def node(N, kind, **k):
    n = N.new(kind)
    for a, v in k.items():
        setattr(n, a, v)
    return n


def calc(N, L, op, a, b=0.0, clamp=False):
    n = node(N, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            L.new(x, n.inputs[i])
    return n.outputs[0]


# ---- step 1 and 2: edges, surface, metal ----
def finish(src, edge):
    """Own copy of a material: rounded edges that catch light, uneven gloss, fine grain on plastic, turned metal where it belongs."""
    m = src.copy()
    N, L = m.node_tree.nodes, m.node_tree.links
    for b in [n for n in N if n.type == "BSDF_PRINCIPLED"]:
        i = b.inputs
        glass = i["Transmission Weight"].default_value > .2
        metal = i["Metallic"].default_value > .5
        co = node(N, "ShaderNodeTexCoord")
        if not glass and not i["Roughness"].is_linked:
            big, fine = node(N, "ShaderNodeTexNoise"), node(N, "ShaderNodeTexNoise")
            big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 45, 5
            fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 420, 3
            for n in (big, fine):
                L.new(co.outputs["Object"], n.inputs["Vector"])
            v = calc(N, L, "ADD", calc(N, L, "MULTIPLY", big.outputs[0], .65), calc(N, L, "MULTIPLY", fine.outputs[0], .35))
            amount = .16 if metal else .22
            L.new(calc(N, L, "ADD", i["Roughness"].default_value - amount / 2, calc(N, L, "MULTIPLY", v, amount), True), i["Roughness"])
        bevel = node(N, "ShaderNodeBevel", samples=6)
        bevel.inputs["Radius"].default_value = edge
        if i["Normal"].is_linked:
            up = i["Normal"].links[0].from_node
            if up.type == "BUMP" and not up.inputs["Normal"].is_linked:
                L.new(bevel.outputs[0], up.inputs["Normal"])
        elif not metal and not glass:
            grain, bump = node(N, "ShaderNodeTexNoise"), node(N, "ShaderNodeBump")
            grain.inputs["Scale"].default_value = 2600
            L.new(co.outputs["Object"], grain.inputs["Vector"])
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .10, .00002
            L.new(grain.outputs[0], bump.inputs["Height"])
            L.new(bevel.outputs[0], bump.inputs["Normal"])
            L.new(bump.outputs[0], i["Normal"])
        else:
            L.new(bevel.outputs[0], i["Normal"])
        if src.name.startswith(RADIAL):
            tan = node(N, "ShaderNodeTangent", direction_type="RADIAL", axis="Z")
            i["Anisotropic"].default_value = .65
            L.new(tan.outputs[0], i["Tangent"])
    return m


def finish_all(objects, edge=.00025):
    done = {}
    for o in objects:
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.node_tree or m.name.startswith(LIGHTS + ("HW_Pump_Light", "MP_Light")):
                continue
            if m not in done:
                done[m] = finish(m, edge)
            sl.link, sl.material = "OBJECT", done[m]
    print("FINISH", len(done), sorted({m.name for m in done})[:80])


def strips(objects, strength=.62):
    """Lit bars: a bright core in a deeper blue diffuser with soft ends, instead of one flat colour."""
    for o in objects:
        size = [max(p[i] for p in o.bound_box) - min(p[i] for p in o.bound_box) for i in range(3)]
        thin, long = size.index(min(size)), size.index(max(size))
        for sl in o.material_slots:
            if not sl.material.name.startswith(LIGHTS):
                continue
            m = sl.material.copy()
            sl.link, sl.material = "OBJECT", m
            N, L = m.node_tree.nodes, m.node_tree.links
            b = next(n for n in N if n.type == "BSDF_PRINCIPLED").inputs
            sep = node(N, "ShaderNodeSeparateXYZ")
            L.new(node(N, "ShaderNodeTexCoord").outputs["Generated"], sep.inputs[0])

            def off(axis):                                    # 0 in the middle, 1 at the edge
                return calc(N, L, "ABSOLUTE", calc(N, L, "SUBTRACT", calc(N, L, "MULTIPLY", sep.outputs[axis], 2), 1))
            core = calc(N, L, "SUBTRACT", 1, calc(N, L, "POWER", off(thin), 1.6), True)
            end = calc(N, L, "SUBTRACT", 1, calc(N, L, "MULTIPLY", calc(N, L, "POWER", off(long), 8), .75), True)
            k = calc(N, L, "MULTIPLY", calc(N, L, "MULTIPLY", calc(N, L, "ADD", calc(N, L, "MULTIPLY", core, .85), .15), end), strength)
            e = b["Emission Strength"]
            old = e.links[0].from_socket if e.is_linked else e.default_value
            L.new(calc(N, L, "MULTIPLY", k, old), e)
            mix = node(N, "ShaderNodeMix", data_type="RGBA")
            c = [s for s in mix.inputs if s.type == "RGBA"]
            c[0].default_value, c[1].default_value = (.02, .16, 1, 1), (.16, .46, 1, 1)
            L.new(core, mix.inputs[0])
            L.new(next(s for s in mix.outputs if s.type == "RGBA"), b["Emission Color"])


# ---- step 3: light, ground, background ----
def backdrop(x, y, power=1.0, reach=.62):
    """Only what the camera sees behind the parts: a very dark blue glow round the subject, black where the text stands."""
    w = bpy.context.scene.world
    N, L = w.node_tree.nodes, w.node_tree.links
    out, base = next(n for n in N if n.type == "OUTPUT_WORLD"), next(n for n in N if n.type == "BACKGROUND")
    sep, bg = node(N, "ShaderNodeSeparateXYZ"), node(N, "ShaderNodeBackground")
    L.new(node(N, "ShaderNodeTexCoord").outputs["Window"], sep.inputs[0])
    dx, dy = calc(N, L, "SUBTRACT", sep.outputs[0], x), calc(N, L, "MULTIPLY", calc(N, L, "SUBTRACT", sep.outputs[1], y), .75)
    d = calc(N, L, "SQRT", calc(N, L, "ADD", calc(N, L, "MULTIPLY", dx, dx), calc(N, L, "MULTIPLY", dy, dy)))
    k = calc(N, L, "POWER", calc(N, L, "SUBTRACT", 1, calc(N, L, "DIVIDE", d, reach), True), 1.8)
    bg.inputs[0].default_value = (.0075, .0145, .027, 1)
    L.new(calc(N, L, "ADD", calc(N, L, "MULTIPLY", k, power), .02), bg.inputs[1])
    mix = node(N, "ShaderNodeMixShader")
    L.new(node(N, "ShaderNodeLightPath").outputs["Is Camera Ray"], mix.inputs[0])
    L.new(base.outputs[0], mix.inputs[1])
    L.new(bg.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])


def ground(K, z, lamp, watts):
    """A dark satin table under the parts, with its own soft light: contact shadow and a faint reflection."""
    me = bpy.data.meshes.new("LOOK_ground")
    me.from_pydata([K.SEAT + Vector((x * 1000, y * 1000, z)) / 1000 for x, y in ((-6, -6), (6, -6), (6, 6), (-6, 6))], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("LOOK_ground", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("MP_Look_Ground")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    i = N["Principled BSDF"].inputs
    i["Base Color"].default_value, i["Specular IOR Level"].default_value = (.012, .016, .024, 1), .5
    n = node(N, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 14, 6
    L.new(node(N, "ShaderNodeTexCoord").outputs["Object"], n.inputs["Vector"])
    L.new(calc(N, L, "ADD", .34, calc(N, L, "MULTIPLY", n.outputs[0], .14)), i["Roughness"])
    me.materials.append(m)
    next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0, 0, 0, 1)   # no line where the table ends
    col = bpy.data.collections.new("LL_Look_Ground")
    col.objects.link(o)
    pos, aim, size = lamp
    a = K.card("look_ground", col, pos, aim, size, SKY)
    a.data.energy, a.data.spread = watts, math.radians(95)    # a pool of light: the side with the text stays black
    return o


def bloom(strength=.16):
    S = bpy.context.scene
    g = bpy.data.node_groups.new("Look_Bloom", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = g.nodes, g.links
    r, gl, out = N.new("CompositorNodeRLayers"), N.new("CompositorNodeGlare"), N.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", 1.0), ("Strength", strength), ("Size", .45)):
        gl.inputs[k].default_value = v
    L.new(r.outputs["Image"], gl.inputs["Image"])
    L.new(gl.outputs["Image"], out.inputs[0])
    S.compositing_node_group, S.render.use_compositing = g, True


def lamps(K, rows):
    """name, group, place, aim, size, colour, watts"""
    for n, g, p, a, s, c, w in rows:
        K.card("look_" + n, bpy.data.collections[g], p, a, s, c).data.energy = w


# ---- the scenes ----
def scaled(table):
    """After the scene has set its lights: change some of them."""
    def f():
        for o in bpy.data.objects:
            if o.type == "LIGHT" and not o.name.startswith("look_"):
                k = next((v for q, v in table.items() if o.name.startswith(q)), 1)
                o.data.energy *= k
    return f


def bars(P):
    return [o for n, (o, _r) in P.items() if n.endswith("__light_bar")]


def quiet_display(P):
    """No light on the pump's glass: it mirrored a white bar over the numbers."""
    for n in ("HW-008_pump__display", "HW-008_pump__display_glass"):
        if n in P:
            for c in list(P[n][0].users_collection):
                if c.name.startswith("LL_"):
                    c.objects.unlink(P[n][0])


def philosophy():
    import philosophy_s01_v002 as M
    P = M.K.parts()
    M.memory(P)
    pose, _k = M.build(P)

    def look():
        finish_all([v[0] for v in P.values()], .0002)
        strips(bars(P), 1.5)
        quiet_display(P)
        backdrop(.66, .5, .8)
        lamps(M.K, [("rim", "LL_Rest", (120, 460, 260), (20, 0, 0), (560, 60), SKY, .8), ("side", "LL_Rest", (-420, -160, 160), (0, -20, 0), (50, 420), WHITE, 1.1)])
        bloom()
        return scaled({})
    return M, pose, look


def delivery():
    import delivery_s01_v002 as M
    P = M.parts()
    pose, k = M.build(P)

    def look():
        finish_all([v[0] for v in P.values()], .0003)
        strips(bars(P), 1.3)
        backdrop(.64, .5, 1)
        for o in k["glow"]:
            o.data.bevel_depth *= .45
        lamps(M.K, [("card_long", "LL_Card", (60, -40, 520), (20, -110, 60), (520, 34), SKY, 4.5), ("card_end", "LL_Card", (420, -240, 220), (60, -120, 60), (40, 260), WHITE, 2.4),
                    ("rim", "LL_Rest", (-460, 80, 200), (0, -60, 0), (50, 520), SKY, 2.2)])
        bloom()
        return scaled({"card_top": .7})
    return M, pose, look


def engagement():
    import engagement_s01_v002 as M
    P = M.D.parts()
    pose, _k = M.build(P)

    def look():
        finish_all([v[0] for v in P.values()], .0003)
        strips(bars(P))
        backdrop(.62, .5, 1)
        lamps(M.K, [("rim", "LL_Rest", (-460, 60, 230), (40, 0, 0), (60, 620), SKY, 1.9), ("sweep", "LL_Rest", (120, 420, 330), (60, -40, 0), (520, 60), SKY, 1.8),
                    ("front", "LL_Rest", (420, -330, 210), (80, -60, 0), (60, 420), WHITE, 1.6),
                    ("slot_rim", "LL_Memory", (-200, 60, 190), (68, 0, 4), (40, 320), SKY, 2.6), ("stick_long", "LL_Stick", (330, 60, 240), (76, 0, 30), (24, 380), WHITE, 2.4)])
        bloom()
        return scaled({"slot_low": .75})
    return M, pose, look


def process():
    import process_s01 as M
    P = M.pump_only()
    # the last picture of the scene before is not needed for these frames, so only this scene's parts are loaded
    pose, _k = M.build(P, False)
    M.K.world()
    if "Cube" in bpy.data.objects:                            # the start file's box: the camera stands outside it (the full scene hides it too)
        bpy.data.objects["Cube"].visible_camera = False
    if "Light" in bpy.data.objects:                           # the start file's lamp would light the ground outside the box
        bpy.data.objects["Light"].hide_render = True

    def look():
        braid = bpy.data.materials["MP_Process_Braid"].node_tree.nodes
        for n in braid:
            if n.type == "MATH" and n.operation == "ADD" and abs(n.inputs[0].default_value - .12) < 1e-4 and not n.inputs[0].is_linked:
                n.inputs[0].default_value = .012              # the coolant shows between the threads, not through them
            if n.type == "MATH" and n.operation == "POWER":
                n.inputs[1].default_value = 26
            if n.type == "BUMP":
                n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = .8, .0004
        finish_all([v[0] for n, v in M.NEW.items() if not n.endswith("__tubes")], .0003)
        ground(M.K, -4, ((-40, -40, 760), (-10, 70, 0), (300, 220)), 3)
        rows = [("pump_rim", "LL_Process_HW-008_pump", (120, 330, 130), (0, 0, 20), (320, 50), SKY, 4.2), ("pump_low", "LL_Process_HW-008_pump", (-260, -200, 60), (0, 0, 14), (40, 260), WHITE, 1.2),
                ("rad_rim", "LL_Process_RAD", (-620, 330, 260), (-90, 140, 130), (40, 420), SKY, 2.5)]
        for i, x in enumerate(M.FAN_X):
            rows.append((f"fan_low_{i + 1}", f"LL_Process_FAN{i + 1}", (x + 230, -330, 60), (x, M.FAN_Y, 110), (40, 300), SKY, 2.2))
        for n in ("HOSE1", "HOSE2"):
            rows += [(n + "_edge", "LL_Process_" + n, (420, 330, 330), (150, 130, 150), (24, 420), SKY, 1.5), (n + "_front", "LL_Process_" + n, (330, -300, 330), (150, 130, 130), (20, 360), WHITE, 1.3)]
        lamps(M.K, rows)
        bloom()

        def after():
            scaled({"fan_side": .55, "fan_top": .8, "HOSE1_low": .4, "HOSE2_low": .4})()
            bpy.data.objects["look_ground"].data.energy = .7 + 2.3 * M.ease(.19, .33, M_now["t"])   # close to the pump the pool is smaller
            for n in M.FITTING:
                P[n + "__tube"][0]["mp_glow"] *= .5
                P[n + "__tube"][0].update_tag()
            P["RAD__tubes"][0]["mp_glow"] *= .4
            P["RAD__tubes"][0].update_tag()
        return after
    return M, pose, look


def client():
    import client_s01 as M
    pose, P, cam, _l = M.build()

    def look():
        finish_all([v[0] for v in P.values()], .0003)
        for m in {sl.material for n, (o, _r) in P.items() for sl in o.material_slots if sl.material and sl.material.name.startswith(("HG_Wire", "HG_Copper")) and n.startswith("fan")}:
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.16, .06, .03, 1)
        for m in {sl.material for o, _r in P.values() for sl in o.material_slots if sl.material and sl.material.name.startswith("HG_Hub")}:
            i = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
            print("HUB", m.name, i["Base Color"].is_linked, i["Base Color"].default_value[:], i["Metallic"].default_value)
            if not i["Base Color"].is_linked:
                i["Base Color"].default_value = (*(min(c, .16) for c in i["Base Color"].default_value[:3]), 1)
        ground(M.K, -100, ((0, -60, 620), (10, 30, -100), (420, 160)), 3.5)
        lamps(M.K, [("rim", "LL_Card", (-760, 260, 200), (0, 0, 30), (40, 500), SKY, 2.5), ("low_front", "LL_Card", (260, -760, 40), (0, 0, 10), (620, 50), SKY, 4)])
        bloom()

        def after():
            scaled({"front": .4, "left": .8})()
            t = M_now["t"]
            v = M.view(t)
            cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 13
            cam.data.dof.focus_distance = v[3] / 1000 * .96
        return after
    return M, pose, look


def relationship():
    import relationship_s01 as M
    S = bpy.context.scene
    cam = bpy.data.objects.new("CAM_RELATIONSHIP", bpy.data.cameras.new("CAM_RELATIONSHIP"))
    S.collection.objects.link(cam)
    S.camera = cam
    rotors = [(o, o.matrix_world.copy()) for o in S.objects if o.type == "MESH" and "rotor" in o.name and o.name.startswith("HW-003")]
    lit = M.studio()
    for n in M.E.GLASS:
        bpy.data.objects[n].hide_render = True
    S.render.use_compositing = False

    def pose(t, kind="desktop"):
        M.set_cam(cam, t, kind)
        lit(t)
        for o, m in rotors:
            o.matrix_world = m @ Matrix.Rotation(math.radians(M.turn(t)), 4, "Z")

    def look():
        group = {o for g in ("LL_card", "LL_plug", "LL_inside") for o in bpy.data.collections[g].objects}
        finish_all(group, .0003)
        backdrop(.66, .5, 1)
        add = [("plug_rim", "LL_plug", (.86, .02, 1.10), (.65, .085, .945), (.05, .30), SKY, 1.2), ("plug_front", "LL_plug", (.40, -.20, 1.10), (.65, .085, .95), (.05, .20), WHITE, 3),
               ("card_edge", "LL_card", (.56, .20, 1.40), (.62, .08, .92), (.05, .60), SKY, 3.5), ("board_rim", "LL_inside", (.50, .42, 1.22), (.73, .10, 1.0), (.05, .50), SKY, 5)]
        for n, g, p, a, s, c, w in add:
            M.lamp("look_" + n, bpy.data.collections[g], p, a, s, c).data.energy = w
        bloom()
        return scaled({"plug_top": 1.15, "plug_side": 1.8, "board_top": 1.25, "board_side": 1.2})
    return M, pose, look


M_now = {}


def main():
    A = sys.argv[sys.argv.index("--") + 1:]
    name, out, scale, samples, mode = A[0], A[1], int(A[2]), int(A[3]), A[5] if len(A) > 5 else "both"
    M, pose, look = globals()[name]()
    S = bpy.context.scene
    K, H = M.K, M.H
    w, h = H.SIZE["desktop"]
    K.cycles(w * scale // 100, h * scale // 100, samples)
    S.view_settings.look = "AgX - Medium High Contrast"
    os.makedirs(out, exist_ok=True)
    after = None
    for step in ("before", "after"):
        if mode not in (step, "both"):
            continue
        if step == "after":
            after = look()
        for f in H.frames(A[4]):
            t = M_now["t"] = f / (M.COUNT - 1)
            pose(t, "desktop")
            if after:
                after()
            S.render.filepath = os.path.join(out, f"{name}_{f:04}_{step}.png")
            bpy.ops.render.render(write_still=True)
            print("PICTURE", S.render.filepath, flush=True)


if __name__ == "__main__":
    main()
