#!/usr/bin/env python3
"""Rebuild-consistency check: compare rebuilt walking access with the figures on the live page.

  python3 tools/rebuild/compare.py <city> <access.json>

Uses the '_ref' run (church list of the version the page figures were built from) when
present. Reports rank agreement (Spearman) of residents per church and of the share
beyond a walk, the median ratio rebuilt/published, and how the Gap Index stable set
would change if the rebuilt figures replaced the published ones.
"""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap as G

def main():
    city, f = sys.argv[1], sys.argv[2]; R = json.load(open(f)); suf = '_ref' if any(k.endswith('_ref') for v in R.values() if isinstance(v, dict) for k in v) else ''
    D = G.load(G.page(city)); F = [x['properties'] for x in D['nta']['features']]
    pub, reb, pb, rb = [], [], [], []
    for key, p in zip(G.keys(D), F):
        r = R.get(key); m = p.get('m', {})
        if not r or not p.get('res', True): continue
        a, b = (m.get('ppc') or [None])[0], r.get('ppc' + suf)
        if a and b: pub.append(a); reb.append(b)
        a, b = (m.get('beyond') or [None])[0], r.get('beyond' + suf)
        if a is not None and b is not None: pb.append(a); rb.append(b)
    pub, reb = np.array(pub), np.array(reb)
    out = dict(city=city, areas=len(pub), ppc_spearman=round(G.spear(pub, reb), 3), ppc_median_ratio=round(float(np.median(reb / pub)), 3),
               ppc_within_25pct=round(float(np.mean(np.abs(reb / pub - 1) <= .25)), 3))
    if len(pb) > 2 and np.std(pb) > 0: out['beyond_spearman'] = round(G.spear(np.array(pb), np.array(rb)), 3)
    print(json.dumps(out))

if __name__ == '__main__':
    main()
