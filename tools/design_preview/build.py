#!/usr/bin/env python3
"""Build the two home-page design directions as working HTML from the live home page's own content.

Reads <repo>/index.html (the generated home page) and tools/world_land.json, and writes
  <out>/a/index.html   direction A, "Atlas"         (map-led)
  <out>/b/index.html   direction B, "Neighbourhood" (photo-led)
Nothing is written into the repository. Every word of content comes from the live page; only
the presentation changes. Card markup (.copy and its children) is copied through untouched, so the
site's own card checks keep applying.

Usage: build.py <repo root> <out dir>
"""
import json, os, re, sys, html as H
from bs4 import BeautifulSoup

REPO, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
soup = BeautifulSoup(src, 'html.parser')
land = json.load(open(os.path.join(REPO, 'tools', 'world_land.json')))


def inner(el):
    return el.decode_contents() if el is not None else ''


def outer(el):
    return str(el) if el is not None else ''


# ---------------------------------------------------------------- content
lockup = outer(soup.select_one('header.site svg.lockup'))
nav_links = [(a['href'], a.get_text()) for a in soup.select('header.site nav a')]
h1 = soup.select_one('main h1').get_text()
lead = soup.select_one('main p.lead').get_text()
gaps = soup.select_one('details#gaps')
gaps_summary = gaps.select_one('summary').get_text()
gaps_body = ''.join(str(c) for c in gaps.children if getattr(c, 'name', None) != 'summary')
summary = soup.select_one('div.summary#cities')
sum_strong, sum_span = summary.select_one('strong').get_text(), summary.select_one('span').get_text()
permean = soup.select_one('p.permean').get_text()
none_msg = soup.select_one('p#none').get_text()
cov_opts = inner(soup.select_one('select#cov'))

cards = []
for a in soup.select('div.grid a.card'):
    img = a.select_one('img')
    copy = a.select_one('div.copy')
    sp = copy.select_one('p.cov span')
    if sp is not None:
        sp.extract()
        cov_p = copy.select_one('p.cov')
        cov_p.string = cov_p.get_text().strip()
        tag = soup.new_tag('p', attrs={'class': 'country'})
        tag.string = a['data-country']
        copy.select_one('div.city').insert_after(tag)
    cards.append(dict(href=a['href'], id=a['id'], name=a['data-name'], country=a['data-country'],
                      cov=a['data-coverage'], alt=img.get('alt', ''), copy=outer(copy)))

world = soup.select_one('figure.world')
dots = ''.join(str(x) for x in world.select('svg a[data-city]'))
world_label = world.select_one('svg').get('aria-label')
wmode = outer(world.select_one('fieldset.wmode'))
legend = inner(world.select_one('figcaption'))
wbox_summary = soup.select_one('details.wbox > summary').get_text()

metrics = [(d.select_one('dt').get_text(), d.select_one('dd').get_text()) for d in soup.select('dl.metrics > div')]
basis = inner(soup.select_one('p.basis'))

ins = soup.select_one('section#insights')
ins_h2 = [h.get_text() for h in ins.select('h2')]
stories = [dict(href=x.select_one('a')['href'], title=x.select_one('a').get_text(), p=inner(x.select_one('p')))
           for x in ins.select('.stories article')]
topics = [(a['href'], a.get_text()) for a in ins.select('nav.topics a')]
ins_p = inner([p for p in ins.find_all('p', recursive=False)][-1])

trust = soup.select_one('section.trust')
trust_h2 = trust.select_one('h2').get_text()
trust_li = [inner(li) for li in trust.select('ul > li')]
trust_ps = [p for p in trust.find_all('p', recursive=False)]
trust_p, trust_meta = inner(trust_ps[0]), inner(trust_ps[1])
counts = soup.select_one('details#counts')
counts_summary = counts.select_one('summary').get_text()
counts_body = ''.join(str(c) for c in counts.children if getattr(c, 'name', None) != 'summary')
src_lines = [outer(p) for p in soup.select('main > p.src, body > p.src, p.src')]
footer = inner(soup.select_one('footer'))

script = [s for s in soup.find_all('script') if s.string and "getElementById(id),q=$('q')" in s.string][0].string
script = script.replace("const send=(n,p)=>{try{if(typeof gtag==='function')gtag('event',n,p||{})}catch(e){}};", "const send=()=>{};")

# which city each story and topic is about (for the plate or photo beside it)
def city_of(href):
    return href.strip('/').split('/')[0]

STORY_EYEBROW = {'/london/facts/': 'London / Key facts', '/hk/district/': 'Hong Kong / Districts', '/nyc/borough/': 'New York City / Boroughs'}

PHOTOS = {}
pj = os.path.join(OUT, 'photos', 'photos.json')
if os.path.exists(pj):
    PHOTOS = json.load(open(pj, encoding='utf-8'))

PLATE_SIZES = {}
try:
    from PIL import Image
    for c in cards:
        cid = c['id'][2:]
        p = os.path.join(OUT, 'plates', cid + '.webp')
        if os.path.exists(p):
            PLATE_SIZES[cid] = Image.open(p).size
except Exception:
    pass


def plate(cid, alt='', small=False, lazy=True, cls='plate'):
    w, h = PLATE_SIZES.get(cid, (760, 600))
    if small:
        return (f'<span class="{cls}"><img src="../plates/s/{cid}.webp" alt="{H.escape(alt)}" width="{w}" height="{h}" '
                f'loading="lazy" decoding="async"></span>')
    return (f'<span class="{cls}"><img src="../plates/{cid}.webp" srcset="../plates/s/{cid}.webp 200w, ../plates/m/{cid}.webp 400w, ../plates/{cid}.webp {w}w" '
            f'sizes="(max-width: 710px) 60px, (max-width: 1023px) 44vw, 380px" alt="{H.escape(alt)}" width="{w}" height="{h}" '
            f'{"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async"></span>')


def card_html(c, i):
    cid = c['id'][2:]
    return (f'<a class="card" href="{c["href"]}" id="{c["id"]}" data-name="{H.escape(c["name"])}" '
            f'data-country="{H.escape(c["country"])}" data-coverage="{c["cov"]}">'
            f'{plate(cid, c["alt"], lazy=i > 2)}{c["copy"]}</a>')


GRID = '\n'.join(card_html(c, i) for i, c in enumerate(cards))


