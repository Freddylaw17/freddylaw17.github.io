#!/usr/bin/env python3
"""Build static, crawlable district pages: district/<slug>/index.html and district/index.html.

Every figure comes from data.json (the same numbers the map shows):
- churches[...]: a church belongs to the district in its address (d), as on the map's district view.
- districts[...]: 2025 population (ser["2025"] x 1,000), residents over 15 minutes' walk from any
  church (out15), 2031 projection (p31), 2021 census measures.
Churches per 10,000 people = churches listed in the district / 2025 population x 10,000, the same
formula the map's district layer uses (index.html, unit 'd18'), so page and map agree.

Run:  python3 scripts/build_area_pages.py          (writes the pages)
      python3 scripts/build_area_pages.py --check  (fails if the pages are out of date)
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://churchmaps.org/hk/"
FORM = ("https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/"
        "viewform?usp=pp_url&entry.548406283=Hong+Kong+%E9%A6%99%E6%B8%AF")
# The site's analytics rule (tools/analytics.py in this repository; /privacy/): the tags load only if the visitor has
# not switched analytics off and the browser does not send Global Privacy Control.
GT = "<!-- Google tag --><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}(function(){try{if(localStorage.getItem('cm-analytics')==='off'||navigator.globalPrivacyControl===true)return}catch(e){}var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-SY36GE11P8';document.head.appendChild(s);gtag('js',new Date());gtag('config','G-SY36GE11P8',{allow_google_signals:false,allow_ad_personalization_signals:false})})();</script>"
CF = '<script>(function(){try{if(localStorage.getItem(\'cm-analytics\')===\'off\'||navigator.globalPrivacyControl===true)return}catch(e){}var s=document.createElement(\'script\');s.defer=true;s.src=\'https://static.cloudflareinsights.com/beacon.min.js\';s.setAttribute(\'data-cf-beacon\',\'{"token": "8e891e6416bf46d38b02eb0858897c32"}\');(document.body||document.head).appendChild(s)})();</script>'
TRAD = {"P": "Protestant 基督教", "C": "Catholic 天主教", "O": "Orthodox 東正教"}
e = html.escape


def fam_labels():
    t = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    i = t.index("FAM={")
    j = t.index("}", t.index("FAM={") + 5)
    while not re.search(r"\]\s*$", t[i:j]):  # the closing brace of FAM follows a ]
        j = t.index("}", j + 1)
    return {k: (z, en) for k, z, en in re.findall(r"(\w+):\[\s*['\"]([^'\"]+)['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\]", t[i:j])}


def slug(en):
    return re.sub(r"[^a-z0-9]+", "-", en.lower()).strip("-")


def mtr(m):
    return f"{m[0]} {m[1]} · {m[2]} m" if isinstance(m, list) and len(m) == 3 else ""


def num(x, d=0):
    return f"{x:,.{d}f}"


CSS = """*{box-sizing:border-box}body{margin:0;font:16px/1.6 Inter,-apple-system,"Segoe UI","Noto Sans TC","PingFang HK",sans-serif;color:#17192a;background:#f7f7fb}
main{max-width:860px;margin:0 auto;padding:20px 16px 48px}a{color:#3b2a8f}nav.crumbs{font-size:14px;color:#5d6278}
h1{font-size:28px;line-height:1.25;margin:8px 0 4px}h2{font-size:20px;margin:28px 0 8px}.lead{font-size:18px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}.kpi div{background:#fff;border:1px solid #d9dce6;border-radius:12px;padding:10px 12px}
.kpi b{display:block;font-size:24px}.kpi span{font-size:13px;color:#5d6278}.btn{display:inline-block;background:#3b2a8f;color:#fff;text-decoration:none;border-radius:999px;padding:10px 18px;font-weight:600;margin:6px 8px 6px 0}
table{width:100%;border-collapse:collapse;background:#fff;font-size:14px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #e5e8f0;vertical-align:top}th{background:#eef0f4}
.note{font-size:14px;color:#5d6278}footer{margin-top:32px;font-size:14px;color:#5d6278}.tw{overflow-x:auto}"""


def page(title, desc, url, body, ld):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GT}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps 教會地圖">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/hk.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><main>
{body}
<footer>Data: <a href="{BASE}">Hong Kong church map 香港教會地圖</a> (ODbL) · <a href="{BASE}exports/churches.csv">download churches CSV 下載</a> ·
<a href="{FORM}" target="_blank" rel="noopener">Report a correction 回報更正</a> · Made by <a href="https://linktr.ee/freddylaw">Freddy Law</a></footer>
</main>{CF}</body></html>
"""


def build():
    J = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    D, CH = J["districts"], J["churches"]
    FAM = fam_labels()
    asof = J["meta"].get("built", "")
    rev = J["meta"].get("revised") or asof
    for zh, v in D.items():  # same formula as the map's district layer
        v["lst"] = sorted([c for c in CH if c.get("d") == zh], key=lambda c: (c.get("e") or c.get("n") or ""))
        v["cnt"] = len(v["lst"])
        v["pop25"] = round(v["ser"]["2025"] * 1000)
        v["per10k"] = round(v["cnt"] / v["pop25"] * 1e4, 2)
        v["ppc"] = round(v["pop25"] / v["cnt"])
    order = sorted(D, key=lambda k: D[k]["per10k"])  # fewest churches per 10,000 first
    rank = {k: i + 1 for i, k in enumerate(order)}
    out = {}
    rows = []
    for zh, v in D.items():
        en, s = v["en"], slug(v["en"])
        url = f"{BASE}district/{s}/"
        lst, cnt = v["lst"], v["cnt"]
        nP = sum(c.get("t") == "P" for c in lst); nC = sum(c.get("t") == "C" for c in lst)
        r = rank[zh]
        rk_zh = "在全港 18 區中最低。" if r == 1 else f"在全港 18 區中排第 {r} 低。"
        rk_en = "the lowest" if r == 1 else f"the {r}{'nd' if r == 2 else 'rd' if r == 3 else 'th'} lowest"
        fact_zh = (f"{zh}有 {cnt} 間教會，2025 年人口約 {num(v['pop25'])}，即每萬人 {v['per10k']:.2f} 間，{rk_zh}"
                   f"約 {v['out15']:.1f}% 居民步行 15 分鐘內沒有教會。")
        fact_en = (f"{en} has {cnt} churches and about {num(v['pop25'])} residents (2025 estimate): "
                   f"{v['per10k']:.2f} churches per 10,000 people, {rk_en} of Hong Kong's 18 districts. "
                   f"About {v['out15']:.1f}% of residents live more than 15 minutes' walk from any church.")
        title = f"Churches in {en}, Hong Kong · {zh}教會 | ChurchMaps"
        desc = short(fact_zh, 60) + " " + short(fact_en, 150)
        trs = "".join(
            f"<tr><td>{e(c.get('n') or '')}<br>{e(c.get('e') or '')}</td><td>{e(c.get('den') or ' '.join(FAM.get(c.get('f'), ('', ''))) or TRAD.get(c.get('t'), ''))}</td>"
            f"<td>{e(c.get('a') or '')}</td><td>{e(mtr(c.get('mt')))}</td></tr>"
            for c in lst)
        body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">Hong Kong 香港</a> › <a href="{BASE}district/">Districts 十八區</a> › {e(zh)}</nav>
<h1>{e(zh)}教會 · Churches in {e(en)}</h1>
<p class="lead">{e(fact_zh)}</p><p>{e(fact_en)}</p>
<div class="kpi"><div><b>{cnt}</b><span>churches 教會（基督教 {nP} · 天主教 {nC}{f' · 其他 {cnt-nP-nC}' if cnt-nP-nC else ''}）</span></div>
<div><b>{v['per10k']:.2f}</b><span>per 10,000 people 每萬人 · rank {r} of 18 (1 = fewest 最少)</span></div>
<div><b>{num(v['pop25'])}</b><span>residents, 2025 estimate 2025 年人口</span></div>
<div><b>{num(v['ppc'])}</b><span>people per church 每間教會人口</span></div>
<div><b>{v['out15']:.1f}%</b><span>over 15 min walk from a church 步行 15 分鐘內沒有教會</span></div>
<div><b>{num(v['p31'])}</b><span>projected population 2031 推算人口</span></div></div>
<h2>Community 社區（2021 人口普查）</h2>
<div class="kpi"><div><b>{v['age65']:.1f}%</b><span>aged 65+ 65 歲或以上</span></div><div><b>{v['degree']:.1f}%</b><span>degree holders 學位程度</span></div>
<div><b>HK${num(v['hh_income'])}</b><span>median household income 住戶入息中位數</span></div><div><b>{v['public_rent']:.1f}%</b><span>in public rental housing 公屋</span></div>
<div><b>{v['nonchinese']:.1f}%</b><span>non-Chinese 非華裔</span></div></div>
<p><a class="btn" href="{BASE}">Open the map 打開地圖</a><a class="btn" href="{BASE}district/" style="background:#fff;color:#3b2a8f;border:1px solid #3b2a8f">All 18 districts 十八區比較</a></p>
<h2>Churches in {e(zh)} 本區教會名單（{cnt}）</h2>
<p class="note">Each church is counted in the district of its address, as on the map. 教會按地址所屬分區計算，與地圖相同。</p>
<div class="tw"><table><tr><th>Church 教會</th><th>Denomination 宗派</th><th>Address 地址</th><th>MTR 港鐵</th></tr>{trs}</table></div>
<p class="note">Figures as of {e(asof)}. Sources and method: <a href="https://github.com/Freddylaw17/hk">github.com/Freddylaw17/hk</a>.</p>"""
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "url": url, "name": title, "description": desc, "inLanguage": ["en", "zh-Hant-HK"], "dateModified": rev,
             "isPartOf": {"@type": "WebSite", "name": "ChurchMaps 教會地圖", "url": "https://churchmaps.org/"},
             "about": {"@type": "AdministrativeArea", "name": f"{en} District, Hong Kong", "alternateName": zh},
             "author": {"@type": "Person", "name": "Freddy Law", "url": "https://linktr.ee/freddylaw"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "ChurchMaps", "item": "https://churchmaps.org/"},
                {"@type": "ListItem", "position": 2, "name": "Hong Kong", "item": BASE},
                {"@type": "ListItem", "position": 3, "name": "Districts", "item": f"{BASE}district/"},
                {"@type": "ListItem", "position": 4, "name": en, "item": url}]}]}
        out[f"district/{s}/index.html"] = page(title, desc, url, body, ld)
        rows.append((r, zh, en, s, v))
    rows.sort()
    lo, hi = rows[0], rows[-1]
    trs = "".join(f"<tr><td>{r}</td><td><a href=\"{s}/\">{e(zh)} {e(en)}</a></td><td>{v['cnt']}</td><td>{num(v['pop25'])}</td>"
                  f"<td>{v['per10k']:.2f}</td><td>{v['out15']:.1f}%</td></tr>" for r, zh, en, s, v in rows)
    fz = (f"香港十八區之中，每萬人教會數最少的是{lo[1]}（{lo[4]['per10k']:.2f} 間），"
          f"最多的是{hi[1]}（{hi[4]['per10k']:.2f} 間）。")
    fe = (f"Of Hong Kong's 18 districts, {lo[2]} has the fewest churches per 10,000 people ({lo[4]['per10k']:.2f}) "
          f"and {hi[2]} the most ({hi[4]['per10k']:.2f}).")
    url = f"{BASE}district/"
    title = "Churches in Hong Kong's 18 districts · 香港十八區教會數目 | ChurchMaps"
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">Hong Kong 香港</a> › Districts 十八區</nav>
<h1>香港十八區教會 · Churches in Hong Kong's 18 districts</h1>
<p class="lead">{e(fz)}</p><p>{e(fe)}</p>
<p class="note">Ranked by churches per 10,000 people, fewest first: churches in the district ÷ 2025 population × 10,000, as on the map. 按每萬人教會數排列，由少至多：區內教會數 ÷ 2025 年人口 × 10,000，與地圖相同。</p>
<div class="tw"><table><tr><th>Rank</th><th>District 地區</th><th>Churches 教會</th><th>Population 2025 人口</th><th>Per 10,000 每萬人</th><th>&gt;15 min walk 步行15分鐘外</th></tr>{trs}</table></div>
<p><a class="btn" href="{BASE}">Open the map 打開地圖</a><a class="btn" href="{BASE}facts/" style="background:#fff;color:#3b2a8f;border:1px solid #3b2a8f">Key facts 數據重點</a></p>
<p class="note">Figures as of {e(asof)}. Sources and method: <a href="https://github.com/Freddylaw17/hk">github.com/Freddylaw17/hk</a>.</p>"""
    ld = {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": f"{fz} {fe}",
          "inLanguage": ["en", "zh-Hant-HK"], "dateModified": rev, "isPartOf": {"@type": "WebSite", "name": "ChurchMaps 教會地圖", "url": "https://churchmaps.org/"}}
    out["district/index.html"] = page(title, f"{fz} {fe}", url, body, ld)
    out["facts/index.html"] = facts(J, D, CH, order, FAM, asof, rev)
    return out


def facts(J, D, CH, order, FAM, asof, rev):
    """Key facts as bilingual question and answer pairs, every number computed from data.json."""
    from collections import Counter
    n = len(CH)
    t = Counter(c.get("t") for c in CH)
    p25 = sum(v["pop25"] for v in D.values())
    p21 = sum(v["pop21"] for v in D.values())
    out15 = sum(v["out15"] * v["pop21"] for v in D.values()) / p21
    far = max(D, key=lambda k: D[k]["out15"])
    lo, hi = order[:3], order[-1]
    ven = Counter(c.get("v") for c in CH)
    fam = [(k, m) for k, m in Counter(c.get("f") for c in CH).most_common() if k in FAM and k not in ("unclass", "independent")][:3]
    mtr5 = sum(1 for c in CH if isinstance(c.get("mt"), list) and len(c["mt"]) == 3 and c["mt"][2] <= 500)
    eng = sum(1 for c in CH if "en" in (c.get("l") or []))
    en_ = lambda k: D[k]["en"]
    pc = lambda x: f"{100 * x / n:.0f}%"
    qa = [
        ("香港有多少間教會？How many churches are there in Hong Kong?",
         f"地圖收錄 {num(n)} 間教會（基督教 {num(t['P'])}、天主教 {t['C']}、東正教 {t['O']}），資料截至 {asof}。"
         f"The map lists {num(n)} churches ({num(t['P'])} Protestant, {t['C']} Catholic, {t['O']} Orthodox), as of {asof}."),
        ("香港平均每間教會對應多少人？How many people are there for each church?",
         f"約 {num(round(p25 / n, -1))} 人，即每萬人 {n / p25 * 1e4:.2f} 間（2025 年人口 {num(p25)}）。"
         f"About {num(round(p25 / n, -1))} people per church, or {n / p25 * 1e4:.2f} churches per 10,000 people (2025 population {num(p25)})."),
        ("哪一區每人教會最少？Which district has the fewest churches per person?",
         f"{lo[0]}，每萬人 {D[lo[0]]['per10k']:.2f} 間；其次是{lo[1]}（{D[lo[1]]['per10k']:.2f}）及{lo[2]}（{D[lo[2]]['per10k']:.2f}）。"
         f"{en_(lo[0])}, with {D[lo[0]]['per10k']:.2f} per 10,000 people, then {en_(lo[1])} and {en_(lo[2])}."),
        ("哪一區每人教會最多？Which district has the most churches per person?",
         f"{hi}，每萬人 {D[hi]['per10k']:.2f} 間。{en_(hi)}, with {D[hi]['per10k']:.2f} per 10,000 people."),
        ("多少香港人住在步行 15 分鐘內沒有教會的地方？How many people live more than 15 minutes' walk from a church?",
         f"約 {out15:.0f}%（按 2021 年人口加權）；比例最高的是{far}（{D[far]['out15']:.1f}%）。"
         f"About {out15:.0f}% of residents (2021 population); the highest share is in {en_(far)} ({D[far]['out15']:.1f}%). "
         f"Walking distance is measured along streets and paths (OpenStreetMap)."),
        ("香港教會多在甚麼地方聚會？Where do Hong Kong churches meet?",
         f"{num(ven['estate'])} 間（{pc(ven['estate'])}）在屋邨、屋苑或村內，{ven['commercial']} 間（{pc(ven['commercial'])}）在商業大廈，"
         f"{ven['school']} 間（{pc(ven['school'])}）在學校。"
         f"{ven['estate']} ({pc(ven['estate'])}) meet in housing estates or villages, {ven['commercial']} ({pc(ven['commercial'])}) "
         f"in commercial buildings and {ven['school']} ({pc(ven['school'])}) in schools."),
        ("哪些宗派的堂會最多？Which church families have the most congregations?",
         "；".join(f"{FAM[k][0]} {m}" for k, m in fam) + "。" +
         ", ".join(f"{FAM[k][1]} {m}" for k, m in fam) + "."),
        ("多少教會近港鐵站？How many churches are near an MTR station?",
         f"{mtr5} 間（{pc(mtr5)}）位於港鐵站 500 米範圍內。{mtr5} ({pc(mtr5)}) are within 500 m of an MTR station."),
        ("多少教會有英語崇拜？How many churches worship in English?",
         f"最少 {eng} 間列明有英語聚會；資料只計已公開的語言。At least {eng} list English as a language of worship; "
         f"only published languages are counted."),
        ("資料來自哪裏？Where does the data come from?",
         "香港教會更新運動教會名錄、天主教香港教區、維基百科、OpenStreetMap、各教會網站；社區數據來自政府統計處 2021 年人口普查、"
         "規劃署人口推算、教育局、社會福利署及地址查詢服務。數據以 ODbL 授權公開。"
         "The HKCRM church directory, the Catholic Diocese, Wikipedia, OpenStreetMap and church websites; community data from "
         "the 2021 Census, Planning Department projections, the Education Bureau, the Social Welfare Department and the "
         "Address Lookup Service. Open data under the ODbL."),
    ]
    url = f"{BASE}facts/"
    title = f"香港教會數據重點 · Hong Kong churches: key facts ({asof}) | ChurchMaps"
    desc = (f"香港 {num(n)} 間教會；{lo[0]}每萬人教會最少（{D[lo[0]]['per10k']:.2f}）。"
            f"{num(n)} churches in Hong Kong; {en_(lo[0])} has the fewest per person ({D[lo[0]]['per10k']:.2f} per 10,000).")
    items = "".join(f"<h2>{e(q)}</h2><p>{e(a_)}</p>" for q, a_ in qa)
    body = f"""<nav class="crumbs"><a href="https://churchmaps.org/">ChurchMaps</a> › <a href="{BASE}">Hong Kong 香港</a> › Key facts 數據重點</nav>
<h1>香港教會數據重點 · Hong Kong churches: key facts</h1>
<p class="note">資料截至 {e(asof)}，最後修訂 {e(rev)}。本頁所有數字均由地圖的開放數據計算。Data as of {e(asof)}, last revised {e(rev)}; every figure is computed from the map's open data.
Please cite 引用：Freddy Law, <i>Hong Kong 1500 Churches and Community Data</i>, churchmaps.org/hk, <a href="https://doi.org/10.5281/zenodo.25258060">doi:10.5281/zenodo.25258060</a>.</p>
{items}
<p><a class="btn" href="{BASE}">Open the map 打開地圖</a><a class="btn" href="{BASE}district/" style="background:#fff;color:#3b2a8f;border:1px solid #3b2a8f">18 districts 十八區</a></p>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "url": url, "name": title, "description": desc, "inLanguage": ["en", "zh-Hant-HK"],
         "dateModified": rev, "isPartOf": {"@type": "WebSite", "name": "ChurchMaps 教會地圖", "url": "https://churchmaps.org/"},
         "author": {"@type": "Person", "name": "Freddy Law", "url": "https://linktr.ee/freddylaw"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
                                             "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in qa]}]}
    return page(title, desc, url, body, ld)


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
    _m = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))["meta"]
    pages["index.html"] = home_page(ROOT, _m.get("revised") or _m.get("built"))
    # every page carries the ChurchMaps brand look (scripts/brand_look.py), so --check compares the branded page
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import brand_look
    pages = {rel: brand_look.apply(txt) for rel, txt in pages.items()}
    check = "--check" in sys.argv
    bad = []
    for rel, txt in pages.items():
        p = os.path.join(ROOT, rel)
        if check:
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != txt:
                bad.append(rel)
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(txt)
    if check and bad:
        sys.exit("Out of date (run scripts/build_area_pages.py): " + ", ".join(bad))
    print(f"{len(pages)} pages {'up to date' if check else 'written'}")


if __name__ == "__main__":
    main()
