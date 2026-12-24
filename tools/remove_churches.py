#!/usr/bin/env python3
"""Take listings that are not Christian congregations (or lie outside the map's
area) off a template city map, without a full rebuild.

    python3 tools/remove_churches.py <city> <id or exact name> [...]

What it changes, for each listing given:
  * the church list embedded in the map data (D.cong, or D.cc for São Paulo);
  * the "churches per 10,000 residents" figure (m.ch) of the area it sat in,
    recounted from the listings that remain;
  * D.meta counts where a map has them (São Paulo);
  * the CSV and GeoJSON downloads in <city>/data/;
  * the stated total in the map page and its language versions
    (title, meta and noscript text: "3,045" -> "3,044", "1.643" -> "1.642").

What it does not change: residents per church within walking distance, the
Gap Index score and its rank range. Those come from the walking-network build
that lives outside this repository; removing a handful of listings out of
thousands moves them very little, and the next full rebuild of the map
recomputes them. Say so in the changelog entry of the PR.

Afterwards run, for the city: node tools/seo_pages.js <city>,
node tools/area_pages.js <city>, then update the home-page card by hand
(count and, if it changes, the per-10,000 figure) and run
python3 tools/home_build.py. Redraw the home-page preview too, or its "N mapped"
figure stays old (found 24 Dec 2026: São Paulo preview said 21,351, card 21,344):
python3 -m http.server 8765 & node tools/make_home_previews.js <city>, then the
quantize line in that file's header and python3 tools/home_webp.py <city>.
tests/denylist_check.js keeps them off.
"""
import csv, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def data_file(city):
    d = os.path.join(ROOT, city, 'd.js')
    return d if os.path.exists(d) else os.path.join(ROOT, city, 'index.html')


def load_d(path):
    """Parse D with node (it may hold Infinity, so it is not strict JSON)."""
    js = r"""
const fs=require('fs'),vm=require('vm');const t=fs.readFileSync(process.argv[1],'utf8');
const i=t.search(/(?:const|let|var)\s+D\s*=\s*\{/);const j=t.indexOf('{',i);let d=0,k=j,s=null;
for(;k<t.length;k++){const c=t[k];if(s){if(c=='\\'){k++;continue}if(c==s)s=null;continue}
 if(c=='"'||c=="'"){s=c;continue}if(c=='{')d++;else if(c=='}'){d--;if(!d)break}}
const D=vm.runInNewContext('('+t.slice(j,k+1)+')');
const out={start:j,end:k+1,meta:D.meta||null,
 areas:D.nta.features.map(f=>({id:f.properties.id,n:f.properties.n,b:f.properties.b,pop:(f.properties.m.pop||[null])[0],ch:(f.properties.m.ch||[null])[0]})),
 cong:(D.cong||[]).map(c=>({id:c.id,n:c.n,nt:c.nt,ni:c.ni,b:c.b})),
 cc:(D.cc||[]).map(r=>({n:r[0],a:r[6],src:r[9],k:r[11]}))};
process.stdout.write(JSON.stringify(out));
"""
    return json.loads(subprocess.run(['node', '-e', js, path], capture_output=True, text=True, check=True).stdout)


def match_end(t, i):
    """Index just past the {...} or [...] that starts at t[i]."""
    op = t[i]; cl = '}' if op == '{' else ']'
    d = 0; s = None; k = i
    while k < len(t):
        c = t[k]
        if s:
            if c == '\\': k += 2; continue
            if c == s: s = None
        elif c == '"': s = c
        elif c == op: d += 1
        elif c == cl:
            d -= 1
            if not d: return k + 1
        k += 1
    raise ValueError('unbalanced')


def cut(t, a, b):
    """Remove t[a:b] and one neighbouring comma."""
    if t[b:b + 1] == ',': return t[:a] + t[b + 1:]
    if t[a - 1:a] == ',': return t[:a - 1] + t[b:]
    return t[:a] + t[b:]


