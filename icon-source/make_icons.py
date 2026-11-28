"""Rebuild the site icons from Tony's brain-in-a-jar photo (the Cosyne logo image).

braininjar.jpg (500x529) is the jar on a black background. This cuts the jar out
(lid from a brightness threshold, the glass body and foot from fixed shapes, since
the spotlight on the floor touches the foot), crops tight to the jar, and writes the
favicon set to ../static/ on a transparent background. The photo itself is not
retouched. Needs numpy, scipy and pillow:  python3 make_icons.py
Then run make_card.py to rebuild the link-preview card.
"""
import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, '..', 'static')
SRC = os.path.join(HERE, 'braininjar.jpg')


def cutout():
    """The jar on a transparent background, cropped tight (RGBA, 300x456)."""
    im = Image.open(SRC).convert('RGB')
    L = np.array(im.convert('L')).astype(float)
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    m = L > 30                     # knob, lid and rim stand out from the black
    m[128:, :] = False
    body = (xx >= 119) & (xx <= 375) & (yy >= 115) & (yy <= 457)        # glass cylinder
    foot = ((xx - 247.5) / 141) ** 2 + ((yy - 457) / 27) ** 2 <= 1      # base, seen from above
    m = m | body | foot
    m = nd.binary_closing(m, structure=np.ones((3, 3)), iterations=4)
    m = nd.binary_fill_holes(m)
    lab, n = nd.label(m)
    m = lab == (np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1)
    m = nd.binary_opening(m, iterations=2)
    a = Image.fromarray((m * 255).astype(np.uint8))
    a = a.filter(ImageFilter.GaussianBlur(3.5)).point(lambda v: 255 if v > 128 else 0)
    a = a.filter(ImageFilter.GaussianBlur(0.8))
    jar = im.convert('RGBA')
    jar.putalpha(a)
    return jar.crop(a.getbbox())


def square(jar, px, pad=0.0, bg=(0, 0, 0, 0)):
    """Jar centred in a px-by-px square, its height filling all but `pad` of it."""
    s = px * (1 - pad) / jar.height
    j = jar.resize((max(1, round(jar.width * s)), max(1, round(jar.height * s))), Image.LANCZOS)
    c = Image.new('RGBA', (px, px), bg)
    c.alpha_composite(j, ((px - j.width) // 2, (px - j.height) // 2))
    return c


if __name__ == '__main__':
    jar = cutout()
    for px, name, pad in [(16, 'favicon-16x16.png', 0), (32, 'favicon-32x32.png', 0),
                          (192, 'android-chrome-192x192.png', 0.02),
                          (512, 'android-chrome-512x512.png', 0.02)]:
        square(jar, px, pad).save(os.path.join(STATIC, name), optimize=True)
    square(jar, 256).save(os.path.join(STATIC, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    # iOS paints transparency black, so the home-screen icon sits on white with a margin.
    square(jar, 180, 0.12, (255, 255, 255, 255)).convert('RGB').save(
        os.path.join(STATIC, 'apple-touch-icon.png'), optimize=True)
    print('icons written to', os.path.normpath(STATIC))
