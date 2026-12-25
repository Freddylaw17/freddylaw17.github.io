#!/usr/bin/env python3
"""One machine-readable source for every city's headline figures, and the pages built on it.

    python3 tools/data_catalog.py           # write everything below
    python3 tools/data_catalog.py --check   # exit 1 if any output is missing or out of date (CI)

Why (24 Dec 2026, search and AI citation work): each city's headline figures were written by
hand in several places (home card, key facts page, llms.txt, /methods/), and they had drifted:
19 llms.txt entries told readers to quote a different number from the one the same entry
opened with, and London's home card rate (3.79, on 3,335 confirmed worship locations) used a
different basis from its key facts page (5,090 listings). An AI assistant or a journalist that
reads two of those places can quote a wrong figure in good faith.

The home-page cards are the reference (tests/home_cards_check.js already enforces their
calculation), so this script reads them and writes:

  data/cities.json      every city: listings, residents and their source, the card rate and its
                        basis, a listings rate worked out the same way for every city, coverage,
                        the walking figure from the key facts page, dataset version, licence,
                        DOI where one exists, downloads and a ready-made citation
  data/cities.csv       the same, one row per city, for spreadsheets
  data/catalog.json     schema.org DataCatalog of every city Dataset (JSON-LD)
  compare/              "Compare cities": the figures side by side, by coverage grade;
                        public-buildings-only cities are listed but never ranked
  insights/             research articles built only from these figures (hub + articles)
  research/index.html   DataCatalog JSON-LD in <head> (between catalog:start/end markers)
  sitemap.xml, llms.txt generated blocks (data_catalog:start/end)

It never edits a map or its key facts page. Maps for London and Hong Kong live in their own
repositories, so their dataset details come from tools/external_datasets.json.
Run tools/brand_shell.py after this script (CI checks both).
"""
import csv
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://churchmaps.org'
PERSON_ID = SITE + '/about/#freddy-law'
PERSON = {'@type': 'Person', '@id': PERSON_ID, 'name': 'Freddy Law', 'url': 'https://linktr.ee/freddylaw'}
SITE_REF = {'@type': 'WebSite', 'name': 'ChurchMaps', 'url': SITE + '/'}
ODBL = 'https://opendatacommons.org/licenses/odbl/1-0/'
COV = {'broad': 'Broad coverage', 'partial': 'Partial coverage', 'low': 'Low coverage',
       'public': 'Public buildings only'}
START, END = '<!-- data_catalog:start -->', '<!-- data_catalog:end -->'
LD_START, LD_END = '<!-- catalog:start -->', '<!-- catalog:end -->'
CORR = 'https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform'
PUBLISHED = '2026-12-24'   # first publication of /compare/ and /insights/

# Insights articles published from a city's own repository (built there from that city's data and
# checked by that repository's CI). Listed on the hub, in sitemap.xml and in llms.txt from here.
EXTERNAL_ARTICLES = [
    ('/london/insights/boroughs/', 'Which London boroughs have the fewest churches per resident?',
     'All 33 boroughs on two bases, every listed church and confirmed worship locations only, with how far the two rankings agree.'),
    ('/london/insights/languages/', 'Which languages spoken in London have the fewest churches named for them?',
     'The 32 main languages other than English (Census 2021) beside the churches whose records name each one, with why a zero is a question, not a finding.'),
]

# London's own counts, from Freddylaw17/london data/churches.csv and data/wards.csv (10 Dec 2026
# data). They explain why the London card and the London key facts page use different numbers.
LONDON = {
    'listings': 5090,          # rows in data/churches.csv
    'in_wards': 5023,          # sum of wards.csv "ch" (listings placed in one of the 684 wards)
    'pinned': 3401,            # churches.csv pc == 1: position from a building, address or postcode
    'ward_centre': 1689,       # churches.csv location_precision == ward_centroid
    'venues': 3335,            # sum of wards.csv "chc": confirmed worship locations; several churches can share one
}

text = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
esc = html.escape
num = lambda s: int(s.replace(',', ''))


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def fail(msg):
    sys.exit('data_catalog: ' + msg)


# ---------------------------------------------------------------- collect

def cards():
    home = read('index.html')
    out = []
    for raw in re.findall(r'<a class="card"[\s\S]*?</a>', home):
        g = lambda pat: (re.search(pat, raw) or fail('card without ' + pat)).group(1)
        count = g(r'<span class="count">([^<]+)</span>')
        pop = g(r'<p class="pop">([^<]+)</p>')
        basis = text(g(r'<small[^>]*>([\s\S]*?)</small>'))
        m = re.match(r'([\d,]+)\s+(.+)$', count) or fail('count ' + count)
        p = re.match(r'([\d,]+) residents · (.+)$', html.unescape(pop)) or fail('pop ' + pop)
        bm = re.search(r'Based on (?:all )?([\d,]+)', basis) or fail('basis ' + basis)
        out.append({
            'slug': g(r'href="/([a-z0-9-]+)/"'),
            'name': html.unescape(g(r'data-name="([^"]+)"')),
            'country': html.unescape(g(r'data-country="([^"]+)"')),
            'coverage': g(r'data-coverage="([a-z]+)"'),
            'listings': num(m.group(1)),
            'unit': m.group(2),
            'residents': num(p.group(1)),
            'residents_source': p.group(2).strip(),
            'card_rate': float(g(r'<strong>([\d.]+)</strong>')),
            'card_basis_count': num(bm.group(1)),
            'card_basis': html.unescape(basis),
        })
    if not out:
        fail('no cards in index.html')
    return out


