"""Phase 00 look match, step 1: lighting and colour towards 00_master.webp (geometry, camera and screens untouched).

Darker room, weaker blue PC rim, white edge glow and light bloom on the sign, soft blue glow low on the wall.

blender -b <v022.blend> --factory-startup --python phase00_look_lighting.py -- --previews <dir> [--before] [--out <vNNN.blend>]
Without --out nothing is saved except the 960x540 stills. An existing --out file is never overwritten.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

LOOK = {
    "LGT_Key_Soft": (78.0, (1.0, 0.98, 0.96)),
    "LGT_Fill_Right": (8.0, (0.92, 0.95, 1.0)),
    "LGT_Rim_Blue_PC": (3.0, (0.2, 0.45, 1.0)),
    "LGT_Slat_Graze_L": (14.0, (0.95, 0.97, 1.0)),
    "LGT_Slat_Graze_R": (12.0, (0.95, 0.97, 1.0)),
    "LGT_Logo_Halo": (0.0, (0.85, 0.92, 1.0)),   # replaced by the letter-shaped edge glow
}
WALL_GLOW_W, WALL_GLOW_COLOR = 50.0, (0.30, 0.55, 1.0)
WALL_SOFT_W = 22.0
EDGE_M, EDGE_STRENGTH = 0.0011, 5.0
SIGN_EMISSION = {"MP_Sign_Silver": ((0.8, 0.85, 0.9), 0.3), "MP_Sign_White_Acrylic": ((1.0, 1.0, 1.0), 1.5), "MP_Sign_Blue": ((0.0, 0.24, 0.85), 0.6)}
SIGN_BLUE_BASE = (0.0, 0.12, 0.45)          # deeper base: AgX washes the original out
BLOOM = {"Threshold": 1.5, "Strength": 0.25, "Size": 0.35}

args = argparse.ArgumentParser()
args.add_argument("--previews", required=True)
args.add_argument("--out")
args.add_argument("--before", action="store_true")
a = args.parse_args(sys.argv[sys.argv.index("--") + 1:])
if a.out and Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")
scene, O, M = bpy.context.scene, bpy.data.objects, bpy.data.materials


def still(name):
    scene.camera = O["CAM_MASTER"]
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 960, 540, 100
    scene.eevee.taa_render_samples = 32
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(Path(a.previews) / name)
    bpy.ops.render.render(write_still=True)
    print("P still", scene.render.filepath)


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def edge_glow():
    mat = M.new("MP_Sign_Edge_Glow")
    mat.use_nodes = True
    b = principled(mat)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (0.82, 0.92, 1.0, 1)
    b.inputs["Emission Strength"].default_value = EDGE_STRENGTH
    made, skipped = [], []
    for ob in list(O["AST_014_Wall_Sign"].children_recursive):
        if ob.hide_render or ob.type not in ("CURVE", "FONT") or ob.name.endswith(("Rule", "Tagline")):
            if ob.type == "MESH":
                skipped.append(ob.name)
            continue
        g = ob.copy()
        g.data = ob.data.copy()
        g.name = g.data.name = ob.name + "_EdgeGlow"
        scale = ob.matrix_world.to_scale().x
        g.data.offset += EDGE_M / scale
        g.data.materials.clear()
        g.data.materials.append(mat)
        for c in ob.users_collection:
            c.objects.link(g)
        m = ob.matrix_world.copy()
        m.translation.y += 0.004          # sits behind the letter, in front of the wall
        g.matrix_world = m
        made.append(g.name)
    print("P edge glow", len(made), "skipped", skipped)


def wall_glow():
    L = bpy.data.lights.new("LGT_Wall_Glow_Blue", "AREA")
    L.energy, L.color, L.shape, L.size, L.size_y, L.specular_factor = WALL_GLOW_W, WALL_GLOW_COLOR, "RECTANGLE", 1.0, 0.08, 0.0
    ob = O.new(L.name, L)
    bpy.data.collections["LIGHTS_ACCENT"].objects.link(ob)
    ob.location = (0.05, 0.36, 0.79)
    ob.rotation_euler = Vector((0, 1, 0.35)).to_track_quat("-Z", "Y").to_euler()
    ob["mp_role"] = "soft blue glow low on the wall behind the monitors"


def keep_key_off_wall():
    c = bpy.data.collections.new("LINK_Key_Excludes_Wall")
    obs = [o for r in ("AST_015_Wall", "AST_014_Wall_Sign") for o in O[r].children_recursive if o.type in ("MESH", "CURVE", "FONT")]
    for o in obs:
        c.objects.link(o)
    for x in c.collection_objects:
        x.light_linking.link_state = "EXCLUDE"
    O["LGT_Key_Soft"].light_linking.receiver_collection = c
    # dim copy of the key that lights only the wall: keeps the slat edges readable in the dark room
    only = bpy.data.collections.new("LINK_Wall_Only")
    for o in O["AST_015_Wall"].children_recursive:
        if o.type == "MESH":
            only.objects.link(o)
    w = O["LGT_Key_Soft"].copy()
    w.data = w.data.copy()
    w.name = w.data.name = "LGT_Wall_Soft"
    w.data.energy, w.data.spread = WALL_SOFT_W, math.radians(120)
    w["mp_role"] = "dim soft light on the wall and slats only"
    bpy.data.collections["LIGHTS_KEY_FILL"].objects.link(w)
    w.light_linking.receiver_collection = only
    print("P key excludes", len(obs), "wall only", len(only.objects))


def bloom():
    t = bpy.data.node_groups.new("MP_Look_Bloom", "CompositorNodeTree")
    t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, out = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeGlare"), t.nodes.new("NodeGroupOutput")
    print("P glare inputs", [(s.name, getattr(s, "default_value", None)) for s in gl.inputs if s.name in ("Type", "Threshold", "Strength", "Size")])
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in BLOOM.items():
        gl.inputs[k].default_value = v
    t.links.new(rl.outputs["Image"], gl.inputs["Image"])
    t.links.new(gl.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = t
    scene.render.use_compositing = True


if a.before:
    still("look_before_v022.png")
for name, (watts, col) in LOOK.items():
    O[name].data.energy, O[name].data.color = watts, col
O["LGT_Logo_Halo"].hide_render = True
O["LGT_Fill_Right"].data.specular_factor = 0.0   # its reflection was the grey patch on the PC front glass
principled(M["MP_Sign_Blue"]).inputs["Base Color"].default_value = (*SIGN_BLUE_BASE, 1)
for name, (col, strength) in SIGN_EMISSION.items():
    b = principled(M[name])
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength
edge_glow()
wall_glow()
keep_key_off_wall()
bloom()
still("look_after_step1.png")
if a.out:
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    print("P saved", a.out)
