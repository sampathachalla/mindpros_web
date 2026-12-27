"""LCG05 P04-C02, five product showcase as a rendered film. 15 pictures per second, 13.2 s (198 pictures) per product.
Two passes. The stories come first; the showroom then shows them on its displays, so that the dive ends in the same picture.
  blender -b --factory-startup -P film05.py -- story K OUT all|24,60 W H SAMPLES
  blender -b --factory-startup -P film05.py -- room  K OUT all|0,30  W H SAMPLES
  blender -b --factory-startup -P film05.py -- bare  K OUT all|60    W H SAMPLES   (the stories alone on a transparent background, for the page itself)
K: product 0 to 4 (several: 0,1). Writes OUT/f_00000.png and, for stories, OUT/light/f_00000.exr (the light itself, for the displays).
Finished pictures are kept. Approved files and version files are only read."""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film\Scripts")
import kit as K  # noqa: E402  (shared film kit: studio, light cards, render set-up)
from kit import clamp, mix, ss  # noqa: E402

BLEND = Path(__file__).resolve().parents[2] / "03_Local_Assets" / "Blender"
FPS, PER = 15, 198
IN, DIVE, PLAY, OUT_, REST = 1.4, 3.0, 10.4, 12.4, 13.2      # seconds inside one product
PLAY0, PLAY1 = 2.2, 10.2                                       # the story runs from here to here
N0, N1, FULL0, FULL1 = 33, 153, 45, 156                        # the same as picture numbers


def hexa(h, k=1.):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in v)


PRODUCTS = [dict(main="#429BFF", light="#CFE4FF", device=None), dict(main=None, light=None, device="kiosk_v003"), dict(main=None, light=None, device="cart_v002"),
            dict(main=None, light=None, device="rack_v002"), dict(main=None, light=None, device="desk_v002")]
ART = Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG05-Products\art")


def colours():
    """The accents come from the site's own art files, so that film and page keep one colour."""
    import re
    for p, f in zip(PRODUCTS, sorted(ART.glob("an0*.js"))):
        s = f.read_text(encoding="utf-8")
        p["main"], p["light"] = (re.search(rf"\b{k}:\s*'(#[0-9A-Fa-f]{{6}})'", s).group(1) for k in ("main", "light"))


# ---------------------------------------------------------------- materials
def pbr(name, rgb, rough, metal=0, wear=.08, bump=.1, coat=0, grain=1.):
    return K.mat(name, rgb, rough, metal, wear, bump, coat, grain)


def lit(name, rgb, base=(.01, .012, .018), k=0., rough=.35, coat=0.):
    """A surface that can light up: strength is set for every picture."""
    m = K.mat(name, base, rough, 0, 0, 0, coat)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*rgb, 1), k
    return m


