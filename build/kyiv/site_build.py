# Build churchmaps.org/kyiv (English) and /kyiv/uk/ (Ukrainian) from the live Frankfurt English page (same layout and app).
# Ukrainian: the five card/findings/method functions are written in both languages in site_text.py, the remaining interface
# atoms are translated by uk_dict.py in uk_atoms().
import json,re,sys,os,csv,math
exec(open('/tmp/ky/build/translit.py').read().split("if __name__")[0])
M.update({'ы':'y','э':'e','ё':'io','ъ':''})
R='/home/user/site/';W='/tmp/ky/';T='/tmp/bu/fr_en_nodata.html';SB='/tmp/ky/site/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23 грудня 2026 р.';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('M','Ukrainian Orthodox Church (UOC)','Українська православна церква (УПЦ)','#b23a3a'),('U','Orthodox Church of Ukraine (OCU)','Православна церква України (ПЦУ)','#1f6fb2'),
 ('O','Orthodox, jurisdiction not stated','Православні, юрисдикцію не вказано','#c98a3a'),('E','Other Orthodox and Armenian','Інші православні та вірменська','#8a6d1f'),
 ('G','Ukrainian Greek Catholic','Українська греко-католицька','#a05195'),('C','Roman Catholic','Римо-католицька','#7d3c98'),('L','Lutheran and Reformed','Лютеранські та реформатські','#2f8fb0'),
 ('P','Baptist','Баптистські','#d2691e'),('T','Pentecostal and charismatic','Пʼятидесятницькі та харизматичні','#c2185b'),('V','Other evangelical','Інші євангельські','#6b8e23'),
 ('D','Seventh-day Adventist','Адвентисти сьомого дня','#2e8b57'),('X','Denomination not stated','Конфесію не вказано','#9aa0a6')]
LANG_RU={'English':'англійська','Korean':'корейська','German':'німецька','Polish':'польська','Armenian':'вірменська','Deaf (sign language)':'для глухих (жестова мова)'}
SRC_EN={'wiki':'Wikipedia list “Храми Києва”','osm':'OpenStreetMap','ov':'Overture Maps places','wd':'Wikidata','sda':'Seventh-day Adventist church list','bap':'Baptist Union church list'}
SRC_RU={'wiki':'список «Храми Києва» у Вікіпедії','osm':'OpenStreetMap','ov':'місця Overture Maps','wd':'Wikidata','sda':'перелік церков адвентистів сьомого дня','bap':'перелік церков Союзу ЄХБ'}
EV_RO={'church body list':'перелік церковного обʼєднання','OpenStreetMap denomination tag':'позначка конфесії в OpenStreetMap','name':'назва','name (saint or feast dedication)':'назва (присвята святому або святу)',
 'Wikipedia list':'список у Вікіпедії','Wikidata':'Wikidata','church website':'сайт церкви','':''}
EV_EN={'church body list':'church body’s list','Wikipedia list':'section of the Wikipedia list'}
FLAT=re.compile(r'\b(ap|apt|bl|sc|et|etaj|cam)\.?\s*\d',re.I)
def clean_addr(a):
    a=re.sub(r',?\s*(м\.\s*)?(Київ|Kyiv|Киев)\b,?','',a or '').strip(' ,');a=re.sub(r'\b0\d{4}\b,?','',a).strip(' ,')
    a=re.sub(r',?\s*(кв|оф|офіс|прим)\.?\s*\d.*$','',a,flags=re.I).strip(' ,');a=re.sub(r'(\d[а-яa-z-]*)\.\s*\d+$',r'\1',a)
    if re.search(r'(^|\W)тел(\W|$)|e-?mail|@|\+?380|\(0\d\d\)|\d{3}[- ]\d{2}[- ]\d{2}',a,re.I): return ''
    return a
