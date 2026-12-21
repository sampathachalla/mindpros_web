"""Shared Blender helpers for scene steps after Step 01. Units are centimeters."""
import math

import bmesh
import bpy
from mathutils import Vector


def put(ob, collection, parent=None):
    bpy.data.collections[collection].objects.link(ob)
    ob.parent = parent
    return ob


def empty(name, parent=None, location=(0, 0, 0), size=0.5, shape="PLAIN_AXES", collection="CONTROLLERS"):
    ob = bpy.data.objects.new(name, None)
    ob.location, ob.empty_display_size, ob.empty_display_type = location, size, shape
    return put(ob, collection, parent)


# ---------- shapes ----------

def rounded(w, h, r, steps=8):
    """Counterclockwise rounded rectangle. steps=1 gives chamfered corners."""
    points = []
    for cx, cy, start in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return points


def plate(name, outlines, bottom, top, mat, collection, parent, bevel=0.0, beziers=()):
    """Filled plate as an editable 2D curve. Nested outlines become holes, and islands inside holes are filled.

    beziers holds outlines as [(point, handle_in, handle_out), ...]. The origin stays on the parent's axis.
    """
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.fill_mode, curve.resolution_u = "2D", "BOTH", 8
    curve.extrude = (top - bottom) / 2 - bevel
    curve.bevel_depth, curve.bevel_resolution, curve.offset = bevel, 2, -bevel
    for points in outlines:
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for point, (x, y) in zip(spline.points, points):
            point.co = (x, y, 0, 1)
        spline.use_cyclic_u = True
    for points in beziers:
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for point, (co, left, right) in zip(spline.bezier_points, points):
            point.handle_left_type = point.handle_right_type = "FREE"
            point.co, point.handle_left, point.handle_right = (*co, 0), (*left, 0), (*right, 0)
        spline.use_cyclic_u = True
    curve.materials.append(mat)
    ob = bpy.data.objects.new(name, curve)
    ob.location = (0, 0, (top + bottom) / 2)
    return put(ob, collection, parent)


def boxes(name, items, mat, collection, parent, bevel=0.0, attribute=None):
    """Many small boxes in one mesh. items: (center, size, attribute value)."""
    bm = bmesh.new()
    layer = bm.verts.layers.float.new(attribute) if attribute else None
    for center, size, value in items:
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1)
        bmesh.ops.scale(part, vec=size, verts=part.verts)
        if bevel:
            bmesh.ops.bevel(part, geom=list(part.edges), offset=bevel, segments=1, profile=0.5, affect="EDGES")
        bmesh.ops.translate(part, vec=center, verts=part.verts)
        copies = {v: bm.verts.new(v.co) for v in part.verts}
        if layer:
            for vert in copies.values():
                vert[layer] = value
        for face in part.faces:
            bm.faces.new([copies[v] for v in face.verts])
        part.free()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return put(bpy.data.objects.new(name, mesh), collection, parent)


def strips(name, paths, width, height, mat, collection, parent):
    """Raised strips along open paths. trace_s is distance along the path, trace_u is -1 to 1 across it."""
    bm = bmesh.new()
    along, across = bm.verts.layers.float.new("trace_s"), bm.verts.layers.float.new("trace_u")
    chamfer = min(height, width * 0.25)
    inner = 1 - 2 * chamfer / width
    for path in paths:
        points = [Vector(p) for p in path]
        directions = [(b - a).normalized() for a, b in zip(points, points[1:])]
        previous, distance = None, 0.0
        for i, p in enumerate(points):
            sides = [Vector((-d.y, d.x)) for d in (directions[max(i - 1, 0)], directions[min(i, len(directions) - 1)])]
            middle = (sides[0] + sides[1]).normalized()
            middle /= middle.dot(sides[0])
            distance += (p - points[i - 1]).length if i else 0
            ring = []
            for u, z in ((1, 0), (inner, height), (-inner, height), (-1, 0)):
                vert = bm.verts.new((*(p + middle * u * width / 2), z))
                vert[along], vert[across] = distance, u
                ring.append(vert)
            if previous:
                for k in range(3):
                    bm.faces.new((previous[k], previous[k + 1], ring[k + 1], ring[k]))
            previous = ring
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return put(bpy.data.objects.new(name, mesh), collection, parent)


# ---------- materials ----------

