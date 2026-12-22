"""Select the Cycles GPU device from 05_Blender/01_Configuration/gpu_settings.json (OPTIX, then fallbacks)."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402


def apply(scene):
    cfg = pp.blender_config("gpu_settings")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in [cfg["cycles_compute_device_type"], *cfg["fallback"]]:
        if kind == "CPU":
            break
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        used = []
        for dev in prefs.devices:
            dev.use = dev.type == kind
            if dev.use:
                used.append(dev.name)
        if used:
            scene.cycles.device = "GPU"
            return f"{kind}: {', '.join(used)}"
    scene.cycles.device = "CPU"
    return "CPU"
