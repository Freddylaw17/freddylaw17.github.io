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
- a search box and a coverage filter at the top, then straight away the cards (UI/UX review 24 Dec 2026: on a phone the
  first card must start within 900 px, tests/home_layout_check.js); the world map (closed by default on phones), the
  listing/population totals and the topic links come after the cards; while a search is active only the results show;
  a Compact list button (the default on phones, choice kept in localStorage) shows each city in about 90 px;
- the world map: a tap picks the nearest dot within 24 px, or lists the cities when several dots are that close;
- the look follows the ChurchMaps brand guide, Marine edition 1.2 (Freddy's Drive, 24 Dec 2026): Marine/Ink/Paper
  colours, Lora headings and DM Sans text, a header with the ChurchMaps lockup and site links, the question
  headline and one line above the search, a Find a city button, and the longer "how to read this" text as three
  points after the cards (FONTS, HEADER, HERO, TRUST and the brand part of CSS below);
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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import inclusion  # noqa: E402  (tools/inclusion.json: one definition of a church)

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
    <summary>Where are the gaps?</summary>
    <p>These maps can show some kinds of gap and not others. Most maps also have an <strong>Areas</strong> page listing the neighbourhoods with the largest gap, for example <a href="/lagos/areas/">Lagos</a>, <a href="/manila/areas/">Manila</a>, <a href="/nairobi/areas/">Nairobi</a> and <a href="/toronto/areas/">Toronto</a>.</p>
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

# ChurchMaps brand, Marine edition 1.2 (ChurchMaps-Marine-Guide.pdf and ChurchMaps-Marine-Kit.zip on Freddy's Drive).
FONTS_URL = 'https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700&family=Lora&display=swap'
FONTS = ('<!-- brand:fonts --><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         f'<link rel="preload" as="style" href="{FONTS_URL}" onload="this.onload=null;this.rel=\'stylesheet\'"><script>document.documentElement.classList.add(\'js\')</script><!-- /brand:fonts -->')
LOGO = '<svg class="lockup" role="img" aria-label="ChurchMaps" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 497.9 78" fill="currentColor"><path fill-rule="evenodd" d="M0 1L22 11L22 78L0 68ZM25 11L50 0L75 11L75 78L50 68L25 78ZM78 11L100 1L100 68L78 78ZM45 13L55 13L55 27L70 27L70 37L55 37L55 64L45 64L45 37L30 37L30 27L45 27Z"/><path transform="translate(122 58) scale(0.06 -0.06)" d="M383 -12Q278 -12 202.5 33.5Q127 79 86.5 160.5Q46 242 46 349Q46 456 86.5 538.0Q127 620 202.5 666.0Q278 712 383 712Q510 712 591.0 649.0Q672 586 692 471H545Q532 527 490.5 558.5Q449 590 382 590Q320 590 275.5 560.5Q231 531 207.0 477.5Q183 424 183 349Q183 275 207.0 221.0Q231 167 275.5 138.0Q320 109 382 109Q449 109 490.0 138.5Q531 168 544 221H692Q672 112 591.0 50.0Q510 -12 383 -12Z"/><path transform="translate(166.28 58) scale(0.06 -0.06)" d="M66 0V720H201V429Q226 469 267.5 492.5Q309 516 364 516Q427 516 470.0 489.5Q513 463 535.0 413.0Q557 363 557 289V0H423V277Q423 337 398.0 369.5Q373 402 319 402Q286 402 259.0 386.0Q232 370 216.5 339.5Q201 309 201 267V0Z"/><path transform="translate(203.36 58) scale(0.06 -0.06)" d="M254 -12Q193 -12 149.5 13.5Q106 39 83.0 88.5Q60 138 60 211V504H195V225Q195 164 220.5 133.0Q246 102 299 102Q333 102 359.0 117.5Q385 133 400.5 162.5Q416 192 416 235V504H550V0H432L421 82Q399 39 356.0 13.5Q313 -12 254 -12Z"/><path transform="translate(240.32000000000002 58) scale(0.06 -0.06)" d="M66 0V504H186L199 411Q217 444 244.5 467.0Q272 490 307.5 503.0Q343 516 386 516V373H340Q310 373 284.5 366.0Q259 359 240.0 343.5Q221 328 211.0 301.0Q201 274 201 233V0Z"/><path transform="translate(264.86 58) scale(0.06 -0.06)" d="M310 -12Q234 -12 175.0 22.0Q116 56 83.0 115.0Q50 174 50 250Q50 328 83.0 387.5Q116 447 175.0 481.5Q234 516 310 516Q407 516 473.0 465.0Q539 414 557 325H414Q405 360 376.5 380.0Q348 400 309 400Q274 400 246.5 382.5Q219 365 203.5 331.5Q188 298 188 252Q188 217 197.0 189.5Q206 162 222.0 142.5Q238 123 260.5 113.0Q283 103 309 103Q335 103 356.5 112.0Q378 121 393.0 137.5Q408 154 414 178H557Q539 91 472.5 39.5Q406 -12 310 -12Z"/><path transform="translate(301.28000000000003 58) scale(0.06 -0.06)" d="M66 0V720H201V429Q226 469 267.5 492.5Q309 516 364 516Q427 516 470.0 489.5Q513 463 535.0 413.0Q557 363 557 289V0H423V277Q423 337 398.0 369.5Q373 402 319 402Q286 402 259.0 386.0Q232 370 216.5 339.5Q201 309 201 267V0Z"/><path transform="translate(338.36 58) scale(0.06 -0.06)" d="M69 0V700H230L444 263L656 700H817V0H682V470L497 98H390L204 470V0Z"/><path transform="translate(391.52 58) scale(0.06 -0.06)" d="M236 -12Q173 -12 132.0 8.5Q91 29 71.5 63.5Q52 98 52 140Q52 186 75.5 221.0Q99 256 146.5 276.0Q194 296 266 296H391Q391 333 381.0 357.5Q371 382 350.0 394.0Q329 406 294 406Q256 406 229.5 389.5Q203 373 197 339H66Q71 393 101.5 432.5Q132 472 182.5 494.0Q233 516 295 516Q366 516 418.0 492.0Q470 468 498.0 423.0Q526 378 526 312V0H412L397 77Q386 57 371.0 41.0Q356 25 336.0 13.0Q316 1 291.0 -5.5Q266 -12 236 -12ZM268 92Q294 92 314.5 101.5Q335 111 350.0 127.5Q365 144 373.5 165.5Q382 187 385 212V213H282Q251 213 231.5 205.5Q212 198 203.0 184.0Q194 170 194 152Q194 132 203.0 119.0Q212 106 229.0 99.0Q246 92 268 92Z"/><path transform="translate(426.67999999999995 58) scale(0.06 -0.06)" d="M66 -220V504H186L201 434Q217 456 239.0 474.5Q261 493 291.5 504.5Q322 516 363 516Q434 516 488.0 481.0Q542 446 573.5 386.5Q605 327 605 251Q605 175 573.0 115.5Q541 56 487.0 22.0Q433 -12 364 -12Q308 -12 267.5 8.5Q227 29 201 65V-220ZM332 106Q372 106 402.5 124.0Q433 142 450.0 175.0Q467 208 467 251Q467 294 450.0 327.5Q433 361 402.5 379.5Q372 398 332 398Q293 398 262.5 379.5Q232 361 214.5 328.0Q197 295 197 252Q197 209 214.5 175.5Q232 142 262.5 124.0Q293 106 332 106Z"/><path transform="translate(465.97999999999996 58) scale(0.06 -0.06)" d="M272 -12Q203 -12 152.0 10.0Q101 32 72.0 71.0Q43 110 39 159H173Q178 140 190.0 124.5Q202 109 222.0 100.0Q242 91 270 91Q297 91 314.0 98.5Q331 106 339.5 119.0Q348 132 348 146Q348 167 336.0 178.5Q324 190 301.0 197.0Q278 204 245 211Q209 218 174.5 228.5Q140 239 113.0 255.0Q86 271 70.0 296.0Q54 321 54 358Q54 403 78.0 438.5Q102 474 148.0 495.0Q194 516 259 516Q350 516 403.0 475.0Q456 434 466 362H339Q333 385 312.5 398.5Q292 412 258 412Q222 412 203.0 399.0Q184 386 184 365Q184 351 196.5 340.0Q209 329 232.0 321.5Q255 314 288 307Q346 295 390.0 279.5Q434 264 459.0 235.5Q484 207 484 153Q484 105 458.0 67.5Q432 30 384.5 9.0Q337 -12 272 -12Z"/></svg>'
NAV = ('<a href="#cities">Cities</a><a href="#insights">Insights</a><a href="/research/">Data</a>'
       '<a href="/methods/">Methods</a><a href="/about/">About</a>')
# Direction A "Atlas" (Freddy chose it on 25 Dec 2026): one Marine masthead holds the header, the headline, the
# place search (the first action, guide p.7) and, from 1024 px, the world map (the script moves #world into #heromap).
MAST = ('<!-- mast --><a class="skip" href="#cities">Skip to the cities</a>\n<div class="mast">\n'
        '<header class="site"><div class="in wrap"><a class="home" href="/">' + LOGO + '</a>'
        '<nav aria-label="Site">' + NAV + '</nav>'
        '<details class="menu"><summary>Menu</summary><div>' + NAV + '</div></details></div></header>\n'
        '<div class="wrap"><div class="hero"><div class="hero-copy">'
        '<h1>Explore churches by city</h1><p class="lead">See where churches meet, compare neighbourhoods using census data '
        'and explore how far people live from a church.</p>\n'
        '<div class="tools" id="tools" hidden>'
        '<label class="find"><span>Find a city or country</span><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="e.g. Lagos or Brazil"></label>'
        '<button type="button" class="findbtn" id="findbtn">Find a city</button></div>'
        '</div><div class="heromap" id="heromap"></div></div></div>\n</div><!-- /mast -->')


def overview(cards, cities):
    def number(label):
        return int(re.search(r'[0-9,]+', label)[0].replace(',', ''))
    total = sum(number(c['count']) for c in cards)
    pop = sum(number(c['pop']) for c in cards)
    # Freddy 24 Dec 2026: no featured cities ("no need to single out these four cities") and, as since 22 Dec,
    # no count of cities or maps on the home page; only the listing and population totals stay.
    return f"""  <div class="browse">
    <dl class="metrics">
      <div><dt>Public listings</dt><dd>{total:,}</dd></div>
      <div><dt>Population across maps</dt><dd>{pop / 1e6:.1f}m</dd></div>
    </dl>
    <p class="basis">Totals use the figures in the directory. Populations come from different years and may overlap. Listings include public buildings and do not count individual worshippers. <a href="/methods/">Check coverage</a></p>
  </div>"""


INSIGHTS = """  <section id="insights" aria-labelledby="insight-title">
    <h2 id="insight-title">What can a church map tell us?</h2>
    <div class="stories">
      <article><h3><a href="/london/facts/">Which London churches count towards the rate?</a></h3><p>London uses churches with confirmed venues. A directory entry alone does not establish where a congregation meets.</p></article>
      <article><h3><a href="/hk/district/">Why can a Hong Kong listing have no pin?</a></h3><p>Some records lack a precise location. Hong Kong includes them in its citywide rate. Compare the counting rules before comparing cities.</p></article>
      <article><h3><a href="/nyc/borough/">How do New York’s boroughs differ?</a></h3><p>Start with the number of listings, then compare the rate per 10,000 residents. A populous borough can have many listings and a low rate.</p></article>
    </div>
    <h2>Explore by topic</h2>
    <nav class="topics" aria-label="Research topics"><a href="/toronto/">Faith and population in Toronto</a><a href="/seoul/">Walking access in Seoul</a><a href="/johannesburg/">Home languages in Johannesburg</a><a href="/dublin/">Church traditions in Dublin</a><a href="/london/">Planning for new homes in London</a></nav>
    <p>Use the map to plan a visit, then ask local churches what the public records miss. <a href="/use/">How to use these maps</a> in a church, a church plant or a mission agency, <a href="/research/">download and cite the data</a> or <a href="/methods/">read the methods</a>.</p>
  </section>"""


TRUST = ('  <section class="trust" aria-labelledby="trust-h">\n'
         '    <h2 id="trust-h">How to read these maps</h2>\n'
         '    <ul>\n'
         '      <li><strong>Every listing has a public source.</strong> Charity registers, denominational directories and open maps. The maps are free and open, set against census and community data, for churches, mission agencies and researchers who want to pray, plan and plant with a clearer picture.</li>\n'
         '      <li><strong>Every card states its coverage.</strong> Broad, partial, low or public buildings only, so read every figure with that in mind. A sparse map is never a verdict on a community.</li>\n'
         '      <li><strong>Safety comes first.</strong> In countries where Christians face legal limits or danger, a map shows only public, recognised church buildings and never private gatherings.</li>\n'
         '    </ul>\n'
         '    <p>Data can be downloaded and cited by version, and automated checks run on every change to the site. Know of a change? <a href="{corr}" rel="noopener">Send us a public source we can check</a>.</p>\n'
         '    {meta}\n'
         '  </section>')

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


def card_count(count):
    # One word for every card (brand voice, 24 Dec 2026 content review): a list entry is a
    # "listing", not a counted church. Public-buildings-only maps keep "church buildings",
    # which says exactly what they count.
    return re.sub(r'^([\d,]+) churches$', r'\1 listings', count.strip())


def card_html(c, meta):
    c = dict(c, count=card_count(c['count']))
    return f'''    <a class="card" href="/{c['slug']}/" id="c-{c['slug']}" data-name="{html.escape(html.unescape(c['name']))}" data-country="{html.escape(meta['country'])}" data-coverage="{meta['coverage']}">
      {c['pic']}
      <div class="copy">
        <div class="city"><h2>{c['name']}</h2><span class="count">{c['count']}</span></div>
        <p class="country">{html.escape(meta['country'])}</p>
        {c['rate']}
        <p class="cov cov-{meta['coverage']}">{COV_LABEL[meta['coverage']]}</p>
        {c['pop']}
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
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#E4EDF7" fill-opacity=".16" d="{land["d"]}"/></svg>\n')
    lf = ROOT / 'previews/world-land.svg'
    if not lf.exists() or lf.read_text(encoding='utf8') != svg:
        lf.write_text(svg, encoding='utf8')
    legend = ''.join(f'<li><span class="k cov-{k}"></span>{l}</li>' for k, l, _ in COVERAGE)
    rlegend = (''.join(f'<li><span class="k kb-{i}"></span>{l}</li>' for i, (_, l) in enumerate(RATE_BINS)) +
               '<li><span class="k cov-public"></span>Public buildings only (not comparable)</li>')
    return (f'''  <details class="wbox" id="wbox" open><summary>World map of the cities</summary>
  <figure class="world" id="world">
    <fieldset class="wmode" id="wmode" hidden><legend>Colour the dots by</legend>
      <label><input type="radio" name="wm" value="cov" checked> List coverage</label>
      <label><input type="radio" name="wm" value="rate"> Churches per 10,000</label>
    </fieldset>
    <svg viewBox="0 0 {W} {H}" role="group" aria-label="World map of the cities with a church map, coloured by how complete each list is or by churches per 10,000">
      <image href="/previews/world-land.svg" width="{W}" height="{H}"/>
      {''.join(dots)}
    </svg>
    <figcaption><ul class="legend lg-cov">{legend}</ul><ul class="legend lg-rate" hidden><li class="lt">Churches per 10,000:</li>{rlegend}</ul><span>Select a dot to jump to its card. Land outline: Natural Earth.</span></figcaption>
  </figure>
  </details>''')


CONTROLS = '''<div class="controls" id="controls" hidden>
      <label><span>Coverage</span><select id="cov"><option value="">All</option>''' + ''.join(
    f'<option value="{k}">{l}</option>' for k, l, _ in COVERAGE) + '''</select></label>
      <button type="button" class="viewtog" id="viewtog" aria-pressed="false">Compact list</button>
    </div>'''
STATUS = ('  <div class="status"><span id="hits" role="status"></span><button id="clear" hidden>Clear filters</button>'
          '<p class="none" id="none" hidden>No city matches. Try another name or set Coverage to All.</p></div>')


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
 const active=!!(t||c);
 document.body.classList.toggle('filtering',active);
 document.body.classList.toggle('noresults',!shown);
 $('hits').textContent=active?shown+(shown===1?' city':' cities')+' found':'';
 $('clear').hidden=!active;
 if(push){const u=new URLSearchParams();if(q.value.trim())u.set('q',q.value.trim());if(c)u.set('cov',c);
  history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:''))}
}
$('clear').addEventListener('click',()=>{q.value='';cov.value='';apply(1);q.focus()});
document.querySelectorAll('a[href="#insights"]').forEach(a=>a.addEventListener('click',()=>{q.value='';cov.value='';apply(1)}));
document.querySelectorAll('.menu a').forEach(a=>a.addEventListener('click',()=>{a.closest('details').open=false}));
let t=0;q.addEventListener('input',()=>{apply(1);clearTimeout(t);t=setTimeout(()=>{const v=q.value.trim().slice(0,60);if(v.length>1)send('search',{search_term:v,map:'home'})},1500)});
cov.addEventListener('change',()=>{apply(1);send('home_filter',{coverage:cov.value||'all'})});
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a');if(!a)return;
 if(a.classList.contains('card'))send('select_content',{content_type:'city_map',item_id:a.id.slice(2)});
 else if(a.closest('.world')&&a.dataset.city){e.preventDefault();jump(a.dataset.city)}});
function jump(city){const el=$('c-'+city);send('world_map_click',{city});
 if(el&&el.hidden){q.value='';cov.value='';apply(1)}
 if(el){el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});el.focus({preventScroll:true});history.replaceState(null,'',location.pathname+location.search+'#'+el.id)}}
const wf=$('world'),wm=$('wmode'),wb=$('wbox');
/* from 1024 px the world map sits in the masthead beside the headline; below that it stays in its box after the cards */
{const mq=matchMedia('(min-width:1024px)'),slot=$('heromap'),place=()=>{(mq.matches?slot:wb).appendChild(wf)};place();mq.addEventListener('change',place)}
/* phones: the world map starts closed (Freddy 24 Dec 2026); it opens by itself when a link points into it */
if(wb&&matchMedia('(max-width:710px)').matches&&!/^#(world|wbox)$/.test(location.hash))wb.open=false;
/* world map on a phone (24 Dec 2026 review): a dot is only 4-7 px wide, so a tap picks the nearest dot within 24 px;
   when other dots are about as close (within 10 px more, or 12 px of the tap), a short list asks which city. Keyboard users still tab through the dots. */
if(wf){const ws=wf.querySelector('svg'),dots=[...ws.querySelectorAll('a[data-city]')],pk=document.createElement('div');
 pk.className='wpick';pk.hidden=true;pk.setAttribute('role','group');pk.setAttribute('aria-label','Cities near where you tapped');wf.appendChild(pk);
 const close=()=>{pk.hidden=true;pk.textContent=''};
 ws.addEventListener('click',e=>{if(e.detail===0)return;e.preventDefault();e.stopPropagation();
  const near=dots.map(a=>{const r=a.querySelector('circle').getBoundingClientRect();return [Math.hypot(r.left+r.width/2-e.clientX,r.top+r.height/2-e.clientY),a]}).filter(d=>d[0]<=24).sort((x,y)=>x[0]-y[0]);
  close();if(!near.length)return;near.splice(near.findIndex(d=>d[0]>Math.max(12,near[0][0]+10))>>>0);if(near.length===1){jump(near[0][1].dataset.city);return}
  const t=document.createElement('p');t.textContent='Which city?';pk.appendChild(t);
  for(const [,a] of near.slice(0,8)){const b=document.createElement('button');b.type='button';b.textContent=a.getAttribute('aria-label').split(':')[0];b.addEventListener('click',()=>{close();jump(a.dataset.city)});pk.appendChild(b)}
  const x=document.createElement('button');x.type='button';x.className='wx';x.textContent='Close';x.addEventListener('click',()=>{close();ws.focus&&ws.focus()});pk.appendChild(x);
  const f=wf.getBoundingClientRect(),w=Math.min(240,f.width-16);pk.style.width=w+'px';pk.style.left=Math.max(8,Math.min(e.clientX-f.left-w/2,f.width-w-8))+'px';pk.style.top=(e.clientY-f.top+14)+'px';
  pk.hidden=false;pk.querySelector('button').focus({preventScroll:true});send('world_map_pick',{count:near.length})});
 pk.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
 document.addEventListener('click',e=>{if(!pk.hidden&&!wf.contains(e.target))close()})}
if(wf&&wm){const lc=wf.querySelector('.lg-cov'),lr=wf.querySelector('.lg-rate');
 const setm=m=>{wf.classList.toggle('byrate',m==='rate');lc.hidden=m==='rate';lr.hidden=m!=='rate'};
 wm.addEventListener('change',e=>{setm(e.target.value);send('home_worldmode',{mode:e.target.value})});wm.hidden=false}
$('findbtn').addEventListener('click',()=>{apply(1);const el=cards.find(c=>!c.hidden);if(el){el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});el.focus({preventScroll:true})}});
q.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('findbtn').click()}});
$('tools').hidden=false;$('controls').hidden=false;apply(0);
}catch(e){}})();
</script>'''

CSS = '''
/* home_build:css */
/* brand: Marine 1.2. Home page, direction A "Atlas"; tokens match brand/brand.css. */
@font-face{font-family:"DM Sans Fallback";font-weight:400;src:local("Arial"),local("ArialMT"),local("Liberation Sans"),local("Helvetica"),local("Roboto");size-adjust:104.8%;ascent-override:94.7%;descent-override:29.6%;line-gap-override:0%}
@font-face{font-family:"DM Sans Fallback";font-weight:700;src:local("Arial Bold"),local("Arial-BoldMT"),local("Liberation Sans Bold"),local("Helvetica Bold"),local("Roboto Bold");size-adjust:102.3%;ascent-override:97%;descent-override:30.3%;line-gap-override:0%}
@font-face{font-family:"Lora Fallback";src:local("Times New Roman"),local("TimesNewRomanPSMT"),local("Liberation Serif"),local("Times");size-adjust:114.5%;ascent-override:87.9%;descent-override:23.9%;line-gap-override:0%}
:root{
 --marine:#1D426F;--navy:#10263F;--paper:#F7F6EF;--mist:#E4EDF7;--amber:#FFBD58;
 /* roles */
 --bg:#F7F6EF;--panel:#fff;--ink:#10263F;--muted:#455C72;--line:#D5DCE3;--rule:#10263F;--link:#1D426F;--soft:#E4EDF7;--field:#6E8090;--focus:#10263F;
 --btn:#1D426F;--btn-ink:#fff;--off:#B4C0CC;
 --display:Lora,"Lora Fallback",Georgia,serif;
 --body:"DM Sans","DM Sans Fallback","Noto Sans TC",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 --r:6px;--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;--s9:96px;
 --wrap:1280px;--pad:24px;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{
 --bg:#10263F;--panel:#183451;--ink:#F7F6EF;--muted:#C9D6E4;--line:#2B4A6B;--rule:#E4EDF7;--link:#E4EDF7;--soft:#183451;--field:#8FA5BC;--focus:#FFBD58;
 --btn:#FFBD58;--btn-ink:#10263F;--off:#4A6480}}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/24px var(--body);font-variant-numeric:tabular-nums lining-nums}
img,svg{max-width:100%}
a{color:var(--link);text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
p{margin:0 0 var(--s4)}
h1,h2,h3{margin:0;font-weight:400}
.wrap,main{max-width:calc(var(--wrap) + 2*var(--pad));margin-inline:auto;padding-inline:var(--pad)}
.skip{position:absolute;left:8px;top:-60px;z-index:9;background:var(--amber);color:var(--navy);padding:10px 14px;border-radius:var(--r);font-weight:700}
.skip:focus{top:8px}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:2px}
.mast :focus-visible,.world :focus-visible,footer :focus-visible{outline-color:var(--amber)}
[hidden]{display:none!important}
/* with JS on, show the search and the switches from the first paint (the script unhides them later; showing them late moved the page, CLS) */
.js .tools[hidden],.js .controls[hidden],.js .wmode[hidden]{display:flex!important}
/* masthead */
.mast{background:var(--marine);color:#fff;position:relative}
.lockup{display:block;height:28px;width:auto}
.site .in{display:flex;align-items:center;justify-content:space-between;gap:var(--s4);min-height:72px}
.site .home{display:flex;align-items:center;min-height:44px;color:#fff}
.site nav{display:flex;gap:var(--s1)}
.site nav a,.menu div a{font:700 16px/22px var(--body);text-decoration:none;padding:11px 12px;border-radius:var(--r);min-height:44px;display:flex;align-items:center}
.site nav a{color:#fff}
.site nav a:hover{background:rgba(255,255,255,.14)}
.menu{display:none;position:relative}
.menu summary{list-style:none;font:700 16px/22px var(--body);color:#fff;min-height:44px;display:flex;align-items:center;padding:0 14px;border:1px solid #fff;border-radius:var(--r);cursor:pointer}
.menu summary::-webkit-details-marker{display:none}
.menu div{position:absolute;right:0;top:52px;z-index:5;min-width:200px;display:flex;flex-direction:column;padding:8px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 8px 24px rgba(16,38,63,.16)}
.menu div a{color:var(--ink)}
.menu div a:hover{background:var(--soft)}
.hero{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));column-gap:24px;align-items:center;padding:var(--s5) 0 var(--s7)}
.hero-copy{grid-column:1 / span 5}
.heromap{grid-column:6 / span 7}
h1{font:400 56px/64px var(--display);letter-spacing:-.01em;max-width:8.6em;margin:0 0 var(--s4)}
.lead{font:400 18px/29px var(--body);color:var(--mist);max-width:40ch;margin:0 0 var(--s6)}
/* the folded sheet: the world map lies on panels taken from the logo's folded map; they run off the right edge */
@media (min-width:1024px){
 .mast{overflow:hidden}
 .heromap{position:relative;isolation:isolate}
 .heromap::before{content:"";position:absolute;z-index:-1;top:-600px;bottom:-600px;left:-24px;width:200vw;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 268px,rgba(16,38,63,.10) 268px 536px)}
 /* room for the map before the script moves it here, so the headline does not jump (CLS) */
 .js .heromap{min-height:calc((min(100vw,1328px) - 48px) * .2287 + 96px)}
 .js .wbox{display:none}
}
/* form controls */
label>span{display:block;font:700 14px/21px var(--body);margin-bottom:var(--s1)}
input[type=search],select{font:400 16px/24px var(--body);color:var(--ink);background:var(--panel);border:1px solid var(--field);border-radius:var(--r);padding:9px 12px;min-height:44px;width:100%}
select{padding-right:32px}
.tools{display:flex;gap:var(--s3);align-items:end}
.tools .find{flex:1 1 auto;min-width:0}
.tools .find>span{color:#fff}
.tools input{min-height:56px;font-size:18px;line-height:29px;color:var(--navy);background:#fff;border-color:#fff;padding-inline:var(--s4)}
.findbtn{font:700 16px/22px var(--body);border:0;border-radius:var(--r);padding:11px var(--s5);min-height:56px;cursor:pointer;white-space:nowrap;background:var(--amber);color:var(--navy)}
.findbtn:hover{background:#FFCB7C}
.viewtog,#clear{font:700 16px/22px var(--body);color:var(--link);background:transparent;border:1px solid var(--link);border-radius:var(--r);padding:10px 16px;min-height:44px;cursor:pointer;white-space:nowrap}
.viewtog:hover,#clear:hover{background:var(--soft)}
/* directory */
main{padding-top:var(--s6);padding-bottom:var(--s7)}
.dirbar{display:flex;justify-content:space-between;align-items:end;gap:var(--s4) var(--s5);flex-wrap:wrap;padding-bottom:var(--s4);border-bottom:2px solid var(--rule)}
.summary strong{display:block;font:700 28px/36px var(--body)}
.summary span{display:block;color:var(--muted)}
.controls{display:flex;gap:var(--s4);align-items:end}
.controls label{min-width:190px}
.status{display:flex;align-items:center;gap:var(--s4);flex-wrap:wrap;margin:var(--s4) 0 0}
.status:has(#hits:empty):has(#clear[hidden]):has(#none[hidden]){display:none}
#hits{font:700 16px/24px var(--body)}
.none{color:var(--muted);margin:0}
.notes{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);column-gap:24px;align-items:start;margin-top:var(--s3)}
.permean{color:var(--muted);font:400 14px/21px var(--body);max-width:88ch;margin:var(--s3) 0 0}
.gaps{margin:0;justify-self:end}
.gaps[open]{grid-column:1 / -1;justify-self:start}
.gaps summary,#counts summary,.wbox>summary{font-weight:700;color:var(--link);cursor:pointer;min-height:44px;display:inline-flex;align-items:center;gap:var(--s2)}
.gaps ul,#counts ul{padding-left:20px;margin:var(--s2) 0}
.gaps li,#counts li{margin:var(--s1) 0}
.gaps p,.gaps ul,#counts p,#counts ul{max-width:88ch}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:24px;row-gap:var(--s8);margin-top:var(--s5)}
.card{display:flex;flex-direction:column;min-width:0;color:var(--ink);text-decoration:none;border-radius:var(--r)}
.card picture{display:block;margin-bottom:var(--s4)}
/* the previews keep each city map's own yellow-red Gap Index colours (Freddy, 25 Dec 2026) */
.card img{display:block;width:100%;height:auto;aspect-ratio:1200/630;object-fit:contain;background:#EEF0F4;border:1px solid var(--line);border-radius:var(--r)}
.card:hover img,.card:focus-visible img{border-color:var(--link)}
.card .copy{display:flex;flex-direction:column;flex:1 1 auto;min-width:0}
.card h2{font:700 22px/28px var(--body)}
.card p{margin:0}
.card .city{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;column-gap:var(--s3);padding-top:var(--s3);border-top:1px solid var(--rule)}
.card .count,.card .pop,.card .country{font:400 14px/21px var(--body);color:var(--muted)}
.card .count{white-space:nowrap}
.rate{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:var(--s2);align-items:baseline;font:400 14px/21px var(--body);margin-top:var(--s3)}
.rate strong{font:400 36px/40px var(--display);letter-spacing:-.01em}
.unit{display:contents}
/* public-buildings-only figures are not comparable, so they are never set as a display numeral */
.card[data-coverage=public] .rate strong{font:700 16px/24px var(--body);letter-spacing:0}
.unit small{grid-column:1 / -1;font:400 14px/21px var(--body);color:var(--muted);margin-top:var(--s1)}
.card .cov{display:flex;align-items:center;gap:var(--s2);font:700 14px/21px var(--body);margin-top:var(--s3)}
/* coverage meter: three bars, filled by grade; it never uses red or green */
.cov::before{content:"";flex:none;width:22px;height:12px;--on:var(--link);
 background:linear-gradient(90deg,var(--b1,var(--off)) 0 6px,transparent 6px 8px,var(--b2,var(--off)) 8px 14px,transparent 14px 16px,var(--b3,var(--off)) 16px 22px)}
.cov-broad::before{--b1:var(--on);--b2:var(--on);--b3:var(--on)}
.cov-partial::before{--b1:var(--on);--b2:var(--on)}
.cov-low::before{--b1:var(--on)}
.cov-public::before{background:none;border:2px solid var(--muted);width:12px;border-radius:2px}
.card .pop{margin-top:var(--s1)}
.card .desc{color:var(--muted);margin-top:var(--s3)}
.card .action{margin-top:auto;padding-top:var(--s3)}
.go{font:700 16px/22px var(--body);color:var(--link);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
.card:hover .go{text-decoration-thickness:2px}
.card:target{outline:3px solid var(--focus);outline-offset:6px}
/* speed (24 Dec 2026 review): the browser skips layout and paint of a card until it comes near the screen */
.grid .card{content-visibility:auto;contain-intrinsic-size:auto 560px}
.grid.compact .card{contain-intrinsic-size:auto 88px}
/* compact list: a gazetteer. Same markup; the rate block is flattened into the row's own grid */
.grid.compact{column-gap:var(--s7);row-gap:0}
/* font-size and line-height 0: the unit's loose text is its own grid item and would otherwise add an empty 24 px row */
.grid.compact .card{display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:var(--s3);align-items:center;padding:var(--s3) 0;border-bottom:1px solid var(--line);border-radius:0;font-size:0;line-height:0}
.grid.compact .copy,.grid.compact .rate{display:contents}
.grid.compact picture,.grid.compact .desc,.grid.compact .action,.grid.compact .pop,.grid.compact .count{display:none}
.grid.compact .city{grid-column:1;grid-row:1;padding:0;border:0;min-width:0}
.grid.compact h2{font-size:18px;line-height:24px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.grid.compact .country{grid-column:1;grid-row:2}
.grid.compact .cov{grid-column:1;grid-row:3;margin:0;min-width:0}
.grid.compact .rate strong{grid-column:2;grid-row:1 / span 2;align-self:end;justify-self:end;font-size:26px;line-height:30px}
.grid.compact .card[data-coverage=public] .rate strong{font-size:16px;line-height:24px}
.grid.compact .unit{font-size:0;line-height:0}
.grid.compact .unit::before{content:"per 10,000";grid-column:2;grid-row:3;justify-self:end;font:400 14px/21px var(--body);color:var(--muted)}
.grid.compact .unit small{grid-column:1 / span 2;grid-row:4;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* world map: always on a Marine sheet, in the masthead from 1024 px and in its box after the cards below that */
.world{margin:0;position:relative;color:#fff;display:flex;flex-direction:column}
.world svg{display:block;width:100%;height:auto;touch-action:manipulation;cursor:pointer;overflow:visible;order:1}
.world figcaption{order:2;display:flex;flex-wrap:wrap;justify-content:space-between;gap:var(--s2) var(--s4);font:400 14px/21px var(--body);margin-top:var(--s3);color:var(--mist)}
.wmode{order:3;display:flex;flex-wrap:wrap;gap:var(--s1) var(--s4);align-items:center;border:0;margin:var(--s2) 0 0;padding:0;font:400 14px/21px var(--body);color:var(--mist)}
.wmode legend{float:left;font-weight:700;margin-right:var(--s2);padding:0}
.wmode label{display:flex;align-items:center;gap:6px;min-height:44px;cursor:pointer}
.wmode input{width:18px;height:18px;margin:0;accent-color:var(--amber)}
.world a:focus-visible{outline:none}
/* coverage is drawn by fill and ring, not by hue: full dot, ring, thin ring; public-buildings-only maps are Mist */
.world circle{fill:var(--amber);stroke:var(--marine);stroke-width:1.5}
.world .d-partial{fill:var(--marine);stroke:var(--amber);stroke-width:2.2}
.world .d-low{fill:var(--marine);stroke:var(--amber);stroke-width:1.2;r:4}
.world .d-public{fill:var(--mist);stroke:var(--marine)}
.world a:hover circle,.world a:focus-visible circle{stroke:#fff;stroke-width:3;r:8}
/* by rate: one colour, four sizes; public-buildings-only stay Mist and small because their figures are not comparable */
.world.byrate circle{fill:var(--amber);stroke:var(--marine);stroke-width:1.2}
.world.byrate .b-0{r:3}.world.byrate .b-1{r:4.5}.world.byrate .b-2{r:6}.world.byrate .b-3{r:7.5}
.world.byrate .d-public{fill:var(--mist);r:4}
.legend{display:flex;flex-wrap:wrap;gap:var(--s1) var(--s4);margin:0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:6px}
.legend .lt{font-weight:700}
.k{display:inline-block;width:12px;height:12px;border-radius:50%;flex:none;background:var(--amber)}
.k.cov-partial{background:transparent;border:2.5px solid var(--amber)}
.k.cov-low{background:transparent;border:1.5px solid var(--amber);width:10px;height:10px}
.k.cov-public{background:var(--mist)}
.k.kb-0{width:6px;height:6px}.k.kb-1{width:9px;height:9px}.k.kb-2{width:12px;height:12px}.k.kb-3{width:15px;height:15px}
.wbox{margin:var(--s7) 0 0}
.wbox .world{background:var(--marine);border-radius:var(--r);padding:var(--s4)}
.wbox .world circle{r:7}
.wbox .world .d-low{r:6}
.wpick{position:absolute;z-index:5;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 6px 20px rgba(16,38,63,.18);padding:6px}
.wpick p{margin:4px 8px 2px;font-size:14px;color:var(--muted)}
.wpick button{display:block;width:100%;min-height:44px;padding:8px 10px;text-align:left;font:700 16px/1.2 var(--body);color:var(--link);background:none;border:0;border-radius:4px;cursor:pointer}
.wpick button:hover,.wpick button:focus-visible{background:var(--soft);outline-color:var(--focus)}
.wpick .wx{font-weight:400;color:var(--muted);text-align:center;border-top:1px solid var(--line);border-radius:0}
/* totals */
.browse{padding:var(--s7) 0;border-top:1px solid var(--line);margin-top:var(--s7)}
.metrics{display:flex;flex-wrap:wrap;gap:var(--s5) var(--s8);margin:0}
.metrics div{display:flex;flex-direction:column-reverse}
.metrics dt{font:400 16px/24px var(--body);color:var(--muted)}
.metrics dd{margin:0;font:400 56px/64px var(--display);letter-spacing:-.01em}
.basis{font:400 14px/21px var(--body);color:var(--muted);max-width:72ch;margin:var(--s4) 0 0}
/* insights */
#insights{padding:var(--s8) 0;border-top:2px solid var(--rule);scroll-margin-top:var(--s5)}
#insights h2,.trust h2{font:400 40px/48px var(--display);letter-spacing:-.005em}
#insights>h2:first-child{max-width:20ch;margin-bottom:var(--s7)}
.stories{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s7) 24px}
.stories article{border-top:1px solid var(--rule);padding-top:var(--s4)}
.stories h3{font:400 30px/38px var(--display);margin-bottom:var(--s3)}
.stories h3 a{color:var(--ink);text-decoration:none}
.stories h3 a:hover{text-decoration:underline;text-decoration-thickness:1px}
.stories p{color:var(--muted);margin:0}
#insights>h2:not(:first-child){font:700 28px/36px var(--body);letter-spacing:0;margin:var(--s8) 0 var(--s4)}
.topics{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:24px}
.topics a{font:700 16px/22px var(--body);display:block;padding-top:var(--s3);border-top:1px solid var(--rule);min-height:44px}
#insights>p{max-width:72ch;margin:var(--s7) 0 0;font:400 18px/29px var(--body)}
/* how to read: a Mist band across the full width */
.trust{background:var(--soft);box-shadow:0 0 0 100vmax var(--soft);clip-path:inset(0 -100vmax);padding-block:var(--s8)}
.trust h2{margin-bottom:var(--s6)}
.trust ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s5)}
.trust li{border-top:2px solid var(--rule);padding-top:var(--s4)}
.trust li strong{display:block;font:700 22px/28px var(--body);margin-bottom:var(--s2)}
.trust>p{max-width:72ch;margin:var(--s6) 0 var(--s3)}
.trust .meta{font:400 14px/21px var(--body);margin:0;max-width:none}
#counts{margin-top:var(--s6)}
.src{font:400 14px/24px var(--body);color:var(--muted)}
.src a{display:inline-block;min-height:24px}
footer{background:var(--navy);color:var(--mist);font:400 14px/21px var(--body);padding:var(--s7) max(var(--pad),calc(50% - var(--wrap)/2))}
footer a{color:#fff}
@media (prefers-color-scheme:dark){footer{border-top:1px solid var(--line)}.card img{border-color:transparent}}
.filtering :is(.browse,.wbox,.gaps,#insights,.summary,.permean,.heromap,.notes),.noresults :is(.summary,.permean){display:none}
@media (max-width:1023px){
 .hero{display:block;padding:var(--s5) 0 var(--s6)}
 .heromap{display:none}
 .grid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .grid.compact{column-gap:var(--s5)}
 .stories{grid-template-columns:repeat(2,minmax(0,1fr))}
 .topics{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:767px){
 :root{--pad:16px}
 .site .in{min-height:56px}.lockup{height:24px}.site nav{display:none}.menu{display:block}
 h1{font-size:36px;line-height:43px}
 .lead{font-size:16px;line-height:24px;margin-bottom:var(--s5)}
 .tools{flex-wrap:wrap}
 .tools .find{flex-basis:100%}
 .tools input{min-height:48px;font-size:16px;line-height:24px}
 .findbtn{min-height:48px;flex:1 1 auto}
 main{padding-top:var(--s5)}
 .summary strong{font-size:22px;line-height:28px}
 .notes{display:block}
 .dirbar{align-items:stretch}
 .controls{width:100%}
 .controls label{flex:1 1 auto;min-width:0}
 .grid,.grid.compact{grid-template-columns:minmax(0,1fr);margin-top:var(--s4)}
 .grid{row-gap:var(--s7)}
 /* compact rows on phones: the figure sits beside the name, its unit beside the country, and the coverage line gets the full width */
 .grid.compact h2{white-space:normal}
 .grid.compact .rate strong{grid-row:1;align-self:end;font-size:24px;line-height:24px}
 .grid.compact .card[data-coverage=public] .rate strong{font-size:16px;line-height:24px}
 .grid.compact .unit::before{grid-row:2}
 .grid.compact .cov{grid-column:1 / span 2}
 .metrics dd{font-size:40px;line-height:48px}
 #insights{padding:var(--s7) 0}
 #insights h2,.trust h2{font-size:30px;line-height:38px}
 #insights>h2:first-child{margin-bottom:var(--s6)}
 .stories{grid-template-columns:minmax(0,1fr)}
 .stories h3{font-size:24px;line-height:31px}
 .topics{grid-template-columns:minmax(0,1fr);gap:0}
 .topics a{display:flex;align-items:center;padding:var(--s3) 0}
 #insights>p{font-size:16px;line-height:24px}
 .trust{padding-block:var(--s7)}
 .trust ul{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:379px){h1{font-size:32px;line-height:38px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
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
        g0 = h.index('<div class="summary"')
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
    summary = re.sub(r'<div class="summary"[^>]*>', '<div class="summary" id="cities">', re.search(r'<div class="summary"[^>]*>[\s\S]*?</div>', h[a:b]).group(0))
    block = (s0 + '\n  <div class="dirbar">\n    ' + summary + '\n    ' + CONTROLS + '\n  </div>\n' + STATUS +
             '\n  <div class="notes">\n  ' + PER10K_NOTE + '\n' + GAPS + '\n  </div>\n  <div class="grid">\n' +
             '\n'.join(card_html(c, cities[c['slug']]) for c in order) + '\n  </div><!-- /grid -->\n' +
             world_map(cards, cities) + '\n' + overview(cards, cities) + '\n' + INSIGHTS + '\n  ' + s1)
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
    h = re.sub(r'\n  <p class="meta">.*?</p>', '', h)
    h = re.sub(r'\n  <section class="trust"[\s\S]*?</section>', '', h)
    d0 = h.index('  <details id="counts">')
    h = h[:d0] + TRUST.format(corr=CORRECTION, meta=meta) + '\n' + h[d0:]
    h = re.sub(r'\n?<!-- mast -->[\s\S]*?<!-- /mast -->', '', h)
    h = re.sub(r'\n?(?:<a class="skip"[^>]*>[^<]*</a>)?<header class="site">[\s\S]*?</header>', '', h)   # layout before 25 Dec 2026
    h = re.sub(r'<h1>[\s\S]*?</h1>\s*<p class="lead">[\s\S]*?</p>\s*', '', h, count=1)
    h = h.replace('<body>\n<main>', '<body>\n' + MAST + '\n<main>', 1)
    h = re.sub(r'\n?<!-- brand:fonts -->[\s\S]*?<!-- /brand:fonts -->', '', h)
    h = h.replace('</title>', '</title>\n' + FONTS, 1)
    h = re.sub(r'<footer>[\s\S]*?</footer>',
               f'<footer>Made by <a href="https://linktr.ee/freddylaw" rel="noopener">Freddy Law</a> · <a href="/about/">About</a> · <a href="/use/">How to use</a> · '
               f'<a href="/privacy/">Privacy</a> · <a href="{CORRECTION}" rel="noopener">Report a correction</a></footer>', h)
    # the whole style block is written here (before 25 Dec 2026 an older base block stayed in front of it)
    h = re.sub(r'<style>[\s\S]*?</style>', lambda m: '<style>' + CSS + '</style>', h, count=1)
    parts = [{'@type': 'WebPage', 'name': page_title(c['slug']) or f"{html.unescape(c['name'])} church map", 'url': f'{SITE}/{c["slug"]}/'} for c in order]
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h).group(1))
    h = h.replace('ChurchMaps: Where do churches meet?', 'ChurchMaps: Where do churches meet?')
    title = 'ChurchMaps by City | ChurchMaps'
    desc = 'Explore church maps by city. Find public church listings, compare neighbourhoods using census data and check the sources behind each map.'
    h = re.sub(r'<title>[^<]*</title>', '<title>' + title + '</title>', h, count=1)
    for key, value in [('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc)]:
        h = re.sub(f'<meta {key} content="[^"]*">', f'<meta {key} content="{value}">', h)
    if 'property="og:site_name"' not in h:
        h = h.replace('<meta property="og:title"', '<meta property="og:site_name" content="ChurchMaps">\n<meta property="og:title"')
    ld.update(name='ChurchMaps', alternateName='churchmaps.org', description=desc)
    ld.update({'hasPart' : parts, 'dateModified': upd, 'license': ODBL, 'publisher': ld.get('author')})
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


def brand_shell(path, page):
    """The shared ChurchMaps header, fonts and brand.css (tools/brand_shell.py, README "Brand")."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import brand_shell as bs
    return bs.brand(path, page, bs.snippet('fonts.snippet'), bs.snippet('header.snippet'))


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
               .replace('{{ROWS}}', '\n'.join(rows)).replace('{{INCLUSION}}', inclusion.methods_html()))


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
    methods = brand_shell('methods/index.html', build_methods(h, order, cities, upd))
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
        (ROOT / 'changelog/index.html').write_text(brand_shell('changelog/index.html', cl), encoding='utf8')
    print(f'home_build: {len(order)} cards, last updated {upd}')


if __name__ == '__main__':
    main()
