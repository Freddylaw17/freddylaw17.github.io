#!/usr/bin/env python3
"""Walking access to churches (2SFCA, 15-minute walk = 1,200 m) rebuilt from open, pinned inputs.

The original city builds (build/<city>/access.py) read street networks and population
grids that were downloaded into temporary folders and not kept. This tool rebuilds the
same measure from inputs anyone can fetch again:

  street and path network  Overture Maps transportation segments, release RELEASE below
                           (mostly OpenStreetMap), motorways and trunk links left out
  residents                WorldPop 2020 constrained 100 m grid, scaled in each area to
                           the area population the map already shows (m.pop)
  areas                    the map's own area shapes (D.nta)
  churches                 the map's own list (D.cong, or D.cc in Sao Paulo), at the
                           current version and at any earlier git version

Method (as in the original builds): each resident grid point and each church snaps to
the nearest network node (snap distance counted, capped at 300 m). A church serves the
residents within 1,200 m on the network; its supply is 1 / residents served. A
resident's access is the sum of supplies of the churches within reach; an area's
residents per church (ppc) is 1 / its population-weighted mean access, and 'beyond'
is the share of its residents with no listed church within reach.

  python3 tools/rebuild/access.py <city> [--ref GITREF] [--out FILE]

--ref adds a second run with the church list from that git version (same network and
residents), so the effect of changed listings can be isolated. Output JSON:
{area id: {"ppc": .., "beyond": .., "ppc_ref": .., "beyond_ref": ..}, "_all": {...}}.
"""
import argparse, json, os, subprocess, sys, time, hashlib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RELEASE = '2026-12-16.0'
OVERTURE = f's3://overturemaps-us-west-2/release/{RELEASE}/theme=transportation/type=segment/*'
WORLDPOP = 'https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/{src}/{iso}/{iso_l}_ppp_2020_constrained.tif'
ISO = {'accra': 'GHA', 'auckland': 'NZL', 'bogota': 'COL', 'buenos-aires': 'ARG', 'johannesburg': 'ZAF', 'lagos': 'NGA',
       'lima': 'PER', 'manila': 'PHL', 'nairobi': 'KEN', 'santiago': 'CHL', 'sao-paulo': 'BRA', 'sydney': 'AUS',
       'toronto': 'CAN', 'vienna': 'AUT', 'kinshasa': 'COD', 'dar-es-salaam': 'TZA', 'kampala': 'UGA'}
LIM, SNAPCAP = 1200.0, 300.0
CACHE = os.environ.get('REBUILD_CACHE', '/tmp/churchmaps-rebuild')


def page(city):
    for f in (f'{city}/d.js', f'{city}/index.html'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p) and 'const D=' in open(p, encoding='utf8').read():
            return f
    raise SystemExit(f'no map data for {city}')


def load_d(rel, ref=None):
    js = os.path.join(ROOT, 'tools', 'rebuild', 'dget.js')
    if ref:
        src = subprocess.run(['git', '-C', ROOT, 'show', f'{ref}:{rel}'], capture_output=True, check=True).stdout
        tmp = os.path.join(CACHE, 'ref_' + hashlib.md5((ref + rel).encode()).hexdigest())
        open(tmp, 'wb').write(src); rel = tmp
    else:
        rel = os.path.join(ROOT, rel)
    return json.loads(subprocess.run(['node', js, rel], capture_output=True, text=True, check=True).stdout)


def keys_of(D):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gap
    return gap.keys(D)


def churches(D):
    if 'cong' in D:
        return np.array([(c['la'], c['lo']) for c in D['cong'] if c.get('la') is not None and c.get('lo') is not None], float)
    return np.array([(r[7] / 1e5, r[8] / 1e5) for r in D['cc'] if r[7] and r[8]], float)


