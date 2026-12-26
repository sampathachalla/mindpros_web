"""LCG05 review: the films before (studio, table, showroom) and after (parts alone on the page), side by side.
  python make_before_after.py OUT.pdf
After: the finished bare render where it exists, otherwise the test picture (32 samples)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WEB = Path(r"F:\3Dassetgenerator\mindpros_web\app\public\cinematic\LCG05")
FULL_S = Path(r"F:\mindpros\07_LCG_Production\LCG05_Products\P04-C02_Five_Product_Showcase\07_Blender\Film\v002_bare")
FULL_G = Path(r"F:\mindpros\07_LCG_Production\LCG05_Products\_Group\03_Assembly\Film\Draft\v002_bare")
TEST = Path(r"C:\Users\sampa\AppData\Local\Temp\claude\s\224125816194\scratchpad\look\test")
PRODUCT_BG, SECTION_BG = (7, 19, 41), (6, 13, 28)
PRODUCTS = ["Operations dashboard", "Kiosk and gates", "Medical cart", "Data centre rack", "Desk and devices"]
SECTIONS = [("sol01", "Categories 1: document to approval"), ("sol02", "Categories 2: plan to public building"), ("sol03", "Categories 3: applications joined"),
            ("net", "Network of the five products"), ("ai01", "Capability 1: approved information"), ("ai02", "Capability 2: defined workflows"),
            ("ai03", "Capability 3: measurable outcomes"), ("ai04", "Capability 4: human oversight")]

W, H = 1920, 1080
font = lambda s, bold=False: ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf", s)


def on(bg, path):
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, (*bg, 255))
    return Image.alpha_composite(base, im).convert("RGB")


def page(title, note, before, after, src):
    p = Image.new("RGB", (W, H), (14, 18, 28))
    d = ImageDraw.Draw(p)
    d.text((70, 50), title, font=font(46, True), fill=(235, 240, 250))
    d.text((70, 115), note, font=font(24), fill=(150, 165, 195))
    box = 870
    for i, (im, label) in enumerate(((before, "Before: studio, table, showroom"), (after, "After: parts straight on the page"))):
        im = im.resize((box, int(im.height * box / im.width)), Image.LANCZOS)
        x, y = 70 + i * (box + 40), 230
        d.text((x, y - 48), label, font=font(28, True), fill=(255, 150, 120) if i == 0 else (120, 200, 255))
        p.paste(im, (x, y))
    d.text((70, H - 60), f"After picture: {src}", font=font(20), fill=(110, 120, 145))
    return p


def main():
    out = Path(sys.argv[1])
    pages = []
    cover = Image.new("RGB", (W, H), (14, 18, 28))
    d = ImageDraw.Draw(cover)
    d.text((70, 380), "LCG05 Products: before and after", font=font(72, True), fill=(235, 240, 250))
    d.text((70, 490), "The animations without the studio, table, board and showroom, drawn straight on the page's dark blue.", font=font(30), fill=(170, 185, 210))
    d.text((70, 540), "Draft for review, 26 December 2026. Not approved.", font=font(30), fill=(170, 185, 210))
    pages.append(cover)
    for k, name in enumerate(PRODUCTS):
        n = k * 198 + 100
        full = FULL_S / f"f_{n:05}.png"
        after, src = (full, "finished render, 64 samples") if full.exists() else (TEST / "story" / f"f_{n:05}.png", "test picture, 32 samples")
        pages.append(page(f"Product {k + 1}: {name}", "Five Product Showcase (P04-C02), middle of the product's story", on(PRODUCT_BG, WEB / "P04-C02" / "film_v001" / f"f_{n:05}.webp"), on(PRODUCT_BG, after), src))
    for key, name in SECTIONS:
        full = FULL_G / key / "f_00045.png"
        after, src = (full, "finished render, 64 samples") if full.exists() else (TEST / "group" / key / "f_00045.png", "test picture, 32 samples")
        pages.append(page(name, "Section film (P04-C03 / P04-C05), picture 45", on(SECTION_BG, WEB / "_group" / "film_v001" / key / "f_00045.webp"), on(SECTION_BG, after), src))
    out.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(out, "PDF", resolution=150, save_all=True, append_images=pages[1:])
    if len(sys.argv) > 2:      # optional folder for a picture of every page
        for i, p in enumerate(pages):
            p.resize((W // 2, H // 2)).save(Path(sys.argv[2]) / f"page_{i + 1:02}.png")
    print("PDF", out, len(pages), "pages")


main()
