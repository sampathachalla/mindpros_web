"""Build the processor's internal layers from reference NB-13: carrier, silicon die and thermal layer.

Import it from a scene step that already has the processor. It adds objects and does not save. Every part hangs from a
PROC_MOUNT_ empty on the processor axis, so each layer moves and turns on its own. Front is the corner toward (-x, -y).
"""
import random

import bpy

from mp_build import Surface, boxes, plate, rounded, strips

if "PROC_DIE_BODY" in bpy.data.objects:
    raise SystemExit("This file already contains the processor internals")

PARTS = "PROCESSOR_INTERNALS"
DIE = 0.90       # half the die width
TOP = 0.112      # die surface above its mount; the etched detail ends below the thermal layer at 0.12
CORE, GAP, NOTCH, EDGE = 0.27, 0.09, 0.36, 0.71  # floorplan lines, measured from the die center
QUADRANTS = {"LEFT": (-1, 1), "REAR": (1, 1), "RIGHT": (1, -1), "MEMORY": (-1, -1)}
existing = set(bpy.data.objects)
carrier, die, thermal = (bpy.data.objects[f"PROC_MOUNT_{n}"] for n in ("DIE_SUBSTRATE", "SILICON_DIE", "THERMAL_INTERFACE"))
material = bpy.data.materials
rng = random.Random(13)


# ---------- materials ----------

def iridescent(name, metallic, rough, gain, tone):
    """Thin-film color that shifts with the viewing angle and slowly across the die."""
    surface = Surface(name, (0.02, 0.04, 0.1), metallic, rough)
    facing = surface.nodes.new("ShaderNodeLayerWeight")
    facing.inputs["Blend"].default_value = 0.5
    level = surface.math("ADD", surface.math("MULTIPLY", facing.outputs["Facing"], 0.9),
                         surface.math("MULTIPLY", surface.math("SUBTRACT", surface.noise(0.9, detail=1), 0.5), 1.3))
    if tone:
        level = surface.math("ADD", level, surface.math("MULTIPLY", surface.attribute("tone", "GEOMETRY"), 0.22))
    ramp = surface.nodes.new("ShaderNodeValToRGB")
    stops = ((0.0, (0.030, 0.045, 0.110)), (0.25, (0.020, 0.080, 0.190)), (0.45, (0.025, 0.150, 0.180)),
             (0.65, (0.085, 0.070, 0.200)), (0.9, (0.190, 0.140, 0.090)))
    for i, (position, color) in enumerate(stops):
        stop = ramp.color_ramp.elements[i] if i < 1 else ramp.color_ramp.elements.new(position)
        stop.position, stop.color = position, (*(c * gain for c in color), 1)
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[-1])  # the default white stop
    surface.links.new(level, ramp.inputs[0])
    surface.links.new(ramp.outputs[0], surface.shader.inputs["Base Color"])
    return surface.mat


SILICON = iridescent("MAT_DIE_SILICON", 0.9, 0.12, 1.0, False)
LOGIC = iridescent("MAT_DIE_LOGIC", 0.85, 0.26, 1.9, True)
sheet = Surface("MAT_THERMAL_INTERFACE", (0.42, 0.43, 0.45), 0.9, 0.45)
sheet.rough(sheet.noise(5), 0.38, 0.52)
sheet.bump(sheet.noise(40, detail=2), 0.08)


# ---------- carrier ----------

plate("PROC_CARRIER", [rounded(2.60, 2.60, 0.10, 1)], 0.001, 0.098, material["MAT_PROC_GRAPHITE"], PARTS, carrier, 0.006)
for i, z in enumerate((0.030, 0.062)):
    plate(f"PROC_CARRIER_LINE_{i + 1}", [rounded(2.604, 2.604, 0.101, 1)], z, z + 0.005, material["MAT_COPPER_MASKED"], PARTS, carrier)
plate("PROC_DIE_UNDERFILL", [rounded(1.87, 1.87, 0.03), rounded(1.802, 1.802, 0.002, 1)], 0.097, 0.110, material["MAT_CERAMIC_DARK"], PARTS, carrier)


def turned(side, t, out):
    """A point on one of the four sides: t runs along it, out is the distance from the center."""
    return ((t, -out), (out, t), (t, out), (-out, t))[side]


