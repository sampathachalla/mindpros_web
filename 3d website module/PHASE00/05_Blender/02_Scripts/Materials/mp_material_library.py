"""MindPROS shared material library (Phase 00.10).

Builds the canonical MPL_* materials (procedural, no external textures) and the MPL_Perforation_Mask node group.
Used two ways:
  1. headless, to write the versioned library file (refuses to overwrite) and a contact sheet:
     blender -b --factory-startup --python mp_material_library.py -- --out 04_Material_Library/MP_Material_Library_v002.blend
             --sheet 04_Material_Library/11_Material_Previews/MP_Material_Library_v002_sheet.png
  2. imported by scene scripts: link_library(path) links every MPL_* material into the open file (relative path),
     so corrections made in the library propagate to every scene that links it.

Values are linear RGB. Bevel shader nodes are included on hard-surface materials for Cycles (L06); EEVEE ignores
them, so real-time previews rely on the geometric bevels authored in Sculta.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy

LIB_VERSION = "v002"   # v002: matte anti-glare screen, low sheen on textiles (v001 kept)
GLASS_EEVEE = (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", True), ("thickness_mode", "SLAB"))

# name: (registry family, description, principled inputs, extras)
SPECS = {
    "MPL_Matte_Graphite": ("Environment/Desk_Surface", "matte graphite (desk top, dark hard surfaces)",
                           {"Base Color": (0.004, 0.004, 0.0045), "Roughness": 0.55, "Metallic": 0.0}, {"rough_noise": (0.5, 0.6), "bevel": 0.0006}),
    "MPL_Black_Anodized_Metal": ("Metals/Anodized_Aluminum", "black anodized metal",
                                 {"Base Color": (0.0015, 0.0015, 0.002), "Roughness": 0.36, "Metallic": 0.85}, {"bevel": 0.0005}),
    "MPL_Champagne_Gold": ("Metals/Gold", "champagne gold anodized metal",
                           {"Base Color": (0.57, 0.434, 0.233), "Roughness": 0.32, "Metallic": 1.0}, {"bevel": 0.0005}),
    "MPL_Brushed_Silver": ("Metals/Brushed_Aluminum", "brushed silver aluminium",
                           {"Base Color": (0.75, 0.75, 0.76), "Roughness": 0.25, "Metallic": 1.0, "Anisotropic": 0.5},
                           {"brushed": True, "bevel": 0.0004}),
    "MPL_White_Polymer": ("Plastics/Matte_Plastic", "white polymer housing",
                          {"Base Color": (0.748, 0.768, 0.787), "Roughness": 0.4, "Metallic": 0.0}, {"bevel": 0.0006}),
    "MPL_Textured_PBT": ("Plastics/Keycap_Plastic", "textured PBT keycap plastic (white)",
                         {"Base Color": (0.787, 0.787, 0.828), "Roughness": 0.55, "Metallic": 0.0}, {"micro_bump": (6000, 0.08)}),
    "MPL_Braided_Cable": ("Environment/Fabric", "braided cable sleeve (black)",
                          {"Base Color": (0.008, 0.008, 0.009), "Roughness": 0.65, "Metallic": 0.0, "Sheen Weight": 0.04}, {"braid": True}),
    "MPL_Woven_Textile": ("Environment/Fabric", "woven textile (desk mat)",
                          {"Base Color": (0.002, 0.002, 0.002), "Roughness": 0.85, "Metallic": 0.0, "Sheen Weight": 0.04}, {"weave": True}),
    "MPL_Tempered_Glass": ("Glass/Tempered_Glass", "4 mm tempered glass panel",
                           {"Base Color": (0.75, 0.78, 0.82), "Roughness": 0.04, "IOR": 1.5, "Transmission Weight": 1.0,
                            "Specular IOR Level": 0.35}, {"glass": (0.3, 0.33, 0.38, 0.18)}),
    "MPL_Optical_Glass": ("Glass/Display_Glass", "coated optical glass (lens elements)",
                          {"Base Color": (0.9, 0.93, 1.0), "Roughness": 0.0, "IOR": 1.52, "Transmission Weight": 1.0,
                           "Specular IOR Level": 0.5}, {"glass": (0.2, 0.22, 0.3, 0.25)}),
    "MPL_LED": ("Emissive/LED", "LED indicator (cool white)",
                {"Base Color": (0.0, 0.0, 0.0), "Roughness": 0.3, "Emission Color": (0.55, 0.8, 1.0), "Emission Strength": 4.0}, {}),
    "MPL_Emissive_Screen": ("Emissive/Screen_Emission", "emissive display surface (content image set per asset)",
                            {}, {"screen": True}),
    "MPL_Spark_Grille_Perforated": ("Metals/Gold", "champagne gold front grille with procedural perforation mask",
                                    {"Base Color": (0.57, 0.434, 0.233), "Roughness": 0.34, "Metallic": 1.0}, {"perforation": (0.002, 0.3)}),
}


def _bsdf(m):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return nt, b


def _set(b, inputs):
    for k, v in inputs.items():
        b.inputs[k].default_value = (*v, 1.0) if isinstance(v, tuple) and len(v) == 3 else v


def _objcoord(nt, scale):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _normal_chain(nt, b, height_socket, strength, distance, bevel=None):
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, bump.inputs["Height"])
    if bevel:
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.inputs["Radius"].default_value = bevel
        nt.links.new(bv.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return bump


def perforation_group():
    """Node group: Vector (object space, m), Pitch (m), Ratio (hole radius / pitch) -> Mask (1 = hole), square-staggered."""
    g = bpy.data.node_groups.get("MPL_Perforation_Mask")
    if g:
        return g
    g = bpy.data.node_groups.new("MPL_Perforation_Mask", "ShaderNodeTree")
    g.interface.new_socket("Vector", in_out="INPUT", socket_type="NodeSocketVector")
    s = g.interface.new_socket("Pitch", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.002
    s = g.interface.new_socket("Ratio", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.3
    g.interface.new_socket("Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")
    N, L = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(gi.outputs["Vector"], sep.inputs[0])

    def m(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        L.new(a, n.inputs[0]) if not isinstance(a, float) else n.inputs[0].__setattr__("default_value", a)
        if b is not None:
            L.new(b, n.inputs[1]) if not isinstance(b, float) else n.inputs[1].__setattr__("default_value", b)
        return n.outputs[0]
    u = m("DIVIDE", sep.outputs["X"], gi.outputs["Pitch"])
    v = m("DIVIDE", sep.outputs["Z"], gi.outputs["Pitch"])
    row = m("FLOOR", v)
    u = m("ADD", u, m("MULTIPLY", m("FRACT", m("MULTIPLY", row, 0.5)), 1.0))      # stagger every other row by half a pitch
    fu = m("SUBTRACT", m("FRACT", u), 0.5)
    fv = m("SUBTRACT", m("FRACT", v), 0.5)
    d = m("SQRT", m("ADD", m("MULTIPLY", fu, fu), m("MULTIPLY", fv, fv)))
    L.new(m("LESS_THAN", d, gi.outputs["Ratio"]), go.inputs["Mask"])
    g["mp_library_version"] = LIB_VERSION
    return g


def build(name):
    fam, desc, inputs, ex = SPECS[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if ex.get("screen"):
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV_Content"
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.name = "MP_Screen_Content"
        b.inputs["Base Color"].default_value = (0.005, 0.005, 0.006, 1)
        b.inputs["Roughness"].default_value = 0.3                  # matte anti-glare coating
        b.inputs["Specular IOR Level"].default_value = 0.3
        b.inputs["Emission Strength"].default_value = 1.0
        nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
        m.diffuse_color = (0.05, 0.06, 0.08, 1)
    else:
        nt, b = _bsdf(m)
        _set(b, inputs)
        if "rough_noise" in ex:
            lo, hi = ex["rough_noise"]
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
            nt.links.new(_objcoord(nt, (800, 800, 800)), nz.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
            nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        if ex.get("brushed"):
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4
            nt.links.new(_objcoord(nt, (6000, 40, 40)), nz.inputs["Vector"])
            _normal_chain(nt, b, nz.outputs["Fac"], 0.05, 0.00002, ex.get("bevel"))
        elif "micro_bump" in ex:
            sc, st = ex["micro_bump"]
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
            nt.links.new(_objcoord(nt, (sc, sc, sc)), nz.inputs["Vector"])
            _normal_chain(nt, b, nz.outputs["Fac"], st, 0.00002)
        elif ex.get("braid"):
            w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = "DIAGONAL"
            w.inputs["Scale"].default_value = 1.0; w.inputs["Distortion"].default_value = 0.0
            nt.links.new(_objcoord(nt, (2000, 2000, 2000)), w.inputs["Vector"])
            _normal_chain(nt, b, w.outputs["Fac"], 0.3, 0.0002)
        elif ex.get("weave"):
            mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
            vec = _objcoord(nt, (1250, 1250, 1250))
            for i, d in enumerate(("X", "Y")):
                w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = d
                w.inputs["Scale"].default_value = 1.0; w.inputs["Distortion"].default_value = 0.0
                nt.links.new(vec, w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], mul.inputs[i])
            _normal_chain(nt, b, mul.outputs["Value"], 0.25, 0.0003)
        elif "perforation" in ex:
            pitch, ratio = ex["perforation"]
            grp = nt.nodes.new("ShaderNodeGroup"); grp.node_tree = perforation_group()
            grp.inputs["Pitch"].default_value, grp.inputs["Ratio"].default_value = pitch, ratio
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object"], grp.inputs["Vector"])
            for sock, a_, b_ in (("Base Color", (0.57, 0.434, 0.233, 1), (0.004, 0.003, 0.002, 1)), ("Metallic", 1.0, 0.0), ("Roughness", 0.34, 0.8)):
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA" if sock == "Base Color" else "FLOAT"
                ins = [s for s in mx.inputs if s.enabled]
                nt.links.new(grp.outputs["Mask"], ins[0])
                ins[1].default_value, ins[2].default_value = a_, b_
                nt.links.new([s for s in mx.outputs if s.enabled][0], b.inputs[sock])
            inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
            nt.links.new(grp.outputs["Mask"], inv.inputs[1])
            _normal_chain(nt, b, inv.outputs[0], 0.6, 0.0004)
        elif ex.get("bevel"):
            bv = nt.nodes.new("ShaderNodeBevel")
            bv.inputs["Radius"].default_value = ex["bevel"]
            nt.links.new(bv.outputs["Normal"], b.inputs["Normal"])
        if "glass" in ex:
            for attr, val in GLASS_EEVEE:
                try:
                    setattr(m, attr, val)
                except (AttributeError, TypeError):
                    pass
            m.use_backface_culling = False
            m.diffuse_color = ex["glass"]
        else:
            bc = inputs.get("Base Color", (0.05, 0.05, 0.05))
            m.diffuse_color = (*bc, 1.0)
        m.metallic = inputs.get("Metallic", 0.0)
        m.roughness = inputs.get("Roughness", 0.5)
    m["mp_library_version"] = LIB_VERSION
    m["mp_family"] = fam
    m["mp_description"] = desc
    return m


def build_all():
    return {n: build(n) for n in SPECS}


def link_library(lib_path):
    """Link every MPL_* material from the library file (relative path); returns {name: material}."""
    lib_path = Path(lib_path)
    with bpy.data.libraries.load(str(lib_path), link=True, relative=True) as (src, dst):
        dst.materials = [n for n in src.materials if n.startswith("MPL_")]
    return {m.name: m for m in bpy.data.materials if m.library and Path(bpy.path.abspath(m.library.filepath)).resolve() == lib_path.resolve()}


def _sheet(path):
    import math
    sc = bpy.context.scene
    names = list(SPECS)
    cols = 5
    for i, n in enumerate(names):
        x, z = (i % cols) * 0.3, -(i // cols) * 0.3
        if n == "MPL_Emissive_Screen":
            bpy.ops.mesh.primitive_plane_add(size=0.22, location=(x, 0, z), rotation=(math.radians(90), 0, 0))
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(x, 0, z), segments=48, ring_count=24)
            bpy.ops.object.shade_smooth()
        bpy.context.object.data.materials.append(bpy.data.materials[n])
    bpy.ops.object.camera_add(location=(0.6, -2.0, -0.3), rotation=(math.radians(90), 0, 0))
    cam = bpy.context.object; cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.6
    sc.camera = cam
    for loc, e in (((-0.5, -1.5, 0.8), 300), ((1.8, -1.2, -0.2), 120)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object; L.data.energy = e; L.data.size = 1.5
        L.rotation_euler = (bpy.context.object.location * -1).to_track_quat("-Z", "Y").to_euler()
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.08, 0.08, 0.09, 1)
    sc.render.engine = "BLENDER_EEVEE"
    try:
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet", default="")
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    if out.exists():
        sys.exit(f"REFUSED: {out} exists")
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mats = build_all()
    for m in mats.values():
        m.use_fake_user = True
    perforation_group().use_fake_user = True
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    manifest = {"library": out.name, "version": LIB_VERSION, "materials": {n: {"family": SPECS[n][0], "description": SPECS[n][1]} for n in SPECS},
                "node_groups": ["MPL_Perforation_Mask"], "textures": "none (procedural only)",
                "note": "Bevel nodes are for Cycles; EEVEE previews rely on geometric bevels. Not approved."}
    out.with_suffix(".json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print("LIBRARY_SAVED", out, len(mats))
    if a.sheet:
        Path(a.sheet).parent.mkdir(parents=True, exist_ok=True)
        _sheet(Path(a.sheet).resolve())
        print("SHEET", a.sheet)


if __name__ == "__main__":
    main()
