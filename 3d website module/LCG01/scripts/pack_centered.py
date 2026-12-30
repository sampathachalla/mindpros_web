"""Puts the centred LCG01 films (centered.py) on the website: WebP pictures with a manifest, only the part the page shows.

python pack_centered.py VERSION PNG_FOLDER [parts] [company] [philosophy]      without names: all three; with parts/f_0040.png ..., company/f_0084.png ... and philosophy/f_0045.png ... in it
Phones keep the approved phone pictures, where the object is in the middle already.
Then:  python ../../SCROLL_VIDEO/encode_scroll_video.py VERSION LCG01/P01-C01-CENTER LCG01/P02-C01-CENTER LCG01/P02-C02-CENTER
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

VERSION, QUALITY = sys.argv[1], 88
CINEMATIC = Path(__file__).resolve().parents[3] / "app" / "public" / "cinematic" / "LCG01"
FILMS = (                                          # pictures, approved scene, first and last picture, picture that stands for it
    ("parts", "P01-C01-PARTS", "P01-C01-CENTER", 40, 119, 40),
    ("company", "P02-C01", "P02-C01-CENTER", 84, 140, 125),
    ("philosophy", "P02-C02", "P02-C02-CENTER", 45, 157, 155),
)

for source, approved, scene, first, last, still in FILMS:
    if sys.argv[3:] and source not in sys.argv[3:]:
        continue
    pictures = [Path(sys.argv[2]) / source / f"f_{i:04}.png" for i in range(first, last + 1)]
    missing = [p.name for p in pictures if not p.exists()]
    assert not missing, f"{source}: pictures are missing: {missing[:5]}"
    out = CINEMATIC / scene
    assert not (out / VERSION).exists(), "versions are never overwritten"
    old = json.loads((CINEMATIC / approved / "manifest.json").read_text(encoding="utf-8"))
    manifest = {key: old[key] for key in ("schema", "status", "render_status", "renderer", "fps", "camera", "alt")}
    manifest |= {"scene_id": scene, "owner_approved": False, "asset_version": VERSION,
                 "source": f"3d website module/LCG01/scripts/centered.py, {source} (Cycles, 1920x1080, 128 samples); phone pictures from {approved}"}
    for device in ("desktop", "mobile"):
        folder = out / VERSION / device / "frames"
        folder.mkdir(parents=True)
        for i, picture in enumerate(pictures):
            target = folder / f"frame_{i:04}.webp"
            if device == "desktop":
                Image.open(picture).convert("RGB").save(target, quality=QUALITY, method=6)
            else:
                shutil.copyfile(CINEMATIC / approved / old["mobile"]["pattern"].replace("{index:04}", f"{first + i:04}"), target)
        width, height = Image.open(target).size
        pattern = f"{VERSION}/{device}/frames/frame_"
        manifest[device] = {"type": "frames", "width": width, "height": height, "count": len(pictures), "start": 0,
                            "pattern": pattern + "{index:04}.webp", "still": f"{pattern}{still - first:04}.webp"}
    manifest["poster"] = manifest["desktop"]["still"]
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("done", scene, len(pictures))