def sized(side, along, outward):
    return (along, outward) if side % 2 == 0 else (outward, along)


pads, bodies, caps = [], [], []
for side in range(4):
    pads += [((*turned(side, (i - 17.5) * 0.058, 1.215), 0.0995), (*sized(side, 0.034, 0.050), 0.005), 0) for i in range(36)]
    for t in (-0.86, -0.70, -0.54, -0.16, 0.0, 0.16, 0.54, 0.70, 0.86):
        bodies.append(((*turned(side, t, 1.075), 0.117), (*sized(side, 0.046, 0.050), 0.040), 0))
        caps += [((*turned(side, t + e * 0.031, 1.075), 0.117), (*sized(side, 0.016, 0.052), 0.042), 0) for e in (-1, 1)]
boxes("PROC_CARRIER_PADS", pads, material["MAT_GOLD"], PARTS, carrier)
boxes("PROC_CARRIER_CAPACITORS", bodies, material["MAT_CERAMIC_CAPACITOR"], PARTS, carrier, 0.003)
boxes("PROC_CARRIER_CAPACITOR_ENDS", caps, material["MAT_SILVER"], PARTS, carrier, 0.003)


# Surfaces that only show once the layers separate: solder pads below the die and the carrier, and a plate that
# carries the lower contacts, which stay in the socket.
seat, lower = (bpy.data.objects[f"PROC_LAYER_{n}"] for n in ("SUBSTRATE", "CONTACTS"))
boxes("PROC_DIE_LANDING", [(((i - 11.5) * 0.07, (j - 11.5) * 0.07, 0.0985), (0.034, 0.034, 0.002), 0)
                           for i in range(24) for j in range(24)], material["MAT_GOLD"], PARTS, carrier)
boxes("PROC_CARRIER_LANDING", [(((i - 11.5) * 0.10, (j - 11.5) * 0.10, 0.1600), (0.050, 0.050, 0.0016), 0)
                               for i in range(24) for j in range(24)], material["MAT_GOLD"], PARTS, seat)
plate("PROC_CONTACT_PLATE", [rounded(4.30, 4.30, 0.14, 1)], -0.024, -0.0115, material["MAT_CERAMIC_DARK"], PARTS, lower)


# ---------- silicon die ----------

plate("PROC_DIE_BODY", [rounded(2 * DIE, 2 * DIE, 0.002, 1)], 0, TOP, SILICON, PARTS, die)


def split(x0, y0, x1, y1, smallest, ratio):
    """Divide a rectangle into blocks. ratio above 1 prefers tall blocks, below 1 prefers wide ones."""
    w, h = x1 - x0, y1 - y0
    across = w * ratio > h
    length = w if across else h
    if length < 2 * smallest or (length < 5 * smallest and rng.random() < 0.18):
        return [(x0, y0, x1, y1)]
    cut = rng.uniform(0.35, 0.65) * length
    if across:
        return split(x0, y0, x0 + cut, y1, smallest, ratio) + split(x0 + cut, y0, x1, y1, smallest, ratio)
    return split(x0, y0, x1, y0 + cut, smallest, ratio) + split(x0, y0 + cut, x1, y1, smallest, ratio)


def tiles(x0, y0, x1, y1, n, m):
    w, h = (x1 - x0) / n, (y1 - y0) / m
    return [(x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h) for i in range(n) for j in range(m)]


def etched(name, areas, sign=(1, 1), gap=0.006):
    items = []
    for x0, y0, x1, y1, tone in areas:
        height = rng.uniform(0.0015, 0.004)
        items.append((((x0 + x1) / 2 * sign[0], (y0 + y1) / 2 * sign[1], TOP - 0.001 + height / 2),
                      (x1 - x0 - gap, y1 - y0 - gap, height), tone))
    return boxes(name, items, LOGIC, PARTS, die, 0, "tone")


def toned(areas, low, high):
    return [(*a, rng.uniform(low, high)) for a in areas]


