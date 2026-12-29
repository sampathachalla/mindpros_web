"""Makes scroll videos (AV1, and H.264 as the fallback) from the pictures a scene shows on the website now.

python encode_scroll_video.py VERSION [--av1] SCENE [SCENE ...]     e.g. v001 LCG01/P01-C01 LCG02/P01-C02
--av1: only new AV1; the H.264 video the manifest names stays (use it only when the pictures have not changed).
Reads  app/public/cinematic/<SCENE>/manifest.json and its current desktop and mobile pictures; the pictures stay.
Writes <SCENE>/ffmpeg_<VERSION>/<desktop|mobile>/<av1|h264>/c_000.ivf ... and adds "video" to the manifest.

Every file holds CHUNK pictures and starts with a full one, so the player can begin at any file and go both ways.
Both codecs use the IVF layout (32-byte header, then 12 bytes and the data per picture), which is easy to read in the browser.
AV1 is 10-bit, and every scene gets its own setting: the smallest video whose quality (VMAF, against the pictures) stays
within LOSS of a plain 8-bit AV1 video at crf 26, the first version of these videos.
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
H264_CRF = 20
AV1_CRFS = range(34, 42)                    # tried for every scene; higher is smaller
LOSS = {"mean": 0.75, "low": 1.25}          # VMAF points, for all pictures and for the weakest twentieth
CINEMATIC = Path(__file__).resolve().parents[2] / "app" / "public" / "cinematic"
# The pictures are sRGB; tagged so the browser shows the same colours.
SCALE = "scale=out_color_matrix=bt709:out_range=tv,format="
COLOUR = ["-color_primaries", "bt709", "-color_trc", "iec61966-2-1", "-colorspace", "bt709", "-color_range", "tv"]


def run(*args, cwd=None):
    done = subprocess.run([str(a) for a in args], capture_output=True, cwd=cwd)
    if done.returncode:
        sys.exit(done.stderr.decode(errors="replace")[-2000:])
    return done.stdout


def svt(source, count, out, crf, preset, pixels, extra=""):
    run("ffmpeg", "-y", "-loglevel", "error", *source, "-frames:v", count, "-vf", SCALE + pixels, *COLOUR,
        "-c:v", "libsvtav1", "-preset", preset, "-crf", crf, "-g", CHUNK, "-svtav1-params", "lp=4" + extra, out)
    # Both sides get whole-number times: with rounded ones a picture is compared with its neighbour.
    run("ffmpeg", "-loglevel", "error", "-i", out, *source, "-frames:v", count, "-lavfi",
        f"[0:v]format=yuv420p10le,settb=1/{FPS},setpts=N[a];[1:v]{SCALE}yuv420p10le,settb=1/{FPS},setpts=N[b];"
        "[a][b]libvmaf=log_fmt=json:log_path=vmaf.json:n_threads=8", "-f", "null", "-", cwd=out.parent)
    scores = sorted(f["metrics"]["vmaf"] for f in json.loads((out.parent / "vmaf.json").read_text())["frames"])
    return {"mean": sum(scores) / len(scores), "low": scores[len(scores) // 20], "min": scores[0]}


def av1(source, count, tmp):
    goal = svt(source, count, tmp / "plain.ivf", 26, 4, "yuv420p")
    low, high, best = 0, len(AV1_CRFS) - 1, None
    while low <= high or not best:
        middle = (low + high) // 2 if low <= high else 0
        crf = AV1_CRFS[middle]
        trial = tmp / f"{crf}.ivf"
        got = svt(source, count, trial, crf, 1, "yuv420p10le", ":enable-qm=1:qm-min=4")
        if all(got[k] >= goal[k] - LOSS[k] for k in LOSS) or crf == AV1_CRFS[0]:
            best, low = (trial, crf, got), middle + 1
        else:
            high = middle - 1
    out, crf, got = best
    print(f"  crf {crf}: VMAF mean {got['mean']:.2f}, low {got['low']:.2f}, weakest {got['min']:.2f}"
          f" (plain {goal['mean']:.2f}, {goal['low']:.2f}, {goal['min']:.2f}; {(tmp / 'plain.ivf').stat().st_size / 1e6:.2f} MB)", flush=True)
    data, at, packets = out.read_bytes(), 32, []
    while at < len(data):
        size = struct.unpack_from("<I", data, at)[0]
        packet = data[at + 12:at + 12 + size]
        packets.append(packet[2:] if packet[:2] == b"\x12\x00" else packet)      # without the temporal delimiter
        at += 12 + size
    flags = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=flags", "-of", "csv=p=0", out).decode().split()
    level = int(run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=level", "-of", "csv=p=0", out).decode().strip().strip(","))
    return packets, ["K" in f for f in flags], f"av01.0.{level:02}M.10", b"AV01"


def h264(source, count, tmp):
    out = tmp / "all.h264"
    run("ffmpeg", "-y", "-loglevel", "error", *source, "-frames:v", count, "-vf", SCALE + "yuv420p", *COLOUR, "-c:v", "libx264", "-preset", "slow", "-crf", H264_CRF,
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


def encode(scene, version, only_av1):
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
        for name, make in (("av1", av1),) if only_av1 else (("av1", av1), ("h264", h264)):
            with tempfile.TemporaryDirectory() as tmp:
                packets, keys, codec, fourcc = make(source, v["count"], Path(tmp))
            assert len(packets) == v["count"], (scene, device, name, len(packets), v["count"])
            assert keys == [i % CHUNK == 0 for i in range(v["count"])], (scene, device, name, "full pictures are not where they should be")
            sizes[name] = write(folder / name, packets, v["width"], v["height"], fourcc)
            codecs.append({"name": name, "codec": codec, "pattern": f"ffmpeg_{version}/{device}/{name}/c_{{index:03}}.ivf"})
        if only_av1:
            assert v["video"]["chunk"] == CHUNK, (scene, device, "the H.264 video has another chunk size")
            codecs += [c for c in v["video"]["codecs"] if c["name"] == "h264"]
        v["video"] = {"chunk": CHUNK, "codecs": codecs}
        print(f"{scene} {device}: pictures {pictures / 1e6:.1f} MB, {', '.join(f'{k} {b / 1e6:.2f} MB' for k, b in sizes.items())}, {' '.join(c['codec'] for c in codecs)}", flush=True)
    path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


for name in sys.argv[2:]:
    if name != "--av1":
        encode(name, sys.argv[1], "--av1" in sys.argv)
