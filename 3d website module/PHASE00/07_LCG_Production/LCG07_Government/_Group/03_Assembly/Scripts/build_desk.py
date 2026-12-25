"""LCG07 ending: the approved desk's webcam and the dark main monitor it stands on, in the portrait monitor's frame. The master is only read. No render.
blender -b --factory-startup --python-exit-code 3 -P build_desk.py -- OUT.glb"""
import sys

import bpy
from mathutils import Matrix, Vector

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend", load_ui=False)
O = bpy.data.objects
sc = O["AST_007_Screen"]
c = sum((sc.matrix_world @ Vector(v) for v in sc.bound_box), Vector()) / 8
local = Matrix.Rotation(-O["AST_007_Display_Government"].matrix_world.to_euler().z, 4, "Z") @ Matrix.Translation(-c)
dg, groups = bpy.context.evaluated_depsgraph_get(), {}
for o in list(O):
    if o.type not in {"MESH", "CURVE"} or o.hide_render or "cable" in o.name or not o.name.startswith(("AST_005_", "AST_008_")):
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(local @ o.matrix_world)
    m = me.materials[0].name if me.materials else "none"
    n = o.name.lower()
    k = "cam_indicator" if "indicator" in n else "cam_glass" if o.name.startswith("AST_008") and any(w in n for w in ("glass", "coating")) else \
        ("cam_" if o.name.startswith("AST_008") else "main_") + ("screen" if "Screen" in o.name else m)
    n = bpy.data.objects.new("w", me)
    bpy.context.scene.collection.objects.link(n)
    groups.setdefault(k, []).append(n)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
done = []
for k, objs in groups.items():
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = k
    objs[0].select_set(False)
    done.append(objs[0])
for o in done:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_draco_mesh_compression_enable=True)
for o in done:
    b = [o.matrix_world @ Vector(v) for v in o.bound_box]
    print("PART", o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), [round(min(v[i] for v in b), 3) for i in range(3)], [round(max(v[i] for v in b), 3) for i in range(3)])
