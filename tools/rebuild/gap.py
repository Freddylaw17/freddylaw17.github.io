#!/usr/bin/env python3
"""Recompute the Church Presence Gap Index of a map from the figures in its own page.

Every map's Gap Index is the mean of k component scores (percentile ranks of the
ranked areas, 0-100). One component is residents per church within a walk (ppc);
the others are area figures the page already carries (growth, need ...). The rank
range comes from 1,000 Dirichlet(1,...,1) weightings drawn with seed 20261223; an
area is marked stable ('l') when its 95th-percentile rank is inside the top fifth.

  python3 tools/rebuild/gap.py <city>            check: rebuild from the page, compare
  python3 tools/rebuild/gap.py <city> --ppc F    use new ppc/beyond from access JSON F

The component a score comes from is found by matching: each stored score must equal
the percentile rank of one area figure (or its negative) to within 1 point. Missing
values take 1.5 x the largest ppc, as in the original builds.
"""
import json, subprocess, sys, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = 20261223

def page(city):
    for f in (f'{city}/d.js', f'{city}/index.html'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p) and 'const D=' in open(p, encoding='utf8').read():
            return p
    raise SystemExit(f'no map data for {city}')

def load(path):
    js = os.path.join(ROOT, 'tools', 'rebuild', 'dget.js')
    out = subprocess.run(['node', js, path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def keys(D):
    """One key per area: its id, or id#n when a page repeats an id (Lima has two such pairs)."""
    ids = [str(f['properties']['id']) for f in D['nta']['features']]; seen = {}; out = []
    for i in ids:
        seen[i] = seen.get(i, 0) + 1; out.append(i if ids.count(i) == 1 else f'{i}#{seen[i]}')
    return out


def pct(v):
    v = np.asarray(v, float); o = v.argsort().argsort(); r = np.empty(len(v))
    for val in np.unique(v):
        idx = np.where(v == val)[0]; r[idx] = o[idx].mean()
    return 100 * r / (len(v) - 1)

def match(F, i):
    """Return (key, sign, fill) whose percentile reproduces component i, or None."""
    g = np.array([p['gr'][3][i] for p in F], float)
    best = None
    for key in F[0]['m']:
        vals = [p['m'].get(key, [None])[0] for p in F]
        if not all(isinstance(x, (int, float)) or x is None for x in vals): continue
        ok = [x for x in vals if x is not None]
        if len(ok) < len(vals) * 0.5: continue
        fill = max(ok) * 1.5 if key == 'ppc' else 0
        for s in (1, -1):
            c = pct([s * (x if x is not None else fill) for x in vals])
            d = float(np.abs(np.round(c) - g).max())
            if best is None or d < best[0]: best = (d, key, s, fill)
    return best

def gap(C):
    G = C.mean(1); rank = (-G).argsort().argsort() + 1
    rng = np.random.default_rng(SEED); Wt = rng.dirichlet([1] * C.shape[1], 1000)
    Rk = np.array([(-(C @ w)).argsort().argsort() + 1 for w in Wt])
    lo, hi = np.percentile(Rk, 5, axis=0).astype(int), np.percentile(Rk, 95, axis=0).astype(int)
    return G, rank, lo, hi

def spear(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b)); return float(np.corrcoef(ra, rb)[0, 1])

def main():
    city = sys.argv[1]; D = load(page(city))
    F = [x['properties'] for x in D['nta']['features'] if x['properties'].get('gr')]
    k = len(F[0]['gr'][3]); comps = [match(F, i) for i in range(k)]
    report = dict(city=city, areas=len(F), components=[dict(key=c[1], sign=c[2], maxdiff=c[0]) for c in comps])
    exact = [c for c in comps if c[0] <= 1.0]
    C = np.vstack([pct([c[2] * (p['m'].get(c[1], [None])[0] if p['m'].get(c[1], [None])[0] is not None else c[3]) for p in F])
                   if c[0] <= 1.0 else np.array([p['gr'][3][i] for p in F], float) for i, c in enumerate(comps)]).T
    G, rank, lo, hi = gap(C); top5 = len(F) // 5
    pub = dict(gap=np.array([p['m']['gap'][0] for p in F]), rank=np.array([p['gr'][0] for p in F]),
               cc=np.array([p.get('cc') == 'l' for p in F]))
    new_cc = hi <= top5
    report['check'] = dict(gap_maxdiff=round(float(np.abs(np.round(G, 1) - pub['gap']).max()), 2),
                           rank_same=int((rank == pub['rank']).sum()),
                           stable_published=int(pub['cc'].sum()), stable_rebuilt=int(new_cc.sum()),
                           stable_both=int((pub['cc'] & new_cc).sum()),
                           all_components_matched=len(exact) == k)
    print(json.dumps(report, ensure_ascii=False))

if __name__ == '__main__':
    main()
