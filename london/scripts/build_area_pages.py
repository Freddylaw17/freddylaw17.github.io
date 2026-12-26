#!/usr/bin/env python3
"""Build static, crawlable borough pages: borough/<slug>/index.html and borough/index.html.

Every figure is worked out the same way as the map's borough card (index.html, borCard and
bval), from the committed data:
- data/wards.json: residents (pop, Census 2021), share Christian (chr, chr01), confirmed church
  buildings (chc), Church Presence Gap Index (worked out from P1, P2, P3b and P4 with equal
  weights, as the map does by default, and ranked across the 684 wards). Borough shares and the
  index are ward figures averaged, weighted by residents; chc is summed.
- data/churches.json: the church points whose borough field is this borough (the map's
  "List the N church points in ..." button).

Run:  python3 scripts/build_area_pages.py          (writes the pages)
      python3 scripts/build_area_pages.py --check  (fails if the pages are out of date)
Standard library only; output is deterministic.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://churchmaps.org/london/"
FORM = ("https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/"
        "viewform?usp=pp_url&entry.548406283=London+%E5%80%AB%E6%95%A6")
# The site's analytics rule (tools/analytics.py in this repository; /privacy/): the tags load only if the visitor has
# not switched analytics off and the browser does not send Global Privacy Control.
GT = "<!-- Google tag --><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}(function(){try{if(localStorage.getItem('cm-analytics')==='off'||navigator.globalPrivacyControl===true)return}catch(e){}var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-SY36GE11P8';document.head.appendChild(s);gtag('js',new Date());gtag('config','G-SY36GE11P8',{allow_google_signals:false,allow_ad_personalization_signals:false})})();</script>"
CF = '<script>(function(){try{if(localStorage.getItem(\'cm-analytics\')===\'off\'||navigator.globalPrivacyControl===true)return}catch(e){}var s=document.createElement(\'script\');s.defer=true;s.src=\'https://static.cloudflareinsights.com/beacon.min.js\';s.setAttribute(\'data-cf-beacon\',\'{"token": "8e891e6416bf46d38b02eb0858897c32"}\');(document.body||document.head).appendChild(s)})();</script>'
e = html.escape
PERSON = {"@type": "Person", "@id": "https://churchmaps.org/about/#freddy-law", "name": "Freddy Law",
          "url": "https://linktr.ee/freddylaw"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def num(x, d=0):
    return f"{x:,.{d}f}"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def wavg(ws, k):
    s = p = 0
    for w in ws:
        if w.get(k) is not None and w["pop"] > 0:
            s += w[k] * w["pop"]
            p += w["pop"]
    return s / p if p else None


CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.6 Inter,-apple-system,"Segoe UI",sans-serif;color:#17192a;background:#f7f7fb}
main{max-width:860px;margin:0 auto;padding:20px 16px 48px}a{color:#3b2a8f}nav.crumbs{font-size:14px;color:#5d6278}
h1{font-size:28px;line-height:1.25;margin:8px 0 4px}h2{font-size:20px;margin:28px 0 8px}h3{font-size:16px;margin:18px 0 4px}.lead{font-size:18px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}.kpi div{background:#fff;border:1px solid #d9dce6;border-radius:12px;padding:10px 12px}
.kpi b{display:block;font-size:24px}.kpi span{font-size:13px;color:#5d6278}.btn{display:inline-block;background:#3b2a8f;color:#fff;text-decoration:none;border-radius:999px;padding:10px 18px;font-weight:600;margin:6px 8px 6px 0}
.btn.alt{background:#fff;color:#3b2a8f;border:1px solid #3b2a8f}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #e5e8f0;vertical-align:top}th{background:#eef0f4}
.note{font-size:14px;color:#5d6278}footer{margin-top:32px;font-size:14px;color:#5d6278}.tw{overflow-x:auto}.toc{font-size:15px;padding-left:22px}.toc li{margin:2px 0}blockquote.quote{overflow-wrap:anywhere;margin:8px 0;padding:10px 14px;background:#fff;border-left:4px solid #3b2a8f}"""


