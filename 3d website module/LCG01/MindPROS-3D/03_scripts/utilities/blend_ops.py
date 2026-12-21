"""Runs inside a background Blender process. Called by checkpoint.py, not by hand.

blender -b --factory-startup --python blend_ops.py -- inspect <blend> <out.json>
blender -b --factory-startup --python blend_ops.py -- pack <source.blend> <new.blend>
"""
import hashlib
import json
import os
import sys

import bpy


def open_blend(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    if os.path.normcase(os.path.abspath(bpy.data.filepath)) != os.path.normcase(os.path.abspath(path)):
        raise RuntimeError(f"Blender did not open {path}")


def plain(value):
    if isinstance(value, float):
        return round(value, 6)
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, bpy.types.ID):
        return value.name_full
    try:
        return [plain(v) for v in value]
    except TypeError:
        return type(value).__name__


def simple_props(struct):
    """Primitive RNA properties, used to notice edits between checkpoints."""
    skip = {"rna_type", "name_full", "session_uid", "users", "tag", "select", "is_evaluated"}
    result = {}
    for prop in struct.bl_rna.properties:
        if prop.identifier in skip or prop.type == "COLLECTION":
            continue
        if prop.type == "POINTER":
            value = getattr(struct, prop.identifier, None)
            if isinstance(value, bpy.types.ID):
                result[prop.identifier] = value.name_full
            continue
        try:
            result[prop.identifier] = plain(getattr(struct, prop.identifier))
        except Exception:
            continue
    return result


def node_tree_data(tree):
    if tree is None:
        return None
    return {
        "nodes": [
            [simple_props(n), [plain(getattr(s, "default_value", None)) for s in n.inputs]]
            for n in tree.nodes
        ],
        "links": [
            [l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier]
            for l in tree.links
        ],
    }


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()[:16]


