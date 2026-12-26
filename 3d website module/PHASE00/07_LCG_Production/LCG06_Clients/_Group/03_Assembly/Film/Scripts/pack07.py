"""Site files of the LCG06 film: WebP pictures, logos, map.json (clients) and shots.json (places of the tiles in every picture) for React. Film version 4.
The chosen stills (stills_v004.json) go beside the code: story/stills and story/stills.json.
python pack06.py            everything that is new; safe to run again"""
import json
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageFont

FILM = Path(__file__).resolve().parents[1]
LOGO = FILM.parents[2] / "P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos"
APP = Path(r"F:\3Dassetgenerator\mindpros_web\app")
PUB, REACT = APP / "public/cinematic/LCG06", APP / "src/experiences/LCG06-Clients/story"
W, H = 488, 308                                                       # a tile face in CSS pixels
story = json.loads((FILM / "story_v004.json").read_text())
m = json.loads((FILM / "map_v004.json").read_text())
clients = json.loads((LOGO / "logos.json").read_text(encoding="utf-8"))["logos"]
font = ImageFont.truetype(str(FILM / "Art/Inter-Bold.ttf"), 100)


def wide(t):
    return font.getlength(t) / 100


def name_lines(name):
    """One line if it can be large, else the two lines that allow the largest letters. Size in face pixels."""
    w, out = name.split(), []
    for lines in [[name]] + [[" ".join(w[:c]), " ".join(w[c:])] for c in range(1, len(w))]:
        z = min(44 if len(lines) == 1 else 39, .92 * W / max(map(wide, lines)))
        out.append(((len(lines) == 1 and z > 34, round(z), -abs(wide(lines[0]) - wide(lines[-1]))), z, lines))
    _, z, lines = max(out)
    return round(z, 1), lines


def tile_width(t):
    """Largest width of the tile on a 1920 page while its logo can be read."""
    return max(r[5] / r[7] - r[3] / 1e4 for s in m["shots"] for r in s if r[0] == t["n"] and r[1] > 50) * 1920


dst = PUB / "P06-C04/v001/logos"
dst.mkdir(parents=True, exist_ok=True)
for n, t in enumerate(m["tiles"]):
    t["n"] = n
    c = [x for x in clients if x["sector"] == t["sector"].lower().replace(" ", "-")][t["i"]]
    k = min(.80 * W / c["width"], .52 * H / c["height"], W / tile_width(t))              # never larger than its own pixels
    z, lines = name_lines(c["name"])
    file = Path(c["file"]).name
    if not (dst / file).exists():
        shutil.copy2(LOGO / c["file"], dst / file)
    t.update(id=c["id"], name=c["name"], file=file, w=c["width"], h=c["height"], logo=[round(c["width"] * k), round(c["height"] * k)], size=z, lines=lines)
REACT.mkdir(parents=True, exist_ok=True)
(REACT / "map.json").write_text(json.dumps({"tiles": m["tiles"]}, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
(REACT / "shots.json").write_text(json.dumps({"signs": m["signs"], "shots": m["shots"]}, separators=(",", ":")), encoding="utf-8")
(REACT / "story.json").write_text(json.dumps({k: story[k] for k in ("fps", "dur", "stops", "signal", "holds", "scenes")}, indent=2), encoding="utf-8")
out = PUB / "_group/draft_v004"
out.mkdir(parents=True, exist_ok=True)


def one(p):
    q = out / f"{p.stem}.webp"
    if not (q.exists() and q.stat().st_mtime >= p.stat().st_mtime):
        Image.open(p).convert("RGB").save(q, quality=82, method=5)


near = REACT / "stills"
near.mkdir(exist_ok=True)
chosen = json.loads((FILM / "stills_v004.json").read_text())
for _, i in chosen:
    Image.open(FILM / f"Draft/v004/f_{i:05}.png").convert("RGB").save(near / f"f_{i:05}.webp", quality=86, method=6)
(REACT / "stills.json").write_text(json.dumps(chosen), encoding="utf-8")
with ThreadPoolExecutor(3) as pool:
    list(pool.map(one, [p for p in sorted((FILM / "Draft/v004").glob("f_*.png")) if time.time() - p.stat().st_mtime > 15]))      # not one that is being written
have = {int(p.stem[2:]) for p in out.glob("*.webp")}
total = round(story["dur"] * story["fps"])
print(len(have), "pictures of", total, "| missing", [i for i in range(total) if i not in have][:5], "|",
      round(sum(p.stat().st_size for p in out.glob("*.webp")) / 1e6, 1), "MB |", len(list(dst.iterdir())), "logos")
print("smallest names:", sorted((round(t["size"] * tile_width(t) / W, 1), t["name"]) for t in m["tiles"])[:3])