def page(title, desc, url, body, ld):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GT}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/london.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><main>
{body}
<footer>Data: <a href="{BASE}">London church map</a> (ODbL) · <a href="{BASE}data/churches.csv">download churches CSV</a> ·
<a href="{BASE}data/wards.csv">wards CSV</a> · <a href="{FORM}" target="_blank" rel="noopener">Report a correction</a> ·
Made by <a href="https://linktr.ee/freddylaw">Freddy Law</a></footer>
</main>{CF}</body></html>
"""


def build():
    W = json.loads((ROOT / "data/wards.json").read_text(encoding="utf-8"))
    C = json.loads((ROOT / "data/churches.json").read_text(encoding="utf-8"))
    # the map's default index (calcIdx): equal weights, cm='b', unsmoothed; ward rank by that value
    for w in W:
        w["widx"] = (w["P1"] + w["P2"] + w["P3b"] + w["P4"]) / 4
    for i, w in enumerate(sorted(W, key=lambda w: -w["widx"])):
        w["wrk"] = i + 1
    B = {}
    for b in sorted({w["b"] for w in W}):
        ws = [w for w in W if w["b"] == b]
        pop = sum(w["pop"] for w in ws)
        ch = sorted([c for c in C if c.get("borough") == b], key=lambda c: c["name"].lower())
        B[b] = dict(ws=ws, pop=pop, ch=ch, pts=len(ch), per10k=len(ch) / pop * 1e4,
                    chc=sum(w["chc"] or 0 for w in ws), chr=wavg(ws, "chr"), chr01=wavg(ws, "chr01"),
                    idx=wavg(ws, "widx"))
    by_idx = sorted(B, key=lambda b: -B[b]["idx"])  # rank 1 = biggest gap, as the map's borough view
    by_den = sorted(B, key=lambda b: B[b]["per10k"])  # rank 1 = fewest church points per 10,000
    for b in B:
        B[b]["rk_idx"] = by_idx.index(b) + 1
        B[b]["rk_den"] = by_den.index(b) + 1
    nb = len(B)
    out = {}
    import findings_page
    PROF = findings_page.profiles(e, BASE)
    for b, v in B.items():
        s = slug(b)
        url = f"{BASE}borough/{s}/"
        rd = v["rk_den"]
        den_txt = ("the fewest of" if rd == 1 else "the most of" if rd == nb else
                   f"the {ordinal(rd)} fewest of" if rd <= nb // 2 else f"the {ordinal(nb + 1 - rd)} most of")
        fact = (f"{b} has {num(v['pts'])} churches on the map and {num(v['pop'])} residents (Census 2021): "
                f"{v['per10k']:.1f} churches per 10,000 people, {den_txt} London's {nb} boroughs. "
                f"{v['chr']:.0f}% of residents said they were Christian in 2021, down from {v['chr01']:.0f}% in 2001. "
                f"On the Church Presence Gap Index it ranks {ordinal(v['rk_idx'])} of {nb} (1 = biggest gap).")
        title = f"Churches in {b}, London: {num(v['pts'])} churches, {len(v['ws'])} wards | ChurchMaps"
        top = sorted(v["ws"], key=lambda w: -w["widx"])[:5]
        tops = "".join(f"<li><a href=\"{BASE}#w{w['c']}\">{e(w['n'])}</a>: index {w['widx']:.1f}, "
                       f"rank {w['wrk']} of 684</li>" for w in top)
        trs = "".join(
            f"<tr><td><a href=\"{BASE}#c{quote(c['n'])}\">{e(c['name'])}</a></td><td>{e(c.get('denom_group') or '')}</td>"
            f"<td>{e(c.get('postcode') or '')}</td></tr>" for c in v["ch"])
        body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">London</a> › <a href="{BASE}borough/">Boroughs</a> › {e(b)}</nav>
<h1>Churches in {e(b)}</h1>
<p class="lead">{e(fact)}</p>
<div class="kpi"><div><b>{num(v['pts'])}</b><span>churches on the map</span></div>
<div><b>{v['per10k']:.1f}</b><span>per 10,000 people · rank {rd} of {nb} (1 = fewest)</span></div>
<div><b>{num(v['pop'])}</b><span>residents, Census 2021 · {len(v['ws'])} wards</span></div>
<div><b>{num(v['chc'])}</b><span>confirmed church buildings · {v['chc'] / v['pop'] * 1e4:.1f} per 10,000</span></div>
<div><b>{v['chr']:.0f}%</b><span>Christian in 2021 (2001: {v['chr01']:.0f}%)</span></div>
<div><b>{v['idx']:.1f}</b><span>Church Presence Gap Index · {ordinal(v['rk_idx'])} of {nb}</span></div></div>
<p class="note">The Church Presence Gap Index (0–100) combines four ward measures: residents who are not Christian,
deprivation, people per nearby church and population growth. Borough figures are ward figures averaged, weighted by residents.
Method: <a href="https://github.com/Freddylaw17/london">github.com/Freddylaw17/london</a>.</p>
<h2>Wards in {e(b)} with the biggest gaps</h2>
<ol>{tops}</ol>
{PROF[b][0]}
<p><a class="btn" href="{BASE}">Open the map</a><a class="btn alt" href="{BASE}borough/">All {nb} boroughs</a></p>
<h2>Churches in {e(b)} ({num(v['pts'])})</h2>
<p class="note">Each church is listed in the borough given in the data, as in the map's borough list. Names link to the church on the map.</p>
<div class="tw"><table><tr><th>Church</th><th>Tradition</th><th>Postcode</th></tr>{trs}</table></div>"""
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "url": url, "name": title, "description": fact, "inLanguage": "en", "dateModified": iso(updated()),
             "isPartOf": {"@type": "WebSite", "name": "ChurchMaps", "url": "https://churchmaps.org/"},
             "about": {"@type": "AdministrativeArea", "name": f"{b}, London"},
             "author": {"@type": "Person", "name": "Freddy Law", "url": "https://linktr.ee/freddylaw"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "ChurchMaps", "item": "https://churchmaps.org/"},
                {"@type": "ListItem", "position": 2, "name": "London", "item": BASE},
                {"@type": "ListItem", "position": 3, "name": "Boroughs", "item": f"{BASE}borough/"},
                {"@type": "ListItem", "position": 4, "name": b, "item": url}]}]}
        ld["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in PROF[b][1]]})
        out[f"borough/{s}/index.html"] = page(title, short(fact), url, body, ld)

    lo, hi = by_den[0], by_den[-1]
    g1 = by_idx[0]
    fact = (f"Of London's {nb} boroughs, {lo} has the fewest churches per 10,000 people ({B[lo]['per10k']:.1f}) "
            f"and {hi} the most ({B[hi]['per10k']:.1f}). {g1} ranks first on the Church Presence Gap Index. "
            f"The map shows {num(len(C))} churches across {len(W)} wards.")
    trs = "".join(
        f"<tr><td>{B[b]['rk_den']}</td><td><a href=\"{slug(b)}/\">{e(b)}</a></td><td>{num(B[b]['pts'])}</td>"
        f"<td>{num(B[b]['pop'])}</td><td>{B[b]['per10k']:.1f}</td><td>{B[b]['chr']:.0f}%</td>"
        f"<td>{B[b]['idx']:.1f} ({B[b]['rk_idx']})</td></tr>" for b in by_den)
    url = f"{BASE}borough/"
    title = f"Churches in London's {nb} boroughs, ranked | ChurchMaps"
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">London</a> › Boroughs</nav>
<h1>Churches in London's {nb} boroughs</h1>
<p class="lead">{e(fact)}</p>
<p class="note">Ranked by churches per 10,000 people, fewest first: churches on the map ÷ Census 2021 residents × 10,000.
Christian share and the Gap Index are ward figures averaged, weighted by residents; the Gap Index rank (1 = biggest gap) is in brackets.</p>
<div class="tw"><table><tr><th>Rank</th><th>Borough</th><th>Churches</th><th>Residents 2021</th><th>Per 10,000</th><th>Christian 2021</th><th>Gap Index (rank)</th></tr>{trs}</table></div>
<p><a class="btn" href="{BASE}">Open the map</a><a class="btn alt" href="{BASE}facts/">Key facts</a></p>
<p class="note">Sources and method: <a href="https://github.com/Freddylaw17/london">github.com/Freddylaw17/london</a>.</p>"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": fact,
          "inLanguage": "en", "dateModified": iso(updated()), "isPartOf": {"@type": "WebSite", "name": "ChurchMaps", "url": "https://churchmaps.org/"}}
    out["borough/index.html"] = page(title, short(fact), url, body, ld)
    out["facts/index.html"] = facts(B, W, C, by_den, by_idx)
    out["insights/boroughs/index.html"] = insight_boroughs(B, W, C)
    out["insights/languages/index.html"] = insight_languages(C)
    out["findings/index.html"] = findings_page.build(page, e, BASE, iso(updated()))
    return out


