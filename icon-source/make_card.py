"""Build the site-wide link-preview card, ../static/images/card.png (1200x630).

The Brainbow-filled brain from make_icons.py (icon-master-1024.png, original
colors) on the left, "Tony Zador" and "Essays" on the right, on white.
Run make_icons.py first if the icon changes. Needs pillow (macOS fonts).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'static', 'images', 'card.png')
W, H = 1200, 630

def font(path, name):
    for i in range(20):
        try:
            f = ImageFont.truetype(path, 10, index=i)
        except OSError:
            break
        if ' '.join(f.getname()) == name:
            return path, i
    raise SystemExit(f'font {name} not found in {path}')

AV = '/System/Library/Fonts/Avenir Next.ttc'
bp, bi = font(AV, 'Avenir Next Demi Bold')
rp, ri = font(AV, 'Avenir Next Regular')
name_f = ImageFont.truetype(bp, 92, index=bi)
sub_f = ImageFont.truetype(rp, 50, index=ri)

card = Image.new('RGBA', (W, H), (255, 255, 255, 255))

# Brain: same silhouette and Brainbow crop as make_icons.py, rebuilt here with
# padding before the blur so the top of the brain stays round at this size.
import numpy as np
from scipy import ndimage as nd
from PIL import ImageFilter
im = np.array(Image.open(os.path.join(HERE, 'brain-outline-zadorlab.png')).convert('RGBA')).astype(float)
ink = (im[..., 3] > 60) & (im[..., :3].mean(-1) < 160)
ink[158:, :] = False
m = nd.binary_closing(ink, structure=np.ones((3, 3)), iterations=5)
m = nd.binary_fill_holes(m)
lab, n = nd.label(m)
m = lab == (np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1)
m = nd.binary_opening(m, iterations=3)
mask = Image.fromarray((m * 255).astype(np.uint8))
mask = mask.crop(mask.getbbox())
S = 4   # work at 4x the final size, then downsample
bh = 380
bw = round(mask.width * bh / mask.height)
mask = mask.resize((bw * S, bh * S), Image.BICUBIC)
pad = Image.new('L', (mask.width + 200 * S // 4, mask.height + 200 * S // 4), 0)
pad.paste(mask, (100 * S // 4, 100 * S // 4))
pad = pad.filter(ImageFilter.GaussianBlur(26 * S * bh / 960)).point(lambda v: 255 if v > 128 else 0)
pad = pad.crop(pad.getbbox()).resize((bw, bh), Image.LANCZOS)
fill = Image.open(os.path.join(HERE, 'brainbow.png')).convert('RGB').crop((0, 40, 520, 560))
fill = fill.resize((bw, bw), Image.LANCZOS).crop((0, (bw - bh) // 2, bw, (bw - bh) // 2 + bh))
brain = fill.convert('RGBA')
brain.putalpha(pad)
bx, by = 90, (H - bh) // 2
card.alpha_composite(brain, (bx, by))

d = ImageDraw.Draw(card)
tx = bx + brain.width + 64
name, sub = 'Tony Zador', 'Essays'
nb = d.textbbox((0, 0), name, font=name_f)
sb = d.textbbox((0, 0), sub, font=sub_f)
gap = 34
total = (nb[3] - nb[1]) + gap + (sb[3] - sb[1])
ty = (H - total) // 2
d.text((tx - nb[0], ty - nb[1]), name, font=name_f, fill=(30, 30, 30))
# thin grey rule between name and subtitle, Lil'Log-style
ry = ty + (nb[3] - nb[1]) + gap // 2
d.line([(tx, ry), (tx + 90, ry)], fill=(200, 200, 200), width=3)
d.text((tx - sb[0], ry + gap // 2 - sb[1] + 4), sub, font=sub_f, fill=(110, 110, 110))
# light grey border, so the card's edge shows on white pages
d.rectangle([0, 0, W - 1, H - 1], outline=(235, 235, 235), width=2)

rgb = card.convert('RGB')
rgb.save(OUT, optimize=True)
size = os.path.getsize(OUT)
if size > 300_000:   # Brainbow's grain makes a big PNG; fall back to a 256-color palette
    rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(OUT, optimize=True)
print(OUT, 'raw', size, 'final', os.path.getsize(OUT))
