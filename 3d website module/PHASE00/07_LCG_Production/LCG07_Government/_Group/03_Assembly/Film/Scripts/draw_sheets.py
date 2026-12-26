"""Draws the faces of the four contract sheets (Film/Art/sheet_0..3.png), as in P05-C03 Scene.jsx."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parents[1] / "Art"
OUT.mkdir(exist_ok=True)
s = Path(r"F:\3Dassetgenerator\mindpros_web\app\src\experiences\LCG07-Government\components\P05-C03-ProcurementCredentials\content.js").read_text(encoding="utf-8")
names = re.findall(r"sheet:\s*'([^']+)'", s)
font = ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", 156)
for i, name in enumerate(names):
    im = Image.new("RGB", (1536, 2048), (3, 8, 16))
    d = ImageDraw.Draw(im)
    for j, line in enumerate(["DIR-CPO-", "5652"] if i == 0 else [name]):
        d.text((120, 420 + j * 176), line, font=font, fill=(234, 244, 255), anchor="ls")
    for j, w in enumerate((620, 560, 600, 420, 0, 610, 580, 640, 300)):
        if w:
            d.rectangle((124, 1120 + j * 84, 124 + w * 2, 1140 + j * 84), fill=(47, 93, 134))
    im.save(OUT / f"sheet_{i}.png")
print(names)