def dataset_of(slug, ext):
    if slug in ext:
        e = ext[slug]
        return {'name': e['name'], 'version': e['version'], 'dateModified': e['dateModified'],
                'license': ODBL, 'doi': e.get('doi'), 'spatial': e['spatial'], 'temporal': e.get('temporal'),
                'downloads': [{'name': n, 'format': f, 'url': u} for n, f, u in e['downloads']],
                'facts': e.get('facts'), 'source_code': e.get('source_code')}
    s = read(f'{slug}/index.html')
    ds = None
    for blob in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', s):
        try:
            d = json.loads(blob)
        except ValueError:
            continue
        for it in (d.get('@graph', [d]) if isinstance(d, dict) else d):
            if isinstance(it, dict) and it.get('@type') == 'Dataset':
                ds = it
    if not ds:
        fail(f'{slug}/index.html has no Dataset JSON-LD')
    dist = ds.get('distribution') or []
    dist = dist if isinstance(dist, list) else [dist]
    ident = ds.get('identifier') or ''
    doi = re.search(r'10\.\d{4,}/\S+', ident if isinstance(ident, str) else '')
    sp = ds.get('spatialCoverage') or {}
    return {'name': ds.get('name'), 'version': ds.get('version'), 'dateModified': ds.get('dateModified'),
            'license': ds.get('license') or ODBL, 'doi': doi.group(0) if doi else None,
            'spatial': sp.get('name') if isinstance(sp, dict) else sp, 'temporal': ds.get('temporalCoverage'),
            'downloads': [{'name': x.get('name') or x.get('contentUrl', '').rsplit('/', 1)[-1],
                           'format': x.get('encodingFormat'), 'url': x.get('contentUrl')} for x in dist if x.get('contentUrl')],
            'facts': SITE + f'/{slug}/facts/' if os.path.exists(os.path.join(ROOT, slug, 'facts', 'index.html')) else None,
            'source_code': None}


WALK = re.compile(r'([\d.]+)% of (?:all )?residents(?: \([^)]*\))? (?:have|live) no church (?:on this map|shown) within (?:about )?a 15-minute walk')


