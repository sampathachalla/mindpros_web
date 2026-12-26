"""LCG09: draws the five key symbols, writes the Sculta source and builds it (.sculta -> .glb).  python make_symbols.py [v001]
Each symbol is a 0.35 mm inlay for the top of one key: globe (left cmd), phone, mail, government, talent (F5 to F8).
Millimetres. Origin = middle of the key, x right, y away from the typist, top face at z = 0. An existing version is never overwritten."""
import subprocess
import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

HOME = Path(__file__).resolve().parents[1] / "Sculta"
SCULTA = r"F:\3d-stack\sculta\target\release\sculta.exe"
V = sys.argv[1] if len(sys.argv) > 1 else "v001"
DEPTH, LINE = 0.35, 0.50                     # inlay thickness, line width


def pts(loop):
    return "[" + ",".join(f"({x:.4f},{y:.4f})" for x, y in loop) + "]"


def solid(loop, holes=()):
    h = f",holes=[{','.join(pts(q) for q in holes)}]" if holes else ""
    return f"extrude2d({pts(loop)},{-DEPTH},0{h})"


def ellipse(rx, ry, x=0, y=0, n=72):
    return [(x + rx * cos(2 * pi * i / n), y + ry * sin(2 * pi * i / n)) for i in range(n)]


def bar(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rounded(w, h, r, n=8):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += [(cx + r * cos(radians(a0 + 90 * i / n)), cy + r * sin(radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def band(r0, r1, a0, a1, x=0, y=0, n=28):
    """Curved strip between two radii, angles in degrees."""
    a = [radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(x + r1 * cos(t), y + r1 * sin(t)) for t in a] + [(x + r0 * cos(t), y + r0 * sin(t)) for t in reversed(a)]


def turn(loop, deg, x=0, y=0):
    c, s = cos(radians(deg)), sin(radians(deg))
    return [(x + c * p - s * q, y + s * p + c * q) for p, q in loop]


def globe():
    R, w = 3.8, LINE / 2
    half = lambda y: sqrt((R - w) ** 2 - y * y)                       # lines end inside the outer ring
    return [solid(ellipse(R, R, n=96), [ellipse(R - LINE, R - LINE, n=96)]),
            solid(ellipse(1.85, R - w, n=96), [ellipse(1.85 - LINE, R - w - LINE, n=96)]),
            solid(bar(-w, w - R, w, R - w))] + [solid(bar(-half(y), y - w, half(y), y + w)) for y in (-1.75, 0, 1.75)]


def phone():
    """Handset lying diagonally, with two sound waves."""
    parts = [band(3.55, 4.95, 52, 128, 0, -3.0)]                      # handle
    for a in (45, 135):                                               # ear and mouth piece
        parts.append([(4.0 * cos(radians(a)) + p, -3.0 + 4.0 * sin(radians(a)) + q) for p, q in turn(rounded(2.7, 1.9, .5), a)])
    loops = [turn(p, 135, -.55, -.55) for p in parts]
    return [solid(p) for p in loops] + [solid(band(r - LINE / 2, r + LINE / 2, 8, 82, .1, .1)) for r in (1.9, 3.3)]


def mail():
    W, H, w = 8.4, 6.0, LINE
    k = w * sqrt(1 + (3.0 / 3.9) ** 2) / 2
    X, Y = 3.65, 2.36                                                 # flap ends stay inside the rounded corners
    flap = [(-X, Y + k), (0, -.45 + k), (X, Y + k), (X, Y - k), (0, -.45 - k), (-X, Y - k)]
    return [solid(rounded(W, H, .8), [rounded(W - 2 * w, H - 2 * w, .35)]), solid(flap)]


def government():
    return [solid([(-4.1, 1.75), (4.1, 1.75), (0, 4.0)], [ellipse(.42, .42, 0, 2.55, 28)]),
            solid(bar(-3.6, .95, 3.6, 1.45)), solid(bar(-3.6, -2.5, 3.6, -2.0)), solid(bar(-4.1, -3.4, 4.1, -2.8))] + \
           [solid(bar(x - .42, -2.1, x + .42, 1.05)) for x in (-2.85, -.95, .95, 2.85)]


def talent():
    body = [(3.2 * cos(radians(a)), -3.3 + 3.15 * sin(radians(a))) for a in range(0, 181, 5)]
    return [solid(ellipse(1.6, 1.6, 0, 2.2, 56)), solid([(3.2, -3.7)] + body + [(-3.2, -3.7)])]


def enter():
    """Return arrow, for the main Enter key (v003)."""
    w = .42
    return [solid(bar(-2.6, -w, 3.4, w)), solid(bar(3.4 - 2 * w, -w + .1, 3.4, 2.6)), solid([(-4.2, 0), (-1.9, 1.75), (-1.9, -1.75)])]


if __name__ == "__main__":
    src, glb = HOME / "Scripts" / f"KEY-01_symbols_{V}.sculta", HOME / "Exports" / f"KEY-01_symbols_{V}.glb"
    if glb.exists():
        sys.exit(f"{glb.name} exists: use a new version")
    for p in (src, glb):
        p.parent.mkdir(parents=True, exist_ok=True)
    text = f'units("mm")\n# LCG09 KEY-01 {V}: printed key symbols, one part per key. Top face z = 0. Written by make_symbols.py\n'
    for f in (globe, phone, mail, government, talent) + ((enter,) if V >= "v003" else ()):
        text += f'{f.__name__} = union([{", ".join(f())}]) | mat("KEY_SYMBOL") | group("LCG09/keys")\n'
    src.write_text(text, encoding="utf-8")
    r = subprocess.run([SCULTA, "eval", "--scene", "--unit", "mm", "-o", str(glb), str(src)], capture_output=True, text=True)
    glb.with_suffix(".log").write_text(r.stdout + r.stderr, encoding="utf-8")
    print((r.stdout + r.stderr)[-2500:])
    sys.exit(r.returncode)
