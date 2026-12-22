"""Phase 00.12 (pre-validation correction): remove the last absolute external dependency.

The sign tagline (AST_014_Sign_Tagline) was a live text object using C:/Windows/Fonts/GOTHICB.TTF, an absolute
system path. It is converted to curve outlines in place (same name, transform, material, extrusion and bevel), the
text is kept as a property, and the unused font datablock is dropped. A CAM_MASTER Workbench render before/after
confirms the picture is unchanged.

blender -b --factory-startup --python phase00_finalize.py -- --stage 12 --base <v021.blend> --out <vNNN.blend>
        --previews <dir> --report <json>
"""
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase00_devices as dev  # noqa: E402


def _still(scene, path):
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "MATERIAL"
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 960, 540, 100
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path))
    px = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]
    bpy.data.images.remove(im)
    return px


def stage_12(a, scene, check, rep):
    tmp = Path(tempfile.mkdtemp())
    before = _still(scene, tmp / "before.png")
    ob = bpy.data.objects["AST_014_Sign_Tagline"]
    font = ob.data.font
    info = {"text": ob.data.body, "font": font.name, "font_path": font.filepath}
    mats = [s.material.name for s in ob.material_slots]
    mw = ob.matrix_world.copy()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="CURVE")
    ob = bpy.data.objects["AST_014_Sign_Tagline"]
    ob["mp_text"], ob["mp_font"] = info["text"], f"{info['font']} (converted to outlines in P00.12; no font file needed)"
    if font.users == 0:
        bpy.data.fonts.remove(font)
    after = _still(scene, tmp / "after.png")
    shutil.rmtree(tmp, ignore_errors=True)
    frac = float((np.abs(before - after).max(axis=1) > 0.02).mean())
    check("tagline converted to curve outlines (same name, transform, materials)", ob.type == "CURVE" and
          [s.material.name for s in ob.material_slots] == mats and all(abs(x - y) < 1e-7 for r1, r2 in zip(ob.matrix_world, mw) for x, y in zip(r1, r2)),
          {"type": ob.type, "text": info["text"]})
    check("no external font remains (only the built-in font)", all(f.filepath == "<builtin>" for f in bpy.data.fonts),
          [(f.name, f.filepath) for f in bpy.data.fonts])
    check("CAM_MASTER picture unchanged by the conversion (< 0.05 % pixels differ)", frac < 0.0005, round(100 * frac, 4))
    rep["measures"] = {"converted": info}
    rep["anchor_names"] = ["CAM_MASTER", "AST_014_Sign_Tagline"]

    def views(shot, vcam, hide):
        return None
    return views


dev.STAGES["12"] = ("P00-12", stage_12)

if __name__ == "__main__":
    dev.main()