def clear(name, tint=(.85, .92, 1), rough=.03, k=0., rgb=(1, 1, 1)):
    """Thin acrylic: seen through, bright only where it reflects."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o, a, b, c, f, e, s = (N.new("ShaderNode" + n) for n in ("OutputMaterial", "BsdfTransparent", "BsdfGlossy", "MixShader", "Fresnel", "Emission", "AddShader"))
    a.inputs[0].default_value, b.inputs[0].default_value, b.inputs["Roughness"].default_value = (*tint, 1), (1, 1, 1, 1), rough
    f.inputs[0].default_value = 1.45
    e.inputs[0].default_value, e.inputs[1].default_value = (*rgb, 1), k
    L.new(f.outputs[0], c.inputs[0]), L.new(a.outputs[0], c.inputs[1]), L.new(b.outputs[0], c.inputs[2])
    L.new(c.outputs[0], s.inputs[0]), L.new(e.outputs[0], s.inputs[1]), L.new(s.outputs[0], o.inputs[0])
    K.MATS[name] = m
    return m


def palette(name, A, B):
    """A: the product's accent, B: its light tone. Real surfaces for the names used in the Sculta parts."""
    if name in K.MATS:
        return K.MATS[name]
    base = name.rsplit("@", 1)[0]
    d = lambda c, k: tuple(v * k for v in c)
    solid = {
        "MP_Desk": ((.007, .008, .011), .42, 0, .1, .03, .06), "MP_Alu": ((.6, .62, .65), .3, 1, .1, .12), "MP_SpaceGrey": ((.06, .065, .075), .36, 1, .1, .12),
        "MP_BlackGlass": ((.004, .005, .007), .07, 0, .03, 0, .6), "MP_Screen": ((.004, .005, .007), .07, 0, .03, 0, .6), "MP_Track": ((.018, .022, .034), .55, 0, .06, .1),
        "MP_White": ((.74, .75, .77), .4, 0, .08, .08, .12), "MP_Ink": ((.012, .014, .02), .55, 0, .04, .05), "MP_PathDim": ((.012, .015, .024), .5, 0, .05, .05),
        "MP_Powder": ((.04, .043, .05), .5, .2, .08, .3), "MP_Lens": ((.004, .005, .012), .03, 0, 0, 0, 1), "MP_Speaker": ((.006, .006, .008), .85, 0, .05, .3),
        "MP_MedWhite": ((.72, .74, .75), .38, 0, .08, .08, .15), "MP_MedGrey": ((.27, .29, .31), .45, .2, .08, .1), "MP_Rubber": ((.013, .014, .016), .75, 0, .08, .4),
        "MP_Badge": ((.8, .8, .77), .5, 0, .04, .1), "MP_Cable_Blue": ((.03, .12, .5), .45, 0, .06, .2), "MP_Cable_Yellow": ((.7, .42, .02), .45, 0, .06, .2),
        "MP_Caddy": ((.03, .032, .038), .42, .7, .08, .1), "MP_Keys": ((.009, .009, .011), .55, 0, .06, .2), "MP_Pad": ((.36, .38, .41), .28, .9, .05, .05), "MP_PhoneTi": ((.27, .28, .3), .32, 1, .08, .1),
    }
    if base in solid:
        return pbr(name, *solid[base])
    if base == "MP_Oak":
        return oak(name)
    if base in ("MP_Glass", "MP_Glass_Flap"):
        return clear(name)
    if base == "MP_Shield":
        return clear(name, tuple(mix(1, c, .025) for c in A), .04, .004, A)
    red = hexa("#FF5A4A")
    lights = {  # colour, body, strength, roughness, coat
        "MP_Blue": (A, d(A, .12), 2.2), "MP_Accent": (A, d(A, .15), 2.2), "MP_Path": (A, d(A, .1), 5), "MP_Signal": (B, B, 7), "MP_Scan": (B, B, 8),
        "MP_CardInk": (A, d(A, .3), 1.6), "MP_Alert": (red, d(red, .12), 3), "MP_Overload": (red, d(red, .12), 1.6, .15, .8), "MP_Liquid": (A, d(A, .2), 1.5, .15, .8),
        "MP_Token": (A, d(A, .5), .3, .2, .8), "MP_Data": (A, d(A, .5), .3, .2, .8), "MP_Pattern": (A, d(A, .5), .3, .2, .8), "MP_Card": (A, (.6, .72, .9), .05, .4, .3),
        "MP_DataLight": (B, B, 6), "MP_PatternLine": (B, B, 8), "MP_Wake": (B, (.004, .005, .008), 0, .15), "MP_Lamp": (A, (.01, .014, .025), .05), "MP_Plan": (A, (.01, .012, .02), 0),
        "MP_LED_Accent": (A, A, 5), "MP_LED_Status": ((.2, 1, .42), (.1, .4, .2), 4), "MP_LED_Scan": ((1, .06, .03), (.4, .03, .02), 4),
    }
    if base.startswith("MP_Glow_"):
        return lit(name, A, (.01, .013, .02))
    if base not in lights:
        print("NO MATERIAL FOR", base)
        return pbr(name, (.05, .05, .055), .5)
    c, body, k, *more = lights[base]
    return lit(name, c, body, k, *more)


