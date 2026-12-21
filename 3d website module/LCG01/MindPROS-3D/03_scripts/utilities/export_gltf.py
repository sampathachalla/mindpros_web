"""Prepare a copy of the approved scene for glTF and export it. The source file is never saved.

blender -b --factory-startup <approved .blend> --python-exit-code 1 --python export_gltf.py -- <copy .blend> <output folder> <truth .json>

glTF can't hold constraints, visibility keys, Geometry Nodes instances, noise textures or animated shader values, so:
the camera is baked, visibility becomes a scale of 0 or 1, instances and signal values go to side files that
finish_gltf.py and the React component use, and noise is baked to seamless images. Run finish_gltf.py afterwards.
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import numpy as np

copy, folder, truth_file = (Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:])
if copy.exists() or (folder / "scene.gltf").exists():
    raise SystemExit("Refusing to overwrite an earlier export")
(folder / "textures").mkdir(parents=True, exist_ok=True)
scene, objects = bpy.context.scene, bpy.data.objects
FIRST, LAST = scene.frame_start, scene.frame_end
clock = time.time()


def say(*words):
    print("STAGE", f"{time.time() - clock:.0f}s", *words, flush=True)


def curves(owner):
    action = owner.animation_data.action if owner.animation_data else None
    return [c for l in action.layers for s in l.strips for b in s.channelbags for c in b.fcurves] if action else []


def shader(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


# ---------- 1. what the animation really does ----------

values_of, shape_of = {}, {}   # material: animated object values, and per-vertex values its shader reads
for mat in bpy.data.materials:
    found = [n for n in mat.node_tree.nodes if n.type == "ATTRIBUTE"]
    values_of[mat.name] = sorted({n.attribute_name for n in found if n.attribute_type == "OBJECT"})
    shape_of[mat.name] = sorted({n.attribute_name for n in found if n.attribute_type == "GEOMETRY"})
shown = [o for o in objects if o.type in ("MESH", "CURVE")]
always_hidden = {o.name for o in shown if o.hide_render and not any(c.data_path == "hide_render" for c in curves(o))}
tracks = {o.name: {k: [] for m in o.data.materials if m for k in values_of[m.name]} for o in shown if o.name not in always_hidden}
tracks = {k: v for k, v in tracks.items() if v}
visible, truth = {o.name: [] for o in shown}, {"camera": [], "objects": {}}
KEY_FRAMES = (1, 60, 180, 360, 540, 600, 640, 686, 687, 700, 735, 760, 805, 812, 850, 880, 900, 945, 990)
for frame in range(FIRST, LAST + 1):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    for name, props in tracks.items():
        item = objects[name].evaluated_get(graph)
        for key, series in props.items():
            series.append(float(item.get(key, 0.0)))
    for o in shown:
        visible[o.name].append(not o.hide_render)
    truth["camera"].append([list(r) for r in scene.camera.evaluated_get(graph).matrix_world])
    if frame in KEY_FRAMES:
        truth["objects"][frame] = {o.name: [list(r) for r in o.evaluated_get(graph).matrix_world] for o in shown if not o.hide_render}
say("recorded", len(tracks), "objects with signal values")


def thin(series):
    """Only the keys that a straight line between its neighbours can't replace."""
    v = np.array(series)
    limit = max(1e-4, 3e-4 * float(np.ptp(v)))
    if np.ptp(v) < 1e-6:
        return [[FIRST, round(float(v[0]), 4)]]
    keep, stack = {0, len(v) - 1}, [(0, len(v) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        line = v[a] + (v[b] - v[a]) * np.arange(b - a + 1) / (b - a)
        gap = np.abs(v[a:b + 1] - line)
        k = int(gap.argmax())
        if gap[k] > limit:
            keep.add(a + k)
            stack += [(a, a + k), (a + k, b)]
    return [[FIRST + i, round(float(v[i]), 4)] for i in sorted(keep)]


signals = {"fps": scene.render.fps, "firstFrame": FIRST, "lastFrame": LAST,
           "objects": {n: {k: thin(v) for k, v in p.items()} for n, p in tracks.items()}}
(folder / "signals.json").write_text(json.dumps(signals, separators=(",", ":")), encoding="utf-8")

# ---------- 2. constraints become keyframes ----------

constrained = [o for o in objects if o.constraints]
for o in bpy.context.selected_objects:
    o.select_set(False)
for o in constrained:
    o.select_set(True)
bpy.context.view_layer.objects.active = scene.camera
bpy.ops.nla.bake(frame_start=FIRST, frame_end=LAST, step=1, only_selected=True, visual_keying=True, clear_constraints=True,
                 clear_parents=False, use_current_action=True, bake_types={"OBJECT"})
say("baked", len(constrained), "objects with constraints")

# ---------- 3. visibility becomes scale ----------

switched = []
for o in shown:
    hide = [c for c in curves(o) if c.data_path in ("hide_render", "hide_viewport")]
    if not hide:
        continue
    for c in hide:
        c.mute = True
    o.hide_render = o.hide_viewport = False
    size, states = tuple(o.scale), visible[o.name]
    for i, state in enumerate(states):
        if i == 0 or state != states[i - 1]:
            o.scale = size if state else (0, 0, 0)
            o.keyframe_insert("scale", frame=FIRST + i)
    for c in curves(o):
        if c.data_path == "scale":
            for key in c.keyframe_points:
                key.interpolation = "CONSTANT"
    o.scale = size
    switched.append((o, size, states))
say("visibility of", len(switched), "objects is now scale")

# ---------- 4. noise becomes seamless images ----------

BORDER = 0.25
plane = objects.new("BAKE_PLANE", bpy.data.meshes.new("BAKE_PLANE"))
scene.collection.objects.link(plane)
engine, samples = scene.render.engine, scene.cycles.samples
scene.render.engine, scene.cycles.samples, scene.cycles.device = "CYCLES", 1, "CPU"
scene.render.bake.margin = 0


def field(source, size, pixels):
    """Values of a node output over a flat tile that repeats without a seam."""
    mat, node, socket = source
    w, h = (round(p * (1 + BORDER)) for p in pixels)
    x, y = (s * (1 + BORDER) for s in size)
    mesh = bpy.data.meshes.new("BAKE_PLANE")
    mesh.from_pydata([(0, 0, 0.37), (x, 0, 0.37), (x, y, 0.37), (0, y, 0.37)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop, uv in zip(layer.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = uv
    spare = mat.copy()
    tree = spare.node_tree
    out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    glow, picture = tree.nodes.new("ShaderNodeEmission"), tree.nodes.new("ShaderNodeTexImage")
    tree.links.new(tree.nodes[node].outputs[socket], glow.inputs["Color"])
    tree.links.new(glow.outputs[0], out.inputs["Surface"])
    image = bpy.data.images.new("BAKE", w, h, float_buffer=True, is_data=True)
    picture.image, tree.nodes.active = image, picture
    mesh.materials.append(spare)
    plane.data = mesh
    for o in bpy.context.selected_objects:
        o.select_set(False)
    plane.select_set(True)
    bpy.context.view_layer.objects.active = plane
    bpy.ops.object.bake(type="EMIT")
    pixels_in = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(pixels_in)
    data = pixels_in.reshape(h, w, 4)[..., :3].astype(np.float64)
    bpy.data.images.remove(image)
    bpy.data.materials.remove(spare)
    for axis, n in ((0, pixels[1]), (1, pixels[0])):
        data = np.moveaxis(data, axis, 0)
        middle, over = data.mean(axis=(0, 1)), len(data) - n
        t = (np.arange(over) / over).reshape(-1, 1, 1)
        tile = data[:n].copy()
        tile[:over] = middle + np.sqrt(t) * (data[:over] - middle) + np.sqrt(1 - t) * (data[n:n + over] - middle)
        data = np.moveaxis(tile, 0, axis)
    return data


def save_image(name, data, color):
    h, w = data.shape[:2]
    image = bpy.data.images.new(name, w, h, is_data=not color)
    if color:
        data = np.where(data <= 0.0031308, data * 12.92, 1.055 * np.clip(data, 0, None) ** (1 / 2.4) - 0.055)
    full = np.ones((h, w, 4), np.float32)
    full[..., :3] = np.clip(data, 0, 1)
    image.pixels.foreach_set(full.ravel())
    image.file_format = "JPEG"
    image.filepath_raw = str(copy.parent / f"{copy.stem}_textures" / f"{name}.jpg")
    os.makedirs(os.path.dirname(image.filepath_raw), exist_ok=True)
    scene.render.image_settings.quality = 88
    image.save(quality=88)
    image.source = "FILE"
    return image


def noise_behind(socket):
    """The noise node that feeds a socket, with its frequency along each axis."""
    todo = [l.from_node for l in socket.links]
    while todo:
        n = todo.pop()
        if n.type == "TEX_NOISE":
            stretch = n.inputs["Vector"].links[0].from_node.inputs["Scale"].default_value if n.inputs["Vector"].is_linked else (1, 1, 1)
            return n, [n.inputs["Scale"].default_value * v for v in stretch]
        todo += [l.from_node for i in n.inputs for l in i.links]
    return None, None


def ramp_color(ramp, position):
    stops = ramp.color_ramp.elements
    at = [e.position for e in stops]
    return np.stack([np.interp(position, at, [e.color[k] for e in stops]) for k in range(3)], -1)


tiles, film = {}, {}   # material: tile size in cm; thin-film noise and ramp for blocks that are colored one by one
FACING = 0.9 * 0.4     # the film color shifts with the viewing angle; this is the angle most shots have
textures = 0
for mat in bpy.data.materials:
    bsdf, tree = shader(mat), mat.node_tree
    if mat.users == 0 or bsdf is None:
        continue
    rough, color, normal = (bsdf.inputs[n] for n in ("Roughness", "Base Color", "Normal"))
    grain, rate = noise_behind(rough if rough.is_linked else color)
    if grain is None:
        continue
    brushed, film_noise = rate[1] > 10 * rate[0], grain.inputs["Scale"].default_value < 1
    if brushed:
        size, pixels = (8 / rate[0], 128 / rate[1]), (512, 1024)
    elif mat.name == "MAT_COPPER_PATHWAY":
        size, pixels = (24 / rate[0],) * 2, (1024, 1024)
    else:
        size, pixels = (12 / rate[0] if not film_noise else 5.4 / rate[0],) * 2, (512, 512)
    tiles[mat.name] = size
    links = {}
    if film_noise:
        noise = field((mat, grain.name, "Factor" if "Factor" in grain.outputs else 0), size, pixels)[..., 0]
        ramp = next(n for n in tree.nodes if n.type == "VALTORGB")
        film[mat.name] = (noise, size, ramp)
        if not any(n.type == "ATTRIBUTE" for n in tree.nodes):
            links[color] = save_image(f"{mat.name}_COLOR", ramp_color(ramp, FACING + (noise - 0.5) * 1.3), True)
    elif color.is_linked:
        l = color.links[0]
        links[color] = save_image(f"{mat.name}_COLOR", field((mat, l.from_node.name, l.from_socket.identifier if l.from_node.type == "MIX" else l.from_socket.name), size, pixels) if l.from_node.type != "MIX"
                                  else None, True) if l.from_node.type != "MIX" else None
        if links[color] is None:  # a mix node has several outputs with one name, so its own math is used
            share = field((mat, l.from_node.inputs[0].links[0].from_node.name, l.from_node.inputs[0].links[0].from_socket.name), size, pixels)[..., :1]
            a, c = (np.array(l.from_node.inputs[i].default_value[:3]) for i in (6, 7))
            links[color] = save_image(f"{mat.name}_COLOR", a + (c - a) * share, True)
    if rough.is_linked:
        l = rough.links[0]
        value = field((mat, l.from_node.name, l.from_socket.name), size, pixels)[..., 0]
        packed = np.stack([np.ones_like(value), value, np.full_like(value, bsdf.inputs["Metallic"].default_value)], -1)
        links[rough] = save_image(f"{mat.name}_ORM", packed, False)
    if brushed and normal.is_linked:
        bump = normal.links[0].from_node
        l = bump.inputs["Height"].links[0]
        high = field((mat, l.from_node.name, l.from_socket.name), size, pixels)[..., 0]
        step = [s / p for s, p in zip(size, pixels)]
        reach = bump.inputs["Distance"].default_value
        dx = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / (2 * step[0]) * reach
        dy = (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / (2 * step[1]) * reach
        n = np.stack([-dx, -dy, np.ones_like(dx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        n = n * bump.inputs["Strength"].default_value + np.array([0, 0, 1 - bump.inputs["Strength"].default_value])
        links[normal] = save_image(f"{mat.name}_NORMAL", n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5, False)
    for socket in (rough, color, normal):
        for l in list(socket.links):
            tree.links.remove(l)
    for socket, image in links.items():
        picture = tree.nodes.new("ShaderNodeTexImage")
        picture.image, textures = image, textures + 1
        if socket is color:
            tree.links.new(picture.outputs["Color"], color)
        elif socket is normal:
            between = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(picture.outputs["Color"], between.inputs["Color"])
            tree.links.new(between.outputs[0], normal)
        else:
            split = tree.nodes.new("ShaderNodeSeparateColor")
            tree.links.new(picture.outputs["Color"], split.inputs[0])
            tree.links.new(split.outputs[1], rough)
            tree.links.new(split.outputs[2], bsdf.inputs["Metallic"])
    if mat.name in film and color not in links:  # colored block by block
        paint = tree.nodes.new("ShaderNodeVertexColor")
        paint.layer_name = "Color"
        if "GEOMETRY" in {n.attribute_type for n in tree.nodes if n.type == "ATTRIBUTE"}:
            tree.links.new(paint.outputs["Color"], color)
        else:
            color.default_value = (1, 1, 1, 1)
objects.remove(plane)
scene.render.engine, scene.cycles.samples = engine, samples
say("baked", textures, "textures")

# ---------- 5. plain values where the shader was animated ----------

report = {}
for mat in bpy.data.materials:
    tree, bsdf = mat.node_tree, shader(mat)
    if bsdf is None:  # the glowing seam: emission mixed with transparency
        glow = next(n for n in tree.nodes if n.type == "EMISSION")
        tint = tuple(glow.inputs["Color"].default_value)
        report[mat.name] = {"emission color": tint[:3], "strength linked": glow.inputs["Strength"].is_linked}
        bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value, bsdf.inputs["Emission Color"].default_value = (0, 0, 0, 1), tint
        bsdf.inputs["Emission Strength"].default_value, bsdf.inputs["Alpha"].default_value = 1, 0
        tree.links.new(bsdf.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
        continue
    for name, value in (("Emission Strength", 1.0), ("Alpha", 0.0 if mat.name == "MAT_SIGNAL_GLOW" else 1.0), ("Tangent", None), ("Normal", None)):
        socket = bsdf.inputs[name]
        if socket.is_linked and socket.links[0].from_node.type not in ("NORMAL_MAP",):
            tree.links.remove(socket.links[0])
            if value is not None:
                socket.default_value = value

# ---------- 6. real meshes with texture coordinates; instances are written to a side file ----------

scene.frame_set(LAST)
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()


def sample(noise, size, points):
    h, w = noise.shape
    return noise[(points[:, 1] / size[1] * h).astype(int) % h, (points[:, 0] / size[0] * w).astype(int) % w]


# objects that are scaled to nothing on this frame still need their true position
for o, size, states in switched:
    for c in curves(o):
        if c.data_path == "scale":
            c.mute = True
    o.scale = size
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
placed = {}
for i in graph.object_instances:
    if not i.is_instance:
        continue
    # Some node groups place the source object, others its mesh, which has the same name.
    source = i.object.original.name if i.object.original is not i.parent.original else i.object.data.name
    if source in always_hidden:
        placed.setdefault(i.parent.original.name, []).append((source, i.matrix_world.copy(), i.parent.matrix_world.copy()))


def local_instances():
    result = {}
    for name, items in placed.items():
        source = {n for n, _, _ in items}
        assert len(source) == 1, (name, source)
        tones = objects[name].data.attributes.get("tone")
        tones = [d.value for d in tones.data] if tones else None
        rows = []
        for k, (_, world, parent) in enumerate(items):
            place, turn, size = (parent.inverted() @ world).decompose()
            rows.append((*place, *turn, *size))
        entry = {"source": source.pop(), "rows": rows}
        mat = objects[entry["source"]].data.materials[0].name
        if mat in film and tones:
            noise, size, ramp = film[mat]
            spots = np.array([tuple(world.translation) for _, world, _ in items])
            entry["colors"] = ramp_color(ramp, FACING + (sample(noise, size, spots) - 0.5) * 1.3 + 0.22 * np.array(tones)).tolist()
        result[name] = entry
    return result


instances = local_instances()


def finished(o):
    """The evaluated shape as a plain mesh, with texture coordinates in cm divided by the tile size."""
    item = o.evaluated_get(graph)
    mesh = bpy.data.meshes.new_from_object(item, preserve_all_data_layers=True, depsgraph=graph)
    mesh.validate()
    mats = [m.name if m else "" for m in mesh.materials] or [""]
    n = len(mesh.loops)
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    points = points.reshape(-1, 3)
    corner = np.empty(n, int)
    mesh.loops.foreach_get("vertex_index", corner)
    count, slot, facing = (np.empty(len(mesh.polygons) * k, t) for k, t in ((1, int), (1, int), (3, float)))
    mesh.polygons.foreach_get("loop_total", count)
    mesh.polygons.foreach_get("material_index", slot)
    mesh.polygons.foreach_get("normal", facing)
    side = np.repeat(np.abs(facing.reshape(-1, 3)).argmax(1), count)
    size = np.array([tiles.get(m, (1, 1)) for m in mats])[np.repeat(np.clip(slot, 0, len(mats) - 1), count)]
    p = points[corner]
    uv = np.stack([np.where(side == 0, p[:, 1], p[:, 0]), np.where(side == 2, p[:, 1], p[:, 2])], -1) / size
    tone = mesh.attributes.get("tone")
    used = {a for m in mats if m for a in shape_of.get(m, ())} - {"tone"}
    colors = None
    if tone and mats[0] in film and "tone" in shape_of[mats[0]]:
        noise, tile, ramp = film[mats[0]]
        per = np.empty(len(tone.data))
        tone.data.foreach_get("value", per)
        per = per[corner] if tone.domain == "POINT" else np.repeat(per, count) if tone.domain == "FACE" else per
        colors = ramp_color(ramp, FACING + (sample(noise, tile, p) - 0.5) * 1.3 + 0.22 * per)
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    if colors is not None:
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        layer.data.foreach_set("color", np.concatenate([colors, np.ones((n, 1))], 1).ravel())
    for name in used:
        mesh.attributes[name].name = f"_{name}"
    return mesh


fresh, missing = {}, []
sources = {name: finished(objects[name]) for name in {e["source"] for e in instances.values()}}
for o in shown:
    if o.name in always_hidden:
        continue
    if o.name in instances:
        fresh[o.name] = sources[instances[o.name]["source"]]
        continue
    key = (o.data.name, len(o.modifiers), tuple(s.material.name if s.material else "" for s in o.material_slots))
    if o.modifiers or key not in fresh:
        mesh = finished(o)
        mesh.name = o.data.name if o.data.users > 1 else o.name
        if not o.modifiers:
            fresh[key] = mesh
        fresh[o.name] = mesh
    else:
        fresh[o.name] = fresh[key]
    if not len(fresh[o.name].polygons):
        missing.append(o.name)
renamed = {}
for o in list(shown):
    if o.name not in fresh:
        continue
    o.modifiers.clear()
    if o.type == "MESH":
        o.data = fresh[o.name]
        continue
    # A curve object can't hold a mesh, so a mesh object takes over its name, place, values and animation.
    name = o.name
    new = objects.new(name + "_MESH", fresh[name])
    for c in o.users_collection:
        c.objects.link(new)
    new.parent, new.matrix_parent_inverse = o.parent, o.matrix_parent_inverse.copy()
    new.rotation_mode = o.rotation_mode
    new.location, new.rotation_euler, new.rotation_quaternion, new.scale = o.location, o.rotation_euler, o.rotation_quaternion, o.scale
    for key in o.keys():
        new[key] = o[key]
    if o.animation_data and o.animation_data.action:
        new.animation_data_create()
        new.animation_data.action, new.animation_data.action_slot = o.animation_data.action, o.animation_data.action_slot
    for child in list(o.children):
        keep = child.matrix_parent_inverse.copy()
        child.parent = new
        child.matrix_parent_inverse = keep
    o.name = name + "_CURVE"
    new.name = name
    o.hide_render = o.hide_viewport = True
    if o.animation_data:
        o.animation_data.action = None
    renamed[name] = o.name
for name in {o.name for o in objects if o.hide_render}:
    always_hidden.add(name)
for o, size, states in switched:
    o = objects[o.name.removesuffix("_CURVE")]
    for c in curves(o):
        if c.data_path == "scale":
            c.mute = False
(folder / "instances.json").write_text(json.dumps(instances), encoding="utf-8")
say("meshes ready;", len(instances), "instanced objects with", sum(len(e["rows"]) for e in instances.values()), "parts;", len(renamed), "curves converted; without faces:", missing)

# ---------- 7. one named track per animation ----------

pushed = 0
for owners, ending in ((objects, ""), (bpy.data.lights, "_LIGHT"), (bpy.data.cameras, "_LENS")):
    for owner in owners:
        data = owner.animation_data
        if not data or not data.action:
            continue
        action, slot = data.action, data.action_slot
        action.name = owner.name + ending
        track = data.nla_tracks.new()
        track.name = action.name
        strip = track.strips.new(action.name, int(action.frame_range[0]), action)
        strip.action_slot = slot
        strip.name = action.name
        data.action = None
        pushed += 1
scene.frame_set(FIRST)
copy.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(copy), check_existing=False, relative_remap=True)
truth_file.write_text(json.dumps(truth), encoding="utf-8")
say(pushed, "tracks; saved", copy.name, "| seam", report)

bpy.ops.export_scene.gltf(
    filepath=str(folder / "scene.gltf"), export_format="GLTF_SEPARATE", export_texture_dir="textures", use_selection=False,
    export_cameras=True, export_lights=False, export_apply=True, export_animations=True, export_animation_mode="ACTIONS",
    export_force_sampling=True, export_draco_mesh_compression_enable=False, export_image_format="AUTO",
    use_renderable=True,      # leaves out the hidden originals of the repeated parts
    export_attributes=True)   # the distance along each path, which the signal shader needs
say("exported")