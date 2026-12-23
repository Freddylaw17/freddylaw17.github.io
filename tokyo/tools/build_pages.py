#!/usr/bin/env python3
"""Build the plain-text pages for the Tokyo map from tokyo.json.

Writes, in English under tokyo/ and again in Japanese under tokyo/ja/,
        facts/index.html          20 questions and answers
        ward/index.html           the 23 wards ranked
        ward/<slug>/index.html    one page per ward
Each page names its other-language twin with hreflang.
and refreshes the no-script summary and structured data in tokyo/index.html,
the Tokyo lines of /sitemap.xml and /llms.txt.

Every figure is computed from tokyo.json; nothing is typed by hand.
Run:  python3 tools/build_pages.py     (from tokyo/)
"""
import json, re, html, os, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
TOKYO = os.path.dirname(HERE)
ROOT = os.path.dirname(TOKYO)
D = json.load(open(os.path.join(TOKYO, 'tokyo.json'), encoding='utf8'))
W, C, S, COV = D['wards'], D['churches'], D['services'], D['coverage']
TODAY = os.environ.get('BUILD_DATE') or D['review_date']
BASE = 'https://churchmaps.org/tokyo/'
e = html.escape
n = lambda x: f'{x:,}'
per = lambda a, b: f'{a / b * 1e5:.1f}'
pct = lambda a, b: f'{a / b * 100:.1f}%'
sign = lambda x: f'{x * 100:+.1f}%'.replace('-', '−')
slug = lambda w: w['ward_en'].lower().replace(' ', '-')

AFF = {  # English label, Japanese label
 'UCCJ': ('United Church of Christ in Japan (UCCJ)', '日本基督教団'),
 'Independent': ('Independent', '単立'),
 'Catholic': ('Catholic', 'カトリック'),
 'Anglican (NSKK)': ('Anglican (NSKK)', '日本聖公会'),
 'Japan Baptist Convention': ('Japan Baptist Convention', '日本バプテスト連盟'),
 'Other Protestant bodies': ('Other Protestant bodies', 'その他の教団'),
 'Japan Evangelical Lutheran Church': ('Japan Evangelical Lutheran Church', '日本福音ルーテル教会'),
 'Japan Alliance Christ Church': ('Japan Alliance Christ Church (Domei)', '日本同盟基督教団'),
 'Church of Christ in Japan': ('Church of Christ in Japan', '日本キリスト教会'),
 'Japan Holiness Church': ('Japan Holiness Church', '日本ホーリネス教団'),
 'Wesleyan Holiness': ('Wesleyan Holiness', 'ウェスレアン・ホーリネス教団'),
 'Korean Christian Church in Japan': ('Korean Christian Church in Japan', '在日大韓基督教会'),
 'Church of the Nazarene': ('Church of the Nazarene', '日本ナザレン教団'),
 'Presbyterian Church in Japan': ('Presbyterian Church in Japan', '日本長老教会'),
 'Reformed Church in Japan': ('Reformed Church in Japan', '日本キリスト改革派教会'),
 'Japan Assemblies of God': ('Japan Assemblies of God', '日本アッセンブリーズ・オブ・ゴッド教団'),
 'Orthodox': ('Orthodox', '正教会'),
 'Japan Lutheran Church': ('Japan Lutheran Church', '日本ルーテル教団'),
 'Unconfirmed': ('Protestant, body not confirmed', 'プロテスタント（教派未確認）'),
 'Interdenominational': ('Interdenominational', '超教派'),
 'Tokyo Baptist Church': ('Tokyo Baptist Church', '東京バプテスト教会'),
}
NAT = {'CN': ('China', '中国'), 'KR': ('South Korea', '韓国'), 'NP': ('Nepal', 'ネパール'), 'VN': ('Vietnam', 'ベトナム'),
       'MM': ('Myanmar', 'ミャンマー'), 'PH': ('Philippines', 'フィリピン'), 'TW': ('Taiwan', '台湾'), 'US': ('United States', '米国'),
       'IN': ('India', 'インド'), 'ID': ('Indonesia', 'インドネシア')}
LANG = {'Japanese': '日本語', 'English': '英語', 'Chinese': '中国語', 'Korean': '韓国語', 'Taiwanese': '台湾語',
        'Indonesian': 'インドネシア語', 'Portuguese': 'ポルトガル語', 'Spanish': 'スペイン語', 'Vietnamese': 'ベトナム語',
        'Polish': 'ポーランド語', 'Tagalog': 'タガログ語'}

# ---------- figures ----------
cnt = collections.Counter(c['ward_code'] for c in C)
k = lambda w: cnt[w['code']]
tot = lambda f: sum(f(w) for w in W)
N = len(C)
REG = sum(1 for c in C if c['source'] == 'legal')
DIR = N - REG
ADDR = sum(1 for c in C if c.get('address_ja'))
RES26 = tot(lambda w: w['register_20260101']['all'])
FOR26 = tot(lambda w: w['register_20260101']['foreign'])
RES20 = tot(lambda w: w['census_2020']['resident'])
DAY20 = tot(lambda w: w['census_2020']['daytime'])
FOROCT = tot(lambda w: w['foreign_20261001']['all'])
served = {s['church_id'] for s in S}
langs = collections.defaultdict(set)
for s in S:
    if s['status'] == 'Suspended' or not s.get('language'):
        continue
    for l in s['language'].split(' / '):
        langs[l].add(s['church_id'])
ln = lambda l: len(langs.get(l, ()))
aff = collections.Counter(c['affiliation'] for c in C)
kinds = collections.Counter(c['listing'] for c in C)
dr = lambda w: w['census_2020']['daytime'] / w['census_2020']['resident']
p45 = lambda w: w['projections_202503'][-1]['resident']
gr = lambda w: p45(w) / w['census_2020']['resident'] - 1
rate = lambda w: k(w) / w['register_20260101']['all'] * 1e5
single = lambda w: w['households_2020']['single'] / w['households_2020']['general']
byN = sorted(W, key=lambda w: -k(w))
byRate = sorted(W, key=lambda w: -rate(w))
byDay = sorted(W, key=lambda w: -dr(w))
byG = sorted(W, key=lambda w: -gr(w))
core = [w for w in byDay if dr(w) >= 4]
cL, cR, cD = sum(k(w) for w in core), sum(w['census_2020']['resident'] for w in core), sum(w['census_2020']['daytime'] for w in core)
nat_tot = {c: tot(lambda w: w['foreign_20261001'][c]) for c in NAT}
left = COV['left_out']
REG_DATE, REVIEW = '31 December 2025', D['review_date']
en_and = lambda a: ', '.join(a[:-1]) + ' and ' + a[-1] if len(a) > 1 else a[0]
COVER_EN = (f'The index is not a full count. Of the {COV["register_christian_23wards"]} Christian corporations in Tokyo’s register for the 23 wards, '
            f'{COV["added_from_register"]} were missing from the denominational directories used here until they were added from the register, '
            'and congregations with no registered corporation appear in neither source. '
            'Coverage also differs by denomination, so a low number of listings in a ward is not evidence of few churches there.')
COVER_JA = (f'本索引は全数調査ではありません。東京都の宗教法人名簿にある23区内のキリスト教系法人{COV["register_christian_23wards"]}件のうち、'
            f'{COV["added_from_register"]}件は参照した教派名簿に載っておらず、名簿から追加しました。法人格のない集会はどちらの資料にも含まれません。'
            '教派により網羅率も異なるため、掲載数が少ない区に教会が少ないとは言えません。')

