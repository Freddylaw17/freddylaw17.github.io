#!/usr/bin/env python3
"""Carry the effect of changed church listings into a map's walking-access figures and Gap Index.

  python3 tools/rebuild/apply.py <city> <access.json> [--dry-run]

<access.json> comes from `tools/rebuild/access.py <city> --ref <version the page figures
were built from>`: one rebuild with the current church list and one with the earlier
list, on the same network and residents. For each area:

  residents per church  published x (rebuilt now / rebuilt earlier)
  share beyond a walk   published + (rebuilt now - rebuilt earlier), kept in 0..100

so an area that no changed church can reach keeps its published figure exactly, and the
rest of the original build (its own network and residents) is kept. Then the Gap Index
is recomputed from the page's components (tools/rebuild/gap.py), with the same 1,000
seeded weightings: score, rank, 90% rank range and the stable top-fifth mark.

Edits every page of the city that carries its own copy of the data (e.g. vienna/de).
"""
import json, os, re, sys, glob, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap as G

ROOT = G.ROOT


def pages(city):
    d = os.path.join(ROOT, city, 'd.js')
    if os.path.exists(d): return [d]
    out = [os.path.join(ROOT, city, 'index.html')]
    for f in sorted(glob.glob(os.path.join(ROOT, city, '*', 'index.html'))):
        if 'const D=' in open(f, encoding='utf8').read(): out.append(f)
    return out


def fmt(old_tok, v):
    """Write v with as many decimals as the old number had."""
    if v is None: return 'null'
    dec = len(old_tok.split('.')[1]) if '.' in old_tok else 0
    return f'{v:.{dec}f}' if dec else str(int(round(v)))


def new_values(D, R):
    F = [x['properties'] for x in D['nta']['features']]; K = G.keys(D)
    upd = {}
    for key, p in zip(K, F):
        r = R.get(key); m = p.get('m', {})
        if not r: continue
        ch = {}
        a, b0, b1 = (m.get('ppc') or [None])[0], r.get('ppc_ref'), r.get('ppc')
        if a and b0 and b1 and abs(b1 / b0 - 1) > 1e-9: ch['ppc'] = a * b1 / b0
        elif a and b0 and not b1: ch['ppc'] = None
        a, b0, b1 = (m.get('beyond') or [None])[0], r.get('beyond_ref'), r.get('beyond')
        if a is not None and b0 is not None and b1 is not None and abs(b1 - b0) > 1e-9: ch['beyond'] = min(100, max(0, a + b1 - b0))
        if ch: upd[key] = ch
    return upd


def regap(D, upd):
    """Gap Index after the change, carried as a difference so unchanged parts keep their published values.

    The page holds the components only rounded, so a rebuild from it is not always exact.
    Both the 'before' and 'after' Gap Index are rebuilt the same way from the page; the
    published score, components, rank and rank range then move by the difference.
    """
    KF = [(kk, x['properties']) for kk, x in zip(G.keys(D), D['nta']['features']) if x['properties'].get('gr')]
    FK = [kk for kk, _ in KF]; F = [p for _, p in KF]
    n = len(F); k = len(F[0]['gr'][3]); comps = [G.match(F, i) for i in range(k)]
    ip = [i for i, c in enumerate(comps) if c[1] == 'ppc' and c[0] <= 1.0]
    if len(ip) != 1: raise SystemExit('residents-per-church component not found')
    def build(new):
        cols = []
        for i, c in enumerate(comps):
            if i == ip[0]:
                vals = [(upd.get(kk, {}).get('ppc', p['m']['ppc'][0]) if new else p['m']['ppc'][0]) for kk, p in zip(FK, F)]
                fill = max(v for v in vals if v) * 1.5
                cols.append(G.pct([v if v else fill for v in vals]))
            elif c[0] <= 1.0:
                cols.append(G.pct([c[2] * (p['m'].get(c[1], [None])[0] if p['m'].get(c[1], [None])[0] is not None else c[3]) for p in F]))
            else:  # source figure not on the page: keep the stored score
                cols.append(np.array([p['gr'][3][i] for p in F], float))
        C = np.vstack(cols).T
        return (C,) + G.gap(C)
    C0, g0, r0, lo0, hi0 = build(False); C1, g1, r1, lo1, hi1 = build(True)
    gpub = np.array([p['m']['gap'][0] for p in F], float); gnew = gpub + (g1 - g0)
    rpub = np.array([p['gr'][0] for p in F], float); key = rpub + (r1 - r0)
    rank = np.lexsort((-gnew, key)).argsort() + 1
    lo = np.clip(np.array([p['gr'][1] for p in F]) + (lo1 - lo0), 1, n); hi = np.clip(np.array([p['gr'][2] for p in F]) + (hi1 - hi0), 1, n)
    lo = np.minimum(lo, rank); hi = np.maximum(hi, rank); top5 = n // 5
    out = {}
    for j, p in enumerate(F):
        comp = [int(round(p['gr'][3][i] + C1[j, i] - C0[j, i])) for i in range(k)]
        out[FK[j]] = dict(gap=round(float(gnew[j]), 1), gr=[int(rank[j]), int(lo[j]), int(hi[j]), comp],
                                 cc='l' if hi[j] <= top5 else '')
    return out


