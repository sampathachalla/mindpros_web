"""Describe everything about one frame of the open scene, so the next scene can be checked against it."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "utilities"))
from blend_ops import fcurves_of, node_tree_data, plain, simple_props


def capture(frame):
    scene = bpy.context.scene
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera.evaluated_get(graph)
    eye, ahead = camera.matrix_world.translation, -camera.matrix_world.to_3x3().col[2]
    dof = camera.data.dof
    focus = dof.focus_object.evaluated_get(graph).matrix_world.translation if dof.focus_object else None
    result = {
        "frame": frame,
        "camera": {
            "name": camera.name, "position_cm": plain(eye), "rotation_quaternion": plain(camera.matrix_world.to_quaternion()),
            "lens_mm": plain(camera.data.lens), "sensor_mm": plain(camera.data.sensor_width), "use_dof": dof.use_dof,
            "fstop": plain(dof.aperture_fstop), "focus_object": dof.focus_object.name if dof.focus_object else None,
            "focus_distance_cm": plain((focus - eye).dot(ahead) if focus else dof.focus_distance),
        },
        "objects": {}, "lights": {}, "materials": {}, "signals": {}, "curves": {},
        "world": node_tree_data(scene.world.node_tree) if scene.world else None,
        "view": simple_props(scene.view_settings),
    }
    for ob in bpy.data.objects:
        state = ob.evaluated_get(graph)
        result["objects"][ob.name] = {
            "type": ob.type, "parent": ob.parent.name if ob.parent else None,
            "matrix_world": [plain(row) for row in state.matrix_world],
            "hide_render": ob.hide_render, "hide_viewport": ob.hide_viewport, "hidden_in_view": ob.hide_get(),
            "collections": sorted(c.name for c in ob.users_collection),
        }
        if ob.type == "LIGHT":
            result["lights"][ob.name] = simple_props(state.data)
        values = {k: plain(state[k]) for k in ob.keys() if isinstance(state[k], (int, float))}
        if values:
            result["signals"][ob.name] = values
    for mat in bpy.data.materials:
        result["materials"][mat.name] = {"settings": simple_props(mat), "nodes": node_tree_data(mat.node_tree)}
    for action in bpy.data.actions:
        result["curves"][action.name] = [
            {"path": c.data_path, "index": c.array_index, "value": plain(c.evaluate(frame)), "extrapolation": c.extrapolation,
             "keys": [[plain(k.co), k.interpolation, plain(k.handle_left), plain(k.handle_right)] for k in c.keyframe_points]}
            for c in fcurves_of(action)]
    return result
