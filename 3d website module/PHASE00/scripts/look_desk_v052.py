"""Desk look, version 052 (cinematic-checklist.md): applied on top of MW_P00_Master_v051.blend, which is never changed.

Only light, materials and glow. No object, camera, screen content or animation moves.
Used by enter_pc.py ("desk052" pass) and idle_fans.py. To write the new master version once:
  blender -b MW_P00_Master_v051.blend --factory-startup -P look_desk_v052.py -- save MW_P00_Master_v052.blend
"""
import math
import os
import sys

import bpy

HDRI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04_Material_Library", "08_HDRI", "studio_small_09_2k.exr")
# one place for every number that may need tuning
V = dict(hdri=.05, hdri_turn=200, white=.55, edge=.45, bloom=.12, key_size=1.25, router=(.29, .30, .325), router_rough=.27, router_card=13,
         keys=.31, slat=(.0042, .0040, .0040), mat=(.0004, .0052), mat_sheen=.03, mat_thread=.0030, spark_rough=(.33, .41))


def nodes(name):
    m = bpy.data.materials[name]
    N, L = m.node_tree.nodes, m.node_tree.links
    return N, L, next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)


def noise(N, L, scale, detail=3, low=0., high=1., lo=.35, hi=.65):
    """Noise in object space, metres. scale is one number or x, y, z; the result runs from low to high."""
    c, m, t, r = (N.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange"))
    m.inputs["Scale"].default_value = scale if isinstance(scale, tuple) else (scale,) * 3
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 1, detail
    for i, v in zip(range(1, 5), (lo, hi, low, high)):
        r.inputs[i].default_value = v
    L.new(c.outputs["Object"], m.inputs[0]); L.new(m.outputs[0], t.inputs["Vector"]); L.new(t.outputs[0], r.inputs[0])
    return r.outputs[0]


def bump(N, L, p, height, strength, distance):
    b = N.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, distance
    L.new(height, b.inputs["Height"])
    old = p.inputs["Normal"].links
    if old:
        L.new(old[0].from_socket, b.inputs["Normal"])
    L.new(b.outputs[0], p.inputs["Normal"])


def world():
    w = bpy.context.scene.world
    N, L = w.node_tree.nodes, w.node_tree.links
    N.clear()
    out, bg, dark, mix, path = (N.new(k) for k in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeLightPath"))
    env, m, c = N.new("ShaderNodeTexEnvironment"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexCoord")
    env.image = bpy.data.images.load(os.path.abspath(HDRI), check_existing=True)
    m.inputs["Rotation"].default_value[2] = math.radians(V["hdri_turn"])
    bg.inputs[1].default_value = V["hdri"]
    dark.inputs[0].default_value = (.002, .002, .0023, 1)
    L.new(c.outputs["Generated"], m.inputs[0]); L.new(m.outputs[0], env.inputs[0]); L.new(env.outputs[0], bg.inputs[0])
    L.new(path.outputs["Is Camera Ray"], mix.inputs[0]); L.new(bg.outputs[0], mix.inputs[1]); L.new(dark.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])


def sign():
    for name, k in (("MP_Sign_White_Acrylic", V["white"]), ("MP_Sign_Edge_Glow", V["edge"])):
        p = nodes(name)[2]
        print("SIGN", name, round(p.inputs["Emission Strength"].default_value, 3), "x", k)
        p.inputs["Emission Strength"].default_value *= k
    for n in bpy.data.node_groups["MP_Look_Bloom"].nodes:
        if n.type == "GLARE":
            n.inputs["Strength"].default_value = V["bloom"]


def router():
    N, L, p = nodes("MP_Router_Front")
    p.inputs["Base Color"].default_value = (*V["router"], 1)
    L.new(noise(N, L, 22, 4, V["router_rough"] - .04, V["router_rough"] + .05), p.inputs["Roughness"])
    bump(N, L, p, noise(N, L, 2600, 2), .10, .0001)
    card = bpy.data.objects["LGT_Router_Card"]
    card.visible_glossy, card.data.energy = False, V["router_card"]           # its edge drew the hard diagonal line


def keyboard():
    N, L, p = nodes("MP_Key_White")
    p.inputs["Base Color"].default_value = (V["keys"], V["keys"] * 1.005, V["keys"] * 1.022, 1)
    L.new(noise(N, L, 90, 3, .42, .58), p.inputs["Roughness"])
    N, L, p = nodes("MP_Key_Navy")
    L.new(noise(N, L, 90, 3, .40, .56), p.inputs["Roughness"])


def mat():
    N, L, p = nodes("MP_Mat_Black_Weave")
    mix = next(n for n in N if n.type == "MIX")
    a, b = (s for s in mix.inputs if s.type == "RGBA" and s.enabled)
    a.default_value, b.default_value = ((*(v * k for k in (1, 1, 1.12)), 1) for v in V["mat"])
    p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = V["mat_sheen"], .45
    for n in N:                                                               # woven threads, thick enough to see from the desk camera
        if n.type == "MATH" and not n.inputs[1].is_linked and abs(n.inputs[1].default_value - 2992) < 1:
            n.inputs[1].default_value = 2 * math.pi / V["mat_thread"]
        elif n.type == "BUMP":
            n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = .8, .0005


def spark():
    N, L, p = nodes("MP_Spark_Shell")
    L.new(noise(N, L, (30, 5200, 5200), 2, *V["spark_rough"]), p.inputs["Roughness"])
    bump(N, L, p, noise(N, L, (30, 5200, 5200), 2), .10, .00005)               # brushed along the front


def wall():
    N, L, p = nodes("MP_Slat_Black_Wood")
    p.inputs["Base Color"].default_value = (*V["slat"], 1)
    L.new(noise(N, L, (190, 190, 3), 4, .42, .66), p.inputs["Roughness"])     # grain along the slat
    bump(N, L, p, noise(N, L, (520, 520, 7), 4), .35, .0004)
    N, L, p = nodes("MP_Panel_Charcoal")
    bump(N, L, p, noise(N, L, 700, 3), .12, .0002)


def glass():
    N, L, _ = nodes("MP2_Glass")                                             # faint smears: they show only in the reflections
    L.new(noise(N, L, (16, 16, 6), 5, 0, .035, .5, .75), next(n for n in N if n.type == "BSDF_GLOSSY").inputs["Roughness"])
    for o in bpy.data.objects:                                               # the case glass showed the pump display a second time
        if o.name.startswith("HW-008_pump__display"):
            o.visible_glossy = False
    for name in ("MP_Screen_Products", "MP_Screen_Government"):
        N, L, p = nodes(name)
        L.new(noise(N, L, 11, 5, .07, .13, .45, .75), p.inputs["Roughness"])


def light():
    d = bpy.data.objects["LGT_Key_Soft"].data
    if d.shape in ("SQUARE", "DISK"):
        d.size = V["key_size"]
    else:
        d.size, d.size_y = V["key_size"], d.size_y * V["key_size"] / d.size


def render():
    c = bpy.context.scene.cycles
    c.denoiser, c.denoising_input_passes, c.denoising_prefilter, c.denoising_quality, c.denoising_use_gpu = "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", "ACCURATE", "HIGH", True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 12, 4, 6, 12


def apply(skip=()):
    for f in (world, sign, router, keyboard, mat, spark, wall, glass, light, render):
        if f.__name__ not in skip:
            f()


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "save":
        path = os.path.abspath(a[1])
        assert not os.path.exists(path), "versions are never overwritten"
        apply()
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("SAVED", path)