def edit_data(city, path, keys):
    """Take the listings off the map data in one file and recount the area rates."""
    info = load_d(path)
    t = open(path, encoding='utf8').read()
    gone, touched = [], set()
    if info['cong']:
        for key in keys:
            hits = [c for c in info['cong'] if key in (c['id'], c['n'])]
            if not hits: sys.exit(f'{city}: no listing "{key}"')
            for c in hits:
                i = t.find('{"id":' + json.dumps(c['id'], ensure_ascii=False) + ',', info['start'])
                if i < 0: sys.exit(f'{city}: cannot find {c["id"]} in {path}')
                t = cut(t, i, match_end(t, i))
                gone.append(c); touched.add(c['nt'])
        remain = [c for c in info['cong'] if c not in gone]
        # Area names repeat in some cities (Manila barangays, Lima, Santiago):
        # match a listing to its area by area id where the data has it,
        # else by area name and district, else by name alone.
        dup = len({a['n'] for a in info['areas']}) < len(info['areas'])
        has_ni = any(c.get('ni') for c in info['cong'])
        if has_ni:
            akey = lambda a: a['id']; ckey = lambda c: c.get('ni')
        elif dup:
            akey = lambda a: (a['n'], a['b']); ckey = lambda c: (c['nt'], c['b'])
        else:
            akey = lambda a: a['n']; ckey = lambda c: c['nt']
        tk = {ckey(c) for c in gone}
        count = lambda a: sum(1 for c in remain if ckey(c) == akey(a))
        areas = {akey(a): a for a in info['areas'] if akey(a) in tk}
        for k in tk:
            m = [a for a in info['areas'] if akey(a) == k]
            if len(m) > 1: sys.exit(f'{city}: area {k} is not unique; cannot recount')
        # decimals the map uses for this figure (NYC 1, the template maps 2)
        DP = max([len(repr(float(x['ch'])).split('.')[1]) for x in info['areas'] if x['ch'] not in (None, 0) and float(x['ch']) != int(x['ch'])] or [2])
        # check: before removal, the stored figure matches the recount
        for a in areas.values():
            if a['ch'] is None or not a['pop']: continue
            before = sum(1 for c in info['cong'] if ckey(c) == akey(a))
            a['dp'] = DP
            # populations are stored rounded, so allow 0.2% for very small areas
            if abs(round(1e4 * before / a['pop'], a['dp']) - a['ch']) > max(1.1 * 10 ** -a['dp'], 0.002 * abs(a['ch'])):
                sys.exit(f'{city}: recount of {a["n"]} ({before}) does not match the stored {a["ch"]}; not changing it')
    else:  # São Paulo: compact rows in D.cc
        rows = list(info['cc'])
        for key in keys:
            hits = [r for r in rows if r['n'] == key]
            if not hits: sys.exit(f'{city}: no listing "{key}"')
            for r in hits:
                i = t.find('[' + json.dumps(key, ensure_ascii=False) + ',', info['start'])
                t = cut(t, i, match_end(t, i))
                rows.remove(r); gone.append(r); touched.add(r['a'])
        count = lambda a: sum(1 for r in rows if r['a'] == a['_i'])
        areas = {}
        for i2, a in enumerate(info['areas']):
            if i2 in touched: a['_i'] = i2; areas[i2] = a
        if info['meta']:
            m = dict(info['meta']); m['nC'] -= len(gone)
            for r in gone:
                # r[11] says which count a row belongs to: c census list, v online listing, o OpenStreetMap.
                key2 = {'c': 'nc', 'v': 'nv', 'o': 'no'}.get(r.get('k'))
                if key2 and key2 in m: m[key2] -= 1
            t = t.replace('"meta":' + json.dumps(info['meta'], separators=(',', ':')), '"meta":' + json.dumps(m, separators=(',', ':')))
    for a in areas.values():
        if a['ch'] is None or not a['pop']: continue
        new = 1e4 * count(a) / a['pop']
        fi = t.find('"id":' + json.dumps(a['id'], ensure_ascii=False) + ',', info['start'])
        fe = t.find('"ch":[', fi)
        num = re.match(r'"ch":\[(-?[0-9.]+(?:[eE][-+]?[0-9]+)?)', t[fe:])
        # The stored text can be "4.0" where the parsed value is 4, so match the whole number token.
        if fe < 0 or not num or float(num.group(1)) != a['ch']: sys.exit(f'{city}: ch of {a["n"]} not where expected')
        t = t[:fe] + '"ch":[' + json.dumps(round(new, a.get('dp', 2))) + t[fe + num.end():]
        print(f'  area {a["n"]}: churches per 10,000 {a["ch"]} -> {round(new, a.get("dp", 2))}')
    original = open(path, encoding='utf8').read()
    open(path, 'w', encoding='utf8').write(t)
    try:
        check = load_d(path)
    except subprocess.CalledProcessError:
        open(path, 'w', encoding='utf8').write(original)
        sys.exit(f'{city}: the edited map data no longer parses; {path} left unchanged')
    if len(check['cong']) + len(check['cc']) != len(info['cong']) + len(info['cc']) - len(gone):
        open(path, 'w', encoding='utf8').write(original)
        sys.exit(f'{city}: listing count after the edit is not what was expected; {path} left unchanged')

    return info, gone


