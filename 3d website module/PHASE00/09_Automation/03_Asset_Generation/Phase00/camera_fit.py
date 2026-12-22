"""Phase 00.02: fit CAM_MASTER and the device proxy placements to 00_master.webp.

Model: a level camera (pitch 0, roll 0, verticals stay vertical, framing by lens shift), looking along +Y.
Devices are boxes with fixed physical dimensions where the brief gives them; unknown-size devices get a
uniform scale that is fitted and reported as an image-derived estimate (unverified).
Targets are image measurements in percent of width / height from the top-left (see TARGETS).
Levenberg-Marquardt with a numerical Jacobian, numpy only (runs in Blender's bundled Python).

usage: <blender python> camera_fit.py <scene.json> <out_fit.json>
"""
import json, math, sys
import numpy as np

ASPECT = 16 / 9
SENSOR = 36.0
DESK_TOP = 0.75
DESK_HALF_DEPTH = 0.475
MAT_T = 0.003

# measured on 00_master.webp (2048x1152) against a 5% grid; +-0.5% reading precision
TARGETS = {
    "products_corners": {"TL": (35.8, 34.3), "TR": (64.8, 34.3), "BL": (35.8, 64.6), "BR": (64.8, 64.6)},
    "government_corners": {"TL": (19.1, 23.8), "TR": (35.7, 26.4), "BL": (19.1, 73.9), "BR": (35.7, 70.8)},
    "bbox": {  # x0, x1, y0, y1
        "tower": (70.1, 95.9, 38.2, 85.0),
        "keyboard": (36.1, 63.7, 80.0, 88.9),
        "codex": (26.3, 34.9, 80.3, 88.5),
        "mouse": (66.9, 72.7, 81.4, 88.3),
        "spark": (59.0, 69.1, 70.4, 79.2),
        "router": (9.1, 16.5, 62.1, 81.9),
    },
    "tower_near_corner_x": 82.0,   # the corner touchscreen (nearest vertical edge) spans ~79-85% in the reference
    "desk_front_edge_y": 95.8,
    "desk_back_edge_y": 75.5,
}

# physical boxes (m): w (X), d (Y), h (Z); 'scaled' ones are base guesses multiplied by a fitted scale
DIMS = {
    "products": (0.714, 0.030, 0.408),    # brief active 0.70x0.394 + thin bezel (estimate)
    "government": (0.408, 0.030, 0.714),  # same panel, portrait
    "tower": (0.320, 0.470, 0.470),       # brief estimate
    "keyboard": (0.446, 0.137, 0.035),    # brief footprint; height estimate
    "spark": (0.150, 0.150, 0.0505),      # brief
    "codex": (0.110, 0.110, 0.030),       # scaled (unknown)
    "mouse": (0.085, 0.125, 0.050),       # scaled (unknown)
    "router": (0.160, 0.060, 0.270),      # scaled (unknown)
}
SCALED = ("codex", "mouse", "router")
ON_MAT = ("keyboard", "codex", "mouse")

# parameter vector layout
P = ["cam_x", "cam_y", "cam_z", "lens", "shift_y",
     "products_x", "products_y", "products_z",
     "government_x", "government_y", "government_z", "government_yaw",
     "tower_x", "tower_y", "tower_yaw",
     "keyboard_x", "keyboard_y",
     "codex_x", "codex_y", "codex_s",
     "mouse_x", "mouse_y", "mouse_s",
     "spark_x", "spark_y",
     "router_x", "router_y", "router_s", "desk_depth"]
X0 = dict(cam_x=0.0, cam_y=-1.6, cam_z=1.05, lens=26.0, shift_y=0.05,
          products_x=0.0, products_y=0.25, products_z=1.10,
          government_x=-0.55, government_y=0.15, government_z=1.12, government_yaw=-0.3,
          tower_x=0.75, tower_y=0.0, tower_yaw=0.6,
          keyboard_x=0.0, keyboard_y=-0.2,
          codex_x=-0.33, codex_y=-0.2, codex_s=1.0,
          mouse_x=0.38, mouse_y=-0.2, mouse_s=1.0,
          spark_x=0.25, spark_y=0.15,
          router_x=-0.85, router_y=0.1, router_s=1.0, desk_depth=0.95)


