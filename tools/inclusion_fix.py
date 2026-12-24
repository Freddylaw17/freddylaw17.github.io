#!/usr/bin/env python3
"""Apply the one ChurchMaps definition of a church (tools/inclusion.json) to the city maps.

    python3 tools/inclusion_fix.py --all            every template map page and English key facts page
    python3 tools/inclusion_fix.py lagos frankfurt  only these cities (all their language pages)

Groups whose teaching other churches are divided over stay counted but are shown separately
(none today: since 24 Dec 2026 every group that meets the test is counted as normal).
This adds, on every template map page where the map lists any of them:
  * a line under the summary: listings per 10,000 residents with them and without them,
    with a link to the Methods page section that names the groups and says why;
  * a "Show these groups on the map" switch that hides or shows their points and list rows
    (area colours, walking distances and Gap Index scores still count every listing).
And on each English key facts page (<city>/facts/), a "What counts as a church" section with
the same two figures and the number of listings per group.

A listing belongs to a group when its family (the English page's D.fam name) or its own name
matches the group's pattern. Language pages share the English page's family codes, so the
codes are worked out once per city and the browser applies them to whatever D it has.
Idempotent: older copies of the blocks are removed first. Run it after seo_pages.js and
mission_fix.py on any rebuilt map. Check: python3 tests/inclusion_check.py
"""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inclusion as I  # noqa: E402

ROOT = I.ROOT