def walk_share(slug):
    p = os.path.join(ROOT, slug, 'facts', 'index.html')
    if not os.path.exists(p):
        return None
    t = text(re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', '', read(f'{slug}/facts/index.html')))
    m = WALK.search(t)
    return float(m.group(1)) if m else None


def collect():
    meta = {k: v for k, v in json.loads(read('tools/home_cities.json')).items() if not k.startswith('_')}
    ext = {k: v for k, v in json.loads(read('tools/external_datasets.json')).items() if not k.startswith('_')}
    rows = []
    for c in cards():
        s = c['slug']
        if s not in meta:
            fail(f'{s} missing from tools/home_cities.json')
        if meta[s]['coverage'] != c['coverage']:
            fail(f'{s}: card coverage {c["coverage"]} != home_cities.json {meta[s]["coverage"]}')
        ds = dataset_of(s, ext)
        r = dict(c)
        r['region'] = meta[s]['region']
        r['listings_per_10k'] = round(c['listings'] / c['residents'] * 10000, 2)
        r['same_basis'] = c['card_basis_count'] == c['listings']
        r['comparable'] = c['coverage'] != 'public'
        r['walk_no_church_pct'] = None if c['coverage'] == 'public' else walk_share(s)
        r['map_url'] = f'{SITE}/{s}/'
        r['facts_url'] = ds['facts']
        r['churches_url'] = f'{SITE}/{s}/churches/' if os.path.exists(os.path.join(ROOT, s, 'churches', 'index.html')) else None
        r['dataset'] = {k: ds[k] for k in ('name', 'version', 'dateModified', 'license', 'doi', 'spatial', 'temporal', 'downloads', 'source_code')}
        v = f', version {ds["version"]}' if ds.get('version') else ''
        link = f'https://doi.org/{ds["doi"]}' if ds.get('doi') else r['map_url']
        r['citation'] = f'Freddy Law, {ds["name"]}{v} ({(ds.get("dateModified") or PUBLISHED)[:4]}). ChurchMaps. {link}'
        rows.append(r)
    rows.sort(key=lambda r: r['slug'])
    return rows


# ---------------------------------------------------------------- data files

CSV_COLS = ['slug', 'name', 'country', 'region', 'coverage', 'listings', 'unit', 'residents', 'residents_source',
            'card_rate', 'card_basis_count', 'card_basis', 'listings_per_10k', 'same_basis', 'comparable',
            'walk_no_church_pct', 'map_url', 'facts_url', 'churches_url', 'dataset_version', 'dataset_modified',
            'doi', 'license', 'citation']


def as_of(rows):
    return max(r['dataset']['dateModified'] or '' for r in rows)


def cities_json(rows):
    return json.dumps({
        'about': ('Headline figures for every ChurchMaps city, read from the home-page cards. '
                  'listings = entries on the city list (church buildings on public-buildings-only maps). '
                  'card_rate = the rate on the home card, card_basis_count / residents x 10,000, and card_basis says what was counted. '
                  'listings_per_10k = listings / residents x 10,000, the same sum for every city. '
                  'comparable = false for maps that show only public, recognised church buildings: do not rank them with the others. '
                  'walk_no_church_pct = share of residents with no listed church within a 15-minute walk, from the key facts page; '
                  'the walking method differs between cities (see each key facts page). '
                  'A listing is a sourced entry, not a census count: few listings means "not collected", never "no church".'),
        'as_of': as_of(rows),
        'licence': ODBL,
        'creator': 'Freddy Law',
        'how_to_cite': 'Freddy Law, ChurchMaps city figures (' + as_of(rows)[:4] + '). https://churchmaps.org/data/cities.json',
        'cities': rows,
    }, ensure_ascii=False, indent=1) + '\n'


def cities_csv(rows):
    b = io.StringIO()
    w = csv.writer(b, lineterminator='\n')
    w.writerow(CSV_COLS)
    for r in rows:
        d = dict(r, dataset_version=r['dataset']['version'], dataset_modified=r['dataset']['dateModified'],
                 doi=r['dataset']['doi'] or '', license=r['dataset']['license'])
        w.writerow(['' if d.get(k) is None else d.get(k) for k in CSV_COLS])
    return b.getvalue()


def dataset_ld(r):
    ds = r['dataset']
    d = {'@type': 'Dataset', '@id': r['map_url'] + '#dataset', 'name': ds['name'], 'url': r['map_url'],
         'description': (f'{r["listings"]:,} {r["unit"]} with a public source for {r["name"]}, {r["country"]} '
                         f'({COV[r["coverage"]].lower()}), with area data. A sourced directory with stated gaps, not a census.'),
         'creator': {'@id': PERSON_ID}, 'license': ds['license'], 'isAccessibleForFree': True,
         'spatialCoverage': {'@type': 'Place', 'name': ds['spatial'] or f'{r["name"]}, {r["country"]}'}}
    for k_in, k_out in (('version', 'version'), ('dateModified', 'dateModified'), ('temporal', 'temporalCoverage')):
        if ds.get(k_in):
            d[k_out] = ds[k_in]
    if ds.get('doi'):
        d['identifier'] = 'https://doi.org/' + ds['doi']
    if ds['downloads']:
        d['distribution'] = [{'@type': 'DataDownload', 'name': x['name'], 'encodingFormat': x['format'], 'contentUrl': x['url']}
                             for x in ds['downloads']]
    if r['facts_url']:
        d['subjectOf'] = {'@type': 'WebPage', 'url': r['facts_url']}
    return d


def catalog_ld(rows):
    return {'@context': 'https://schema.org', '@type': 'DataCatalog', '@id': SITE + '/research/#catalog',
            'name': 'ChurchMaps data catalogue', 'url': SITE + '/research/',
            'description': ('Open data behind every ChurchMaps city map: church listings with their public source, '
                            'area figures and a summary file of headline figures for every city.'),
            'inLanguage': 'en', 'license': ODBL, 'creator': PERSON, 'publisher': SITE_REF, 'dateModified': as_of(rows),
            'dataset': [summary_dataset_ld(rows)] + [dataset_ld(r) for r in rows]}


def summary_dataset_ld(rows):
    return {'@type': 'Dataset', '@id': SITE + '/data/cities.json#dataset', 'name': 'ChurchMaps city figures',
            'description': ('One row per city: listings, residents and their source, churches per 10,000 residents on two stated '
                            'bases, coverage grade and the share of residents beyond a 15-minute walk of a listed church.'),
            'url': SITE + '/compare/', 'creator': {'@id': PERSON_ID}, 'license': ODBL, 'isAccessibleForFree': True,
            'dateModified': as_of(rows), 'spatialCoverage': {'@type': 'Place', 'name': 'World cities'},
            'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': SITE + '/data/cities.json'},
                             {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + '/data/cities.csv'}]}


# ---------------------------------------------------------------- pages

def head_template():
    s = read('use/index.html')
    i = s.index('</style>') + len('</style>')
    return s[:i]