def updated():
    """The data date the map itself states (data/about.json: 'Updated 1 December 2026.')."""
    t = json.loads((ROOT / "data/about.json").read_text(encoding="utf-8"))["about"]
    d = re.search(r"Updated (\d{1,2} \w+ \d{4})", t).group(1)
    return d


def facts(B, W, C, by_den, by_idx):
    """Key facts as question and answer pairs, every number computed from the data."""
    nb, pop = len(B), sum(w["pop"] for w in W)
    chr21 = sum(w["chr"] * w["pop"] for w in W) / pop
    chr01 = sum(w["chr01"] * w["pop"] for w in W) / pop
    AT = json.loads((ROOT / "data/attendance_reported.json").read_text(encoding="utf-8"))
    rep = sum(1 for v in AT.values() if v["t"] == "Reported")
    tw = max(W, key=lambda w: w["widx"])
    lo = by_den[:3]
    hi, hi2 = by_den[-1], by_den[-2]
    big = sorted(B, key=lambda b: -B[b]["pts"])[:3]
    g = by_idx[:3]
    venues = sum(w["chc"] for w in W)   # confirmed worship locations: the basis of the home-page card rate
    r_all, r_ven = len(C) / pop * 1e4, venues / pop * 1e4
    nochc = sum(1 for w in W if not w["chc"])
    nochc_unc = sum(1 for w in W if not w["chc"] and w["ch"])
    upd = updated()
    f1 = lambda b: f"{B[b]['per10k']:.1f}"
    qa = [
        ("How many churches are there in London?",
         f"The London church map lists {num(len(C))} churches across London's {nb} boroughs and {len(W)} wards "
         f"(data updated {upd}). They meet at {num(venues)} confirmed worship locations. The difference is mostly "
         f"churches that share a building, meet in a hired hall or a home, or whose meeting place could not be confirmed."),
        ("How many churches per 10,000 residents does London have?",
         f"{r_all:.2f} on all {num(len(C))} listed churches, or {r_ven:.2f} on the {num(venues)} confirmed worship "
         f"locations (the figure on the ChurchMaps home page). Both use the Census 2021 population of {num(pop)}. "
         f"The borough figures on this page use all listed churches."),
        ("Which London borough has the fewest churches per person?",
         f"{lo[0]}: {B[lo[0]]['pts']} churches for {num(B[lo[0]]['pop'])} residents, {f1(lo[0])} per 10,000 people. "
         f"Next are {lo[1]} ({f1(lo[1])}) and {lo[2]} ({f1(lo[2])})."),
        ("Which London borough has the most churches per person?",
         f"The {hi}, with {f1(hi)} per 10,000 people, because few people live there. "
         f"Of the other {nb - 1} boroughs, {hi2} has the most ({f1(hi2)} per 10,000)."),
        ("Which London borough has the most churches?",
         f"{big[0]} ({B[big[0]]['pts']}), then {big[1]} ({B[big[1]]['pts']}) and {big[2]} ({B[big[2]]['pts']})."),
        ("How many people are there for each church in London?",
         f"About {num(round(pop / len(C), -1))}: {num(pop)} residents (Census 2021) and {num(len(C))} listed churches. "
         f"Counting only the {num(venues)} confirmed worship locations, about {num(round(pop / venues, -1))}."),
        ("What share of Londoners are Christian?",
         f"{chr21:.1f}% said they were Christian in the 2021 Census, down from about {chr01:.0f}% in 2001 "
         f"(2001 figures re-estimated for today's ward boundaries)."),
        ("Where in London is the biggest gap between people and churches?",
         f"On the Church Presence Gap Index, {g[0]} ranks first of the {nb} boroughs, then {g[1]} and {g[2]}. "
         f"The ward with the highest index is {tw['n']} in {tw['b']} ({tw['widx']:.1f} out of 100)."),
        ("What is the Church Presence Gap Index?",
         f"A score from 0 to 100 for each of London's {len(W)} wards that combines four measures with equal weight: "
         f"residents who are not Christian, deprivation (English Indices of Deprivation 2025), people per nearby church, "
         f"and projected population growth. Higher means a bigger gap."),
        ("How many London wards have no church?",
         f"{nochc - nochc_unc} of {len(W)} wards have no church on record. A further {nochc_unc} have no confirmed worship "
         f"place but do have at least one registered church whose meeting place could not be confirmed, often "
         f"a hired hall or a home. The map counts confirmed worship places, so it can undercount churches "
         f"without a building of their own."),
        ("How many London churches publish their Sunday attendance?",
         f"{num(rep)} of the {num(len(C))} churches on the map publish a Sunday attendance figure, almost always in the "
         f"trustees' report filed with their accounts. The map shows only these published figures, each with "
         f"its year and source. It does not estimate attendance for the other churches."),
        ("Where does the data come from?",
         "The Charity Commission register and accounts, A Church Near You (Church of England), OpenStreetMap, "
         "church websites, the Census 2001, 2011 and 2021 (ONS), GLA population projections and the English Indices "
         "of Deprivation 2025. The data is open under the ODbL; the method and code are on GitHub."),
    ]
    quote = (f"ChurchMaps' London map lists {num(len(C))} churches with a public source across London's {nb} boroughs "
             f"({upd}), meeting at {num(venues)} confirmed worship locations: {r_ven:.2f} per 10,000 residents counting those locations, or "
             f"{r_all:.2f} on all {num(len(C))} listed churches, using the Census 2021 population of {num(pop)}. "
             f"Source: Freddy Law, 5000 London Churches and London Data, doi:10.5281/zenodo.25258058.")
    url = f"{BASE}facts/"
    title = f"London churches: key facts and figures ({upd}) | ChurchMaps"
    desc = (f"{num(len(C))} churches in London's {nb} boroughs and {len(W)} wards. {lo[0]} has the fewest per person "
            f"({f1(lo[0])} per 10,000). {chr21:.1f}% of Londoners were Christian in 2021.")
    items = "".join(f"<h2>{e(q)}</h2><p>{e(a_)}</p>" for q, a_ in qa)
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">London</a> › Key facts</nav>
<h1>London churches: key facts and figures</h1>
<p class="note">Data updated {e(upd)}. Every figure on this page is computed from the map's open data.
Please cite: Freddy Law, <i>5000 London Churches and London Data</i>, churchmaps.org/london, <a href="https://doi.org/10.5281/zenodo.25258058">doi:10.5281/zenodo.25258058</a>.</p>
<h2>How to quote these figures</h2>
<blockquote class="quote">{e(quote)}</blockquote>
<p class="note">Two rates, both correct: name the basis when you quote one. Why the counts differ: <a href="https://churchmaps.org/insights/counting-churches/">How many churches are there in a city?</a> · every city on one basis: <a href="https://churchmaps.org/compare/">Compare cities</a>.</p>
{items}
<p><a class="btn" href="{BASE}">Open the map</a><a class="btn alt" href="{BASE}findings/">Findings: where the gaps are</a><a class="btn alt" href="{BASE}borough/">All {nb} boroughs</a></p>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "url": url, "name": title, "description": desc, "inLanguage": "en",
         "dateModified": iso(upd), "isPartOf": {"@type": "WebSite", "name": "ChurchMaps", "url": "https://churchmaps.org/"},
         "author": PERSON, "mainEntity": {"@id": BASE + "#dataset"}},
        {"@type": "Dataset", "@id": BASE + "#dataset", "name": "5000 London Churches and London Data",
         "identifier": "https://doi.org/10.5281/zenodo.25258058", "url": BASE, "creator": PERSON,
         "license": "https://opendatacommons.org/licenses/odbl/1-0/", "isAccessibleForFree": True,
         "dateModified": iso(upd), "spatialCoverage": {"@type": "Place", "name": "Greater London, United Kingdom"},
         "description": quote, "isPartOf": {"@id": "https://churchmaps.org/research/#catalog"},
         "distribution": [{"@type": "DataDownload", "name": n, "encodingFormat": f, "contentUrl": BASE + "data/" + u}
                          for n, f, u in (("Churches (CSV)", "text/csv", "churches.csv"),
                                          ("Ward indicators (CSV)", "text/csv", "wards.csv"),
                                          ("Church points (GeoJSON)", "application/geo+json", "churches_points.geojson"))]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
                                             "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in qa]}]}
    return page(title, desc, url, body, ld)


INS = "https://churchmaps.org/insights/"
PUB = "2026-12-24"   # first publication of the London insight articles


def ins_ld(url, headline, desc, upd, about):
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#article", "headline": headline, "description": desc, "url": url,
         "inLanguage": "en", "datePublished": PUB, "dateModified": max(PUB, iso(upd)), "author": PERSON,
         "publisher": {"@type": "WebSite", "name": "ChurchMaps", "url": "https://churchmaps.org/"},
         "isPartOf": {"@id": INS + "#hub"}, "isBasedOn": {"@id": BASE + "#dataset"},
         "about": about, "license": "https://opendatacommons.org/licenses/odbl/1-0/"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ChurchMaps", "item": "https://churchmaps.org/"},
            {"@type": "ListItem", "position": 2, "name": "Insights", "item": INS},
            {"@type": "ListItem", "position": 3, "name": headline, "item": url}]}]}


