"""Phase 00: turns the pictures of fly_to_film.py into the site's zoom pictures.
python fly_to_film_pack.py IN_DIR APP_DIR
The colours go from those of the desk pictures to those of the film. The keyboard also melts
into the film's dark studio on the last third, as the film itself does, camera for camera.
Writes phase00/v013/zoom (1920) and zoom-mobile (1280), the manifest and the screen positions.
"""
import json
import sys
from pathlib import Path

from PIL import Image

LCG09 = Path(r"F:\mindpros\07_LCG_Production\LCG09_Connectivity\_Group\03_Assembly\Film")
sys.path.insert(0, str(LCG09 / "Scripts"))
from finish import finish  # noqa: E402

COUNT, MELT, VERSION = 44, 14, "v013"
src, public = Path(sys.argv[1]), Path(sys.argv[2]) / "public/cinematic/phase00"


def soft(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def picture(item, f):
    a, b = (Image.open(src / item / f"{k}_{f:04d}.png").convert("RGB") for k in "ab")
    left = COUNT - f  # pictures left to the end
    if item == "keyboard":
        if left < MELT:
            studio = Image.open(LCG09 / "Frames" / f"f_{945 + left:05}.png").convert("RGB").resize(b.size, Image.LANCZOS)
            b = Image.blend(studio, b, soft(left / MELT))
        b = finish(b)
    return Image.blend(a, b, soft(f / COUNT))


manifest_file, screens_file = public / "manifest.json", public / "pc-screen/v001/desk.json"
manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
screens = json.loads(screens_file.read_text(encoding="utf-8"))
for item in ("codex", "keyboard"):
    for kind, folder, size in (("desktop", "zoom", (1920, 1080)), ("mobile", "zoom-mobile", (1280, 720))):
        (public / VERSION / folder / item).mkdir(parents=True, exist_ok=True)
        manifest["zoom"][kind][item] = {"width": size[0], "height": size[1], "start": 1, "count": COUNT, "pattern": f"{VERSION}/{folder}/{item}/frame_{{index:04}}.webp"}
    for f in range(1, COUNT + 1):
        im = picture(item, f)
        im.save(public / VERSION / "zoom" / item / f"frame_{f:04d}.webp", quality=86, method=4)
        im.resize((1280, 720), Image.LANCZOS).save(public / VERSION / "zoom-mobile" / item / f"frame_{f:04d}.webp", quality=82, method=4)
    screens["zoom"][item] = json.loads((src / item / "screens.json").read_text(encoding="utf-8"))
manifest_file.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
screens_file.write_text(json.dumps(screens, separators=(",", ":")), encoding="utf-8", newline="\n")
print("MB", round(sum(p.stat().st_size for p in (public / VERSION).rglob("*.webp")) / 1e6, 1))