def page(path, title, desc, ld, body, wide=False):
    h = head_template()
    url = SITE + path
    h = re.sub(r'<title>[\s\S]*?</title>', lambda m: f'<title>{esc(title)}</title>', h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{esc(desc)}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{url}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', lambda m: f'<meta property="og:title" content="{esc(title)}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', lambda m: f'<meta property="og:description" content="{esc(desc)}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', lambda m: f'<meta property="og:url" content="{url}">', h, count=1)
    ldj = json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False, separators=(',', ':'))
    h = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', lambda m: f'<script type="application/ld+json">{ldj}</script>', h, count=1)
    h = h.replace('</style>', EXTRA_CSS + '\n</style>', 1)
    foot = (f'<footer>Made by <a href="https://linktr.ee/freddylaw" rel="noopener">Freddy Law</a> · <a href="/about/">About</a> · '
            f'<a href="/use/">How to use</a> · <a href="/methods/">Methods and coverage</a> · <a href="/privacy/">Privacy</a> · '
            f'<a href="{CORR}" rel="noopener">Report a correction</a></footer>')
    return (h + '\n</head>\n<body>\n<main' + ('' if wide else ' class="narrow"') + ' id="main">\n' + body
            + '\n</main>\n' + foot + '\n</body>\n</html>\n')


EXTRA_CSS = ('blockquote.quote{margin:12px 0;padding:12px 16px;background:var(--panel);border-left:4px solid var(--accent);border-radius:0 8px 8px 0}'
             '.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}'
             '.kv div{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 12px}'
             '.kv strong{display:block;font-size:22px;font-variant-numeric:tabular-nums}.kv span{color:var(--muted);font-size:14px}'
             'td.n,th.n{text-align:right}caption{text-align:left;color:var(--muted);font-size:14px;padding:8px 12px}')


def crumbs(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate(items)]}


def crumb_html(*items):
    return '<p class="crumb">' + ' › '.join(f'<a href="{p}">{esc(n)}</a>' for n, p in items) + '</p>'


def fmt(x, d=2):
    return f'{x:,.{d}f}'


def article_ld(path, headline, desc, rows, about):
    return {'@type': 'Article', '@id': SITE + path + '#article', 'headline': headline, 'description': desc,
            'url': SITE + path, 'inLanguage': 'en', 'datePublished': PUBLISHED, 'dateModified': max(PUBLISHED, as_of(rows)),
            'author': PERSON, 'publisher': SITE_REF, 'isPartOf': {'@id': SITE + '/insights/#hub'},
            'isBasedOn': SITE + '/data/cities.json', 'about': about, 'license': ODBL}


def cite_block(title, path, rows):
    y = max(PUBLISHED, as_of(rows))[:4]
    return (f'<h2>How to cite</h2>\n<blockquote class="quote">Freddy Law, “{esc(title)}”, ChurchMaps ({y}). {SITE}{path}</blockquote>\n'
            '<p>The figures are open data under the <a href="https://opendatacommons.org/licenses/odbl/1-0/" rel="noopener">ODbL</a>. '
            'Download them as <a href="/data/cities.csv">CSV</a> or <a href="/data/cities.json">JSON</a>; '
            'each city’s own data and citation are on its key facts page and on <a href="/research/">Data</a>.</p>')


def city_link(r):
    return f'<a href="/{r["slug"]}/">{esc(r["name"])}</a>'


