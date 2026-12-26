# Build churchmaps.org/prague (English) and /prague/cs/ (Czech) from the live Frankfurt English page (same layout and app).
# Czech: the five card/findings/method functions are written in Czech in pr_text.py, the remaining interface
# atoms are translated by cs_dict.py in pl_atoms().
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/pr/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23. prosince 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('C','Catholic','Katolíci','#7d3c98'),('O','Orthodox and Oriental Orthodox','Pravoslavní a orientální','#b23a3a'),('H','Czechoslovak Hussite','Církev československá husitská','#1f7a8c'),
 ('K','Old Catholic','Starokatolíci','#8a6d1f'),('E','Lutheran and Reformed (ČCE, Lutherans)','Evangelíci (ČCE, luteráni)','#2f6fb0'),('B','Church of Brethren','Církev bratrská','#0e8f6e'),
 ('P','Baptist','Baptisté','#d2691e'),('T','Pentecostal and charismatic','Letniční a charismatické','#c2185b'),('V','Other Protestant and evangelical','Jiné evangelikální a protestantské','#6b8e23'),
 ('A','Anglican','Anglikáni','#5c6bc0'),('D','Seventh-day Adventist','Adventisté sedmého dne','#2e8b57'),('X','Denomination not stated','Církev neuvedena','#9aa0a6')]
LANG_RU={'English':'angličtina','Korean':'korejština','Ukrainian':'ukrajinština','Russian':'ruština','Slovak':'slovenština','Romanian':'rumunština','Greek':'řečtina','Arabic (Coptic)':'arabština (koptové)','Armenian':'arménština','German':'němčina'}
SRC_EN={'aph':'Archdiocese of Prague catalogue','osm':'OpenStreetMap','wd':'Wikidata','cce':'Evangelical Church of Czech Brethren list','bjb':'Baptist Union list','sda':'Seventh-day Adventist Church list','sk':'Old Catholic Church list','ang':'St Clement’s Anglican-Episcopal Church','ov':'Overture Maps place listing'}
SRC_RU={'aph':'Katalog Arcibiskupství pražského','osm':'OpenStreetMap','wd':'Wikidata','cce':'Seznam sborů ČCE','bjb':'Seznam sborů BJB','sda':'Seznam sborů Církve adventistů sedmého dne','sk':'Seznam Starokatolické církve','ang':'Anglikánsko-episkopální kostel sv. Klimenta','ov':'Katalog míst Overture Maps'}
EV_PL={'Archdiocese of Prague catalogue (regular services)':'katalog Arcibiskupství pražského (pravidelné bohoslužby)','church body list or website':'seznam církve nebo web sboru','church body or website':'seznam církve nebo web sboru',
 'OpenStreetMap denomination tag':'značka církve v OpenStreetMap','OpenStreetMap name':'název v OpenStreetMap','list':'seznam církve','':''}
EV_EN={'list':'church body’s list','church body or website':'church body list or website'}
FLAT=re.compile(r'\b(byt|č\. ?b\.|kancelář)\s*\d',re.I)
def clean_addr(a):
    a=re.sub(r',?\s*\d{3}\s?\d{2}\s*Praha[\s\d–-]*[^,]*$','',a or '').strip(' ,');a=re.sub(r',?\s*(Praha|Prague)\s*$','',a).strip(' ,')
    if FLAT.search(a): return ''
    return a
