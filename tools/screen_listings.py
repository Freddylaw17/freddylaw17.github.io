#!/usr/bin/env python3
"""Screen every listing on every map for likely errors (README "Accuracy checks").

  python3 tools/screen_listings.py [city ...] [--json FILE]

Three automatic screens, each only a flag for a person to look at:
  dup      two listings with the same name (after removing accents, punctuation and church words)
           within 150 m of each other
  outside  the point is more than 500 m outside every area of the map
  word     the name carries a word that usually marks something other than a congregation
           (school, office, shop, hotel, cemetery, seminary, convent, radio, foundation ...)
The name check in tests/denylist_check.js (other faiths, excluded groups) is not repeated here.
"""
import json, math, os, re, subprocess, sys, unicodedata, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = r'school|escuela|escola|colegio|col[eé]gio|[eé]cole|schule|szko[lł]a|college|academy|academia|university|universidad|universidade|' \
        r'hospital|clinic|cl[ií]nica|office|oficina|escrit[oó]rio|headquarters|secretar[ií]a|bookshop|bookstore|librer[ií]a|livraria|' \
        r'\bshop\b|\bstore\b|tienda|loja|hotel|hostel|restaurant|restaurante|caf[eé]\b|\bbar\b|\bbank\b|cemetery|cementerio|cemit[eé]rio|' \
        r'friedhof|cimeti[eè]re|crematorium|funeral|museum|museo|museu|mus[eé]e|ruins?\b|former\b|demolished|closed\b|seminar|convent|' \
        r'convento|kloster|orphanage|radio|r[aá]dio|\btv\b|televis|studio|\bcamp\b|foundation|fundaci[oó]n|funda[cç][aã]o|stiftung|' \
        r'\bngo\b|charity shop|parking|estacionamento|car park|gift shop|kindergarten|preschool|nursery|guardería|daycare|day care|' \
        r'creche|jard[ií]n de infan|retirement|care home|nursing home|asilo|lar de idosos|warehouse|dep[oó]sito|factory|f[aá]brica'
RW = re.compile(WORDS, re.I)
STOP = set('church iglesia igreja eglise kirche chiesa parish parroquia paroquia parroquial capilla capela chapel chapelle kapelle ' \
           'the of de do da del la le el das dos des di of saint st san santa santo sao s ev evangelical evangelica evangelico ' \
           'catholic catolica catolico ministry ministerio international intl int assembly asamblea assembleia'.split())


def norm(n):
    n = unicodedata.normalize('NFKD', n or '').encode('ascii', 'ignore').decode().lower()
    return ' '.join(w for w in re.findall(r'[a-z0-9]+', n) if w not in STOP)


def load(path):
    js = os.path.join(ROOT, 'tools', 'rebuild', 'dget.js')
    return json.loads(subprocess.run(['node', js, path], capture_output=True, text=True, check=True).stdout)


def cities():
    home = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
    seen = []
    for c in re.findall(r'<a class="card" href="/([a-z0-9-]+)/"', home):
        if c in seen: continue
        for f in (f'{c}/d.js', f'{c}/index.html'):
            p = os.path.join(ROOT, f)
            if os.path.exists(p) and 'const D=' in open(p, encoding='utf8').read(): seen.append(c); break
    return seen


def page(c):
    for f in (f'{c}/d.js', f'{c}/index.html'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p) and 'const D=' in open(p, encoding='utf8').read(): return p


def rows(D):
    if D.get('cong'):
        return [dict(id=x.get('id'), n=x.get('n') or '', la=x.get('la'), lo=x.get('lo'), fm=x.get('fm', ''), ti=x.get('ti', ''), w=x.get('w', '')) for x in D['cong']]
    return [dict(id=i, n=r[0], la=r[7] / 1e5 if r[7] else None, lo=r[8] / 1e5 if r[8] else None, fm=r[1], ti=r[11], w=r[10]) for i, r in enumerate(D.get('cc', []))]


def screen(c):
    import numpy as np
    from scipy.spatial import cKDTree
    import shapely
    from shapely.geometry import shape
    D = load(page(c)); R = rows(D); out = []
    pts = [(i, r) for i, r in enumerate(R) if r['la'] is not None and r['lo'] is not None]
    if pts:
        lat0 = np.mean([r['la'] for _, r in pts]); sc = np.array([111320 * math.cos(math.radians(lat0)), 110950])
        X = np.array([(r['lo'], r['la']) for _, r in pts]) * sc; kt = cKDTree(X)
        for a, b in kt.query_pairs(150):
            ra, rb = pts[a][1], pts[b][1]; na, nb = norm(ra['n']), norm(rb['n'])
            if na and na == nb: out.append(dict(city=c, flag='dup', n=ra['n'], other=rb['n'], id=ra['id'], id2=rb['id']))
        polys = [shape(f['geometry']) for f in D['nta']['features'] if f.get('geometry')]
        if polys:
            u = shapely.union_all([p.buffer(0) for p in polys]).buffer(500 / sc[1])
            P = shapely.points([r['lo'] for _, r in pts], [r['la'] for _, r in pts]); inside = shapely.contains(u, P)
            for (i, r), ok in zip(pts, inside):
                if not ok: out.append(dict(city=c, flag='outside', n=r['n'], id=r['id']))
    for r in R:
        m = RW.search(r['n'])
        if m: out.append(dict(city=c, flag='word', n=r['n'], id=r['id'], word=m.group(0), fm=r['fm']))
    return len(R), out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; js = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    if js in args: args.remove(js)
    allf = []; tot = collections.Counter()
    for c in args or cities():
        n, f = screen(c); allf += f; k = collections.Counter(x['flag'] for x in f)
        print(f'{c}: {n} listings, ' + ', '.join(f'{v} {k_}' for k_, v in sorted(k.items())) if f else f'{c}: {n} listings, none flagged', flush=True)
        tot['listings'] += n; tot.update(k)
    print(dict(tot))
    if js: json.dump(allf, open(js, 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