# {r0} rate with them, {r} without, {k} listings of the groups shown separately
T = {
 'en': dict(line='Listings per 10,000 residents: {r0}. Without the groups shown separately ({k} listings): {r}.', show='Show these groups on the map', which='Which groups, and why?'),
 'fr': dict(line='Lieux de culte répertoriés pour 10 000 habitants : {r0}. Sans les groupes présentés à part ({k}) : {r}.', show='Afficher ces groupes sur la carte', which='Quels groupes, et pourquoi ?'),
 'es': dict(line='Iglesias registradas por cada 10.000 habitantes: {r0}. Sin los grupos que se muestran aparte ({k}): {r}.', show='Mostrar estos grupos en el mapa', which='¿Qué grupos y por qué?'),
 'pt': dict(line='Igrejas listadas por 10.000 habitantes: {r0}. Sem os grupos mostrados à parte ({k}): {r}.', show='Mostrar estes grupos no mapa', which='Que grupos e porquê?'),
 'it': dict(line='Chiese elencate ogni 10.000 abitanti: {r0}. Senza i gruppi mostrati a parte ({k}): {r}.', show='Mostra questi gruppi sulla mappa', which='Quali gruppi e perché?'),
 'de': dict(line='Erfasste Kirchen je 10.000 Einwohner: {r0}. Ohne die gesondert gezeigten Gruppen ({k}): {r}.', show='Diese Gruppen auf der Karte zeigen', which='Welche Gruppen und warum?'),
 'nl': dict(line='Kerken op de lijst per 10.000 inwoners: {r0}. Zonder de apart getoonde groepen ({k}): {r}.', show='Deze groepen op de kaart tonen', which='Welke groepen en waarom?'),
 'sw': dict(line='Makanisa yaliyoorodheshwa kwa kila wakazi 10,000: {r0}. Bila makundi yanayoonyeshwa kando ({k}): {r}.', show='Onyesha makundi haya kwenye ramani', which='Makundi gani, na kwa nini?'),
 'ar': dict(line='الكنائس المدرجة لكل 10,000 نسمة: {r0}. من دون المجموعات المعروضة على حدة ({k}): {r}.', show='أظهر هذه المجموعات على الخريطة', which='ما هذه المجموعات، ولماذا؟'),
 'he': dict(line='כנסיות ברשימה לכל 10,000 תושבים: {r0}. בלי הקבוצות המוצגות בנפרד ({k}): {r}.', show='הצגת הקבוצות האלה במפה', which='אילו קבוצות, ולמה?'),
 'am': dict(line='በ10,000 ነዋሪዎች የተዘረዘሩ አብያተ ክርስቲያናት፦ {r0}። ለብቻቸው የሚታዩትን ቡድኖች ሳይጨምር ({k})፦ {r}።', show='እነዚህን ቡድኖች በካርታው ላይ አሳይ', which='የትኞቹ ቡድኖች፣ ለምን?'),
 'th': dict(line='คริสตจักรในรายการต่อประชากร 10,000 คน: {r0} ไม่รวมกลุ่มที่แสดงแยกไว้ ({k}): {r}', show='แสดงกลุ่มเหล่านี้บนแผนที่', which='กลุ่มใดบ้าง และเพราะเหตุใด'),
 'ru': dict(line='Церквей в списке на 10 000 жителей: {r0}. Без групп, показанных отдельно ({k}): {r}.', show='Показать эти группы на карте', which='Какие группы и почему?'),
 'uk': dict(line='Церков у списку на 10 000 мешканців: {r0}. Без груп, показаних окремо ({k}): {r}.', show='Показати ці групи на мапі', which='Які групи і чому?'),
 'el': dict(line='Καταγεγραμμένες εκκλησίες ανά 10.000 κατοίκους: {r0}. Χωρίς τις ομάδες που εμφανίζονται χωριστά ({k}): {r}.', show='Εμφάνιση αυτών των ομάδων στον χάρτη', which='Ποιες ομάδες και γιατί;'),
 'ro': dict(line='Biserici listate la 10.000 de locuitori: {r0}. Fără grupurile arătate separat ({k}): {r}.', show='Arată aceste grupuri pe hartă', which='Ce grupuri și de ce?'),
 'hu': dict(line='Listázott gyülekezetek 10 000 lakosra: {r0}. A külön mutatott csoportok nélkül ({k}): {r}.', show='Ezek a csoportok jelenjenek meg a térképen', which='Mely csoportok, és miért?'),
 'da': dict(line='Kirker på listen pr. 10.000 indbyggere: {r0}. Uden de grupper, der vises for sig ({k}): {r}.', show='Vis disse grupper på kortet', which='Hvilke grupper, og hvorfor?'),
 'nb': dict(line='Kirker på listen per 10 000 innbyggere: {r0}. Uten gruppene som vises for seg ({k}): {r}.', show='Vis disse gruppene på kartet', which='Hvilke grupper, og hvorfor?'),
 'sv': dict(line='Kyrkor i listan per 10 000 invånare: {r0}. Utan grupperna som visas för sig ({k}): {r}.', show='Visa dessa grupper på kartan', which='Vilka grupper, och varför?'),
 'fi': dict(line='Luettelon seurakunnat 10 000 asukasta kohden: {r0}. Ilman erikseen näytettyjä ryhmiä ({k}): {r}.', show='Näytä nämä ryhmät kartalla', which='Mitkä ryhmät ja miksi?'),
 'cs': dict(line='Sbory v seznamu na 10 000 obyvatel: {r0}. Bez skupin uvedených zvlášť ({k}): {r}.', show='Zobrazit tyto skupiny na mapě', which='Které skupiny a proč?'),
 'pl': dict(line='Kościoły z listy na 10 000 mieszkańców: {r0}. Bez grup pokazanych osobno ({k}): {r}.', show='Pokaż te grupy na mapie', which='Które grupy i dlaczego?'),
 'id': dict(line='Gereja dalam daftar per 10.000 penduduk: {r0}. Tanpa kelompok yang ditampilkan terpisah ({k}): {r}.', show='Tampilkan kelompok ini di peta', which='Kelompok mana, dan mengapa?'),
 'ko': dict(line='주민 1만 명당 목록의 교회: {r0}. 따로 표시한 단체를 빼면({k}곳): {r}.', show='이 단체들을 지도에 표시', which='어떤 단체이며 왜인가요?'),
 'tr': dict(line='10.000 kişi başına listedeki kiliseler: {r0}. Ayrı gösterilen gruplar olmadan ({k}): {r}.', show='Bu grupları haritada göster', which='Hangi gruplar ve neden?'),
 'zh': dict(line='每萬名居民的列出教會：{r0} 間。不計另列的群體（{k} 間）：{r} 間。', show='在地圖上顯示這些群體', which='哪些群體？為甚麼？'),
}