def oak(name):
    m = pbr(name, (.36, .21, .1), .42, 0, .15, .1, .12)
    N, L = m.node_tree.nodes, m.node_tree.links
    co, mp, n, r = (N.new("ShaderNode" + x) for x in ("TexCoord", "Mapping", "TexNoise", "ValToRGB"))
    mp.inputs["Scale"].default_value = (3, 60, 60)
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 1.6, 8, .6
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.2, .105, .045, 1), (.46, .29, .15, 1)
    L.new(co.outputs["Object"], mp.inputs[0]), L.new(mp.outputs[0], n.inputs["Vector"]), L.new(n.outputs["Fac"], r.inputs[0])
    L.new(r.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    return m


def dress(objects, k):
    A, B = hexa(PRODUCTS[k]["main"]), hexa(PRODUCTS[k]["light"])
    done = set()
    for o in objects:
        if o.type != "MESH" or o.data.name in done:
            continue
        done.add(o.data.name)
        for i, m in enumerate(o.data.materials):
            if m:
                o.data.materials[i] = palette(m.name.split(".")[0].split("@")[0] + f"@{k}", A, B)
        if len(o.data.polygons) < 60000 and not any(m.type == "BEVEL" for m in o.modifiers) and o.name != "story_table":
            small = min(v for v in o.dimensions if v > 1e-6) if any(v > 1e-6 for v in o.dimensions) else 0
            b = o.modifiers.new("edge", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = min(.0009, small * .12), 2, "ANGLE", math.radians(40)
            b.harden_normals = False


def strength(name, k, value, rgb=None):
    m = K.MATS.get(f"{name}@{k}")
    if m:
        b = m.node_tree.nodes["Principled BSDF"] if "Principled BSDF" in m.node_tree.nodes else m.node_tree.nodes["Emission"]
        b.inputs["Emission Strength" if b.type == "BSDF_PRINCIPLED" else "Strength"].default_value = value
        if rgb:
            b.inputs["Emission Color" if b.type == "BSDF_PRINCIPLED" else "Color"].default_value = (*rgb, 1)


# ---------------------------------------------------------------- camera (positions as in the site: x right, y up, z towards the viewer)
def world(v):
    return Vector((v[0], -v[2], v[1]))


def aim(eye, look, fov, stop, shift=0., focus=None):
    c = K.S.camera
    p, q = world(eye), world(look)
    c.location, c.rotation_euler = p, (q - p).to_track_quat("-Z", "Y").to_euler()
    c.data.sensor_width = 36
    c.data.angle = 2 * math.atan(math.tan(math.radians(fov) / 2) * 16 / 9)
    c.data.shift_x = shift
    c.data.dof.focus_distance = max(.05, focus or (q - p).length)
    c.data.dof.aperture_fstop = stop


def lens():
    cam = bpy.data.objects.new("FILM_CAM", bpy.data.cameras.new("FILM_CAM"))
    K.S.collection.objects.link(cam)
    K.S.camera = cam
    cam.data.clip_start, cam.data.clip_end, cam.data.dof.use_dof, cam.data.dof.aperture_blades = .01, 80, True, 9


# ---------------------------------------------------------------- the stories
AN02 = [(0, (-.5, .78, 1.25), (-.6, .12, .08)), (2., (-.45, .8, 1.25), (-.55, .14, .05)), (2.6, (-.08, .82, 1.3), (0, .3, 0)), (3.9, (.02, .8, 1.25), (.02, .3, 0)),
        (4.4, (.38, .82, 1.3), (.55, .2, -.15)), (5.6, (.4, .84, 1.32), (.55, .2, -.18)), (6.4, (0, 1.35, 2.1), (0, .1, -.1)), (8, (0, 1.4, 2.15), (0, .1, -.1))]
START = [0, 0, 0, 0, 1.5]


def story_time(k, n):
    return START[k] + clamp((n - N0) / (N1 - N0)) * (8 - START[k])


def story_lights(k, t, node):
    up = lambda a, b: ss(a, b, t)
    A, B, red = hexa(PRODUCTS[k]["main"]), hexa(PRODUCTS[k]["light"]), hexa("#FF5A4A")
    lerp = lambda a, b, x: tuple(mix(u, v, x) for u, v in zip(a, b))
    for i, (a, b) in enumerate(((.1, .6), (.35, .85), (.6, 1.1), (.85, 1.35))):
        strength("MP_Glow_" + ("QCRW" if k == 0 else "ABCD")[i], k, .8 * up(a, b))
    if k == 0:
        blink = .45 + .55 * abs(math.cos((t - 1) / .4 * math.pi)) if 1 < t < 2.2 else 1
        calm = up(4.5, 4.9)
        strength("MP_Alert", k, mix(4 * blink, 1.6, calm), lerp(red, B, calm))
        strength("MP_Lamp", k, mix(.05, 3, up(4.6, 5)))
        strength("MP_Overload", k, 1.6, lerp(red, A, up(4.6, 5.5)))
        strength("MP_Blue", k, 2.2 + 1.2 * up(6.7, 7) - .8 * up(7, 7.6))
    elif k == 1:
        strength("MP_Alert", k, 3, lerp(red, A, up(4.1, 4.5)))
        strength("MP_Plan", k, 1.6 * up(6, 6.6))
    elif k == 2:
        strength("MP_Shield", k, .003 + .008 * up(4, 4.9) - .006 * up(5.2, 6))
    elif k == 3:
        p = up(6.2, 6.8)
        strength("MP_Pattern", k, mix(.3, 3, p), lerp(A, B, p))
        core = node.get("core_glow")
        if core:  # the site turns it by rule, not by key
            core.rotation_mode = "XYZ"
            core.rotation_euler = (.35 * math.sin(t * .6), 0, t * .9)
    else:
        strength("MP_Wake", k, .6 * up(6.2, 6.5))


def story_pose(k, t):
    if k == 1:
        i = 0
        while i < len(AN02) - 2 and t > AN02[i + 1][0]:
            i += 1
        (a, e0, l0), (b, e1, l1) = AN02[i:i + 2]
        u = ss(a, b, t)
        eye, look = [[mix(p, q, u) for p, q in zip(x, y)] for x, y in ((e0, e1), (l0, l1))]
    else:
        u = t / 8
        eye, look = (mix(-.12, .1, u), mix(1.2, 1.08, u), mix(1.95, 1.78, u)), (mix(-.04, .03, u), .12, -.06)
    aim(eye, look, 34 + STORY_WIDE, 4.5, STORY_SHIFT)


STORY_WIDE, STORY_SHIFT = 4.5, -.145       # a little wider and to the right: the page's text stands on the left


HDRI = Path(r"F:\mindpros\04_Material_Library\08_HDRI\studio_small_09_2k.exr")   # Poly Haven, CC0


def studio_reflections(w, k=.45, turn=110):
    """A real photo studio around the parts, for what metal, glass and screens reflect. The background stays transparent."""
    N, L = w.node_tree.nodes, w.node_tree.links
    env, co, mp = N.new("ShaderNodeTexEnvironment"), N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    env.image = bpy.data.images.load(str(HDRI), check_existing=True)
    mp.inputs["Rotation"].default_value[2] = math.radians(turn)
    L.new(co.outputs["Generated"], mp.inputs["Vector"]), L.new(mp.outputs[0], env.inputs["Vector"])
    L.new(env.outputs["Color"], N["Background"].inputs["Color"])
    N["Background"].inputs["Strength"].default_value = k


BARE_HIDE = ("path_dim", "slot_trim", "slot_screws", "plan")     # tracks, trims and the floor plan on the table


def build_story(k, bare=False):
    """bare: the parts alone, for the page itself. No studio, no table: the table stays as a
    holdout, so that what rises from under it still comes out of nothing; the background is transparent."""
    K.MATS.clear()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND / f"P04C02_story_an0{k + 1}_v002.blend"))
    K.S = S = bpy.context.scene
    for o in [o for o in S.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o)
    dress(list(S.objects), k)
    w = bpy.data.worlds.new("Dark")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.0022, .003, .0048, 1)
    S.world = w
    lens()
    A = hexa(PRODUCTS[k]["main"])
    soft = tuple(mix(1, c, .55) for c in A)
    if bare:
        for o in S.objects:
            if o.name == "story_table":
                o.is_shadow_catcher = True      # shows only the shadows on it; hides what is under it
            elif o.name.split(".")[0] in BARE_HIDE:
                o.hide_render = True
        studio_reflections(w)
    else:
        # The studio behind the table, out of focus.
        wall = K.obj("wall", K.box_me(9000, 40, 4200, pbr("wall", (.014, .016, .021), .6, 0, .1, .2), 0), None, None, (0, 2500, -1200))
        ribs = pbr("ribs", (.02, .022, .028), .45, .3, .1, .1)
        for i in range(46):
            K.obj("rib", K.box_me(70, 45, 4200, ribs, 4), None, None, ((i - 22.5) * 170, 2462, -1200))
        wall.name = "story_wall"
    key = K.card((-1300, -1250, 1850), (0, 0, 60), (900, 700), 1, (1, .96, .9), "key")
    K.card((250, 1500, 1350), (0, 0, 80), (2400, 260), 34, (.75, .87, 1), "rim")
    K.card((1900, -300, 700), (0, 0, 100), (200, 1300), 24, (.8, .9, 1), "side")
    K.card((0, 100, 2300), (0, 0, 0), (1700, 700), 20, (.9, .95, 1), "top")
    K.card((-600, 1900, 900), (300, 2500, 500), (300, 900), 60, soft, "wall wash")
    K.card((900, 1900, 900), (900, 2500, 300), (300, 900), 40, soft, "wall wash 2")
    node = {o.name: o for o in S.objects}

    def pose(n):
        t = min(7.999, story_time(k, n))
        f = t * 30
        S.frame_set(int(f), subframe=f - int(f))
        story_lights(k, t, node)
        key.data.energy = mix(30, 120, ss(0, 1.4, t))
        story_pose(k, t)
    return pose