LANGS=[('English',r'international|english|\bchurch\b|hillsong|anglican|англомовн'),('Korean',r'коре|korean'),('German',r'німецьк|german|st\.? katharina|катерини'),('Polish',r'польськ|polish'),('Armenian',r'вірмен|armenian'),('Deaf (sign language)',r'глух|deaf')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or ''),re.I)]
CYR=re.compile('[А-Яа-яЇїІіЄєҐґЁёЫыЭэЪъ]');RUS=re.compile('[ЁёЫыЭэЪъ]|Киев|Церковь|церковь')
def clean_name(n):
    n=re.sub(r'\s+',' ',n or '').strip()
    parts=[p.strip(' ,') for p in re.split(r'\s+[-–|/]\s+',n) if p.strip(' ,')]
    lat=[p for p in parts if not CYR.search(p)];uk=[p for p in parts if CYR.search(p) and not RUS.search(p)]
    base=(uk or [p for p in parts if CYR.search(p)] or parts or [''])[0]
    alt=lat[0] if (lat and lat[0]!=base) else ''
    f=lambda x: re.sub(r'(,\s*|\s+)(м\.\s*)?(Київ|Kyiv|Kiev)$','',x).strip(' ,')
    base,alt=f(base),f(alt)
    if base.count('"')%2: base=base[1:] if base.startswith('"') else base.rstrip('"')
    if base.startswith('"') and base.endswith('""'): base=base[1:-1]
    return base,alt
def plc(c,srcs):
    if 'osm' in srcs and c.get('prec')=='building': return 'building'
    if set(srcs)&{'sda','bap'}: return 'street' if c.get('prec')=='street' else 'address'
    if 'wiki' in srcs: return 'village'
    if 'ov' in srcs: return 'listing'
    return 'address'