def compare_page(rows):
    path = '/compare/'
    graded = {g: sorted([r for r in rows if r['coverage'] == g], key=lambda r: -r['listings_per_10k'])
              for g in ('broad', 'partial', 'low')}
    pub = sorted([r for r in rows if r['coverage'] == 'public'], key=lambda r: r['name'])
    top = graded['broad'][0]
    low = graded['broad'][-1]
    lon = next(r for r in rows if r['slug'] == 'london')
    title = 'Compare Cities: Churches per 10,000 Residents | ChurchMaps'
    desc = ('Church listings, residents and churches per 10,000 residents for every ChurchMaps city, on one stated basis, '
            'grouped by how complete each city list is.')
    quote = (f'Among the cities whose lists have broad coverage, {top["name"]} has the most church listings per resident '
             f'({fmt(top["listings_per_10k"])} per 10,000 residents) and {low["name"]} the fewest ({fmt(low["listings_per_10k"])}). '
             f'Each rate is listings ÷ residents × 10,000, so it measures how many churches public sources list, not how many exist '
             f'(ChurchMaps city figures, {as_of(rows)}).')

    def table(rs, cap):
        trs = []
        for r in rs:
            note = '' if r['same_basis'] else f'<span>Home card: {fmt(r["card_rate"])}, {esc(r["card_basis"][0].lower() + r["card_basis"][1:])}</span>'
            walk = '–' if r['walk_no_church_pct'] is None else f'{r["walk_no_church_pct"]:g}%'
            links = ' · '.join(x for x in [city_link(r).replace(esc(r['name']), 'Map'),
                                          f'<a href="{r["facts_url"].replace(SITE, "")}">Key facts</a>' if r['facts_url'] else ''] if x)
            trs.append(f'<tr><th scope="row">{esc(r["name"])}<span>{esc(r["country"])}</span></th>'
                       f'<td class="n">{r["listings"]:,}</td><td class="n">{r["residents"]:,}<span>{esc(r["residents_source"])}</span></td>'
                       f'<td class="n"><strong>{fmt(r["listings_per_10k"])}</strong>{note}</td><td class="n">{walk}</td><td class="links">{links}</td></tr>')
        return ('<div class="tablewrap"><table><caption>' + esc(cap) + '</caption><thead><tr><th scope="col">City</th>'
                '<th scope="col" class="n">Listings</th><th scope="col" class="n">Residents</th>'
                '<th scope="col" class="n">Listings per 10,000 residents</th><th scope="col" class="n">No listed church within a 15-minute walk</th>'
                '<th scope="col">Open</th></tr></thead><tbody>' + ''.join(trs) + '</tbody></table></div>')

    pub_items = ''.join(f'<li>{city_link(r)}: {r["listings"]:,} {esc(r["unit"])} for {r["residents"]:,} residents '
                        f'({esc(r["residents_source"])}). {esc(r["card_basis"])}.</li>' for r in pub)
    body = f'''{crumb_html(('ChurchMaps', '/'), ('Compare cities', '/compare/'))}
<h1>Compare cities: churches per 10,000 residents</h1>
<p class="lead">Every ChurchMaps city on one basis: the number of church listings with a public source, divided by the number of residents. Cities are grouped by how complete their list is, because a rate is only as good as the list behind it.</p>
<h2>How to quote this page</h2>
<blockquote class="quote">{esc(quote)}</blockquote>
<h2>Read this first</h2>
<ul>
<li><strong>A listing is a sourced entry, not a census count.</strong> Few listings in a city or area usually means “not collected”, never “no church”.</li>
<li><strong>Compare within a coverage grade.</strong> A city with partial or low coverage will have a low rate partly because its list is incomplete. The grade comes from each city’s <a href="/methods/">methods and coverage</a> entry.</li>
<li><strong>One sum for every city.</strong> Listings ÷ residents × 10,000. Where a home card uses a different count (London counts only confirmed worship locations), its own figure is shown under the rate. <a href="/insights/counting-churches/">Why the counts differ</a>.</li>
<li><strong>Residents come from different years and sources</strong>, shown under each figure. The walking column uses each map’s own walking method, so read it with that city’s key facts page.</li>
<li><strong>Cities whose maps show only public, recognised church buildings are not ranked.</strong> Their maps leave out private gatherings on purpose, for safety, so a rate would mislead.</li>
</ul>
<h2 id="broad">Broad coverage</h2>
{table(graded['broad'], 'Cities with broad coverage, most listings per 10,000 residents first')}
<h2 id="partial">Partial coverage</h2>
{table(graded['partial'], 'Cities with partial coverage, most listings per 10,000 residents first')}
<h2 id="low">Low coverage</h2>
{table(graded['low'], 'Cities with low coverage, most listings per 10,000 residents first')}
<h2 id="public">Public buildings only (not ranked)</h2>
<p>These maps show only public, recognised church buildings, because of law or safety. They never show private gatherings, and the numbers here are not a measure of the church in these cities.</p>
<ul>{pub_items}</ul>
<h2>Example: London</h2>
<p>London’s list has {lon["listings"]:,} listings for {lon["residents"]:,} residents ({esc(lon["residents_source"])}): {fmt(lon["listings_per_10k"])} per 10,000. Its home card shows {fmt(lon["card_rate"])}, because it counts only the {lon["card_basis_count"]:,} confirmed worship locations. Both are correct; quote the one whose basis you name.</p>
{cite_block('Compare cities: churches per 10,000 residents', path, rows)}'''
    ld = [{'@type': 'WebPage', '@id': SITE + path, 'name': title, 'description': desc, 'url': SITE + path, 'inLanguage': 'en',
           'dateModified': as_of(rows), 'isPartOf': SITE_REF, 'author': PERSON, 'mainEntity': {'@id': SITE + '/data/cities.json#dataset'}},
          summary_dataset_ld(rows), crumbs(('ChurchMaps', '/'), ('Compare cities', '/compare/'))]
    return path, page(path, title, desc, ld, body, wide=True)