# ---------------------------------------------------------------- the showroom
GAP = 8
STATIONS = []
for i in range(5):
    x = i * GAP
    if i == 0:
        r = 2.4 / .51
        STATIONS.append(dict(pos=(x, 1.5, 0), w=2.4, yaw=0, far=r, look=(x + .25, 1.45, 0), r=r * .7, h=.08))
    else:
        look, r, h = [((x + 1.6, 1.2, .2), 1.8, .2), ((x + 1.6, 1.22, .05), 1.6, .12), ((x + 1.6, 1.25, .57), 1.7, .1), ((x + 1.6, .84, 0), 1.05, .16)][i - 1]
        STATIONS.append(dict(pos=(x - .2, 1.55, -.8), w=2., yaw=.12, far=2 / .51, look=look, r=r, h=h, device=(x + 1.6, 0, .1)))
FOV = 32
FILL = 1 / (2 * math.tan(math.radians(FOV / 2)))      # distance at which a height of 1 fills the picture


def pose_at(k, s):
    """Camera inside product k at s seconds: (look, distance, height, side angle, close-up 0..1, full screen 0..1)."""
    st = STATIONS[k]
    wide = (*st["pos"], st["far"], .12, st["yaw"] - .07, 0, 0)
    full = (*st["pos"], (st["w"] * 9 / 16) * FILL + .0155, 0, st["yaw"], 0, 1)
    near = (*st["look"], st["r"], st["h"], .18, 1, 0)
    go = lambda a, b, x: tuple(mix(p, q, x) for p, q in zip(a, b))
    if s < DIVE:
        a = go(wide, full, ss(IN - .25, DIVE, s))
        if k == 0 and s < IN:    # the first arrival: a slow push towards the display
            a = (*a[:3], a[3] + 1.5 * (1 - ss(-.3, IN + .3, s)), a[4] + .22 * (1 - ss(-.3, IN + .3, s)), a[5] - .1 * (1 - ss(-.3, IN + .3, s)), *a[6:])
        return a
    p = go(full, near, ss(PLAY, OUT_, s))
    drift = .05 * ss(OUT_ - .6, REST + .8, s)             # never quite still at the device
    return (*p[:3], p[3] * (1 - drift), p[4], p[5] + drift * .8, *p[6:])