LANGS=[('English',r'international|english|\bchurch\b|icf|rccg|christ embassy|dunamis|anglican|life tree|lighthouse|destiny|heart prague|faith community|esumc|ag prague|jesus is lord'),('Korean',r'korean|한인|한마음'),('Ukrainian',r'ukrajin|уцхв|filadelfia'),('Russian',r'виноград'),('Slovak',r'ecav'),('Romanian',r'român'),('Greek',r'ελλην'),('Arabic (Coptic)',r'koptsk'),('Armenian',r'arménsk')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('n_dir') or ''),re.I)]
def make_D(lang):
    ru=lang=='cs'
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
        den=(c.get('den_cs') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=c.get('n_dir') or c['n'] or c.get('en')
        if not nm: nm='Kostel (bez názvu v OpenStreetMap)' if ru else 'Church (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|seznam\.cz/|email\.cz|centrum\.cz/|facebook\.com/profile',w): w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=en,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else 'address',w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_PL.get(c.get('ev') or '',c.get('ev') or '') if ru else EV_EN.get(c.get('ev') or '',c.get('ev') or '')),lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if ru: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'build/pr_text.py').read());exec(open(W+'build/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','cs')};REFLINE={l:_rl(l) for l in ('en','cs')};OPENNTA={l:_on(l) for l in ('en','cs')};FINDINGS={l:_fi(l) for l in ('en','cs')};ABOUT={l:_ab(l) for l in ('en','cs')}
