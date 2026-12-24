#!/usr/bin/env python3
"""Rebuild the generated parts of the churchmaps.org home page, /methods/ and /changelog/.

Run from the repository root after adding or changing any city card:
    python3 tools/home_build.py            # rewrite index.html, methods/index.html, changelog/index.html
    python3 tools/home_build.py --check    # exit 1 if index.html or methods/index.html is not up to date

What it does (rules in README "Home page cards"):
- cards stay ordered by churches per 10,000 residents, highest first (Freddy confirmed 23 Dec 2026);
- every card gets its coverage grade and country from tools/home_cities.json and an id for the
  world map; its <picture> markup is kept exactly as tools/home_webp.py wrote it;
- under the order line, one sentence on what churches per 10,000 does and does not measure, and a short
  box on three kinds of gap (data, access, gospel); the world map can colour its dots by list coverage
  (the default) or by churches per 10,000, with public-buildings-only cities kept grey in both because
  their figures count only public buildings (added 24 Dec 2026 for mission readers; card order unchanged);
- a search box and a coverage filter at the top, above the world map and the cards (shown only with JavaScript; moved up 24 Dec 2026 so it is on the first phone screen),
  and a Compact list button (the default on phones, choice kept in localStorage) that hides the pictures and descriptions;
- the world overview map is drawn from tools/world_land.json (Natural Earth, public domain) and the
  lat/lon in tools/home_cities.json;
- "Last updated" is the newest dateModified of the card maps that live in this repository;
- /methods/ lists every city with its grade, basis, residents, source and notes;
- /changelog/ is written from this repository's git history (skipped in --check mode or a shallow clone).
To add a city: insert its card (any place) inside <!-- cards:start --> … <!-- cards:end --> in the
London/NYC layout, add the city to tools/home_cities.json, run tools/home_webp.py <city>, then this script
(it puts the card in rank order), then python3 tools/analytics.py.
"""
import datetime, html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://churchmaps.org'
REGIONS = [('africa', 'Africa'), ('americas', 'Americas'), ('asia', 'Asia'), ('europe', 'Europe'),
           ('mena', 'Middle East and North Africa'), ('oceania', 'Oceania')]
COVERAGE = [
    ('broad', 'Broad coverage',
     'The list combines official, charity or denominational registers with open maps, is cross-checked, and the map reports no large known gap.'),
    ('partial', 'Partial coverage',
     'The list comes mainly from open maps and directories, and the map names groups of churches that are often missing, such as congregations in rented rooms.'),
    ('low', 'Low coverage',
     'The map says most churches in the city are not yet on any public list, so the figure is far below the real number.'),
    ('public', 'Public buildings only',
     'By law or for safety, only public, recognised church buildings are shown and counted; house churches and private gatherings never are. These maps load no analytics.'),
]
COV_LABEL = {k: v for k, v, _ in COVERAGE}
RATE_BINS = [(1, 'Under 1'), (2, '1 to 2'), (4, '2 to 4'), (None, '4 or more')]   # churches per 10,000


def rate_bin(v):
    for i, (hi, _) in enumerate(RATE_BINS):
        if hi is None or v < hi:
            return i


PER10K_NOTE = ('<p class="permean">Churches per 10,000 counts the churches on each city’s list, so it rises and falls with how '
               'complete that list is. It is not a measure of spiritual need.</p>')
GAPS = '''  <details class="gaps" id="gaps">
    <summary>Three kinds of gap these maps can and cannot show</summary>
    <ul>
      <li><strong>Data gap.</strong> Churches that exist but are not yet on any public list. The coverage grade on each card shows how large it may be, and every map has a form to add a missing church.</li>
      <li><strong>Access gap.</strong> Residents who live far from any listed church. Each city map shows this area by area, with the number of people and not only the share.</li>
      <li><strong>Gospel gap.</strong> People with little or no contact with Christians. These maps do not measure it, and on public-buildings-only maps nothing about Christians is ever estimated. For people groups, see <a href="https://joshuaproject.net/" rel="noopener">Joshua Project</a>.</li>
    </ul>
  </details>'''
