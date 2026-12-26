# Build churchmaps.org/warsaw (English) and /warsaw/pl/ (Polish) from the live Frankfurt English page (same layout and app).
# Polish: the five card/findings/method functions are written in Polish in site_text.py, the remaining interface
# atoms are translated by pl_dict.py in pl_atoms().
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/wa/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23 grudnia 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('C','Catholic','Katolicy','#7d3c98'),('O','Orthodox','Prawosławni','#b23a3a'),('K','Old Catholic and Polish National Catholic','Starokatolicy i Polskokatolicki Kościół Narodowy','#8a6d1f'),
 ('L','Lutheran and Reformed','Luteranie i reformowani','#2f6fb0'),('P','Baptist','Baptyści','#d2691e'),('T','Pentecostal and charismatic','Zielonoświątkowcy i charyzmatycy','#c2185b'),
 ('V','Other Protestant and evangelical','Inni protestanci i ewangelikalni','#6b8e23'),('A','Anglican','Anglikanie','#5c6bc0'),('D','Seventh-day Adventist','Adwentyści dnia siódmego','#2e8b57'),('X','Denomination not stated','Wyznanie niepodane','#9aa0a6')]
LANG_RU={'English':'angielski','Korean':'koreański','Ukrainian':'ukraiński','Spanish':'hiszpański','Vietnamese':'wietnamski','Belarusian':'białoruski','Deaf (sign language)':'głusi (język migowy)'}
SRC_EN={'aw':'Archdiocese of Warsaw parish list','osm':'OpenStreetMap','wd':'Wikidata','bap':'Baptist Union of Poland list','kbw':'Church of God in Christ list','sda':'Seventh-day Adventist Church list','met':'Evangelical Methodist Church list','pk':'Polish Catholic Church list'}
SRC_RU={'aw':'Wykaz parafii Archidiecezji Warszawskiej','osm':'OpenStreetMap','wd':'Wikidata','bap':'Wykaz zborów Kościoła Chrześcijan Baptystów','kbw':'Wykaz zborów Kościoła Bożego w Chrystusie','sda':'Wykaz zborów Kościoła Adwentystów Dnia Siódmego','met':'Wykaz parafii Kościoła Ewangelicko-Metodystycznego','pk':'Wykaz parafii Kościoła Polskokatolickiego'}
EV_PL={'list':'wykaz Kościoła','OpenStreetMap denomination tag; diocese from the Vistula boundary':'znacznik wyznania w OpenStreetMap; diecezja według granicy na Wiśle',
 'OpenStreetMap denomination tag':'znacznik wyznania w OpenStreetMap','name and OpenStreetMap denomination tag':'nazwa i znacznik wyznania w OpenStreetMap',
 'OpenStreetMap operator tag and the church website':'znacznik operatora w OpenStreetMap i strona kościoła','church website z10.pl and Polish Wikipedia':'strona kościoła z10.pl i polska Wikipedia',
 'name: the Zachód community’s website says several Warsaw “Społeczność Chrześcijańska” churches belong to the Church of Christ':'nazwa: strona Społeczności Zachód podaje, że kilka warszawskich „Społeczności Chrześcijańskich” należy do Kościoła Chrystusowego',
 'church website schzachod.pl':'strona kościoła schzachod.pl','name':'nazwa','':''}
EV_EN={'list':'church body’s list'}
FLAT=re.compile(r'\b(m\.|lok\.|lokal|mieszk\.)\s*\d',re.I)
def clean_addr(a):
    a=re.sub(r',?\s*\d{2}-\d{3}\s*Warszawa','',a or '').strip(' ,');a=re.sub(r'^(ul\.|al\.)\s*','',a).strip()
    if FLAT.search(a): return ''
    return a