def ins_cite(headline, url, upd):
    return (f"<h2>How to cite</h2><blockquote class=\"quote\">Freddy Law, \u201c{e(headline)}\u201d, ChurchMaps "
            f"({max(PUB, iso(upd))[:4]}). {url}. Data: 5000 London Churches and London Data, "
            f"doi:10.5281/zenodo.25258058.</blockquote>")


def ranks(vals):
    """1 = smallest; ties share the mean rank."""
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    r = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return cov / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5


def insight_boroughs(B, W, C):
    """Boroughs on both bases: all listed churches and confirmed worship locations."""
    upd = updated()
    url = BASE + "insights/boroughs/"
    rows = []
    for b, v in B.items():
        rows.append(dict(b=b, pop=v["pop"], pts=v["pts"], chc=v["chc"], r_all=v["pts"] / v["pop"] * 1e4,
                         r_ven=v["chc"] / v["pop"] * 1e4))
    nb = len(rows)
    rest = [r for r in rows if r["b"] != "City of London"]
    lo_a = min(rest, key=lambda r: r["r_all"]); lo_v = min(rest, key=lambda r: r["r_ven"])
    hi_a = max(rest, key=lambda r: r["r_all"]); hi_v = max(rest, key=lambda r: r["r_ven"])
    rho = spearman([r["r_all"] for r in rows], [r["r_ven"] for r in rows])
    ra, rv = ranks([r["r_all"] for r in rows]), ranks([r["r_ven"] for r in rows])
    for r, x, y in zip(rows, ra, rv):
        r["rk_a"], r["rk_v"] = x, y
    bottom5 = lambda k: {r["b"] for r in sorted(rest, key=lambda r: r[k])[:5]}
    both = sorted(bottom5("r_all") & bottom5("r_ven"))
    moved = max(rows, key=lambda r: abs(r["rk_a"] - r["rk_v"]))
    headline = "Which London boroughs have the fewest churches per resident?"
    desc = (f"All {nb} London boroughs on two bases: every listed church, and confirmed worship locations only. "
            f"{lo_a['b']} has the fewest listed churches per resident; {lo_v['b']} the fewest worship locations.")
    quote = (f"Of London's {nb} boroughs, leaving out the City of London, {lo_a['b']} has the fewest listed churches per "
             f"resident ({lo_a['r_all']:.1f} per 10,000) and {lo_v['b']} the fewest confirmed worship locations "
             f"({lo_v['r_ven']:.1f} per 10,000), using Census 2021 residents (ChurchMaps London map, {upd}).")
    fmt_rk = lambda x: f"{x:g}"
    trs = "".join(
        f"<tr><th scope=\"row\"><a href=\"{BASE}borough/{slug(r['b'])}/\">{e(r['b'])}</a></th>"
        f"<td class=\"n\">{num(r['pop'])}</td><td class=\"n\">{num(r['pts'])}</td><td class=\"n\">{r['r_all']:.1f}</td>"
        f"<td class=\"n\">{fmt_rk(r['rk_a'])}</td><td class=\"n\">{num(r['chc'])}</td><td class=\"n\">{r['r_ven']:.1f}</td>"
        f"<td class=\"n\">{fmt_rk(r['rk_v'])}</td></tr>" for r in sorted(rows, key=lambda r: r["r_all"]))
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{INS}">Insights</a> › London boroughs</nav>
<h1>{e(headline)}</h1>
<p class="lead">Every London borough on two bases: all the churches on the London list, and only the places where worship is confirmed to happen. The two answers mostly agree, and where they differ, the difference says something about how churches in that borough meet.</p>
<h2>How to quote this page</h2>
<blockquote class="quote">{e(quote)}</blockquote>
<h2>What the figures show</h2>
<ul>
<li><strong>The two bases rank the boroughs in much the same order</strong> (Spearman rank correlation {rho:.2f} across the {nb} boroughs).</li>
<li><strong>{e(', '.join(both[:-1]) + ' and ' + both[-1] if len(both) > 1 else (both[0] if both else 'No borough'))}</strong> {'are' if len(both) > 1 else 'is'} among the five lowest on both bases (the City of London left out).</li>
<li><strong>The most listed churches per resident</strong>, outside the City of London: {e(hi_a['b'])} ({hi_a['r_all']:.1f} per 10,000). <strong>The most worship locations per resident</strong>: {e(hi_v['b'])} ({hi_v['r_ven']:.1f}).</li>
<li><strong>The biggest change of rank</strong> between the two bases is {e(moved['b'])}: {fmt_rk(moved['rk_a'])} on listed churches, {fmt_rk(moved['rk_v'])} on worship locations (1 = fewest). A large gap usually means many churches without a building of their own, or many sharing one.</li>
<li>The City of London has very few residents, so its rates ({rows[[r['b'] for r in rows].index('City of London')]['r_all']:.1f} and {rows[[r['b'] for r in rows].index('City of London')]['r_ven']:.1f}) are not comparable with the other boroughs.</li>
</ul>
<h2>All {nb} boroughs</h2>
<div class="tw"><table><thead><tr><th>Borough</th><th>Residents (Census 2021)</th><th>Listed churches</th><th>Per 10,000</th><th>Rank</th><th>Confirmed worship locations</th><th>Per 10,000</th><th>Rank</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note">Rank 1 = fewest per resident. Listed churches are placed in a borough by their address or, when no meeting place is known, by their registered address. Worship locations are counted in the ward where worship is confirmed; several churches can share one.</p>
<h2>Limits</h2>
<p>No list holds every congregation. Churches in homes, hired halls and other languages are the most often missed, and a borough with many of them will look thinner than it is. Use these figures to choose where to ask, then talk to the churches already there. Every figure can be checked in the <a href="{BASE}data/churches.csv">churches</a> and <a href="{BASE}data/wards.csv">wards</a> files; why the two counts differ is explained in <a href="{INS}counting-churches/">How many churches are there in a city?</a></p>
{ins_cite(headline, url, upd)}
<p><a class="btn" href="{BASE}">Open the London map</a><a class="btn alt" href="{BASE}borough/">Borough pages</a><a class="btn alt" href="{INS}">More insights</a></p>"""
    return page(headline + " | ChurchMaps", short(desc), url, body,
                ins_ld(url, headline, desc, upd, [{"@type": "Place", "name": "London"}, {"@type": "Thing", "name": "Church density"}]))


def insight_languages(C):
    """Census 2021 main languages against churches whose records name that language."""
    upd = updated()
    url = BASE + "insights/languages/"
    LR = json.loads((ROOT / "data/ward_languages.json").read_text(encoding="utf-8"))["rows"]
    sp, ch = {}, {}
    for _b, lang, n, _pct, c in LR:
        sp[lang] = sp.get(lang, 0) + n
        ch[lang] = ch.get(lang, 0) + c
    tagged = sum(1 for c in C if any(l != "English" for l in (c.get("languages") or [])))
    share = tagged / len(C)
    L = sorted(sp, key=lambda l: -sp[l])
    none = [l for l in L if not ch[l]]
    few = sorted([l for l in L if ch[l]], key=lambda l: -sp[l] / ch[l])[:3]
    best = sorted([l for l in L if ch[l]], key=lambda l: sp[l] / ch[l])[:3]
    headline = "Which languages spoken in London have the fewest churches named for them?"
    desc = (f"{len(L)} languages most spoken at home in London (Census 2021) against the churches whose records name "
            f"each language. Only {share:.1%} of church records name a language other than English, so read every zero as a question.")
    quote = (f"Of the {len(L)} main languages other than English recorded for London in the 2021 Census, "
             f"{len(none)} have no church on the ChurchMaps London list whose record names that language, among them "
             f"{none[0]} ({num(sp[none[0]])} speakers). Only {num(tagged)} of {num(len(C))} church records name a language other than English "
             f"(ChurchMaps London map, {upd}).")
    trs = "".join(f"<tr><th scope=\"row\">{e(l)}</th><td class=\"n\">{num(sp[l])}</td><td class=\"n\">{ch[l]}</td>"
                  f"<td class=\"n\">{num(round(sp[l] / ch[l])) if ch[l] else '–'}</td></tr>" for l in L)
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{INS}">Insights</a> › London languages</nav>
<h1>{e(headline)}</h1>
<p class="lead">London residents speak hundreds of languages at home. This page sets the {len(L)} most spoken after English beside the churches on the London list whose records name that language. It shows where the list is silent, which is not always where churches are missing.</p>
<h2>How to quote this page</h2>
<blockquote class="quote">{e(quote)}</blockquote>
<h2>Read this first</h2>
<ul>
<li><strong>Most church records name no language other than English.</strong> Only {num(tagged)} of the {num(len(C))} churches ({share:.1%}) name one, taken from directories, charity registers and church websites. Many migrant congregations, and many parishes that hold services in other languages, have none in their record.</li>
<li><strong>A zero means “no record names it”, not “no church”.</strong> Catholic and Orthodox parishes, for example, are often listed without the languages their services are held in. Treat a zero or a low count as a question to ask, not a finding to announce.</li>
<li>Speakers are residents whose main language is that language (Census 2021, all boroughs added together).</li>
</ul>
<h2>What the figures show</h2>
<ul>
<li><strong>No church record names</strong> {e(', '.join(none[:-1]) + ' or ' + none[-1] if len(none) > 1 else ''.join(none))}.</li>
<li><strong>Most speakers for each church that names the language:</strong> {e('; '.join(f'{l} ({num(round(sp[l] / ch[l]))} speakers per church, {ch[l]} church{"es" if ch[l] != 1 else ""})' for l in few))}.</li>
<li><strong>Fewest speakers for each such church:</strong> {e('; '.join(f'{l} ({num(round(sp[l] / ch[l]))} per church, {ch[l]} churches)' for l in best))}. Churches serving these communities often publish the language they worship in.</li>
</ul>
<h2>All {len(L)} languages</h2>
<div class="tw"><table><thead><tr><th>Main language</th><th>Speakers (Census 2021)</th><th>Churches naming it</th><th>Speakers per church</th></tr></thead><tbody>{trs}</tbody></table></div>
<h2>What to do with this</h2>
<p>If you serve one of these communities, ask which congregations already worship in its language and whether they appear in any public list. A church that adds its language to its website or to its denomination's directory will be found by the next update. Corrections can be sent from the <a href="{BASE}">London map</a>.</p>
{ins_cite(headline, url, upd)}
<p><a class="btn" href="{BASE}">Open the London map</a><a class="btn alt" href="{BASE}findings/">London findings</a><a class="btn alt" href="{INS}">More insights</a></p>"""
    return page(headline + " | ChurchMaps", short(desc), url, body,
                ins_ld(url, headline, desc, upd, [{"@type": "Place", "name": "London"}, {"@type": "Thing", "name": "Languages of worship"}]))


