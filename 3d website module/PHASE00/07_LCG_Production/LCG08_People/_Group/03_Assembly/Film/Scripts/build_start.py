"""The approved webcam and the monitor under it, alone in a small file, so that shot 00 does not load the whole desk. The master is only read.
blender -b --factory-startup --python-exit-code 3 -P build_start.py -- OUT.blend     (refuses an existing file)"""
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if out.exists():
    sys.exit(f"ERROR refusing to overwrite {out}")
bpy.ops.wm.open_mainfile(filepath=r"F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend", load_ui=False)
dg = bpy.context.evaluated_depsgraph_get()
keep = []
for o in list(bpy.data.objects):
    if o.type in ("MESH", "CURVE") and not o.hide_render and o.name.startswith(("AST_005_", "AST_008_")) and "cable" not in o.name:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        keep.append((o.name, me, o.matrix_world.copy()))
new = set()
for n, me, w in keep:
    bpy.data.objects[n].name = "old_" + n
    c = bpy.data.objects.new(n, me)
    c.matrix_world = w
    new.add(c)
out.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(out), new, path_remap="ABSOLUTE", compress=True)
print("SAVED", out, len(new), "objects", round(out.stat().st_size / 1e6, 2), "MB")
for i in {n.image for _, me, _ in keep for m in me.materials if m and m.node_tree for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}:
    print("IMAGE", i.name, tuple(i.size), i.filepath)
