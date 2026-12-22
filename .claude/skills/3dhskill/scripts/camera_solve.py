"""Find the camera of a reference photo from points with known real positions.

blender -b --factory-startup -P camera_solve.py -- --points points.json --out cam.json      (needs numpy, which Blender includes)
points.json: {"size": [W, H], "points": [{"name": "...", "xyz": [x, y, z], "px": [x, y]}, ...]}   metres, pixels from the top left, z up
cam.json: location, Euler XYZ (radians), lens in mm for a 36 mm sensor, error in px. Use at least 8 points that are not all on one plane.
"""
import argparse, json, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--points", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
d = json.load(open(a.points))
W, H = d["size"]
X = np.array([p["xyz"] for p in d["points"]], float)
U = np.array([p["px"] for p in d["points"]], float)
if len(X) < 6 or np.linalg.matrix_rank(X - X.mean(0), tol=1e-3 * np.ptp(X)) < 3:
    sys.exit("ERROR need at least 6 points (better 8 or more) that do not all lie on one plane")


def rot(rx, ry, rz):
    c, s = np.cos, np.sin
    return (np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]]) @ np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]])
            @ np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]))


def resid(p):                       # Blender camera: looks along -Z, X right, Y up; p[6] = focal length in px
    q = (X - p[:3]) @ rot(*p[3:6])
    z = np.where(q[:, 2] < -1e-3, q[:, 2], -1e-3)
    return (np.c_[W / 2 + p[6] * q[:, 0] / -z, H / 2 - p[6] * q[:, 1] / -z] - U).ravel()


def fit(p, n=200):
    lam, r = 1e-2, resid(p)
    for _ in range(n):
        J = np.array([(resid(p + np.eye(7)[i] * h) - r) / h for i, h in enumerate(np.maximum(abs(p) * 1e-6, 1e-7))]).T
        A = J.T @ J
        s = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -J.T @ r)
        rr = resid(p + s)
        if rr @ rr < r @ r:
            done = r @ r - rr @ rr < 1e-10 * (r @ r)
            p, r, lam = p + s, rr, lam * 0.4
            if done:
                break
        else:
            lam *= 3
        if lam > 1e12:
            break
    return p, r


c, size = X.mean(0), np.linalg.norm(np.ptp(X, axis=0))
span = np.linalg.norm(np.ptp(U, axis=0))
best = None
for dist in (1.5, 3.0, 6.0):
    for az in np.arange(0, 2 * np.pi, np.pi / 6):
        for el in (0.1, 0.6):
            v = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])
            p, r = fit(np.r_[c + v * dist * size, np.pi / 2 - el, 0, az + np.pi / 2, span * dist], 60)
            q = (X - p[:3]) @ rot(*p[3:6])
            if p[6] > 0 and (q[:, 2] < 0).all() and (best is None or r @ r < best[1] @ best[1]):
                best = (p, r)
if best is None:
    sys.exit("ERROR no camera found: check the points")
p, r = fit(best[0], 400)
e = np.hypot(*r.reshape(-1, 2).T)
out = {"location": p[:3].round(5).tolist(), "rotation_euler": p[3:6].round(6).tolist(), "lens_mm": round(float(p[6]) * 36 / max(W, H), 3), "size": [W, H], "rms_px": round(float(np.sqrt((e ** 2).mean())), 2)}
json.dump(out, open(a.out, "w"), indent=1)
print("CAM", out)
for n, k in sorted(zip((q.get("name", "?") for q in d["points"]), e), key=lambda t: -t[1])[:4]:
    print("CAM worst", n, round(float(k), 1), "px")
