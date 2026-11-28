"""Build the site-wide link-preview card, ../static/images/card.png (1200x630).

Tony's brain in a jar (cut out by make_icons.py) on the left, "Tony Zador" and
"Essays" on the right, on white.
Run make_icons.py first if the icon changes. Needs numpy, scipy and pillow (macOS fonts).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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

# The jar, cut out by make_icons.py, on the left.
from make_icons import cutout
jar = cutout()
bh = 500
jar = jar.resize((round(jar.width * bh / jar.height), bh), Image.LANCZOS)
bx, by = 90, (H - bh) // 2
card.alpha_composite(jar, (bx, by))

d = ImageDraw.Draw(card)
tx = bx + jar.width + 64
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
if size > 300_000:   # photo makes the PNG too big; fall back to a 256-color palette
    rgb.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(OUT, optimize=True)
print(OUT, 'raw', size, 'final', os.path.getsize(OUT))
