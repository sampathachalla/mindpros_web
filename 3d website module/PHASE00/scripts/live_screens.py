"""Phase 00: monitors for live website content.

turn_off(): the camera sees dark glass with its reflections, while the screens still light the desk.
corners(): where each picture area lies on the rendered frame (0 to 1, from the top left), in the
order top left, top right, bottom right, bottom left of the content. Used by push_in.py and fly_to.py.
"""
import json
import os

import bpy
from bpy_extras.object_utils import world_to_camera_view

SCREENS = {"main": ("AST_005_Screen", "MP_Screen_Products"), "left": ("AST_007_Screen", "MP_Screen_Government")}
BORDER = 0.0025  # m, black edge around the picture area
PC = "AST_002_Corner_Screen"  # the PC's own screen: the picture fills it to the edge, and it stays lit in the renders


def turn_off():
    for _object, name in SCREENS.values():
        nt = bpy.data.materials[name].node_tree
        sock = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        path, inv, mul = (nt.nodes.new("ShaderNode" + k) for k in ("LightPath", "Math", "Math"))
        inv.operation, inv.inputs[0].default_value, mul.operation = "SUBTRACT", 1.0, "MULTIPLY"
        nt.links.new(path.outputs["Is Camera Ray"], inv.inputs[1])
        nt.links.new(sock.links[0].from_socket, mul.inputs[0])
        nt.links.new(inv.outputs[0], mul.inputs[1])
        nt.links.new(mul.outputs[0], sock)


def _area(name, layer="UV_Content", border=BORDER):
    """World corners of the picture area, in the reading order of the content."""
    ob = bpy.data.objects[name]
    uv = ob.data.uv_layers[layer].data
    at = {(round(uv[i].uv.x), round(uv[i].uv.y)): ob.matrix_world @ ob.data.vertices[ob.data.loops[i].vertex_index].co for i in range(4)}
    tl, tr, br, bl = at[0, 1], at[1, 1], at[1, 0], at[0, 0]
    x, y = (tr - tl).normalized() * border, (bl - tl).normalized() * border
    return [tl + x + y, tr - x + y, br - x - y, bl + x - y]


def corners(scene, cam):
    """{screen: [x, y, ...]} for the current pose; a screen (partly) behind the camera is left out."""
    out = {}
    areas = {key: _area(name) for key, (name, _material) in SCREENS.items()}
    areas["pc"] = _area(PC, "UV_Screen", 0)
    for key, area in areas.items():
        q = [world_to_camera_view(scene, cam, p) for p in area]
        if min(v.z for v in q) > 0.02:
            out[key] = [round(c, 5) for v in q for c in (v.x, 1 - v.y)]
    return out


def save(path, frames):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(frames, fh, separators=(",", ":"))