#!/usr/bin/env python3
"""Turn each home-page city thumbnail into a transparent "plate" in the brand's teal data scale.

Mock-up helper only. It reads the existing 1200x630 thumbnails (flat colours: page grey,
a nine-step yellow-red ramp, purple church dots with a white rim, a title on the left)
and writes one transparent WebP per city holding just the map:

  ramp step 1..9  ->  the guide's teal scale, light to dark (darker = fewer churches per resident)
  church dots     ->  Ink
  no-data grey    ->  the guide's no-data colour
  page grey, title and caption text -> transparent

Usage: plates.py <repo root> <out dir> [max_w max_h]
       PLATES_ONLY=<id>[,<id>] plates.py ...     to redo single cities

Writes <out dir>/<city id>.webp, plus <out dir>/s/ (fits 200 px) and <out dir>/m/ (fits 400 px).
Stops with an error if any city ends up without a plate.
"""
import re, sys, os
import numpy as np
from PIL import Image, ImageFilter

REPO, OUT = sys.argv[1], sys.argv[2]
MAXW = int(sys.argv[3]) if len(sys.argv) > 3 else 760
MAXH = int(sys.argv[4]) if len(sys.argv) > 4 else 600
os.makedirs(OUT, exist_ok=True)

def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

BG = [hx('eef0f5'), hx('eef0f4')]
RAMP = [hx(h) for h in 'ffffcc ffeda0 fed976 feb24c fd8d3c fc4e2a e31a1c bd0026 800026'.split()]
WHITE = [hx('ffffff')]
DOT = [hx('3b2a8c')]
NODATA = [hx('d4d7de')]
TEXT = [hx(h) for h in '17192a 4a4e69 808293 9c9faf'.split()]
PAL = np.array(BG + RAMP + WHITE + DOT + NODATA + TEXT, dtype=np.int32)
CLS = np.array([0, 0] + list(range(1, 10)) + [10, 11, 12] + [13] * 4)

TEAL = [hx(h) for h in 'E2F4EC 98CBB8 409887 126960 004640'.split()]
def teal(i):
    """i in 0..8 -> colour interpolated along the five guide anchors."""
    t = i / 8 * 4
    a = int(np.floor(t)); b = min(a + 1, 4); f = t - a
    return tuple(int(round(TEAL[a][k] + (TEAL[b][k] - TEAL[a][k]) * f)) for k in range(3))

OUTCOL = np.zeros((14, 4), dtype=np.uint8)
for i in range(9): OUTCOL[i + 1] = (*teal(i), 255)
OUTCOL[10] = (255, 255, 255, 255)
OUTCOL[11] = (*hx('10263F'), 255)
OUTCOL[12] = (*hx('E6E6E1'), 255)

html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
cards = re.findall(r'<a class="card" href="/([^"]+)/" id="c-([^"]+)".*?<img src="([^"]+)"', html, flags=re.S)
n = 0
ONLY = os.environ.get('PLATES_ONLY')
for href, cid, src in cards:
    if ONLY and cid not in ONLY.split(','):
        continue
    im = Image.open(os.path.join(REPO, src.split('?')[0].lstrip('/'))).convert('RGB')
    a = np.asarray(im)[:, 425:, :].astype(np.int32)
    h, w, _ = a.shape
    code = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    uniq, inv = np.unique(code, return_inverse=True)
    u = np.stack([(uniq >> 16) & 255, (uniq >> 8) & 255, uniq & 255], axis=1)
    d = ((u[:, None, :] - PAL[None, :, :]) ** 2).sum(axis=2)
    cls = CLS[d.argmin(axis=1)][inv].reshape(h, w)
    # the map itself: shaded areas and no-data areas
    is_map = ((cls >= 1) & (cls <= 9)) | (cls == 12)
    # Everything that could belong to the map: shaded areas, no-data areas, church dots and their white rims.
    body = is_map | (cls == 10) | (cls == 11)
    # Seeds are solid pieces of shaded map (5 px or more across). Grow them through `body` only, so dots and
    # rims on the map are kept while title glyphs, whose anti-aliased edges can land on ramp colours but which
    # have no solid shaded core, are never reached.
    L = lambda m: Image.fromarray((m * 255).astype(np.uint8))
    cur = np.asarray(L(is_map).filter(ImageFilter.MinFilter(5))) > 0
    if cur.sum() < 0.05 * is_map.sum():
        # a map drawn as small cells (Lima's hexagons) has no 5 px cores: seed from 3 px cores instead
        cur = np.asarray(L(is_map).filter(ImageFilter.MinFilter(3))) > 0
    for _ in range(500):
        nxt = (np.asarray(L(cur).filter(ImageFilter.MaxFilter(5))) > 0) & body
        if (nxt == cur).all():
            break
        cur = nxt
    keep = cur
    # caption strip at the bottom of the thumbnail: shaded map only
    keep[588:, :] &= ((cls[588:, :] >= 1) & (cls[588:, :] <= 9))
    out = OUTCOL[np.where(keep, cls, 0)]
    img = Image.fromarray(out, 'RGBA')
    bb = img.getbbox()
    if not bb:
        print('empty', cid); continue
    img = img.crop(bb)
    s = min(MAXW / img.width, MAXH / img.height, 1.0)
    if s < 1.0:
        img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    img.save(os.path.join(OUT, cid + '.webp'), 'WEBP', quality=86, method=4)
    # two smaller copies for srcset: s/ fits 200 px (phone lists), m/ fits 400 px
    for sub, most in (('s', 200), ('m', 400)):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
        small = Image.open(os.path.join(OUT, cid + '.webp')).convert('RGBA')
        small.thumbnail((most, most), Image.LANCZOS)
        small.save(os.path.join(OUT, sub, cid + '.webp'), 'WEBP', quality=82, method=4)
    n += 1
print('plates written:', n, '(each also in s/ and m/)')
if n != len(cards) and not ONLY:
    sys.exit('%d of %d cities have no plate: see the lines marked empty above' % (len(cards) - n, len(cards)))
