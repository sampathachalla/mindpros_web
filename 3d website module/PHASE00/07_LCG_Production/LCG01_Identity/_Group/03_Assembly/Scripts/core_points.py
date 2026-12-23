"""Point drawings with depth: judge framing, order and visibility of a scene without any renderer."""
import os
import random

import bpy
import numpy as np
from mathutils import Vector


def cloud(objects, count=40000, seed=1):
    """name -> points spread over the surface (object space)."""
    R, dg, out = random.Random(seed), bpy.context.evaluated_depsgraph_get(), {}
    for n, o in objects.items():
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        area = np.array([t.area for t in me.loop_triangles])
        if not len(area) or area.sum() == 0:
            continue
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        tri = np.array([t.vertices[:] for t in me.loop_triangles])
        g = np.random.default_rng(seed)
        i = g.choice(len(tri), count, p=area / area.sum())
        a, b = g.random(count), g.random(count)
        f = a + b > 1
        a[f], b[f] = 1 - a[f], 1 - b[f]
        p = co[tri[i, 0]] + a[:, None] * (co[tri[i, 1]] - co[tri[i, 0]]) + b[:, None] * (co[tri[i, 2]] - co[tri[i, 0]])
        out[n] = np.c_[p, np.ones(count)]
    return out


def project(cam, w, h):
    dg = bpy.context.evaluated_depsgraph_get()
    return np.array(cam.calc_matrix_camera(dg, x=w, y=h) @ cam.matrix_world.inverted())


def screen(M, p):
    """scene position -> 0..1 from the left, 0..1 from the top"""
    c = M @ np.array((*p, 1))
    return (c[0] / c[3] + 1) / 2, (1 - c[1] / c[3]) / 2


def draw(path, cam, w, h, layers):
    """layers: (points, 4x4 matrix, colour 0..255)"""
    M = project(cam, w, h)
    img, dep = np.zeros((h, w, 3)), np.full((h, w), 1e9)
    for pts, mat, colour in layers:
        c = pts @ (M @ np.array(mat)).T
        c = c[c[:, 3] > 0]
        x, y = ((c[:, 0] / c[:, 3] + 1) * w / 2).astype(int), ((1 - c[:, 1] / c[:, 3]) * h / 2).astype(int)
        for dx in (0, 1):
            for dy in (0, 1):
                X, Y = x + dx, y + dy
                ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
                k = np.argsort(-c[ok, 3])
                X, Y, z = X[ok][k], Y[ok][k], c[ok, 3][k]
                near = z < dep[Y, X] + .00005
                img[Y[near], X[near]], dep[Y[near], X[near]] = colour, z[near]
    im = bpy.data.images.new("p", w, h)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[:, :, :3] = np.clip(img[::-1] / 255, 0, 1)
    im.pixels.foreach_set(px.ravel())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


def edge_points(o, steps=8):
    """Thin objects (light lines) as points along their edges."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    v = [x.co.copy() for x in me.vertices]
    out = [(*v[a].lerp(v[b], k / steps), 1) for a, b in (x.vertices for x in me.edges) for k in range(steps)] or [(0, 0, 0, 1)]
    e.to_mesh_clear()
    return np.array(out)
