"""Phase 00: monitor frame, glass and picture after the owner's monitor reference (v041).

Silver outer edge, black border (thicker at the bottom, like the photo) and deep black glossy glass with a brighter picture.
Only materials change: housing, screens, sockets, anchors and arms keep their shape and place. No third-party brand marks.

blender -b <v040.blend> --factory-startup --python-exit-code 3 -P phase00_monitor_look.py -- --out <v041.blend>
        [--landscape <16:9 picture>] [--portrait <9:16 picture>]      new pictures; the current ones stay without them
An existing --out file is never overwritten.
"""
import argparse
import sys
from pathlib import Path

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--landscape")
ap.add_argument("--portrait")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if Path(a.out).exists():
    sys.exit(f"ERROR refusing to overwrite {a.out}")
M = bpy.data.materials

# ---- values to tune
W, H = 700.0, 394.0                                        # screen size in mm
BLACK = {"side": 2.2, "top": 0.8, "bottom": 5.0}           # black border inside the screen edge, mm (the frame adds 5 mm)
POWER, SATURATION, CONTRAST = 2.1, 1.12, 1.12
GLASS_ROUGH, GLASS_SPEC = 0.07, 0.28


def principled(name, **v):
    p = next(n for n in M[name].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    for k, x in v.items():
        p[k.replace("_", " ")].default_value = x


principled("MP_Display_Edge_Light", Base_Color=(0.36, 0.365, 0.375, 1), Metallic=1.0, Roughness=0.32)
principled("MP_Display_Bezel_Black", Base_Color=(0.0012, 0.0012, 0.0014, 1), Roughness=0.10)
M["MP_Display_Bezel_Black"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = GLASS_SPEC

for name, new in (("MP_Screen_Products", a.landscape), ("MP_Screen_Government", a.portrait)):
    nt = M[name].node_tree
    tex = nt.nodes["MP_Screen_Content"]
    if new:
        img = bpy.data.images.load(str(Path(new).resolve()))
        img.filepath = bpy.path.relpath(img.filepath)
        tex.image = img
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    N = lambda t, **kw: [n := nt.nodes.new(t), [setattr(n, k, v) for k, v in kw.items()]][0]
    p.inputs["Base Color"].default_value = (0.0012, 0.0012, 0.0014, 1)
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = GLASS_ROUGH, GLASS_SPEC
    # border mask in the panel's own coordinates, so it turns with the portrait monitor
    uv, xyz = N("ShaderNodeUVMap", uv_map="UV_Panel"), N("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], xyz.inputs[0])
    mask = None
    for axis, op, lim in (("X", "GREATER_THAN", BLACK["side"] / W), ("X", "LESS_THAN", 1 - BLACK["side"] / W), ("Y", "GREATER_THAN", BLACK["bottom"] / H), ("Y", "LESS_THAN", 1 - BLACK["top"] / H)):
        t = N("ShaderNodeMath", operation=op)
        nt.links.new(xyz.outputs[axis], t.inputs[0])
        t.inputs[1].default_value = lim
        if mask:
            m = N("ShaderNodeMath", operation="MULTIPLY")
            nt.links.new(mask.outputs[0], m.inputs[0])
            nt.links.new(t.outputs[0], m.inputs[1])
            t = m
        mask = t
    power = N("ShaderNodeMath", operation="MULTIPLY")
    power.inputs[1].default_value = POWER
    nt.links.new(mask.outputs[0], power.inputs[0])
    nt.links.new(power.outputs[0], p.inputs["Emission Strength"])
    hue, gam = N("ShaderNodeHueSaturation"), N("ShaderNodeGamma")
    hue.inputs["Saturation"].default_value, gam.inputs["Gamma"].default_value = SATURATION, CONTRAST
    nt.links.new(tex.outputs["Color"], gam.inputs["Color"])
    nt.links.new(gam.outputs[0], hue.inputs["Color"])
    nt.links.new(hue.outputs[0], p.inputs["Emission Color"])
    print("MONITOR", name, tex.image.name, tuple(tex.image.size))

bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)