ODBL = 'https://opendatacommons.org/licenses/odbl/1-0/'
CORRECTION = 'https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform'
FAVICON = ('<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48">'
           '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')

text = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def fail(msg):
    sys.exit('home_build: ' + msg)


def load_cities():
    d = json.loads((ROOT / 'tools/home_cities.json').read_text(encoding='utf8'))
    return {k: v for k, v in d.items() if not k.startswith('_')}


def parse_cards(block):
    cards = []
    for raw in re.findall(r'<a class="card"[\s\S]*?</a>', block):
        g = lambda pat: (re.search(pat, raw) or fail('card without ' + pat + ':\n' + raw[:300])).group(1)
        c = {
            'slug': g(r'href="/([a-z0-9-]+)/"'),
            'pic': g(r'(<picture>[\s\S]*?</picture>)'),
            'img': g(r'<img src="/?([^"?]+?\.png)'),
            'name': g(r'<h2>([^<]+)</h2>'),
            'count': g(r'<span class="count">([^<]+)</span>'),
            'pop': g(r'(<p class="pop">[^<]+</p>)'),
            'rate': g(r'(<div class="rate">[\s\S]*?</span></div>)'),
            'desc': g(r'(<p class="desc">[\s\S]*?</p>)'),
            'go': g(r'(<span class="go">[^<]+</span>)'),
        }
        c['value'] = float(re.search(r'<strong>([\d.]+)</strong>', c['rate']).group(1))
        cards.append(c)
    return cards


def card_html(c, meta):
    return f'''    <a class="card" href="/{c['slug']}/" id="c-{c['slug']}" data-name="{html.escape(html.unescape(c['name']))}" data-country="{html.escape(meta['country'])}" data-coverage="{meta['coverage']}">
      {c['pic']}
      <div class="copy">
        <div class="city"><h2>{c['name']}</h2><span class="count">{c['count']}</span></div>
        {c['pop']}
        <p class="cov cov-{meta['coverage']}">{COV_LABEL[meta['coverage']]} <span>· {html.escape(meta['country'])}</span></p>
        {c['rate']}
        {c['desc']}
        <div class="action">{c['go']}</div>
      </div>
    </a>'''


def world_map(cards, cities):
    land = json.loads((ROOT / 'tools/world_land.json').read_text(encoding='utf8'))
    W, H, LAT0 = land['W'], land['H'], land['LAT0']
    dots = []
    for c in sorted(cards, key=lambda c: -cities[c['slug']]['lat']):
        m = cities[c['slug']]
        x, y = (m['lon'] + 180) / 360 * W, (LAT0 - m['lat']) / 360 * W
        name = html.unescape(c['name'])
        place = name if m['country'] in name else f"{name}, {m['country']}"
        lab = html.escape(f"{place}: {COV_LABEL[m['coverage']].lower()}, {c['value']:g} churches per 10,000")
        b = 'p' if m['coverage'] == 'public' else rate_bin(c['value'])
        dots.append(f'<a href="#c-{c["slug"]}" aria-label="{lab}" data-city="{c["slug"]}"><circle class="d-{m["coverage"]} b-{b}" cx="{x:.1f}" cy="{y:.1f}" r="5"><title>{lab}</title></circle></a>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#8a86a3" fill-opacity=".28" d="{land["d"]}"/></svg>\n')
    lf = ROOT / 'previews/world-land.svg'
    if not lf.exists() or lf.read_text(encoding='utf8') != svg:
        lf.write_text(svg, encoding='utf8')
    legend = ''.join(f'<li><span class="k cov-{k}"></span>{l}</li>' for k, l, _ in COVERAGE)
    rlegend = (''.join(f'<li><span class="k kb-{i}"></span>{l}</li>' for i, (_, l) in enumerate(RATE_BINS)) +
               '<li><span class="k cov-public"></span>Public buildings only (not comparable)</li>')
    return (f'''  <figure class="world" id="world">
    <fieldset class="wmode" id="wmode" hidden><legend>Colour the dots by</legend>
      <label><input type="radio" name="wm" value="cov" checked> List coverage</label>
      <label><input type="radio" name="wm" value="rate"> Churches per 10,000</label>
    </fieldset>
    <svg viewBox="0 0 {W} {H}" role="group" aria-label="World map of the cities with a church map, coloured by how complete each list is or by churches per 10,000">
      <image href="/previews/world-land.svg" width="{W}" height="{H}"/>
      {''.join(dots)}
    </svg>
    <figcaption><ul class="legend lg-cov">{legend}</ul><ul class="legend lg-rate" hidden><li class="lt">Churches per 10,000:</li>{rlegend}</ul><span>Select a dot to jump to its card. Land outline: Natural Earth.</span></figcaption>
  </figure>''')


