"""Hullyeah (Rust) lightens the exported card parts. python lighten_card_parts.py IN_DIR OUT_DIR"""
import os, subprocess, sys
HULL = r"F:\3d-stack\hullyeah\target\release\hullyeah.exe"
IN, OUT = sys.argv[1:3]
SKIP = ("HG_Wire", "MC_Tin", "HW_Tin")                       # inside the fan hubs and under the chips
KEEP = {"HG_Print", "MC_Die_Mark", "HG_Blade", "HG_Fin"}      # lettering and shapes the eye follows stay as they are
os.makedirs(OUT, exist_ok=True)
before = after = 0
count = lambda p: sum(1 for l in open(p) if l.startswith("f "))
for f in sorted(os.listdir(IN)):
    if not f.endswith(".obj"):
        continue
    part, mat = f[:-4].split("@")
    if mat in SKIP or part.startswith(("fan_2", "fan_3")) or (mat == "MC_Laser" and part != "memory_chips"):
        continue                                              # fans 2 and 3 are copies of fan 1
    src, dst, n = os.path.join(IN, f), os.path.join(OUT, f), count(os.path.join(IN, f))
    goal = n if mat in KEEP or n < 4000 else max(3000, int(n * (.18 if n > 30000 else .4)))
    if goal < n:
        r = subprocess.run([HULL, "eval", "--in", src, "--unit", "m", "--out-unit", "m", "--no-strict", "-q", "-e", f"| weld(eps=1e-7, preserve_parts=true) | decimate(tris={goal})", "--obj", dst], capture_output=True, text=True)
        if r.returncode or not os.path.exists(dst):
            print("KEPT", f, r.stderr.strip()[:160])
            open(dst, "w").write(open(src).read())
    else:
        open(dst, "w").write(open(src).read())
    m = count(dst)
    before, after = before + n, after + m
    if goal < n:
        print(f, n, "->", m)
print("TOTAL", before, "->", after)