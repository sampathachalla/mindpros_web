"""Close-up versions of capacitors and chips (HW-012, HW-013 v002) and the shared fine shapes used by the divided graphics card (hw_gpu.py).

Same frame as hw_kit.py: mm, x right, y up the board, z out of the board, board surface z = 0. Names start with MC_ for the materials.
What macro views need: drafted moulded bodies with a parting line, recessed pin-one marks, bent legs with solder, wrapped metal ends with an uneven
edge, uneven roughness, and a real piece of circuit board under the parts.
"""
from hw_kit import *  # noqa: F401,F403


# ------------------------------------------------------------------ materials
def rich(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, layers=(), smudge=None, tint=None, film=0.0, stretch=(1, 1, 1)):
    """layers: (noise scale 1/m, strength, depth m); smudge: (scale, roughness change); tint: (scale, colour change)."""
    m = mat(name, base, rough, metal, spec, coat)
    nt = m.node_tree
    i = nt.nodes["Principled BSDF"].inputs
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs[0])

    def noise(scale, detail=3):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    last = None
    for scale, strength, depth in layers:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, depth
        nt.links.new(noise(scale), b.inputs["Height"])
        if last:
            nt.links.new(last, b.inputs["Normal"])
        last = b.outputs[0]
    if last:
        nt.links.new(last, i["Normal"])
    for spec_, sock, lo, hi in ((smudge, "Roughness", None, None),):
        if spec_:
            r = nt.nodes.new("ShaderNodeMapRange")
            r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.2, 0.8
            r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(0.02, rough - 0.22 * spec_[1]), rough + 0.22 * spec_[1]
            nt.links.new(noise(spec_[0], 5), r.inputs["Value"])
            nt.links.new(r.outputs[0], i[sock])
    if tint:
        c = nt.nodes.new("ShaderNodeValToRGB")
        for e, p, k in zip(c.color_ramp.elements, (0.3, 0.7), (1 - tint[1], 1 + tint[1])):
            e.position, e.color = p, (*[q * k for q in base], 1)
        nt.links.new(noise(tint[0], 4), c.inputs[0])
        nt.links.new(c.outputs[0], i["Base Color"])
    if film:
        i["Thin Film Thickness"].default_value = film
    return m