# ---------- page shell ----------
L = 'en'                       # language of the page being built
T = lambda en, ja: ja if L == 'ja' else en
P = lambda: 'ja/' if L == 'ja' else ''
Q = lambda: '?lang=ja' if L == 'ja' else ''
wn = lambda w: w['ward_ja'] if L == 'ja' else w['ward_en']
an = lambda k_: AFF[k_][1 if L == 'ja' else 0]
nn = lambda c: NAT[c][1 if L == 'ja' else 0]
lang_name = lambda l: {'Nepali': 'ネパール語', 'Burmese': 'ミャンマー語', **LANG}.get(l, l) if L == 'ja' else l
GTAG = ("<!-- Google tag --><script async src=\"https://www.googletagmanager.com/gtag/js?id=G-SY36GE11P8\"></script><script>window.dataLayer=window.dataLayer||[];"
        "function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-SY36GE11P8');</script>")
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform'
CSS = """:root{--ink:#17192a;--muted:#555a70;--line:#dfe1ea;--accent:#3b2a8c;--bg:#f6f6fa}
*{box-sizing:border-box}body{margin:0;font:16px/1.7 "Public Sans",system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;color:var(--ink);background:#fff}
main{max-width:860px;margin:0 auto;padding:14px 18px 60px}a{color:var(--accent)}h1{font-size:1.7rem;line-height:1.3;margin:.4em 0 .3em}
h2{font-size:1.15rem;margin:1.7em 0 .3em;line-height:1.35}.top{display:flex;justify-content:space-between;gap:10px;align-items:center;flex-wrap:wrap}
.crumb{font-size:.9rem;color:var(--muted);margin:0}.crumb a{display:inline-block;padding:6px 0}.alt{display:inline-block;font-weight:600;font-size:.92rem;padding:6px 12px;border:1px solid var(--line);border-radius:8px;text-decoration:none}
.note{background:#efeafa;border-radius:10px;padding:12px 14px;font-size:.95rem}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px;margin:10px 0}table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;vertical-align:top}
th:first-child,td:first-child{text-align:left}thead th{background:var(--bg);font-weight:600}tr:last-child>*{border-bottom:0}
.small{font-size:.88rem;color:var(--muted)}.btn{display:inline-block;padding:9px 14px;border:1px solid var(--accent);border-radius:9px;text-decoration:none;font-weight:600;margin:4px 6px 4px 0}
dl dt{font-weight:600;margin-top:1.1em}dl dd{margin:0}@media(max-width:560px){h1{font-size:1.4rem}}"""

def crumbs(items):
    """items: [(name, path or None)] below the Tokyo map; returns html and a BreadcrumbList."""
    chain = [('Church Maps', 'https://churchmaps.org/'), (T('Tokyo map', '東京の地図'), BASE + Q())] + [(nm, BASE + P() + pth if pth is not None else None) for nm, pth in items]
    h = ' › '.join(f'<a href="{u}">{e(nm)}</a>' if u else e(nm) for nm, u in chain)
    ld = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': nm, **({'item': u} if u else {})} for i, (nm, u) in enumerate(chain, 1)]}
    return h, ld

