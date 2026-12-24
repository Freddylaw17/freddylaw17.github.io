#!/usr/bin/env python3
"""One definition of a church on every map (tools/inclusion.json). Fails when:
  * the registry is malformed, or a pattern does not compile in Python or in JavaScript;
  * a template map page lacks the switch block, or its family codes or residents differ from
    what tools/inclusion_fix.py would write now (run it again after a rebuild);
  * an English key facts page lacks the "What counts as a church" section, or its counts and
    rates differ from the map data;
  * a map's rate with the separate groups differs from its home-page card;
  * the Methods page lacks the section or any group in the registry.
Names of excluded groups are kept off the maps by tests/denylist_check.js.
Usage: python3 tests/inclusion_check.py
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import inclusion as I  # noqa: E402
import inclusion_fix as F  # noqa: E402

errors = []
R = I.registry()
for key in ('updated', 'rule', 'separate_intro', 'separate', 'excluded_intro', 'excluded', 'rates', 'exceptions'):
    if key not in R or (key != 'separate' and not R[key]):
        errors.append(f'inclusion.json: "{key}" is missing or empty')
ids = [g.get('id') for g in R['separate']]
if len(set(ids)) != len(ids):
    errors.append('inclusion.json: duplicate group id')
pats = []
for g in R['separate']:
    for k in ('id', 'label', 'why', 'family_re', 'name_re'):
        if k not in g:
            errors.append(f'inclusion.json: group {g.get("id")} has no "{k}"')
    if not (g.get('family_re') or g.get('name_re')):
        errors.append(f'inclusion.json: group {g.get("id")} has no pattern')
    for k in ('family_re', 'name_re'):
        if g.get(k):
            try:
                re.compile(g[k], re.I)
            except re.error as e:
                errors.append(f'inclusion.json: {g["id"]}.{k} does not compile in Python: {e}')
            pats.append(g[k])
js = subprocess.run(['node', '-e', 'for(const p of JSON.parse(process.argv[1]))new RegExp(p,"i")', json.dumps(pats)],
                    capture_output=True, text=True)
if js.returncode:
    errors.append('inclusion.json: a pattern does not compile in JavaScript: ' + js.stderr.strip().splitlines()[-1])

home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
card_rate = {c: r.strip() for c, r in re.findall(r'<a class="card" href="/([a-z0-9-]+)/"[\s\S]*?<strong>([^<]+)</strong>', home)}

checked = pages = 0
for city in F.cities_all():
    D, fam, nre = F.plan(city, R)
    st = I.city_stats(city, R, D) if D else None
    if not st:
        continue
    checked += 1
    for p in F.template_pages(city):
        pages += 1
        s = open(p, encoding='utf-8').read()
        m = re.search(r'<script id="inclusionfix-js">.*?FAM=(\[[^\]]*\]),NRE=.*?,POP=(\d+),', s, re.S)
        rel = os.path.relpath(p, ROOT)
        if not m:
            errors.append(f'{rel}: no inclusion switch (python3 tools/inclusion_fix.py {city})'); continue
        if json.loads(m.group(1)) != fam or int(m.group(2)) != int(st['pop'] or 0):
            errors.append(f'{rel}: family codes or residents are out of date (python3 tools/inclusion_fix.py {city})')
        if s.count('id="inclusionfix-js"') != 1 or s.count('<style id="inclusionfix">') != 1:
            errors.append(f'{rel}: the inclusion block appears more than once')
    f = os.path.join(ROOT, city, 'facts', 'index.html')
    if os.path.exists(f):
        t = open(f, encoding='utf-8').read()
        b = re.search(r'<!-- inclusion:start -->(.*?)<!-- inclusion:end -->', t, re.S)
        if not b:
            errors.append(f'{city}/facts/: no "What counts as a church" section (python3 tools/inclusion_fix.py {city})')
        elif st['k']:
            want = [f'{st["k"]:,} of the {st["n"]:,} listings', f'<strong>{F.fmt_rate(st["rate"])}</strong> with these groups',
                    f'<strong>{F.fmt_rate(st["rate_without"])}</strong> without them']
            for w in want:
                if w not in b.group(1):
                    errors.append(f'{city}/facts/: section does not say "{w}" (python3 tools/inclusion_fix.py {city})')
        elif R['separate'] and 'No listing on this map belongs' not in b.group(1):
            errors.append(f'{city}/facts/: section out of date (python3 tools/inclusion_fix.py {city})')
    if st['k'] and city in card_rate and F.fmt_rate(st['rate']) != card_rate[city]:
        errors.append(f'{city}: rate with the separate groups {F.fmt_rate(st["rate"])} differs from the home card {card_rate[city]}')

meth = open(os.path.join(ROOT, 'methods', 'index.html'), encoding='utf-8').read()
if 'id="what-counts"' not in meth:
    errors.append('methods/: no "What counts as a church" section (python3 tools/home_build.py)')
import html as _h  # noqa: E402
for g in R['separate']:
    if _h.escape(g['label']) not in meth:
        errors.append(f'methods/: group "{g["label"]}" is missing (python3 tools/home_build.py)')

if checked < 60:
    errors.append(f'only {checked} maps read; the data format may have changed')
if errors:
    print('inclusion_check: FAIL')
    for e in errors:
        print('  ' + e)
    sys.exit(1)
print(f'inclusion_check: {checked} maps, {pages} map pages, key facts and Methods match tools/inclusion.json')
