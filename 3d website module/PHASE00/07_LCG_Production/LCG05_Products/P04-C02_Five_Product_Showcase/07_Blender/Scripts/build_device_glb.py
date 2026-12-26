"""LCG05 P04-C02 · turn a Sculta device GLB into the web GLB: materials, hinges, keyframes.

Run headless (no render):
  blender -b --factory-startup --python build_device_glb.py -- --device kiosk --version v001

Reads   03_Local_Assets/Sculta/P04C02_<device>_<version>.glb
Saves   03_Local_Assets/Blender/P04C02_<device>_<version>.blend
Exports 11_Exports/Web/<device>.glb   (meters, Y-up, one action per moving part)

Each device's motion lives in MOTION below: hinge position (meters, Blender Z-up) and
keyframes as (frame, angle in degrees). 30 fps is set before the import.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
FPS = 30

# Materials by Sculta part material name (draft values; React applies its own studio look).
MATS = {
    'MP_Alu': dict(color=(0.58, 0.61, 0.66), metallic=1.0, roughness=0.34),
    'MP_SpaceGrey': dict(color=(0.045, 0.05, 0.058), metallic=1.0, roughness=0.38),
    'MP_BlackGlass': dict(color=(0.002, 0.002, 0.003), metallic=0.0, roughness=0.05),
    'MP_Speaker': dict(color=(0.003, 0.003, 0.004), metallic=0.0, roughness=0.9),
    'MP_Screen': dict(color=(0.0, 0.0, 0.0), metallic=0.0, roughness=0.1),
    'MP_Glass_Flap': dict(color=(0.35, 0.45, 0.62), metallic=0.0, roughness=0.05, alpha=0.22),
    'MP_LED_Accent': dict(color=(1.0, 1.0, 1.0), metallic=0.0, roughness=0.5, emission=4.0),
    'MP_Stone': dict(color=(0.011, 0.014, 0.02), metallic=0.0, roughness=0.82),
    'MP_Powder': dict(color=(0.007, 0.008, 0.011), metallic=0.15, roughness=0.62),
    'MP_MedWhite': dict(color=(0.82, 0.84, 0.85), metallic=0.0, roughness=0.42),
    'MP_MedGrey': dict(color=(0.32, 0.34, 0.36), metallic=0.3, roughness=0.5),
    'MP_Rubber': dict(color=(0.01, 0.01, 0.012), metallic=0.0, roughness=0.85),
    'MP_LED_Status': dict(color=(0.3, 1.0, 0.5), metallic=0.0, roughness=0.5, emission=3.0),
    'MP_LED_Scan': dict(color=(1.0, 0.08, 0.05), metallic=0.0, roughness=0.3, emission=3.0),
    'MP_Badge': dict(color=(0.9, 0.9, 0.88), metallic=0.0, roughness=0.4),
    'MP_Lens': dict(color=(0.01, 0.012, 0.02), metallic=0.0, roughness=0.02),
    'MP_Oak': dict(color=(0.55, 0.38, 0.22), metallic=0.0, roughness=0.55),
    'MP_Cable_Blue': dict(color=(0.05, 0.25, 0.8), metallic=0.0, roughness=0.45),
    'MP_Cable_Yellow': dict(color=(0.9, 0.7, 0.05), metallic=0.0, roughness=0.45),
    'MP_Caddy': dict(color=(0.03, 0.033, 0.038), metallic=0.6, roughness=0.45),
    'MP_Keys': dict(color=(0.012, 0.012, 0.014), metallic=0.0, roughness=0.6),
    'MP_Pad': dict(color=(0.45, 0.47, 0.5), metallic=0.9, roughness=0.25),
    'MP_PhoneTi': dict(color=(0.35, 0.36, 0.38), metallic=1.0, roughness=0.3),
}

# Motion per device. Each entry: the part (plus children that move with it), the property
# ('rotation' in degrees about a hinge, or 'location' in millimetres from rest), the axis
# and (frame, value) keys at 30 fps. Bezier keys ease in and out.
_GATE = [(0, 0), (36, 0), (52, 90), (88, 90), (104, 0), (120, 0)]
MOTION = {
    # visitorPROS: the badge prints, the speed-gate wings swing open toward the exit, close. 4 s loop.
    'kiosk': {
        'gate_wing_a': dict(prop='rotation', hinge=(0.800, 0.150, 0.750), axis='Z', keys=_GATE),
        'gate_wing_b': dict(prop='rotation', hinge=(1.400, 0.150, 0.750), axis='Z', keys=[(f, -a) for f, a in _GATE]),
        'kiosk_badge': dict(prop='location', axis='Y', keys=[(0, 0), (12, 0), (30, -60), (100, -60), (112, 0), (120, 0)]),
    },
    # eHealthPROS: the medication drawer unlocks and slides out, then closes. 4 s loop.
    'cart': {
        'cart_drawer': dict(prop='location', axis='Y', children=['cart_drawer_led'],
                            keys=[(0, 0), (20, 0), (45, -160), (95, -160), (115, 0), (120, 0)]),
    },
    # eDataPROS: one 2U server slides out on its rails for service, then back. 5 s loop.
    'rack': {
        'rack_pull_chassis': dict(prop='location', axis='Y',
                                  children=['rack_pull_caddies', 'rack_pull_leds', 'rack_pull_handles', 'rack_pull_accent', 'rack_pull_rails'],
                                  keys=[(0, 0), (20, 0), (60, -450), (110, -450), (145, 0), (150, 0)]),
    },
    # eSchoolPROS: the laptop lid opens from closed (plays once and stays open).
    'desk': {
        'laptop_lid': dict(prop='rotation', hinge=(-0.150, 0.066, 0.759), axis='X', children=['laptop_glass', 'laptop_cam'],
                           keys=[(0, 110), (10, 110), (50, 0), (60, 0)]),
    },
}


def material(name):
    spec = MATS.get(name)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    if spec:
        bsdf.inputs['Base Color'].default_value = (*spec['color'], 1)
        bsdf.inputs['Metallic'].default_value = spec['metallic']
        bsdf.inputs['Roughness'].default_value = spec['roughness']
        if 'alpha' in spec:
            bsdf.inputs['Alpha'].default_value = spec['alpha']
            mat.surface_render_method = 'BLENDED'
        if 'emission' in spec:
            bsdf.inputs['Emission Color'].default_value = (*spec['color'], 1)
            bsdf.inputs['Emission Strength'].default_value = spec['emission']
    return mat


def set_origin(obj, point):
    """Move the object's origin to point (world), keeping the mesh where it is."""
    from mathutils import Matrix, Vector
    p = Vector(point)
    local = obj.matrix_world.inverted() @ p
    obj.data.transform(Matrix.Translation(-local))
    obj.matrix_world = obj.matrix_world @ Matrix.Translation(local)