def room_pose(k, s):
    bump = 0
    if k and s < IN:
        t = ss(0, IN, s)
        p = tuple(mix(a, b, t) for a, b in zip(pose_at(k - 1, REST), pose_at(k, IN)))
        bump = math.sin(math.pi * t)
    else:
        p = pose_at(k, s)
    x, y, z, r, h, az, m, f = p
    r, h = r + 1.2 * bump, h + .3 * bump
    aim((x + math.sin(az) * r, y + h, z + math.cos(az) * r), (x, y, z), FOV, mix(mix(4, 2.8, m), 16, f), -.2 * (1 - f))
    return f


def light_image(k, n, src):
    f = src / "light" / f"f_{k * PER + min(FULL1, max(N0, n)):05}.exr"
    return f if f.exists() else None


def screen_mat(k):
    """The story as light behind glass. The glass reflection goes away as the picture fills the view."""
    m = bpy.data.materials.new(f"screen{k}")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o, e, t, g, s, f = (N.new("ShaderNode" + x) for x in ("OutputMaterial", "Emission", "TexImage", "BsdfGlossy", "MixShader", "Fresnel"))
    x = N.new("ShaderNodeMath")
    x.operation, x.name = "MULTIPLY", "GLASS"
    g.inputs["Roughness"].default_value = .06
    t.interpolation, t.extension = "Cubic", "EXTEND"
    L.new(t.outputs[0], e.inputs[0]), L.new(f.outputs[0], x.inputs[0]), L.new(x.outputs[0], s.inputs[0]), L.new(e.outputs[0], s.inputs[1]), L.new(g.outputs[0], s.inputs[2]), L.new(s.outputs[0], o.inputs[0])
    t.name, e.name = "PIC", "LIGHT"
    return m