def macro_materials():
    rich("MC_Mould", (0.0125, 0.0125, 0.0135), 0.55, spec=0.45, layers=((26000, 0.45, 5e-6), (6000, 0.20, 8e-6)), smudge=(900, 0.09), tint=(15000, 0.25))
    rich("MC_Laser", (0.150, 0.152, 0.155), 0.78, spec=0.3, layers=((30000, 0.6, 6e-6),), tint=(22000, 0.35))
    rich("MC_Tin", (0.60, 0.595, 0.59), 0.33, 1.0, layers=((9000, 0.20, 7e-6),), smudge=(2600, 0.13))
    rich("MC_Solder", (0.66, 0.66, 0.67), 0.24, 1.0, layers=((3500, 0.35, 1.6e-5), (14000, 0.2, 4e-6)), smudge=(3000, 0.12))
    rich("MC_Can", (0.62, 0.625, 0.635), 0.25, 1.0, layers=((7000, 0.30, 4e-6),), smudge=(1500, 0.09), stretch=(1, 1, 0.03))       # drawn metal: lines along the can
    rich("MC_Can_Top", (0.60, 0.605, 0.615), 0.30, 1.0, layers=((16000, 0.25, 4e-6),), smudge=(1100, 0.10))
    rich("MC_Ink", (0.012, 0.013, 0.022), 0.50, spec=0.4, layers=((20000, 0.3, 4e-6),), smudge=(1800, 0.12))
    rich("MC_Plastic", (0.0095, 0.0095, 0.0105), 0.45, spec=0.4, layers=((12000, 0.30, 8e-6),), smudge=(1200, 0.10))
    c = rich("MC_Ceramic", (0.275, 0.172, 0.098), 0.46, spec=0.45, layers=((16000, 0.40, 6e-6), (4000, 0.2, 1e-5)), smudge=(2500, 0.10), tint=(9000, 0.16))
    s = c.node_tree.nodes["Principled BSDF"].inputs
    s["Subsurface Weight"].default_value, s["Subsurface Scale"].default_value = 0.15, 0.0002
    rich("MC_Term", (0.60, 0.59, 0.575), 0.36, 1.0, layers=((7000, 0.55, 1.4e-5), (24000, 0.35, 5e-6)), smudge=(3000, 0.14))
    rich("MC_Tantal", (0.44, 0.205, 0.030), 0.47, spec=0.45, layers=((20000, 0.45, 6e-6),), smudge=(1300, 0.08), tint=(8000, 0.10))
    rich("MC_Tantal_Mark", (0.085, 0.034, 0.008), 0.62, layers=((24000, 0.5, 5e-6),))
    rich("MC_Alumina", (0.56, 0.56, 0.54), 0.55, layers=((18000, 0.3, 5e-6),))
    rich("MC_Glass_Black", (0.0065, 0.0065, 0.0075), 0.20, coat=0.5, layers=((5000, 0.15, 6e-6),), smudge=(2500, 0.08))
    rich("MC_White", (0.52, 0.53, 0.54), 0.55)
    rich("MC_Mask", (0.0042, 0.0062, 0.0085), 0.34, spec=0.45, coat=0.25, layers=((2500, 0.10, 1e-5), (15000, 0.10, 3e-6)), smudge=(700, 0.09))
    rich("MC_Trace", (0.0090, 0.0155, 0.0240), 0.30, spec=0.5, coat=0.3, smudge=(900, 0.08))
    rich("MC_Silk", (0.46, 0.48, 0.50), 0.62, layers=((16000, 0.5, 6e-6),), tint=(12000, 0.12))
    rich("MC_Substrate", (0.0055, 0.0360, 0.0390), 0.33, spec=0.5, coat=0.35, layers=((5000, 0.10, 6e-6),), smudge=(1100, 0.08))
    rich("MC_Die", (0.055, 0.078, 0.105), 0.07, 0.92, layers=((900, 0.05, 1.0e-5),), smudge=(500, 0.035), film=300)
    rich("MC_Die_Mark", (0.17, 0.20, 0.23), 0.34, 0.8)
    rich("MC_Underfill", (0.016, 0.013, 0.012), 0.30, coat=0.3, layers=((4000, 0.4, 2e-5),))
    rich("MC_Nickel", (0.60, 0.585, 0.56), 0.27, 1.0, layers=((9000, 0.18, 5e-6),), smudge=(800, 0.07))


# ------------------------------------------------------------------ fine shapes
def rings(loops, close_top=True, close_bottom=True, deg=28):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in loop] for loop in loops]
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if close_bottom:
        bm.faces.new(vs[0][::-1])
    if close_top:
        bm.faces.new(vs[-1])
    return finish(bm, deg)


def mould(w, h, z0, t, draft=0.10, r=0.14, dimples=()):
    """Moulded body: sloped sides, parting line, rounded top edge, shallow recesses (x, y, radius, depth) in the top."""
    k = min(1.0, (t - z0) / 1.0)
    d, zm = draft * k, (z0 + t) / 2
    prof = [(d + 0.03 * k, z0), (d, z0 + 0.03 * k), (0.004, zm - 0.012), (-0.012, zm - 0.010), (-0.012, zm + 0.010), (0.004, zm + 0.012),
            (d, t - 0.07 * k), (d + 0.015 * k, t - 0.03 * k), (d + 0.045 * k, t - 0.007 * k), (d + 0.08 * k, t), (d + 0.11 * k, t)]
    bm = bmesh.new()
    vs = [[bm.verts.new((x, y, z)) for x, y in rrect(-w / 2 + i, -h / 2 + i, w / 2 - i, h / 2 - i, max(r - i, 0.03), 4)] for i, z in prof]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for q in range(n):
            bm.faces.new((a[q], a[(q + 1) % n], b[(q + 1) % n], b[q]))
    bm.faces.new(vs[0][::-1])
    if dimples:
        edges = [bm.edges.get((vs[-1][q], vs[-1][(q + 1) % n])) for q in range(n)]
        for cx, cy, cr, dp in dimples:
            loops = [[bm.verts.new((*p, z)) for p in circle(cx, cy, rr, 40)] for rr, z in ((cr, t), (cr * 0.95, t - dp * 0.45), (cr * 0.86, t - dp * 0.9), (cr * 0.75, t - dp))]
            for a, b in zip(loops, loops[1:]):
                for q in range(40):
                    bm.faces.new((a[q], a[(q + 1) % 40], b[(q + 1) % 40], b[q]))
            bm.faces.new(loops[-1])
            edges += [bm.edges.get((loops[0][q], loops[0][(q + 1) % 40])) for q in range(40)]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, 0, 1))
    else:
        bm.faces.new(vs[-1])
    return finish(bm, 28)