LANGS=[('English',r'international|english|\bchurch\b|icf|ekklesia|rccg|odkupionych'),('Korean',r'koreańsk'),('Ukrainian',r'ukraińsk|greckokatol'),('Spanish',r'hispan'),('Vietnamese',r'wietnam'),('Belarusian',r'białorus'),('Deaf (sign language)',r'głuch|niesłysz')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('n_dir') or ''),re.I)]
def make_D(lang):
    ru=lang=='pl'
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
        den=(c.get('den_pl') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=c['n'] or c.get('n_dir')
        if not nm: nm='Kościół (bez nazwy w OpenStreetMap)' if ru else 'Church (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|onet\.pl/|wp\.pl/|o2\.pl/|interia|facebook\.com/profile',w): w=''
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
exec(open(W+'build/site_text.py').read());exec(open(W+'build/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','pl')};REFLINE={l:_rl(l) for l in ('en','pl')};OPENNTA={l:_on(l) for l in ('en','pl')};FINDINGS={l:_fi(l) for l in ('en','pl')};ABOUT={l:_ab(l) for l in ('en','pl')}
def build(lang):
    ru=lang=='pl';t=lambda en,r: r if ru else en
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
    me='/warsaw/pl/' if ru else '/warsaw/'
    TITLE=t('Warsaw church map: %s churches by area'%fN(N),'Mapa kościołów Warszawy: %s kościołów według obszarów'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Warsaw, for churches, mission groups and researchers planning where to serve. All 18 districts and {NA} neighbourhood areas with 2025 residents, growth since 2011, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Bezpłatna mapa {fN(N)} chrześcijańskich kościołów Warszawy dla Kościołów, misji i badaczy, którzy planują, gdzie służyć. Wszystkie 18 dzielnic i {NA} obszarów MSI: mieszkańcy w 2025 r., wzrost od 2011 r., dojście pieszo do kościołów i wskaźnik luki obecności Kościoła (Church Presence Gap Index). Katalog ze źródłami i opisanymi lukami.')
    DS=t('Warsaw Churches and City Data','Kościoły i dane miejskie Warszawy')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Warszawa / Warsaw"},"temporalCoverage":"2011/2025",
         "distribution":[{"@type":"DataDownload","name":"warsaw_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/warsaw/data/warsaw_areas.csv"},{"@type":"DataDownload","name":"warsaw_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/warsaw/data/warsaw_churches.csv"},{"@type":"DataDownload","name":"warsaw_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/warsaw/data/warsaw_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","kościoły Warszawy","parafie","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="pl" href="https://churchmaps.org/warsaw/pl/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/warsaw/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/warsaw/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/warsaw.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="pl">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="pl_PL">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Warsaw, Poland: all 18 districts and {NA} neighbourhood areas of the City Information System (MSI), {POP/1e6:.2f} million residents in 2025. Area colours show residents, density, population change since 2011 and 2021, children and older people, walking access to churches and a two-part Church Presence Gap Index.',
        f'Bezpłatna, otwarta mapa {fN(N)} chrześcijańskich kościołów Warszawy: wszystkie 18 dzielnic i {NA} obszarów Miejskiego Systemu Informacji (MSI), {POP/1e6:.2f} mln mieszkańców w 2025 r. Kolor obszarów pokazuje liczbę mieszkańców, gęstość, zmianę liczby ludności od 2011 i 2021 r., dzieci i osoby starsze, dojście pieszo do kościołów oraz dwuczęściowy wskaźnik luki obecności Kościoła.'.replace(f'{POP/1e6:.2f}',f'{POP/1e6:.2f}'.replace('.',',')))+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','To katalog ze źródłami i opisanymi lukami, a nie spis. Mapa interaktywna wymaga JavaScriptu.')+
      '</p><p>'+t('Also: <a href="/warsaw/pl/">Wersja polska</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Także: <a href="/warsaw/">English version</a> · <a href="/london/">mapa kościołów Londynu</a> · <a href="/">ChurchMaps</a>. Autor: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Warsaw Churches and <em>City Data</em>','Kościoły i <em>dane miejskie</em> Warszawy')+' <span class="pv">'+t('Version','Wersja')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/warsaw/pl/" hreflang="pl" lang="pl">Polski</a>',
        'Autor: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · katalog ze źródłami i opisanymi lukami · '+DATE_RU+' · <a href="/warsaw/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Widok')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Mapa</button><button data-v="find" aria-pressed="false">Wnioski</button>\n      <button data-v="table" aria-pressed="false">Tabela</button><button data-v="about" aria-pressed="false">Metoda<span class="lg"> i źródła</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/warsaw/pl/" hreflang="pl" lang="pl" title="Ta mapa po polsku">Polski</a>','<a class="uxcopy uxlang" id="uxlang" href="/warsaw/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Katalog ze źródłami, a nie spis.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Archdiocese of Warsaw parish list, OpenStreetMap, Wikidata or a church body’s list) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. Right-bank Catholic parishes rest on OpenStreetMap, and Protestant churches that rent halls are the most often missing. Few dots in an area means “not collected”, not “no church”. Poland publishes religion figures only for the whole city.',
        'Pokazane kościoły: <span id="ntot"></span>. Z nich <span id="nd"></span> potwierdzają dwa źródła (wykaz parafii Archidiecezji Warszawskiej, OpenStreetMap, Wikidata lub wykaz Kościoła), a <span id="ns"></span> tylko jedno. Pokazane są tylko miejsca kultu z publicznie podanym adresem. Prawobrzeżne parafie katolickie opierają się na OpenStreetMap, a najczęściej brakuje zborów protestanckich wynajmujących sale. Mało punktów na obszarze oznacza „nie zebrano”, a nie „nie ma kościoła”. Dane o wyznaniu GUS podaje tylko dla całego miasta.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (MSI)</option><option value="bor">18 districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      'Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with two parts of equal weight (residents per church within a 15-minute walk, and growth). Poland publishes religion figures only for the whole city and no deprivation figures for areas, so London’s parts “not Christian” and “deprivation” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro and SKM rapid rail lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro and SKM stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official ZTM line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Warsaw areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Warsaw"')
    if ru: s=s.replace('data-map="Warsaw"','data-map="Warsaw PL"')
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
    RS=t('GUS (Statistics Poland): 2021 census 1 km grid placed on residential buildings, scaled to district totals for 31 December 2025 (Local Data Bank)','GUS: siatka 1 km z NSP 2021 rozłożona na budynki mieszkalne i dopasowana do liczby ludności dzielnic na 31 grudnia 2025 r. (Bank Danych Lokalnych)')
    CA=t('Churches and access','Kościoły i dostępność');PE=t('People','Ludność');GR=t('Growth','Wzrost')
    M=[('none',t('No colour (plain map)','Bez koloru (zwykła mapa)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Wskaźnik luki obecności Kościoła (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Dwie części, każda uszeregowana od 0 do 100 wśród {NR} obszarów z co najmniej 1000 mieszkańców, potem uśrednione: mieszkańcy na kościół w zasięgu 15 minut pieszo oraz wzrost. Wyżej = większa luka. Dotknij obszaru, aby zobaczyć zakres jego miejsca"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Mieszkańcy na kościół w zasięgu 15 minut pieszo'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Dwustopniowa metoda pływającego obszaru (2SFCA) na sieci ścieżek OpenStreetMap, 1200 m, od mieszkańców rozłożonych na budynki. Powyżej 50 000 oznacza, że niewielu mieszkańców może dojść do jakiegokolwiek kościoła'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Mieszkańcy bez kościoła z tej mapy w zasięgu 15 minut pieszo, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1200 m po sieci ścieżek OpenStreetMap od domów do kościołów z tej mapy'),CA),
     ('walk',t('Average walk to the nearest church, metres','Średnia droga do najbliższego kościoła, metry'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Średnia odległość sieciowa od domów, ważona liczbą mieszkańców, maksymalnie 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kościoły z tej mapy na 10 000 mieszkańców'),'',t('Churches placed in the area, residents on 31 December 2025','Kościoły na obszarze, mieszkańcy na 31 grudnia 2025 r.'),CA),
     ('pop',t('Residents (31 December 2025)','Mieszkańcy (31 grudnia 2025 r.)'),'',RS,PE),
     ('dens',t('Residents per km²','Mieszkańcy na km²'),'',RS+t('; area from the OpenStreetMap boundary','; powierzchnia według granicy z OpenStreetMap'),PE),
     ('kid',t('Children aged 0–14, %','Dzieci w wieku 0–14 lat, %'),'%',t('GUS 2021 census 1 km grid, placed on residential buildings','Siatka 1 km GUS z NSP 2021, rozłożona na budynki mieszkalne'),PE),
     ('old',t('Residents aged 65 and over, %','Mieszkańcy w wieku 65 lat i więcej, %'),'%',t('GUS 2021 census 1 km grid, placed on residential buildings','Siatka 1 km GUS z NSP 2021, rozłożona na budynki mieszkalne'),PE),
     ('chg',t('Residents, change 2011–2021','Zmiana liczby mieszkańców, 2011–2021'),'%',t('GUS 2011 and 2021 census grids placed on buildings and scaled to district totals. Blank where fewer than 1,000 lived there in 2011','Siatki GUS z NSP 2011 i 2021 rozłożone na budynki i dopasowane do liczby ludności dzielnic. Puste, gdy w 2011 r. mieszkało tu mniej niż 1000 osób'),GR),
     ('chg21',t('Residents of the district, change 2021–2025','Zmiana liczby mieszkańców dzielnicy, 2021–2025'),'%',t('GUS Local Data Bank, residents on 31 December 2021 and 2025. A district figure: every area in a district shows the same value','Bank Danych Lokalnych GUS, ludność na 31 grudnia 2021 i 2025 r. Wartość dla dzielnicy: każdy obszar w dzielnicy ma tę samą'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='chg21')?(v>0?'+':'')+nf(v,1)+(LOC=='pl-PL'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[52.09,20.85],[52.37,21.28]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[51.9,20.4],[52.6,21.8]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: GUS, Archdiocese of Warsaw, Baptist Union of Poland, Church of God in Christ, Seventh-day Adventist Church, Wikidata','Dane: GUS, Archidiecezja Warszawska, Kościół Chrześcijan Baptystów, Kościół Boży w Chrystusie, Kościół Adwentystów Dnia Siódmego, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','przy budynku kościoła, jak w OpenStreetMap.'),'address':t('at the address in the church body’s list or on Wikidata; not on OpenStreetMap yet.','pod adresem z wykazu Kościoła lub z Wikidata; jeszcze nie ma go w OpenStreetMap.'),'none':t('not placed on the map.','nie umieszczono na mapie.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Stacja kolejowa')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Metro ')+"M$1').replace(/\\bS(\\d+)/g,'SKM S$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/warsaw"+('/pl' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='warsaw_"+t('church_map','mapa_kosciolow')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','dwa źródła')+"':'"+t('one source','jedno źródło')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','stacja')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its two parts','jego dwóch części'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Warsaw')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','dwa źródła')+"':'"+t('one source','jedno źródło')+"'):k=='p'?(c.p=='building'?'"+t('building','budynek')+"':'"+t('listed address','adres z wykazu')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','dwa źródła')+"':'"+t('one source','jedno źródło')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*68300)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='pl-PL'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='pl-PL'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro and SKM stations only (','Tylko stacje metra i SKM (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stacji')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='warsaw_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open(W+'build/pl_dict.py').read())
def pl_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: PL.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in PL_FIX:
        if a not in s: print('PL_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'warsaw/data/';os.makedirs(P,exist_ok=True)
    with open(P+'warsaw_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','district','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'warsaw_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'warsaw_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','pl'):
        s,D,N,POP,RATE=build(lang)
        if lang=='pl': s=pl_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('warsaw/pl/' if lang=='pl' else 'warsaw/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
