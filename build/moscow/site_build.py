# Build churchmaps.org/moscow (English) and /moscow/ru/ (Russian) from the live Frankfurt English page (same layout and app).
# Russian: the five card/findings/method functions are written in Russian here (site_text.py), the remaining interface
# atoms are translated by ru_dict.py in ru_page.py.
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/mo/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23 декабря 2026 г.';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('R','Russian Orthodox Church','Русская православная церковь','#b23a3a'),('B','Old Believers','Старообрядцы','#8a6d1f'),('O','Other Orthodox and Oriental','Другие православные и древневосточные','#c27c0e'),
 ('C','Catholic','Католики','#7d3c98'),('L','Lutheran','Лютеране','#2f6fb0'),('A','Anglican','Англикане','#5c6bc0'),('P','Baptist (Evangelical Christians-Baptists)','Баптисты (евангельские христиане-баптисты)','#d2691e'),
 ('T','Pentecostal and charismatic','Пятидесятники и харизматы','#c2185b'),('V','Other Protestant and evangelical','Другие протестанты и евангельские церкви','#6b8e23'),
 ('D','Seventh-day Adventist','Адвентисты седьмого дня','#2e8b57'),('X','Denomination not stated','Деноминация не указана','#9aa0a6')]
LANG_RU={'English':'английский','Korean':'корейский','Armenian':'армянский','Georgian':'грузинский','Serbian':'сербский','Bulgarian':'болгарский','Assyrian':'ассирийский','German':'немецкий','Polish':'польский','French':'французский','Deaf (sign language)':'глухие (жестовый язык)'}
SRC_EN={'mp':'Moscow City Diocese parish map','osm':'OpenStreetMap','wd':'Wikidata','bap':'Russian Union of Evangelical Christians-Baptists list','cat':'Catholic Archdiocese of Moscow parish list','sda':'Moscow Adventist Conference list'}
SRC_RU={'mp':'Карта приходов Московской (городской) епархии','osm':'OpenStreetMap','wd':'Wikidata','bap':'Список церквей Российского союза ЕХБ','cat':'Список приходов Архиепархии Божией Матери в Москве','sda':'Список общин Московского объединения адвентистов'}
FLAT=re.compile(r'\bкв\.?\s*\d|квартира|офис|оф\.\s*\d',re.I)
def clean_addr(a):
    a=re.sub(r'^\s*\d{6},?\s*','',a or '');a=re.sub(r'^(Россия,?\s*)?(г\.\s*)?Москва,?\s*','',a.strip(),flags=re.I).strip(' ,')
    if FLAT.search(a): return ''
    return a
VIC={'Центральное':'Central','Северное':'Northern','Северо-Восточное':'North-Eastern','Восточное':'Eastern','Юго-Восточное':'South-Eastern','Южное':'Southern','Юго-Западное':'South-Western','Западное':'Western','Северо-Западное':'North-Western'}
TL=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',['a','b','v','g','d','e','yo','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','y','','e','yu','ya']))
def tr(w):
    w=re.sub(r'ое\b','oye',w);w=re.sub(r'ий\b','iy',w);w=re.sub(r'ая\b','aya',w)
    o=''.join(TL.get(ch.lower(),ch) if ch.lower() in TL else ch for ch in w)
    return re.sub(r'(^|[\s(-])([a-z])',lambda m:m.group(1)+m.group(2).upper(),o)
def en_vic(x):
    x=x.replace('Московская (городская) епархия','Moscow City Diocese').replace('Московская епархия','Moscow City Diocese')
    x=x.replace('Викариатство Новых территорий','New Territories vicariate')
    x=re.sub(r'(?i)благочиние ставропигиальных приходов и патриарших подворий московской области','Deanery of stauropegial parishes and Patriarchal podvoriya in Moscow Oblast',x)
    x=re.sub(r'(\S+) викариатство',lambda m:VIC.get(m.group(1),tr(m.group(1)))+' vicariate',x)
    x=re.sub(r'(\S+) благочиние',lambda m:tr(m.group(1))+' deanery',x)
    return tr(x) if re.search('[а-яА-Я]',x) else x
