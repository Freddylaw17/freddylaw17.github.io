#!/usr/bin/env python3
"""Find candidate street photographs on Wikimedia Commons for the preview's photo slots.

usage: python3 -I photos_search.py <out dir>
Writes <out dir>/<slot>/<n>.jpg (small copies to look at), <out dir>/candidates.json (title, author, licence, source
page for each) and <out dir>/sheet-<slot>.jpg (a numbered contact sheet). Nothing here is placed in a design: a person
looks at the sheets and picks, because the brand rule (no identifiable worshippers, public street views) needs eyes.
Only freely licensed files are kept (CC BY, CC BY-SA, CC0, public domain).
"""
import json, os, re, sys, time, html, urllib.error, urllib.parse, urllib.request

API = 'https://commons.wikimedia.org/w/api.php'
UA = 'design-preview-photo-search/1.0 (static site design preview tooling)'
SLOTS = {   # one search a slot: the service allows this kind of client very few requests, so the size is filtered there
    'hero': ['church street houses filew:>2400 -interior -inside -window -organ -altar'],
    'london-facts': ['London church street filew:>1600 -interior -inside -window -organ'],
    'hk-district': ['Hong Kong church filew:>1600 -interior -inside -cathedral -window'],
    'nyc-borough': ['Brooklyn church street filew:>1600 -interior -inside -window'],
    'toronto': ['Toronto church exterior filew:>1600 -interior -inside'],
    'seoul': ['Seoul church filew:>1600 -interior -inside -cathedral -window'],
    'johannesburg': ['Johannesburg church filew:>1600 -interior -inside -window'],
    'dublin': ['Dublin church street filew:>1600 -interior -inside -window'],
    'london-homes': ['London church flats filew:>1600 -interior -inside -window'],
}
OK_LICENCE = re.compile(r'^(cc0|cc by(-sa)? [1-4]\.\d|public domain|pd)', re.I)


def fetch(url, tries=10):
    """One polite request; when the service says it is busy, wait as long as it asks (at most a minute) and try again."""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            wait = min(90, int(e.headers.get('Retry-After') or 30) + 5 + 7 * attempt)
            print(f'  busy, waiting {wait}s', file=sys.stderr, flush=True)
            time.sleep(wait)


def get(params):
    return json.loads(fetch(API + '?' + urllib.parse.urlencode(params)))


def strip(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()


def main(out):
    os.makedirs(out, exist_ok=True)
    cj = os.path.join(out, 'candidates.json')
    found = json.load(open(cj, encoding='utf-8')) if os.path.exists(cj) else {}
    for slot, queries in SLOTS.items():
        rows = found.get(slot, [])
        seen = {r['title'] for r in rows}
        for q in (queries if len(rows) < 8 and not os.environ.get('NO_SEARCH') else []):
            data = get({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrlimit': 50,
                        'gsrsearch': q + ' filetype:bitmap -filetype:tiff', 'prop': 'imageinfo',
                        'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': 500,
                        'iiextmetadatafilter': 'LicenseShortName|Artist|LicenseUrl|ImageDescription|DateTimeOriginal'})
            pages = sorted((data.get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
            for p in pages:
                ii = (p.get('imageinfo') or [{}])[0]
                meta = ii.get('extmetadata') or {}
                lic = strip((meta.get('LicenseShortName') or {}).get('value'))
                if p['title'] in seen or ii.get('mime') != 'image/jpeg' or not OK_LICENCE.match(lic):
                    continue
                w, h = ii.get('width', 0), ii.get('height', 0)
                if w < 1500 or w < h * 1.15:      # landscape, large enough for a hero or a card
                    continue
                seen.add(p['title'])
                rows.append({'title': p['title'], 'query': q, 'w': w, 'h': h, 'licence': lic,
                             'licence_url': strip((meta.get('LicenseUrl') or {}).get('value')),
                             'author': strip((meta.get('Artist') or {}).get('value'))[:120],
                             'description': strip((meta.get('ImageDescription') or {}).get('value'))[:200],
                             'date': strip((meta.get('DateTimeOriginal') or {}).get('value'))[:40],
                             'page': ii.get('descriptionurl'), 'thumb': ii.get('thumburl'), 'original': ii.get('url')})
            time.sleep(6)
        rows = rows[:20]
        d = os.path.join(out, slot)
        os.makedirs(d, exist_ok=True)
        for n, r in enumerate(rows, 1):
            r['n'] = n
            r.pop('error', None)
            # the same small copy from the upload host, which this environment allows
            r['thumb'] = r['thumb'].replace('https://thumb.wikimedia.org/', 'https://upload.wikimedia.org/')
            if os.path.exists(os.path.join(d, f'{n}.jpg')):
                continue
            try:
                with open(os.path.join(d, f'{n}.jpg'), 'wb') as f:
                    f.write(fetch(r['thumb']))
            except Exception as e:
                r['error'] = str(e)[:120]
            time.sleep(1.0)
        found[slot] = rows
        print(slot, len(rows), 'candidates', file=sys.stderr, flush=True)
        json.dump(found, open(cj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    from PIL import Image, ImageDraw
    for slot, rows in found.items():
        tiles = []
        for r in rows:
            p = os.path.join(out, slot, f"{r['n']}.jpg")
            if not os.path.exists(p):
                continue
            try:
                im = Image.open(p).convert('RGB')
            except Exception:
                continue
            im.thumbnail((400, 300))
            t = Image.new('RGB', (410, 330), (255, 255, 255))
            t.paste(im, (5, 24))
            ImageDraw.Draw(t).text((6, 6), f"{r['n']}  {r['licence']}  {r['w']}x{r['h']}", fill=(0, 0, 0))
            tiles.append(t)
        if not tiles:
            continue
        cols = 4
        sheet = Image.new('RGB', (410 * cols, 330 * ((len(tiles) + cols - 1) // cols)), (255, 255, 255))
        for i, t in enumerate(tiles):
            sheet.paste(t, (410 * (i % cols), 330 * (i // cols)))
        sheet.save(os.path.join(out, f'sheet-{slot}.jpg'), quality=82)


if __name__ == '__main__':
    main(sys.argv[1])