TOOLS = '''  <div class="tools" id="tools" hidden>
    <label class="find"><span>Find a city or country</span><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="e.g. Lagos, Brazil"></label>
    <label><span>Coverage</span><select id="cov"><option value="">All</option>''' + ''.join(
    f'<option value="{k}">{l}</option>' for k, l, _ in COVERAGE) + '''</select></label>
    <button type="button" class="viewtog" id="viewtog" aria-pressed="false">Compact list</button>
  </div>
  <p class="none" id="none" hidden>No city matches. Try another name or set Coverage to All.</p>'''

SCRIPT = r'''<script>
(function(){try{
const $=id=>document.getElementById(id),q=$('q'),cov=$('cov'),none=$('none');
const cards=[...document.querySelectorAll('.grid a.card')],rank={broad:0,partial:1,low:2,public:3};
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const send=(n,p)=>{try{if(typeof gtag==='function')gtag('event',n,p||{})}catch(e){}};
const grid=document.querySelector('.grid'),vt=$('viewtog');
function view(c){grid.classList.toggle('compact',c);vt.setAttribute('aria-pressed',c);vt.textContent=c?'Show pictures':'Compact list'}
let saved=null;try{saved=localStorage.getItem('cmView')}catch(e){}
view(saved?saved==='compact':matchMedia('(max-width:710px)').matches);
vt.addEventListener('click',()=>{const c=!grid.classList.contains('compact');view(c);try{localStorage.setItem('cmView',c?'compact':'cards')}catch(e){}send('home_view',{view:c?'compact':'cards'})});
const p=new URLSearchParams(location.search);
if(p.get('q'))q.value=p.get('q');if(rank[p.get('cov')]!==undefined)cov.value=p.get('cov');
function apply(push){
 const t=norm(q.value.trim()),c=cov.value;let shown=0;
 for(const el of cards){const ok=(!t||norm(el.dataset.name+' '+el.dataset.country).includes(t))&&(!c||el.dataset.coverage===c);el.hidden=!ok;if(ok)shown++}
 none.hidden=shown>0;
 if(push){const u=new URLSearchParams();if(q.value.trim())u.set('q',q.value.trim());if(c)u.set('cov',c);
  history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:'')+location.hash)}
}
let t=0;q.addEventListener('input',()=>{apply(1);clearTimeout(t);t=setTimeout(()=>{const v=q.value.trim().slice(0,60);if(v.length>1)send('search',{search_term:v,map:'home'})},1500)});
cov.addEventListener('change',()=>{apply(1);send('home_filter',{coverage:cov.value||'all'})});
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a');if(!a)return;
 if(a.classList.contains('card'))send('select_content',{content_type:'city_map',item_id:a.id.slice(2)});
 else if(a.closest('.world')){const el=$('c-'+a.dataset.city);send('world_map_click',{city:a.dataset.city});
  if(el&&el.hidden){q.value='';cov.value='';apply(1)}
  if(el){e.preventDefault();el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});el.focus({preventScroll:true});history.replaceState(null,'',location.pathname+location.search+'#'+el.id)}}});
const wf=$('world'),wm=$('wmode');
if(wf&&wm){const lc=wf.querySelector('.lg-cov'),lr=wf.querySelector('.lg-rate');
 const setm=m=>{wf.classList.toggle('byrate',m==='rate');lc.hidden=m==='rate';lr.hidden=m!=='rate'};
 wm.addEventListener('change',e=>{setm(e.target.value);send('home_worldmode',{mode:e.target.value})});wm.hidden=false}
$('tools').hidden=false;apply(0);
}catch(e){}})();
</script>'''

