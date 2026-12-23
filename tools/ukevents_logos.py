#!/usr/bin/env python3
"""Fetch each organiser's own site icon for churchmaps.org/ukevents/ and save it as a 96 px PNG.

Usage: python3 tools/ukevents_logos.py [--refresh]
Reads ukevents/data/events.json, writes ukevents/logos/<domain>.png and ukevents/logos/index.json
({domain: file}). Then rebuild with tools/ukevents_build.py, which shows the icon beside the organiser.

Rules:
- Only the organiser's OWN site: the "Organiser website" column, or the date source when that is clearly
  the organiser's own site (never news sites, blogs, Wikipedia, ticket sellers or other bodies).
- Only the icon the site itself publishes for browsers and phones (apple-touch-icon, icon, favicon.ico),
  shown small beside the organiser's name to identify it. No photos, no logos copied from other pages.
- Icons are stored on churchmaps.org so readers' browsers never contact the organiser's site.
- No icon found -> the page shows the organiser's initials instead.
"""
import io, json, os, re, sys, urllib.parse, urllib.request
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = os.path.join(ROOT, 'ukevents')
D = os.path.join(U, 'logos')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; churchmaps-ukevents-icons)'}
# Date sources that are not the organiser's own site.
THIRD_PARTY = ('wikipedia.org', 'ground.news', 'eden.co.uk', 'premierchristian.news', 'e-n.org.uk', 'calendarcustoms.com',
               'catholicchurchtimes.com', 'aleteia.org', 'london.gov.uk', 'psephizo.com', 'jonathanhelser.com',
               'atgtickets.com', 'solidrock.io', 'rcaos.org.uk', 'friendsofessexchurches.org.uk', 'methodist.org.uk',
               'oscar.org.uk', 'squarespace.com', 'alphacanada.org', 'salvationist.org.uk', 'cte.org.uk',
               'london.anglican.org', 'worcestercathedral.org.uk', 'gov.uk')


def host(u):
    h = urllib.parse.urlparse(u).netloc.lower()
    return h[4:] if h.startswith('www.') else h


def org_site(e):
    if e.get('website'):
        return e['website']
    s = e.get('source') or ''
    if s and not any(host(s) == t or host(s).endswith('.' + t) for t in THIRD_PARTY):
        p = urllib.parse.urlparse(s)
        return f'{p.scheme}://{p.netloc}/'
    return ''


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.icons = []
    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == 'link' and a.get('href') and 'icon' in (a.get('rel') or '').lower():
            rel = a['rel'].lower(); sz = re.findall(r'\d+', a.get('sizes') or '')
            score = (3 if 'apple-touch' in rel else 1) * 1000 + (int(sz[0]) if sz else 32)
            self.icons.append((score, a['href']))


def get(url, limit=2_000_000):
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20)
    return r.geturl(), r.read(limit)


def fetch_icon(site):
    from PIL import Image
    cands = []
    try:
        final, page = get(site)
        p = Links(); p.feed(page.decode('utf-8', 'ignore'))
        cands = [urllib.parse.urljoin(final, h) for _, h in sorted(p.icons, reverse=True)]
        base = final
    except Exception:
        base = site
    cands.append(urllib.parse.urljoin(base, '/favicon.ico'))
    for c in cands:
        if c.lower().split('?')[0].endswith('.svg'):
            continue
        try:
            _, b = get(c)
            im = Image.open(io.BytesIO(b))
            if getattr(im, 'n_frames', 1) > 1 and im.format == 'ICO':
                im = max((im.ico.getimage(s) for s in im.ico.sizes()), key=lambda x: x.size[0])
            im = im.convert('RGBA')
            if im.size[0] < 16:
                continue
            im.thumbnail((96, 96), Image.LANCZOS)
            if im.size[0] < 48:   # small favicons: enlarge with hard edges so they stay sharp at 32-40 px
                k = -(-48 // im.size[0])
                im = im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)
            return im, im.size[0]
        except Exception:
            continue
    return None, 0


def main():
    refresh = '--refresh' in sys.argv
    os.makedirs(D, exist_ok=True)
    idx_path = os.path.join(D, 'index.json')
    idx = {} if refresh or not os.path.exists(idx_path) else json.load(open(idx_path))
    evs = json.load(open(os.path.join(U, 'data', 'events.json')))['events']
    sites = {}
    for e in evs:
        s = org_site(e)
        if s:
            sites.setdefault(host(s), s)
    for h, s in sorted(sites.items()):
        if h in idx:
            continue
        im, w = fetch_icon(s)
        if im is None:
            print('no icon  ', h); idx[h] = ''
            continue
        f = re.sub(r'[^a-z0-9.-]', '-', h) + '.png'
        im.save(os.path.join(D, f))
        idx[h] = f
        print(f'icon {w:>3}px', h)
    json.dump(dict(sorted(idx.items())), open(idx_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
