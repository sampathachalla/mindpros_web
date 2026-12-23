"""Phase 00: DGX Spark finish after 03_spark.webp (owner request, v048): finer mesh, dark deep slots, satin plates, cleaner metal.

Uses the shape code of phase00_spark_front.py; body, plates, scoops, names, anchors, ports and cables keep their shape and place.
LGT_Spark_Plate_Card and LGT_Spark_Side_Card are seen by the Spark only: they give the metal its change from dark to light.

blender -b <v047.blend> --factory-startup --python-exit-code 3 -P phase00_spark_finish.py -- --out <v048.blend>
An existing --out file is never overwritten.
"""
from pathlib import Path

SRC = (Path(__file__).resolve().parent / "phase00_spark_front.py").read_text(encoding="utf-8")


def part(start, end, *swaps):
    code = SRC[SRC.index(start) if start else 0:SRC.index(end)]
    for old, new in swaps:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    return compile(code, "spark_front:" + (start or "helpers")[:40], "exec")


# ---- values to tune
exec(part("", "ALU = (", ("PITCH, HOLE = 2.35, 0.87", "PITCH, HOLE = 1.62, 0.645")))
ALU = (0.60, 0.475, 0.295)
PLATE_W, SIDE_W = 1.10, 0.22
CARDS = (("LGT_Spark_Plate_Card", (0.035, -0.195, -0.058), (0.0, -0.075, 0.018), (0.30, 0.050), PLATE_W),       # name, place, aim (m from the asset), size, watts
         ("LGT_Spark_Side_Card", (-0.21, 0.36, -0.12), (-0.075, 0.0, 0.025), (0.10, 0.30), SIDE_W))

mat("MP_Spark_Shell", ALU, 0.36, 0.97, grain=0.10, scale=4200)
wire = mat("MP_Spark_Mesh", (0.30, 0.235, 0.145), 0.33, 0.96)
mat("MP_Spark_Plate", (0.60, 0.48, 0.305), 0.17, 0.97, grain=0.04, scale=4200)
mat("MP_Spark_Scoop", (0.011, 0.0075, 0.004), 0.80, 0.25, spec=0.08)
mat("MP_Spark_Engraving", (0.030, 0.023, 0.014), 0.5, 0.6)
dark = mat("MP_Spark_Dark", (0.0045, 0.0036, 0.0027), 0.6, spec=0.2)

exec(part("# ------------------------------------------------------------------ wire mesh", "# ------------------------------------------------------------------ handle plates",
          ("range(-31, 32)", "range(-46, 47)"), ("range(-40, 41)", "range(-58, 59)"),
          ("((None, 0.0), (0.55, 0.03), (0.18, 0.14), (0.0, 0.36), (0.0, 1.2))", "((None, 0.0), (0.50, 0.025), (0.14, 0.12), (0.0, 0.27), (0.0, 1.5))")))

for side in ("left", "right"):                               # the inside of the handle slots stays dark
    D.collections["LINK_Spark_Only"].objects.unlink(O["AST_004_spark_recess_" + side])

for n, off, aim, size, power in CARDS:
    li = D.lights.new(n, "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", size[0], size[1], power, (1.0, 0.965, 0.91)
    ob = O.new(n, li)
    for c in O["LGT_Key_Soft"].users_collection:
        c.objects.link(ob)
    ob.location = ROOT.matrix_world.translation + Vector(off)
    ob.rotation_euler = (Vector(off) - Vector(aim)).to_track_quat("Z", "Y").to_euler()
    ob.visible_camera = False
    ob.light_linking.receiver_collection = ob.light_linking.blocker_collection = D.collections["LINK_Spark_Only"]

print("SPARK cells", cells, "faces", len(O["AST_004_spark_grille"].data.polygons))
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
print("SPARK saved", a.out)