"""Apply project-wide Blender settings to a scene: units/fps, color management, Cycles GPU, relative paths."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import configure_gpu, configure_units, project_paths as pp  # noqa: E402


def apply(scene=None, gpu=True):
    scene = scene or bpy.context.scene
    out = configure_units.apply(scene)
    cm = pp.blender_config("color_management")
    scene.display_settings.display_device = cm["display_device"]
    scene.view_settings.view_transform = cm["view_transform"]
    scene.view_settings.look = cm["look"]
    scene.view_settings.exposure = cm["exposure"]
    scene.view_settings.gamma = cm["gamma"]
    out["color"] = f"{cm['display_device']}/{cm['view_transform']}"
    if gpu:
        out["cycles_device"] = configure_gpu.apply(scene)
    if pp.blender_config("blender_settings").get("use_relative_paths"):
        bpy.context.preferences.filepaths.use_relative_paths = True
    return out