def main():
    city, keys = sys.argv[1], sys.argv[2:]
    path = data_file(city)
    info, gone = edit_data(city, path, keys)
    # Language versions that carry their own copy of the data (Vienna /de/) get the same edit.
    for lp in sorted(glob.glob(os.path.join(ROOT, city, '*', 'index.html'))):
        if os.path.basename(os.path.dirname(lp)) in ('facts', 'churches', 'areas') or lp == path: continue
        if not re.search(r'(?:const|let|var)\s+D\s*=\s*\{', open(lp, encoding='utf8').read()): continue
        _, g2 = edit_data(city, lp, keys)
        if len(g2) != len(gone): sys.exit(f'{city}: {os.path.relpath(lp, ROOT)} lost {len(g2)} listings, the main map {len(gone)}')
        print(f'  {os.path.relpath(lp, ROOT)}: same {len(g2)} listings taken off its own copy of the data')

    # downloads
    names = {g['n'] for g in gone}; ids = {g.get('id') for g in gone if g.get('id')}
    for f in glob.glob(os.path.join(ROOT, city, 'data', '*churches.csv')):
        bom = open(f, 'rb').read(3) == b'\xef\xbb\xbf'
        with open(f, encoding='utf-8-sig', newline='') as h:
            rd = list(csv.reader(h))
        hd = rd[0]; ni = next(hd.index(k) for k in ('name', 'name_en', 'name_local', 'name_ko') if k in hd); ii = hd.index('id') if 'id' in hd else None
        keep = [hd] + [r for r in rd[1:] if not ((ii is not None and r[ii] in ids) or (ii is None and r[ni] in names))]
        raw = open(f, encoding='utf-8-sig', newline='').read()
        eol = '\r\n' if '\r\n' in raw[:5000] else '\n'
        with open(f, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='') as h:
            csv.writer(h, lineterminator=eol).writerows(keep)
        print(f'  {os.path.relpath(f, ROOT)}: {len(rd) - len(keep)} rows removed')
    for f in glob.glob(os.path.join(ROOT, city, 'data', '*churches.geojson')):
        g = json.load(open(f, encoding='utf8'))
        n0 = len(g['features'])
        g['features'] = [x for x in g['features'] if not (x['properties'].get('id') in ids if ids else x['properties'].get('name') in names)]
        raw = open(f, encoding='utf8').read()
        sep = (',', ':') if '":' in raw[:300] and '": ' not in raw[:300] else None
        json.dump(g, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=sep)
        print(f'  {os.path.relpath(f, ROOT)}: {n0 - len(g["features"])} features removed')

    # stated totals in the map page and its language versions
    total = len(info['cong']) or len(info['cc']); after = total - len(gone)
    pages = [p for p in [os.path.join(ROOT, city, 'index.html')] + glob.glob(os.path.join(ROOT, city, '*', 'index.html'))
             if os.path.basename(os.path.dirname(p)) not in ('facts', 'churches', 'areas')]
    for p in pages:
        h = open(p, encoding='utf8').read(); n = 0
        for sepc in [',', '.', '\u00a0', '\u202f', ' ']:
            a, b = f'{total:,}'.replace(',', sepc), f'{after:,}'.replace(',', sepc)
            rx = re.compile(r'(?<![\d.,\w])' + re.escape(a) + r'(?![\d\w])')
            # only in text and attributes outside the embedded data
            mo = re.search(r'(?:const|let|var)\s+D\s*=\s*\{', h)
            ds = mo.start() if mo else -1
            head, tail = (h[:ds], h[ds:]) if ds >= 0 else (h, '')
            head, k = rx.subn(b, head); n += k; h = head + tail
        open(p, 'w', encoding='utf8').write(h)
        print(f'  {os.path.relpath(p, ROOT)}: total {total} -> {after} in {n} places')
    print(f'{city}: removed {len(gone)}: ' + '; '.join(g['n'] for g in gone))
    print(f'  next: seo_pages.js, area_pages.js, home card, home_build.py, and redraw previews/{city}.png (make_home_previews.js + home_webp.py)')


if __name__ == '__main__':
    main()