def make_D(lang):
    ru=lang=='uk'
    fam=[[k,(r if ru else e),c] for k,e,r,c in FAM];FN={f[0]:f[1] for f in fam}
    feats=json.loads(json.dumps(B['feats']));boro=json.loads(json.dumps(B['boro']))
    for f in feats:
        p=f['properties']
        if ru: p['n'],p['b']=p['nr'],p['br']
        del p['nr'],p['br']
    for f in boro:
        if ru: f['properties']['n']=f['properties']['nr']
        del f['properties']['nr']
    names={f['properties']['id']:f['properties']['n'] for f in feats};okr={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[]
    for c in B['cong']:
        if c['uid'] is None: continue
        u=str(c['uid']);S=SRC_RU if ru else SRC_EN
        srcs=c['srcs'];two=len(srcs)>=2
        dn='; '.join(S[s]+(' '+c['wd'] if s=='wd' and c.get('wd') else '') for s in srcs)
        den=''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('adr') or c.get('a') or '') if c.get('prec')!='listing' else ''
        nm=c['n'] or c.get('n_dir')
        if not nm: nm='Церква (без назви в OpenStreetMap)' if ru else 'Church (no name on OpenStreetMap)'
        nm,alt=clean_name(nm)
        en=c.get('en') or alt
        m=re.match(r'^Київ \(([\d, ]+) Церкв[аи]\) (\S+) Район$',nm)
        if m:
            nos=m.group(1).replace(' ','');dk=m.group(2)
            nm='Церква адвентистів сьомого дня № '+nos.replace(',',', ')+', '+dk+' район'
            en='Seventh-day Adventist Church No. '+nos.replace(',',', ')+', '+tr(dk).replace('’','')+' district'
        if ru: ne,nl='',en
        elif c['n']: ne,nl=nm,'';nm=en or tr(nm)
        else: ne,nl='',''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        w=re.sub(r'[?&](igshid|utm_[a-z]+|si|fbclid)=[^&]*','',w).rstrip('?&')
        if '?' not in w and '&' in w: w=w.split('&')[0]
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|outlook\.|facebook\.com/profile|wordpress\.com/?$|paginauniversala|pivpiv',w): w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=ne,nl=nl,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p=plc(c,srcs),w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_RO.get(c.get('ev') or '',c.get('ev') or '') if ru else EV_EN.get(c.get('ev') or '',c.get('ev') or '')),lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if ru: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(SB+'site_text.py').read());exec(open(SB+'facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','uk')};REFLINE={l:_rl(l) for l in ('en','uk')};OPENNTA={l:_on(l) for l in ('en','uk')};FINDINGS={l:_fi(l) for l in ('en','uk')};ABOUT={l:_ab(l) for l in ('en','uk')}
def build(lang):
    ru=lang=='uk';t=lambda en,r: r if ru else en
    src=open(T).read()
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d')
    NA=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NR=D['gap']['n']
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    RATE=N/POP*1e4
    fN=lambda x:(f'{x:,}'.replace(',','\u00a0') if ru else f'{x:,}')
    def sub(s,old,new,cnt=1):
        n=s.count(old)
        if n!=cnt: sys.exit(f'{lang}: {n}x {old[:100]!r}')
        return s.replace(old,new)
    def cutf(s,a,b,new):
        i=s.index(a);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
    me='/kyiv/uk/' if ru else '/kyiv/'
    TITLE=t('Kyiv church map: %s churches by area'%fN(N),'Мапа церков Києва: %s церков за місцевостями'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Kyiv, for churches, mission groups and researchers planning where to serve. All 10 districts in {NA} neighbourhoods with residents (last official estimate, 1 January 2022), walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Безкоштовна мапа {fN(N)} християнських церков Києва для церков, місій і дослідників, які планують, де служити. Усі 10 районів у {NA} місцевостях із кількістю жителів (остання офіційна оцінка, 1 січня 2022 р.), пішою доступністю церков та Індексом прогалин церковної присутності. Довідник із джерелами і названими прогалинами.')
    DS=t('Kyiv Churches and City Data','Церкви і дані міста Києва')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Київ / Kyiv, Ukraine"},"temporalCoverage":"2015/2025",
         "distribution":[{"@type":"DataDownload","name":"kyiv_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/kyiv/data/kyiv_areas.csv"},{"@type":"DataDownload","name":"kyiv_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/kyiv/data/kyiv_churches.csv"},{"@type":"DataDownload","name":"kyiv_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/kyiv/data/kyiv_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","церкви Києва","храми Києва","парафії","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="uk" href="https://churchmaps.org/kyiv/uk/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/kyiv/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/kyiv/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/kyiv.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="uk">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="uk_UA">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    PM=f'{POP/1e6:.2f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Kyiv, Ukraine: the 10 districts of the city split into {NA} neighbourhoods, {PM} million residents in the last official estimate (1 January 2022). Area colours show residents, density, the modelled population change 2015–2025, children and older people, walking access to churches and a two-part Church Presence Gap Index. Wartime: figures are estimates and are dated where they are shown.',
        f'Безкоштовна відкрита мапа {fN(N)} християнських церков Києва: 10 районів міста, поділених на {NA} місцевостей, {PM.replace(".",",")} млн жителів за останньою офіційною оцінкою (1 січня 2022 р.). Кольори місцевостей показують кількість жителів, щільність, змодельовану зміну населення 2015–2025, дітей і літніх людей, пішу доступність церков та Індекс прогалин церковної присутності з двох складників. Воєнний час: цифри є оцінками і подані з датою.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Це довідник із джерелами і названими прогалинами, а не перепис. Інтерактивна мапа потребує JavaScript.')+
      '</p><p>'+t('Also: <a href="/kyiv/uk/">Українська версія</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Також: <a href="/kyiv/">English version</a> · <a href="/london/">мапа церков Лондона</a> · <a href="/">ChurchMaps</a>. Автор: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Kyiv Churches and <em>City Data</em>','Церкви і <em>дані міста</em> Києва')+' <span class="pv">'+t('Version','Версія')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/kyiv/uk/" hreflang="uk" lang="uk">Українська</a>',
        'Автор: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · довідник із джерелами і названими прогалинами · '+DATE_RU+' · <a href="/kyiv/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Вигляд')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>','<button data-v="map" aria-pressed="true">Мапа</button><button data-v="find" aria-pressed="false">Висновки</button>\n      <button data-v="table" aria-pressed="false">Таблиця</button><button data-v="about" aria-pressed="false">Метод<span class="lg"> і джерела</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/kyiv/uk/" hreflang="uk" lang="uk" title="Ця мапа українською">Українська</a>','<a class="uxcopy uxlang" id="uxlang" href="/kyiv/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Довідник із джерелами, а не перепис.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Wikipedia list of Kyiv churches, the Adventist and Baptist Union lists, OpenStreetMap, Overture Maps or Wikidata) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. The state register counted about 880 Christian communities in Kyiv on 1 January 2024, so many, above all Baptist, Pentecostal and other evangelical churches meeting in rented halls, are still missing. Few dots in an area means “not collected”, not “no church”. Wartime: residents are the last official estimate (1 January 2022), and some parishes have changed jurisdiction since.','Показано <span id="ntot"></span> церков: <span id="nd"></span> підтверджено двома джерелами (список храмів Києва у Вікіпедії, переліки адвентистів і Союзу ЄХБ, OpenStreetMap, Overture Maps або Wikidata), <span id="ns"></span> — лише одним. Показано тільки місця богослужіння з відкритою адресою. Державний реєстр налічував близько 880 християнських громад у Києві на 1 січня 2024 р., тож багатьох, передусім баптистських, пʼятидесятницьких та інших євангельських церков в орендованих залах, ще бракує. Мало точок у місцевості означає «не зібрано», а не «церкви немає». Війна: жителі — остання офіційна оцінка (1 січня 2022 р.), а частина парафій відтоді змінила юрисдикцію.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option><option value="street">At the street of the listed address</option><option value="listing">At the map listing (Overture Maps)</option><option value="village">At the Wikipedia coordinates</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (neighbourhoods in 10 districts)</option><option value="bor">10 districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with two parts of equal weight (residents per church within a 15-minute walk, and growth). Ukraine has no census religion figures and no deprivation figures for neighbourhoods, so London’s parts “not Christian” and “deprivation” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>','Наведіть на місцевість, щоб побачити назву. Торкніться, щоб побачити цифри. Індекс прогалин церковної присутності повторює мапу Лондона з двома складниками рівної ваги (жителі на церкву в межах 15 хвилин пішки і зростання). В Україні немає даних перепису про релігію і даних про бідність за місцевостями, тож лондонські складники «нехристияни» і «бідність» використати не можна; інші релігії ніколи не рахуються як потреба. <a href="#" data-go="about">Як побудовано дані</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official Kyiv Metro line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Kyiv areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Kyiv"')
    if ru: s=s.replace('data-map="Kyiv"','data-map="Kyiv UK"')
    k=s.index('const D=__D__');s=s.replace('const D=__D__','const D='+json.dumps(D,ensure_ascii=False,separators=(',',':')),1)
    a0=s.index('const MV=',k);a1=s.index('</script>',a0);app=s[a0:a1]
    def ra(old,new,cnt=1):
        nonlocal app
        n=app.count(old)
        if n!=cnt: sys.exit(f'app {lang}: {n}x {old[:120]!r}')
        app=app.replace(old,new)
    def rf(name,new):
        nonlocal app
        i=app.index('function '+name+'(');j={'about':lambda:app.index('\n\n',i),'openNta':lambda:app.index("\n$('#card').addEventListener",i)}.get(name,lambda:app.index('\nfunction',i+5))()
        app=app[:i]+new+app[j:]
    i=app.index('const MEAS={');j=app.index('const PCT=')
    RS=t('State Statistics Service of Ukraine estimate for 1 January 2022 (last official figure), shared out by the WorldPop 2025 grid of 100 m squares','Оцінка Держстату на 1 січня 2022 р. (остання офіційна цифра), розподілена за сіткою WorldPop 2025 зі сторінкою 100 м')
    CA=t('Churches and access','Церкви і доступність');PE=t('People','Населення');GR=t('Growth','Зростання')
    M=[('none',t('No colour (plain map)','Без кольору (проста мапа)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Індекс прогалин церковної присутності (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Два складники, кожен ранжовано 0–100 серед {NR} місцевостей з 1 000 і більше жителів, потім усереднено: жителі на церкву в межах 15 хвилин пішки і зростання. Вище = більша прогалина. Торкніться місцевості, щоб побачити діапазон місця"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Жителів на одну церкву в межах 15 хвилин пішки'),'',t('Two-step floating catchment on the Overture Maps street and path network, 1,200 m, from residents on the WorldPop grid. Above 50,000 means few residents can reach any church','Двоетапний плаваючий охоплювальний метод на мережі вулиць і доріжок Overture Maps, 1 200 м, від жителів за сіткою WorldPop. Понад 50 000 означає, що мало хто з жителів може дійти до будь-якої церкви'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Жителі без церкви з цієї мапи в межах 15 хвилин пішки, %'),'%',t('1,200 m on the street and path network from homes to churches on this map','1 200 м мережею вулиць і доріжок від помешкань до церков на цій мапі'),CA),
     ('walk',t('Average walk to the nearest church, metres','Середня відстань пішки до найближчої церкви, метри'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Середня відстань мережею від помешкань, зважена за жителями, не більше 5 км'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Церков на цій мапі на 10 000 жителів'),'',t('Churches placed in the area, residents on 1 January 2022','Церкви в місцевості, жителі на 1 січня 2022 р.'),CA),
     ('pop',t('Residents (1 January 2022, official estimate)','Жителі (1 січня 2022 р., офіційна оцінка)'),'',RS,PE),
     ('dens',t('Residents per km²','Жителів на км²'),'',RS+t('; area from the boundary','; площа за межею'),PE),
     ('kid',t('Children aged 0–14, %','Діти 0–14 років, %'),'%',t('WorldPop R2025A age grid for 2025 (a model, not a count)','Вікова сітка WorldPop R2025A на 2025 р. (модель, а не підрахунок)'),PE),
     ('old',t('Residents aged 65 and over, %','Жителі 65 років і старші, %'),'%',t('WorldPop R2025A age grid for 2025 (a model, not a count)','Вікова сітка WorldPop R2025A на 2025 р. (модель, а не підрахунок)'),PE),
     ('chg',t('Residents, change 2015–2025 (model)','Зміна кількості жителів, 2015–2025 (модель)'),'%',t('WorldPop R2025A 100 m grids for 2015 and 2025. The model lowers Kyiv as a whole by about 16% (wartime losses in the national total), so compare areas with each other. Blank where fewer than 1,000 lived there in 2015','Сітки WorldPop R2025A 100 м на 2015 і 2025 рр. Модель зменшує населення Києва загалом приблизно на 16% (воєнні втрати в загальнонаціональній цифрі), тож порівнюйте місцевості між собою. Порожньо, де 2015 р. жило менше 1 000 осіб'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+(LOC=='uk-UA'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[50.21,30.24],[50.59,30.83]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[49.9,29.9],[50.9,31.2]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: State Statistics Service of Ukraine, WorldPop, DESS register, Wikipedia «Храми Києва», Adventist and Baptist Union lists, Overture Maps, Wikidata','Дані: Держстат, WorldPop, реєстр ДЕСС, Вікіпедія «Храми Києва», переліки адвентистів і Союзу ЄХБ, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','біля будівлі церкви, як позначено в OpenStreetMap.'),
        'address':t('at the address in the church body’s list; not on OpenStreetMap yet.','за адресою з переліку церковного обʼєднання; в OpenStreetMap її ще немає.'),
        'street':t('on the street of the address in the church body’s list (the house number could not be placed); not on OpenStreetMap yet, so the dot may be a few hundred metres off.','на вулиці з адреси в переліку церковного обʼєднання (номер будинку знайти не вдалося); в OpenStreetMap її ще немає, тож точка може бути на кількасот метрів осторонь.'),
        'listing':t('at the place listed on Overture Maps (from Meta and Microsoft listings); no address is shown because the listing gives none that was checked.','у місці з Overture Maps (з даних Meta і Microsoft); адресу не показано, бо перевіреної адреси там немає.'),
        'village':t('at the coordinates given in the Wikipedia list of Kyiv churches.','за координатами зі списку храмів Києва у Вікіпедії.'),
        'none':t('not placed on the map.','не розміщено на мапі.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Залізнична станція')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Метро ')+"M$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/kyiv"+('/uk' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='kyiv_"+t('church_map','mapa_tserkov')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','два джерела')+"':'"+t('one source','одне джерело')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','станція')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its two parts','двох його складників'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Kyiv')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','два джерела')+"':'"+t('one source','одне джерело')+"'):k=='p'?(c.p=='building'?'"+t('building','будівля')+"':'"+t('listed address or place','адреса або місце з переліку')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','два джерела')+"':'"+t('one source','одне джерело')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*70900)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='uk-UA'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='uk-UA'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro stations only (','Лише станції метро (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','станцій')+"';")
    
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='kyiv_churches.csv'")
    rf('openCong',OPENCONG[lang] if ru else OPENCONG[lang].replace('<div class=\"hint\" lang=\"en\">','<div class=\"hint\" lang=\"uk\">'));rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open(SB+'uk_dict.py').read())
def uk_atoms(s,NA,NRES):
    RO={k.replace('__NA__',str(NA)).replace('__NRES__',str(NRES)):v.replace('__NA__',str(NA)).replace('__NRES__',str(NRES)) for k,v in UK.items()};RO_FIX=UK_FIX
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: RO.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in RO_FIX:
        if a not in s: print('UK_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'kyiv/data/';os.makedirs(P,exist_ok=True)
    with open(P+'kyiv_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','district','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'kyiv_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'kyiv_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','uk'):
        s,D,N,POP,RATE=build(lang)
        if lang=='uk': s=uk_atoms(s,len(D['nta']['features']),sum(1 for f in D['nta']['features'] if f['properties']['res']))
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('kyiv/uk/' if lang=='uk' else 'kyiv/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