CSS = '''
/* home_build:css */
.world{margin:22px 0 8px;padding:14px 14px 10px;background:var(--panel);border:1px solid var(--line);border-radius:16px}
.world svg{display:block;width:100%;height:auto}
.world circle{stroke:var(--panel);stroke-width:1.5}
.world a:hover circle,.world a:focus-visible circle{r:8;stroke:var(--ink)}
.world a:focus-visible{outline:none}
.world figcaption{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 16px;font-size:13px;color:var(--muted);margin-top:8px}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;margin:0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:6px}
.k{display:inline-block;width:11px;height:11px;border-radius:50%}
.d-broad,.k.cov-broad,.cov-broad::before{fill:#1b7f4f;background:#1b7f4f}
.d-partial,.k.cov-partial,.cov-partial::before{fill:#c27c0e;background:#c27c0e}
.d-low,.k.cov-low,.cov-low::before{fill:#c0392b;background:#c0392b}
.d-public,.k.cov-public,.cov-public::before{fill:#6b6787;background:#6b6787}
.world.byrate .b-0,.kb-0{fill:#d8d2f2;background:#d8d2f2}
.world.byrate .b-1,.kb-1{fill:#a297db;background:#a297db}
.world.byrate .b-2,.kb-2{fill:#6a5bb8;background:#6a5bb8}
.world.byrate .b-3,.kb-3{fill:#33247f;background:#33247f}
.world.byrate .b-p{fill:#9a97ab}
.world.byrate circle{stroke:#33247f;stroke-width:1}
.kb-0,.kb-1,.kb-2,.kb-3{box-shadow:inset 0 0 0 1px #33247f}
.legend .lt{font-weight:600}
.legend[hidden],.wmode[hidden]{display:none}
.wmode{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;border:0;margin:0 0 6px;padding:0;font-size:14px}
.wmode legend{float:left;font-weight:600;color:var(--muted);margin-right:6px;padding:0}
.wmode label{display:flex;align-items:center;gap:6px;min-height:32px;cursor:pointer}
.wmode input{width:18px;height:18px;margin:0;accent-color:var(--accent)}
.permean{font-size:14px;color:var(--muted);margin:-4px 0 14px}
.gaps{margin:10px 0 18px;padding:10px 14px;background:var(--panel);border:1px solid var(--line);border-radius:12px;font-size:15px}
.gaps summary{font-weight:700;cursor:pointer;min-height:28px}
.gaps ul{margin:8px 0 2px;padding-left:20px}
.gaps li{margin:4px 0}
.tools{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:end;margin:14px 0 16px}
.tools[hidden],.none[hidden],.card[hidden]{display:none}
.tools label{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:600;color:var(--muted)}
.tools .find{flex:1 1 240px}
.viewtog{font:inherit;font-size:15px;font-weight:600;color:var(--accent);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:9px 14px;min-height:44px;cursor:pointer}
.viewtog:focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.grid.compact{grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.grid.compact .card picture,.grid.compact .card .desc,.grid.compact .card .action,.grid.compact .rate small{display:none}
.grid.compact .card .copy{padding:12px 14px}
.grid.compact .rate{margin:8px 0 0;padding:8px 0 0;border-bottom:0;gap:10px}
.grid.compact .rate strong{font-size:26px}
.grid.compact .unit{font-size:13px}
@media(max-width:900px){.grid.compact{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.grid.compact{grid-template-columns:1fr}}
.tools input,.tools select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:9px 11px;min-height:44px}
.tools input:focus-visible,.tools select:focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.none{font-size:14px;color:var(--muted);margin:8px 0}
.cov{display:flex;align-items:center;gap:7px;margin:8px 0 0!important;font-size:14px;font-weight:600;color:var(--ink)!important}
.cov::before{content:"";flex:none;width:11px;height:11px;border-radius:50%}
.cov span{font-weight:400;color:var(--muted)}
.card:target{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent)}
@media(max-width:710px){.world{padding:8px}.world circle{r:7}}
/* home_build:end */
'''