CSS = """<style id="inclusionfix">
.inc-line{display:block;margin:0;padding:8px 18px;font-size:13px;font-weight:500;line-height:1.4;background:var(--panel,#fff);border-bottom:1px solid var(--line,#e2e2ea)}
.mf-sum .inc-line{margin-top:3px;padding:0;border:0;background:none}
@media (max-width:860px){.inc-line{padding:6px 12px}}
.inc-line label{display:inline-flex;align-items:center;gap:6px;margin-left:6px;cursor:pointer;min-height:32px}
.inc-line input{width:18px;height:18px;margin:0}
.inc-line a{margin-left:6px}
</style>"""

JS = r"""<script id="inclusionfix-js">
(function(){
 if(typeof D==='undefined'||!D.cong||typeof pass!=='function'||typeof render!=='function')return;
 var T=__T__,FAM=__FAM__,NRE=__NRE__,POP=__POP__,lang=document.documentElement.lang||'en',t=T[lang]||T[lang.split('-')[0]]||T.en;
 var re=NRE.map(function(p){return new RegExp(p,'i')}),k=0;
 D.cong.forEach(function(c){c.__sep=FAM.indexOf(c.g)>=0||re.some(function(r){return r.test(c.n||'')});if(c.__sep)k++});
 if(!k)return;
 var pop=POP;if(!pop)(D.nta&&D.nta.features||[]).forEach(function(f){var m=f.properties&&f.properties.m;if(m&&m.pop&&m.pop[0])pop+=m.pop[0]});
 if(!pop)return;
 function rt(n){var r=n/pop*1e4;return new Intl.NumberFormat(lang,r<0.1?{minimumSignificantDigits:2,maximumSignificantDigits:2}:{minimumFractionDigits:2,maximumFractionDigits:2}).format(r)}
 var nf=new Intl.NumberFormat(lang),hide=false;
 var sum=document.querySelector('.mf-sum'),p=document.createElement(sum?'span':'p');p.className='inc-line';
 var s=document.createElement('span');s.textContent=t.line.replace('{r0}',rt(D.cong.length)).replace('{r}',rt(D.cong.length-k)).replace('{k}',nf.format(k));p.appendChild(s);
 var lb=document.createElement('label'),cb=document.createElement('input');cb.type='checkbox';cb.checked=true;cb.id='inc-show';
 lb.appendChild(cb);lb.appendChild(document.createTextNode(t.show));p.appendChild(lb);
 var a=document.createElement('a');a.href='/methods/#what-counts';a.textContent=t.which;p.appendChild(a);
 if(sum)sum.appendChild(p);else{var no=document.querySelector('.notice');if(!no)return;no.insertAdjacentElement('beforebegin',p)}
 var op=pass;pass=function(c){return !(hide&&c.__sep)&&op(c)};
 var or=render;render=function(){var r=or.apply(this,arguments);
  if(hide){var el=document.getElementById('count');if(el)el.textContent=nf.format(F.length)+' / '+nf.format(D.cong.length)}return r};
 cb.addEventListener('change',function(){hide=!cb.checked;render();try{if(typeof gtag==='function')gtag('event','inclusion_toggle',{shown:cb.checked})}catch(e){}});
 window.__inclusion={k:k,n:D.cong.length,pop:pop};
})();
</script>"""

FACTS_START, FACTS_END = '<!-- inclusion:start -->', '<!-- inclusion:end -->'


def template_pages(city):
    out = []
    for f in [os.path.join(ROOT, city, 'index.html')] + sorted(glob.glob(os.path.join(ROOT, city, '*', 'index.html'))):
        rel = os.path.relpath(f, ROOT).split(os.sep)
        if len(rel) == 3 and rel[1] in ('facts', 'areas', 'churches', 'data'):
            continue
        if os.path.exists(f) and 'function pass(' in open(f, encoding='utf-8').read():
            out.append(f)
    return out


def cities_all():
    return sorted(c for c in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, c)) and template_pages(c))


def plan(city, R):
    """Family codes and name patterns for the city, worked out from its English page."""
    D = I.load_D(city)
    if not D or not D.get('fam'):
        return None, None, None
    fam = [f[0] for f in D['fam'] if any(g['family_re'] and re.search(g['family_re'], f[1], re.I) for g in R['separate'])]
    nre = [g['name_re'] for g in R['separate'] if g['name_re']]
    return D, fam, nre


