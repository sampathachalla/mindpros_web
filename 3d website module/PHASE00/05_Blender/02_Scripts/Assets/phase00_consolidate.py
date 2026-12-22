"""Phase 00.10: consolidate the master (organisation, shared material library, replaceable screen content, presets).

- Organisation: one root per asset; router and webcam move under 07_PERIPHERALS (ROUTER, WEBCAM); the stray empty
  import collection is removed; every object lives in exactly one collection.
- Material library: MPL_* materials are LINKED (relative path) from 04_Material_Library/MP_Material_Library_v002.blend;
  duplicates and same-family local materials are remapped to them (REMAP). The rest stay local and are tagged with
  their library family in 06_Master_Workstation/01_Layout/material_map.json.
- Screens: original replaceable content (no text, logos, credentials or numerical claims): Government = restrained
  blue map and infrastructure overview (portrait), Products = five software previews (landscape). The tower corner
  dashboard from 00.05 is kept. Manifest: 06_Master_Workstation/01_Layout/screen_content.json.
- Visibility presets (Core/visibility_presets.py): full / preview / detail:<root>; saved state = full.
- consolidate() is idempotent: it runs twice and the two results are compared (second assembly run).

blender -b --factory-startup --python phase00_consolidate.py -- --stage 10 --base <v018.blend> --out <vNNN.blend>
        --previews <dir> --report <json>
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Materials"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Core import project_paths as pp  # noqa: E402
from Core import visibility_presets as vp  # noqa: E402
import mp_material_library as mpl  # noqa: E402
import phase00_environment as env  # noqa: E402
import phase00_tower as tw  # noqa: E402
import phase00_devices as dev  # noqa: E402

ROOT = pp.ROOT
LIB = ROOT / "04_Material_Library/MP_Material_Library_v002.blend"
TEX = ROOT / "03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures"
LAYOUT = ROOT / "06_Master_Workstation/01_Layout"

REMAP = {
    "MP_Anodized_Black": "MPL_Black_Anodized_Metal", "MP_Black_Anodized": "MPL_Black_Anodized_Metal",
    "MP_Cable_Braid_Black": "MPL_Braided_Cable", "MP_Cable_Braided_Black": "MPL_Braided_Cable",
    "MP_Graphite_Matte": "MPL_Matte_Graphite", "MP_Champagne_Gold": "MPL_Champagne_Gold",
    "MP_Woven_Textile": "MPL_Woven_Textile", "MP_Optical_Glass": "MPL_Optical_Glass",
    "MP_Router_White_Polymer": "MPL_White_Polymer", "MP_White_PBT": "MPL_Textured_PBT",
    "MP_Spark_Grille": "MPL_Spark_Grille_Perforated",
}
PREVIEW_HIDE = {   # unseen circuitry and microgeometry (checked against a CAM_MASTER render below)
    "AST_006_Keyboard": ["AST_006_switches", "AST_006_stabilizers", "AST_006_pcb"],
    "AST_003_Codex_Micro": ["AST_003_switches", "AST_003_internals"],
    "AST_004_DGX_Spark": ["AST_004_internals_conceptual"],
    "AST_001_Processor": ["AST_001_cpu_die", "AST_001_cpu_lid", "AST_001_cpu_socket", "AST_001_cpu_socket_lever",
                          "AST_001_cpu_substrate", "AST_001_cpu_tim"],
}
FAMILY_KEYS = [("Glass", "Glass"), ("Gold", "Metals/Gold"), ("Copper", "Metals/Copper"), ("Nickel", "Metals/Stainless_Steel"),
               ("Steel", "Metals/Stainless_Steel"), ("Alumin", "Metals/Brushed_Aluminum"), ("Silver", "Metals/Brushed_Aluminum"),
               ("Gunmetal", "Metals/Painted_Metal"), ("PBT", "Plastics/Keycap_Plastic"), ("Keycap", "Plastics/Keycap_Plastic"),
               ("Legend", "Plastics/Keycap_Plastic"), ("Cable", "Environment/Fabric"), ("Felt", "Environment/Fabric"),
               ("Stitch", "Environment/Fabric"), ("Rubber", "Environment/Rubber"), ("Sole", "Environment/Rubber"),
               ("Screen", "Emissive/Screen_Emission"), ("LED", "Emissive/LED"), ("Light", "Emissive/LED"),
               ("Indicator", "Emissive/LED"), ("PCB", "Electronics/PCB"), ("Chip", "Electronics/Silicon"),
               ("Silicon", "Electronics/Silicon"), ("Die", "Electronics/Silicon"), ("Wood", "Environment/Wood"),
               ("Slat", "Environment/Wood"), ("Wall", "Environment/Desk_Surface"), ("Floor", "Environment/Desk_Surface"),
               ("Anodized", "Metals/Anodized_Aluminum"), ("Black", "Plastics/Matte_Plastic"), ("White", "Plastics/Matte_Plastic")]


# ================================================================ screen content (numpy, rows from the top)
def _canvas(w, h, top, bottom):
    img = np.zeros((h, w, 4), np.float32)
    g = np.linspace(0, 1, h)[:, None]
    for c in range(3):
        img[..., c] = top[c] + (bottom[c] - top[c]) * g
    img[..., 3] = 1
    return img


def _rect(img, x0, y0, x1, y1, col, a=1.0):
    s = img[int(y0):int(y1), int(x0):int(x1), :3]
    s[:] = s * (1 - a) + np.array(col) * a


def _rr(img, x0, y0, x1, y1, r, col, a=1.0):
    tw.rrect(img, int(x0), int(y0), int(x1), int(y1), int(r), col, a)


def _disc(img, cx, cy, r, col, a=1.0):
    h, w = img.shape[:2]
    x0, x1, y0, y1 = max(0, int(cx - r - 1)), min(w, int(cx + r + 2)), max(0, int(cy - r - 1)), min(h, int(cy + r + 2))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(r + 0.5 - np.hypot(xx - cx, yy - cy), 0, 1) * a
    s = img[y0:y1, x0:x1, :3]
    s[:] = s * (1 - m[..., None]) + np.array(col) * m[..., None]


def _ring(img, cx, cy, r, t, frac, col, back):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy)
    ring = (d > r - t) & (d < r)
    img[ring, :3] = back
    ang = (np.arctan2(xx - cx, -(yy - cy)) / (2 * np.pi)) % 1.0
    img[ring & (ang < frac), :3] = col


def _line(img, p, q, wd, col, a=1.0):
    h, w = img.shape[:2]
    (x0, y0), (x1, y1) = p, q
    bx0, bx1 = max(0, int(min(x0, x1) - wd - 1)), min(w, int(max(x0, x1) + wd + 2))
    by0, by1 = max(0, int(min(y0, y1) - wd - 1)), min(h, int(max(y0, y1) + wd + 2))
    if bx1 <= bx0 or by1 <= by0:
        return
    yy, xx = np.mgrid[by0:by1, bx0:bx1]
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1e-9
    t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
    d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
    m = np.clip(wd / 2 + 0.5 - d, 0, 1) * a
    s = img[by0:by1, bx0:bx1, :3]
    s[:] = s * (1 - m[..., None]) + np.array(col) * m[..., None]


def _poly(img, pts, wd, col, a=1.0):
    for p, q in zip(pts[:-1], pts[1:]):
        _line(img, p, q, wd, col, a)


def government_overview(w=576, h=1024):
    """Restrained blue map and infrastructure overview: generic land shapes, network nodes, status tiles. No text."""
    rng = np.random.default_rng(11)
    img = _canvas(w, h, (0.01, 0.02, 0.05), (0.02, 0.05, 0.12))
    _rr(img, 16, 14, w - 16, 52, 10, (0.04, 0.09, 0.22))
    for i in range(4):
        _rr(img, 30 + i * 70, 26, 86 + i * 70, 40, 6, (0.12, 0.3, 0.7) if i == 0 else (0.07, 0.14, 0.3))
    _disc(img, w - 40, 33, 8, (0.2, 0.8, 0.45))
    # map panel
    X0, Y0, X1, Y1 = 16, 70, w - 16, 600
    _rr(img, X0, Y0, X1, Y1, 14, (0.02, 0.05, 0.13))
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    for gx in range(X0 + 24, X1, 32):
        img[Y0 + 8:Y1 - 8, gx, :3] = img[Y0 + 8:Y1 - 8, gx, :3] * 0.6 + np.array((0.05, 0.1, 0.22)) * 0.4
    for gy in range(Y0 + 24, Y1, 32):
        img[gy, X0 + 8:X1 - 8, :3] = img[gy, X0 + 8:X1 - 8, :3] * 0.6 + np.array((0.05, 0.1, 0.22)) * 0.4
    field = np.zeros_like(xx)
    for _ in range(11):
        cx, cy = rng.uniform(X0 + 60, X1 - 60), rng.uniform(Y0 + 60, Y1 - 60)
        sx, sy = rng.uniform(35, 95), rng.uniform(30, 80)
        field += rng.uniform(0.6, 1.0) * np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2))
    coarse = rng.random((12, 10)).astype(np.float32)
    ry = np.linspace(0, coarse.shape[0] - 1, Y1 - Y0)
    rx = np.linspace(0, coarse.shape[1] - 1, X1 - X0)
    tmp = np.array([np.interp(rx, np.arange(coarse.shape[1]), row) for row in coarse])
    noise = np.array([np.interp(ry, np.arange(coarse.shape[0]), col) for col in tmp.T]).T
    land = (field + 0.25 * noise) > 0.62
    land[:10, :] = land[-10:, :] = False
    land[:, :10] = land[:, -10:] = False
    sub = img[Y0:Y1, X0:X1, :3]
    sub[land] = (0.05, 0.14, 0.32)
    core = land & np.roll(land, 2, 0) & np.roll(land, -2, 0) & np.roll(land, 2, 1) & np.roll(land, -2, 1)
    sub[land & ~core] = (0.22, 0.5, 0.9)
    ly, lx = np.nonzero(core)
    pick = rng.choice(len(ly), 9, replace=False)
    nodes = sorted([(float(lx[i] + X0), float(ly[i] + Y0)) for i in pick], key=lambda p: p[1])
    hub = nodes[4]
    for n in nodes:
        if n is not hub:
            _line(img, hub, n, 1.6, (0.2, 0.6, 1.0), 0.55)
    _poly(img, nodes[:4], 1.2, (0.3, 0.75, 1.0), 0.45)
    for i, (x, y) in enumerate(nodes):
        _disc(img, x, y, 13, (0.15, 0.45, 0.9), 0.22)
        _disc(img, x, y, 6, (0.45, 0.85, 1.0) if i != 6 else (1.0, 0.72, 0.15))
    _disc(img, hub[0], hub[1], 9, (0.7, 0.92, 1.0))
    # infrastructure tiles
    tw_ = (w - 32 - 2 * 12) // 3
    for i, frac in enumerate((0.72, 0.46, 0.88)):
        x0 = 16 + i * (tw_ + 12)
        _rr(img, x0, 620, x0 + tw_, 740, 12, (0.04, 0.09, 0.24))
        _ring(img, x0 + tw_ / 2, 680, 38, 8, frac, (0.2, 0.7, 1.0), (0.08, 0.16, 0.36))
        _disc(img, x0 + tw_ / 2, 680, 10, (0.12, 0.3, 0.7))
    for i in range(5):
        y0 = 760 + i * 38
        _rr(img, 16, y0, w - 16, y0 + 30, 8, (0.035, 0.08, 0.21), 0.95)
        _disc(img, 36, y0 + 15, 6, (0.2, 0.85, 0.45) if i != 2 else (1.0, 0.7, 0.15))
        _rr(img, 56, y0 + 10, 56 + int((w - 120) * (0.35 + 0.12 * ((i * 3) % 5))), y0 + 20, 5, (0.2, 0.42, 0.85))
    _rr(img, 16, 960, w - 16, 1008, 10, (0.03, 0.07, 0.19))
    vals = 984 - 18 * np.sin(np.linspace(0, 5.5, 40)) * np.linspace(0.5, 1.0, 40) - 6 * rng.random(40)
    _poly(img, [(28 + i * (w - 56) / 39, float(v)) for i, v in enumerate(vals)], 2.0, (0.3, 0.8, 1.0))
    return np.clip(img, 0, 0.92)


def products_software(w=1024, h=576):
    """Five original software previews (analytics, AI assistant, code editor, project board, staffing). No text."""
    rng = np.random.default_rng(5)
    img = _canvas(w, h, (0.015, 0.02, 0.035), (0.02, 0.03, 0.05))
    _rect(img, 0, 0, w, 40, (0.035, 0.05, 0.09))
    for i in range(5):
        _rr(img, 16 + i * 110, 11, 112 + i * 110, 29, 8, (0.1, 0.4, 0.9) if i == 0 else (0.07, 0.1, 0.18))
    card = (0.05, 0.07, 0.12)
    C = [(16, 52, 336, 300), (352, 52, 672, 300), (688, 52, 1008, 300), (16, 316, 504, 560), (520, 316, 1008, 560)]
    for (x0, y0, x1, y1) in C:
        _rr(img, x0, y0, x1, y1, 12, card)
        _rr(img, x0 + 12, y0 + 12, x0 + 110, y0 + 24, 6, (0.12, 0.16, 0.26))
        _disc(img, x1 - 20, y0 + 18, 5, (0.25, 0.75, 0.5))
    # 1 analytics
    x0, y0, x1, y1 = C[0]
    for i in range(3):
        _rr(img, x0 + 12 + i * 102, y0 + 36, x0 + 104 + i * 102, y0 + 80, 8, (0.08, 0.12, 0.22))
        _rr(img, x0 + 22 + i * 102, y0 + 60, x0 + 60 + i * 102 + 10 * i, y0 + 70, 4, (0.2, 0.55, 0.95))
    vals = [0.4, 0.55, 0.5, 0.7, 0.62, 0.8, 0.74, 0.9, 0.85, 0.95]
    bw = (x1 - x0 - 24) / len(vals)
    for i, v in enumerate(vals):
        _rect(img, x0 + 12 + i * bw + 3, y1 - 14 - 120 * v, x0 + 12 + (i + 1) * bw - 3, y1 - 14, (0.12, 0.3, 0.6))
    _poly(img, [(x0 + 12 + (i + 0.5) * bw, y1 - 24 - 135 * v) for i, v in enumerate(vals)], 2.2, (0.2, 0.9, 0.8))
    # 2 AI assistant
    x0, y0, x1, y1 = C[1]
    yb = y0 + 38
    for i, (wd, right) in enumerate(((180, False), (150, True), (230, False), (120, True))):
        hb = 34 if i != 2 else 48
        bx0 = x1 - 14 - wd if right else x0 + 14
        _rr(img, bx0, yb, bx0 + wd, yb + hb, 10, (0.1, 0.35, 0.8) if right else (0.09, 0.13, 0.24))
        for k in range((hb - 10) // 12):
            _rr(img, bx0 + 10, yb + 9 + k * 12, bx0 + wd - 10 - 30 * (k % 2), yb + 14 + k * 12, 2, (0.75, 0.85, 1.0) if right else (0.45, 0.55, 0.75), 0.8)
        yb += hb + 10
    _rr(img, x0 + 12, y1 - 40, x1 - 12, y1 - 12, 10, (0.08, 0.11, 0.2))
    _disc(img, x1 - 28, y1 - 26, 9, (0.2, 0.55, 1.0))
    # 3 code editor
    x0, y0, x1, y1 = C[2]
    _rect(img, x0 + 12, y0 + 34, x1 - 12, y1 - 12, (0.03, 0.04, 0.07))
    _rect(img, x0 + 12, y0 + 34, x0 + 34, y1 - 12, (0.045, 0.06, 0.1))
    cols = [(0.7, 0.45, 0.95), (0.35, 0.65, 1.0), (0.45, 0.85, 0.55), (0.95, 0.65, 0.3), (0.6, 0.65, 0.75)]
    for i in range(17):
        y = y0 + 42 + i * 12
        ind = [0, 1, 1, 2, 2, 2, 1, 0, 0, 1, 2, 3, 3, 2, 1, 0, 0][i]
        x = x0 + 42 + 14 * ind
        _rect(img, x0 + 18, y + 2, x0 + 28, y + 5, (0.25, 0.28, 0.35))
        for s in range(int(rng.integers(1, 4))):
            ln = int(rng.integers(20, 70))
            if x + ln > x1 - 18:
                break
            _rr(img, x, y, x + ln, y + 6, 2, cols[int(rng.integers(0, 5))], 0.9)
            x += ln + 8
    # 4 project board
    x0, y0, x1, y1 = C[3]
    cw = (x1 - x0 - 24 - 3 * 10) / 4
    for c in range(4):
        cx0 = x0 + 12 + c * (cw + 10)
        _rr(img, cx0, y0 + 34, cx0 + cw, y1 - 12, 8, (0.035, 0.05, 0.09))
        for k in range([3, 4, 2, 3][c]):
            ky = y0 + 44 + k * 46
            _rr(img, cx0 + 6, ky, cx0 + cw - 6, ky + 38, 6, (0.09, 0.12, 0.2))
            _rect(img, cx0 + 6, ky, cx0 + cw - 6, ky + 3, [(0.3, 0.6, 1.0), (0.9, 0.65, 0.2), (0.3, 0.85, 0.55), (0.7, 0.45, 0.95)][c])
            _rr(img, cx0 + 12, ky + 12, cx0 + cw - 30, ky + 18, 3, (0.5, 0.58, 0.75))
            _rr(img, cx0 + 12, ky + 24, cx0 + cw / 2, ky + 29, 3, (0.32, 0.38, 0.5))
    # 5 staffing
    x0, y0, x1, y1 = C[4]
    for k in range(5):
        ry = y0 + 40 + k * 38
        _rr(img, x0 + 12, ry, x1 - 150, ry + 30, 8, (0.07, 0.1, 0.18))
        _disc(img, x0 + 30, ry + 15, 10, [(0.35, 0.6, 0.95), (0.6, 0.45, 0.9), (0.3, 0.8, 0.7), (0.9, 0.6, 0.35), (0.5, 0.7, 0.95)][k])
        _rr(img, x0 + 50, ry + 8, x0 + 150 + 15 * k, ry + 14, 3, (0.6, 0.68, 0.85))
        _rr(img, x0 + 50, ry + 18, x0 + 110, ry + 22, 2, (0.35, 0.4, 0.55))
        _rr(img, x1 - 230, ry + 10, x1 - 230 + int(60 + 15 * ((k * 2) % 5)), ry + 20, 5, (0.2, 0.55, 0.95))
    _ring(img, x1 - 76, (y0 + y1) / 2 + 10, 52, 14, 0.68, (0.25, 0.75, 1.0), (0.1, 0.16, 0.3))
    _disc(img, x1 - 76, (y0 + y1) / 2 + 10, 18, (0.12, 0.3, 0.65))
    return np.clip(img, 0, 0.9)


def save_texture(name, arr, status):
    path = TEX / f"{name}.png"
    im = bpy.data.images.get(name)
    if im is None and path.exists():
        im = bpy.data.images.load(str(path), check_existing=True)
        im.name = name
        im.filepath = bpy.path.relpath(str(path))
    elif im is None:
        h, w = arr.shape[:2]
        im = bpy.data.images.new(name, w, h, alpha=False)
        im.pixels.foreach_set(np.flipud(arr).ravel())
        im.filepath_raw = str(path)
        im.file_format = "PNG"
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save()
        im.source = "FILE"
        im.filepath = bpy.path.relpath(str(path))
        im.reload()
    im["mp_status"] = status
    return im


# ================================================================ consolidation (idempotent)
def organise():
    moved = {}
    per = bpy.data.collections["07_PERIPHERALS"]
    for root, sub in (("AST_008_Webcam", "WEBCAM"), ("AST_009_Router", "ROUTER")):
        c = bpy.data.collections.get(sub)
        if c is None:
            c = bpy.data.collections.new(sub)
            per.children.link(c)
        r = bpy.data.objects[root]
        objs = [r] + list(r.children_recursive)
        n = 0
        for o in objs:
            if list(o.users_collection) != [c]:
                for uc in list(o.users_collection):
                    uc.objects.unlink(o)
                c.objects.link(o)
                n += 1
        moved[root] = n
    stray = bpy.data.collections.get("mindpros-logo.svg")
    if stray is not None and not stray.objects and not stray.children:
        bpy.data.collections.remove(stray)
        moved["removed_empty_collection"] = "mindpros-logo.svg"
    return moved


def family_of(name):
    for key, fam in FAMILY_KEYS:
        if key.lower() in name.lower():
            return fam
    return "Local variant (no library family)"


def link_and_remap():
    lib = mpl.link_library(LIB)
    remapped = {}
    for old, new in REMAP.items():
        m = bpy.data.materials.get(old)
        if m is not None and not m.library:
            m.user_remap(lib[new])
            bpy.data.materials.remove(m)
            remapped[old] = new
    local = {}
    for m in bpy.data.materials:
        if m.library is None and m.users:
            m["mp_library_family"] = family_of(m.name)
            local[m.name] = m["mp_library_family"]
    return lib, remapped, local


def screens():
    gov = save_texture("SCR_Government_Overview_v001_576x1024", government_overview(), "REPLACEABLE_SCREEN_CONTENT_P00_10")
    prod = save_texture("SCR_Products_Software_v001_1024x576", products_software(), "REPLACEABLE_SCREEN_CONTENT_P00_10")
    out = {}
    for mat, im in (("MP_Screen_Government", gov), ("MP_Screen_Products", prod)):
        m = bpy.data.materials[mat]
        tex = m.node_tree.nodes["MP_Screen_Content"]
        old = tex.image
        tex.image = im
        b = env.principled(m)
        b.inputs["Roughness"].default_value = 0.3            # matte anti-glare coating (as MPL_Emissive_Screen v002)
        b.inputs["Specular IOR Level"].default_value = 0.3
        m["mp_library_base"] = "MPL_Emissive_Screen"
        m["mp_status"] = "WIP_P00_10 (replaceable original content)"
        out[mat] = (old.name if old else None, im.name)
    for t in [i for i in bpy.data.images if i.name.startswith("TEST_screen_grid") and i.users == 0]:
        bpy.data.images.remove(t)                       # files stay on disk (00.04 test cards)
    return out


def register_presets(scene):
    d = {"preview_hide": PREVIEW_HIDE, "devices": [r for r in (o.name for o in bpy.data.objects if "mp_ast_id" in o)],
         "saved_state": "full", "note": "visibility only; transforms are never changed"}
    scene["mp_visibility_presets"] = json.dumps(d)
    vp.apply(scene, "full")
    return d


def consolidate(scene):
    res = {"organise": organise()}
    lib, remapped, local = link_and_remap()
    res["linked"] = sorted(lib)
    res["remapped"] = remapped
    res["local"] = local
    res["screens"] = screens()
    res["presets"] = register_presets(scene)
    scene["mp_material_library"] = bpy.path.relpath(str(LIB))
    return res


def snapshot():
    r6 = lambda M: [round(v, 6) for row in M for v in row]  # noqa: E731
    anchors = bpy.data.collections.get("CONNECTION_ANCHORS")
    return {
        "count": len(bpy.data.objects),
        "roots": sorted((o["mp_ast_id"], o.name) for o in bpy.data.objects if "mp_ast_id" in o),
        "materials": {o.name: [s.material.name if s.material else None for s in o.material_slots] for o in bpy.data.objects if o.type in ("MESH", "CURVE")},
        "cameras": {o.name: r6(o.matrix_world) for o in bpy.data.objects if o.type == "CAMERA"},
        "sockets": {o.name: r6(o.matrix_world) for o in (anchors.all_objects if anchors else [])},
        "collections": {o.name: sorted(c.name for c in o.users_collection) for o in bpy.data.objects},
    }


def transforms():
    return {o.name: [round(v, 7) for row in o.matrix_world for v in row] for o in bpy.data.objects}


# ================================================================ stage
def stage_10(a, scene, check, rep):
    xf0 = transforms()
    res1 = consolidate(scene)
    snap1, xf1 = snapshot(), transforms()
    consolidate(scene)                                  # second assembly run
    snap2 = snapshot()
    diff = [k for k in snap1 if snap1[k] != snap2[k]]
    check("second assembly run preserves counts, IDs, material assignments, cameras, sockets and collections", not diff, diff)
    check("consolidation changes no object transform", xf0 == {k: v for k, v in xf1.items() if k in xf0} and set(xf0) == set(xf1),
          [k for k in xf0 if xf1.get(k) != xf0[k]][:10])

    # organisation
    O = bpy.data.objects
    multi = [o.name for o in O if len(o.users_collection) != 1]
    check("every object lives in exactly one collection", not multi, multi[:10])
    need = ["01_ENVIRONMENT", "02_PC_CABINET", "04_CODEX_MICRO", "05_DGX_SPARK", "06_DISPLAYS", "07_PERIPHERALS", "PHYSICAL_CABLES",
            "10_GLOBAL_LIGHTING", "11_GLOBAL_CAMERAS", "ROUTE_GUIDES", "13_VALIDATION_HELPERS"]
    check("collections for environment, devices, cables, lights, cameras, route guides and diagnostics exist",
          all(bpy.data.collections.get(n) for n in need), [n for n in need if not bpy.data.collections.get(n)])
    check("router and webcam organised under 07_PERIPHERALS", O["AST_009_Router"].users_collection[0].name == "ROUTER"
          and O["AST_008_Webcam"].users_collection[0].name == "WEBCAM", res1["organise"])
    ids = [o["mp_ast_id"] for o in O if "mp_ast_id" in o]
    check("17 asset roots, each ID exactly once", len(ids) == 17 and len(set(ids)) == 17, sorted(ids))
    chain, p_ = [], O["AST_001_Processor"].parent
    while p_ is not None:
        chain.append(p_.name)
        p_ = p_.parent
    check("AST-001 sits inside AST-002", "AST_002_PC_Tower" in chain, chain)
    pc = [o.name for o in O if o.name.startswith("AST_002_PC_Tower")]
    check("one PC tower (not duplicated)", len(pc) == 1, pc)
    pairs = [(o.name, O.get(o.name.replace("AST_005_", "AST_007_"))) for o in O["AST_005_Panel"].children_recursive
             if o.type == "MESH" and o.name.startswith("AST_005_dsp_")]
    shared = [n for n, g in pairs if g is not None and g.data == O[n].data]
    check("both displays share one panel model (mesh data)", len(shared) == len(pairs) > 0, [len(shared), len(pairs)])

    # materials
    lib = [m for m in bpy.data.materials if m.library]
    lp = lib[0].library.filepath if lib else ""
    check("library linked: 13 MPL materials via a relative path that resolves", len(lib) == 13 and lp.startswith("//")
          and Path(bpy.path.abspath(lp)).exists(), [len(lib), lp])
    check("remapped materials are gone and their library targets are used", all(bpy.data.materials.get(k) is None for k in REMAP)
          and all(bpy.data.materials[v].users > 0 for v in set(REMAP.values())), res1["remapped"])
    empty = [o.name for o in O if o.type in ("MESH", "CURVE") and (not o.material_slots or any(s.material is None for s in o.material_slots))]
    check("no empty material slots", not empty, empty[:10])
    inv, closed = [], 0
    for me in {o.data for o in O if o.type == "MESH"}:
        bm = bmesh.new()
        bm.from_mesh(me)
        if bm.edges and all(e.is_manifold for e in bm.edges):
            closed += 1
            if bm.calc_volume(signed=True) < -1e-12:
                inv.append(me.name)
        bm.free()
    check("normals: closed meshes face outward (signed volume > 0)", not inv, {"closed_meshes": closed, "inverted": inv[:15]})
    bad = [o.name for o in O if o.type == "MESH" and (min(abs(v) for v in o.matrix_world.to_scale()) < 1e-9 or o.matrix_world.determinant() < 0)]
    check("imported transforms valid (no zero or mirrored scale)", not bad, bad[:10])

    # screens
    def uv_world(ob, uvname):
        me = ob.data
        lay = (me.uv_layers.get(uvname) if uvname else None) or me.uv_layers.active
        best = {}
        for poly in me.polygons:
            for li in poly.loop_indices:
                uv = lay.data[li].uv
                for key in ((0, 0), (1, 0), (0, 1)):
                    d = (uv - Vector(key)).length
                    if key not in best or d < best[key][0]:
                        best[key] = (d, ob.matrix_world @ me.vertices[me.loops[li].vertex_index].co)
        return {k: v[1] for k, v in best.items()}
    uvres = {}
    for mat, uvname, right in (("MP_Screen_Products", "UV_Content", True), ("MP_Screen_Government", "UV_Content", True),
                               ("MP_Tower_Corner_Screen", None, False)):
        ob = next(o for o in O if o.type == "MESH" and any(s.material and s.material.name == mat for s in o.material_slots))
        wpt = uv_world(ob, uvname)
        up = (wpt[(0, 1)] - wpt[(0, 0)]).normalized().z
        rt = (wpt[(1, 0)] - wpt[(0, 0)]).normalized().x
        uvres[ob.name] = {"up_z": round(up, 3), "right_x": round(rt, 3), "ok": up > 0.9 and (rt > 0.9 if right else True)}
    check("screen UV orientation: content up = world up, right = world +x (monitors)", all(v["ok"] for v in uvres.values()), uvres)
    sz = {m: list(bpy.data.materials[m].node_tree.nodes["MP_Screen_Content"].image.size) for m in ("MP_Screen_Government", "MP_Screen_Products")}
    check("screen content sizes match the 00.04 screen aspects (576x1024 portrait, 1024x576 landscape)",
          sz == {"MP_Screen_Government": [576, 1024], "MP_Screen_Products": [1024, 576]}, sz)
    ref_used = [m.name for m in bpy.data.materials if m.node_tree and any(n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("00_master")
                                                                          for n in m.node_tree.nodes)]
    check("reference 00_master.webp is comparison only (no material uses it)", not ref_used, ref_used)

    # presets
    xa = transforms()
    hid0 = {o.name for o in O if o.hide_render}          # hidden by design (reserves, guides, unverified label)
    n_prev = vp.apply(scene, "preview")
    hid = [o.name for o in O if o.hide_render and o.name not in hid0]
    n_det = vp.apply(scene, "detail", device="AST_006_Keyboard")
    kb_ok = not bpy.data.objects["AST_006_switches"].hide_render and bpy.data.objects["AST_003_switches"].hide_render
    vp.apply(scene, "full")
    check("presets: preview hides microgeometry, detail shows only the inspected device, full restores; transforms fixed",
          n_prev > 0 and kb_ok and {o.name for o in O if o.hide_render} == hid0 and transforms() == xa,
          {"preview_hidden": len(hid), "detail_keyboard": kb_ok})
    # preview must not change the CAM_MASTER picture
    tmpd = Path(tempfile.mkdtemp())
    eng, rx, ry = scene.render.engine, scene.render.resolution_x, scene.render.resolution_y
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "MATERIAL"
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    pix = {}
    for nm in ("full", "preview"):
        vp.apply(scene, nm)
        scene.render.filepath = str(tmpd / f"{nm}.png")
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(tmpd / f"{nm}.png"))
        pix[nm] = np.array(im.pixels[:], np.float32).reshape(-1, 4)[:, :3]
        bpy.data.images.remove(im)
    vp.apply(scene, "full")
    scene.render.engine, scene.render.resolution_x, scene.render.resolution_y = eng, rx, ry
    frac = float((np.abs(pix["full"] - pix["preview"]).max(axis=1) > 0.03).mean())
    shutil.rmtree(tmpd, ignore_errors=True)
    check("preview preset leaves the CAM_MASTER image unchanged (< 0.1 % pixels differ)", frac < 0.001, round(100 * frac, 4))

    # records
    LAYOUT.mkdir(parents=True, exist_ok=True)
    (LAYOUT / "material_map.json").write_text(json.dumps({
        "library": bpy.path.relpath(str(LIB)), "library_version": mpl.LIB_VERSION, "linked": res1["linked"],
        "remapped_to_library": res1["remapped"], "local_materials_by_family": res1["local"],
        "note": "local materials keep per-asset tuning (colour variants, glass set by tw.glass_setup); remap more as assets are revised"}, indent=1), encoding="utf-8")
    (LAYOUT / "visibility_presets.json").write_text(json.dumps(res1["presets"], indent=1), encoding="utf-8")
    (LAYOUT / "screen_content.json").write_text(json.dumps({
        "replaceable": {
            "AST-007 Government (portrait)": {"material": "MP_Screen_Government", "node": "MP_Screen_Content", "uv": "UV_Content",
                                              "image": f"03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures/SCR_Government_Overview_v001_576x1024.png",
                                              "content": "restrained blue map and infrastructure overview (generic shapes, no text)"},
            "AST-005 Products (landscape)": {"material": "MP_Screen_Products", "node": "MP_Screen_Content", "uv": "UV_Content",
                                             "image": f"03_Asset_Library/05_Displays/DSP-005_Display_Surfaces/06_Textures/SCR_Products_Software_v001_1024x576.png",
                                             "content": "five software previews: analytics, AI assistant, code editor, project board, staffing"},
            "AST-002 tower corner screen": {"material": "MP_Tower_Corner_Screen",
                                            "image": "03_Asset_Library/02_PC_Cabinet/CAB-001_HYTE_Y70_Touch_Infinite/06_Textures/AST002_corner_dashboard_360x1260.png",
                                            "content": "operational indicators (00.05)"}},
        "rules": "replace the image file or the node's image; keep size/aspect; no invented credentials, numerical claims or third-party logos",
        "status": "not approved"}, indent=1), encoding="utf-8")
    (LAYOUT / "scene_organisation.json").write_text(json.dumps({
        "roots": {o.name: {"id": o["mp_ast_id"], "collection": o.users_collection[0].name, "parent": o.parent.name if o.parent else None}
                  for o in O if "mp_ast_id" in o},
        "changes": res1["organise"]}, indent=1), encoding="utf-8")
    rep["measures"] = {"linked": len(res1["linked"]), "remapped": len(res1["remapped"]), "local_materials": len(res1["local"]),
                       "materials_total": len(bpy.data.materials), "preview_hidden_objects": len(hid)}
    rep["anchor_names"] = ["CAM_MASTER"]

    def views(shot, vcam, hide):
        shot("front_master_eevee")
        def centre(names):
            pts = env.world_bbox([O[n] for n in names])
            return sum(pts, Vector()) / len(pts)
        c = centre(["AST_005_Screen", "AST_007_Screen"])
        vcam("CAM_VALIDATE_SCREENS", tuple(c + Vector((0.0, -1.05, 0.02))), tuple(c), 35)
        shot("screens_eevee")
        g = centre(["AST_004_spark_grille"])
        vcam("CAM_VALIDATE_SPARK", tuple(g + Vector((0.05, -0.22, 0.06))), tuple(g), 50)
        shot("spark_grille_macro_eevee")
        k = centre(["AST_006_kb_knob"])
        vcam("CAM_VALIDATE_KEYS", tuple(k + Vector((-0.12, -0.2, 0.12))), tuple(k + Vector((-0.12, 0, 0))), 50)
        shot("keycaps_macro_eevee")
    return views


dev.STAGES["10"] = ("P00-10", stage_10)


def reopen_test_copy(out_path, report_path):
    """Copy the saved master next to itself, open the copy, verify dependencies, then delete the copy."""
    out_path = Path(out_path).resolve()
    copy = out_path.with_name(out_path.stem + "_REOPEN_TEST.blend")
    shutil.copy2(out_path, copy)
    bpy.ops.wm.open_mainfile(filepath=str(copy))
    libs = [l.filepath for l in bpy.data.libraries if not Path(bpy.path.abspath(l.filepath)).exists()]
    imgs = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    absolute = [x.filepath for x in list(bpy.data.libraries) + [i for i in bpy.data.images if i.source == "FILE"] if not x.filepath.startswith("//")]
    roots = len([o for o in bpy.data.objects if "mp_ast_id" in o])
    linked = len([m for m in bpy.data.materials if m.library])
    n = len(bpy.data.objects)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    copy.unlink()
    for extra in (copy.with_suffix(".blend1"),):
        if extra.exists():
            extra.unlink()
    rep = json.loads(Path(report_path).read_text(encoding="utf-8"))
    ok = not libs and not imgs and not absolute and roots == 17 and linked == len(set(REMAP.values())) and n == rep.get("object_count")
    rep["checks"].append({"check": "test copy closes/reopens: linked library (every used MPL material) and textures resolve, relative paths, 17 roots, same count",
                          "pass": ok, "value": {"missing_libs": libs, "missing_images": imgs, "absolute": absolute, "roots": roots,
                                                "linked_materials": linked, "objects": n}})
    rep["all_pass"] = all(c["pass"] for c in rep["checks"])
    Path(report_path).write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print("CHK", "PASS" if ok else "FAIL", rep["checks"][-1]["check"], rep["checks"][-1]["value"])
    print("CHK ALL", "PASS" if rep["all_pass"] else "FAIL")


if __name__ == "__main__":
    dev.main()
    args = pp.script_args()
    reopen_test_copy(args[args.index("--out") + 1], args[args.index("--report") + 1])
