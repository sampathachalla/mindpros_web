"""Site files of the LCG06 film: WebP pictures, logos, map.json (clients) and shots.json (places of the tiles in every picture) for React. Version 5, The World of Connectivity:
grey pictures without film light, from world06.py (modes film and map). The page starts with the way in, the desk router that opens (enter06.py, pack_enter06.py: 3.6 s, 54 pictures),
and goes on at second 3.4 of the story, where the inside begins.
python pack08.py            everything that is new; safe to run again"""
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
W, H = 488, 292                                                       # a tile face in CSS pixels
full = json.loads((FILM / "story_v005.json").read_text())
ENTER, EMPTY = 3.6, 54                                                # seconds and pictures of the way in
START, END = 3.4 - ENTER, 75.4                                                # as WEB0 and WEB1 in world06.py
s, st = full["scenes"], full["stops"]
web = lambda t: round(t - START, 2)
story = {"fps": full["fps"], "dur": web(END), "stops": {k: web(v) for k, v in st.items()},
         "signal": {"Figures": web(s["02"][0]), "Delivery": web(s["03"][0]), "Industries": web(s["04"][0] + 1.6), **{k: web(s[k][0]) for k in ("Government", "Healthcare", "Financial Services", "Enterprise")}, "All": web(s["06"][0])},
         "holds": {k: {"Intro": 60, "All": 120, "Government": 80, "Healthcare": 80, "Financial Services": 80, "Enterprise": 80}.get(k, 90) for k in st},
         "scenes": {"LCG06-ENTER": [0, ENTER], "P06-C01": [ENTER, web(s["02"][0])], "P02-C03": [web(s["02"][0]), web(s["03"][0])], "P06-C03": [web(s["03"][0]), web(s["04"][0])], "P06-C02": [web(s["04"][0]), web(s["06"][0])], "P06-C04": [web(s["06"][0]), web(END)]}}
m = json.loads((FILM / "map_v005.json").read_text())
m.update(shots=[[]] * EMPTY + m["shots"], signs=[None] * EMPTY + m["signs"], focus=[.5] * EMPTY + m["focus"])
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
(REACT / "map.json").write_text(json.dumps({"tiles": m["tiles"], "focus": m["focus"]}, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
(REACT / "shots.json").write_text(json.dumps({"signs": m["signs"], "shots": m["shots"]}, separators=(",", ":")), encoding="utf-8")
(REACT / "story.json").write_text(json.dumps({k: story[k] for k in ("fps", "dur", "stops", "signal", "holds", "scenes")}, indent=2), encoding="utf-8")
out, way = PUB / "_group/draft_v005", PUB / "_group/enter_v001"
out.mkdir(parents=True, exist_ok=True)
way.mkdir(exist_ok=True)


def one(p, out=out):
    q = out / f"{p.stem}.webp"
    if not (q.exists() and q.stat().st_mtime >= p.stat().st_mtime):
        shutil.copy2(p, q)


with ThreadPoolExecutor(3) as pool:
    list(pool.map(one, [p for p in sorted((FILM / "Draft/v005").glob("f_*.webp")) if time.time() - p.stat().st_mtime > 3]))      # not one that is being written
for p in sorted((FILM / "Draft/enter_v001").glob("f_*.webp")):
    one(p, way)
have = {int(p.stem[2:]) for p in out.glob("*.webp")}
total = round(story["dur"] * story["fps"]) - EMPTY
print(len(have), "pictures of", total, "| missing", [i for i in range(total) if i not in have][:5], "|",
      round(sum(p.stat().st_size for p in out.glob("*.webp")) / 1e6, 1), "MB |", len(list(dst.iterdir())), "logos")
print("smallest names:", sorted((round(t["size"] * tile_width(t) / W, 1), t["name"]) for t in m["tiles"])[:3])
