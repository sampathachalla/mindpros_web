"""Phase 00 v050: the light for the DGX Spark handle plates no longer reaches its wire mesh, so the mesh stays darker than the plates.

blender -b <v049.blend> --factory-startup --python-exit-code 3 -P phase00_spark_mesh_light.py -- --out <v050.blend>
An existing --out file is never overwritten.
"""
import argparse, os, sys
import bpy

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
if os.path.exists(a.out):
    sys.exit("output exists: " + a.out)
O, D = bpy.data.objects, bpy.data
WIRE = (0.21, 0.163, 0.098)

mesh = {"AST_004_spark_grille", "AST_004_spark_grille_back"}
for light, name in (("LGT_Spark_Plate_Card", "LINK_Spark_Plate_Card"), ("LGT_Spark_Front", "LINK_Spark_Front")):
    old, new = O[light].light_linking.receiver_collection, D.collections.new(name)
    for o in old.objects:
        if o.name not in mesh:
            new.objects.link(o)
    O[light].light_linking.receiver_collection = new
next(n for n in D.materials["MP_Spark_Mesh"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*WIRE, 1)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("SPARK saved", a.out)