def network(bbox, city):
    f = os.path.join(CACHE, f'{city}_net_{RELEASE}.npz')
    if os.path.exists(f):
        z = np.load(f); return z['xy'], z['e']
    import duckdb, shapely
    con = duckdb.connect(); con.sql('LOAD httpfs')
    con.sql("CREATE SECRET (TYPE s3, KEY_ID '', SECRET '', REGION 'us-west-2')")
    x0, y0, x1, y1 = bbox
    q = f"""select geometry, class, subclass from read_parquet('{OVERTURE}', hive_partitioning=1)
            where subtype='road' and bbox.xmin<{x1} and bbox.xmax>{x0} and bbox.ymin<{y1} and bbox.ymax>{y0}
            and class not in ('motorway') and not (class='trunk' and coalesce(subclass,'')='link')"""
    rows = con.sql(q).fetchall()
    geoms = shapely.from_wkb([r[0] for r in rows])
    key = {}; E = []
    def nid(x, y):
        k = (round(x, 7), round(y, 7))
        if k not in key: key[k] = len(key)
        return key[k]
    for g in geoms:
        parts = getattr(g, 'geoms', [g])
        for p in parts:
            cs = np.asarray(p.coords)
            ids = [nid(x, y) for x, y in cs]
            for a, b in zip(ids, ids[1:]):
                if a != b: E.append((a, b))
    xy = np.array(list(key.keys()), float); e = np.array(E, np.int64)
    os.makedirs(CACHE, exist_ok=True); np.savez_compressed(f, xy=xy, e=e)
    return xy, e