def details_block(old, notes_ul):
    cov = ''.join(f'<li><strong>{l}.</strong> {d}</li>' for _, l, d in COVERAGE)
    intro = re.search(r'<summary>[^<]*</summary>\s*<p>([\s\S]*?)</p>', old).group(1)
    return f'''<details id="counts">
    <summary>How to read the figures and coverage</summary>
    <p>{intro}</p>
    <p>Each card also says how complete its city’s list is:</p>
    <ul class="covdefs">{cov}</ul>
    <p>Notes on individual cities:</p>
{notes_ul}
    <p>All cities with their grade, basis and sources: <a href="/methods/">Methods and coverage</a>.</p>
  </details>'''


def last_updated(cards):
    best = ''
    for c in cards:
        f = ROOT / c['slug'] / 'index.html'
        if f.exists():
            for d in re.findall(r'"dateModified":\s*"(\d{4}-\d\d-\d\d)', f.read_text(encoding='utf8')):
                best = max(best, d)
    return best or datetime.date.today().isoformat()


def nice(d):
    y, m, dd = map(int, d.split('-'))
    return f'{dd} {datetime.date(y, m, dd):%B %Y}'


def page_title(slug):
    f = ROOT / slug / 'index.html'
    if f.exists():
        m = re.search(r'<title>([^<]+)</title>', f.read_text(encoding='utf8'))
        if m:
            t = html.unescape(m.group(1)).split(' | ')[0].strip()
            t = re.split(r'\s*[|·–—(]?\s*[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]', t)[0].strip(' -|·')
            return t or None
    return None