def round_path(pts, r, n=4):
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b)
        q = min(r, 0.45 * u.length, 0.45 * v.length)
        s, e = b + u.normalized() * q, b + v.normalized() * q
        out += [s * (1 - k) ** 2 + b * 2 * k * (1 - k) + e * k * k for k in (j / n for j in range(n + 1))]
    return out + [P[-1]]


def strip(path, w, t):
    """Bent metal strip: path in the x-z plane, width along y."""
    a, b = offset_line(path, t / 2), offset_line(path, -t / 2)
    c = t * 0.18                                            # softened long edges
    return rings([[(p.x, -w / 2 + c, p.y), (m.x, -w / 2, m.y), (q.x, -w / 2 + c, q.y), (q.x, w / 2 - c, q.y), (m.x, w / 2, m.y), (p.x, w / 2 - c, p.y)]
                  for p, q, m in ((p, q, (p + q) / 2) for p, q in zip(a, b))], deg=30)


def fillet(w, h, out, seg=9, n=7):
    """Solder that climbs a metal end: starts at x = 0 with height h, runs out to x = out on the board."""
    loops = []
    for i in range(seg):
        s = -1 + 2 * i / (seg - 1)
        k = (1 - abs(s) ** 3) * 0.75 + 0.25
        y = s * w / 2
        loops.append([(-0.03, y, 0.0)] + [(out * k * (j / n), y, max(0.004, h * k * (1 - j / n) ** 2.1)) for j in range(n + 1)])
    return rings(loops, deg=60)


def resample(poly, n):
    P = [Vector(p) for p in poly] + [Vector(poly[0])]
    ln = [0.0]
    for a, b in zip(P, P[1:]):
        ln.append(ln[-1] + (b - a).length)
    out, k = [], 0
    for i in range(n):
        s = ln[-1] * i / n
        while ln[k + 1] < s:
            k += 1
        out.append(P[k].lerp(P[k + 1], (s - ln[k]) / max(ln[k + 1] - ln[k], 1e-9)))
    return out


def metal_end(e, w, h, rnd, z0=0.03, n=64):
    """Metal end dipped over a ceramic body: outer face at x = 0, runs to x = -e with an uneven edge."""
    ph = [(rnd.uniform(0, TAU), rnd.uniform(0.3, 1.0), k) for k in (1, 2, 3, 5, 8)]
    wob = [sum(a * math.sin(k * TAU * i / n + p) for p, a, k in ph) / 3.0 for i in range(n)]
    s = min(w, h)
    loops = []
    for x, inset, f in ((0.0, 0.16, 0), (0.0, 0.11, 0), (-0.015, 0.055, 0), (-0.05, 0.018, 0), (-0.11, 0.0, 0), (None, -0.012, 0.5), (None, -0.006, 1), (None, 0.03, 1.02)):
        i_ = inset * s
        sect = resample(rrect(-w / 2 + i_, i_, w / 2 - i_, h - i_, max(0.10 * s - i_ * 0.5, 0.02 * s), 5), n)
        loops.append([((x * s if x is not None else -e * (0.55 if f == 0.5 else f) - (wob[k] * e * 0.10 if f >= 1 else 0)), p.x, z0 + p.y) for k, p in enumerate(sect)])
    return rings(loops, close_top=False, deg=40)


