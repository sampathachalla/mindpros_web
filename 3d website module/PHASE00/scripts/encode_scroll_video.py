"""Makes scroll videos (AV1, and H.264 as the fallback) from the pictures a scene shows on the website now.

python encode_scroll_video.py VERSION SCENE [SCENE ...]     e.g. v001 LCG01/P01-C01 LCG02/P01-C02
Reads  app/public/cinematic/<SCENE>/manifest.json and its current desktop and mobile pictures; the pictures stay.
Writes <SCENE>/ffmpeg_<VERSION>/<desktop|mobile>/<av1|h264>/c_000.ivf ... and adds "video" to the manifest.

Every file holds CHUNK pictures and starts with a full one, so the player can begin at any file and go both ways.
Both codecs use the IVF layout (32-byte header, then 12 bytes and the data per picture), which is easy to read in the browser.
"""
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

CHUNK = 12
FPS = 30
AV1_CRF, H264_CRF = 26, 20
CINEMATIC = Path(__file__).resolve().parents[3] / "app" / "public" / "cinematic"
# The pictures are sRGB; tagged so the browser shows the same colours.
COLOUR = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
          "-color_primaries", "bt709", "-color_trc", "iec61966-2-1", "-colorspace", "bt709", "-color_range", "tv"]


def run(*args):
    done = subprocess.run([str(a) for a in args], capture_output=True)
    if done.returncode:
        sys.exit(done.stderr.decode(errors="replace")[-2000:])
    return done.stdout


def av1(source, count, tmp):
    out = tmp / "all.ivf"
    run("ffmpeg", "-y", "-loglevel", "error", *source, "-frames:v", count, *COLOUR,
        "-c:v", "libsvtav1", "-preset", 4, "-crf", AV1_CRF, "-g", CHUNK, out)
    data, at, packets = out.read_bytes(), 32, []
    while at < len(data):
        size = struct.unpack_from("<I", data, at)[0]
        packet = data[at + 12:at + 12 + size]
        packets.append(packet[2:] if packet[:2] == b"\x12\x00" else packet)      # without the temporal delimiter
        at += 12 + size
    flags = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=flags", "-of", "csv=p=0", out).decode().split()
    level = int(run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=level", "-of", "csv=p=0", out).decode().strip().strip(","))
    return packets, ["K" in f for f in flags], f"av01.0.{level:02}M.08", b"AV01"


def h264(source, count, tmp):
    out = tmp / "all.h264"
    run("ffmpeg", "-y", "-loglevel", "error", *source, "-frames:v", count, *COLOUR, "-c:v", "libx264", "-preset", "slow", "-crf", H264_CRF,
        "-x264-params", f"keyint={CHUNK}:min-keyint={CHUNK}:scenecut=0:bframes=0:open-gop=0:aud=1:repeat-headers=1", out)
    data = out.read_bytes()
    starts = [m.start() for m in re.finditer(rb"\x00\x00\x00\x01\x09", data)] + [len(data)]
    packets = [data[a:b] for a, b in zip(starts, starts[1:])]
    sps = re.search(rb"\x00\x00\x01\x67(...)", data, re.S)[1]
    return packets, [re.search(rb"\x00\x00\x01\x65", p) is not None for p in packets], f"avc1.{sps.hex()}", b"H264"


def write(folder, packets, width, height, fourcc):
    folder.mkdir(parents=True)
    total = 0
    for c in range(0, len(packets), CHUNK):
        part = packets[c:c + CHUNK]
        head = struct.pack("<4sHH4sHHIIII", b"DKIF", 0, 32, fourcc, width, height, FPS, 1, len(part), 0)
        body = b"".join(struct.pack("<IQ", len(p), i) + p for i, p in enumerate(part))
        (folder / f"c_{c // CHUNK:03}.ivf").write_bytes(head + body)
        total += len(head) + len(body)
    return total


def encode(scene, version):
    root = CINEMATIC / scene
    path = root / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for device in ("desktop", "mobile"):
        v = manifest[device]
        assert v["type"] == "frames", (scene, device)
        pattern = root / re.sub(r"\{index:0?(\d+)\}", lambda m: f"%0{int(m[1])}d", v["pattern"])
        source = ["-framerate", FPS, "-start_number", v.get("start", 0), "-i", pattern]
        folder = root / f"ffmpeg_{version}" / device
        assert not folder.exists(), f"{folder} exists, versions are never overwritten"
        pictures = sum((root / v["pattern"].replace("{index:04}", f"{i:04}")).stat().st_size for i in range(v["count"]))
        sizes, codecs = {}, []
        for name, make in (("av1", av1), ("h264", h264)):
            with tempfile.TemporaryDirectory() as tmp:
                packets, keys, codec, fourcc = make(source, v["count"], Path(tmp))
            assert len(packets) == v["count"], (scene, device, name, len(packets), v["count"])
            assert keys == [i % CHUNK == 0 for i in range(v["count"])], (scene, device, name, "full pictures are not where they should be")
            sizes[name] = write(folder / name, packets, v["width"], v["height"], fourcc)
            codecs.append({"name": name, "codec": codec, "pattern": f"ffmpeg_{version}/{device}/{name}/c_{{index:03}}.ivf"})
        v["video"] = {"chunk": CHUNK, "codecs": codecs}
        print(f"{scene} {device}: pictures {pictures / 1e6:.1f} MB, av1 {sizes['av1'] / 1e6:.2f} MB, h264 {sizes['h264'] / 1e6:.2f} MB, {codecs[0]['codec']} {codecs[1]['codec']}", flush=True)
    path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


for name in sys.argv[2:]:
    encode(name, sys.argv[1])