def edit(path, D, upd, gp):
    t = open(path, encoding='utf8').read(); start = t.index('const D=')
    K = G.keys(D); changed = 0
    pos = t.find('"features":[', start); bounds = []
    for _ in K:  # the area features, in order
        a = t.find('{"type":"Feature"', pos); b = t.find('{"type":"Feature"', a + 1)
        bounds.append(a); pos = a + 1
    for n_, fid in enumerate(K):
        u = upd.get(fid, {}); q = gp.get(fid)
        a = bounds[n_]; b = bounds[n_ + 1] if n_ + 1 < len(bounds) else t.find('"boro"', a)
        if b < 0: b = len(t)
        s = t[a:b]; s0 = s
        if '"id":' + json.dumps(D['nta']['features'][n_]['properties']['id'], ensure_ascii=False) not in s:
            raise SystemExit(f'{path}: area {fid} not where expected')
        for key, v in u.items():
            mt = re.search(r'"' + key + r'":\[(-?[0-9.]+(?:[eE][-+]?[0-9]+)?|null)', s)
            if mt: s = s[:mt.start(1)] + fmt(mt.group(1) if mt.group(1) != 'null' else '0.00', v) + s[mt.end(1):]
        if q:
            mt = re.search(r'"gap":\[(-?[0-9.]+|null)', s)
            if mt: s = s[:mt.start(1)] + fmt(mt.group(1) if mt.group(1) != 'null' else '0.0', q['gap']) + s[mt.end(1):]
            i = s.find('"gr":[')
            if i >= 0:
                e = i + 5; d = 0
                while True:
                    if s[e] == '[': d += 1
                    elif s[e] == ']':
                        d -= 1
                        if not d: break
                    e += 1
                s = s[:i + 5] + json.dumps(q['gr'], separators=(',', ':')) + s[e + 1:]
            s = re.sub(r'"cc":"[a-z]*"', '"cc":"' + q['cc'] + '"', s, count=1)
        if s != s0:
            delta = len(s) - len(s0); t = t[:a] + s + t[b:]; changed += 1
            bounds = bounds[:n_ + 1] + [x + delta for x in bounds[n_ + 1:]]
    # city-wide share beyond a 15-minute walk (D.acc["1200"]), moved by the same difference
    al = R_ALL.get('now'), R_ALL.get('ref')
    if al[0] and al[1] and isinstance(D.get('acc'), dict) and isinstance(D['acc'].get('1200'), dict):
        i = t.find('"acc":{', start); j = t.find('"1200":{', i)
        if i > 0 and j > 0:
            e = t.find('}', j); seg = t[j:e]
            for k in ('beyond', 'res'):
                mt = re.search('"' + k + r'":(-?[0-9.]+(?:[eE][-+]?[0-9]+)?)', seg)
                if mt:
                    v = max(0.0, float(mt.group(1)) + al[0][k] - al[1][k]); seg = seg[:mt.start(1)] + repr(v) + seg[mt.end(1):]
            t = t[:j] + seg + t[e:]
    return t, changed


R_ALL = {}


def main():
    city, f = sys.argv[1], sys.argv[2]; dry = '--dry-run' in sys.argv
    R = json.load(open(f)); P = pages(city)
    a_ = R.get('_all', {})
    if 'beyond' in a_ and 'beyond_ref' in a_:
        R_ALL['now'] = dict(beyond=a_['beyond'], res=a_['res']); R_ALL['ref'] = dict(beyond=a_['beyond_ref'], res=a_['res_ref'])
    D = G.load(P[0]); upd = new_values(D, R); gp = regap(D, upd)
    KF = [(kk, x['properties']) for kk, x in zip(G.keys(D), D['nta']['features']) if x['properties'].get('gr')]
    F = [p for _, p in KF]
    old_cc = {kk for kk, p in KF if p.get('cc') == 'l'}; new_cc = {k for k, v in gp.items() if v['cc'] == 'l'}
    name = {kk: x['properties'].get('n') for kk, x in zip(G.keys(D), D['nta']['features'])}
    pubppc = {kk: (x['properties'].get('m', {}).get('ppc') or [None])[0] for kk, x in zip(G.keys(D), D['nta']['features'])}
    rep = dict(city=city, areas_with_new_access=len(upd),
               largest_ppc_change=sorted(((round(100 * (v['ppc'] / p - 1), 1) if v.get('ppc') and p else None), name[k])
                                         for k, v in upd.items() for p in [pubppc[k]]
                                         if v.get('ppc') and p)[-3:],
               rank_changes=sum(1 for kk, p in KF if gp[kk]['gr'][0] != p['gr'][0]),
               stable_added=[name[k] for k in sorted(new_cc - old_cc)], stable_removed=[name[k] for k in sorted(old_cc - new_cc)])
    print(json.dumps(rep, ensure_ascii=False))
    if dry: return
    for path in P:
        Dp = G.load(path); original = open(path, encoding='utf8').read()
        t, n = edit(path, Dp, upd, gp); open(path, 'w', encoding='utf8').write(t)
        try:
            chk = G.load(path)
        except subprocess.CalledProcessError:
            open(path, 'w', encoding='utf8').write(original); raise SystemExit(f'{path}: data no longer parses; left unchanged')
        bad = [p['properties']['n'] for kk, p in zip(G.keys(chk), chk['nta']['features']) if kk in gp and
               (p['properties'].get('gr') != gp[kk]['gr'])]
        if bad or len(chk['nta']['features']) != len(Dp['nta']['features']):
            open(path, 'w', encoding='utf8').write(original); raise SystemExit(f'{path}: check after edit failed {bad[:3]}; left unchanged')
        print(' ', os.path.relpath(path, ROOT), n, 'areas edited')


if __name__ == '__main__':
    main()