# ------------------------------------------------------------------ capacitors
def can_m(r=4.0, h=8.0, code=("270", "16V", "A612"), n=128):
    b = 1.0
    arc = lambda cx, cz, rr, a0, a1, k=6: [(cx + rr * math.cos(math.radians(a0 + (a1 - a0) * i / k)), cz + rr * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]
    prof = [(r - 0.5, b - 0.05), *arc(r - 0.12, b + 0.12, 0.12, -90, 0, 4), (r, b + 0.62), *arc(r, b + 1.02, 0.34, 262, 98, 10), (r, b + 1.42), (r + 0.004, h * 0.6), (r, h - 0.75), *arc(r - 0.55, h - 0.60, 0.55, 0, 90, 9),
            (r - 0.75, h - 0.052), (r - 0.95, h - 0.075), (r - 1.05, h - 0.075)]
    out = [("can", "MC_Can", lathe(prof, n)), ("can", "MC_Can_Top", lathe([(r - 1.04, h - 0.075), (r * 0.5, h - 0.075), (0, h - 0.075)], n))]
    s = r + 0.28
    base = [(-s, -s), (s - 1.35, -s), (s, -s + 1.35), (s, s - 1.35), (s - 1.35, s), (-s, s)]
    slot = lambda x0, x1: rrect(x0, -0.42 * r, x1, 0.42 * r, 0.08, 2)
    out.append(("can", "MC_Plastic", plate(base, 0.16, b - 0.12, bevel=0.10, res=3)))
    out.append(("can", "MC_Plastic", plate(base, b - 0.14, b + 0.32, [circle(0, 0, r + 0.03, 96)], bevel=0.09, res=2)))                      # raised rim: the can stands in it
    out.append(("can", "HW_Hole", plate(slot(-s + 0.02, -s + 0.5), 0.14, 0.17)))
    for sx in (-1, 1):
        lead = round_path([(0.35 * r, 0.10), (s + 0.25, 0.10), (s + 0.72, 0.085)], 0.1)
        out.append(("can", "MC_Tin", moved(strip(lead, 0.62 * r, 0.16), R(0 if sx > 0 else 180, "Z"))))
        out.append(("can", "MC_Solder", moved(fillet(0.62 * r + 0.25, 0.17, 0.42), R(0 if sx > 0 else 180, "Z") @ T(s + 0.70, 0, 0))))
    z, rr = h - 0.074, r - 1.0
    out.append(("can", "MC_Ink", plate([(rr * math.cos(t), rr * math.sin(t)) for t in np.linspace(math.radians(116), math.radians(244), 40)], z, z + 0.008)))
    out += [("can", "MC_Ink", text(c, r * 0.40, r * 0.17, r * (0.46 - 0.44 * i), z, t=0.008, font="arialbd.ttf")) for i, c in enumerate(code)]
    return out


def ceramic_m(l=2.0, w=1.25, h=0.9, seed=1, resistor=False, code="103"):
    rnd = random.Random(seed)
    e = l * (0.24 if not resistor else 0.17)
    out = []
    if resistor:
        out += [("smd", "MC_Alumina", box(-l / 2 + 0.05, -w / 2 + 0.03, 0.05, l / 2 - 0.05, w / 2 - 0.03, h * 0.90, 0.03)),
                ("smd", "MC_Glass_Black", box(-l / 2 + e * 0.85, -w / 2 + 0.07, h * 0.86, l / 2 - e * 0.85, w / 2 - 0.07, h * 1.03, 0.05, 3)), ("smd", "MC_White", text(code, w * 0.52, 0, 0, h * 1.03, t=0.006, font="arialbd.ttf"))]
    else:
        q = 0.022 * min(w, h)
        out.append(("smd", "MC_Ceramic", box(-l / 2 + e * 0.4, -w / 2 + q, 0.03 + q, l / 2 - e * 0.4, w / 2 - q, 0.03 + h - q, 0.05 * min(w, h), 3)))
    for a in (0, 180):
        m = R(a, "Z") @ T(l / 2, 0, 0)
        out.append(("smd", "MC_Term", moved(metal_end(e, w, h, rnd), m)))
        out.append(("smd", "MC_Solder", moved(fillet(w * 1.04, h * rnd.uniform(0.50, 0.66), 0.17 * l ** 0.5 + 0.02), m @ T(-0.02 * l, 0, 0))))
    return out


def tantal_m(l=7.3, w=4.3, h=2.8):
    out = [("tantalum", "MC_Tantal", mould(l, w, 0.14, h, 0.16, 0.16))]
    out.append(("tantalum", "MC_Tantal_Mark", box(l / 2 - 1.35, -w / 2 + 0.36, h - 0.002, l / 2 - 0.62, w / 2 - 0.36, h + 0.004)))
    out += [("tantalum", "MC_Tantal_Mark", text(c, s, -0.65, y, h, t=0.005, font="arialbd.ttf")) for c, s, y in (("107", 1.25, 0.62), ("16V  A6", 0.85, -0.75))]
    zm = (0.14 + h) / 2
    for a in (0, 180):
        path = round_path([(l / 2 - 0.3, zm), (l / 2 + 0.13, zm), (l / 2 + 0.13, 0.08), (l / 2 - 1.15, 0.08)], 0.16, 5)
        out.append(("tantalum", "MC_Tin", moved(strip(path, 2.4, 0.13), R(a, "Z"))))
        out.append(("tantalum", "MC_Solder", moved(fillet(2.6, 0.85, 0.55), R(a, "Z") @ T(l / 2 + 0.17, 0, 0))))
    return out


# ------------------------------------------------------------------ chips
def code_square(size, n, seed, z, x, y):
    """Small laser-marked square code (made up, carries no data)."""
    rnd, c = random.Random(seed), size / n
    on = [T(x + (i - n / 2 + 0.5) * c, y + (j - n / 2 + 0.5) * c, z) for i in range(n) for j in range(n) if i == 0 or j == 0 or rnd.random() < 0.48]
    return repeat(box(-c * 0.47, -c * 0.47, 0, c * 0.47, c * 0.47, 0.004), on)


def chip_m(w, h, sides, pitch, t=1.3, lines=(), size=None, name="chip", code=False, pads=False):
    """Moulded chip. sides: legs on (left/right, top/bottom); pads: flat side contacts in place of legs."""
    s = min(w, h)
    pr = s * 0.045 + 0.10
    dimples = [(-w / 2 + pr * 2.4, h / 2 - pr * 2.4, pr, min(0.07, t * 0.08))]
    if s > 9:
        dimples.append((w / 2 - 2.0, -h / 2 + 2.0, 0.9, 0.02))                                        # mark of the ejector pin
    out, spots = [(name, "MC_Mould", mould(w, h, 0.10 if not pads else 0.03, t, dimples=dimples))], []
    for axis, (span, dist) in enumerate(((h, w / 2), (w, h / 2))):
        if sides[axis]:
            k = int((span - 1.0) / pitch) + 1
            spots += [R(a, "Z") @ T(dist, (i - (k - 1) / 2) * pitch, 0) for i in range(k) for a in ((0, 180) if axis == 0 else (90, 270))]
    if spots and pads:
        out += [(name, "MC_Tin", repeat(box(-0.30, -pitch * 0.27, 0.0, 0.012, pitch * 0.27, 0.20, 0.03), spots)), (name, "MC_Solder", repeat(fillet(pitch * 0.62, 0.17, 0.24, 5, 4), spots))]
    elif spots:
        z, th = t * 0.5 + 0.03, 0.14 if pitch < 1 else 0.2
        path = round_path([(-0.12, z), (0.26, z), (0.50, th / 2 + 0.01), (1.0, th / 2 + 0.01)], 0.16, 4)
        out += [(name, "MC_Tin", repeat(strip(path, pitch * (0.44 if pitch < 1 else 0.33), th), spots)), (name, "MC_Solder", repeat(fillet(pitch * (0.52 if pitch < 1 else 0.42), th * 1.1, 0.30, 5, 4), [m @ T(0.97, 0, 0) for m in spots]))]
    s = size or s * 0.12
    for i, line in enumerate(lines):
        out.append((name, "MC_Laser", text(line, s, 0, (len(lines) / 2 - 0.5 - i) * s * 1.45, t, t=0.004, font="arialbd.ttf" if i == 0 else "arial.ttf")))
    if code:
        out.append((name, "MC_Laser", code_square(min(w, h) * 0.13, 12, len(lines) + int(w), t, w / 2 - min(w, h) * 0.15, h / 2 - min(w, h) * 0.15)))
    return out


def balls(w, h, pitch, r, keep=lambda x, y: True, n=12):
    g = lambda s: np.arange(-(int((s - 1.2) / pitch) * pitch) / 2, s / 2 - 0.5, pitch)
    return repeat(lathe([(0, 0), (r * 0.72, 0.01), (r, r * 0.85), (r * 0.72, r * 1.7), (0, r * 1.72)], n), [T(x, y, 0) for x in g(w) for y in g(h) if keep(x, y)])


def bga_m(w=14.0, h=10.0, t=1.15, lines=("MindPROS", "MP-DDR5", "16Gb  6400"), code=True):
    """Memory chip: moulded top on a thin green carrier, on solder balls."""
    out = [("bga", "MC_Solder", balls(w, h, 0.8, 0.21)), ("bga", "MC_Substrate", plate(rrect(-w / 2, -h / 2, w / 2, h / 2, 0.08, 2), 0.35, 0.58, bevel=0.012)),
           ("bga", "MC_Mould", mould(w - 0.02, h - 0.02, 0.575, t, 0.03, 0.10, [(-w / 2 + 0.95, h / 2 - 0.95, 0.36, 0.05)]))]
    s = h * 0.115
    out += [("bga", "MC_Laser", text(c, s * (1.0 if i else 1.15), -w * 0.05, (len(lines) / 2 - 0.5 - i) * s * 1.55, t, t=0.004, font="arialbd.ttf" if i == 0 else "arial.ttf")) for i, c in enumerate(lines)]
    return out + ([("bga", "MC_Laser", code_square(h * 0.15, 12, 5, t, w / 2 - h * 0.17, -h / 2 + h * 0.17))] if code else [])


def underfill(w, h, z, up, out, seed=2, n=120):
    rnd = random.Random(seed)
    ph = [(rnd.uniform(0, TAU), k) for k in (3, 5, 9, 14)]
    base = resample(rrect(-w / 2, -h / 2, w / 2, h / 2, 0.15, 3), n)
    far = resample(rrect(-w / 2 - out, -h / 2 - out, w / 2 + out, h / 2 + out, out, 6), n)
    wob = [0.88 + 0.05 * sum(math.sin(k * TAU * i / n + p) for p, k in ph) / 2 for i in range(n)]
    return rings([[(*far[i].lerp(base[i], 1 - (1 - q) * wob[i] if q < 1 else 1.0), z + up * q ** 2.0 + (0.002 if q == 0 else 0)) for i in range(n)] for q in (0, 0.2, 0.4, 0.6, 0.8, 0.93, 1.0)], close_top=False, close_bottom=False, deg=60)


def package(w, die, z0=0.42, thick=0.95, lift=0.78, stiffener=None, label=("MindPROS", "M1"), seed=3, name="chipset", rows=((0.36, 9), (0.415, 11)), ball=0.95):
    """Large processor: green carrier on solder balls, optional metal frame, bare mirror die with sealant edge, small capacitors around it."""
    rnd, z1 = random.Random(seed), z0 + thick
    dw, dh = die
    out = [(name, "MC_Solder", balls(w, w, ball, 0.27, lambda x, y: max(abs(x), abs(y)) > w / 2 - 4.6, 10)), (name, "HW_Core", plate(rrect(-w / 2, -w / 2, w / 2, w / 2, 0.3, 3), z0, z1 - 0.12, bevel=0.03)),
           (name, "MC_Substrate", plate(rrect(-w / 2, -w / 2, w / 2, w / 2, 0.3, 3), z1 - 0.13, z1, bevel=0.03)), (name, "MC_Underfill", underfill(dw, dh, z1, lift * 0.62, 1.05)),
           (name + "_die", "MC_Die", box(-dw / 2, -dh / 2, z1 + 0.06, dw / 2, dh / 2, z1 + lift, 0.025, 2))]
    out += [(name + "_die", "MC_Die_Mark", text(c, s, 0, y, z1 + lift, t=0.003, font="arialbd.ttf")) for c, s, y in ((label[0], dh * 0.13, dh * 0.08), (label[1], dh * 0.09, -dh * 0.12))]
    out.append((name, "HW_Gold", plate([(-w / 2 + 0.5, w / 2 - 0.5), (-w / 2 + 1.7, w / 2 - 0.5), (-w / 2 + 0.5, w / 2 - 1.7)], z1, z1 + 0.012)))
    small = ceramic_m(1.0, 0.5, 0.42, seed)
    spots = []
    for a in range(4):
        half = (dh if a % 2 == 0 else dw) / 2
        for f, n in rows:
            y, ok = max(w * f, half + 2.2), (stiffener is None or max(w * f, half + 2.2) < stiffener[0] / 2 - 0.9)
            if ok:
                spots += [R(90 * a, "Z") @ T((i - (n - 1) / 2) * w * 0.70 / n, y, z1) @ R(90 if f == rows[0][0] else 0, "Z") for i in range(n) if rnd.random() < 0.86]
    out += [(name, m, repeat(me, spots)) for _, m, me in small]
    dots = [T(rnd.uniform(-w * 0.45, w * 0.45), rnd.uniform(-w * 0.45, w * 0.45), z1) for _ in range(150)]
    dots = [m for m in dots if (abs(m[0][3]) > dw / 2 + 1.4 or abs(m[1][3]) > dh / 2 + 1.4) and (stiffener is None or max(abs(m[0][3]), abs(m[1][3])) < stiffener[0] / 2 - 0.4)]
    out.append((name, "HW_Gold", repeat(cyl(0, 0, 0.11, 0, 0.010, 14), dots)))
    if stiffener:
        inner, outer, up = stiffener
        out.append((name + "_frame", "MC_Nickel", plate(crect(-outer / 2, -outer / 2, outer / 2, outer / 2, 1.2), z1 + 0.02, z1 + up, [rrect(-inner / 2, -inner / 2, inner / 2, inner / 2, 1.2, 6)], bevel=0.10, res=2)))
    return out


# ------------------------------------------------------------------ piece of circuit board under the parts
def sample_board(A, x0, y0, x1, y1, places, seed=4, tries=2600):
    """places: (x, y, half width, half height, label, [pads (x, y, w, h) relative]) of the parts that stand on it."""
    corners = [(x0 + 2.2, y0 + 2.2), (x1 - 2.2, y0 + 2.2), (x0 + 2.2, y1 - 2.2), (x1 - 2.2, y1 - 2.2)]
    out, holes = rrect(x0, y0, x1, y1, 1.6, 8), [circle(x, y, 0.9, 40) for x, y in corners]
    A.add("sample_board", "HW_Core", plate(out, -1.55, -0.04, holes))
    A.add("sample_board", "MC_Mask", plate(out, -0.05, 0.0, holes), plate(out, -1.6, -1.54, holes))
    A.add("sample_board", "HW_Copper", *[plate(rrect(x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, 1.6, 8), z, z + 0.035, holes) for z in (-0.45, -0.80, -1.15)])
    for x, y in corners:
        A.add("sample_board", "HW_Gold", plate(circle(x, y, 1.6, 48), 0, 0.035, [circle(x, y, 0.9, 40)]), lathe([(0.9, -1.6), (0.9, 0.02)], 40, T(x, y)))
    t = Tracks(x0 + 2.2, y0 + 2.2, x1 - 2.2, y1 - 2.2, seed, 0.1)
    for x, y in corners:
        t.block(x - 1.9, y - 1.9, x + 1.9, y + 1.9)
    for x, y, w, h, label, pads in places:
        t.block(x - w - 0.25, y - h - 0.25, x + w + 0.25, y + h + 0.25)
        for px, py, pw, ph in pads:
            A.add("sample_board", "MC_Solder", plate(rrect(x + px - pw / 2, y + py - ph / 2, x + px + pw / 2, y + py + ph / 2, 0.08, 3), 0.0, 0.03, bevel=0.01))
        c = min(w, h) * 0.35
        for sx in (-1, 1):
            for sy in (-1, 1):                              # corner marks of the outline print
                q = [(x + sx * w, y + sy * (h - c)), (x + sx * w, y + sy * h), (x + sx * (w - c), y + sy * h)]
                A.add("sample_board", "MC_Silk", ribbons([[Vector(p) for p in q]], 0.12, 0.0, 0.012))
        if label:
            A.add("sample_board", "MC_Silk", text(label, 0.95, x - w + 0.1, y + h + 0.75, 0.0, align="LEFT", t=0.012, font="arialbd.ttf"))
            t.block(x - w, y + h + 0.1, x - w + 2.6, y + h + 1.4)
    t.fill(tries, (2, 6), (2, 9))
    A.place(t.items("MC_Trace", 0.0, 0.03), part="sample_board")