def build_home(h, cities):
    s0, s1 = '<!-- cards:start -->', '<!-- cards:end -->'
    if s0 not in h:
        g0 = h.index('<div class="summary">')
        h = h[:g0] + s0 + '\n  ' + h[g0:]
        g1 = h.index('<details id="counts">')
        h = h[:g1] + s1 + '\n  ' + h[g1:]
    a, b = h.index(s0), h.index(s1) + len(s1)
    cards = parse_cards(h[a:b])
    slugs = [c['slug'] for c in cards]
    missing = [s for s in slugs if s not in cities]
    if missing:
        fail('add these cities to tools/home_cities.json: ' + ', '.join(missing))
    if len(set(slugs)) != len(slugs):
        fail('a city has two cards')
    order = sorted(cards, key=lambda c: (-c['value'], html.unescape(c['name']).casefold()))
    summary = re.search(r'<div class="summary">[\s\S]*?</div>', h[a:b]).group(0)
    block = (s0 + '\n' + TOOLS + '\n' + world_map(cards, cities) + '\n' + GAPS + '\n  ' + summary + '\n  ' + PER10K_NOTE + '\n  <div class="grid">\n' +
             '\n'.join(card_html(c, cities[c['slug']]) for c in order) + '\n  </div>\n  ' + s1)
    h = h[:a] + block + h[b:]

    d0 = h.index('<details id="counts">')
    d1 = h.index('</details>', d0) + len('</details>')
    old = h[d0:d1]
    notes = re.search(r'\n(\s*<ul(?: class="notes")?>(?:(?!</ul>)[\s\S])*</ul>)\n(?![\s\S]*<ul(?: class="notes")?>)', old)
    notes = notes or re.search(r'\n(\s*<ul(?: class="notes")?>[\s\S]*?</ul>)', old[old.find('Notes on'):] if 'Notes on' in old else old)
    notes_ul = notes.group(1).replace('<ul>', '<ul class="notes">', 1)
    h = h[:d0] + details_block(old, notes_ul) + h[d1:]

    # images keep tools/home_webp.py's loading order (first eager, second at once, rest lazy)
    n = [0]
    def fix(m):
        n[0] += 1
        load = 'fetchpriority="high" ' if n[0] == 1 else ('' if n[0] == 2 else 'loading="lazy" ')
        return m.group(1) + load + 'decoding="async">'
    h = re.sub(r'(<img src="[^"]+" width="1200" height="630" alt="[^"]+" )(?:fetchpriority="high" |loading="lazy" )?decoding="async">', fix, h)

    upd = last_updated(cards)
    meta = (f'<p class="meta">Last updated <time datetime="{upd}">{nice(upd)}</time> · Open data under the '
            f'<a href="{ODBL}" rel="license">ODbL</a> · <a href="/about/">About</a> · <a href="/methods/">Methods and coverage</a> · '
            f'<a href="/changelog/">What changed</a> · <a href="/privacy/">Privacy</a></p>')
    h = re.sub(r'<p class="meta">.*?</p>', lambda m: meta, h, count=1)
    h = re.sub(r'<footer>[\s\S]*?</footer>',
               f'<footer>Made by <a href="https://linktr.ee/freddylaw" rel="noopener">Freddy Law</a> · <a href="/about/">About</a> · '
               f'<a href="/privacy/">Privacy</a> · <a href="{CORRECTION}" rel="noopener">Report a correction</a></footer>', h)
    h = re.sub(r'\n/\* home_build:css \*/[\s\S]*?/\* home_build:end \*/\n', '', h)
    h = h.replace('</style>', CSS + '</style>', 1)
    parts = [{'@type': 'WebPage', 'name': page_title(c['slug']) or f"{html.unescape(c['name'])} church map", 'url': f'{SITE}/{c["slug"]}/'} for c in order]
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h).group(1))
    ld.update({'hasPart': parts, 'dateModified': upd, 'license': ODBL, 'publisher': ld.get('author')})
    h = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')) + '</script>', h, count=1)
    h = re.sub(r'<script>\n\(function\(\)\{try\{\nconst \$=id=>[\s\S]*?</script>\n', '', h)
    h = h.replace('</body>', SCRIPT + '\n</body>', 1)
    return h, order, upd


def notes_by_city(h, order):
    d = h[h.index('<details id="counts">'):]
    lis = [text(x) for x in re.findall(r'<li>([\s\S]*?)</li>', d[d.find('class="notes"'):d.find('</ul>', d.find('class="notes"'))])]
    out = {}
    for c in order:
        nm = html.unescape(c['name'])
        keys = [nm, nm.split(' ')[0], {'nyc': 'New York', 'hk': 'Hong Kong', 'sanaa': 'Sana'}.get(c['slug'], nm)]
        out[c['slug']] = ' '.join(x for x in lis if any(x.startswith(k) or (' ' + k + ' ') in x[:60] for k in keys))
    return out


def build_methods(h, order, cities, upd):
    notes = notes_by_city(h, order)
    rows = []
    for c in sorted(order, key=lambda c: html.unescape(c['name']).casefold()):
        m, s = cities[c['slug']], c['slug']
        basis = text(re.search(r'<small[^>]*>([\s\S]*?)</small>', c['rate']).group(1))
        pop = text(c['pop'])
        links = [f'<a href="/{s}/">Map</a>']
        if (ROOT / s / 'facts/index.html').exists():
            links.append(f'<a href="/{s}/facts/">Key facts</a>')
        if (ROOT / s / 'churches/index.html').exists():
            links.append(f'<a href="/{s}/churches/">All churches</a>')
        rows.append(f'''      <tr id="{s}" data-coverage="{m['coverage']}">
        <th scope="row">{c['name']}<span>{html.escape(m['country'])}</span></th>
        <td>{dict(REGIONS)[m['region']]}</td>
        <td><span class="cov cov-{m['coverage']}">{COV_LABEL[m['coverage']]}</span></td>
        <td class="n">{text(re.search(r'<strong>([^<]+)</strong>', c['rate']).group(1))}</td>
        <td>{html.escape(basis)}.<span>{html.escape(pop)}</span>{('<span>' + html.escape(notes[s]) + '</span>') if notes[s] else ''}</td>
        <td class="links">{' · '.join(links)}</td>
      </tr>''')
    defs = ''.join(f'<dt><span class="cov cov-{k}">{l}</span></dt><dd>{d}</dd>' for k, l, d in COVERAGE)
    tpl = (ROOT / 'tools/methods_template.html').read_text(encoding='utf8')
    return (tpl.replace('{{UPDATED_ISO}}', upd).replace('{{UPDATED}}', nice(upd)).replace('{{DEFS}}', defs)
               .replace('{{ROWS}}', '\n'.join(rows)))


