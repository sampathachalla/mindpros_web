"""Where the letters of scene 01 stand in the picture and when each one is struck -> letters.json (Blender and React).  python make_letters.py
u, v: shares of the picture; at: story seconds; key: the key that is pressed."""
import json
import random
from pathlib import Path
from PIL import ImageFont

W, H = 1280, 720
LINES = [  # text, font, size px, letter spacing em, centre height, first and last strike
    ("CONTACT MINDPROS", "seguisb.ttf", 15, .2, .07, 3.25, 4.75),
    ("Start with the need,", "seguisb.ttf", 64, -.026, .148, 4.95, 5.9),
    ("not the solution.", "seguisb.ttf", 64, -.026, .24, 6.0, 6.85),
    ("Share the constraint, requirement, or outcome. MindPROS can respond with the right", "segoeui.ttf", 17.5, 0, .318, 7.0, 7.9),
    ("next step — whether that is one specialist, a delivery team, an AI use case, or an", "segoeui.ttf", 17.5, 0, .354, 7.9, 8.8),
    ("infrastructure program.", "segoeui.ttf", 17.5, 0, .39, 8.8, 9.4),
]
KEYS = {" ": "SPACE", ",": "COMMA", ".": "PERIOD", "—": "MINUS"}
R = random.Random(9)
out = []
for n, (s, font, size, gap, v, a, b) in enumerate(LINES):
    f = ImageFont.truetype("C:/Windows/Fonts/" + font, 200)
    adv = [f.getlength(c) * size / 200 + gap * size for c in s]
    x, k = (W - sum(adv)) / 2, 0
    row = []
    for i, c in enumerate(s):
        u = (x + adv[i] / 2) / W
        x += adv[i]
        t = a + (b - a) * i / (len(s) - 1) + (R.random() - .5) * .05
        row.append({"c": c, "u": round(u, 4), "at": round(t, 3), "key": KEYS.get(c, c.upper())})
    out.append({"text": s, "size": size, "v": v, "gap": gap, "letters": row})
p = Path(__file__).resolve().parents[1] / "letters.json"
p.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print([(l["text"][:14], l["letters"][0]["u"], l["letters"][-1]["u"]) for l in out])
