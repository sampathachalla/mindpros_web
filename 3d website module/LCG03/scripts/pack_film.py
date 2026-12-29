"""Puts the scenes of LCG03 and LCG04 on the website: one folder with pictures and a manifest for each scene.

python pack_film.py VERSION [SCENE ...]      e.g. v001 P03-C02-S01     without scenes: all
Nothing is rendered: the pictures come from the finished film (FILM below, 24 a second, 1280 x 720). A shot that has a
newer, more detailed render (Frames24_v003) takes that one. Every second picture is used, 12 for each second of film.
The four device films (DEVICES below) are 1920 x 1080 and hold every second picture already.
Then make the scroll videos:  python ../../SCROLL_VIDEO/encode_scroll_video.py VERSION LCG03/P03-C02-S01 ...
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

FILM = Path(r"F:\mindpros\07_LCG_Production\LCG03_Capabilities\_Group\03_Assembly\Film")
DEVICE_FILMS = FILM.parent / "Devices" / "Frames"    # one folder for each film
CINEMATIC = Path(__file__).resolve().parents[3] / "app" / "public" / "cinematic"
FPS, EVERY, QUALITY = 24, 2, 90
PHONE = 544, 1008                 # an upright picture: the object above, room for the text below
PHONE_SHARE, PHONE_TOP = 0.74, 0.13  # share of the width that is kept (the left is empty), and where it starts

# scene: folder, seconds of the film, second at which the picture cuts to another place, alt text
SCENES = {
    "P03-C01-S01": ("LCG03", 0, 9.9, None, "The white keys of a small desk keypad rise and glow, and the camera goes into the key with three people on it"),
    "P03-C02-S01": ("LCG03", 10, 20.8, None, "A server cabinet with one open role; a cloud engineer unit slides in and the sign changes to role filled"),
    "P03-C02-S02": ("LCG03", 22.5, 36.6, 27.5, "From the laptop key of the keypad to a drawing that becomes a circuit board and then a finished laptop"),
    "P03-C02-S03": ("LCG03", 38.2, 52.3, 43.2, "From the robot key to an AI chip that answers requests and sends one of them to human review"),
    "P03-C02-S04": ("LCG03", 53.9, 68.0, 58.9, "From the team chart key to three rails, design, build and vendor, that all arrive at launch"),
    "P03-C02-S05": ("LCG03", 69.6, 83.7, 74.6, "From the server key to two server cabinets that keep running when one power feed fails"),
    "P03-C02-S06": ("LCG03", 85.3, 98.4, 90.3, "From the government key to a services contract that gets four checks and a seal"),
    "P10-C01-S01": ("LCG03", 105, 114.8, None, "One server unit, one cabinet and one large cabinet: individual, team and program"),
    "P10-C02-S01": ("LCG03", 115, 125.9, None, "A cloud specialist unit docks into its place, and role, tools and team light up"),
    "P10-C02-S02": ("LCG03", 127, 135.6, None, "Four specialist units slide into one cabinet, one project pod"),
    "P10-C02-S03": ("LCG03", 136, 144.7, None, "Five server cabinets light up one after another"),
    "P10-C03-S01": ("LCG03", 145, 155.6, None, "A cabinet with an open role; the role is written down on the screen beside it"),
    "P10-C03-S02": ("LCG03", 156, 163.7, None, "Three candidate units are tested on one bench, and two pass"),
    "P10-C03-S03": ("LCG03", 164, 171.7, None, "Two candidates, each with a short profile on a screen"),
    "P10-C03-S04": ("LCG03", 172, 179.7, None, "A complete team cabinet beside a screen with the checks of day 30, 60 and 90"),
    "P07-C01-S01": ("LCG04", 180, 193.6, 187.4, "Across the desk to a golden computer, through its mesh, to a board with an AI chip and four subjects around it"),
    "P07-C02-S01": ("LCG04", 194, 205.6, None, "A workflow of five steps: input, AI, decision, human review and output"),
    "P07-C02-S02": ("LCG04", 206, 214.7, None, "A consultant unit waits until the owner, decisions, backlog and definition of done are clear"),
    "P07-C02-S03": ("LCG04", 215, 223.7, None, "A storage unit is replaced and the map of the cabinet is updated with it"),
    "P07-C02-S04": ("LCG04", 224, 232.7, None, "Capture, staffing, compliance and technical plans come together in one file before the award"),
    "P11-C01-S01": ("LCG04", 233, 242.7, None, "A policy, a request and a form go into an AI server, and the result shows on a screen"),
    "P11-C02-S01": ("LCG04", 243, 254.6, None, "A box of approved sources, and an answer on the screen that names its source"),
    "P11-C02-S02": ("LCG04", 255, 263.7, None, "Tickets are sorted into three trays, and a service manager approves"),
    "P11-C02-S03": ("LCG04", 264, 272.7, None, "A form is scanned, and a person checks the one field that is not certain"),
    "P11-C03-S01": ("LCG04", 273, 283.6, None, "Five parts of a decision: user, task, source, risk and outcome"),
    "P11-C03-S02": ("LCG04", 284, 291.7, None, "Four sample documents are tested, corrected and tested again"),
    "P11-C03-S03": ("LCG04", 292, 299.7, None, "An AI service is connected to three business systems, one of them locked"),
    "P11-C03-S04": ("LCG04", 300, 307.7, None, "A screen shows the health of the AI service, with sample data"),
}

# The two devices built from their parts and opened again. scene: folder, film, alt text
DEVICES = {
    "P03-C01-S01": ("LCG03", "codex_combine", "The parts of a small desk keypad float apart, come together one by one, and its keys light up"),
    "P10-C03-S05": ("LCG03", "codex_explode", "The desk keypad opens into its parts: keys, switches, top plate, circuit board, battery and tray"),
    "P07-C01-S01": ("LCG04", "spark_combine", "The parts of a small golden AI computer float apart and come together one by one into the finished computer"),
    "P11-C03-S05": ("LCG04", "spark_explode", "The golden AI computer opens into its parts: mesh front, fans, heat pipes, circuit board, storage and base"),
}


def smooth(a, b, x):
    u = min(1, max(0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def find(i):
    newer = FILM / "Frames24_v003" / f"f_{i:05}.png"
    return newer if newer.exists() else FILM / "Frames24" / f"f_{i:05}.png"


def upright(picture):
    """The part with the object, above; its upper and lower edges run into black."""
    width, height = picture.size
    left = round(width * (1 - PHONE_SHARE))
    part = picture.crop((left, 0, width, height))
    part = part.resize((PHONE[0], round(PHONE[0] * part.height / part.width)), Image.LANCZOS)
    mask = Image.new("L", part.size, 255)
    draw = ImageDraw.Draw(mask)
    for y in range(part.height):
        edge = min(smooth(0, 0.14, y / part.height), smooth(0, 0.22, 1 - y / part.height))
        draw.line([(0, y), (part.width, y)], fill=round(255 * edge))
    out = Image.new("RGB", PHONE)
    out.paste(part, (0, round(PHONE[1] * PHONE_TOP)), mask)
    return out


def pack(scene, version):
    device = DEVICES.get(scene) if version != "v001" or scene not in SCENES else None
    if device:
        group, film, alt = device
        cut = None
    else:
        group, start, end, cut, alt = SCENES[scene]
    root = CINEMATIC / group / scene
    assert not (root / version).exists(), f"{root / version} exists, versions are never overwritten"
    pictures = sorted((DEVICE_FILMS / film).glob("f_*.png")) if device else [find(i) for i in range(round(start * FPS), round(end * FPS), EVERY)]
    missing = [p.name for p in pictures if not p.exists()]
    assert pictures and not missing, (scene, "pictures are missing", missing[:3])
    folders = {device: root / version / device / "frames" for device in ("desktop", "mobile")}
    for folder in folders.values():
        folder.mkdir(parents=True)
    for n, path in enumerate(pictures):
        picture = Image.open(path).convert("RGB")
        if cut:                                     # through black, as on the first version of the film
            light = smooth(0.05, 0.4, abs(start + n * EVERY / FPS - cut))
            if light < 1:
                picture = picture.point(lambda p: round(p * light))
        for device, image in (("desktop", picture), ("mobile", upright(picture))):
            image.save(folders[device] / f"frame_{n:04}.webp", quality=QUALITY, method=4)
    newer = sum("v003" in str(p) for p in pictures)
    manifest = {
        "scene_id": scene, "schema": "mindpros.cinematic.manifest/1", "status": "ACTIVE", "render_status": "PREVIEW",
        "owner_approved": False, "renderer": "frames", "asset_version": version, "fps": 30, "alt": alt,
        "source": f"LCG03 _Group/03_Assembly/Devices, film {film}" if device else f"LCG03 _Group/03_Assembly/Film, seconds {start} to {end}, {newer} of {len(pictures)} pictures from the detailed render (v003)",
    }
    for device, (width, height) in (("desktop", picture.size), ("mobile", PHONE)):
        pattern = f"{version}/{device}/frames/frame_"
        manifest[device] = {"type": "frames", "width": width, "height": height, "count": len(pictures), "start": 0,
                            "pattern": pattern + "{index:04}.webp", "still": f"{pattern}{len(pictures) - 1:04}.webp"}
    manifest["poster"] = manifest["desktop"]["still"]
    (root / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{group}/{scene}: {len(pictures)} pictures{'' if device else f', {newer} detailed'}", flush=True)


for name in sys.argv[2:] or {**SCENES, **DEVICES}:
    pack(name, sys.argv[1])