def counting_page(rows):
    path = '/insights/counting-churches/'
    lon = next(r for r in rows if r['slug'] == 'london')
    L = LONDON
    if L['listings'] != lon['listings'] or L['venues'] != lon['card_basis_count']:
        fail('LONDON counts in data_catalog.py no longer match the London home card: check Freddylaw17/london data and update LONDON')
    same = [r for r in rows if r['same_basis']]
    other = [r for r in rows if not r['same_basis']]
    headline = 'How many churches are there in a city? Why the answer depends on what you count'
    title = headline + ' | ChurchMaps'
    desc = ('London has 5,090 church listings but 3,335 confirmed worship locations. What each count means, which one '
            'ChurchMaps uses where, and how to quote church numbers without mixing them up.')
    quote = (f'ChurchMaps’ London map lists {L["listings"]:,} churches with a public source (December 2026). Its {L["venues"]:,} confirmed worship locations '
             f'give {fmt(lon["card_rate"])} churches per 10,000 residents; all {L["listings"]:,} listings give {fmt(lon["listings_per_10k"])}, '
             f'using the 2021 Census population of {lon["residents"]:,}.')
    body = f'''{crumb_html(('ChurchMaps', '/'), ('Insights', '/insights/'), ('Counting churches', path))}
<h1>How many churches are there in a city? Why the answer depends on what you count</h1>
<p class="lead">A “number of churches” can mean registered charities, congregations, buildings or places where worship happens. Each is a fair answer to a different question. This page sets out the counts ChurchMaps publishes, so that a reader, a journalist or an AI assistant can quote the right one.</p>
<h2>The short answer</h2>
<blockquote class="quote">{esc(quote)}</blockquote>
<h2>Four counts for London, all from the same list</h2>
<div class="kv">
<div><strong>{L["listings"]:,}</strong><span>listings: every church on the London list</span></div>
<div><strong>{L["in_wards"]:,}</strong><span>listings placed in one of the 684 wards</span></div>
<div><strong>{L["pinned"]:,}</strong><span>with a position from a building, address or postcode ({L["ward_centre"]:,} more sit at their ward’s centre)</span></div>
<div><strong>{L["venues"]:,}</strong><span>confirmed worship locations; several churches can share one</span></div>
</div>
<p>The gap between the first and last numbers is mostly churches without a building of their own: congregations that hire a school hall, share another church’s building or meet in a home, and registered charities whose meeting place could not be confirmed. They are real churches, so the London key facts page and the borough tables count all {L["listings"]:,}. The London home card counts worship locations, because its rate is about where people can go.</p>
<h2>Which count each page uses</h2>
<ul>
<li><strong>Home-page cards:</strong> the count written under each rate (“Based on …”). For {len(same)} cities this is every listing; for {', '.join(r['name'] for r in other)} it is a narrower count.</li>
<li><strong><a href="/compare/">Compare cities</a> and <a href="/data/cities.csv">the city figures file</a>:</strong> every listing, for every city, so the same sum is used everywhere. The home-card figure is kept beside it.</li>
<li><strong>Key facts pages:</strong> the city’s own figures, with a “How to quote these figures” box.</li>
</ul>
<h2>How to quote a church number</h2>
<ol class="steps">
<li><strong>Say what was counted.</strong> “5,090 churches with a public source in ChurchMaps’ London map”, not “London has 5,090 churches”.</li>
<li><strong>Give the date and the area.</strong> Lists change; each key facts page and <a href="/data/cities.json">cities.json</a> carry the version and date.</li>
<li><strong>Give the population and its year</strong> when you quote a rate. Populations on ChurchMaps come from different censuses, registers and estimates.</li>
<li><strong>Keep the coverage grade.</strong> On partial and low maps the true number of churches is higher than the list.</li>
</ol>
<h2>Limits</h2>
<p>No public list in any city records every congregation. Churches in homes, hired halls and other languages are the most often missed. ChurchMaps never treats a missing listing as a missing church, and a correction with a public source can be sent from any map.</p>
{cite_block(headline, path, rows)}'''
    ld = [article_ld(path, headline, desc, rows, [{'@type': 'Thing', 'name': 'Church statistics'}, {'@type': 'Place', 'name': 'London'}]),
          crumbs(('ChurchMaps', '/'), ('Insights', '/insights/'), ('Counting churches', path))]
    return path, page(path, title, desc, ld, body), headline, desc


