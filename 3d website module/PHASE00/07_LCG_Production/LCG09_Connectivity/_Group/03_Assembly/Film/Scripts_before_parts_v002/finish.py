"""Finishing touch for every picture: a soft glow round the brightest points, as a real lens gives.  Used by pack.py."""
from PIL import Image, ImageChops, ImageFilter


def finish(im):
    im = im.convert("RGB")
    k = im.width / 1280
    hot = im.point(lambda v: max(0, v - 170) * 3)
    for r, a in ((2.2, .55), (9, .4), (30, .22)):
        im = ImageChops.screen(im, hot.filter(ImageFilter.GaussianBlur(r * k)).point(lambda v, a=a: int(v * a)))
    return im


if __name__ == "__main__":
    import sys
    a = [finish(Image.open(p)).resize((640, 360)) for p in sys.argv[2:]]
    s = Image.new("RGB", (1280, 360 * ((len(a) + 1) // 2)))
    for i, x in enumerate(a):
        s.paste(x, (i % 2 * 640, i // 2 * 360))
    s.save(sys.argv[1], quality=88)
