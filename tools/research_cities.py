#!/usr/bin/env python3
"""Write the "Every city" section of /research/ (the page the site header calls "Data").

    python3 tools/research_cities.py           # rewrite the section in research/index.html
    python3 tools/research_cities.py --check   # exit 1 if the section is missing or out of date

Why (24 Dec 2026, content review for church leaders and mission agencies): the header's "Data" link
led to a page that listed only London, Hong Kong, New York, Shenzhen and Tokyo, so a reader looking
for Lagos or Lima found nothing, although every city map publishes its files in <city>/data/.

The section lists every home-page city (tools/home_cities.json), in alphabetical order, with its
coverage grade, the files in <city>/data/ and links to its map, key facts and full list of
churches. It lists only files that are already published, so it adds nothing new to any
public-buildings-only map. The city name comes from the home-page card.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'research', 'index.html')
START, END = '<!-- cities:start -->', '<!-- cities:end -->'
NAV = '<a href="#every-city">Every city</a>'
COV = {'broad': 'Broad coverage', 'partial': 'Partial coverage', 'low': 'Low coverage',
       'public': 'Public buildings only'}
CSS = ('.every{width:100%;border-collapse:collapse;font-size:.95rem}'
       '.every th,.every td{text-align:left;vertical-align:top;padding:8px 6px;border-top:1px solid var(--line)}'
       '.every td a{display:inline-block;padding:4px 0;margin-right:10px}'
       '.every .cov{color:var(--muted)}'
       '.every a{overflow-wrap:anywhere}'
       '@media (max-width:640px){.every,.every tbody{display:block;width:100%}.every thead{display:none}.every tr{display:block;padding:8px 0;border-top:1px solid var(--line)}'
       '.every th,.every td{display:block;border:0;padding:2px 0}}')


def names():
    home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    return {m.group(1): html.unescape(m.group(2)) for m in
            re.finditer(r'<a class="card" href="/([a-z0-9-]+)/" id="c-[a-z0-9-]+" data-name="([^"]+)"', home)}


def kind(f):
    base, ext = os.path.splitext(f)
    what = 'churches' if 'church' in base else 'areas'
    return f"{f} ({'map data' if ext == '.geojson' else 'table'}, {what})"


def section():
    cities = json.load(open(os.path.join(ROOT, 'tools', 'home_cities.json'), encoding='utf-8'))
    nm = names()
    rows = []
    for slug in sorted((k for k in cities if not k.startswith('_')), key=lambda s: nm.get(s, s).lower()):
        meta = cities[slug]
        name = nm.get(slug, slug)
        links = [f'<a href="/{slug}/">Map</a>']
        if os.path.exists(os.path.join(ROOT, slug, 'facts', 'index.html')):
            links.append(f'<a href="/{slug}/facts/">Key facts</a>')
        if os.path.exists(os.path.join(ROOT, slug, 'churches', 'index.html')):
            links.append(f'<a href="/{slug}/churches/">All churches</a>')
        d = os.path.join(ROOT, slug, 'data')
        files = sorted(f for f in os.listdir(d) if f.endswith(('.csv', '.geojson'))) if os.path.isdir(d) else []
        dl = ' '.join(f'<a href="/{slug}/data/{f}" download>{html.escape(kind(f))}</a>' for f in files)
        rows.append(
            f'<tr id="data-{slug}"><th scope="row">{html.escape(name)}<br><span class="cov">{html.escape(meta["country"])} · {COV[meta["coverage"]]}</span></th>'
            f'<td>{" ".join(links)}</td><td>{dl or "<small>See the map and key facts</small>"}</td></tr>')
    return (f'{START}\n<section id="every-city" aria-labelledby="title-every-city">\n'
            '<h2 id="title-every-city">Every city: data files and key facts</h2>\n'
            '<p>Each map publishes its churches and area figures as CSV tables and GeoJSON map data under the '
            '<a href="https://opendatacommons.org/licenses/odbl/1-0/">Open Database License</a>; census and boundary '
            'figures keep the licence of their source, named on the map. Read the key facts page before you use a '
            'file: it says what was counted, what is missing and how to cite it. Figures from different cities are '
            'not directly comparable.</p>\n'
            f'<style>{CSS}</style>\n'
            '<table class="every"><thead><tr><th scope="col">City</th><th scope="col">Pages</th><th scope="col">Files</th></tr></thead><tbody>\n'
            + '\n'.join(rows) + f'\n</tbody></table>\n</section>\n{END}')


def build(s):
    new = section()
    if START in s:
        s = re.sub(re.escape(START) + r'[\s\S]*?' + re.escape(END), lambda m: new, s, count=1)
    else:
        i = s.index('<footer id="guide"')  # after the city sections, before "How to cite"
        s = s[:i] + new + '\n' + s[i:]
    if NAV not in s:
        s = s.replace('</nav>', NAV + '\n</nav>', 1)
    return s


def main():
    s = open(PAGE, encoding='utf-8').read()
    out = build(s)
    if '--check' in sys.argv:
        if out != s:
            sys.exit('research/index.html: the "Every city" section is out of date: run python3 tools/research_cities.py')
        print('research_cities: up to date')
        return
    open(PAGE, 'w', encoding='utf-8').write(out)
    print('research_cities: wrote', PAGE)


if __name__ == '__main__':
    main()