class Surface:
    """A Principled material with small helpers for procedural detail."""

    def __init__(self, name, color, metallic, rough):
        self.mat = bpy.data.materials.new(name)
        if self.mat.node_tree is None:
            self.mat.use_nodes = True
        self._bind()
        self.shader.inputs["Base Color"].default_value = (*color, 1)
        self.shader.inputs["Metallic"].default_value = metallic
        self.shader.inputs["Roughness"].default_value = rough

    @classmethod
    def copy_of(cls, source, name):
        self = cls.__new__(cls)
        self.mat = bpy.data.materials[source].copy()
        self.mat.name = name
        self._bind()
        return self

    def _bind(self):
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.shader = next(n for n in self.nodes if n.type == "BSDF_PRINCIPLED")

    def noise(self, scale, stretch=(1, 1, 1), detail=3):
        coords, mapping = self.nodes.new("ShaderNodeTexCoord"), self.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = stretch
        self.links.new(coords.outputs["Object"], mapping.inputs["Vector"])
        node = self.nodes.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value, node.inputs["Detail"].default_value = scale, detail
        self.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node.outputs[0]

    def remap(self, value, low, high, start, end, smooth=False):
        node = self.nodes.new("ShaderNodeMapRange")
        if smooth:
            node.interpolation_type = "SMOOTHSTEP"
        self.links.new(value, node.inputs["Value"])
        for name, number in (("From Min", low), ("From Max", high), ("To Min", start), ("To Max", end)):
            node.inputs[name].default_value = number
        return node.outputs["Result"]

    def math(self, operation, a, b=None):
        node = self.nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, (a, b)):
            if isinstance(value, (int, float)):
                socket.default_value = value
            elif value is not None:
                self.links.new(value, socket)
        return node.outputs[0]

    def attribute(self, name, kind):
        node = self.nodes.new("ShaderNodeAttribute")
        node.attribute_name, node.attribute_type = name, kind
        return node.outputs["Fac"]

    def rough(self, value, low, high):
        self.links.new(self.remap(value, 0.3, 0.7, low, high), self.shader.inputs["Roughness"])

    def bump(self, value, strength, distance=0.002):
        node = self.nodes.new("ShaderNodeBump")
        node.inputs["Strength"].default_value, node.inputs["Distance"].default_value = strength, distance
        self.links.new(value, node.inputs["Height"])
        self.links.new(node.outputs["Normal"], self.shader.inputs["Normal"])

    def emit(self, color, strength):
        self.shader.inputs["Emission Color"].default_value = (*color, 1)
        self.links.new(strength, self.shader.inputs["Emission Strength"])

    def travelling_glow(self, color, position, head, edge, decay, steady):
        """Light that arrives in order: a bright front at head, settling to a steady level behind it."""
        behind = self.math("SUBTRACT", self.attribute(head, "OBJECT"), self.attribute(position, "GEOMETRY"))
        arrived = self.remap(behind, 0.0, 0.12, 0.0, 1.0, True)
        fade = self.math("EXPONENT", self.math("MULTIPLY", self.math("MAXIMUM", behind, 0.0), -decay))
        level = self.math("ADD", self.math("MULTIPLY", fade, edge), steady)
        self.emit(color, self.math("MULTIPLY", level, arrived))


# ---------- animation ----------

def drive(owner, prop, expression, **variables):
    driver = owner.driver_add(prop).driver
    driver.type = "SCRIPTED"
    for name, (ob, path) in variables.items():
        item = driver.variables.new()
        item.name = name
        item.targets[0].id, item.targets[0].data_path = ob, path
    driver.expression = expression


def mirror_property(ob, name, control):
    """Give ob its own copy of a control property, because shaders read properties from the object they shade."""
    ob[name] = 0.0
    drive(ob, f'["{name}"]', "v", v=(control, f'["{name}"]'))


def curves_of(owner, path):
    if not owner.animation_data or not owner.animation_data.action:
        return []
    return [c for layer in owner.animation_data.action.layers for strip in layer.strips
            for bag in strip.channelbags for c in bag.fcurves if c.data_path == path]


def animate(owner, path, keys, interpolation="BEZIER", flow=True):
    """Add keys, or continue an existing curve without changing anything before its last key.

    flow=True carries the existing speed through the join. The new last key keeps its speed for the next step.
    """
    curves = sorted(curves_of(owner, path), key=lambda c: c.array_index)
    first = next(iter(keys))
    for curve in curves:
        if curve.keyframe_points[-1].co.x >= first:
            raise RuntimeError(f"{owner.name} {path} already has keys at or after frame {first}")
        for key in curve.keyframe_points:
            key.handle_left_type = key.handle_right_type = "FREE"
        last = curve.keyframe_points[-1]
        slope = (last.co.y - last.handle_left.y) / (last.co.x - last.handle_left.x) if flow else 0.0
        reach = (first - last.co.x) / 3
        last.handle_right = (last.co.x + reach, last.co.y + slope * reach)
    if not curves:
        value = keys[first]
        if path.startswith("["):
            owner[path[2:-2]] = value
        else:
            target, prop = (owner.path_resolve(path.rpartition(".")[0]), path.rpartition(".")[2]) if "." in path else (owner, path)
            setattr(target, prop, value)
        owner.keyframe_insert(path, frame=first)
        curves = sorted(curves_of(owner, path), key=lambda c: c.array_index)
    for curve in curves:
        for i, (frame, value) in enumerate(keys.items()):
            number = value[curve.array_index] if isinstance(value, (tuple, list)) else value
            key = curve.keyframe_points.insert(frame, number)
            key.interpolation = interpolation
            key.handle_left_type = key.handle_right_type = "VECTOR" if i == len(keys) - 1 else "AUTO_CLAMPED" if not flow else "AUTO"
        curve.update()