def iso(d):
    from datetime import datetime
    return datetime.strptime(d, "%d %B %Y").date().isoformat()


def short(text, n=160):
    """A meta description: whole sentences only, as many as fit in n characters (always the first)."""
    import re
    parts = re.split(r"(?<=\.)\s+|(?<=。)\s*", text.strip())
    out = ""
    for p in parts:
        if out and len(out) + 1 + len(p) > n:
            break
        out = (out + " " + p).strip()
    return out


def home_page(root, date):
    """The map page itself, with the revision date written into its structured data."""
    import os, re
    t = open(os.path.join(str(root), "index.html"), encoding="utf-8").read()
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    ld = re.sub(r'"dateModified": "[^"]*", ', "", m.group(1))
    ld = ld.replace('"isPartOf": {"@type": "WebSite"', '"dateModified": "%s", "isPartOf": {"@type": "WebSite"' % date, 1)
    ld = ld.replace('"license": "', '"dateModified": "%s", "license": "' % date, 1)
    assert ld.count('"dateModified"') == 2, "index.html structured data not as expected"
    return t[:m.start(1)] + ld + t[m.end(1):]


def main():
    pages = build()
    pages["index.html"] = home_page(ROOT, iso(updated()))
    # every page carries the ChurchMaps brand look (scripts/brand_look.py), so --check compares the branded page
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import brand_look
    pages = {rel: brand_look.apply(txt) for rel, txt in pages.items()}
    check = "--check" in sys.argv
    bad = []
    for rel, txt in pages.items():
        p = ROOT / rel
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                bad.append(rel)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    if check and bad:
        sys.exit("Out of date (run scripts/build_area_pages.py): " + ", ".join(bad))
    print(f"{len(pages)} pages {'up to date' if check else 'written'}")


if __name__ == "__main__":
    main()