def make_D(lang):
    ru=lang=='ru'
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
        den=(c.get('den_ru') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        if not ru and den.startswith('Russian Orthodox Church – '):
            den='Russian Orthodox Church – '+en_vic(den.split(' – ',1)[1])
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=c.get('n_dir') or c.get('n_mp') or c['n']
        if not nm:
            nm={'R':'Православный храм','B':'Старообрядческий храм'}.get(c['g'],'Церковь')+' (без названия на OpenStreetMap)' if ru else {'R':'Orthodox church','B':'Old Believer church'}.get(c['g'],'Church')+' (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=B['langs'].get(c['ids'][0],[]);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yandex\.ru/|mail\.ru|vk\.com/id',w): w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=en,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else 'address',w=w,t=t,tb='tag',ti='d' if two else 's',ev='',lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if ru: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'build/site_text.py').read());exec(open(W+'build/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','ru')};REFLINE={l:_rl(l) for l in ('en','ru')};OPENNTA={l:_on(l) for l in ('en','ru')};FINDINGS={l:_fi(l) for l in ('en','ru')};ABOUT={l:_ab(l) for l in ('en','ru')}
def build(lang):
    ru=lang=='ru';t=lambda en,r: r if ru else en
    src=open(W+'fr_en_nodata.html').read()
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
    me='/moscow/ru/' if ru else '/moscow/'
    TITLE=t('Moscow church map: %s churches by district'%fN(N),'Карта храмов Москвы: %s храмов и церквей по районам'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Moscow, for churches, mission groups and researchers planning where to serve. All 12 okrugs and 132 districts with 2025 residents, growth since 2010, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Бесплатная карта {fN(N)} христианских храмов и церквей Москвы для церквей, миссий и исследователей, которые решают, где служить. Все 12 округов и 132 района: жители в 2025 году, рост с 2010 года, пешая доступность храмов и индекс нехватки церквей (Church Presence Gap Index). Справочник с указанием источников и пробелов.')
    DS=t('Moscow Churches and City Data','Храмы и городские данные Москвы')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Москва / Moscow"},"temporalCoverage":"2010/2025",
         "distribution":[{"@type":"DataDownload","name":"moscow_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/moscow/data/moscow_areas.csv"},{"@type":"DataDownload","name":"moscow_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/moscow/data/moscow_churches.csv"},{"@type":"DataDownload","name":"moscow_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/moscow/data/moscow_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","храмы Москвы","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="ru" href="https://churchmaps.org/moscow/ru/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/moscow/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/moscow/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/moscow.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="ru">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="ru_RU">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Moscow, Russia: all 12 administrative okrugs and 132 districts, {POP/1e6:.2f} million residents on 1 January 2025. Area colours show residents, density, population change since 2010 and 2021, walking access to churches and a two-part Church Presence Gap Index.',
        f'Бесплатная открытая карта {fN(N)} христианских храмов и церквей Москвы: все 12 административных округов и 132 района, {POP/1e6:.2f} млн жителей на 1 января 2025 года. Цвет районов показывает число жителей, плотность, изменение населения с 2010 и 2021 года, пешую доступность храмов и двухчастный индекс нехватки церквей.'.replace('13.27','13,27'))+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Это справочник с указанием источников и пробелов, а не перепись. Для интерактивной карты нужен JavaScript.')+
      '</p><p>'+t('Also: <a href="/moscow/ru/">Русская версия</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Также: <a href="/moscow/">English version</a> · <a href="/london/">карта церквей Лондона</a> · <a href="/">ChurchMaps</a>. Автор: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Moscow Churches and <em>City Data</em>','Храмы и <em>городские данные</em> Москвы')+' <span class="pv">'+t('Version','Версия')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/moscow/ru/" hreflang="ru" lang="ru">Русский</a>',
        'Автор: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · справочник с указанием источников и пробелов · '+DATE_RU+' · <a href="/moscow/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Вид')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Карта</button><button data-v="find" aria-pressed="false">Выводы</button>\n      <button data-v="table" aria-pressed="false">Таблица</button><button data-v="about" aria-pressed="false">Метод<span class="lg"> и источники</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/moscow/ru/" hreflang="ru" lang="ru" title="Эта карта на русском языке">Русский</a>','<a class="uxcopy uxlang" id="uxlang" href="/moscow/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Справочник с источниками, а не перепись.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Moscow City Diocese parish map, OpenStreetMap, Wikidata or a church body’s list) and <span id="ns"></span> from one source only. Only publicly listed places of worship are shown. Protestant churches that rent halls are the most often missing. Few dots in an area means “not collected”, not “no church”. Russia publishes no religion figures for districts.',
        'Показано храмов и церквей: <span id="ntot"></span>. Из них <span id="nd"></span> подтверждены двумя источниками (карта приходов Московской епархии, OpenStreetMap, Wikidata или список церковного союза), <span id="ns"></span> — одним. Показаны только места богослужения, адрес которых опубликован открыто. Чаще всего не хватает протестантских церквей, арендующих залы. Мало точек в районе означает «не собрано», а не «церкви нет». Данных о религии по районам в России не публикуют.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Okrug</label>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and district, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the districts</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' districts by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} districts</option><option value="bor">12 okrugs (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> districts that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      'Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with two parts of equal weight (residents per church within a 15-minute walk, and growth). Russia publishes no religion or deprivation figures for districts, so London’s parts “not Christian” and “deprivation” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> Okrug outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> Okrug names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro, Central Circle (MCC) and Central Diameters (MCD)</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Stations on Metro, MCC and MCD lines only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official line colours.</div>\n    </div></div>\n  '+s[j:]
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Moscow districts and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Moscow"'+(' RU' if False else ''))
    if ru: s=s.replace('data-map="Moscow"','data-map="Moscow RU"')
    s=s.replace('<option value="b">Sort: district</option>','<option value="b">Sort: okrug</option>').replace('<option value="nt">Sort: area</option>','<option value="nt">Sort: district</option>')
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
    RS=t('Rosstat via citypopulation.de: estimate for 1 January 2025','Росстат (через citypopulation.de): оценка на 1 января 2025 г.')
    CA=t('Churches and access','Храмы и доступность');PE=t('People','Население');GR=t('Growth','Рост')
    M=[('none',t('No colour (plain map)','Без цвета (простая карта)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Индекс нехватки церквей (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} districts with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Две части, каждая ранжирована от 0 до 100 среди {NR} районов с населением от 1000 человек, затем усреднена: жители на один храм в 15 минутах ходьбы и рост населения. Выше — больше нехватка. Нажмите на район, чтобы увидеть диапазон его ранга"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Жителей на один храм в 15 минутах ходьбы'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Двухшаговый метод плавающего охвата (2SFCA) по пешеходной сети OpenStreetMap, 1200 м, от жителей, размещённых по жилым домам. Больше 50 000 — до храма мало кто может дойти'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Жители без храма с этой карты в 15 минутах ходьбы, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1200 м по пешеходной сети OpenStreetMap от домов до храмов этой карты'),CA),
     ('walk',t('Average walk to the nearest church, metres','Средний путь до ближайшего храма, м'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Среднее расстояние по сети от домов, взвешенное по числу жителей, не более 5 км'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Храмов этой карты на 10 000 жителей'),'',t('Churches placed in the district, residents on 1 January 2025','Храмы в районе, жители на 1 января 2025 г.'),CA),
     ('pop',t('Residents (1 January 2025)','Жители (1 января 2025 г.)'),'',RS,PE),
     ('dens',t('Residents per km²','Жителей на км²'),'',RS+t('; area from the OpenStreetMap boundary','; площадь по границе OpenStreetMap'),PE),
     ('chg',t('Residents, change 2010–2025','Изменение числа жителей, 2010–2025'),'%',t('Census of 14 October 2010 and estimate for 1 January 2025 (Rosstat via citypopulation.de). Blank where fewer than 1,000 lived there in 2010','Перепись 14 октября 2010 г. и оценка на 1 января 2025 г. (Росстат через citypopulation.de). Пусто, если в 2010 г. жило меньше 1000 человек'),GR),
     ('chg21',t('Residents, change 2021–2025','Изменение числа жителей, 2021–2025'),'%',t('Census of 1 October 2021 and estimate for 1 January 2025 (Rosstat via citypopulation.de)','Перепись 1 октября 2021 г. и оценка на 1 января 2025 г. (Росстат через citypopulation.de)'),GR),
     ('chg02',t('Residents, change 2002–2025','Изменение числа жителей, 2002–2025'),'%',t('Census of 9 October 2002 and estimate for 1 January 2025 (Rosstat via citypopulation.de). Blank where the figure is not published','Перепись 9 октября 2002 г. и оценка на 1 января 2025 г. (Росстат через citypopulation.de). Пусто, если данных нет'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','chg02'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='chg21'||k=='chg02')?(v>0?'+':'')+nf(v,1)+(LOC=='ru-RU'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[55.14,36.80],[56.03,37.97]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[54.8,36.2],[56.4,38.6]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data','Данные')+": Rosstat via citypopulation.de, Moscow City Diocese, RUECB, Catholic Archdiocese of Moscow, Moscow Adventist Conference, Wikidata, © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','у здания храма, как оно отмечено на OpenStreetMap.'),'address':t('at the point given by the Moscow City Diocese map or at the address in the church body’s list; not on OpenStreetMap yet.','в точке карты Московской епархии или по адресу из списка церковного союза; на OpenStreetMap пока нет.'),'none':t('not placed on the map.','не нанесено на карту.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Железнодорожная станция')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Метро ')+"$1').replace(/\\bMCC\\b/,'"+t('MCC','МЦК')+"'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"\[\['#fd','[^']*'\],\['#ft','[^']*'\],\['#fb','[^']*'\]","[['#fd','Family'],['#ft','Evidence'],['#fb','Okrug']",app,1)
    app=re.sub(r"\(S\.unit=='bor'\?'[^']*':'[^']*'\)","(S.unit=='bor'?'Okrugs: ':'Districts: ')",app,1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/moscow"+('/ru' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='moscow_"+t('church_map','karta_hramov')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','два источника')+"':'"+t('one source','один источник')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','станция')+"</span>'",app,1)
    ra("BORO.length+' districts</button>","BORO.length+' "+t('okrugs','округов')+"</button>")
    app=app.replace("length+' areas</button>","length+' "+t('districts','района')+"</button>")
    app=app.replace("District figures are residents-weighted means of their areas.",t("Okrug figures are residents-weighted means of their districts.","Значения по округам — средние по их районам, взвешенные по числу жителей."))
    app=app.replace('of its four parts',t('of its two parts','двух его частей'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Moscow')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','два источника')+"':'"+t('one source','один источник')+"'):k=='p'?(c.p=='building'?'"+t('building','здание')+"':'"+t('listed address','адрес из списка')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','два источника')+"':'"+t('one source','один источник')+"'",app)
    app=re.sub(r"\['b','District'\]","['b','"+t('Okrug','Округ')+"']",app)
    app=re.sub(r"\['nt','Area'\]","['nt','"+t('District','Район')+"']",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*62650)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='ru-RU'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='ru-RU'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro, MCC and MCD stations only (','Только станции метро, МЦК и МЦД (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','станций')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='moscow_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open('/tmp/mo/build/ru_dict.py').read())
def ru_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: RU.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in [('Более тёмные районы имеют <b>higher</b> figure.','Чем темнее район, тем <b>выше</b> значение.'),("'Darker = higher. '","'Темнее — выше. '"),
        ("+' of '+n+'","+' из '+n+'"),("' храмов показано'","' храмов показаны'"),("toLocaleString(LOC)+' m'","toLocaleString(LOC)+' м'"),
        ("toLocaleString(LOC)+' of ':''","toLocaleString(LOC)+' из ':''"),("toLocaleString(LOC)+' churches';","toLocaleString(LOC)+' храмов';"),
        ("(s[3]>1?'buildings':'building')","'зд.'")]:
        assert a in s,a
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'moscow/data/';os.makedirs(P,exist_ok=True)
    with open(P+'moscow_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','okrug','district','placed','evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'moscow_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'moscow_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['district_id','district','okrug']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','ru'):
        s,D,N,POP,RATE=build(lang)
        if lang=='ru': s=ru_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('moscow/ru/' if lang=='ru' else 'moscow/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