def project(p, cam):
    cx, cy, cz, lens, sy = cam
    depth = p[1] - cy
    u = 0.5 + (lens / SENSOR) * (p[0] - cx) / depth
    v = 0.5 - ((lens / SENSOR) * (p[2] - cz) / depth - sy) * ASPECT   # sy = Blender shift_y (+ moves the frame up)
    return 100 * u, 100 * v


def box_corners(c, dims, yaw):
    w, d, h = dims
    cs, sn = math.cos(yaw), math.sin(yaw)
    out = []
    for dx in (-w / 2, w / 2):
        for dy in (-d / 2, d / 2):
            for dz in (-h / 2, h / 2):
                out.append((c[0] + dx * cs - dy * sn, c[1] + dx * sn + dy * cs, c[2] + dz))
    return out


def front_corners(c, dims, yaw):
    w, d, h = dims
    cs, sn = math.cos(yaw), math.sin(yaw)
    pts = {}
    for name, dx, dz in (("TL", -w / 2, h / 2), ("TR", w / 2, h / 2), ("BL", -w / 2, -h / 2), ("BR", w / 2, -h / 2)):
        dy = -d / 2
        pts[name] = (c[0] + dx * cs - dy * sn, c[1] + dx * sn + dy * cs, c[2] + dz)
    return pts


def unpack(x):
    return dict(zip(P, x))


def placements(q):
    pl = {}
    pl["products"] = ((q["products_x"], q["products_y"], q["products_z"]), DIMS["products"], 0.0)
    pl["government"] = ((q["government_x"], q["government_y"], q["government_z"]), DIMS["government"], q["government_yaw"])
    for k in ("tower", "keyboard", "spark", "codex", "mouse", "router"):
        dims = DIMS[k]
        if k in SCALED:
            s = q[k + "_s"]
            dims = tuple(v * s for v in dims)
        base = DESK_TOP + (MAT_T if k in ON_MAT else 0.0)
        yaw = q.get(k + "_yaw", 0.0)
        pl[k] = ((q[k + "_x"], q[k + "_y"], base + dims[2] / 2), dims, yaw)
    return pl


def residuals(x, detail=False):
    q = unpack(x)
    cam = (q["cam_x"], q["cam_y"], q["cam_z"], q["lens"], q["shift_y"])
    pl = placements(q)
    r, rows = [], []
    for key, obj in (("products_corners", "products"), ("government_corners", "government")):
        c, dims, yaw = pl[obj]
        fc = front_corners(c, dims, yaw)
        for name, (tu, tv) in TARGETS[key].items():
            u, v = project(fc[name], cam)
            r += [u - tu, v - tv]
            rows.append((obj + "." + name, (tu, tv), (u, v)))
    for obj, (x0, x1, y0, y1) in TARGETS["bbox"].items():
        c, dims, yaw = pl[obj]
        uv = [project(p, cam) for p in box_corners(c, dims, yaw)]
        us, vs = [a for a, _ in uv], [b for _, b in uv]
        got = (min(us), max(us), min(vs), max(vs))
        r += [got[0] - x0, got[1] - x1, got[2] - y0, got[3] - y1]
        rows.append((obj + ".bbox", (x0, x1, y0, y1), got))
    c, dims, yaw = pl["tower"]
    near = min(box_corners(c, dims, yaw), key=lambda p: p[1])          # vertical edge nearest the camera
    u, _ = project(near, cam)
    r.append(u - TARGETS["tower_near_corner_x"]); rows.append(("tower.near_corner_x", TARGETS["tower_near_corner_x"], u))
    half = q["desk_depth"] / 2
    _, v = project((0.0, -half, DESK_TOP), cam)
    r.append(v - TARGETS["desk_front_edge_y"]); rows.append(("desk.front_edge_y", TARGETS["desk_front_edge_y"], v))
    _, v = project((0.0, half, DESK_TOP), cam)
    r.append(v - TARGETS["desk_back_edge_y"]); rows.append(("desk.back_edge_y (wall line)", TARGETS["desk_back_edge_y"], v))
    # physical plausibility (soft): desk items fully on the desk; monitors in front of the clamp line
    # (back edge - 0.10 m) and clear of the desk top
    pen = []
    for obj in ("tower", "keyboard", "spark", "codex", "mouse", "router"):
        c, dims, yaw = pl[obj]
        ys = [p[1] for p in box_corners(c, dims, yaw)]
        pen.append(max(0.0, max(ys) - half) * 200 + max(0.0, -half - min(ys)) * 200)
    for obj in ("products", "government"):
        c, dims, yaw = pl[obj]
        ys = [p[1] for p in box_corners(c, dims, yaw)]
        pen.append(max(0.0, max(ys) - (half - 0.10)) * 200)
        pen.append(max(0.0, DESK_TOP + 0.05 - (c[2] - dims[2] / 2)) * 200)
    r += pen
    return (np.array(r), rows) if detail else np.array(r)


