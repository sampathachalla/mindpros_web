"""Compares two versions of a scene's AV1 scroll video with its original pictures.

python check_quality.py OLD NEW SCENE[:mobile] [SCENE ...]     e.g. v001 v002 LCG02/P06-C05 LCG02/P01-C06:mobile
Prints the size, the quality (VMAF, 100 = like the pictures), the weakest pictures and the flicker of both, and saves
quality.png: the weakest picture of the new video, original / old / new, where it differs most. Look at it before you decide.
Flicker: how far the change from picture to picture is from the originals, in brightness levels of 255. "file change" is
the step from one file to the next; if it is clearly above "inside", the picture jumps every 12 pictures.
"""
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

CINEMATIC = Path(__file__).resolve().parents[2] / "app" / "public" / "cinematic"
OUT = Path(tempfile.gettempdir()) / "scroll_video_check"
CROP = 620, 420


def ffmpeg(*args):
    done = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], capture_output=True, cwd=OUT)
    if done.returncode:
        sys.exit(done.stderr.decode(errors="replace")[-2000:])


def join(folder, out):
    """The small files of a video as one file."""
    parts = [p.read_bytes() for p in sorted(folder.glob("c_*.ivf"))]
    if not parts:
        sys.exit(f"no video in {folder}")
    body, count = [], 0
    for part in parts:
        at = 32
        while at < len(part):
            size = struct.unpack_from("<I", part, at)[0]
            body.append(struct.pack("<IQ", size, count) + part[at + 12:at + 12 + size])
            count += 1
            at += 12 + size
    out.write_bytes(parts[0][:24] + struct.pack("<II", count, 0) + b"".join(body))
    return sum(map(len, parts))


def grey(args, width, height):
    process = subprocess.Popen(["ffmpeg", "-loglevel", "error", *map(str, args), "-f", "rawvideo", "-"], stdout=subprocess.PIPE, cwd=OUT)
    while len(data := process.stdout.read(width * height)) == width * height:
        yield Image.frombytes("L", (width, height), data)


def mean(values):
    return sum(values) / max(1, len(values))


def check(name, versions):
    scene, _, device = name.partition(":")
    device = device or "desktop"
    root = CINEMATIC / scene
    v = json.loads((root / "manifest.json").read_text(encoding="utf-8"))[device]
    width, height, chunk = v["width"], v["height"], v["video"]["chunk"]
    pattern = re.sub(r"\{index:0?(\d+)\}", lambda m: f"%0{int(m[1])}d", v["pattern"])
    source = ["-framerate", 30, "-start_number", v.get("start", 0), "-i", root / pattern]
    print(f"{scene} {device}")
    scores = []
    for version in versions:
        size = join(root / f"ffmpeg_{version}" / device / "av1", OUT / f"{version}.ivf")
        ffmpeg("-i", f"{version}.ivf", *source, "-lavfi",
               "[0:v]format=yuv420p10le,settb=1/30,setpts=N[a];"
               "[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le,settb=1/30,setpts=N[b];"
               "[a][b]libvmaf=log_fmt=json:log_path=vmaf.json:n_threads=8", "-f", "null", "-")
        scores.append([f["metrics"]["vmaf"] for f in json.loads((OUT / "vmaf.json").read_text())["frames"]])
        print(f"  {version}: {size / 1e6:.2f} MB, VMAF mean {mean(scores[-1]):.2f}, weakest {min(scores[-1]):.2f}")
    weakest = sorted(range(len(scores[1])), key=lambda i: scores[1][i])[:5]
    print("  weakest pictures (old, new):", ", ".join(f"{i} ({scores[0][i]:.0f}, {scores[1][i]:.0f})" for i in weakest))

    films = [grey([*source, "-vf", "format=gray"], width, height)]
    films += [grey(["-i", f"{x}.ivf", "-vf", "scale=in_range=tv:out_range=pc,format=gray"], width, height) for x in versions]
    last, steps = None, [([], []), ([], [])]
    for i, (original, *videos) in enumerate(zip(*films)):
        errors = [ImageChops.subtract(x, original, 1, 128) for x in videos]
        if last:
            for k in (0, 1):
                steps[k][i % chunk == 0].append(ImageStat.Stat(ImageChops.difference(errors[k], last[k])).mean[0])
        last = errors
    for version, (inside, change) in zip(versions, steps):
        print(f"  flicker {version}: inside {mean(inside):.2f}, file change {mean(change):.2f}")

    i = weakest[0]
    original = Image.open(root / (pattern % (i + v.get("start", 0)))).convert("RGB")
    images = [original]
    for version in versions:
        ffmpeg("-i", f"{version}.ivf", "-vf", f"select=eq(n\\,{i}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
               "-frames:v", 1, "one.png")
        with Image.open(OUT / "one.png") as image:
            images.append(image.convert("RGB"))
    wide, high = min(CROP[0], width), min(CROP[1], height)
    boxes = [(x, y, x + wide, y + high) for x in range(0, width - wide + 1, 60) for y in range(0, height - high + 1, 60)]
    difference = ImageChops.difference(original, images[2]).convert("L")
    box = max(boxes, key=lambda b: ImageStat.Stat(difference.crop(b)).mean[0])
    row = Image.new("RGB", (3 * CROP[0] + 20, CROP[1]), "#444")
    for k, image in enumerate(images):
        row.paste(image.crop(box), (k * (CROP[0] + 10), 0))
    return row


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    OUT.mkdir(exist_ok=True)
    rows = [check(name, sys.argv[1:3]) for name in sys.argv[3:]]
    sheet = Image.new("RGB", (rows[0].width, (CROP[1] + 10) * len(rows)), "#444")
    for k, row in enumerate(rows):
        sheet.paste(row, (0, k * (CROP[1] + 10)))
    sheet.save(OUT / "quality.png")
    print("close-ups:", OUT / "quality.png")
