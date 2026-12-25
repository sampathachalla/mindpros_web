# python sheet.py WORKDIR OUT.png T1,T2,...  : draws the scenes with Jolteon (CPU, 3 at a time) and joins them.
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
W, out, times = Path(sys.argv[1]) / "out", sys.argv[2], sys.argv[3].split(",")
SETS = json.loads(Path("src/experiences/LCG03-Capabilities/story/story.json").read_text())["sets"]      # run it from app/
J = r"F:\3d-stack\jolteon\target\release\jolteon.exe"
def draw(t):
    n = W / f"{round(float(t) * 100):05}"
    r = subprocess.run([J, "eval", f"{n}.jolt", "--backend", "cpu", "--no-strict", "-o", f"{n}.png"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not Path(f"{n}.png").exists():
        return t, None, (r.stdout + r.stderr)[-400:]
    im = Image.open(f"{n}.png").convert("RGB")
    desk = next(s["set"] for s in SETS if float(t) < s["to"]) == "desk"
    x = round(im.width / 2 - 768 * (.7 if desk else .65))      # where the subject stands (shiftOf in camera.js)
    return t, im.crop((x, 0, x + 768, im.height)), ""
with ThreadPoolExecutor(3) as p:
    done = list(p.map(draw, times))
cols = 3 if len(done) > 4 else 2
S = Image.new("RGB", (768 * cols, 432 * ((len(done) + cols - 1) // cols)))
for i, (t, im, err) in enumerate(done):
    if im is None:
        print("FAILED", t, err); continue
    ImageDraw.Draw(im).text((8, 6), f"{t} s", fill=(255, 220, 120))
    S.paste(im, (i % cols * 768, i // cols * 432))
S.save(out)