FIXED = set()  # parameter names held constant (e.g. desk_depth)


def lm(x, iters=400):
    lam = 1e-2
    f = residuals(x)
    cost = f @ f
    for _ in range(iters):
        J = np.zeros((f.size, x.size))
        for i in range(x.size):
            if P[i] in FIXED:
                continue
            h = 1e-6 * max(1.0, abs(x[i]))
            xp = x.copy(); xp[i] += h
            J[:, i] = (residuals(xp) - f) / h
        A = J.T @ J
        g = J.T @ f
        while True:
            step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
            xn = x + step
            fn = residuals(xn)
            cn = fn @ fn
            if cn < cost:
                x, f, cost = xn, fn, cn
                lam = max(lam / 3, 1e-9)
                break
            lam *= 4
            if lam > 1e9:
                return x, cost
        if np.linalg.norm(step) < 1e-10:
            break
    return x, cost


def main():
    scene_json, out = sys.argv[1], sys.argv[2]
    x0 = dict(X0)
    if "--desk-depth" in sys.argv:          # hold the desk depth at a given value (brief estimate 0.95)
        x0["desk_depth"] = float(sys.argv[sys.argv.index("--desk-depth") + 1])
        FIXED.add("desk_depth")
    x, cost = lm(np.array([x0[k] for k in P], dtype=float))
    q = unpack(x)
    r, rows = residuals(x, detail=True)
    cam = (q["cam_x"], q["cam_y"], q["cam_z"], q["lens"], q["shift_y"])
    pl = placements(q)
    errs = []
    for name, tgt, got in rows:
        if isinstance(tgt, tuple):
            e = max(abs(a - b) for a, b in zip(tgt, got))
        else:
            e = abs(tgt - got)
        errs.append({"landmark": name, "target_pct": tgt, "fitted_pct": [round(v, 2) for v in got] if isinstance(got, tuple) else round(got, 2), "max_err_pct": round(e, 2)})
    res = {
        "camera": {"location_m": [round(cam[0], 4), round(cam[1], 4), round(cam[2], 4)], "rotation_deg": [90.0, 0.0, 0.0],
                   "lens_mm": round(cam[3], 3), "sensor_mm": SENSOR, "shift_x": 0.0, "shift_y": round(cam[4], 5),
                   "note": "level camera looking +Y; framing by lens shift (verticals vertical)"},
        "devices": {k: {"center_m": [round(v, 4) for v in c], "dims_m": [round(v, 4) for v in d], "yaw_deg": round(math.degrees(yw), 2),
                        "dims_source": "fitted scale on base guess (unverified)" if k in SCALED else "brief/estimate (fixed)"}
                    for k, (c, d, yw) in pl.items()},
        "scales": {k: round(q[k + "_s"], 4) for k in SCALED},
        "desk": {"width_m": 2.40, "depth_m": round(q["desk_depth"], 4), "top_height_m": DESK_TOP,
                 "front_edge_y": round(-q["desk_depth"] / 2, 4), "back_edge_y": round(q["desk_depth"] / 2, 4),
                 "depth_source": "fixed (brief estimate)" if "desk_depth" in FIXED else "fitted (brief estimate 0.95)"},
        "landmark_errors": errs,
        "rms_pct": round(float(np.sqrt(np.mean(np.array([e["max_err_pct"] for e in errs]) ** 2))), 3),
        "worst": max(errs, key=lambda e: e["max_err_pct"]),
        "targets": TARGETS,
    }
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print("camera", res["camera"])
    for k, v in res["devices"].items():
        print(f"{k:<11} c={v['center_m']} dims={v['dims_m']} yaw={v['yaw_deg']}")
    print("scales", res["scales"])
    for e in errs:
        print(f"  {e['landmark']:<28} err {e['max_err_pct']:.2f}%")
    print("rms", res["rms_pct"], "worst", res["worst"]["landmark"], res["worst"]["max_err_pct"])


if __name__ == "__main__":
    main()