def residents(D, city, bbox):
    import rasterio, shapely
    from rasterio.windows import from_bounds
    from shapely.geometry import shape
    from shapely.strtree import STRtree
    iso = ISO[city]; arr = None; last = None
    for src in ('BSGM', 'maxar_v1'):
        url = WORLDPOP.format(src=src, iso=iso, iso_l=iso.lower())
        loc = os.path.join(CACHE, os.path.basename(url))
        if not os.path.exists(loc):  # the WorldPop server does not serve byte ranges: fetch the whole file once
            r_ = subprocess.run(['curl', '-sfL', '--retry', '3', '-o', loc + '.part', url])
            if r_.returncode: last = f'{url} curl {r_.returncode}'; continue
            os.replace(loc + '.part', loc)
        with rasterio.open(loc) as r:
            win = from_bounds(*bbox, r.transform); arr = r.read(1, window=win, boundless=True, fill_value=0).astype(float)
            T = r.window_transform(win)
        print('residents grid', url, hashlib.md5(open(loc, 'rb').read()).hexdigest(), flush=True); break
    if arr is None: raise SystemExit(f'WorldPop grid not found for {iso}: {last}')
    arr[~np.isfinite(arr)] = 0; arr[arr < 0] = 0
    rows, cols = np.nonzero(arr > 0); v = arr[rows, cols]
    xs = T.c + (cols + .5) * T.a; ys = T.f + (rows + .5) * T.e
    A = D['nta']['features']; polys = [shape(f['geometry']) for f in A]; tree = STRtree(polys)
    pi, gi = tree.query(shapely.points(xs, ys), predicate='within')
    sid = np.full(len(xs), -1); sid[pi] = gi
    pts, ids = [], []
    for i, f in enumerate(A):
        pop = (f['properties'].get('m', {}).get('pop') or [0])[0] or 0
        mk = sid == i
        if pop <= 0: continue
        if v[mk].sum() <= 0:
            c = polys[i].representative_point(); pts.append((c.y, c.x, pop)); ids.append(i); continue
        sc = pop / v[mk].sum()
        pts += list(zip(ys[mk], xs[mk], v[mk] * sc)); ids += [i] * int(mk.sum())
    return np.array(pts, float), np.array(ids)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('city'); ap.add_argument('--ref'); ap.add_argument('--out')
    a = ap.parse_args(); city = a.city; t0 = time.time()
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    os.makedirs(CACHE, exist_ok=True)
    rel = page(city); D = load_d(rel)
    A = D['nta']['features']
    allc = []
    for f in A:
        g = f['geometry']; cs = g['coordinates']
        flat = np.concatenate([np.asarray(r).reshape(-1, 2) for poly in (cs if g['type'] == 'MultiPolygon' else [cs]) for r in poly])
        allc.append(flat)
    allc = np.concatenate(allc); pad = 0.02
    bbox = (allc[:, 0].min() - pad, allc[:, 1].min() - pad, allc[:, 0].max() + pad, allc[:, 1].max() + pad)
    lat0 = (bbox[1] + bbox[3]) / 2; SC = np.array([111320. * np.cos(np.radians(lat0)), 110950.])  # x (lon), y (lat)
    xy, e = network(bbox, city); print(city, 'network nodes', len(xy), 'edges', len(e), round(time.time() - t0), 's', flush=True)
    m = xy * SC; w = np.hypot(*(m[e[:, 0]] - m[e[:, 1]]).T); n = len(xy)
    M = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    kt = cKDTree(m)
    P, PS = residents(D, city, bbox); print('resident points', len(P), round(P[:, 2].sum()), round(time.time() - t0), 's', flush=True)
    pd_, pn = kt.query(np.c_[P[:, 1], P[:, 0]] * SC); pdc = np.minimum(pd_, SNAPCAP)
    sets = {'now': churches(D)}
    if a.ref: sets['ref'] = churches(load_d(rel, a.ref))
    U = np.unique(np.concatenate(list(sets.values())), axis=0)
    cd, cn = kt.query(np.c_[U[:, 1], U[:, 0]] * SC)
    order = np.argsort(pn); pn_s = pn[order]
    st = np.searchsorted(pn_s, np.arange(n)); en = np.searchsorted(pn_s, np.arange(n), side='right')
    uniq = np.unique(cn); reach_u = {}
    for k in range(0, len(uniq), 64):
        ch = uniq[k:k + 64]; Dm = dijkstra(M, indices=ch, limit=LIM)
        for r_, u in enumerate(ch):
            row = Dm[r_]; nd = np.where(np.isfinite(row))[0]; nd = nd[en[nd] > st[nd]]
            if len(nd):
                pp = np.concatenate([order[st[q]:en[q]] for q in nd]); dd = np.repeat(row[nd], en[nd] - st[nd])
            else:
                pp, dd = np.array([], int), np.array([])
            reach_u[u] = (pp, dd)
        del Dm
    print('churches', {k: len(v) for k, v in sets.items()}, 'walk search done', round(time.time() - t0), 's', flush=True)
    idx = {tuple(c): i for i, c in enumerate(U)}
    res = {}
    for name, CH in sets.items():
        Ai = np.zeros(len(P)); nearest = np.full(len(P), np.inf)
        for c in CH:
            i = idx[tuple(c)]; pp, dd = reach_u[cn[i]]
            d = dd + pdc[pp] + min(cd[i], SNAPCAP); mk = d <= LIM; pp, d = pp[mk], d[mk]
            Rj = 1 / max(P[pp, 2].sum(), 1); np.add.at(Ai, pp, Rj); np.minimum.at(nearest, pp, d)
        out = {}; K = keys_of(D)
        for i, f in enumerate(A):
            mk = PS == i; ww = P[mk, 2]; tot = ww.sum()
            if tot <= 0: continue
            acc = (Ai[mk] * ww).sum() / tot
            out[K[i]] = dict(ppc=(1 / acc if acc > 0 else None), beyond=100 * ww[nearest[mk] > LIM].sum() / tot)
        out['_all'] = dict(beyond=100 * P[nearest > LIM, 2].sum() / P[:, 2].sum(), res=float(P[nearest > LIM, 2].sum()))
        res[name] = out
    final = {}
    for k in res['now']:
        final[k] = dict(res['now'][k])
        if 'ref' in res: final[k].update({kk + '_ref': vv for kk, vv in res['ref'].get(k, {}).items()})
    final['_meta'] = dict(city=city, overture=RELEASE, worldpop='2020 constrained', limit_m=LIM, ref=a.ref,
                          seconds=round(time.time() - t0))
    out = a.out or os.path.join(CACHE, f'{city}_access.json')
    json.dump(final, open(out, 'w')); print('wrote', out, round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