def join_details(scene):
    """Detail parts named <part>__<detail> become extra surfaces of <part>, so they move with it."""
    hosts = {}
    for o in [o for o in scene.objects if '__' in o.name]:
        hosts.setdefault(o.name.split('__')[0], []).append(o)
    for host, extra in hosts.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in [scene.objects[host], *extra]:
            o.select_set(True)
        bpy.context.view_layer.objects.active = scene.objects[host]
        bpy.ops.object.join()


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--device', required=True)
    ap.add_argument('--version', default='v001')
    ap.add_argument('--folder', default='', help='subfolder of 11_Exports/Web for a new web version')
    args = ap.parse_args(argv)

    src = ROOT / '03_Local_Assets' / 'Sculta' / f'P04C02_{args.device}_{args.version}.glb'
    blend = ROOT / '03_Local_Assets' / 'Blender' / f'P04C02_{args.device}_{args.version}.blend'
    out = ROOT / '11_Exports' / 'Web' / args.folder / f'{args.device}.glb'
    out.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS  # before importing anything animated
    bpy.ops.import_scene.gltf(filepath=str(src))

    meshes = [o for o in scene.objects if o.type == 'MESH']
    # Sculta exports millimetres as meters? Normalise so the tallest part is in meters.
    height = max(max((o.matrix_world @ v.co).z for v in o.data.vertices) for o in meshes)
    if height > 20:  # millimetres came through as meters
        for o in scene.objects:
            if o.parent is None:
                o.scale = [s * 0.001 for s in o.scale]
        bpy.context.view_layer.update()

    # Flatten: apply transforms, drop empties from the import, one object per part.
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    for o in meshes:  # Sculta shares identical meshes between parts
        if o.data.users > 1:
            o.data = o.data.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in [o for o in scene.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)

    # Materials by name; smooth shading with sharp edges kept.
    for m in list(bpy.data.materials):  # imported copies; rebuilt below under the same names
        m.name = f'_import_{m.name}'
    cache = {}
    for o in meshes:
        old = o.data.materials[0].name.removeprefix('_import_').split('.')[0] if o.data.materials else 'MP_Alu'
        if old not in cache:
            cache[old] = material(old)
        o.data.materials.clear()
        o.data.materials.append(cache[old])
        o.data.name = o.name
        for poly in o.data.polygons:
            poly.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(35))

    join_details(scene)
    meshes = [o for o in scene.objects if o.type == 'MESH']
    # Hinges and keyframes.
    scene.frame_start, scene.frame_end = 0, 0
    for name, m in MOTION.get(args.device, {}).items():
        obj = scene.objects.get(name)
        if obj is None:
            raise SystemExit(f'missing part {name}')
        if 'hinge' in m:
            set_origin(obj, m['hinge'])
        obj.rotation_mode = 'XYZ'  # glTF imports use quaternions; key Euler angles
        bpy.context.view_layer.update()
        for child_name in m.get('children', []):
            child = scene.objects[child_name]
            child.parent = obj
            child.matrix_parent_inverse = obj.matrix_world.inverted()
        idx = 'XYZ'.index(m['axis'])
        rest = obj.location[idx]
        for frame, value in m['keys']:
            if m['prop'] == 'rotation':
                obj.rotation_euler[idx] = math.radians(value)
                obj.keyframe_insert('rotation_euler', index=idx, frame=frame)
            else:
                obj.location[idx] = rest + value / 1000
                obj.keyframe_insert('location', index=idx, frame=frame)
            scene.frame_end = max(scene.frame_end, frame)
        # Leave the rest pose at frame-0 values, so stopped clips show the closed state.
        scene.frame_set(0)
        obj.animation_data.action.name = f'{name}_swing'
        print(f'ANIM {name}: {m["prop"]} {m["axis"]}, {len(m["keys"])} keys, hinge {m.get("hinge")}')
    for m in [m for m in bpy.data.materials if m.name.startswith('_import_')]:
        bpy.data.materials.remove(m)

    for o in meshes:
        print(f'PART {o.name}: dims={tuple(round(d, 3) for d in o.dimensions)} loc={tuple(round(v, 3) for v in o.location)}')

    blend.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    bpy.ops.export_scene.gltf(
        filepath=str(out), export_format='GLB', export_yup=True, export_apply=True,
        export_animations=True, export_animation_mode='SCENE', export_force_sampling=True,
        export_frame_range=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
    )
    print(f'SAVED {blend}\nEXPORTED {out} ({out.stat().st_size // 1024} KB) frames {scene.frame_start}-{scene.frame_end}')


main()
