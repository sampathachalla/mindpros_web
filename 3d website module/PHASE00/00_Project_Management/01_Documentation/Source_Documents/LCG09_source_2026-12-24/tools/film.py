"""Render stills or a stretch of the film in headless Chrome.
  python3 tools/film.py s WIDTH t1 t2 ...          stills to out/still_<t>.jpg
  python3 tools/film.py r FIRST LAST out/c_00.mp4  frames FIRST..LAST-1 at 30 fps
Needs: pip install playwright, playwright install chromium, and ffmpeg.
"""
import base64, json, os, subprocess, sys
from playwright.sync_api import sync_playwright

os.makedirs("out", exist_ok=True)
mode = sys.argv[1]
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist"]

def jpeg(page, call):
    return base64.b64decode(page.evaluate(call).split(",")[1])

with sync_playwright() as p:
    browser = p.chromium.launch(args=ARGS)
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.on("pageerror", lambda e: print("PAGE ERROR", e))
    page.goto("file://" + os.path.abspath("index.html"))
    page.wait_for_function("window.READY", timeout=60000)
    if mode == "s":
        for t in sys.argv[3:]:
            with open(f"out/still_{float(t):06.2f}.jpg", "wb") as f:
                f.write(jpeg(page, f"renderAt({t},{sys.argv[2]})"))
    else:
        first, last, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", "30",
             "-c:v", "mjpeg", "-i", "-", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
             "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-g", "60",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for i in range(first, last):
            enc.stdin.write(jpeg(page, f"renderAt({i / 30})"))
        enc.stdin.close()
        if enc.wait() == 0:
            os.rename(out + ".tmp.mp4", out)
    with open("out/cues.json", "w") as f:
        json.dump(page.evaluate("CUES"), f)
    browser.close()
