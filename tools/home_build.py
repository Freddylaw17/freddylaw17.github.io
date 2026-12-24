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
HEADER = ('<a class="skip" href="#cities">Skip to the cities</a><header class="site"><div class="in"><a class="home" href="/">' + LOGO + '</a>'
          '<nav aria-label="Site"><a href="#cities">Cities</a><a href="#insights">Insights</a><a href="/research/">Data</a><a href="/methods/">Methods</a><a href="/about/">About</a></nav>'
          '<details class="menu"><summary>Menu</summary><div><a href="#cities">Cities</a><a href="#insights">Insights</a><a href="/research/">Data</a>'
          '<a href="/methods/">Methods</a><a href="/about/">About</a></div></details></div></header>')
HERO = ('<h1>Explore churches by city</h1><p class="lead">See where churches meet, compare neighbourhoods using census data '
        'and explore how far people live from a church.</p>')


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
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#455C72" fill-opacity=".24" d="{land["d"]}"/></svg>\n')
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


TOOLS = '''  <div class="tools" id="tools" hidden>
    <label class="find"><span>Find a city or country</span><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="e.g. Lagos, Brazil"></label>
    <label><span>Coverage</span><select id="cov"><option value="">All</option>''' + ''.join(
    f'<option value="{k}">{l}</option>' for k, l, _ in COVERAGE) + '''</select></label>
    <button type="button" class="findbtn" id="findbtn">Find a city</button>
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
.world.byrate .b-0,.kb-0{fill:#004640;background:#004640}
.world.byrate .b-1,.kb-1{fill:#126960;background:#126960}
.world.byrate .b-2,.kb-2{fill:#409887;background:#409887}
.world.byrate .b-3,.kb-3{fill:#98CBB8;background:#98CBB8}
.world.byrate .b-p{fill:#9a97ab}
.world.byrate circle{stroke:#10263F;stroke-width:1}
.kb-0,.kb-1,.kb-2,.kb-3{box-shadow:inset 0 0 0 1px #10263F}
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
.grid.compact{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
/* compact list (24 Dec 2026 review): one card is about 90 px, not 190-245 px; the basis line stays (home card rule) */
.grid.compact .card picture,.grid.compact .card .desc,.grid.compact .card .action,.grid.compact .card .pop,.grid.compact .card .count{display:none}
.grid.compact .card .copy{padding:9px 14px 10px;display:flex;flex-direction:row;flex-wrap:wrap;align-items:baseline;gap:0 10px}
.grid.compact .card .city{flex:none;margin:0}
.grid.compact .card h2{font-size:18px;line-height:24px}
.grid.compact .card .cov{flex:1 1 auto;margin:0!important;font-size:13px}
.grid.compact .rate{flex:1 0 100%;min-width:0;max-width:100%;display:block;margin:2px 0 0;padding:0;border:0;min-height:0}
.grid.compact .rate strong{font-size:20px;line-height:24px;margin-right:6px}
.grid.compact .unit{display:inline;font-size:13px}
.grid.compact .rate small{display:block;margin:0;font-size:12px;line-height:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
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
/* brand: Marine 1.2 */
/* with JS on, show the search panel and map-mode switch from the first paint (the script unhides them later; showing them late moved the map, CLS) */
.js .tools[hidden],.js .wmode[hidden]{display:flex}
/* metric-matched fallbacks so the swap to DM Sans / Lora does not move the page (CLS); values measured from the Google Fonts latin files vs Arial/Liberation and Times/Liberation */
@font-face{font-family:"DM Sans Fallback";font-weight:400;src:local("Arial"),local("ArialMT"),local("Liberation Sans"),local("Helvetica"),local("Roboto");size-adjust:104.8%;ascent-override:94.7%;descent-override:29.6%;line-gap-override:0%}
@font-face{font-family:"DM Sans Fallback";font-weight:700;src:local("Arial Bold"),local("Arial-BoldMT"),local("Liberation Sans Bold"),local("Helvetica Bold"),local("Roboto Bold");size-adjust:102.3%;ascent-override:97%;descent-override:30.3%;line-gap-override:0%}
@font-face{font-family:"Lora Fallback";src:local("Times New Roman"),local("TimesNewRomanPSMT"),local("Liberation Serif"),local("Times");size-adjust:114.5%;ascent-override:87.9%;descent-override:23.9%;line-gap-override:0%}
:root{--bg:#F7F6EF;--panel:#fff;--ink:#10263F;--muted:#455C72;--line:#D5DCE3;--accent:#1D426F;--accent-ink:#fff;--link:#1D426F;--focus:#10263F;--hl:#E4EDF7;--field:#6E8090;--logo:#1D426F;
 --body:"DM Sans","DM Sans Fallback","Noto Sans TC",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--display:Lora,"Lora Fallback",Georgia,serif;--r:6px}
@media (prefers-color-scheme:dark){:root{--bg:#10263F;--panel:#183451;--ink:#F7F6EF;--muted:#E4EDF7;--line:#2B4A6B;--accent:#FFBD58;--accent-ink:#10263F;--link:#E4EDF7;--focus:#FFBD58;--hl:#1D426F;--field:#6E8AA8;--logo:#fff}
 .d-broad,.k.cov-broad,.cov-broad::before{fill:#3FB57A;background:#3FB57A}.d-partial,.k.cov-partial,.cov-partial::before{fill:#E0A33A;background:#E0A33A}
 .d-low,.k.cov-low,.cov-low::before{fill:#F07A6B;background:#F07A6B}.d-public,.k.cov-public,.cov-public::before{fill:#A9A6C4;background:#A9A6C4}
 .world.byrate circle{stroke:#F7F6EF}.kb-0,.kb-1,.kb-2,.kb-3{box-shadow:inset 0 0 0 1px #F7F6EF}}
body{font:16px/1.5 var(--body)}
a,.summary a,.src a,footer a,details a,.meta a,summary{color:var(--link)}
.skip{position:absolute;left:8px;top:-60px;z-index:9;background:var(--accent);color:var(--accent-ink);padding:10px 14px;border-radius:var(--r);font-weight:700}
.skip:focus{top:8px}
.site{background:var(--panel);border-bottom:1px solid var(--line)}
.site .in{max-width:1040px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.site .home{display:flex;align-items:center;min-height:44px;color:var(--logo)}
.lockup{display:block;height:28px;width:auto}
.site nav{display:flex;gap:4px}
.site nav a,.menu div a{font-weight:700;font-size:15px;text-decoration:none;color:var(--ink);padding:10px 12px;border-radius:var(--r);min-height:44px;display:flex;align-items:center}
.site nav a:hover,.menu div a:hover{background:var(--hl)}
.menu{display:none;position:relative;margin:0;padding:0;border:0;background:none;border-radius:0;font-size:15px}
.menu summary{list-style:none;font-weight:700;color:var(--ink);min-height:44px;display:flex;align-items:center;padding:0 14px;border:1px solid var(--line);border-radius:var(--r);cursor:pointer}
.menu summary::-webkit-details-marker{display:none}
.menu div{position:absolute;right:0;top:52px;z-index:5;min-width:190px;display:flex;flex-direction:column;padding:8px;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 8px 24px rgba(16,38,63,.16)}
main,footer{max-width:1040px}
main{padding-top:40px}
h1{font:400 56px/64px var(--display);letter-spacing:-.01em;margin:0 0 8px}
.lead{font-size:18px;line-height:29px;max-width:60ch;margin:0 0 24px}
.tools{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:16px;gap:12px 16px;margin:0 0 24px}
.tools label{font-size:14px;font-weight:700;color:var(--ink)}
.tools input,.tools select{border-radius:var(--r);border-color:var(--field);background:var(--bg)}
.findbtn{white-space:nowrap;font:700 16px/22px var(--body);background:var(--accent);color:var(--accent-ink);border:0;border-radius:var(--r);padding:11px 18px;min-height:44px;cursor:pointer}
.viewtog{border-radius:var(--r);color:var(--link);font-weight:700}
.findbtn:focus-visible,.viewtog:focus-visible,.tools input:focus-visible,.tools select:focus-visible,.card:focus-visible,summary:focus-visible,a:focus-visible,.wmode input:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.summary strong{font:700 22px/28px var(--body)}
.card,.world,.gaps,details,.wide .art{border-radius:var(--r)}
.card:hover,.card:focus-visible{border-color:var(--accent);transform:none}
.card:target{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent)}
.card h2{font:700 22px/28px var(--body);letter-spacing:0}
.rate strong{color:var(--ink);font-weight:700;letter-spacing:-.02em}
.go{border-radius:var(--r);font-weight:700}
.grid.compact .rate{min-height:0}
.trust{margin:32px 0 8px}
.trust h2{font:400 28px/36px var(--display);margin:0 0 12px}
.trust ul{list-style:none;padding:0;margin:0 0 12px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.trust li{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:16px;font-size:14px;line-height:21px;color:var(--muted)}
.trust li strong{display:block;color:var(--ink);font-size:16px;line-height:24px;margin-bottom:4px}
.trust p{font-size:14px;color:var(--muted);margin:8px 0 0}
@media(max-width:767px){
 .site .in{padding:8px 16px}.lockup{height:24px}.site nav{display:none}.menu{display:block}
 main{padding-top:24px}h1{font-size:36px;line-height:43px}.lead{font-size:16px;line-height:24px;margin-bottom:16px}
 .tools{padding:12px}.tools .find{flex-basis:100%}
 .trust ul{grid-template-columns:1fr;gap:8px}.trust li{padding:12px}.trust h2{font-size:24px;line-height:30px}
}
@media(max-width:379px){h1{font-size:32px;line-height:38px}}
@media (prefers-reduced-motion:reduce){.card{transition:none}}
main h1,main .lead{background:#1D426F;color:white;padding-inline:clamp(18px,4vw,40px);margin:0;max-width:none}
main h1{padding-top:28px;padding-bottom:10px;border-radius:10px 10px 0 0}
main .lead{padding-bottom:26px;border-radius:0 0 10px 10px;text-wrap:balance}
.tools{margin:14px 0 8px}
.quick,.topics{display:flex;flex-wrap:wrap;gap:0 22px}
.quick a,.topics a{display:flex;align-items:center;min-height:44px;font-weight:700;text-underline-offset:4px}
.metrics,.stories{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:18px 0 8px;max-width:640px}
.metrics div{display:flex;flex-direction:column-reverse;justify-content:end;border-top:2px solid var(--link);padding-top:10px}
.metrics dd{margin:0;font:700 clamp(24px,3vw,34px)/1.3 var(--body);color:var(--link)}
.grid.compact .rate small{display:block}
.metrics dt,.basis{color:var(--muted);font-size:14px}
#insights{padding:24px 0;scroll-margin-top:20px}
#insights h2{font:400 clamp(25px,3vw,34px)/1.25 var(--display);margin:16px 0}
.stories{grid-template-columns:repeat(3,1fr);margin-bottom:28px;max-width:none}
.stories article{background:var(--panel);padding:20px;border-top:4px solid var(--link)}
.stories h3{margin:0;font:700 19px/1.35 var(--body)}
.stories p{margin-bottom:0}
#clear{cursor:pointer;background:var(--hl);color:var(--ink);padding:10px 14px;border:none;border-radius:6px;min-height:44px;font:700 16px var(--body);margin:8px}
#clear:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.filtering :is(.browse,.world,.gaps,#insights,.summary,.permean),.noresults :is(.summary,.permean){display:none}
@media(max-width:760px){.metrics{grid-template-columns:repeat(2,1fr)}.stories{grid-template-columns:1fr}.quick{gap:0 14px}}
.world{position:relative}
.world svg{touch-action:manipulation;cursor:pointer}
.wpick{position:absolute;z-index:5;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 6px 20px rgba(16,38,63,.18);padding:6px}
.wpick[hidden]{display:none}
.wpick p{margin:4px 8px 2px;font-size:13px;color:var(--muted)}
.wpick button{display:block;width:100%;min-height:44px;padding:8px 10px;text-align:left;font:700 15px/1.2 var(--body);color:var(--link);background:none;border:0;border-radius:4px;cursor:pointer}
.wpick button:hover,.wpick button:focus-visible{background:var(--hl);outline:2px solid var(--focus)}
.wpick .wx{font-weight:400;color:var(--muted);text-align:center;border-top:1px solid var(--line);border-radius:0}
/* speed (24 Dec 2026 review): the browser skips layout and paint of a card until it comes near the screen */
.grid .card{content-visibility:auto;contain-intrinsic-size:auto 630px}
.grid.compact .card{contain-intrinsic-size:auto 92px}
.wbox{margin:22px 0 8px;padding:0;border:0;background:none}
.wbox>summary{display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;font-weight:700;color:var(--link);background:var(--panel);border:1px solid var(--line);border-radius:var(--r);cursor:pointer}
.wbox[open]>summary{margin-bottom:0}
.wbox .world{margin-top:10px}
.gaps p{margin:8px 0 4px}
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
    block = (s0 + '\n' + TOOLS + '\n  <span id="hits" role="status"></span><button id="clear" hidden>Clear filters</button>\n' +
             GAPS + '\n  ' + summary + '\n  ' + PER10K_NOTE + '\n  <div class="grid">\n' +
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
    h = re.sub(r'<h1>[\s\S]*?</h1>\s*<p class="lead">[\s\S]*?</p>', lambda m: HERO, h, count=1)
    h = re.sub(r'\n?(?:<a class="skip"[^>]*>[^<]*</a>)?<header class="site">[\s\S]*?</header>', '', h)
    h = h.replace('<body>\n<main>', '<body>\n' + HEADER + '\n<main>', 1)
    h = re.sub(r'\n?<!-- brand:fonts -->[\s\S]*?<!-- /brand:fonts -->', '', h)
    h = h.replace('</title>', '</title>\n' + FONTS, 1)
    h = re.sub(r'<footer>[\s\S]*?</footer>',
               f'<footer>Made by <a href="https://linktr.ee/freddylaw" rel="noopener">Freddy Law</a> · <a href="/about/">About</a> · <a href="/use/">How to use</a> · '
               f'<a href="/privacy/">Privacy</a> · <a href="{CORRECTION}" rel="noopener">Report a correction</a></footer>', h)
    h = re.sub(r'\n/\* home_build:css \*/[\s\S]*?/\* home_build:end \*/\n', '', h)
    h = h.replace('</style>', CSS + '</style>', 1)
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
