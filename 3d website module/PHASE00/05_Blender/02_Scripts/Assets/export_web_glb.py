"""Export the render-visible contents of a .blend as one web GLB.

The .blend is opened read-only and never saved. Modifiers are applied, text
and curves are converted by the exporter, images are written as WebP, and
the scene camera and lights are included so the browser can match the
Blender framing. Area lights (not in glTF) are exported as wide spot lights.

Usage:
  blender -b <file.blend> --python export_web_glb.py -- --out <model.glb>
          [--camera CAM_MASTER] [--no-lights] [--heavy 2500 --keep 0.35] [--draco]
--heavy simplifies only meshes above that many triangles, to the share in --keep. --draco
compresses the geometry; the page must then load it with the Draco decoder.
--look is a JSON file with web values for lights and materials: glTF has no mixed shaders, painted glow
or light linking, so those need plain values. Everything is changed in memory only.
Prints a single line  EXPORT_JSON={...}  with what was exported.
"""
import argparse
import json
import os
import sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--camera", default=None, help="camera to keep; others are dropped")
    p.add_argument("--no-lights", action="store_true")
    p.add_argument("--heavy", type=int, default=0)
    p.add_argument("--keep", type=float, default=0.35)
    p.add_argument("--exact", default="", help="comma list of name parts that --heavy leaves alone")
    p.add_argument("--draco", action="store_true")
    p.add_argument("--look", default=None)
    return p.parse_args(argv)


def web_look(path):
    """Plain material and light values that glTF can carry (never saved)."""
    with open(path, encoding="utf-8-sig") as fh:
        look = json.load(fh)
    for name, energy in look.get("lights", {}).items():
        light = bpy.data.objects[name]
        light.hide_render = energy == 0
        light.data.energy = energy
    given = look.get("materials", {})
    for mat in bpy.data.materials:
        if not mat.node_tree or mat.library and mat.name not in given:
            continue
        tree = mat.node_tree
        out = next((n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if out is None or not out.inputs[0].links:
            continue
        shader = out.inputs[0].links[0].from_node
        if shader.type != "BSDF_PRINCIPLED":
            if mat.name not in given:
                print("WARNING no web values for", mat.name)
                continue
            shader = tree.nodes.new("ShaderNodeBsdfPrincipled")
            tree.links.new(shader.outputs[0], out.inputs[0])
        for key in ("Roughness", "Emission Strength", "Base Color"):
            sock = shader.inputs[key]
            if sock.is_linked and sock.links[0].from_node.type in {"MAP_RANGE", "MATH", "GAMMA"}:
                node = sock.links[0].from_node
                if node.type == "MAP_RANGE":  # middle of the painted range
                    lo, hi = node.inputs["To Min"].default_value, node.inputs["To Max"].default_value
                    sock.default_value = (lo + hi) / 2
                tree.links.remove(sock.links[0])
        for key, value in given.get(mat.name, {}).items():
            sock = shader.inputs[key]
            for link in list(sock.links):
                tree.links.remove(link)
            sock.default_value = (*value, 1) if isinstance(value, list) else value
            if key == "Alpha":
                mat.surface_render_method = "BLENDED"


def main():
    args = parse_args()
    scene = bpy.context.scene
    if args.look:
        web_look(args.look)
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)

    if args.camera:
        cam = bpy.data.objects.get(args.camera)
        if cam is None or cam.type != "CAMERA":
            raise SystemExit(f"camera not found: {args.camera}")
        scene.camera = cam

    # glTF has no area lights, so they would be dropped. Convert them, in
    # memory only, to spot lights with the same position, aim, colour and
    # power, so the browser gets the scene's real light layout.
    converted = []
    if not args.no_lights:
        for light in {o.data for o in scene.objects if o.type == "LIGHT" and not o.hide_render}:
            if light.type == "AREA":
                name = light.name
                light.type = "SPOT"
                spot = bpy.data.lights[name]  # re-fetch: the old reference keeps the AreaLight type
                spot.spot_size = 2.6  # ~150 degrees: an area light lights a wide cone
                spot.spot_blend = 1.0
                converted.append(name)

    # Select exactly what renders: visible in the view layer and not hidden
    # from render. Other cameras are left out so the browser gets one view.
    bpy.ops.object.select_all(action="DESELECT")
    view_layer = bpy.context.view_layer
    selected = []
    for obj in scene.objects:
        if obj.hide_render or not obj.visible_get(view_layer=view_layer):
            continue
        if obj.type == "CAMERA" and obj != scene.camera:
            continue
        if obj.type == "LIGHT" and args.no_lights:
            continue
        obj.select_set(True)
        selected.append(obj)

    # Lighter copies for the web, in memory only: heavy meshes keep their
    # outline and lose triangles. Small meshes are left exactly as they are.
    simplified = 0
    if args.heavy:
        dg = bpy.context.evaluated_depsgraph_get()
        for obj in selected:
            if obj.type != "MESH" or any(k and k in obj.name for k in args.exact.split(",")):
                continue
            tris = sum(len(p.vertices) - 2 for p in obj.evaluated_get(dg).data.polygons)
            if tris > args.heavy:
                mod = obj.modifiers.new("Web", "DECIMATE")
                mod.ratio = max(args.keep, args.heavy / tris * args.keep)
                edge = obj.modifiers.new("WebEdges", "EDGE_SPLIT")  # simplifying drops hard edges: put them back
                edge.split_angle = 0.6
                obj.modifiers.new("WebNormals", "WEIGHTED_NORMAL").keep_sharp = True
                simplified += 1

    bpy.ops.export_scene.gltf(
        filepath=out,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_cameras=True,
        export_lights=not args.no_lights,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_animations=False,
        export_extras=False,
        export_draco_mesh_compression_enable=args.draco,  # not Meshopt: in Blender 5.3 it spoiled the normals of flat parts
        export_draco_position_quantization=16,
        export_draco_normal_quantization=12,
    )

    counts = {}
    for obj in selected:
        counts[obj.type] = counts.get(obj.type, 0) + 1
    print("EXPORT_JSON=" + json.dumps({
        "out": out,
        "bytes": os.path.getsize(out),
        "source": bpy.data.filepath,
        "camera": scene.camera.name if scene.camera else None,
        "lights": not args.no_lights,
        "area_lights_as_spot": converted,
        "objects": counts,
        "simplified": simplified,
        "draco": args.draco,
        "blender": bpy.app.version_string,
    }))


main()
