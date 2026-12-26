"""LCG07: the approved MindPROS wall sign (AST_014) laid flat for the empty plot. The master is only read; shapes and proportions are unchanged. No render.
blender -b --factory-startup --python-exit-code 3 -P build_logo.py -- OUT.glb
Centred on 0, standing on the ground, 12 m wide. Parts: logo_white, logo_blue, logo_silver, logo_glow (the lit plate edge behind each letter)."""
import math
import sys

import bpy
from mathutils import Matrix, Vector

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend", load_ui=False)
NAMES = {"MP_Sign_White_Acrylic": "logo_white", "MP_Sign_Blue": "logo_blue", "MP_Sign_Silver": "logo_silver", "MP_Sign_Edge_Glow": "logo_glow"}
dg, groups, pts = bpy.context.evaluated_depsgraph_get(), {}, []
for o in list(bpy.data.objects):
    if o.name.startswith("AST_014_Sign_") and o.type in {"MESH", "CURVE"}:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(Matrix.Rotation(-math.pi / 2, 4, "X") @ o.matrix_world)     # its front looks up, its top points away from the visitor
        n = bpy.data.objects.new("w", me)
        bpy.context.scene.collection.objects.link(n)
        groups.setdefault(NAMES[me.materials[0].name], []).append(n)
        pts += [v.co.copy() for v in me.vertices]
lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
fit = Matrix.Scale(12 / (hi.x - lo.x), 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
done = []
for name, objs in groups.items():
    for o in objs:
        o.data.transform(fit)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    objs[0].select_set(False)
    done.append(objs[0])
for o in done:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_draco_mesh_compression_enable=True)
for o in done:
    c = [[round(f(v.co[i] for v in o.data.vertices), 2) for i in range(3)] for f in (min, max)]
    print("LOGO", o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), c)
