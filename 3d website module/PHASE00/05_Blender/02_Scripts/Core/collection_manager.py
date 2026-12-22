"""Create (idempotently) the collection hierarchy defined in 05_Blender/01_Configuration/master_collections.json.

Blender collection names are unique per file, so a child whose name occurs under several parents
(ENCLOSURE, COOLING, CONNECTIONS, INTERNAL_HARDWARE...) is named '<PARENT_SUFFIX>.<CHILD>', e.g.
'CODEX_MICRO.ENCLOSURE'. Existing collections and their contents are never removed.
"""
import sys
from collections import Counter
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Core import project_paths as pp  # noqa: E402


def _suffix(key):
    return key.split("_", 1)[1] if key[:2].isdigit() else key


def _names(tree):
    c = Counter()
    def walk(t, top=True):
        for k, v in t.items():
            if not top:
                c[k] += 1
            walk(v, False)
    walk(tree)
    return c


def ensure(parent, name):
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if name not in parent.children:
        parent.children.link(col)
    return col


def ensure_hierarchy(config_name="master_collections", scene=None):
    cfg = pp.blender_config(config_name)
    scene = scene or bpy.context.scene
    counts = _names(cfg["children"])
    created = []
    root = ensure(scene.collection, cfg["root"])

    def walk(parent_col, parent_key, tree, depth):
        for key, sub in tree.items():
            name = key if depth == 0 or counts[key] <= 1 else f"{_suffix(parent_key)}.{key}"
            existed = name in bpy.data.collections
            col = ensure(parent_col, name)
            if not existed:
                created.append(name)
            walk(col, key, sub, depth + 1)

    walk(root, cfg["root"], cfg["children"], 0)
    return root, created


def tree_lines(col, depth=0):
    lines = ["  " * depth + col.name]
    for ch in col.children:
        lines += tree_lines(ch, depth + 1)
    return lines
