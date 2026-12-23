"""Turn the raw renders into the web images. python art/compose.py <rawdir> <imgdir>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
RAW, IMG = sys.argv[1], sys.argv[2]
L = lambda n: Image.open(os.path.join(RAW, n)).convert('RGBA')


def save(im, name, q=84):
    p = os.path.join(IMG, name); im.save(p, 'WEBP', quality=q, method=6, alpha_quality=90)
    print(name, im.size, os.path.getsize(p) // 1024, 'KB')


def trim(im, pad=6):
    x0, y0, x1, y1 = im.split()[3].point(lambda v: 255 if v > 6 else 0).getbbox()
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def with_shadow(name, tint, gain, sides='tblr'):
    o, s = L(name + '_o.png'), L(name + '_s.png')
    a = np.asarray(s.split()[3], float) / 255
    a = np.clip((a - 0.16) / 0.84, 0, 1) * gain
    h, w = a.shape; m = 0.16
    x, y = np.linspace(0, 1, w), np.linspace(0, 1, h)
    ease = lambda t: np.clip(t / m, 0, 1) ** 2 * (3 - 2 * np.clip(t / m, 0, 1))
    if 'l' in sides: a = a * ease(x)[None, :]
    if 'r' in sides: a = a * ease(1 - x)[None, :]
    if 't' in sides: a = a * ease(y)[:, None]
    if 'b' in sides: a = a * ease(1 - y)[:, None]
    sh = Image.new('RGBA', o.size, (*tint, 0))
    sh.putalpha(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)))
    return Image.alpha_composite(sh, o)


want = sys.argv[3:] or ['kartal', 'earring', 'worn', 'case', 'box', 'lamp', 'turn']
if 'kartal' in want: save(fit(L('kartal.png'), 1100), 'kartal.webp', 86)
if 'earring' in want: save(fit(trim(L('earring.png')), 260), 'earring.webp', 88)
if 'worn' in want: save(fit(trim(L('worn.png')), 220), 'worn.webp', 88)
if 'case' in want: save(with_shadow('case', (92, 14, 48), 0.80), 'case.webp')
if 'box' in want: save(with_shadow('box', (92, 14, 48), 0.80), 'box.webp')
if 'lamp' in want:
    a, b = L('lamp_off.png'), L('lamp_on.png')
    box = b.split()[3].getbbox(); box = (box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4)
    save(fit(a.crop(box), 560), 'lamp-off.webp'); save(fit(b.crop(box), 560), 'lamp-on.webp')
if 'turn' in want:
    n, c, k, h = 36, 6, 300, 600
    sheet = Image.new('RGBA', (c * k, n // c * h))
    for i in range(n): sheet.paste(L(f'turn_{i:02d}.png'), (i % c * k, i // c * h))
    save(sheet, 'turn.webp', 82)
