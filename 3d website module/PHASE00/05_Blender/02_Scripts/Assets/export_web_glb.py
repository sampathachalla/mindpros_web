"""Export the render-visible contents of a .blend as one web GLB.

The .blend is opened read-only and never saved. Modifiers are applied, text
and curves are converted by the exporter, images are written as WebP, and
the scene camera and lights are included so the browser can match the
Blender framing. Area lights (not in glTF) are exported as wide spot lights.

Usage:
  blender -b <file.blend> --python export_web_glb.py -- --out <model.glb>
          [--camera CAM_MASTER] [--no-lights]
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
    return p.parse_args(argv)


def main():
    args = parse_args()
    scene = bpy.context.scene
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
        "blender": bpy.app.version_string,
    }))


main()
