"""Puts the opening film (parts_apart.py) or the closing film (parts_together.py) on the website as WebP pictures with a manifest.

python pack_parts.py apart|together PNG_FOLDER      with desktop/f_0000.png ... and mobile/f_0000.png ... in it
Then make the scroll video:  python ../../PHASE00/scripts/encode_scroll_video.py v001 LCG01/P01-C01-PARTS   or LCG02/PARTS-TOGETHER
"""
import json
import sys
from pathlib import Path

from PIL import Image

VERSION, QUALITY = "v001", 88
FILMS = {                                          # folder, pictures, script, alt text
    "apart": ("LCG01/P01-C01-PARTS", 120, "LCG01/scripts/parts_apart.py",
              "The parts of a computer hang apart in the dark; the processor comes forward and its lid lifts off the chip"),
    "together": ("LCG02/PARTS-TOGETHER", 150, "LCG02/scripts/parts_together.py",
                 "The parts of a computer fly together into its case, and the complete computer lights up"),
}
FOLDER, COUNT, SCRIPT, ALT = FILMS[sys.argv[1]]
OUT = Path(__file__).resolve().parents[3] / "app" / "public" / "cinematic" / FOLDER

manifest = {
    "scene_id": FOLDER.split("/")[1], "schema": "mindpros.cinematic.manifest/1", "status": "ACTIVE", "render_status": "PREVIEW",
    "owner_approved": False, "renderer": "frames", "asset_version": VERSION, "fps": 30, "camera": "CAM_PARTS",
    "alt": ALT,
    "source": f"3d website module/{SCRIPT} from MW_P00_Master_v054.blend (Cycles, 128 samples)",
}
assert not (OUT / VERSION).exists(), "versions are never overwritten"
for device in ("desktop", "mobile"):
    pictures = [Path(sys.argv[2]) / device / f"f_{i:04}.png" for i in range(COUNT)]
    assert all(p.exists() for p in pictures), f"{device}: pictures are missing"
    folder = OUT / VERSION / device / "frames"
    folder.mkdir(parents=True)
    for i, p in enumerate(pictures):
        im = Image.open(p).convert("RGB")
        im.save(folder / f"frame_{i:04}.webp", quality=QUALITY, method=6)
    pattern = f"{VERSION}/{device}/frames/frame_"
    manifest[device] = {"type": "frames", "width": im.width, "height": im.height, "count": COUNT, "start": 0,
                        "pattern": pattern + "{index:04}.webp", "still": pattern + "0000.webp"}
manifest["poster"] = manifest["desktop"]["still"]
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
print("done", OUT)