def world_svg():
    return (f'<svg viewBox="0 0 {land["W"]} {land["H"]}" role="group" aria-label="{H.escape(world_label)}">'
            f'<path class="land" d="{land["d"]}"/>{dots}</svg>')


def photo(slot, brief, cls=''):
    """A photograph if one has been placed for this slot, otherwise a labelled placeholder (FPO)."""
    p = PHOTOS.get(slot)
    if p:
        return (f'<figure class="ph has {cls}"><img src="../photos/{p["file"]}" alt="{H.escape(p.get("alt", brief))}" '
                f'width="{p["w"]}" height="{p["h"]}" {"fetchpriority=\"high\"" if slot == "hero" else "loading=\"lazy\""} decoding="async">'
                f'<figcaption>{H.escape(p["credit"])}</figcaption></figure>')
    return f'<div class="ph fpo {cls}" role="img" aria-label="Placeholder for a photograph: {H.escape(brief)}"><span>Photograph to come</span><small>{H.escape(brief)}</small></div>'


HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>%(title)s</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700&family=Lora&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<meta name="description" content="Explore church maps by city. Find public church listings, compare neighbourhoods using census data and check the sources behind each map.">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('js')</script>
<style>
%(css)s
</style>
</head>
'''

BASE = '''
@font-face{font-family:"DM Sans Fallback";font-weight:400;src:local("Arial"),local("ArialMT"),local("Liberation Sans"),local("Helvetica"),local("Roboto");size-adjust:104.8%;ascent-override:94.7%;descent-override:29.6%;line-gap-override:0%}
@font-face{font-family:"DM Sans Fallback";font-weight:700;src:local("Arial Bold"),local("Arial-BoldMT"),local("Liberation Sans Bold"),local("Helvetica Bold"),local("Roboto Bold");size-adjust:102.3%;ascent-override:97%;descent-override:30.3%;line-gap-override:0%}
@font-face{font-family:"Lora Fallback";src:local("Times New Roman"),local("TimesNewRomanPSMT"),local("Liberation Serif"),local("Times");size-adjust:114.5%;ascent-override:87.9%;descent-override:23.9%;line-gap-override:0%}
:root{
 /* Marine edition 1.2 */
 --marine:#1D426F;--ink:#10263F;--paper:#F7F6EF;--mist:#E4EDF7;--slate:#455C72;--amber:#FFBD58;--white:#fff;
 --t1:#E2F4EC;--t2:#98CBB8;--t3:#409887;--t4:#126960;--t5:#004640;--nodata:#E6E6E1;
 --line:#D5DCE3;--field:#6E8090;
 --display:Lora,"Lora Fallback",Georgia,serif;
 --body:"DM Sans","DM Sans Fallback","Noto Sans TC",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
 --r:6px;
 /* spacing: the guide's 4 8 12 16 24 32 48, plus 64 and 96 proposed for section rhythm */
 --s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;--s9:96px;
 --wrap:1280px;--pad:24px;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/24px var(--body);font-variant-numeric:tabular-nums lining-nums}