def walking_page(rows):
    path = '/insights/walking-distance/'
    rs = [r for r in rows if r['comparable'] and r['walk_no_church_pct'] is not None]
    rs.sort(key=lambda r: (['broad', 'partial', 'low'].index(r['coverage']), r['walk_no_church_pct']))
    broad = [r for r in rs if r['coverage'] == 'broad']
    headline = 'How many people live more than a 15-minute walk from a listed church?'
    title = headline + ' | ChurchMaps'
    desc = ('The share of residents with no listed church within a 15-minute walk, city by city, grouped by how complete each '
            'list is, with what the figure can and cannot show.')
    lo, hi = broad[0], broad[-1]
    quote = (f'Among ChurchMaps cities with broad coverage, the share of residents with no listed church within a 15-minute walk '
             f'ranges from {lo["walk_no_church_pct"]:g}% in {lo["name"]} to {hi["walk_no_church_pct"]:g}% in {hi["name"]} '
             f'(ChurchMaps city figures, {as_of(rows)}). It measures distance to churches on the list, not whether a church exists nearby.')
    trs = ''.join(f'<tr><th scope="row">{esc(r["name"])}<span>{esc(r["country"])}</span></th><td>{COV[r["coverage"]]}</td>'
                  f'<td class="n"><strong>{r["walk_no_church_pct"]:g}%</strong></td><td class="n">{r["listings"]:,}</td>'
                  f'<td class="links"><a href="{r["facts_url"].replace(SITE, "")}">Key facts</a> · <a href="/{r["slug"]}/">Map</a></td></tr>' for r in rs)
    body = f'''{crumb_html(('ChurchMaps', '/'), ('Insights', '/insights/'), ('Walking distance', path))}
<h1>How many people live more than a 15-minute walk from a listed church?</h1>
<p class="lead">Each ChurchMaps city map works out, for every small area, how many residents have no church on its list within a 15-minute walk. Set side by side, the figures show where distance matters, and where the list itself is the bigger gap.</p>
<h2>How to quote this page</h2>
<blockquote class="quote">{esc(quote)}</blockquote>
<h2>Read this first</h2>
<ul>
<li><strong>It is a distance to the list, not to the church.</strong> A church missing from the list makes the walk look longer than it is, so a high figure on a partial or low map mostly shows the gaps in the list.</li>
<li><strong>The walking method differs between cities.</strong> Most maps measure about 1,200 m on the street network; some use straight-line distance or population grids. Each key facts page says which.</li>
<li><strong>A short walk is not the same as a welcome.</strong> Language, tradition and capacity matter as much as distance.</li>
<li>Maps that show only public, recognised church buildings are left out of this table on purpose.</li>
</ul>
<h2>Every city with a walking figure</h2>
<div class="tablewrap"><table><caption>Grouped by coverage, lowest share first within each group</caption><thead><tr><th scope="col">City</th><th scope="col">Coverage</th>
<th scope="col" class="n">Residents with no listed church within a 15-minute walk</th><th scope="col" class="n">Listings</th><th scope="col">Open</th></tr></thead><tbody>{trs}</tbody></table></div>
<h2>What to do with this</h2>
<p>Use the figure to choose where to look, then open that city’s map. Each map shows which areas have the most residents beyond a 15-minute walk, and its prayer sheet prints them with their populations. Before planning anything new, ask the churches already nearby what the list cannot show.</p>
{cite_block(headline, path, rows)}'''
    ld = [article_ld(path, headline, desc, rows, [{'@type': 'Thing', 'name': 'Access to places of worship'}]),
          crumbs(('ChurchMaps', '/'), ('Insights', '/insights/'), ('Walking distance', path))]
    return path, page(path, title, desc, ld, body, wide=True), headline, desc


def insights_page(rows, arts):
    path = '/insights/'
    title = 'Insights: Research from Open Church Data | ChurchMaps'
    desc = ('Short research articles built from ChurchMaps open data: how to count churches, how cities compare and how '
            'far residents live from a listed church. Every figure is sourced and can be downloaded.')
    items = ''.join(f'<li><a href="{p}"><strong>{esc(h)}</strong></a><br><span class="lead">{esc(d)}</span></li>' for p, h, d in arts)
    facts = ' · '.join(f'<a href="{r["facts_url"].replace(SITE, "")}">{esc(r["name"])}</a>' for r in sorted(rows, key=lambda r: r['name']) if r['facts_url'])
    body = f'''{crumb_html(('ChurchMaps', '/'), ('Insights', '/insights/'))}
<h1>Insights</h1>
<p class="lead">Research built only from ChurchMaps’ open data. Every figure links to its source, states its date and basis, and can be downloaded and checked.</p>
<h2>Articles</h2>
<ul class="arts">{items}</ul>
<h2>Findings for each city</h2>
<p>Each city’s key facts page answers the common questions about that city, with a box saying how to quote it. London also has a longer briefing: <a href="/london/findings/">where London’s church is, and where it is not</a>.</p>
<p>{facts}</p>
<h2>Data</h2>
<p>All figures used here: <a href="/data/cities.csv">cities.csv</a> · <a href="/data/cities.json">cities.json</a> · <a href="/data/catalog.json">data catalogue (JSON-LD)</a> · every city’s files on <a href="/research/">Data</a>.</p>'''
    ld = [{'@type': 'CollectionPage', '@id': SITE + '/insights/#hub', 'name': title, 'description': desc, 'url': SITE + path,
           'inLanguage': 'en', 'isPartOf': SITE_REF, 'author': PERSON, 'dateModified': max(PUBLISHED, as_of(rows)),
           'hasPart': [{'@id': SITE + p + ('' if p == '/compare/' else '#article')} for p, _, _ in arts]},
          crumbs(('ChurchMaps', '/'), ('Insights', '/insights/'))]
    return path, page(path, title, desc, ld, body)


# ---------------------------------------------------------------- blocks in shared files

def block(s, start, end, new, anchor, before=True):
    new = f'{start}\n{new}\n{end}'
    if start in s:
        return re.sub(re.escape(start) + r'[\s\S]*?' + re.escape(end), lambda m: new, s, count=1)
    i = s.index(anchor)
    return s[:i] + new + '\n' + s[i:] if before else s[:i + len(anchor)] + '\n' + new + s[i + len(anchor):]


def research_html(s, rows):
    ld = json.dumps(catalog_ld(rows), ensure_ascii=False, separators=(',', ':'))
    s = block(s, LD_START, LD_END, f'<script type="application/ld+json">{ld}</script>', '</head>')
    note = ('<p class="machine" id="machine-readable">Machine-readable: every city’s headline figures as '
            '<a href="/data/cities.csv">cities.csv</a> and <a href="/data/cities.json">cities.json</a>, side by side on '
            '<a href="/compare/">Compare cities</a>, and the whole catalogue as <a href="/data/catalog.json">JSON-LD</a>.</p>')
    return block(s, START, END, note, '<!-- cities:start -->')


