"""Visibility presets for the master workstation (Phase 00.10). Visibility only: transforms are never touched.

Preset definitions live on the scene as JSON (scene["mp_visibility_presets"]) and in
06_Master_Workstation/01_Layout/visibility_presets.json:
  full     everything visible (the saved state of the master)
  preview  hides unseen circuitry and expensive microgeometry (groups in "preview_hide")
  detail   preview, but the inspected device (one root) shows all of its own groups

Usage inside Blender:
  import visibility_presets as vp
  vp.apply(bpy.context.scene, "preview")
  vp.apply(bpy.context.scene, "detail", device="AST_006_Keyboard")
  vp.apply(bpy.context.scene, "full")
"""
import json

import bpy


def definitions(scene):
    return json.loads(scene.get("mp_visibility_presets", "{}"))


def _set(group_name, hidden):
    g = bpy.data.objects.get(group_name)
    if g is None:
        return 0
    n = 0
    for o in [g] + list(g.children_recursive):
        o.hide_render = o.hide_viewport = hidden
        n += 1
    return n


def apply(scene, name, device=None):
    d = definitions(scene)
    groups = d.get("preview_hide", {})                  # {root: [group, ...]}
    if name not in ("full", "preview", "detail"):
        raise ValueError(name)
    if name == "detail" and device not in groups and device not in d.get("devices", []):
        raise ValueError(f"unknown device {device}")
    changed = 0
    for root, gl in groups.items():
        hide = name in ("preview", "detail") and not (name == "detail" and root == device)
        for g in gl:
            changed += _set(g, hide)
    scene["mp_visibility_preset"] = name if name != "detail" else f"detail:{device}"
    return changed