def mesh_digest(mesh):
    coords = [0.0] * (len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", coords)
    loops = [0] * len(mesh.loops)
    mesh.loops.foreach_get("vertex_index", loops)
    return digest([[round(c, 6) for c in coords], loops, [m.name if m else None for m in mesh.materials]])


def fcurves_of(action):
    """Keyframe data for layered (slotted) and older actions."""
    curves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    curves.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        curves.extend(action.fcurves)
    return curves


def inventory():
    items = {}
    for ob in bpy.data.objects:
        data = ob.data
        items[f"object:{ob.name_full}"] = digest([
            simple_props(ob),
            [simple_props(m) for m in ob.modifiers],
            [simple_props(c) for c in ob.constraints],
            {k: plain(ob[k]) for k in ob.keys() if k != "cycles"},
            mesh_digest(data) if isinstance(data, bpy.types.Mesh) else (simple_props(data) if data else None),
        ])
    for mat in bpy.data.materials:
        items[f"material:{mat.name_full}"] = digest([simple_props(mat), node_tree_data(mat.node_tree)])
    for group in bpy.data.node_groups:
        items[f"node_group:{group.name_full}"] = digest(node_tree_data(group))
    for image in bpy.data.images:
        if image.type != "RENDER_RESULT":
            items[f"image:{image.name_full}"] = digest([image.filepath, list(image.size)])
    for action in bpy.data.actions:
        items[f"action:{action.name_full}"] = digest([
            [c.data_path, c.array_index, [[plain(k.co), k.interpolation] for k in c.keyframe_points]]
            for c in fcurves_of(action)
        ])
    return items


def animation_dependencies():
    found = []
    ids = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + list(bpy.data.materials)
    ids += list(bpy.data.worlds) + list(bpy.data.shape_keys) + list(bpy.data.scenes)
    ids += [m.node_tree for m in bpy.data.materials if m.node_tree]
    for item in ids:
        entry = {}
        anim = item.animation_data
        if anim:
            if anim.action:
                entry["action"] = anim.action.name_full
                entry["action_frames"] = plain(anim.action.frame_range)
            strips = [s.name for t in anim.nla_tracks for s in t.strips]
            if strips:
                entry["nla_strips"] = strips
            drivers = [{
                "property": d.data_path,
                "expression": d.driver.expression,
                "valid": d.driver.is_valid,
                "targets": [f"{t.id.name_full}:{t.data_path}" for v in d.driver.variables for t in v.targets if t.id],
            } for d in anim.drivers]
            if drivers:
                entry["drivers"] = drivers
        if isinstance(item, bpy.types.Object):
            if item.parent:
                entry["parent"] = item.parent.name_full
            targets = [f"{c.type}:{c.target.name_full}" for c in item.constraints if getattr(c, "target", None)]
            if targets:
                entry["constraints"] = targets
        if entry:
            found.append({"type": item.bl_rna.identifier, "name": item.name_full, **entry})
    return found


def continuity(scene):
    original = scene.frame_current
    view = scene.view_settings
    result = {
        "render": {
            "engine": scene.render.engine,
            "resolution": [scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage],
            "fps": scene.render.fps / scene.render.fps_base,
        },
        "units": {
            "system": scene.unit_settings.system,
            "scale_length": round(scene.unit_settings.scale_length, 6),
            "length_unit": scene.unit_settings.length_unit,
        },
        "color": {
            "display": scene.display_settings.display_device,
            "view_transform": view.view_transform,
            "look": view.look,
            "exposure": view.exposure,
            "gamma": view.gamma,
        },
        "world": [scene.world.name, digest(node_tree_data(scene.world.node_tree))] if scene.world else None,
        "frames": {},
    }
    for frame in (scene.frame_start, scene.frame_end):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        objects = {}
        for ob in scene.objects:
            if ob.type not in {"CAMERA", "LIGHT", "EMPTY", "ARMATURE"}:
                continue
            state = ob.evaluated_get(graph)
            record = {"type": ob.type, "matrix_world": [[round(v, 6) for v in row] for row in state.matrix_world]}
            if ob.type == "CAMERA":
                record["lens"] = round(state.data.lens, 4)
                record["fstop"] = round(state.data.dof.aperture_fstop, 4)
                record["dof"] = state.data.dof.use_dof
            elif ob.type == "LIGHT":
                record["energy"] = round(state.data.energy, 4)
                record["color"] = plain(state.data.color)
            custom = {k: plain(state[k]) for k in ob.keys() if k != "cycles"}
            if custom:
                record["properties"] = custom
            objects[ob.name_full] = record
        result["frames"][str(frame)] = {
            "active_camera": scene.camera.name_full if scene.camera else None,
            "objects": objects,
        }
    scene.frame_set(original)
    return result


def externals():
    """Every file the scene still needs on disk. Packed data is excluded."""
    stored = bpy.utils.blend_paths(absolute=False, packed=False, local=False)
    absolute = bpy.utils.blend_paths(absolute=True, packed=False, local=False)
    result = {}
    for raw, full in zip(stored, absolute):
        if raw and not raw.startswith("<"):
            result[os.path.normpath(full)] = raw
    return [{"path": full, "stored_as": raw, "relative": raw.startswith("//")} for full, raw in sorted(result.items())]


def inspect(path, out):
    open_blend(path)
    scene = bpy.context.scene
    issues = []
    for ob in bpy.data.objects:
        for mod in ob.modifiers:
            if mod.type == "FLUID" and mod.fluid_type == "DOMAIN":
                issues.append(f"Fluid cache for {ob.name} is stored outside the file: {mod.domain_settings.cache_directory}")
    data = {
        "blender_version": bpy.app.version_string,
        "scene": scene.name,
        "frame_range": [scene.frame_start, scene.frame_end],
        "current_frame": scene.frame_current,
        "collections": [c.name for c in bpy.data.collections],
        "object_count": len(bpy.data.objects),
        "externals": externals(),
        "issues": issues,
        "inventory": inventory(),
        "animation_dependencies": animation_dependencies(),
        "continuity": continuity(scene),
    }
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)


def pack(source, target):
    if os.path.exists(target):
        raise RuntimeError(f"Refusing to overwrite {target}")
    open_blend(source)
    if bpy.data.libraries:
        bpy.ops.file.pack_libraries()
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=target, copy=True, relative_remap=True, check_existing=False)


if __name__ == "__main__":
    command, first, second = sys.argv[sys.argv.index("--") + 1:]
    {"inspect": inspect, "pack": pack}[command](first, second)
