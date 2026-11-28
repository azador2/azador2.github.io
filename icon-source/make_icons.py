"""Rebuild the site icons from the Brainbow image.

Fills a brain silhouette (traced from the Zador lab website's brain drawing,
brain-outline-zadorlab.png) with a crop of the Brainbow image (brainbow.png, the
multicolored neurons Tony reuses in his talks), then writes the favicon set to
../static/. Needs numpy, scipy and pillow:  python3 make_icons.py
"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, '..', 'static')
CROP = (200, 120, 720, 640)   # part of brainbow.png that fills the brain
M = 1024                      # master size

# 1. Brain silhouette from the lab-site drawing (drop the cable below the brain).
im = np.array(Image.open(os.path.join(HERE, 'brain-outline-zadorlab.png')).convert('RGBA')).astype(float)
ink = (im[..., 3] > 60) & (im[..., :3].mean(-1) < 160)
ink[158:, :] = False
m = nd.binary_closing(ink, structure=np.ones((3, 3)), iterations=5)
m = nd.binary_fill_holes(m)
lab, n = nd.label(m)
m = lab == (np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1)
m = nd.binary_opening(m, iterations=3)
mask = Image.fromarray((m * 255).astype(np.uint8))
mask = mask.crop(mask.getbbox()).resize((mask.width * 2, mask.height * 2), Image.NEAREST)
w, h = mask.size
s = M * 0.94 / max(w, h)
mask = mask.resize((int(w * s), int(h * s)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(26))
mask = mask.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.5))
alpha = Image.new('L', (M, M), 0)
alpha.paste(mask, ((M - mask.width) // 2, (M - mask.height) // 2))

# 2. Fill with the Brainbow crop, colors boosted so they hold up at 16 px.
fill = Image.open(os.path.join(HERE, 'brainbow.png')).convert('RGB').crop(CROP).resize((M, M), Image.LANCZOS)
fill = ImageEnhance.Contrast(ImageEnhance.Color(fill).enhance(1.45)).enhance(1.25)
icon = fill.convert('RGBA')
icon.putalpha(alpha)
icon.save(os.path.join(HERE, 'icon-master-1024.png'))

def sized(px):
    return icon.resize((px, px), Image.LANCZOS)

for px, name in [(16, 'favicon-16x16.png'), (32, 'favicon-32x32.png'),
                 (192, 'android-chrome-192x192.png'), (512, 'android-chrome-512x512.png')]:
    sized(px).save(os.path.join(STATIC, name), optimize=True)
icon.save(os.path.join(STATIC, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
# iOS paints transparency black, so the home-screen icon sits on white with a margin.
touch = Image.new('RGBA', (180, 180), (255, 255, 255, 255))
small = icon.resize((156, 156), Image.LANCZOS)
touch.alpha_composite(small, (12, 12))
touch.convert('RGB').save(os.path.join(STATIC, 'apple-touch-icon.png'), optimize=True)
print('icons written to', os.path.normpath(STATIC))
