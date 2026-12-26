"""Copies the unchanged desk pictures (approved master only) into a new film folder and lists what is still missing.
python copy_desk.py OLD_DIR NEW_DIR [check]     check: only say which pictures are desk pictures"""
import json
import math
import shutil
import sys
from pathlib import Path

FPS = 24
STORY = json.loads((Path(__file__).resolve().parents[1] / "story.json").read_text(encoding="utf-8"))
old, new = Path(sys.argv[1]), Path(sys.argv[2])
first = lambda t: math.ceil(t * FPS - 1e-6)
scene = set()       # pictures drawn by film.py, with its two exceptions
for name, s in STORY["shots"].items():
    if name[0].isdigit():
        scene |= set(range(first(187.4 if name == "06" else s["from"]), first(312 if name == "10D" else s["to"])))
desk = {f for s in STORY["sets"] if s["set"] == "desk" for f in range(first(s["from"]), first(s["to"]))} - scene
total = set(range(312 * FPS))
print(f"scenes {len(scene)}, desk {len(desk)}, in neither {len(total - scene - desk)}, beyond the end {len((scene | desk) - total)}")
if len(sys.argv) > 3:
    sys.exit()
for f in desk:
    p = new / f"f_{f:05}.png"
    if not p.exists():
        shutil.copy2(old / p.name, p)
gaps = [f for f in sorted(total) if not (new / f"f_{f:05}.png").exists() or not (new / f"f_{f:05}.png").stat().st_size]
print(f"missing {len(gaps)}", gaps[:10])
