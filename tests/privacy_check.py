#!/usr/bin/env python3
"""Privacy and analytics rule for every page of churchmaps.org (README "Privacy and analytics").
Fails if:
- a page still carries an old or hand-pasted Google tag or Cloudflare beacon (run python3 tools/analytics.py);
- a page of a "public buildings only" map (tools/home_cities.json) loads any analytics;
- a home-page card city is missing from tools/home_cities.json, so its analytics rule is unknown;
- /privacy/ does not name exactly the maps that load no analytics.
Run from the repository root: python3 tests/privacy_check.py
"""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import analytics  # noqa: E402

errors = []
cities = {k: v for k, v in json.loads((ROOT / 'tools/home_cities.json').read_text(encoding='utf8')).items() if not k.startswith('_')}
for k, v in cities.items():
    if v.get('coverage') not in ('broad', 'partial', 'low', 'public'):
        errors.append(f'tools/home_cities.json: {k} needs coverage broad, partial, low or public')
home = (ROOT / 'index.html').read_text(encoding='utf8')
names = {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'<a class="card"[^>]*href="/([a-z0-9-]+)/"[\s\S]*?<h[23]>([^<]+)</h[23]>', home)}
for slug in names:
    if slug not in cities:
        errors.append(f'{slug}: add it to tools/home_cities.json (country, region, lat, lon, coverage), then run python3 tools/analytics.py')

for f in analytics.main(check=True):
    errors.append(f'{f}: analytics tag is not the site rule; run python3 tools/analytics.py')

quiet = set(analytics.no_track_dirs())
for p, rel in analytics.pages():
    if rel.parts[0] in quiet:
        h = p.read_text(encoding='utf8')
        for bad in ('googletagmanager.com', 'cloudflareinsights.com', 'google-analytics.com'):
            if bad in h:
                errors.append(f'{rel}: loads {bad}, but {rel.parts[0]} is a public-buildings-only map with no analytics')

priv = (ROOT / 'privacy/index.html').read_text(encoding='utf8')
m = re.search(r'Today these are the maps of ([^<]+)\.</p>', priv)
want = sorted(names.get(s, s) for s in quiet if s in names)
if not m:
    errors.append('privacy/index.html: sentence "Today these are the maps of …." not found')
else:
    got = sorted(x.strip() for x in re.split(r',| and ', html.unescape(m.group(1))) if x.strip())
    if got != want:
        errors.append('privacy/index.html must list exactly the maps with no analytics: ' + ', '.join(want))

if errors:
    print('Privacy check failed:\n- ' + '\n- '.join(errors))
    sys.exit(1)
print(f'Privacy check OK: {len(list(analytics.pages()))} pages; no analytics on {len(quiet)} maps')
