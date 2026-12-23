"""Publishes one scene's pictures to the website as WebP and writes its manifest. Works for drafts and final pictures.
python publish_scene.py RENDERS PUBLIC_DIR VERSION COMPONENT DISTANCE STILL_FRAME CAMERA "ALT TEXT" "SOURCE"
RENDERS holds desktop/f_0000.png ... and mobile/f_0000.png ...; STILL_FRAME is shown for reduced motion.
"""
import json
import os
import sys

from PIL import Image

src, pub, ver, cid, dist, still, cam, alt, source = sys.argv[1:10]
old = os.path.join(pub, "manifest.json")
before = json.load(open(old, encoding="utf-8")) if os.path.exists(old) else None
out = {}
for kind in ("desktop", "mobile"):
    names = sorted(n for n in os.listdir(os.path.join(src, kind)) if n.endswith(".png"))
    assert names == [f"f_{i:04}.png" for i in range(len(names))], f"{kind}: pictures missing"
    d = os.path.join(pub, ver, kind, "frames")
    os.makedirs(d, exist_ok=True)
    size = None
    for i, n in enumerate(names):
        im = Image.open(os.path.join(src, kind, n)).convert("RGB")
        size = size or im.size
        assert im.size == size, (n, im.size)
        im.save(os.path.join(d, f"frame_{i:04}.webp"), quality=84, method=6)
    base = f"{ver}/{kind}/frames/frame_"
    out[kind] = {"type": "frames", "width": size[0], "height": size[1], "count": len(names), "start": 0, "pattern": base + "{index:04}.webp", "still": f"{base}{int(still):04}.webp"}
versions = [v for v in (before["previous_versions"] + [before["asset_version"]] if before else []) if v != ver]
manifest = {"scene_id": cid, "schema": "mindpros.cinematic.manifest/1", "status": "ACTIVE", "render_status": "PREVIEW", "owner_approved": False,
            "renderer": "frames", "asset_version": ver, "previous_versions": versions, **out, "poster": out["desktop"]["still"], "fps": 30, "duration": None,
            "scroll": {"distance": dist}, "camera": cam, "alt": alt, "source": source}
with open(old, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(manifest, fh, indent=1)
print("published", cid, ver, {k: (v["width"], v["height"], v["count"]) for k, v in out.items()})
