"""Site files of the LCG06 film: WebP pictures, logos, and one map.json for React (camera of every picture, places of the tiles, clients).
python pack06.py            everything that is new; safe to run again"""
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageFont

FILM = Path(__file__).resolve().parents[1]
LOGO = FILM.parents[2] / "P06-C04_Client_Logo_Showcase/03_Local_Assets/Client_Logos"
APP = Path(r"F:\3Dassetgenerator\mindpros_web\app")
PUB, REACT = APP / "public/cinematic/LCG06", APP / "src/experiences/LCG06-Clients/story"
W, H = 488, 308                                                       # a tile face in CSS pixels
story = json.loads((FILM / "story.json").read_text())
m = json.loads((FILM / "map_v001.json").read_text())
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
    """Width of the tile on a 1920 page at the stop of its own sector."""
    c = m["cams"][round(story["stops"][t["sector"]] * story["fps"])]
    x = [sum(c[j] * v for j, v in enumerate((*p, 1))) / sum(c[8 + j] * v for j, v in enumerate((*p, 1))) for p in t["at"][:2]]
    return (x[1] - x[0]) * 1920


dst = PUB / "P06-C04/v001/logos"
dst.mkdir(parents=True, exist_ok=True)
for t in m["tiles"]:
    c = [x for x in clients if x["sector"] == t["sector"].lower().replace(" ", "-")][t["i"]]
    k = min(.80 * W / c["width"], .52 * H / c["height"], W / tile_width(t))              # never larger than its own pixels
    z, lines = name_lines(c["name"])
    file = Path(c["file"]).name
    if not (dst / file).exists():
        shutil.copy2(LOGO / c["file"], dst / file)
    t.update(id=c["id"], name=c["name"], file=file, w=c["width"], h=c["height"], logo=[round(c["width"] * k), round(c["height"] * k)], size=z, lines=lines)
m["tiles"].sort(key=lambda t: -t["at"][0][1])                         # back to front
REACT.mkdir(parents=True, exist_ok=True)
(REACT / "map.json").write_text(json.dumps(m, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
shutil.copy2(FILM / "story.json", REACT / "story.json")
out = PUB / "_group/draft_v001"
out.mkdir(parents=True, exist_ok=True)


def one(p):
    q = out / f"{p.stem}.webp"
    if not (q.exists() and q.stat().st_mtime >= p.stat().st_mtime):
        Image.open(p).convert("RGB").save(q, quality=82, method=5)


with ThreadPoolExecutor(3) as pool:
    list(pool.map(one, sorted((FILM / "Draft/v001").glob("f_*.png"))[:-1] if len(list((FILM / "Draft/v001").glob("f_*.png"))) < round(story["dur"] * story["fps"]) else sorted((FILM / "Draft/v001").glob("f_*.png"))))
have = {int(p.stem[2:]) for p in out.glob("*.webp")}
total = round(story["dur"] * story["fps"])
print(len(have), "pictures of", total, "| missing", [i for i in range(total) if i not in have][:5], "|",
      round(sum(p.stat().st_size for p in out.glob("*.webp")) / 1e6, 1), "MB |", len(list(dst.iterdir())), "logos")
print("smallest names:", sorted((round(t["size"] * tile_width(t) / W, 1), t["name"]) for t in m["tiles"])[:3])