img,svg{max-width:100%}
a{color:var(--marine);text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
p{margin:0 0 var(--s4)}
h1,h2,h3{margin:0;font-weight:400}
.wrap{max-width:calc(var(--wrap) + 2*var(--pad));margin-inline:auto;padding-inline:var(--pad)}
.skip{position:absolute;left:8px;top:-60px;z-index:9;background:var(--amber);color:var(--ink);padding:10px 14px;border-radius:var(--r);font-weight:700}
.skip:focus{top:8px}
:focus-visible{outline:3px solid var(--ink);outline-offset:2px;border-radius:2px}
.on-dark :focus-visible{outline-color:var(--amber)}
[hidden]{display:none!important}
.lockup{display:block;height:28px;width:auto}
.site .in{display:flex;align-items:center;justify-content:space-between;gap:var(--s4);min-height:72px}
.site .home{display:flex;align-items:center;min-height:44px}
.site nav{display:flex;gap:var(--s1)}
.site nav a,.menu div a{font:700 16px/22px var(--body);text-decoration:none;padding:11px 12px;border-radius:var(--r);min-height:44px;display:flex;align-items:center}
.menu{display:none;position:relative}
.menu summary{list-style:none;font:700 16px/22px var(--body);min-height:44px;display:flex;align-items:center;padding:0 14px;border:1px solid currentColor;border-radius:var(--r);cursor:pointer}
.menu summary::-webkit-details-marker{display:none}
.menu div{position:absolute;right:0;top:52px;z-index:5;min-width:200px;display:flex;flex-direction:column;padding:8px;background:var(--white);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 8px 24px rgba(16,38,63,.16)}
.menu div a{color:var(--ink)}
.menu div a:hover{background:var(--mist)}
h1{font:400 56px/64px var(--display);letter-spacing:-.01em;max-width:8.6em}
.lead{font:400 18px/29px var(--body)}
/* form controls */
label>span,.lbl{display:block;font:700 14px/21px var(--body);margin-bottom:var(--s1)}
input[type=search],select{font:400 16px/24px var(--body);color:var(--ink);background:var(--white);border:1px solid var(--field);border-radius:var(--r);padding:9px 12px;min-height:44px;width:100%}
select{padding-right:32px}
.btn,.findbtn{font:700 16px/22px var(--body);border:0;border-radius:var(--r);padding:11px 20px;min-height:44px;cursor:pointer;white-space:nowrap;background:var(--marine);color:var(--white)}
.viewtog,#clear{font:700 16px/22px var(--body);color:var(--marine);background:transparent;border:1px solid var(--marine);border-radius:var(--r);padding:10px 16px;min-height:44px;cursor:pointer;white-space:nowrap}
.viewtog:hover,#clear:hover{background:var(--mist)}
#hits{font:700 16px/24px var(--body)}
.none{color:var(--slate)}
/* directory */
.summary strong{display:block;font:700 28px/36px var(--body)}
.summary span{display:block;color:var(--slate)}
.permean{color:var(--slate);font:400 14px/21px var(--body);max-width:88ch}
.gaps,#counts{font:400 16px/24px var(--body)}
.gaps summary,#counts summary,.wbox>summary{font-weight:700;color:var(--marine);cursor:pointer;min-height:44px;display:inline-flex;align-items:center;gap:var(--s2)}
.gaps ul,#counts ul{padding-left:20px;margin:var(--s2) 0}
.gaps li,#counts li{margin:var(--s1) 0}
.gaps p,.gaps ul,#counts p,#counts ul{max-width:88ch}
.card{color:var(--ink);text-decoration:none;border-radius:var(--r)}
.card h2{font:700 22px/28px var(--body)}
.card p{margin:0}
.card .city{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;column-gap:var(--s3);row-gap:0}
.card .count,.card .pop{font:400 14px/21px var(--body);color:var(--slate)}
.card .count{white-space:nowrap}
.card .country{font:400 14px/21px var(--body);color:var(--slate)}
.rate{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:var(--s2);align-items:baseline;font:400 14px/21px var(--body)}
.rate strong{font:400 36px/40px var(--display);letter-spacing:-.01em}
.unit{display:contents}
/* public-buildings-only figures are not comparable, so they are never set as a display numeral */
.card[data-coverage=public] .rate strong{font:700 16px/24px var(--body);letter-spacing:0}
.unit small{grid-column:1 / -1;font:400 14px/21px var(--body);color:var(--slate);margin-top:var(--s1)}
.cov{display:flex;align-items:center;gap:var(--s2);font:700 14px/21px var(--body)}
/* coverage meter: three bars, filled by grade; it never uses red or green */
.cov::before{content:"";flex:none;width:22px;height:12px;--on:var(--marine);--off:#B4C0CC;
 background:linear-gradient(90deg,var(--b1,var(--off)) 0 6px,transparent 6px 8px,var(--b2,var(--off)) 8px 14px,transparent 14px 16px,var(--b3,var(--off)) 16px 22px)}
.cov-broad::before{--b1:var(--on);--b2:var(--on);--b3:var(--on)}
.cov-partial::before{--b1:var(--on);--b2:var(--on)}
.cov-low::before{--b1:var(--on)}
.cov-public::before{background:none;border:2px solid var(--slate);width:12px;border-radius:2px}
.desc{color:var(--slate)}
.go{font:700 16px/22px var(--body);color:var(--marine);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
.card:hover .go{text-decoration-thickness:2px}
.plate{display:block;position:relative;--in:0px}
.plate img{position:absolute;inset:var(--in);width:calc(100% - 2*var(--in));height:calc(100% - 2*var(--in));object-fit:contain}
.grid .card{content-visibility:auto;contain-intrinsic-size:auto 560px}
.grid.compact .card{contain-intrinsic-size:auto 96px}
.card:target{outline:3px solid var(--marine);outline-offset:6px}
/* world map */
.world{margin:0;position:relative}
.world svg{display:block;width:100%;height:auto;touch-action:manipulation;cursor:pointer;overflow:visible}
.world a:focus-visible{outline:none}
.wmode{display:flex;flex-wrap:wrap;gap:var(--s1) var(--s4);align-items:center;border:0;margin:0 0 var(--s2);padding:0;font:400 14px/21px var(--body)}
.wmode legend{float:left;font-weight:700;margin-right:var(--s2);padding:0}
.wmode label{display:flex;align-items:center;gap:6px;min-height:44px;cursor:pointer}
.wmode label>span{display:inline}
.wmode input{width:18px;height:18px;margin:0;accent-color:var(--marine)}
.world figcaption{display:flex;flex-wrap:wrap;justify-content:space-between;gap:var(--s2) var(--s4);font:400 14px/21px var(--body);margin-top:var(--s3)}
.legend{display:flex;flex-wrap:wrap;gap:var(--s1) var(--s4);margin:0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:6px}
.legend .lt{font-weight:700}
.k{display:inline-block;width:12px;height:12px;border-radius:50%;flex:none}
.wpick{position:absolute;z-index:5;background:var(--white);border:1px solid var(--line);border-radius:var(--r);box-shadow:0 6px 20px rgba(16,38,63,.18);padding:6px}
.wpick p{margin:4px 8px 2px;font-size:14px;color:var(--slate)}
.wpick button{display:block;width:100%;min-height:44px;padding:8px 10px;text-align:left;font:700 16px/1.2 var(--body);color:var(--marine);background:none;border:0;border-radius:4px;cursor:pointer}
.wpick button:hover,.wpick button:focus-visible{background:var(--mist)}
.wpick .wx{font-weight:400;color:var(--slate);text-align:center;border-top:1px solid var(--line);border-radius:0}
/* metrics */
.metrics{display:flex;flex-wrap:wrap;gap:var(--s5) var(--s8);margin:0}
.metrics div{display:flex;flex-direction:column-reverse}
.metrics dt{font:400 16px/24px var(--body);color:var(--slate)}
.metrics dd{margin:0;font:400 56px/64px var(--display);letter-spacing:-.01em}
.basis{font:400 14px/21px var(--body);color:var(--slate);max-width:72ch;margin:var(--s4) 0 0}
/* insights */
#insights h2,.trust h2{font:400 40px/48px var(--display);letter-spacing:-.005em}
.stories h3{font:400 30px/38px var(--display)}
.stories h3 a{color:var(--ink);text-decoration:none}
.stories h3 a:hover{text-decoration:underline;text-decoration-thickness:1px}
.eyebrow{font:700 14px/21px var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--slate);margin:0 0 var(--s2)}
.topics a{font:700 16px/22px var(--body)}
/* trust */
.trust ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s5)}
.trust li strong{display:block;font:700 22px/28px var(--body);margin-bottom:var(--s2)}
.trust .meta{font:400 14px/21px var(--body)}
.src{font:400 14px/24px var(--body);color:var(--slate)}
.src a{display:inline-block;min-height:24px}
footer{font:400 14px/21px var(--body)}
.filtering :is(.browse,.wbox,.gaps,#insights,.summary,.permean,.heromap,.notes),.noresults :is(.summary,.permean){display:none}
@media (max-width:767px){
 :root{--pad:16px}
 .site .in{min-height:56px}.lockup{height:24px}.site nav{display:none}.menu{display:block}
 h1{font-size:36px;line-height:43px}
 .lead{font-size:16px;line-height:24px}
 .summary strong{font-size:22px;line-height:28px}
 #insights h2,.trust h2{font-size:30px;line-height:38px}
 .stories h3{font-size:24px;line-height:31px}
 .metrics dd{font-size:40px;line-height:48px}
 .trust ul{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:379px){h1{font-size:32px;line-height:38px}}
@media (prefers-reduced-motion:no-preference){.card .plate{transition:background-color .15s}}
'''

# ------------------------------------------------------------------ direction A
CSS_A = BASE + '''
/* ===== Direction A: Atlas ===== */
.mast{background:var(--marine);color:var(--white);position:relative}
/* the folded sheet: the world map lies on panels taken from the logo's folded map; they run off the right edge */
@media (min-width:1024px){
 .mast{overflow:hidden}
 .heromap{position:relative;isolation:isolate}
 .heromap::before{content:"";position:absolute;z-index:-1;top:-600px;bottom:-600px;left:-24px;width:200vw;pointer-events:none;
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 268px,rgba(16,38,63,.10) 268px 536px)}
}
.site .home{color:var(--white)}
.site nav a{color:var(--white)}
.site nav a:hover{background:rgba(255,255,255,.14)}
.menu summary{color:var(--white)}
.hero{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));column-gap:24px;align-items:center;padding:var(--s5) 0 var(--s7)}
.hero-copy{grid-column:1 / span 5}
.heromap{grid-column:6 / span 7}
.hero h1{margin:0 0 var(--s4)}
.hero .lead{color:var(--mist);max-width:40ch;margin:0 0 var(--s6)}
.tools{display:flex;gap:var(--s3);align-items:end}
.tools .find{flex:1 1 auto;min-width:0}
.tools .find>span{color:var(--white)}
.tools input{min-height:56px;font-size:18px;line-height:29px;border-color:var(--white);padding-inline:var(--s4)}
.tools .findbtn{min-height:56px;background:var(--amber);color:var(--ink);padding-inline:var(--s5)}
.tools .findbtn:hover{background:#FFCB7C}
/* world map on the Marine sheet */
.mast .world .land{fill:#E4EDF7;fill-opacity:.16}
.mast .world circle{fill:var(--amber);stroke:var(--marine);stroke-width:1.5}
.mast .world .d-partial{fill:var(--marine);stroke:var(--amber);stroke-width:2.2}
.mast .world .d-low{fill:var(--marine);stroke:var(--amber);stroke-width:1.2;r:4}
.mast .world .d-public{fill:var(--mist);stroke:var(--marine)}
.mast .world a:hover circle,.mast .world a:focus-visible circle{stroke:var(--white);stroke-width:3;r:8}
.mast .world.byrate circle{fill:var(--amber);stroke:var(--marine);stroke-width:1.2}
.mast .world.byrate .b-0{r:3}.mast .world.byrate .b-1{r:4.5}.mast .world.byrate .b-2{r:6}.mast .world.byrate .b-3{r:7.5}
.mast .world.byrate .d-public{fill:var(--mist);r:4}
.mast .world{display:flex;flex-direction:column}
.mast .world svg{order:1}.mast .world figcaption{order:2}.mast .wmode{order:3;margin:var(--s2) 0 0}
.mast .wmode,.mast .world figcaption{color:var(--mist)}
.mast .wmode input{accent-color:var(--amber)}
.mast .k{background:var(--amber)}
.mast .k.cov-partial{background:transparent;border:2.5px solid var(--amber)}
.mast .k.cov-low{background:transparent;border:1.5px solid var(--amber);width:10px;height:10px}
.mast .k.cov-public{background:var(--mist)}
.mast .k.kb-0{width:6px;height:6px}.mast .k.kb-1{width:9px;height:9px}.mast .k.kb-2{width:12px;height:12px}.mast .k.kb-3{width:15px;height:15px}
/* the map when it sits in its box further down the page (phones and tablets) */
.wbox{margin:var(--s7) 0 0}
.wbox .world{background:var(--marine);color:var(--white);border-radius:var(--r);padding:var(--s4)}
.wbox .world .land{fill:#E4EDF7;fill-opacity:.16}
.wbox .world circle{fill:var(--amber);stroke:var(--marine);stroke-width:1.5;r:7}
.wbox .world .d-partial{fill:var(--marine);stroke:var(--amber);stroke-width:2.6}
.wbox .world .d-low{fill:var(--marine);stroke:var(--amber);stroke-width:1.4;r:6}
.wbox .world .d-public{fill:var(--mist)}
.wbox .wmode,.wbox .world figcaption{color:var(--mist)}
.wbox .wmode input{accent-color:var(--amber)}
.wbox .k{background:var(--amber)}
.wbox .k.cov-partial{background:transparent;border:2.5px solid var(--amber)}
.wbox .k.cov-low{background:transparent;border:1.5px solid var(--amber);width:10px;height:10px}
.wbox .k.cov-public{background:var(--mist)}
/* directory */
.dir{padding-block:var(--s6) 0}
.dirbar{display:flex;justify-content:space-between;align-items:end;gap:var(--s4) var(--s5);flex-wrap:wrap;padding-bottom:var(--s4);border-bottom:2px solid var(--ink)}
.controls{display:flex;gap:var(--s4);align-items:end}
.controls label{min-width:190px}
.status{display:flex;align-items:center;gap:var(--s4);flex-wrap:wrap;margin:var(--s4) 0 0}
.status:has(#hits:empty):has(#clear[hidden]):has(#none[hidden]){display:none}
.status .none{margin:0}
.notes{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);column-gap:24px;align-items:start;margin-top:var(--s3)}
.permean{margin:var(--s3) 0 0}
.gaps{margin:0;justify-self:end}
.gaps[open]{grid-column:1 / -1;justify-self:start}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:24px;row-gap:var(--s8);margin-top:var(--s5)}
.card{display:flex;flex-direction:column}
.card .plate{aspect-ratio:4/3;--in:16px;border-radius:var(--r);margin-bottom:var(--s4)}
.card:hover .plate,.card:focus-visible .plate{background:var(--mist)}
.card .copy{display:flex;flex-direction:column;flex:1 1 auto}
.card .city{order:1;padding-top:var(--s3);border-top:1px solid var(--ink)}
.card .country{order:2}
.card .rate{order:3;margin-top:var(--s3)}
.card .cov{order:4;margin-top:var(--s3)}
.card .pop{order:5;margin-top:var(--s1)}
.card .desc{order:6;margin-top:var(--s3)}
.card .action{order:7;margin-top:auto;padding-top:var(--s3)}
/* compact list: a gazetteer. Same markup; the rate block is flattened into the row's own grid */
.grid.compact{column-gap:var(--s7);row-gap:0;margin-top:var(--s5)}
.grid.compact .card{display:grid;grid-template-columns:60px minmax(0,1fr) auto;column-gap:var(--s3);align-items:center;padding:var(--s3) 0;border-bottom:1px solid var(--line);border-radius:0}
.grid.compact .plate{grid-column:1;grid-row:1 / span 3;aspect-ratio:1;width:60px;--in:0px;margin:0;background:none!important}
.grid.compact .copy,.grid.compact .rate{display:contents}
.grid.compact .desc,.grid.compact .action,.grid.compact .pop,.grid.compact .count{display:none}
.grid.compact .city{grid-column:2;grid-row:1;padding:0;border:0;min-width:0}
.grid.compact h2{font-size:18px;line-height:24px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.grid.compact .country{grid-column:2;grid-row:2}
.grid.compact .cov{grid-column:2;grid-row:3;margin:0;min-width:0}
.grid.compact .rate strong{grid-column:3;grid-row:1 / span 2;align-self:end;justify-self:end;font-size:26px;line-height:30px}
.grid.compact .card[data-coverage=public] .rate strong{font-size:16px;line-height:24px}
.grid.compact .unit{font-size:0;line-height:0}
.grid.compact .unit::before{content:"per 10,000";grid-column:3;grid-row:3;justify-self:end;font:400 14px/21px var(--body);color:var(--slate)}
.grid.compact .unit small{grid-column:2 / span 2;grid-row:4;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* after the directory */
.browse{padding:var(--s7) 0;border-top:1px solid var(--line);margin-top:var(--s7)}
#insights{padding:var(--s8) 0;border-top:2px solid var(--ink)}
#insights>h2{max-width:20ch;margin-bottom:var(--s7)}
.stories{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s7) 24px}
.stories article{display:flex;flex-direction:column}
.stories .plate{aspect-ratio:16/9;background:var(--mist);border-radius:var(--r);--in:16px;margin-bottom:var(--s5)}
.stories h3{margin-bottom:var(--s3)}
.stories p{color:var(--slate);margin:0}
.topichead{font:700 28px/36px var(--body)!important;letter-spacing:0!important;margin:var(--s8) 0 var(--s4)}
.topics{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:24px}
.topics a{display:flex;flex-direction:column;gap:var(--s3);padding-top:var(--s3);border-top:1px solid var(--ink);color:var(--ink);text-decoration:none;min-height:44px}
.topics a .plate{width:72px;aspect-ratio:1}
.topics a span.t{text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px;color:var(--marine)}
.topics a:hover span.t{text-decoration-thickness:2px}
.after{max-width:72ch;margin:var(--s7) 0 0;font:400 18px/29px var(--body)}
.trust{background:var(--mist);padding-block:var(--s8)}
.trust h2{margin-bottom:var(--s6)}
.trust li{border-top:2px solid var(--ink);padding-top:var(--s4)}
.trust .more{max-width:72ch;margin:var(--s6) 0 var(--s3)}
.trust .meta{color:var(--ink);margin:0}
.tail{padding-block:var(--s6) var(--s7)}
.foot{background:var(--ink);color:var(--mist);padding-block:var(--s7)}
.foot .in{display:flex;justify-content:space-between;align-items:center;gap:var(--s5);flex-wrap:wrap}
.foot .lockup{color:var(--white)}
.foot a{color:var(--white)}
.foot footer{margin:0;padding:0;max-width:none}
@media (max-width:1023px){
 .hero{display:block;padding:var(--s5) 0 var(--s6)}
 .heromap{display:none}
 .grid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .grid.compact{column-gap:var(--s5)}
 .stories{grid-template-columns:repeat(2,minmax(0,1fr))}
 .topics{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (min-width:1024px){.wbox{display:none}}
@media (max-width:767px){
 .hero .lead{margin-bottom:var(--s5)}
 .tools{flex-wrap:wrap}
 .tools .find{flex-basis:100%}
 .tools input{min-height:48px;font-size:16px;line-height:24px}
 .tools .findbtn{min-height:48px;flex:1 1 auto}
 .dir{padding-block:var(--s5) var(--s7)}
 .notes{display:block}
 .dirbar{align-items:stretch}
 .controls{width:100%}
 .controls label{flex:1 1 auto;min-width:0}
 .grid,.grid.compact{grid-template-columns:minmax(0,1fr);margin-top:var(--s4)}
 .grid{row-gap:var(--s7)}
 .card .plate{aspect-ratio:16/10}
 /* compact rows on phones: the figure sits beside the name, its unit beside the country, and the coverage line gets the full width */
 .grid.compact h2{white-space:normal}
 .grid.compact .rate strong{grid-row:1;align-self:end;font-size:24px;line-height:24px}
 .grid.compact .card[data-coverage=public] .rate strong{font-size:16px;line-height:24px}
 .grid.compact .unit::before{grid-row:2}
 .grid.compact .cov{grid-column:2 / span 2}
 .stories{grid-template-columns:minmax(0,1fr)}
 #insights{padding:var(--s7) 0}
 #insights>h2{margin-bottom:var(--s6)}
 .topics{grid-template-columns:minmax(0,1fr);gap:0}
 .topics a{flex-direction:row;align-items:center;padding:var(--s3) 0}
 .topics a .plate{width:48px}
 .trust{padding-block:var(--s7)}
 .after{font-size:16px;line-height:24px}
}
@media (max-width:379px){
 .grid.compact .card{grid-template-columns:48px minmax(0,1fr) auto;column-gap:var(--s2)}
 .grid.compact .plate{width:48px}
}
'''

A_BODY = f'''<body class="dir-a">
<a class="skip" href="#cities">Skip to the cities</a>
<div class="mast on-dark">
 <header class="site"><div class="in wrap"><a class="home" href="/">{lockup}</a>
  <nav aria-label="Site">{''.join(f'<a href="{h}">{t}</a>' for h, t in nav_links)}</nav>
  <details class="menu"><summary>Menu</summary><div>{''.join(f'<a href="{h}">{t}</a>' for h, t in nav_links)}</div></details></div></header>
 <div class="wrap"><div class="hero">
  <div class="hero-copy">
   <h1>{h1}</h1>
   <p class="lead">{lead}</p>
   <div class="tools" id="tools">
    <label class="find"><span>Find a city or country</span><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="e.g. Lagos or Brazil"></label>
    <button type="button" class="findbtn" id="findbtn">Find a city</button>
   </div>
  </div>
  <div class="heromap" id="heromap"></div>
 </div></div>
</div>
<main>
 <div class="dir wrap">
  <div class="dirbar">
   <div class="summary" id="cities"><strong>{sum_strong}</strong><span>{sum_span}</span></div>
   <div class="controls">
    <label><span>Coverage</span><select id="cov">{cov_opts}</select></label>
    <button type="button" class="viewtog" id="viewtog" aria-pressed="false">Compact list</button>
   </div>
  </div>
  <div class="status"><span id="hits" role="status"></span><button id="clear" hidden>Clear filters</button><p class="none" id="none" hidden>{none_msg}</p></div>
  <div class="notes"><p class="permean">{permean}</p>
  <details class="gaps" id="gaps"><summary>{gaps_summary}</summary>{gaps_body}</details></div>
  <div class="grid">
{GRID}
  </div>
  <details class="wbox" id="wbox" open><summary>{wbox_summary}</summary>
   <figure class="world on-dark" id="world">{wmode}{world_svg()}<figcaption>{legend}</figcaption></figure>
  </details>
  <div class="browse">
   <dl class="metrics">{''.join(f'<div><dt>{dt}</dt><dd>{dd}</dd></div>' for dt, dd in metrics)}</dl>
   <p class="basis">{basis}</p>
  </div>
  <section id="insights" aria-labelledby="insight-title">
   <h2 id="insight-title">{ins_h2[0]}</h2>
   <div class="stories">{''.join(f'<article>{plate(city_of(s["href"]), "", cls="plate")}<p class="eyebrow">{STORY_EYEBROW.get(s["href"], "")}</p><h3><a href="{s["href"]}">{s["title"]}</a></h3><p>{s["p"]}</p></article>' for s in stories)}</div>
   <h2 class="topichead">{ins_h2[1]}</h2>
   <nav class="topics" aria-label="Research topics">{''.join(f'<a href="{h}">{plate(city_of(h), "", small=True)}<span class="t">{t}</span></a>' for h, t in topics)}</nav>
   <p class="after">{ins_p}</p>
  </section>
 </div>
 <section class="trust" aria-labelledby="trust-h"><div class="wrap">
  <h2 id="trust-h">{trust_h2}</h2>
  <ul>{''.join(f'<li>{x}</li>' for x in trust_li)}</ul>
  <p class="more">{trust_p}</p>
  <p class="meta">{trust_meta}</p>
 </div></section>
 <div class="tail wrap">
  <details id="counts"><summary>{counts_summary}</summary>{counts_body}</details>
  {''.join(src_lines)}
 </div>
</main>
<div class="foot on-dark"><div class="in wrap">{lockup}<footer>{footer}</footer></div></div>
<script>
(function(){{var mq=matchMedia('(min-width:1024px)'),w=document.getElementById('world'),slot=document.getElementById('heromap'),box=document.getElementById('wbox');
function place(){{if(mq.matches){{slot.appendChild(w)}}else{{box.appendChild(w)}}}}place();mq.addEventListener('change',place)}})();
</script>
<script>{script}</script>
</body></html>
'''

# ------------------------------------------------------------------ direction B
CSS_B = BASE + '''
/* ===== Direction B: Neighbourhood ===== */
body{background:var(--white)}
.site{background:var(--white)}
.site .home{color:var(--marine)}
.site nav a{color:var(--ink)}
.site nav a:hover{background:var(--mist)}
.menu summary{color:var(--ink);border-color:var(--field)}
/* photographs and their placeholders */
.ph{position:relative;margin:0;overflow:hidden;background:var(--marine);border-radius:var(--r)}
.ph img{display:block;width:100%;height:100%;object-fit:cover}
.ph figcaption{position:absolute;right:0;bottom:0;font:400 12px/16px var(--body);color:var(--white);background:rgba(16,38,63,.72);padding:3px 8px;border-top-left-radius:var(--r)}
.ph.fpo{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:var(--s1);padding:var(--s4);text-align:center;color:var(--mist);
 background:repeating-linear-gradient(135deg,#1D426F 0 14px,#234b7c 14px 28px)}
.ph.fpo span{font:700 14px/21px var(--body)}
.ph.fpo small{font:400 14px/21px var(--body);max-width:36ch}
.hero{position:relative;color:var(--white);isolation:isolate}
.hero .ph{position:absolute;inset:0;border-radius:0;z-index:-2}
.hero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(16,38,63,.92) 0%,rgba(16,38,63,.80) 42%,rgba(16,38,63,.25) 78%,rgba(16,38,63,.10) 100%)}
.hero .ph.fpo{align-items:flex-end;justify-content:center;padding-right:6%;text-align:right}
.hero .ph.fpo small{max-width:30ch}
.hero-in{padding:112px 0 calc(112px + var(--s7));max-width:620px}
.hero h1{margin:0 0 var(--s4)}
.hero .lead{color:var(--white);max-width:44ch;margin:0}
.toolsband{margin-top:calc(-1 * var(--s8));position:relative;z-index:2}
.tools{display:grid;grid-template-columns:minmax(0,1fr) 220px auto auto;gap:var(--s4);align-items:end;background:var(--white);border-radius:var(--r);padding:var(--s5);box-shadow:0 2px 0 var(--ink),0 0 0 1px var(--ink)}
.tools input{min-height:52px;font-size:18px;line-height:29px}
.tools select,.tools .findbtn,.tools .viewtog{min-height:52px}
.tools .findbtn{background:var(--marine);color:var(--white)}
.tools .findbtn:hover{background:var(--ink)}
/* directory */
.dir{padding-block:var(--s7) var(--s8)}
.status{display:flex;align-items:center;gap:var(--s4);flex-wrap:wrap;margin:0 0 var(--s4)}
.status:has(#hits:empty):has(#clear[hidden]):has(#none[hidden]){display:none}
.status .none{margin:0}
.dirhead{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:var(--s4) 24px;align-items:start}
.permean{margin:var(--s2) 0 0}
.gaps{margin:var(--s3) 0 0}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;margin-top:var(--s6)}
.card{display:grid;grid-template-columns:184px minmax(0,1fr);gap:var(--s5);background:var(--paper);padding:var(--s5);border-radius:var(--r)}
.card:hover,.card:focus-visible{background:var(--mist)}
.card .plate{aspect-ratio:1;background:var(--white);border-radius:var(--r);--in:12px;align-self:start}
.card .copy{display:flex;flex-direction:column;min-width:0}
.card .city{order:1}
.card .country{order:2}
.card .rate{order:3;margin-top:var(--s2)}
.card .cov{order:4;margin-top:var(--s2)}
.card .pop{order:5;margin-top:var(--s1)}
.card .desc{order:6;margin-top:var(--s3)}
.card .action{order:7;margin-top:auto;padding-top:var(--s3)}
.grid.compact{grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s2)}
.grid.compact .card{grid-template-columns:56px minmax(0,1fr) auto;column-gap:var(--s3);row-gap:0;align-items:center;padding:var(--s3) var(--s4)}
.grid.compact .plate{grid-column:1;grid-row:1 / span 3;width:56px;--in:4px}
.grid.compact .copy,.grid.compact .rate{display:contents}
.grid.compact .desc,.grid.compact .action,.grid.compact .pop,.grid.compact .count{display:none}
.grid.compact .city{grid-column:2;grid-row:1;min-width:0}
.grid.compact h2{font-size:18px;line-height:24px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.grid.compact .country{grid-column:2;grid-row:2}
.grid.compact .cov{grid-column:2;grid-row:3;margin:0;min-width:0}
.grid.compact .rate strong{grid-column:3;grid-row:1 / span 2;align-self:end;justify-self:end;font-size:26px;line-height:30px}
.grid.compact .unit{font-size:0;line-height:0}
.grid.compact .unit::before{content:"per 10,000";grid-column:3;grid-row:3;justify-self:end;font:400 14px/21px var(--body);color:var(--slate)}
.grid.compact .unit small{grid-column:2 / span 2;grid-row:4;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* world map box */
.wbox{margin:var(--s7) 0 0}
.wbox .world{background:var(--paper);border-radius:var(--r);padding:var(--s5)}
.world .land{fill:#C9D3DC}
.world circle{fill:var(--marine);stroke:var(--paper);stroke-width:1.5}
.world .d-partial{fill:var(--paper);stroke:var(--marine);stroke-width:2.2}
.world .d-low{fill:var(--paper);stroke:var(--marine);stroke-width:1.2;r:4}
.world .d-public{fill:var(--slate)}
.world a:hover circle,.world a:focus-visible circle{stroke:var(--ink);stroke-width:3;r:8}
.world.byrate circle{fill:var(--marine);stroke:var(--paper);stroke-width:1.2}
.world.byrate .b-0{r:3}.world.byrate .b-1{r:4.5}.world.byrate .b-2{r:6}.world.byrate .b-3{r:7.5}
.world.byrate .d-public{fill:var(--slate);r:4}
.k{background:var(--marine)}
.k.cov-partial{background:transparent;border:2.5px solid var(--marine)}
.k.cov-low{background:transparent;border:1.5px solid var(--marine);width:10px;height:10px}
.k.cov-public{background:var(--slate)}
.k.kb-0{width:6px;height:6px}.k.kb-1{width:9px;height:9px}.k.kb-2{width:12px;height:12px}.k.kb-3{width:15px;height:15px}
.world figcaption,.wmode{color:var(--ink)}
.browse{padding:var(--s7) 0 0}
/* insights: the stories carry the photographs */
.band{background:var(--mist);padding-block:var(--s8)}
#insights>h2{max-width:20ch;margin-bottom:var(--s7)}
.stories{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s7) 24px}
.stories article{display:flex;flex-direction:column}
.stories .ph{aspect-ratio:3/2;margin-bottom:var(--s5)}
.stories h3{margin-bottom:var(--s3)}
.stories p{color:var(--ink);margin:0}
.topichead{font:700 28px/36px var(--body)!important;letter-spacing:0!important;margin:var(--s8) 0 var(--s4)}
.topics{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:24px}
.topics a{display:flex;flex-direction:column;gap:var(--s3);color:var(--ink);text-decoration:none}
.topics a .ph{aspect-ratio:4/5}
.topics a span.t{text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px;color:var(--marine)}
.topics a:hover span.t{text-decoration-thickness:2px}
.after{max-width:72ch;margin:var(--s7) 0 0;font:400 18px/29px var(--body)}
.trust{background:var(--marine);color:var(--white);padding-block:var(--s8)}
.trust h2{margin-bottom:var(--s6)}
.trust li{border-top:2px solid var(--amber);padding-top:var(--s4);color:var(--mist)}
.trust li strong{color:var(--white)}
.trust .more{max-width:72ch;margin:var(--s6) 0 var(--s3);color:var(--mist)}
.trust .meta{color:var(--mist);margin:0}
.trust a{color:var(--white)}
.tail{padding-block:var(--s6) var(--s7)}
.foot{background:var(--paper);color:var(--ink);padding-block:var(--s7);border-top:1px solid var(--line)}
.foot .in{display:flex;justify-content:space-between;align-items:center;gap:var(--s5);flex-wrap:wrap}
.foot .lockup{color:var(--marine)}
.foot footer{margin:0;padding:0;max-width:none}
@media (max-width:1023px){
 .hero .ph.fpo small{display:none}
 .hero .ph.fpo{justify-content:flex-start;padding-top:var(--s3)}
 .hero-in{padding:var(--s8) 0 calc(var(--s8) + var(--s6))}
 .tools{grid-template-columns:minmax(0,1fr) auto}
 .tools .find{grid-column:1 / -1}
 .dirhead{grid-template-columns:minmax(0,1fr)}
 .grid{grid-template-columns:minmax(0,1fr)}
 .grid.compact{grid-template-columns:repeat(2,minmax(0,1fr))}
 .stories{grid-template-columns:repeat(2,minmax(0,1fr))}
 .topics{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media (max-width:767px){
 .hero::after{background:linear-gradient(180deg,rgba(16,38,63,.55) 0%,rgba(16,38,63,.86) 55%,rgba(16,38,63,.94) 100%)}
 .hero .ph.fpo{align-items:center;justify-content:flex-start;padding:var(--s3) var(--s4);text-align:center}
 .hero-in{padding:48px 0 calc(var(--s7) + var(--s5))}
 .toolsband{margin-top:calc(-1 * var(--s7))}
 .tools{grid-template-columns:minmax(0,1fr) auto;padding:var(--s4);gap:var(--s3)}
 .tools .find{grid-column:1 / -1;grid-row:1}
 .tools .findbtn{grid-column:1 / -1;grid-row:2}
 .tools label:not(.find){grid-column:1;grid-row:3}
 .tools .viewtog{grid-column:2;grid-row:3}
 .tools input,.tools select,.tools .findbtn,.tools .viewtog{min-height:48px;font-size:16px;line-height:24px}
 .dir{padding-block:var(--s5) var(--s7)}
 .grid,.grid.compact{grid-template-columns:minmax(0,1fr)}
 .grid{gap:var(--s4);margin-top:var(--s5)}
 .card{grid-template-columns:96px minmax(0,1fr);gap:var(--s4);padding:var(--s4)}
 .card .plate{--in:8px}
 .grid.compact .card{grid-template-columns:44px minmax(0,1fr) auto;column-gap:var(--s2);padding:var(--s3)}
 .grid.compact .plate{width:44px;--in:2px}
 .grid.compact h2{font-size:16px}
 /* compact rows on phones: the figure sits beside the name, its unit beside the country, and the coverage line gets the full width */
 .grid.compact h2{white-space:normal}
 .grid.compact .rate strong{grid-row:1;align-self:end;font-size:24px;line-height:24px}
 .grid.compact .card[data-coverage=public] .rate strong{font-size:16px;line-height:24px}
 .grid.compact .unit::before{grid-row:2}
 .grid.compact .cov{grid-column:2 / span 2}
 .band{padding-block:var(--s7)}
 #insights>h2{margin-bottom:var(--s6)}
 .stories{grid-template-columns:minmax(0,1fr)}
 .topics{grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--s4)}
 .topics a .ph{aspect-ratio:1}
 .trust{padding-block:var(--s7)}
 .after{font-size:16px;line-height:24px}
}
'''

PHOTO_BRIEF = {
    'hero': 'A city street in daylight with a church among ordinary buildings, seen from the pavement. No recognisable faces.',
    '/london/facts/': 'London: a church seen along a busy street.',
    '/hk/district/': 'Hong Kong: a church between residential towers.',
    '/nyc/borough/': 'New York: a neighbourhood church on a street corner.',
    '/toronto/': 'Toronto street with a church',
    '/seoul/': 'Seoul: a church seen from a walking route',
    '/johannesburg/': 'Johannesburg: a church in a residential street',
    '/dublin/': 'Dublin: church buildings of different traditions',
    '/london/': 'London: new homes beside an older church',
}

B_BODY = f'''<body class="dir-b">
<a class="skip" href="#cities">Skip to the cities</a>
<header class="site"><div class="in wrap"><a class="home" href="/">{lockup}</a>
 <nav aria-label="Site">{''.join(f'<a href="{h}">{t}</a>' for h, t in nav_links)}</nav>
 <details class="menu"><summary>Menu</summary><div>{''.join(f'<a href="{h}">{t}</a>' for h, t in nav_links)}</div></details></div></header>
<main>
 <div class="hero on-dark">{photo('hero', PHOTO_BRIEF['hero'])}
  <div class="wrap"><div class="hero-in">
   <h1>{h1}</h1>
   <p class="lead">{lead}</p>
  </div></div>
 </div>
 <div class="toolsband wrap">
  <div class="tools" id="tools">
   <label class="find"><span>Find a city or country</span><input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="e.g. Lagos or Brazil"></label>
   <label><span>Coverage</span><select id="cov">{cov_opts}</select></label>
   <button type="button" class="findbtn" id="findbtn">Find a city</button>
   <button type="button" class="viewtog" id="viewtog" aria-pressed="false">Compact list</button>
  </div>
 </div>
 <div class="dir wrap">
  <div class="status"><span id="hits" role="status"></span><button id="clear" hidden>Clear filters</button><p class="none" id="none" hidden>{none_msg}</p></div>
  <div class="dirhead">
   <div class="summary" id="cities"><strong>{sum_strong}</strong><span>{sum_span}</span></div>
   <div><p class="permean">{permean}</p>
   <details class="gaps" id="gaps"><summary>{gaps_summary}</summary>{gaps_body}</details></div>
  </div>
  <div class="grid">
{GRID}
  </div>
  <details class="wbox" id="wbox" open><summary>{wbox_summary}</summary>
   <figure class="world" id="world">{wmode}{world_svg()}<figcaption>{legend}</figcaption></figure>
  </details>
  <div class="browse">
   <dl class="metrics">{''.join(f'<div><dt>{dt}</dt><dd>{dd}</dd></div>' for dt, dd in metrics)}</dl>
   <p class="basis">{basis}</p>
  </div>
 </div>
 <div class="band"><section id="insights" class="wrap" aria-labelledby="insight-title">
  <h2 id="insight-title">{ins_h2[0]}</h2>
  <div class="stories">{''.join(f'<article>{photo(s["href"], PHOTO_BRIEF.get(s["href"], ""))}<p class="eyebrow">{STORY_EYEBROW.get(s["href"], "")}</p><h3><a href="{s["href"]}">{s["title"]}</a></h3><p>{s["p"]}</p></article>' for s in stories)}</div>
  <h2 class="topichead">{ins_h2[1]}</h2>
  <nav class="topics" aria-label="Research topics">{''.join(f'<a href="{h}">{photo(h, PHOTO_BRIEF.get(h, ""))}<span class="t">{t}</span></a>' for h, t in topics)}</nav>
  <p class="after">{ins_p}</p>
 </section></div>
 <section class="trust on-dark" aria-labelledby="trust-h"><div class="wrap">
  <h2 id="trust-h">{trust_h2}</h2>
  <ul>{''.join(f'<li>{x}</li>' for x in trust_li)}</ul>
  <p class="more">{trust_p}</p>
  <p class="meta">{trust_meta}</p>
 </div></section>
 <div class="tail wrap">
  <details id="counts"><summary>{counts_summary}</summary>{counts_body}</details>
  {''.join(src_lines)}
 </div>
</main>
<div class="foot"><div class="in wrap">{lockup}<footer>{footer}</footer></div></div>
<script>{script}</script>
</body></html>
'''

for d, title, css, body in (('a', 'ChurchMaps home, direction A: Atlas (mock-up)', CSS_A, A_BODY),
                            ('b', 'ChurchMaps home, direction B: Neighbourhood (mock-up)', CSS_B, B_BODY)):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
    page = HEAD % dict(title=title, css=css) + body
    open(os.path.join(OUT, d, 'index.html'), 'w', encoding='utf-8').write(page)
    print(d, len(page), 'bytes;', len(cards), 'cards;', len(stories), 'stories;', len(topics), 'topics')