def sitemap_xml(s, paths, rows):
    lm = max(PUBLISHED, as_of(rows))
    urls = '\n'.join(f'  <url><loc>{SITE}{p}</loc><lastmod>{lm}</lastmod></url>' for p in paths)
    return block(s, '  ' + START, '  ' + END, urls, '  <!-- seo_pages:start -->')


def llms_txt(s, rows, arts):
    lon = next(r for r in rows if r['slug'] == 'london')
    lines = [
        '## Start here: quoting ChurchMaps figures',
        '',
        f'- Every city\'s headline figures in one file (as of {as_of(rows)}): https://churchmaps.org/data/cities.json and https://churchmaps.org/data/cities.csv . Fields: listings, residents and their source, card_rate with card_basis (what the home card counts), listings_per_10k (listings / residents x 10,000, the same sum for every city), coverage grade, walk_no_church_pct, dataset version, DOI where one exists, and a ready-made citation.',
        '- A listing is a sourced entry, not a census count. Quote "N churches with a public source in ChurchMaps\' <City> map", with its date, never "<City> has N churches". Few listings means "not collected", never "no church".',
        f'- London has two correct rates: {lon["card_rate"]} per 10,000 residents on {lon["card_basis_count"]:,} confirmed worship locations (home card), and {lon["listings_per_10k"]} on all {lon["listings"]:,} listings (key facts page, borough tables), both on {lon["residents"]:,} residents (2021 Census). Name the basis when you quote one. Explained: https://churchmaps.org/insights/counting-churches/',
        '- Maps with coverage "public" show only public, recognised church buildings (law or safety). Do not rank them with other cities.',
        '- Cities side by side by coverage grade: https://churchmaps.org/compare/ . Data catalogue (schema.org DataCatalog): https://churchmaps.org/data/catalog.json',
    ] + [f'- [{h}](https://churchmaps.org{p}): {d}' for p, h, d in arts]
    return block(s, START, END, '\n'.join(lines), 'Key facts (December 2026):')


# ---------------------------------------------------------------- main

def outputs():
    rows = collect()
    out = {}
    out['data/cities.json'] = cities_json(rows)
    out['data/cities.csv'] = cities_csv(rows)
    out['data/catalog.json'] = json.dumps(dict(catalog_ld(rows)), ensure_ascii=False, indent=1) + '\n'
    p, h = compare_page(rows)
    out['compare/index.html'] = h
    arts = []
    for fn in (counting_page, walking_page):
        p, h, head, d = fn(rows)
        out[p.strip('/') + '/index.html'] = h
        arts.append((p, head, d))
    arts.append(('/compare/', 'Compare cities: churches per 10,000 residents',
                 'Church listings per resident for every city, on one stated basis, grouped by coverage grade.'))
    arts += EXTERNAL_ARTICLES
    p, h = insights_page(rows, arts)
    out['insights/index.html'] = h
    out['research/index.html'] = research_html(read('research/index.html'), rows)
    out['sitemap.xml'] = sitemap_xml(read('sitemap.xml'), ['/compare/', '/insights/'] + [a[0] for a in arts if a[0] != '/compare/' and a not in EXTERNAL_ARTICLES] + [a[0] for a in EXTERNAL_ARTICLES], rows)
    out['llms.txt'] = llms_txt(read('llms.txt'), rows, arts)
    return out


def main():
    check = '--check' in sys.argv
    stale = []
    for p, s in outputs().items():
        f = os.path.join(ROOT, p)
        cur = open(f, encoding='utf-8').read() if os.path.exists(f) else None
        if p.endswith('.html') and cur is not None and '<!-- brand:header -->' in cur and '<!-- brand:header -->' not in s:
            # brand_shell.py adds the shared header and fonts after this script; compare without them.
            cur = strip_brand(cur)
        if cur != s:
            stale.append(p)
            if not check:
                os.makedirs(os.path.dirname(f), exist_ok=True)
                with open(f, 'w', encoding='utf-8') as fh:
                    fh.write(s)
    if check and stale:
        fail('out of date: ' + ', '.join(stale) + '\nRun: python3 tools/data_catalog.py && python3 tools/brand_shell.py')
    print(('checked ' if check else 'wrote ') + (', '.join(stale) if stale and not check else 'all outputs up to date'))


def strip_brand(s):
    s = re.sub(r'<!-- brand:fonts -->.*?<!-- /brand:fonts -->\n?', '', s, flags=re.S)
    s = re.sub(r'<!-- brand:header -->.*?<!-- /brand:header -->\n?', '', s, flags=re.S)
    s = s.replace('<body class="cm cm-light">', '<body>').replace('<body class="cm">', '<body>')
    return s


if __name__ == '__main__':
    main()
