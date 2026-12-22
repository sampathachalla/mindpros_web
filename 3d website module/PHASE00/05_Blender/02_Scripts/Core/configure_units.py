"""Apply project units and timing (05_Blender/01_Configuration/units.json, blender_settings.json) to a scene."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402


def apply(scene):
    u = pp.blender_config("units")
    s = pp.blender_config("blender_settings")
    us = scene.unit_settings
    us.system = u["system"]
    us.scale_length = u["scale_length"]
    us.length_unit = u["length_unit"]
    us.mass_unit = u["mass_unit"]
    us.system_rotation = u["rotation"]
    scene.render.fps = s["fps"]
    scene.render.fps_base = 1.0
    scene.frame_start = s["frame_start"]
    return {"units": f"{us.system}/{us.length_unit} x{us.scale_length}", "fps": scene.render.fps}