inner, outer, middle = 0.105, 0.695, 0.50
for name, smallest, ratio in (("LEFT", 0.026, 1.0), ("REAR", 0.030, 0.45), ("RIGHT", 0.030, 2.2)):
    # Regular arrays in the outer and side corners, irregular logic between them.
    arrays = tiles(middle, middle, outer, outer, 3, 3) + tiles(middle, inner, outer, 0.27, 3, 3) + tiles(inner, middle, 0.27, outer, 3, 3)
    logic = [b for area in ((0.375, 0.28, 0.69, 0.49), (0.28, 0.375, 0.37, 0.49), (0.28, 0.50, 0.49, outer), (inner, 0.375, 0.27, 0.49),
                            (0.375, inner, 0.49, 0.27)) for b in split(*area, smallest, ratio)]
    etched(f"PROC_DIE_REGION_{name}", toned(arrays, 0.0, 0.12) + toned(logic, 0.25, 1.0), QUADRANTS[name])
memory = [t for x in (0.13, 0.42) for y in (0.13, 0.42) if (x, y) != (0.13, 0.13) for t in tiles(x, y, x + 0.265, y + 0.265, 4, 3)]
memory += tiles(0.375, 0.10, 0.415, 0.69, 1, 14)[7:] + [t for t in tiles(0.10, 0.375, 0.69, 0.415, 14, 1)[8:]]
etched("PROC_DIE_MEMORY", toned(memory, 0.75, 1.0), QUADRANTS["MEMORY"], 0.010)
c = CORE - 0.02
center = [(-0.07, -0.07, 0.07, 0.07)]
around = [(-c, -c, -0.08, 0.08), (-c, 0.08, 0.08, c), (0.08, -0.08, c, c), (-0.08, -c, c, -0.08)]
etched("PROC_DIE_CORE", toned(tiles(*center[0], 5, 5), 0.8, 1.0) + toned([b for a in around for b in split(*a, 0.024, 1.0)], 0.1, 0.9), gap=0.005)


# ---------- copper, pads and alignment marks ----------

def loop(points):
    """Closed outline that starts and ends in the middle of its first side."""
    (x0, y0), (x1, y1) = points[:2]
    start = ((x0 + x1) / 2, (y0 + y1) / 2)
    return [start, *points[1:], points[0], start]


def square(half):
    return loop([(-half, -half), (half, -half), (half, half), (-half, half)])


frames = [square(CORE), square(0.775), square(0.885)]
for sx, sy in QUADRANTS.values():
    frames.append(loop([(sx * x, sy * y) for x, y in ((NOTCH, GAP), (EDGE, GAP), (EDGE, EDGE), (GAP, EDGE), (GAP, NOTCH), (NOTCH, NOTCH))]))
lines = []
for side in range(4):
    for i in range(-3, 4):  # buses in the channels, spreading at 45 degrees near the die edge
        t, spread = i * 0.019, i * 0.034
        path = [turned(side, t, CORE), turned(side, t, 0.725)]
        lines.append(path + ([turned(side, spread, 0.725 + abs(spread - t))] if i else []) + [turned(side, spread, 0.775)])
    for i in range(7):      # short links from the core into the neighbouring regions
        for end in (-1, 1):
            t = end * (0.115 + i * 0.022)
            lines.append([turned(side, t, CORE), turned(side, t, NOTCH)])
strips("PROC_DIE_FRAMES", frames, 0.008, 0.004, material["MAT_COPPER"], PARTS, die).location.z = TOP
strips("PROC_DIE_INTERCONNECTS", lines, 0.007, 0.003, material["MAT_COPPER"], PARTS, die).location.z = TOP
border = [((*turned(side, (i - 34) * 0.022, out), TOP + 0.0005), (*sized(side, 0.012, depth), 0.003), 0)
          for side in range(4) for i in range(69) for out, depth in ((0.845, 0.040), (0.802, 0.016))]
border += [((x * 0.83, y * 0.83, TOP + 0.0005), size, 0) for x in (-1, 1) for y in (-1, 1) for size in ((0.06, 0.008, 0.003), (0.008, 0.06, 0.0028))]
boxes("PROC_DIE_PADS", border, material["MAT_GOLD"], PARTS, die)


# ---------- thermal layer ----------

plate("PROC_THERMAL_LAYER", [rounded(1.90, 1.90, 0.04)], 0.0, 0.078, sheet.mat, PARTS, thermal, 0.008)

INTERNALS = [o for o in bpy.data.objects if o not in existing]
print("INTERNALS", len(INTERNALS), "objects,", sum(len(o.data.polygons) for o in INTERNALS if o.type == "MESH"), "faces")