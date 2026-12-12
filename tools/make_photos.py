"""Builds the web pictures of the site from the source photos.
   usage: python3 tools/make_photos.py <folder with the source PNG or JPEG photos> docs/img
   For every photo: two widths, in AVIF and WebP. For the four trade photos, also the "plan" picture:
   the same view as a line drawing on the site's ink, which the page wipes away as the visitor scrolls.
   The partner's portrait (square) and stage photo are only resized."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INK, LINE, GLOW = (13, 11, 43), (176, 182, 255), (128, 136, 255)
TRADES = ['armoire', 'usinage', 'machine', 'maintenance']     # shown with their plan
BANDS = ['atelier', 'bureau']                                 # full-width bands
PORTRAITS = ['richard']                                       # the partner's portrait, square
SCENES = ['scene']                                            # the partner on stage, 4:1

def load(name):
    for ext in ('png', 'jpg', 'jpeg', 'webp'):
        p = os.path.join(SRC, name + '.' + ext)
        if os.path.exists(p): return Image.open(p).convert('RGB')
    return None

def blur(L, s): return np.asarray(L.filter(ImageFilter.GaussianBlur(s))).astype(np.float32) / 255

def plan(im):
    L = im.convert('L')
    d = blur(L, 1.1) - 0.985 * blur(L, 1.76)                  # extended difference of Gaussians: contours
    line = np.clip(-np.tanh(18 * np.minimum(d, 0)), 0, 1)
    fine = np.clip((np.abs(blur(L, 0.6) - blur(L, 1.0)) - 0.012) / 0.03, 0, 1)   # small details
    a = np.clip(line * 1.0 + fine * 0.6, 0, 1)[..., None]
    soft = blur(L, 6)[..., None]                               # a faint fill so volumes still read
    base = np.array(INK, np.float32) + (np.array(GLOW, np.float32) - np.array(INK, np.float32)) * 0.10 * soft
    out = base * (1 - a) + np.array(LINE, np.float32) * a
    h, w = L.size[1], L.size[0]
    grid = np.zeros((h, w, 1), np.float32); grid[::43, :, 0] = 1; grid[:, ::43, 0] = 1
    out = out * (1 - 0.10 * grid) + np.array(GLOW, np.float32) * 0.10 * grid
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def save(im, stem, widths, q_avif, q_webp):
    made = []
    for w in widths:
        if w > im.width: w = im.width
        r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        for ext, kw in (('avif', dict(quality=q_avif, speed=4)), ('webp', dict(quality=q_webp, method=6))):
            p = os.path.join(OUT, f'{stem}-{w}.{ext}')
            r.save(p, **kw); made.append((os.path.basename(p), r.size, os.path.getsize(p)))
    return made

report = []
for n in TRADES:
    im = load(n)
    if im is None: print('missing', n); continue
    report += save(im, n, [1376, 800], 52, 76)
    report += save(plan(im), n + '-plan', [1376, 800], 46, 68)
for n in BANDS:
    im = load(n)
    if im is None: print('missing', n); continue
    report += save(im, n, [1584, 900], 52, 76)
for n in PORTRAITS:
    im = load(n)
    if im is None: continue
    s = min(im.size); l = (im.width - s) // 2; t = max(0, int((im.height - s) * 0.18))
    sq = im.crop((l, t, l + s, t + s))
    report += save(sq, n, [480, 240], 58, 82)
for n in SCENES:
    im = load(n)
    if im is None: continue
    report += save(im, n, [1600, 800], 54, 78)
tot = 0
for name, size, b in report:
    tot += b; print(f'{name:28s} {size[0]}x{size[1]:<5d} {b/1024:6.1f} KB')
print('total', round(tot / 1024), 'KB')