def screen(name, w, h, m, parent, off=(0, 0, 0)):
    """An upright plane facing the viewer; the 16:9 story is cropped to its shape."""
    a, s = w / h, 16 / 9
    su, sv = (a / s, 1) if a < s else (1, s / a)
    me = bpy.data.meshes.new(name)
    v = [(sx * w / 2 + off[0], -off[2], sz * h / 2 + off[1]) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, (sx, sz) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (.5 + (sx - .5) * su, .5 + (sz - .5) * sv)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    K.S.collection.objects.link(o)
    o.parent = parent
    return o


def node(at, yaw=0, tilt=0, parent=None):
    e = bpy.data.objects.new("node", None)
    K.S.collection.objects.link(e)
    e.location, e.rotation_euler, e.parent = world(at), Euler((math.radians(tilt), 0, yaw)), parent
    return e


def bring(file, k, parent):
    with bpy.data.libraries.load(str(BLEND / f"P04C02_{file}.blend"), link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o]
    for o in obs:
        K.S.collection.objects.link(o)
        if o.parent is None:
            o.parent = parent
    dress(obs, k)
    return {o.name.split(".")[0]: o for o in obs}


def concrete():
    m = pbr("showroom floor", (.02, .022, .026), .2, 0, .0, .0)
    N, L = m.node_tree.nodes, m.node_tree.links
    co, a, b, r, c = (N.new("ShaderNode" + x) for x in ("TexCoord", "TexNoise", "TexNoise", "MapRange", "ValToRGB"))
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value = .7, 9
    b.inputs["Scale"].default_value, b.inputs["Detail"].default_value = 9, 6
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .3, .7, .13, .34
    c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = .32, .72
    c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (.011, .012, .015, 1), (.034, .037, .043, 1)
    for n in (a, b):
        L.new(co.outputs["Object"], n.inputs["Vector"])
    P = N["Principled BSDF"]
    L.new(a.outputs["Fac"], c.inputs[0]), L.new(c.outputs[0], P.inputs["Base Color"]), L.new(b.outputs["Fac"], r.inputs["Value"]), L.new(r.outputs[0], P.inputs["Roughness"])
    return m


def build_room(ks):
    """Only the stations the camera can see: product k and its neighbours."""
    K.studio(floor=False, sky=.0035)
    bpy.data.objects.remove(K.S.camera)
    lens()
    S = K.S
    S.render.fps = 30
    K.obj("floor", K.box_me(60000, 14000, 40, concrete(), 0, z0=-40), None, None, (16000, -1500, 0))
    plaster, ribs = pbr("plaster", (.03, .033, .04), .7, 0, .1, .35, 0, .3), pbr("ribs", (.026, .028, .034), .42, .35, .1, .12)
    dark, strip = pbr("skirting", (.012, .013, .016), .35, .6, .06, .1), lit("strip", (.82, .91, 1), (.5, .5, .5), 6)
    K.obj("wall", K.box_me(60000, 100, 4200, plaster, 0), None, None, (16000, 2700, 0))
    K.obj("skirting", K.box_me(60000, 30, 90, dark, 3), None, None, (16000, 2640, 0))
    K.obj("ceiling", K.box_me(60000, 14000, 60, pbr("ceiling", (.012, .013, .016), .8), 0, z0=4200), None, None, (16000, -1500, 0))
    show = sorted({j for k in ks for j in (k - 1, k, k + 1) if 0 <= j < 5})
    screens, motion, small = {}, {}, {}
    rib = K.box_me(46, 60, 3300, ribs, 5)
    for i in show:
        st = STATIONS[i]
        x = st["pos"][0] * 1000
        A = hexa(PRODUCTS[i]["main"])
        soft = tuple(mix(1, c, .7) for c in A)
        for j in range(87):                                   # the ribbed wall
            K.obj("rib", rib, None, None, (x + 300 + (j - 43) * 92, 2620, 90))
        for s in (-1, 1):                                     # with a thin light in the product's colour on each side
            K.obj("edge light", K.box_me(12, 24, 3300, lit(f"edge{i}", A, tuple(c * .2 for c in A), 3), 2), None, None, (x + 300 + s * 2070, 2625, 90))
        K.obj("ceiling light", K.box_me(2600, 60, 16, strip, 4), None, None, (x + 500, -300, 4170))
        K.obj("ceiling light", K.box_me(2600, 60, 16, strip, 4), None, None, (x + 500, 1500, 4170))
        K.card((x + 300, 2250, 3900), (x + 300, 2650, 900), (3600, 120), 110, soft, "wall wash")
        K.card((x + 2500, -2300, 3300), (x + 1300, -100, 900), (1000, 1000), 210, (1, .955, .9), "key")
        K.card((x - 1900, -1500, 2700), (x + 600, 0, 1000), (500, 1600), 90, (.8, .89, 1), "fill").visible_glossy = False
        K.card((x + 4300, 2250, 3900), (x + 4300, 2650, 900), (3600, 120), 45, (.8, .88, 1), "wall wash")
        K.card((x + 1500, 1900, 2700), (x + 1400, -100, 900), (1500, 160), 95, (.86, .93, 1), "rim")
        holder = node(st["pos"], st["yaw"])
        bring("display_ops_v002" if i == 0 else "display_std_v002", i, holder)
        m = screens[i] = screen_mat(i)
        screen("display", st["w"], st["w"] * 9 / 16, m, holder, (0, 0, .0156))
        if i:
            file = PRODUCTS[i]["device"]
            stand = node(st["device"])
            P = motion[i] = bring(file, i, stand)
            d = small[i] = screen_mat(i)
            if i == 1:
                screen("kiosk screen", .52, .3, d, node((0, 1.2, .04), 0, -18.3, stand), (0, 0, .0263))
            elif i == 2:
                screen("cart screen", .476, .268, d, node((0, 1.3, -.0675), 0, -10, stand), (0, .008, .0309))
            elif i == 4:
                screen("laptop screen", .286, .179, d, node((0, 0, 0), 0, -20, P["laptop_lid"]), (0, .112, .0012))
                screen("phone screen", .066, .141, d, node((.19, .825, .05), 0, -25, stand), (0, 0, .0049))
    return show, screens, small


def room_player(k, show, screens, small, src):
    S = K.S

    def pose(n):
        s = n / FPS
        # Every device moves once, as the camera comes to it, and stays so while the camera leaves.
        f = clamp((s - PLAY - .1) * 30, 0, 80) if s > FULL0 / FPS else 0
        S.frame_set(int(f), subframe=f - int(f))
        full = room_pose(k, s)
        for i in show:
            pic = light_image(i, 0 if i > k else 999 if i < k else n, src)
            for m in (screens[i], small.get(i)):
                if not m:
                    continue
                N = m.node_tree.nodes
                if not pic and i == k:
                    raise SystemExit(f"story picture missing for product {i}, picture {n}: render the stories first")
                if pic:
                    old = N["PIC"].image
                    N["PIC"].image = bpy.data.images.load(str(pic), check_existing=True)
                    if old and old != N["PIC"].image and not old.users:
                        bpy.data.images.remove(old)
                N["LIGHT"].inputs["Strength"].default_value = 1 if i <= k else .8
                N["GLASS"].inputs[1].default_value = .3 * (1 - ss(.55, .98, full))
        if s < IN and k:      # while leaving, the last device is still open
            S.frame_set(80)
    return pose


# ---------------------------------------------------------------- pictures
def save(out, name, light, alpha=False):
    r = bpy.data.images["Render Result"]
    st = K.S.render.image_settings
    if light:
        (out / "light").mkdir(exist_ok=True)
        st.file_format, st.color_mode, st.color_depth, st.exr_codec = "OPEN_EXR", "RGB", "16", "DWAA"
        r.save_render(str(out / "light" / f"{name}.exr"), scene=K.S)
    st.file_format, st.color_mode, st.color_depth, st.compression = "PNG", "RGBA" if alpha else "RGB", "8", 20
    tmp = out / f"{name}.part.png"
    r.save_render(str(tmp), scene=K.S)
    tmp.replace(out / f"{name}.png")


def main():
    what, ks, out, times, w, h, samples = sys.argv[sys.argv.index("--") + 1:][:7]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    colours()
    for k in map(int, ks.split(",")):
        if times == "all":
            want = range(N0, FULL1 + 1) if what in ("story", "bare") else [*range(FULL0), *range(FULL1 + 1, PER)]
        else:
            want = [int(v) for v in times.split(",")]
        want = [n for n in want if not (out / f"f_{k * PER + n:05}.png").exists()]
        if not want:
            continue
        a = time.time()
        pose = build_story(k, what == "bare") if what in ("story", "bare") else room_player(k, *build_room([k]), out)
        K.setup(int(w), int(h), int(samples))
        K.S.render.film_transparent = what == "bare"
        print(f"BUILT {what} {k} in {time.time() - a:.0f} s, {len(want)} pictures", flush=True)
        for n in want:
            a = time.time()
            pose(n)
            bpy.ops.render.render()
            save(out, f"f_{k * PER + n:05}", what == "story", what == "bare")
            print(f"PICTURE {k} {n} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
