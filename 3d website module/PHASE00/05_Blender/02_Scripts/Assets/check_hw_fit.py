"""Puts the hardware together in the board frame and reports which parts of different assets cut into each other. Nothing is saved to the assets.

blender -b --factory-startup --python-exit-code 3 -P check_hw_fit.py -- --out DIR [--render] [--samples 64] [--cpu]
Board HW-002 v002, processor HW-001 v005, pump HW-008_pump, memory HW-004_closeup (two), cables HW-015_in_pc, card HW-003 internals v003, tubes HW-008 v005.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--render", action="store_true")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--cpu", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
from hw_kit import HW, MM, R, T, studio  # noqa: E402

S, O = bpy.context.scene, bpy.data.objects
CPU = (-13.0, 62.5)
TOWER = Matrix(((0, -1, 0, 82.0), (0, 0, 1, -211.5), (-1, 0, 0, 36.0), (0, 0, 0, 1)))      # PC tower frame (mm) to board frame (mm)
mm = lambda m: MM @ m @ MM.inverted()
SETS = {}


def bring(name, file, prefix, place, skip=()):
    with bpy.data.libraries.load(str(next(HW.glob(file))), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(prefix)]
    e = O.new("SET_" + name, None)
    S.collection.objects.link(e)
    got = []
    for o in dst.objects:
        S.collection.objects.link(o)
        if o.parent is None or o.parent not in dst.objects:
            o.parent, o.matrix_parent_inverse = e, Matrix()
        o.hide_render = o.hide_render or any(k in o.name for k in skip)
        if o.type in ("MESH", "CURVE") and not any(k in o.name for k in skip):
            got.append(o)
    e.matrix_world = mm(place)
    SETS[name] = got
    return e


bring("board", "HW-002_*/04_Blender/HW-002_v002.blend", "HW-002__", Matrix())
cpu = bring("processor", "HW-001_*/04_Blender/HW-001_v005.blend", "HW-001__", T(*CPU, 2.6))
pump = bring("pump", "HW-008_*/04_Blender/HW-008_pump_v001.blend", "HW-008_pump__", T(*CPU, 2.35))
for k, x in (("A2", 54.5), ("B2", 71.5)):
    bring("memory_" + k, "HW-004_*/04_Blender/HW-004_closeup_v001.blend", "HW-004_closeup__", T(x, 59.0) @ R(90, "Z"), ("__slot",))
bring("cables", "HW-015_*/04_Blender/HW-015_in_pc_v001.blend", "HW-015_in_pc__", TOWER)
bring("card", "HW-003_*/04_Blender/HW-003_internals_v003.blend", "HW-003I__", TOWER, ("__cut_",))
tubes = bring("tubes", "HW-008_*/04_Blender/HW-008_tubes_v005.blend", "HW-008T__", TOWER)


def trees():
    bpy.context.view_layer.update()
    dg, out = bpy.context.evaluated_depsgraph_get(), {}
    for n, obs in SETS.items():
        for o in obs:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            if me and len(me.polygons):
                out[n, o.name] = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
            e.to_mesh_clear()
    return out


def hits(tag, only=None):
    t, rep = trees(), {}
    keys = list(t)
    for i, p in enumerate(keys):
        for q in keys[i + 1:]:
            if p[0] != q[0] and (only is None or only in (p[0], q[0])):
                n = len(t[p].overlap(t[q]))
                if n:
                    rep[f"{p[0]}:{p[1].split('__')[1]} / {q[0]}:{q[1].split('__')[1]}"] = n
    print("FIT", tag, json.dumps(rep, indent=0).replace("\n", " "))
    return rep


lift = next(o for o in O if o.name.startswith("HW-008T__pump_lift"))
rest = lift.location.copy()
out = {}
lift.location = rest + Vector((-0.00235, 0, 0))                    # the hoses follow the pump, tower -x
out["closed"] = hits("closed")
pads = next(o for o in SETS["processor"] if "substrate" in o.name)
spring = next(o for o in SETS["board"] if o.name.endswith("__contacts") or "contacts" in o.name) if any("contacts" in o.name for o in SETS["board"]) else None
for mm_ in (18, 36):
    pump.location.z = (2.35 + mm_) / 1000
    lift.location = rest + Vector((-(2.35 + mm_) / 1000, 0, 0))
    out[f"pump_up_{mm_}"] = hits(f"pump_up_{mm_}", "tubes")
Path(a.out).mkdir(parents=True, exist_ok=True)
(Path(a.out) / "fit_report.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

if a.render:
    if not a.cpu:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == "OPTIX"
    studio(300, {"inside": ((-120, -330, 360), (0, 5, 10), 40, 16), "lifted": ((70, -170, 105), (-8, 60, 32), 46, 14), "plug": ((190, 75, 215), (58, -22, 88), 50, 12)}, floor=None)
    S.cycles.device = "CPU" if a.cpu else "GPU"
    S.cycles.samples = a.samples
    for view, up in (("inside", 0), ("plug", 0), ("lifted", 36)):
        pump.location.z = (2.35 + up) / 1000
        lift.location = rest + Vector((-(2.35 + up) / 1000, 0, 0))
        for o in SETS["card"]:
            o.hide_render = view != "plug"
        S.camera, S.render.filepath = O["CAM_" + view], f"{a.out}/fit_{view}.png"
        bpy.ops.render.render(write_still=True)