def page(path, title, desc, body, ld, trail):
    url, en_url, ja_url = BASE + P() + path, BASE + path, BASE + 'ja/' + path
    ch, bl = crumbs(trail)
    graph = [{'@type': 'WebPage', 'url': url, 'name': title, 'description': desc, 'inLanguage': L, 'dateModified': TODAY,
              'isPartOf': {'@type': 'WebSite', 'name': 'Church Maps 教會地圖', 'url': 'https://churchmaps.org/'},
              'author': {'@type': 'Person', 'name': 'Freddy Law', 'url': 'https://linktr.ee/freddylaw'}}, bl] + ld
    alt = f'<a class="alt" href="{en_url}" lang="en" hreflang="en">English</a>' if L == 'ja' else f'<a class="alt" href="{ja_url}" lang="ja" hreflang="ja">日本語</a>'
    foot = (f'{T("Source data", "データ")}: <a href="{BASE}tokyo.json">tokyo.json</a> · ' + T(f'reviewed {REVIEW} · page built {TODAY}', f'{REVIEW} 確認・{TODAY} 作成')
            + f' · <a href="{BASE}{Q()}#v=about">{T("Method and sources", "出典と方法")}</a> · <a href="{FORM}">{T("Report a correction", "修正を報告")}</a> · {T("Made by", "制作")} <a href="https://linktr.ee/freddylaw">Freddy Law</a>')
    out = f"""<!doctype html>
<html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{GTAG}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="ja" href="{ja_url}"><link rel="alternate" hreflang="x-default" href="{en_url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps 教會地圖"><meta property="og:locale" content="{T('en_GB', 'ja_JP')}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}preview.png">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{BASE}mark.svg">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><main>
<div class="top"><p class="crumb">{ch}</p>{alt}</div>
{body}
<hr><p class="small">{foot}</p>
</main></body></html>
"""
    full = os.path.join(TOKYO, P() + path, 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf8').write(out)
    return url

def table(head, rows):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<{"th scope=row" if i == 0 else "td"}>{x}</{"th" if i == 0 else "td"}>' for i, x in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="tw" tabindex="0" role="region" aria-label="{T("Table", "表")}: {e(", ".join(str(x) for x in head))}"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

DIST = [{'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': BASE + 'tokyo.json'},
        {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': BASE + 'exports/churches.csv'},
        {'@type': 'DataDownload', 'encodingFormat': 'application/geo+json', 'contentUrl': BASE + 'exports/churches.geojson'},
        {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': BASE + 'exports/services.csv'},
        {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': BASE + 'exports/wards.csv'}]

# ---------- 20 questions ----------
top_aff = aff.most_common(6)
wmost, wleast = byN[0], byN[-1]
rhi, rlo = byRate[0], byRate[-1]
g0, gz = byG[0], byG[-1]
zero = [(c, l) for c, l in (('NP', 'Nepali'), ('MM', 'Burmese'), ('VN', 'Vietnamese'), ('ID', 'Indonesian'), ('KR', 'Korean')) if ln(l) == 0]
s_hi = max(W, key=single)
SING = tot(lambda w: w['households_2020']['single']) / tot(lambda w: w['households_2020']['general'])
lang_rank = sorted(langs, key=lambda l: -ln(l))
QA = [
 ('How many churches does the Tokyo map list?', '東京の地図には教会が何件掲載されていますか。',
  f'The map lists {N} churches, mission stations and chapels in Tokyo’s 23 special wards, reviewed on {REVIEW}: {kinds["Church"]} churches, {kinds["Mission station"]} mission stations, {kinds["Cathedral"]} cathedrals and {kinds["Chapel"]} chapels. {DIR} come from denominational directories or church websites and {REG} from Tokyo’s register of religious corporations.',
  f'東京23区の教会・伝道所・礼拝堂を{N}件掲載しています（{REVIEW}確認）。内訳は教会{kinds["Church"]}、伝道所{kinds["Mission station"]}、大聖堂{kinds["Cathedral"]}、礼拝堂{kinds["Chapel"]}です。{DIR}件は教派の名簿や教会の公式サイト、{REG}件は東京都の宗教法人名簿に基づきます。'),
 ('Is this a full count of churches in Tokyo?', 'これは東京の教会の全数ですか。',
  COVER_EN + f' {COV["register_matched_to_directory_listings"]} registered corporations matched a listing already taken from a directory; {sum(len(v) for v in left.values())} were left out (see question 5).',
  COVER_JA + f'名簿のうち{COV["register_matched_to_directory_listings"]}件は教派名簿からの掲載と一致し、{sum(len(v) for v in left.values())}件は除外しました（質問5参照）。'),
 ('Where do the listings come from?', '掲載情報の出典は何ですか。',
  f'From published sources only: the directories of the United Church of Christ in Japan, the Japan Baptist Convention, the Japan Evangelical Lutheran Church, the Catholic Archdiocese of Tokyo and the Anglican Diocese of Tokyo (checked December 2026), individual church websites, and the Tokyo Metropolitan Government’s register of religious corporations of {REG_DATE}. Churches have not confirmed the entries.',
  f'公開資料のみを用いています。日本基督教団、日本バプテスト連盟、日本福音ルーテル教会、カトリック東京大司教区、日本聖公会東京教区（2026年12月確認）の名簿、各教会の公式サイト、東京都の宗教法人名簿（2025年12月31日現在）です。各教会による確認は受けていません。'),
 ('Which denominations have the most listings?', '掲載数の多い教派はどこですか。',
  'By affiliation: ' + '; '.join(f'{AFF[a][0]} {c}' for a, c in top_aff) + f'. In all, {len(aff)} affiliation groups appear. These numbers reflect which bodies publish a directory as much as how many churches they have.',
  '教派別では、' + '、'.join(f'{AFF[a][1]}{c}件' for a, c in top_aff) + f'の順です。全部で{len(aff)}の区分があります。この数は教会数だけでなく、名簿を公開しているかどうかにも左右されます。'),
 ('What is not in the index?', '収録していないものは何ですか。',
  f'Congregations without a registered corporation or a published directory entry, including many house churches, fellowships meeting in rented rooms and many international congregations. From the register, {len(left["not_a_congregation"])} bodies that are not local congregations (mission agencies, religious orders, a student ministry), {len(left["outside_protestant_catholic_orthodox"])} bodies outside the Protestant, Catholic and Orthodox traditions, and {len(left["address_no_longer_exists"])} whose registered address no longer exists were left out.',
  f'法人格がなく名簿にも載っていない集会（家の教会、貸会場で集まる群れ、多くの国際教会など）は収録していません。宗教法人名簿のうち、地域の会衆ではない団体{len(left["not_a_congregation"])}件（宣教団体・修道会・学生伝道団体）、プロテスタント・カトリック・正教会以外の団体{len(left["outside_protestant_catholic_orthodox"])}件、登記住所が現存しない{len(left["address_no_longer_exists"])}件は除外しました。'),
 ('Which ward has the most listings, and which the fewest?', '掲載数が最も多い区と少ない区はどこですか。',
  f'{wmost["ward_en"]} has the most ({k(wmost)}), followed by {byN[1]["ward_en"]} ({k(byN[1])}) and {byN[2]["ward_en"]} ({k(byN[2])}). {wleast["ward_en"]} has the fewest ({k(wleast)}). ' + COVER_EN,
  f'最多は{wmost["ward_ja"]}（{k(wmost)}件）で、{byN[1]["ward_ja"]}（{k(byN[1])}件）、{byN[2]["ward_ja"]}（{k(byN[2])}件）が続きます。最少は{wleast["ward_ja"]}（{k(wleast)}件）です。' + COVER_JA),
 ('How many listings are there per 100,000 residents?', '人口10万人あたりの掲載数はどれくらいですか。',
  f'{per(N, RES26)} per 100,000 registered residents across the 23 wards ({n(RES26)} residents on 1 January 2026). By ward it runs from {rate(rhi):.1f} in {rhi["ward_en"]} to {rate(rlo):.1f} in {rlo["ward_en"]}. This is a rate of listings, not of churches; see the coverage note.',
  f'23区全体で住民10万人あたり{per(N, RES26)}件です（2026年1月1日の住民基本台帳人口{n(RES26)}人）。区別では{rhi["ward_ja"]}の{rate(rhi):.1f}件から{rlo["ward_ja"]}の{rate(rlo):.1f}件まで幅があります。これは掲載数の率であり、教会数の率ではありません。'),
 ('How many people live in the 23 wards?', '23区の人口は何人ですか。',
  f'{n(RES26)} registered residents on 1 January 2026, of whom {n(FOR26)} ({pct(FOR26, RES26)}) are foreign residents. The 2020 census counted {n(RES20)} residents and a daytime population of {n(DAY20)}.',
  f'2026年1月1日の住民基本台帳人口は{n(RES26)}人で、うち外国人は{n(FOR26)}人（{pct(FOR26, RES26)}）です。2020年国勢調査の常住人口は{n(RES20)}人、昼間人口は{n(DAY20)}人でした。'),
 ('Where is the daytime population far larger than the resident population, and how many churches are listed there?', '昼間人口が常住人口を大きく上回る区はどこで、教会は何件掲載されていますか。',
  f'In {en_and([w["ward_en"] for w in core])} the daytime population is at least four times the resident population (Chiyoda {dr(core[0]):.1f} times). Together they have {cL} listings: {per(cL, cR)} per 100,000 residents but {per(cL, cD)} per 100,000 daytime people. Across all wards the figures are {per(N, RES20)} and {per(N, DAY20)}. Daytime population is a weekday census measure, not a Sunday one.',
  f'{"・".join(w["ward_ja"] for w in core)}は昼間人口が常住人口の4倍以上です（千代田区は{dr(core[0]):.1f}倍）。{len(core)}区合計の掲載は{cL}件で、常住人口10万人あたり{per(cL, cR)}件、昼間人口10万人あたり{per(cL, cD)}件です。23区全体ではそれぞれ{per(N, RES20)}件、{per(N, DAY20)}件です。昼間人口は平日の指標で、日曜の状況ではありません。'),
 ('Which nationalities are the largest among foreign residents?', '外国人住民で多い国籍はどこですか。',
  f'Of {n(FOROCT)} foreign residents in October 2026: ' + ', '.join(f'{NAT[c][0]} {n(v)}' for c, v in sorted(nat_tot.items(), key=lambda x: -x[1])[:7]) + '. Nationality does not tell us a person’s language or religion.',
  f'2026年10月の外国人住民{n(FOROCT)}人のうち、' + '、'.join(f'{NAT[c][1]}{n(v)}人' for c, v in sorted(nat_tot.items(), key=lambda x: -x[1])[:7]) + 'の順です。国籍から言語や宗教は分かりません。'),
 ('In which languages are services recorded?', 'どの言語の礼拝が記録されていますか。',
  f'{len(served)} of the {N} listings have at least one service record ({len(S)} records). Listings with a service in each language: ' + ', '.join(f'{l} {ln(l)}' for l in lang_rank) + '. A listing can appear under more than one language. Most listings have no service record yet, so these are floors.',
  f'{N}件のうち{len(served)}件に礼拝情報があります（{len(S)}件の記録）。言語別の掲載数は、' + '、'.join(f'{LANG.get(l, l)}{ln(l)}件' for l in lang_rank) + 'です。複数の言語に数えられる掲載もあります。大半の掲載には礼拝情報がまだないため、これは下限値です。'),
 ('Are there large foreign communities with no service recorded in their language?', '母語の礼拝が記録されていない大きな外国人コミュニティはありますか。',
  'Yes, in this index. ' + ' '.join(f'{n(nat_tot[c])} residents hold {NAT[c][0]} nationality and no listing records a service in {l}.' for c, l in zero) + ' A zero means none is recorded here, not that none exists: fellowships in rented rooms are not in the index.',
  '本索引の範囲ではあります。' + ''.join(f'{NAT[c][1]}籍の住民は{n(nat_tot[c])}人ですが、{ {"Nepali": "ネパール語", "Burmese": "ミャンマー語"}.get(l, LANG.get(l, l)) }の礼拝を記録した掲載はありません。' for c, l in zero) + '0件は「本索引に記録がない」という意味で、「存在しない」という意味ではありません。貸会場で集まる集会は収録していません。'),
 ('How is the population expected to change by 2045?', '2045年までに人口はどう変わる見込みですか。',
  f'Tokyo’s projection (March 2025, from the 2020 census) has {sum(1 for w in W if gr(w) > 0)} of 23 wards larger in 2045 than in 2020. {g0["ward_en"]} grows most ({sign(gr(g0))}), then {byG[1]["ward_en"]} ({sign(gr(byG[1]))}); {gz["ward_en"]} shrinks most ({sign(gr(gz))}). With today’s {k(g0)} listings, {g0["ward_en"]} would go from {per(k(g0), g0["census_2020"]["resident"])} to {per(k(g0), p45(g0))} listings per 100,000 residents. These are forecasts.',
  f'東京都の推計（2025年3月公表、2020年国勢調査基準）では、23区のうち{sum(1 for w in W if gr(w) > 0)}区で2045年の人口が2020年を上回ります。増加率は{g0["ward_ja"]}（{sign(gr(g0))}）、{byG[1]["ward_ja"]}（{sign(gr(byG[1]))}）の順に高く、減少率は{gz["ward_ja"]}（{sign(gr(gz))}）が最大です。{g0["ward_ja"]}は現在の掲載{k(g0)}件のままなら、人口10万人あたり{per(k(g0), g0["census_2020"]["resident"])}件から{per(k(g0), p45(g0))}件になります。いずれも推計値です。'),
 ('How common are one-person households?', '単独世帯はどのくらいの割合ですか。',
  f'In the 2020 census {SING * 100:.1f}% of households in the 23 wards were one-person households; the highest share was {single(s_hi) * 100:.1f}% in {s_hi["ward_en"]}.',
  f'2020年国勢調査では23区の一般世帯の{SING * 100:.1f}%が単独世帯で、最も高いのは{s_hi["ward_ja"]}の{single(s_hi) * 100:.1f}%です。'),
 ('How exact are the pins on the map?', '地図上のピンはどの程度正確ですか。',
  f'Every pin is a town reference point (the centre of the chome), not the building. {ADDR} of {N} listings show a published street address in the detail panel; use that address, not the pin, to find the church.',
  f'すべてのピンは町丁目の代表点で、建物の位置ではありません。{N}件のうち{ADDR}件は詳細欄に公開住所を表示しています。訪問の際はピンではなく住所をご確認ください。'),
 ('Does the map give service times?', '礼拝時間は掲載されていますか。',
  f'For {len(served)} listings ({len(S)} service records), taken from church websites. Listings from the register have no service times, and a registered office is not always where a congregation meets. Check the church’s own notice before travelling.',
  f'{len(served)}件（{len(S)}件の記録）について、教会の公式サイトから掲載しています。宗教法人名簿に基づく掲載には礼拝時間がなく、登記上の事務所が礼拝の場所とは限りません。お出かけ前に各教会の案内をご確認ください。'),
 ('Does it say how many Christians or how many people attend?', 'キリスト教徒の数や出席者数は分かりますか。',
  'No. Japan’s census has no religion question, and the map publishes no attendance, membership or finance figures. It cannot be used to say how many Christians live in a ward.',
  'いいえ。日本の国勢調査には宗教の設問がなく、本地図は出席者数・会員数・財務の数値を掲載していません。区ごとのキリスト教徒数を示すものではありません。'),
 ('What changed in December 2026?', '2026年12月に何が更新されましたか。',
  f'The Anglican entries, previously from April 2022, were checked against the Diocese of Tokyo’s current directory: all {aff["Anglican (NSKK)"] - kinds["Chapel"]} earlier entries were still listed and {kinds["Chapel"]} chapels were added. {REG} congregations of bodies without a directory in the earlier sample were added from the Tokyo register of {REG_DATE}. Officers’ names and telephone numbers in the register were not copied.',
  f'これまで2022年4月時点だった日本聖公会の掲載を東京教区の現行名簿と照合し、既存の{aff["Anglican (NSKK)"] - kinds["Chapel"]}件がすべて掲載されていることを確認のうえ、礼拝堂{kinds["Chapel"]}件を追加しました。また、従来名簿を参照できなかった教団等の{REG}件を東京都の宗教法人名簿（2025年12月31日現在）から追加しました。名簿の代表役員名と電話番号は転記していません。'),
 ('How should the Tokyo figures be quoted?', '東京の数値はどのように引用すればよいですか。',
  f'Say “{N} listings in Church Maps’ Tokyo index”, not “Tokyo has {N} churches”. Example: “Church Maps lists {N} churches, mission stations and chapels in Tokyo’s 23 wards ({REVIEW}); the index is not a full count, and congregations without a registered corporation or a directory entry are not included.”',
  f'「東京の教会は{N}件」ではなく「Church Maps 東京索引の掲載{N}件」と記してください。例：「Church Maps は東京23区の教会・伝道所・礼拝堂{N}件を掲載（{REVIEW}）。全数調査ではなく、法人格も名簿掲載もない集会は含まれない。」'),
 ('Where can I get the data or report a mistake?', 'データの入手や誤りの報告はどこからできますか。',
  f'Listings are at {BASE}exports/churches.csv (also churches.geojson), service records at {BASE}exports/services.csv and ward statistics at {BASE}exports/wards.csv; the full file is {BASE}tokyo.json. Each ward has a text page under {BASE}ward/. Use the “Report a correction” link on any page to send a correction.',
  f'掲載一覧は {BASE}exports/churches.csv（GeoJSON は churches.geojson）、礼拝情報は {BASE}exports/services.csv、区の統計は {BASE}exports/wards.csv、全体は {BASE}tokyo.json で公開しています。各区のテキストページは {BASE}ja/ward/ にあります。誤りは各ページの「修正を報告」からお知らせください。'),
]
assert len(QA) == 20

def csv_rows(rel):
    import csv
    p = os.path.join(TOKYO, rel)
    return list(csv.DictReader(open(p, encoding='utf-8-sig'))) if os.path.exists(p) else []

def build_facts():
    body = f'<h1>{T("Tokyo churches: key facts", "東京23区のキリスト教会：データの要点")}</h1>\n<p class="note">{e(T(COVER_EN, COVER_JA))}</p>\n'
    body += (f'<p><a class="btn" href="{BASE}{Q()}">{T("Open the map", "地図を開く")}</a><a class="btn" href="{BASE}{P()}ward/">{T("The 23 wards", "23区の一覧")}</a>'
             f'<a class="btn" href="{BASE}{Q()}#v=find">{T("Findings", "分析")}</a></p>\n<dl>')
    body += ''.join(f'<dt id="q{i}">{i}. {e(T(q, qj))}</dt><dd><p>{e(T(a, aj))}</p></dd>' for i, (q, qj, a, aj) in enumerate(QA, 1)) + '</dl>'
    body += f'<h2 id="coverage">{T("Listings by body", "教派別の掲載数")}</h2>' + table([T('Body', '教団・教派'), T('Listed', '掲載数')], [[an(a), c] for a, c in aff.most_common()])
    src = D['sources']
    items = [(src['registry'], T('Basic Resident Register, 1 January 2026', '住民基本台帳による人口（2026年1月1日）')),
             (src['foreign'], T('Foreign residents by nationality, October 2026', '外国人人口（2026年10月）')),
             (src['census'], T('Population census 2020', '2020年国勢調査')),
             (src['forecast'], T('Tokyo population projections, report 76, March 2025', '東京都の人口予測（2025年3月）')),
             (src['legal'], T(f'Tokyo register of religious corporations, {REG_DATE}', '東京都宗教法人名簿（2025年12月31日現在）')),
             (src['UCCJ'], T('United Church of Christ in Japan', '日本基督教団')), (src['JBC'], T('Japan Baptist Convention', '日本バプテスト連盟')),
             (src['NSKK'], T('Anglican Diocese of Tokyo', '日本聖公会東京教区')), (src['JELC'], T('Japan Evangelical Lutheran Church', '日本福音ルーテル教会')),
             (src['Tokyo Archdiocese'], T('Catholic Archdiocese of Tokyo', 'カトリック東京大司教区'))]
    chk = collections.Counter(r['result'] for r in csv_rows('exports/sample_check.csv'))
    if chk:
        tot_, ok_, part, bad, skip = sum(chk.values()), chk['match'], chk['name only'], chk['differs'], chk['not checked']
        body += f'<h2 id="check">{T("Accuracy check", "正確性の確認")}</h2><p>' + T(
            f'On 16 December 2026 a random sample of {tot_} of the {N} listings was compared with the source each one cites. {ok_} matched on name and address. '
            f'{part} matched on name and postcode; their street address is withheld in the index. {bad} disagreed with the source. {skip} could not be checked because the source site was not reachable. '
            f'With no disagreement among {tot_ - skip} checked, the share of listings that differ from their source is probably under {300 / (tot_ - skip):.0f}% (95% bound). '
            'The check shows that entries were copied correctly; it cannot show that a source is itself up to date, and it did not cover the hand-made English names.' if not bad else
            f'On 16 December 2026 a random sample of {tot_} of the {N} listings was compared with the source each one cites: {ok_} matched on name and address, {part} on name only, {bad} disagreed and {skip} could not be checked.',
            f'2026年12月16日、掲載{N}件から無作為に{tot_}件を抽出し、それぞれの出典と照合しました。名称と住所が一致したのは{ok_}件、名称と郵便番号が一致し住所を非掲載としているものが{part}件、出典と相違したものは{bad}件、出典サイトに接続できず確認できなかったものが{skip}件です。'
            + (f'確認できた{tot_ - skip}件に相違がなかったことから、出典と異なる掲載の割合はおおむね{300 / (tot_ - skip):.0f}%未満と推定されます（95%上限）。' if not bad else '')
            + 'この確認は転記の正確さを示すもので、出典自体が最新かどうかは分かりません。手作業で付けた英語名は対象外です。') + f' <a href="{BASE}exports/sample_check.csv">{T("Results, CSV", "照合結果 CSV")}</a></p>'
    body += (f'<h2 id="data">{T("Download the data", "データのダウンロード")}</h2><ul><li><a href="{BASE}exports/churches.csv">{T(f"Listings ({N}), CSV", f"掲載一覧（{N}件）CSV")}</a> · <a href="{BASE}exports/churches.geojson">GeoJSON</a></li>'
             f'<li><a href="{BASE}exports/services.csv">{T(f"Service records ({len(S)}), CSV", f"礼拝情報（{len(S)}件）CSV")}</a></li><li><a href="{BASE}exports/wards.csv">{T("Ward statistics (23), CSV", "区別統計（23区）CSV")}</a></li>'
             f'<li><a href="{BASE}tokyo.json">{T("Everything, JSON", "全データ JSON")}</a></li></ul><p class="small">{T("Points are town reference points, not buildings. Not a full count. Keep the source and review date when reusing.", "位置は町丁目の代表点で、建物の位置ではありません。全数ではありません。再利用の際は出典と確認日を明記してください。")}</p>')
    body += f'<h2>{T("Sources", "出典")}</h2><ul>' + ''.join(f'<li><a href="{e(u)}">{x}</a></li>' for u, x in items) + '</ul>'
    faq = {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': T(q, qj), 'acceptedAnswer': {'@type': 'Answer', 'text': T(a, aj)}} for q, qj, a, aj in QA]}
    ds = {'@type': 'Dataset', 'name': T('Church Maps Tokyo: church listings and ward statistics', 'Church Maps 東京：教会の掲載と区別統計'), 'url': BASE + 'tokyo.json',
          'description': T(f'{N} church listings in Tokyo’s 23 special wards with service records and ward statistics. A working index, not a census.', f'東京23区の教会{N}件の掲載、礼拝情報、区別統計。全数調査ではありません。'),
          'dateModified': REVIEW, 'spatialCoverage': 'Tokyo 23 special wards, Japan', 'license': 'https://opendatacommons.org/licenses/odbl/1-0/', 'isAccessibleForFree': True, 'creator': {'@type': 'Person', 'name': 'Freddy Law'},
          'distribution': DIST}
    return page('facts/', T(f'Tokyo churches: key facts and figures ({REVIEW}) | Church Maps', f'東京23区のキリスト教会：データの要点（{REVIEW}）｜Church Maps'),
                T(f'{N} church listings in Tokyo’s 23 wards, not a full count: coverage, worship languages, daytime population and 2045 projections in 20 questions.',
                  f'東京23区のキリスト教会{N}件の掲載について、収録範囲・礼拝言語・昼間人口・2045年推計を20の質問で解説。全数調査ではありません。'), body, [faq, ds], [(T('Key facts', 'データの要点'), None)])

def ward_page(w):
    Lw = sorted([c for c in C if c['ward_code'] == w['code']], key=lambda c: (c['affiliation'], c['name_ja']))
    r, f, cs = w['register_20260101'], w['foreign_20261001'], w['census_2020']
    a = collections.Counter(c['affiliation'] for c in Lw)
    reg = sum(1 for c in Lw if c['source'] == 'legal')
    rk = byN.index(w) + 1
    sv = collections.defaultdict(list)
    for s in S:
        sv[s['church_id']].append(s)
    nat = sorted(((c, f[c]) for c in NAT), key=lambda x: -x[1])[:5]
    en, ja = w['ward_en'], w['ward_ja']
    summ = T(f'{en} ({ja}) has {len(Lw)} listings in the Church Maps Tokyo index ({len(Lw) - reg} from directories or church websites, {reg} from the Tokyo register), '
             f'{rate(w):.1f} per 100,000 of its {n(r["all"])} registered residents (1 January 2026); it ranks {rk} of 23 wards by number of listings. '
             f'{n(r["foreign"])} residents ({pct(r["foreign"], r["all"])}) are foreign nationals. The daytime population is {dr(w):.2f} times the resident population (2020 census), '
             f'and the population is projected to change by {sign(gr(w))} between 2020 and 2045.',
             f'{ja}（{en}）のキリスト教会の掲載は{len(Lw)}件です（教派名簿・公式サイト{len(Lw) - reg}件、東京都宗教法人名簿{reg}件）。住民基本台帳人口{n(r["all"])}人（2026年1月1日）に対し10万人あたり{rate(w):.1f}件で、'
             f'掲載数は23区中{rk}位です。外国人住民は{n(r["foreign"])}人（{pct(r["foreign"], r["all"])}）。昼間人口は常住人口の{dr(w):.2f}倍（2020年国勢調査）、'
             f'2020年から2045年の人口増減は{sign(gr(w))}と推計されています。')
    def services(c):
        out = set()
        for x in sv.get(c['id'], []):
            if x['status'] == 'Suspended' or not x.get('language'):
                continue
            out.add((T(' / ', '・').join(lang_name(y) for y in x['language'].split(' / ')) + ' ' + (x['time_jst'] or '')).strip())
        return T('; ', '、').join(sorted(out)) or '—'
    def row(c):
        nm = T(f'{e(c["name_en"])}<br><span class="small" lang="ja">{e(c["name_ja"])}</span>', f'{e(c["name_ja"])}<br><span class="small" lang="en">{e(c["name_en"])}</span>')
        return [nm, an(c['affiliation']), f'<span lang="ja">{e(c.get("town") or c.get("neighbourhood_ja") or "")}</span>', e(services(c)),
                T('Register', '法人名簿') if c['source'] == 'legal' else T('Directory', '教派名簿・公式')]
    body = f'<h1>{T(f"Churches in {en}, Tokyo", f"{ja}のキリスト教会一覧と地域データ")}</h1>\n<p>{e(summ)}</p>\n'
    body += f'<p class="note">{e(T(COVER_EN, COVER_JA))} <a href="{BASE}{P()}facts/#q2">{T("About this index", "収録範囲について")}</a></p>\n'
    body += f'<p><a class="btn" href="{BASE}{Q()}#area={w["code"]}">{T(f"Open {en} on the map", f"{ja}を地図で開く")}</a></p>\n<h2>{T("Figures", "主な数値")}</h2>'
    body += table([T('Measure', '指標'), T('Value', '値')], [
        [T('Registered residents, 1 Jan 2026', '住民基本台帳人口（2026年1月1日）'), n(r['all'])],
        [T('Foreign residents, 1 Jan 2026', '外国人住民（2026年1月1日）'), f'{n(r["foreign"])} ({pct(r["foreign"], r["all"])})'],
        [T('Foreign residents, Oct 2026', '外国人人口（2026年10月）'), n(f['all'])],
        [T('Largest nationalities', '多い国籍'), T('; ', '、').join(f'{nn(c)} {n(v)}' for c, v in nat)],
        [T('Residents, 2020 census', '常住人口（2020年国勢調査）'), n(cs['resident'])],
        [T('Daytime population, 2020 census', '昼間人口（2020年国勢調査）'), f'{n(cs["daytime"])} ({dr(w):.2f}{T("×", "倍")})'],
        [T('Projected residents, 2045', '2045年推計人口'), f'{n(p45(w))} ({sign(gr(w))})'],
        [T('One-person households, 2020', '単独世帯の割合（2020年）'), f'{single(w) * 100:.1f}%'],
        [T('Listings in this index', '掲載数'), T(f'{len(Lw)} (rank {rk} of 23)', f'{len(Lw)}件（23区中{rk}位）')],
        [T('Listings per 100,000 residents', '人口10万人あたり掲載数'), T(f'{rate(w):.1f} (23 wards: {per(N, RES26)})', f'{rate(w):.1f}件（23区全体 {per(N, RES26)}件）')],
        [T('Listings per 100,000 daytime people', '昼間人口10万人あたり掲載数'), per(len(Lw), cs['daytime'])],
        [T('Listings with a service record', '礼拝情報のある掲載'), sum(1 for c in Lw if c['id'] in served)]])
    body += f'<h2>{T("Listings by body", "教派別の掲載数")}</h2><p>' + T('; ', '、').join(f'{an(x)} {v}' for x, v in a.most_common()) + T('.', '。') + '</p>'
    hint = T('Places are towns (chome), not buildings. Service times are examples from church websites; check before travelling.',
             '場所は町丁目で、建物の位置ではありません。礼拝時間は公式サイトの例です。お出かけ前に各教会の案内をご確認ください。')
    body += f'<h2>{T(f"The {len(Lw)} listings", f"掲載一覧（{len(Lw)}件）")}</h2><p class="small">{hint}</p>' + table(
        [T('Name', '名称'), T('Body', '教団・教派'), T('Town', '町丁目'), T('Services recorded', '礼拝情報'), T('Source', '出典')], [row(c) for c in Lw])
    i = W.index(w)
    pv, nx = W[i - 1], W[(i + 1) % 23]
    body += (f'<p><a href="{BASE}{P()}ward/{slug(pv)}/">← {wn(pv)}</a> · <a href="{BASE}{P()}ward/">{T("All 23 wards", "23区の一覧")}</a> · '
             f'<a href="{BASE}{P()}ward/{slug(nx)}/">{wn(nx)} →</a> · <a href="{BASE}{P()}facts/">{T("Key facts", "データの要点")}</a></p>')
    place = {'@type': 'AdministrativeArea', 'name': T(en, ja), 'alternateName': T(ja, en), 'containedInPlace': {'@type': 'City', 'name': T('Tokyo', '東京都')}}
    il = {'@type': 'ItemList', 'name': T(f'Church listings in {en}', f'{ja}の教会掲載一覧'), 'numberOfItems': len(Lw),
          'itemListElement': [{'@type': 'ListItem', 'position': j, 'item': {'@type': 'Church', 'name': T(c['name_en'], c['name_ja']), 'alternateName': T(c['name_ja'], c['name_en']),
                               'address': {'@type': 'PostalAddress', 'addressLocality': T(f'{en}, Tokyo', f'東京都{ja}'), 'addressCountry': 'JP', **({'postalCode': c['postcode']} if c.get('postcode') else {})}}}
                              for j, c in enumerate(Lw, 1)]}
    return page(f'ward/{slug(w)}/', T(f'Churches in {en}, Tokyo: {len(Lw)} listings and ward data | Church Maps', f'{ja}のキリスト教会一覧（{len(Lw)}件）と地域データ｜Church Maps 東京'),
                T(f'{len(Lw)} church listings in {en} ({ja}), {rate(w):.1f} per 100,000 residents; not a full count. Residents, foreign residents, daytime population and 2045 projection.',
                  f'{ja}のキリスト教会{len(Lw)}件（教派・町丁目・礼拝情報）と、人口・外国人住民・昼間人口・2045年推計。全数調査ではありません。'), body, [place, il],
                [(T('23 wards', '23区'), 'ward/'), (wn(w), None)])

def build_ward_index():
    def lk(w):
        return (f'<a href="{BASE}{P()}ward/{slug(w)}/">{T(w["ward_en"], w["ward_ja"])}</a> '
                f'<span class="small" lang="{T("ja", "en")}">{T(w["ward_ja"], w["ward_en"])}</span>')
    rows = [[lk(w), k(w), n(w['register_20260101']['all']), f'{rate(w):.1f}', pct(w['register_20260101']['foreign'], w['register_20260101']['all']), f'{dr(w):.2f}', sign(gr(w))] for w in byN]
    rows.append([T('23 wards', '23区合計'), N, n(RES26), per(N, RES26), pct(FOR26, RES26), f'{DAY20 / RES20:.2f}', sign(tot(p45) / RES20 - 1)])
    body = f'<h1>{T("Tokyo’s 23 wards: church listings and community data", "東京23区別：キリスト教会の掲載数と地域データ")}</h1>\n'
    body += f'<p class="note">{e(T(COVER_EN, COVER_JA))} <a href="{BASE}{P()}facts/#q2">{T("About this index", "収録範囲について")}</a></p>'
    body += table([T('Ward', '区'), T('Listings', '掲載数'), T('Residents 2026', '人口（2026年）'), T('Per 100,000', '10万人あたり'), T('Foreign residents', '外国人比率'),
                   T('Day ÷ residents', '昼夜比'), T('Change 2020–45', '2020～45年増減')], rows)
    note = T('Residents: Basic Resident Register, 1 January 2026. Daytime ratio: 2020 census. Change: Tokyo projection, March 2025.',
             '人口は2026年1月1日の住民基本台帳、昼夜比は2020年国勢調査、増減は東京都の推計（2025年3月）によります。')
    body += f'<p class="small">{note}</p><p><a class="btn" href="{BASE}{P()}facts/">{T("Key facts", "データの要点")}</a><a class="btn" href="{BASE}{Q()}">{T("Open the map", "地図を開く")}</a></p>'
    il = {'@type': 'ItemList', 'name': T('Tokyo’s 23 special wards', '東京23区'), 'numberOfItems': 23,
          'itemListElement': [{'@type': 'ListItem', 'position': j, 'name': wn(w), 'url': f'{BASE}{P()}ward/{slug(w)}/'} for j, w in enumerate(byN, 1)]}
    return page('ward/', T('Tokyo’s 23 wards: church listings and community data | Church Maps', '東京23区別のキリスト教会掲載数と地域データ｜Church Maps 東京'),
                T(f'Church listings, residents, foreign residents, daytime ratio and 2045 projection for each of Tokyo’s 23 wards. {N} listings; not a full count.',
                  f'東京23区それぞれのキリスト教会掲載数、人口、外国人比率、昼夜比、2045年推計の一覧。掲載{N}件、全数調査ではありません。'), body, [il], [(T('23 wards', '23区'), None)])

def patch_shell():
    p = os.path.join(TOKYO, 'index.html')
    s = open(p, encoding='utf8').read()
    ns = f'''<noscript><div style="max-width:760px;margin:0 auto;padding:18px;font:16px/1.6 system-ui,sans-serif">
<h1>Tokyo Churches and Tokyo Data 東京23区の教会と地域データ</h1>
<p>{e(QA[0][2])}</p><p>{e(COVER_EN)}</p>
<p lang="ja">{e(QA[0][3])}</p><p lang="ja">{e(COVER_JA)}</p>
<p>The interactive map needs JavaScript. The same figures are on these text pages: 地図の表示には JavaScript が必要です。同じ数値は次のページでご覧いただけます。</p>
<ul><li><a href="facts/">Key facts: 20 questions and answers</a></li><li><a href="ward/">The 23 wards</a>: {' · '.join(f'<a href="ward/{slug(w)}/">{w["ward_en"]}</a>' for w in W)}</li>
<li lang="ja"><a href="ja/facts/">データの要点（20の質問）</a></li><li lang="ja"><a href="ja/ward/">23区の一覧</a>：{'・'.join(f'<a href="ja/ward/{slug(w)}/">{w["ward_ja"]}</a>' for w in W)}</li>
<li><a href="research/">Research review 研究報告</a></li><li><a href="tokyo.json">Data file (JSON) データ</a></li></ul></div></noscript>'''
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebApplication', 'name': 'ChurchMaps Tokyo · 東京23区の教会地図', 'url': BASE, 'applicationCategory': 'Map', 'operatingSystem': 'Any', 'inLanguage': ['en', 'ja'],
         'description': f'Interactive map of {N} church listings and community statistics for Tokyo’s 23 special wards. A working index, not a census of churches.',
         'dateModified': TODAY, 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'},
         'author': {'@type': 'Person', 'name': 'Freddy Law', 'url': 'https://linktr.ee/freddylaw'}, 'isPartOf': {'@type': 'WebSite', 'name': 'Church Maps 教會地圖', 'url': 'https://churchmaps.org/'},
         'hasPart': [{'@type': 'WebPage', 'url': BASE + 'facts/', 'name': 'Key facts'}, {'@type': 'WebPage', 'url': BASE + 'ward/', 'name': 'The 23 wards'}, {'@type': 'WebPage', 'url': BASE + 'ja/facts/', 'name': 'データの要点', 'inLanguage': 'ja'}, {'@type': 'WebPage', 'url': BASE + 'ja/ward/', 'name': '23区の一覧', 'inLanguage': 'ja'}]},
        {'@type': 'Dataset', 'name': 'Church Maps Tokyo: church listings and ward statistics', 'url': BASE + 'tokyo.json', 'dateModified': REVIEW,
         'description': f'{N} listings ({DIR} from directories or church websites, {REG} from the Tokyo register of religious corporations of {REG_DATE}), {len(S)} service records and statistics for 23 wards. Not a full count of churches.',
         'spatialCoverage': 'Tokyo 23 special wards, Japan', 'license': 'https://opendatacommons.org/licenses/odbl/1-0/', 'isAccessibleForFree': True, 'creator': {'@type': 'Person', 'name': 'Freddy Law'},
         'distribution': DIST}]}
    s = re.sub(r'<noscript>.*?</noscript>', lambda m: ns, s, count=1, flags=re.S)
    tag = '<script type="application/ld+json" id="ld">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    s = re.sub(r'<script type="application/ld\+json" id="ld">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', tag + '\n</head>', 1)
    s = re.sub(r'(<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?)+', '<link rel="alternate" hreflang="en" href="' + BASE + '"><link rel="alternate" hreflang="ja" href="' + BASE + '?lang=ja"><link rel="alternate" hreflang="x-default" href="' + BASE + '">\n', s, count=1)
    if 'googletagmanager' not in s:
        s = s.replace('<meta name="theme-color"', GTAG + '\n<meta name="theme-color"', 1)
    desc = f'Explore {N} church listings, worship languages and community statistics across Tokyo’s 23 special wards. A working index, not a full count.'
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'Explore \d+ listings', f'Explore {N} listings', s)
    open(p, 'w', encoding='utf8').write(s)

def patch_site(urls):
    p = os.path.join(ROOT, 'sitemap.xml')
    s = open(p, encoding='utf8').read()
    s = re.sub(r'  <url><loc>https://churchmaps\.org/tokyo/(?!research/)[^<]*</loc><lastmod>[^<]*</lastmod></url>\n', '', s)
    lines = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in [BASE] + urls)
    s = s.replace('  <url><loc>https://churchmaps.org/tokyo/research/', lines + '  <url><loc>https://churchmaps.org/tokyo/research/', 1)
    open(p, 'w', encoding='utf8').write(s)
    p = os.path.join(ROOT, 'llms.txt')
    s = open(p, encoding='utf8').read()
    fact = (f'- Tokyo 東京 covers the 23 special wards (reviewed {REVIEW}). The index holds {N} listings: {DIR} from denominational directories or church websites and {REG} from the Tokyo register of religious corporations of {REG_DATE}. '
            f'It is a working index, not a census: {COV["added_from_register"]} of the {COV["register_christian_23wards"]} Christian corporations in the register were missing from the directories used, and unregistered congregations are in neither source. '
            f'{aff["UCCJ"]} listings are United Church of Christ in Japan, {aff["Independent"]} independent, {aff["Catholic"]} Catholic, {aff["Anglican (NSKK)"]} Anglican, {aff["Japan Baptist Convention"]} Japan Baptist Convention. '
            f'Published street addresses for {ADDR}; service records for {len(served)}. Pins are town reference points, not buildings. Listing counts cannot establish church scarcity, attendance or the number of Christians.\n'
            f'- Tokyo findings: in {en_and([w["ward_en"] for w in core])} the daytime population is at least four times the resident population; they have {cL} listings, {per(cL, cR)} per 100,000 residents but {per(cL, cD)} per 100,000 daytime people (2020 census). '
            f'Of {n(FOROCT)} foreign residents (October 2026), {n(nat_tot["NP"])} hold Nepal nationality and {n(nat_tot["MM"])} Myanmar nationality; no listing records a service in Nepali or Burmese (English {ln("English")}, Chinese {ln("Chinese")}, Korean {ln("Korean")} listings; service records exist for only {len(served)} listings, so these are floors). '
            f'Tokyo projects {g0["ward_en"]} to grow {sign(gr(g0))} and {gz["ward_en"]} to shrink {sign(gr(gz))} between 2020 and 2045.\n'
            f'- Tokyo, how to quote it: say "{N} listings in Church Maps’ Tokyo index", not "Tokyo has {N} churches". Key facts: {BASE}facts/ ; wards: {BASE}ward/\n')
    s = re.sub(r'- Tokyo 東京 covers the 23 special wards.*?\n(- Tokyo findings:.*?\n)?(- Tokyo, how to quote it:.*?\n)?', lambda m: fact, s, count=1, flags=re.S)
    area = (f'- [Tokyo churches: key facts 東京23区の教会データ]({BASE}facts/): twenty questions and answers, every figure computed from the data; Japanese version 日本語版: {BASE}ja/facts/\n'
            f'- [Tokyo: the 23 wards 東京23区]({BASE}ward/): listings, residents, foreign residents, daytime ratio and 2045 projection, with a page for each ward that names its listings (e.g. {BASE}ward/shinjuku/); Japanese version 日本語版: {BASE}ja/ward/ (e.g. {BASE}ja/ward/shinjuku/)\n')
    s = re.sub(r'- \[Tokyo churches: key facts[^\n]*\n- \[Tokyo: the 23 wards[^\n]*\n', '', s)
    s = s.replace('\n## Data downloads', area + '\n## Data downloads', 1) if '\n\n## Data downloads' not in s else s.replace('\n\n## Data downloads', '\n' + area + '\n## Data downloads', 1)
    dl = (f'- [Tokyo listings (CSV)]({BASE}exports/churches.csv) · [GeoJSON]({BASE}exports/churches.geojson)\n'
          f'- [Tokyo service records (CSV)]({BASE}exports/services.csv)\n- [Tokyo ward indicators (CSV)]({BASE}exports/wards.csv)\n')
    s = re.sub(r'- \[Tokyo listings \(CSV\)\][^\n]*\n- \[Tokyo service records[^\n]*\n- \[Tokyo ward indicators[^\n]*\n', '', s)
    s = s.replace('- [Tokyo listings, service records and ward indicators (JSON)]', dl + '- [Tokyo listings, service records and ward indicators (JSON)]', 1)
    open(p, 'w', encoding='utf8').write(s)

def build_exports():
    """CSV and GeoJSON copies of tokyo.json for people who do not read JSON."""
    import csv
    out = os.path.join(TOKYO, 'exports')
    os.makedirs(out, exist_ok=True)
    wby = {w['code']: w for w in W}
    sv = collections.defaultdict(list)
    for s in S:
        sv[s['church_id']].append(s)
    def langs_of(c):
        return ' / '.join(sorted({l for s in sv.get(c['id'], []) if s['status'] != 'Suspended' and s.get('language') for l in s['language'].split(' / ')}))
    cols = ['id', 'name_ja', 'name_en', 'listing', 'tradition', 'affiliation', 'affiliation_ja', 'ward_code', 'ward_en', 'ward_ja', 'town_ja', 'postcode', 'address_ja',
            'lat', 'lng', 'position', 'source', 'evidence', 'registered_body_ja', 'service_records', 'service_languages']
    rows = []
    for c in sorted(C, key=lambda c: c['id']):
        w = wby[c['ward_code']]
        rows.append([c['id'], c['name_ja'], c['name_en'], c['listing'], c['tradition'], AFF[c['affiliation']][0], AFF[c['affiliation']][1], c['ward_code'], w['ward_en'], w['ward_ja'],
                     c.get('town') or c.get('neighbourhood_ja') or '', c.get('postcode') or '', c.get('address_ja') or '', c['lat'], c['lng'], c['quality'],
                     'Tokyo register of religious corporations' if c['source'] == 'legal' else 'Directory or church website: ' + c['source'], c.get('evidence') or '', c.get('body_ja') or '',
                     len(sv.get(c['id'], [])), langs_of(c)])
    with open(os.path.join(out, 'churches.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerows([cols] + rows)
    gj = {'type': 'FeatureCollection', 'name': 'Church Maps Tokyo listings', 'description': f'{N} listings, reviewed {REVIEW}. Not a full count. Points are town (chome) reference points, not buildings.',
          'features': [{'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [r[14], r[13]]}, 'properties': {k_: v for k_, v in zip(cols, r) if k_ not in ('lat', 'lng')}} for r in rows]}
    json.dump(gj, open(os.path.join(out, 'churches.geojson'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(out, 'services.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        cw = csv.writer(f)
        cw.writerow(['church_id', 'language', 'time_jst', 'recurrence', 'mode', 'status', 'note', 'source_url'])
        for s in S:
            cw.writerow([s['church_id'], s.get('language') or '', s.get('time_jst') or '', s.get('recurrence') or '', s.get('mode') or '', s['status'], s.get('note') or '', D['sources'].get(s.get('source') or '', '')])
    with open(os.path.join(out, 'wards.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        cw = csv.writer(f)
        cw.writerow(['ward_code', 'ward_en', 'ward_ja', 'listings', 'listings_from_register', 'listings_with_service_record', 'residents_2026_01_01', 'foreign_residents_2026_01_01',
                     'listings_per_100000_residents', 'foreign_residents_2026_10'] + ['foreign_' + c for c in NAT] + ['residents_2020_census', 'daytime_population_2020', 'day_to_resident_ratio',
                     'projected_residents_2045', 'change_2020_2045_pct', 'one_person_household_pct_2020'])
        for w in W:
            mine = [c for c in C if c['ward_code'] == w['code']]
            cw.writerow([w['code'], w['ward_en'], w['ward_ja'], len(mine), sum(1 for c in mine if c['source'] == 'legal'), sum(1 for c in mine if c['id'] in served),
                         w['register_20260101']['all'], w['register_20260101']['foreign'], f'{rate(w):.2f}', w['foreign_20261001']['all']] + [w['foreign_20261001'][c] for c in NAT] +
                        [w['census_2020']['resident'], w['census_2020']['daytime'], f'{dr(w):.3f}', p45(w), f'{gr(w) * 100:.1f}', f'{single(w) * 100:.1f}'])
    return ['exports/churches.csv', 'exports/churches.geojson', 'exports/services.csv', 'exports/wards.csv']

if __name__ == '__main__':
    urls = []
    for L in ('en', 'ja'):
        urls += [build_facts(), build_ward_index()] + [ward_page(w) for w in W]
    L = 'en'
    build_exports()
    patch_shell()
    patch_site(urls)
    print(f'{len(urls)} pages; {N} listings ({DIR} directory, {REG} register); addresses {ADDR}; service listings {len(served)}')
