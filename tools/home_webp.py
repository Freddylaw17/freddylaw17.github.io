#!/usr/bin/env python3
"""Home page card images: make the WebP copies and the lazy-loading markup.

For every card preview on index.html (previews/<city>.png, or a map's own preview.png) this writes
<name>.webp (1200 x 630) and <name>-800.webp (800 x 420) beside the PNG, then makes sure the card
shows it as
  <picture><source type="image/webp" srcset="… -800.webp 800w, ….webp 1200w" sizes="…"><img src="….png" … loading="lazy" decoding="async"></picture>
The first card loads first (fetchpriority="high"), the second without lazy loading, the rest lazily.
The PNG stays for social previews and old browsers. Run after drawing or adding a card preview:
    python3 tools/home_webp.py            # every card
    python3 tools/home_webp.py lima       # make images only for previews whose path contains "lima"
Checked by tests/home_cards_check.js.
"""
import re, sys, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = '(max-width: 710px) 94vw, 470px'

def make(png):
    im = Image.open(png).convert('RGB')
    if im.size != (1200, 630):
        im = im.resize((1200, 630), Image.LANCZOS)
    big, small = png.with_suffix('.webp'), png.with_name(png.stem + '-800.webp')
    im.save(big, 'WEBP', quality=82, method=6)
    im.resize((800, 420), Image.LANCZOS).save(small, 'WEBP', quality=80, method=6)
    print(png.relative_to(ROOT), png.stat().st_size // 1024, 'KB ->', big.stat().st_size // 1024, '/', small.stat().st_size // 1024, 'KB')

home_f = ROOT / 'index.html'
home = home_f.read_text(encoding='utf8')
only = sys.argv[1:]
CARD_IMG = re.compile(r'(?:<picture><source[^>]*>)?<img src="(/?[^"?]+\.png)((?:\?[^"]*)?)" width="1200" height="630" alt="([^"]+)"[^>]*>(?:</picture>)?')
srcs = sorted(set(m.group(1).lstrip('/') for m in CARD_IMG.finditer(home)))
for s in srcs:
    png = ROOT / s
    if only and not any(o in s for o in only):
        if png.with_suffix('.webp').exists() and png.with_name(png.stem + '-800.webp').exists():
            continue
    make(png)

n = 0
def wrap(m):
    global n
    n += 1
    src, q, alt = m.group(1), m.group(2), m.group(3)
    base = '/' + src.lstrip('/')[:-4]
    load = 'fetchpriority="high" ' if n == 1 else ('' if n == 2 else 'loading="lazy" ')
    return (f'<picture><source type="image/webp" srcset="{base}-800.webp 800w, {base}.webp 1200w" sizes="{SIZES}">'
            f'<img src="{src}{q}" width="1200" height="630" alt="{alt}" {load}decoding="async"></picture>')
new = CARD_IMG.sub(wrap, home)
if new != home:
    home_f.write_text(new, encoding='utf8')
    print('index.html: card images updated')