def build_changelog():
    try:
        if subprocess.run(['git', 'rev-parse', '--is-shallow-repository'], cwd=ROOT, capture_output=True, text=True).stdout.strip() == 'true':
            print('home_build: shallow clone, /changelog/ left as it is')
            return None
        log = subprocess.run(['git', 'log', '--first-parent', '--format=%cs|%s', 'HEAD'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except Exception as e:
        print('home_build: no git history, /changelog/ left as it is', e)
        return None
    days = {}
    for line in log.splitlines():
        d, s = line.split('|', 1)
        if re.match(r'Merge (remote-tracking )?branch', s):
            continue
        pr = re.match(r'Merge pull request #(\d+)(?: from \S+)?:?\s*(.*)', s)
        num = None
        if pr:
            num, s = pr.group(1), pr.group(2) or 'Update'
        else:
            sq = re.search(r'\s*\(#(\d+)\)$', s)
            if sq:
                num, s = sq.group(1), s[:sq.start()]
        if re.search(r'claude\.ai|Freddy to decide|internal', s, re.I):
            continue
        s = html.escape(s[0].upper() + s[1:] if s else s)
        link = f' <a href="https://github.com/Freddylaw17/freddylaw17.github.io/pull/{num}">#{num}</a>' if num else ''
        days.setdefault(d, []).append(f'<li>{s}{link}</li>')
    body = '\n'.join(f'    <h2 id="d{d}"><time datetime="{d}">{nice(d)}</time></h2>\n    <ul>\n      ' + '\n      '.join(v) + '\n    </ul>'
                     for d, v in sorted(days.items(), reverse=True))
    tpl = (ROOT / 'tools/changelog_template.html').read_text(encoding='utf8')
    newest = max(days) if days else datetime.date.today().isoformat()
    return tpl.replace('{{ENTRIES}}', body).replace('{{UPDATED_ISO}}', newest).replace('{{UPDATED}}', nice(newest))


def main():
    check = '--check' in sys.argv
    cities = load_cities()
    src = (ROOT / 'index.html').read_text(encoding='utf8')
    h, order, upd = build_home(src, cities)
    h2, _, _ = build_home(h, cities)
    if h2 != h:
        fail('internal error: the build is not stable')
    extra = set(cities) - {c['slug'] for c in order}
    if extra:
        print('home_build: in tools/home_cities.json but no card: ' + ', '.join(sorted(extra)))
    methods = build_methods(h, order, cities, upd)
    mp = ROOT / 'methods/index.html'
    if check:
        bad = []
        if h != src:
            bad.append('index.html')
        if not mp.exists() or mp.read_text(encoding='utf8') != methods:
            bad.append('methods/index.html')
        if bad:
            fail('not up to date: ' + ', '.join(bad) + '. Run: python3 tools/home_build.py')
        print('home_build: index.html and methods/index.html are up to date')
        return
    (ROOT / 'index.html').write_text(h, encoding='utf8')
    mp.parent.mkdir(exist_ok=True)
    mp.write_text(methods, encoding='utf8')
    cl = build_changelog()
    if cl:
        (ROOT / 'changelog').mkdir(exist_ok=True)
        (ROOT / 'changelog/index.html').write_text(cl, encoding='utf8')
    print(f'home_build: {len(order)} cards, last updated {upd}')


if __name__ == '__main__':
    main()