def fix_page(path, fam, nre, pop):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<style id="inclusionfix">.*?</style>\s*', '', s, flags=re.S)
    s = re.sub(r'<script id="inclusionfix-js">.*?</script>\s*', '', s, flags=re.S)
    js = (JS.replace('__T__', json.dumps(T, ensure_ascii=False)).replace('__FAM__', json.dumps(fam))
            .replace('__NRE__', json.dumps(nre, ensure_ascii=False)).replace('__POP__', json.dumps(pop or 0)))
    if '</head>' in s:
        s = s.replace('</head>', CSS + '\n</head>', 1)
    else:  # some pages leave out the optional </head>
        js = CSS + '\n' + js
    i = s.rfind('</body>')
    s = s[:i] + js + '\n' + s[i:]
    open(path, 'w', encoding='utf-8').write(s)


def fmt_rate(r):
    return ('{:#.2g}'.format(r)) if r < 0.1 else '%.2f' % r


def facts_section(city, st, R):
    e = html.escape
    labels = {g['id']: g['label'] for g in R['separate']}
    out = [FACTS_START, '<section id="what-counts">', '<h2>What counts as a church</h2>',
           f'<p>{e(R["rule"])} <a href="/methods/#what-counts">How ChurchMaps defines a church</a>.</p>']
    if st['k']:
        items = ''.join(f'<li>{e(labels[g])}: {n:,}</li>' for g, n in sorted(st['by'].items(), key=lambda x: -x[1]))
        out += [f'<p>{e(R["separate_intro"])} On this map they are {st["k"]:,} of the {st["n"]:,} listings:</p>', f'<ul>{items}</ul>',
                f'<p>Listings per 10,000 residents: <strong>{fmt_rate(st["rate"])}</strong> with these groups, '
                f'<strong>{fmt_rate(st["rate_without"])}</strong> without them. Use “Show these groups on the map” on the map to hide them. '
                f'Area colours, walking distances and Gap Index scores count every listing.</p>']
    elif R['separate']:
        out.append('<p>No listing on this map belongs to the groups that ChurchMaps shows separately.</p>')
    t = open(os.path.join(ROOT, city, 'facts', 'index.html'), encoding='utf-8').read()
    body = re.sub(r'<!-- inclusion:start -->.*?<!-- inclusion:end -->', '', t, flags=re.S)
    if re.search(r'left out|leaves? out|excluded|not counted', body, re.I):
        out.append('<p>Where this page says a group such as the New Apostolic Church was left out, that note comes from the map’s first build. '
                   'Under the site-wide rule, groups that meet the test are counted when the map is next rebuilt from its sources.</p>')
    out += ['</section>', FACTS_END]
    return '\n'.join(out)


def fix_facts(city, st, R):
    f = os.path.join(ROOT, city, 'facts', 'index.html')
    if not os.path.exists(f) or not st:
        return False
    t = open(f, encoding='utf-8').read()
    t = re.sub(r'\n?<!-- inclusion:start -->.*?<!-- inclusion:end -->', '', t, flags=re.S)
    sec = facts_section(city, st, R)
    m = re.search(r'<section>\s*<h2>Method and sources</h2>', t)
    if not m:
        m = re.search(r'</main>', t)
    if not m:
        print('facts: no place to insert', f); return False
    t = t[:m.start()] + sec + '\n' + t[m.start():]
    open(f, 'w', encoding='utf-8').write(t)
    return True


def main(args):
    R = I.registry()
    cities = cities_all() if args == ['--all'] else args
    if not cities:
        sys.exit(__doc__)
    for c in cities:
        D, fam, nre = plan(c, R)
        if D is None:
            print('skip (no family list):', c); continue
        st = I.city_stats(c, R, D)
        if not st:
            print('skip (no family list):', c); continue
        pages = template_pages(c)
        for p in pages:
            fix_page(p, fam, nre, st['pop'])
        fx = fix_facts(c, st, R)
        print(f'ok: {c}: {len(pages)} page(s), {st["k"]} of {st["n"]} listings shown separately'
              f' ({fmt_rate(st["rate"])} -> {fmt_rate(st["rate_without"])} per 10,000){", facts" if fx else ""}')


if __name__ == '__main__':
    main(sys.argv[1:])