def build(lang):
    ru=lang=='cs';t=lambda en,r: r if ru else en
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
    me='/prague/cs/' if ru else '/prague/'
    TITLE=t('Prague church map: %s churches by area'%fN(N),'Mapa kostelů Prahy: %s kostelů podle území'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Prague, for churches, mission groups and researchers planning where to serve. All 22 administrative districts and {NA} neighbourhood areas with residents, growth since 2011, census faith figures, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Bezplatná mapa {fN(N)} křesťanských kostelů v Praze pro církve, misijní skupiny a výzkumníky, kteří plánují, kde sloužit. Všech 22 správních obvodů a {NA} území: obyvatelé, růst od roku 2011, víra podle sčítání, docházka ke kostelům a Index mezer v přítomnosti církve. Adresář se zdroji a popsanými mezerami.')
    DS=t('Prague Churches and City Data','Kostely a městská data Prahy')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Praha / Prague"},"temporalCoverage":"2011/2024",
         "distribution":[{"@type":"DataDownload","name":"prague_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/prague/data/prague_areas.csv"},{"@type":"DataDownload","name":"prague_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/prague/data/prague_churches.csv"},{"@type":"DataDownload","name":"prague_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/prague/data/prague_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","kostely Praha","farnosti","sbory","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="cs" href="https://churchmaps.org/prague/cs/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/prague/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/prague/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/prague.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="cs">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="cs_CZ">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Prague, Czech Republic: all 22 administrative districts, 57 city districts and {NA} neighbourhood areas, {POP/1e6:.2f} million residents at the end of 2024. Area colours show residents, density, population change since 2011 and 2021, the share not stating a Christian faith in the 2021 census, children, older people and residents born abroad, walking access to churches and a three-part Church Presence Gap Index.',
        f'Bezplatná otevřená mapa {fN(N)} křesťanských kostelů v Praze: všech 22 správních obvodů, 57 městských částí a {NA} území, {POP/1e6:.2f} mil. obyvatel na konci roku 2024. Barvy území ukazují počet obyvatel, hustotu, změnu počtu obyvatel od roku 2011 a 2021, podíl lidí neuvádějících při sčítání 2021 křesťanskou víru, děti, starší lidi a obyvatele narozené v zahraničí, docházku ke kostelům a třídílný Index mezer v přítomnosti církve.'.replace(f'{POP/1e6:.2f}',f'{POP/1e6:.2f}'.replace('.',',')))+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Je to adresář se zdroji a popsanými mezerami, ne soupis. Interaktivní mapa potřebuje JavaScript.')+
      '</p><p>'+t('Also: <a href="/prague/cs/">Česká verze</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Také: <a href="/prague/">English version</a> · <a href="/london/">mapa kostelů Londýna</a> · <a href="/">ChurchMaps</a>. Autor: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Prague Churches and <em>City Data</em>','Kostely a <em>městská data</em> Prahy')+' <span class="pv">'+t('Version','Verze')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/prague/cs/" hreflang="cs" lang="cs">Česky</a>',
        'Autor: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · adresář se zdroji a popsanými mezerami · '+DATE_RU+' · <a href="/prague/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Zobrazení')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Mapa</button><button data-v="find" aria-pressed="false">Zjištění</button>\n      <button data-v="table" aria-pressed="false">Tabulka</button><button data-v="about" aria-pressed="false">Metoda<span class="lg"> a zdroje</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/prague/cs/" hreflang="cs" lang="cs" title="Tato mapa česky">Česky</a>','<a class="uxcopy uxlang" id="uxlang" href="/prague/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Adresář se zdroji, ne soupis.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Archdiocese of Prague catalogue, OpenStreetMap, Wikidata, a church body’s list or a place listing) and <span id="ns"></span> from one source only. Catholic churches are those the Archdiocese lists with regular services. Only places of worship with a public address are shown; free churches that rent halls are the most often missing. Few dots in an area means “not collected”, not “no church”.',
        'Zobrazené kostely: <span id="ntot"></span>. Z nich <span id="nd"></span> potvrzují dva zdroje (katalog Arcibiskupství pražského, OpenStreetMap, Wikidata, seznam církve nebo katalog míst) a <span id="ns"></span> jen jeden. Katolické kostely jsou ty, které arcibiskupství uvádí s pravidelnými bohoslužbami. Zobrazena jsou jen místa bohoslužeb s veřejnou adresou; nejčastěji chybějí svobodné sbory v pronajatých sálech. Málo bodů v území znamená „nezjištěno“, ne „bez kostela“.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (cadastral areas)</option><option value="bor">22 administrative districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      'Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight: the share not stating a Christian faith in the 2021 census (city district), residents per church within a 15-minute walk, and growth. No deprivation figures are published for areas inside Prague, so London’s fourth part cannot be used. <a href="#" data-go="about">How the data is built</a></div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro and Esko suburban rail lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro and Esko stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, metro in the official line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Prague areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Prague"')
    if ru: s=s.replace('data-map="Prague"','data-map="Prague CS"')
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
    RS=t('ČSÚ (Czech Statistical Office): census 2021 1 km grid placed on residential buildings, scaled to city-district totals for 31 December 2024','ČSÚ: kilometrová síť SLDB 2021 rozdělená na obytné budovy a přizpůsobená počtu obyvatel městských částí k 31. 12. 2024')
    CA=t('Churches and access','Kostely a dostupnost');PE=t('People','Obyvatelé');GR=t('Growth','Růst');FA=t('Faith','Víra')
    GS=t('census 2021 1 km grid (Eurostat GEOSTAT), placed on residential buildings','kilometrová síť SLDB 2021 (Eurostat GEOSTAT), rozdělená na obytné budovy')
    M=[('none',t('No colour (plain map)','Bez barvy (obyčejná mapa)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Index mezer v přítomnosti církve (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: share not stating a Christian faith, residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Tři části, každá seřazená od 0 do 100 mezi {NR} územími s alespoň 1 000 obyvateli a pak zprůměrovaná: podíl neuvádějících křesťanskou víru, obyvatelé na kostel do 15 minut chůze a růst. Vyšší = větší mezera. Klepněte na území pro rozpětí pořadí"),'Church Presence Gap Index'),
     ('need',t('Not stating a Christian faith, % of census answers','Neuvádí křesťanskou víru, % odpovědí'),'%',t('ČSÚ census 2021 (SLDOBO22A), by city district: share of residents who answered the optional religion question and did not state a Christian church or belief. Every area in a city district shows the same value','ČSÚ, SLDB 2021 (SLDOBO22A), podle městských částí: podíl obyvatel, kteří odpověděli na nepovinnou otázku o víře a neuvedli křesťanskou církev ani víru. Každé území v městské části má stejnou hodnotu'),FA),
     ('ppc',t('Residents per church within a 15-minute walk','Obyvatel na kostel do 15 minut chůze'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Dvoukroková metoda plovoucí spádové oblasti (2SFCA) na síti cest OpenStreetMap, 1 200 m, od obyvatel rozdělených na budovy. Nad 50 000 znamená, že ke kostelu dojde jen málo obyvatel'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Obyvatelé bez kostela z této mapy do 15 minut chůze, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1 200 m po síti cest OpenStreetMap od domovů ke kostelům z této mapy'),CA),
     ('walk',t('Average walk to the nearest church, metres','Průměrná cesta k nejbližšímu kostelu, metry'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Průměr vzdálenosti po síti od domovů vážený počtem obyvatel, nejvýše 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kostely z této mapy na 10 000 obyvatel'),'',t('Churches placed in the area, residents on 31 December 2024','Kostely v území, obyvatelé k 31. 12. 2024'),CA),
     ('pop',t('Residents (31 December 2024)','Obyvatelé (31. 12. 2024)'),'',RS,PE),
     ('dens',t('Residents per km²','Obyvatel na km²'),'',RS+t('; area from the RÚIAN boundary','; rozloha podle hranice RÚIAN'),PE),
     ('kid',t('Children aged 0–14, %','Děti ve věku 0–14 let, %'),'%',GS,PE),
     ('old',t('Residents aged 65 and over, %','Obyvatelé ve věku 65 a více let, %'),'%',GS,PE),
     ('fb',t('Born outside the Czech Republic, %','Narození mimo Českou republiku, %'),'%',GS,PE),
     ('chg',t('Residents, change 2011–2021','Změna počtu obyvatel, 2011–2021'),'%',t('Census 2011 and 2021 grids placed on buildings and scaled to city-district totals. Blank where fewer than 1,000 lived there in 2011','Sítě SLDB 2011 a 2021 rozdělené na budovy a přizpůsobené součtům městských částí. Prázdné, kde v roce 2011 žilo méně než 1 000 lidí'),GR),
     ('chg21',t('Residents of the city district, change 2021–2024','Změna počtu obyvatel městské části, 2021–2024'),'%',t('ČSÚ, census 2021 and residents on 31 December 2024. A city-district figure: every area in a city district shows the same value','ČSÚ, SLDB 2021 a obyvatelé k 31. 12. 2024. Hodnota za městskou část: každé území v ní má stejnou'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old','fb','need'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='chg21')?(v>0?'+':'')+nf(v,1)+(LOC=='cs-CZ'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[49.94,14.22],[50.18,14.71]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[49.7,13.8],[50.4,15.1]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: ČSÚ, ČÚZK, Eurostat, Archdiocese of Prague, ČCE, BJB, Seventh-day Adventist Church, Old Catholic Church, Overture Maps, Wikidata','Data: ČSÚ, ČÚZK, Eurostat, Arcibiskupství pražské, ČCE, BJB, Církev adventistů s. d., Starokatolická církev, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','u budovy kostela podle OpenStreetMap.'),'address':t('at the address in the church body’s list, the place listing or on Wikidata; not on OpenStreetMap yet.','na adrese ze seznamu církve, katalogu míst nebo Wikidata; zatím není v OpenStreetMap.'),'none':t('not placed on the map.','neumístěno na mapě.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Railway station'?'"+t('Rail station','Železniční stanice')+"':s[3].replace(/\\bM([ABC])/g,'"+t('Metro ','Metro ')+"$1').replace(/\\bS(\\d+)/g,'Esko S$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/prague"+('/cs' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='prague_"+t('church_map','mapa_kostelu')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','dva zdroje')+"':'"+t('one source','jeden zdroj')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','stanice')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its three parts','jeho tří částí'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Prague')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','dva zdroje')+"':'"+t('one source','jeden zdroj')+"'):k=='p'?(c.p=='building'?'"+t('building','budova')+"':'"+t('listed address','adresa ze seznamu')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','dva zdroje')+"':'"+t('one source','jeden zdroj')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*71500)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='cs-CZ'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='cs-CZ'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro and Esko stations only (','Jen stanice metra a Esko (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stanic')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='prague_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open(W+'build/cs_dict.py').read())
def pl_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: PL.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in PL_FIX:
        if a not in s: print('CS_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'prague/data/';os.makedirs(P,exist_ok=True)
    with open(P+'prague_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','denomination','sources','address','administrative_district','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'prague_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'prague_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','administrative_district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','cs'):
        s,D,N,POP,RATE=build(lang)
        if lang=='cs': s=pl_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('prague/cs/' if lang=='cs' else 'prague/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
