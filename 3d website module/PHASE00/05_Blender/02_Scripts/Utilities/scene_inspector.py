"""Compact scene report (no mesh data): settings, collections, cameras, lights, materials, object counts.

usage: blender -b FILE.blend --python scene_inspector.py -- [--objects NAME_SUBSTRING] [--out report.json]
Prints one 'MP_SCENE {json}' line. Use --objects to inspect only matching objects.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402


def inspect(filter_text=None):
    sc = bpy.context.scene
    objs = [o for o in sc.objects if not filter_text or filter_text in o.name]
    rep = {
        "file": bpy.data.filepath or None, "scene": sc.name, "engine": sc.render.engine,
        "fps": sc.render.fps, "frames": [sc.frame_start, sc.frame_end],
        "resolution": [sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
        "units": f"{sc.unit_settings.system}/{sc.unit_settings.length_unit} x{sc.unit_settings.scale_length}",
        "view_transform": sc.view_settings.view_transform, "camera": sc.camera.name if sc.camera else None,
        "object_types": dict(Counter(o.type for o in objs)), "object_count": len(objs),
        "collections": len(bpy.data.collections), "materials": len(bpy.data.materials),
        "images": len(bpy.data.images), "libraries": [lib.filepath for lib in bpy.data.libraries],
        "cameras": [{"name": o.name, "lens": o.data.lens, "dof": o.data.dof.use_dof,
                     "focus": o.data.dof.focus_distance, "loc": [round(v, 4) for v in o.matrix_world.translation]}
                    for o in objs if o.type == "CAMERA"],
        "lights": [{"name": o.name, "type": o.data.type, "energy": o.data.energy} for o in objs if o.type == "LIGHT"],
        "actions": [{"name": a.name, "range": list(a.frame_range)} for a in bpy.data.actions],
    }
    if filter_text:
        rep["objects"] = [{"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                           "collections": [c.name for c in o.users_collection],
                           "dimensions": [round(v, 5) for v in o.dimensions],
                           "materials": [s.material.name for s in o.material_slots if s.material]} for o in objs[:200]]
    return rep


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--objects")
    ap.add_argument("--out")
    a = ap.parse_args(pp.script_args())
    r = inspect(a.objects)
    if a.out:
        Path(a.out).write_text(json.dumps(r, indent=1), encoding="utf-8")
    print("MP_SCENE " + json.dumps(r))
