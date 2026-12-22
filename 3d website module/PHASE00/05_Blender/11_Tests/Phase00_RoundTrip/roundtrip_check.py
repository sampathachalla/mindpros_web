"""Phase 00.01 round trip: import a Sculta GLB into an isolated (factory) Blender scene and verify
dimensions, axes, hierarchy/child transforms and material assignment; render one Workbench still;
save, reopen and re-check. Writes a JSON report. Test objects never touch the production scene.

blender -b --factory-startup --python roundtrip_check.py -- <in.glb> <out_dir>
"""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = Path(argv[0]), Path(argv[1])
OUT.mkdir(parents=True, exist_ok=True)

EXPECT = {  # metres, from the Sculta source (mm): body 100x60x20 on z=0, child r8 h10 at (30,15) on top
    "body_dims": (0.100, 0.060, 0.020),
    "child_center_xy": (0.030, 0.015),
    "child_z_range": (0.020, 0.030),
    "materials": {"rt_body": "RT_Body", "rt_child": "RT_Child"},
}
TOL = 0.0005  # 0.5 mm


def world_bbox(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def inspect():
    res = {"objects": {}}
    for ob in bpy.context.scene.objects:
        e = {"type": ob.type, "parent": ob.parent.name if ob.parent else None,
             "location": [round(v, 5) for v in ob.location],
             "world_location": [round(v, 5) for v in ob.matrix_world.translation]}
        if ob.type == "MESH":
            lo, hi = world_bbox(ob)
            e["bbox_min"] = [round(v, 5) for v in lo]
            e["bbox_max"] = [round(v, 5) for v in hi]
            e["dims"] = [round(h - l, 5) for l, h in zip(lo, hi)]
            e["materials"] = [s.material.name if s.material else None for s in ob.material_slots]
            e["polys"] = len(ob.data.polygons)
        res["objects"][ob.name] = e
    return res


def find(objs, key):
    for n, e in objs.items():
        if e["type"] == "MESH" and key in n:
            return n, e
    return None, None


def checks(objs):
    out = []
    bn, b = find(objs, "rt_body")
    cn, c = find(objs, "rt_child")
    out.append(("body and child imported", bool(b and c), f"{bn}, {cn}"))
    if not (b and c):
        return out
    ok = all(abs(d - x) < TOL for d, x in zip(b["dims"], EXPECT["body_dims"]))
    out.append(("body dims 100x60x20 mm (X long, Z up)", ok, b["dims"]))
    out.append(("body sits on Z=0", abs(b["bbox_min"][2]) < TOL, b["bbox_min"][2]))
    cx = (c["bbox_min"][0] + c["bbox_max"][0]) / 2
    cy = (c["bbox_min"][1] + c["bbox_max"][1]) / 2
    ok = abs(cx - 0.030) < TOL and abs(cy - 0.015) < TOL
    out.append(("child off-centre at +X 30 mm, +Y 15 mm", ok, [round(cx, 5), round(cy, 5)]))
    ok = abs(c["bbox_min"][2] - 0.020) < TOL and abs(c["bbox_max"][2] - 0.030) < TOL
    out.append(("child Z range 20-30 mm (on top)", ok, [c["bbox_min"][2], c["bbox_max"][2]]))
    out.append(("child keeps a parent in hierarchy", c["parent"] is not None, c["parent"]))
    out.append(("body material RT_Body", "RT_Body" in (b["materials"] or []), b["materials"]))
    out.append(("child material RT_Child", "RT_Child" in (c["materials"] or []), c["materials"]))
    return out


scene = bpy.context.scene
for ob in list(scene.objects):          # isolated test scene: empty the factory startup scene
    bpy.data.objects.remove(ob, do_unlink=True)
scene.render.fps = 30                    # project rule: fps before glTF import
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
bpy.ops.import_scene.gltf(filepath=str(GLB))

first = inspect()
c1 = checks(first["objects"])

# low-cost still: Workbench, 480x270, own camera framed on the test object
cam = bpy.data.objects.new("RT_CAM", bpy.data.cameras.new("RT_CAM"))
scene.collection.objects.link(cam)
cam.location = (0.16, -0.20, 0.14)
d = Vector((0.0, 0.0, 0.012)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.color_type = "MATERIAL"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 480, 270, 100
scene.render.filepath = str(OUT / "rt_blender_workbench.png")
bpy.ops.render.render(write_still=True)

blend = OUT / "rt_test_scene.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend), check_existing=False)
bpy.ops.wm.open_mainfile(filepath=str(blend))
second = inspect()
c2 = checks(second["objects"])

report = {
    "glb": str(GLB), "blender": bpy.app.version_string, "fps": bpy.context.scene.render.fps,
    "import": first, "checks_after_import": [{"check": a, "pass": bool(p), "value": v} for a, p, v in c1],
    "checks_after_reopen": [{"check": a, "pass": bool(p), "value": v} for a, p, v in c2],
    "still": str(OUT / "rt_blender_workbench.png"), "blend": str(blend),
}
report["all_pass"] = all(x["pass"] for x in report["checks_after_import"] + report["checks_after_reopen"])
(OUT / "roundtrip_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
for x in report["checks_after_import"]:
    print("RT", "PASS" if x["pass"] else "FAIL", x["check"], x["value"])
print("RT reopen:", "PASS" if all(x["pass"] for x in report["checks_after_reopen"]) else "FAIL")
print("RT ALL", "PASS" if report["all_pass"] else "FAIL")
