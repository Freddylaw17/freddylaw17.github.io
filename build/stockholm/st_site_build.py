# Build churchmaps.org/stockholm (English) and /stockholm/sv/ (Swedish) from the live Frankfurt English page (same layout and app).
# Swedish: the five card/findings/method functions are written in Swedish in st_site_text.py, the remaining interface
# atoms are translated by sv_dict.py in sv_atoms().
import json,re,sys,os,csv,math
R='/home/user/root/';W='/tmp/st/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23 december 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('S','Church of Sweden','Svenska kyrkan','#2f6fb0'),('C','Catholic','Katolska','#7d3c98'),('O','Orthodox and Oriental Orthodox','Ortodoxa och orientaliskt ortodoxa','#b23a3a'),
 ('U','Uniting Church in Sweden','Equmeniakyrkan','#e08a1e'),('T','Pentecostal and charismatic','Pingst och karismatiska','#c2185b'),('P','Baptist','Baptister','#8a5a2b'),
 ('V','Other Protestant and evangelical','Andra protestantiska och evangeliska','#6b8e23'),('L','Other Lutheran','Andra lutherska','#5fa8d3'),('A','Anglican','Anglikanska','#5c6bc0'),('D','Seventh-day Adventist','Sjundedags adventister','#2e8b57'),('X','Denomination not stated','Samfund ej angivet','#9aa0a6')]
LANG_RU={'English':'engelska','Finnish':'finska','German':'tyska','Norwegian':'norska','Spanish':'spanska','Eritrean (Tigrinya)':'eritreanska (tigrinja)','Ethiopian (Amharic, Oromo)':'etiopiska (amhariska, oromo)','Arabic and Syriac':'arabiska och syriska','Serbian':'serbiska','Greek':'grekiska','Russian':'ryska','Romanian':'rumänska','Bulgarian':'bulgariska','French':'franska','Coptic (Egyptian)':'koptiska (egyptiska)'}
SRC_EN={'osm':'OpenStreetMap','wd':'Wikidata','ov':'Overture Maps place listing'}
SRC_RU={'osm':'OpenStreetMap','wd':'Wikidata','ov':'platslista från Overture Maps'}
EV_PL={'OpenStreetMap denomination tag':'samfundstagg i OpenStreetMap','church body or website':'samfundet eller församlingens webbplats','Wikidata and church body':'Wikidata och samfundet','name and listing':'namn och platslista','':''}
EV_EN={}
def clean_addr(a):
    a=re.sub(r',?\s*\d{3}\s?\d{2}\s*(Stockholm|Bromma|Enskede|Hägersten|Spånga|Kista|Älvsjö|Farsta|Skärholmen|Johanneshov|Bandhagen|Hässelby|Vällingby|Årsta|Skarpnäck|Solna)?','',a or '').strip(' ,')
    if re.search(r'\b(lgh|lägenhet|c/o|box)\b',a,re.I): return ''
    return a
LANGS=[('English',r'international|\bchurch\b|hillsong|calvary|rccg|pentecost|anglican|engelska|grace'),('Finnish',r'finsk|suomi|nikolai'),('German',r'tyska kyrkan|deutsch'),('Norwegian',r'norske|kirke|märtha'),
 ('Spanish',r'iglesia|misi[oó]n|redimida|hispan|redcristo'),('Eritrean (Tigrinya)',r'eritre'),('Ethiopian (Amharic, Oromo)',r'etiop|medhanealem|yewongel|kebron|oromo'),('Arabic and Syriac',r'syrisk|syriansk|marouns|kaldeisk'),
 ('Coptic (Egyptian)',r'kopt|coptic'),('Serbian',r'serbisk|sava'),('Greek',r'georgios|grekisk'),('Russian',r'ryska'),('Romanian',r'rumänsk'),('Bulgarian',r'kristi förklarings'),('French',r'franska')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('den') or ''),re.I)]
def make_D(lang):
    ru=lang=='sv'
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
        den=(c.get('den_sv') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=c['n'] or c.get('n_dir')
        if not nm: nm='Kyrka (namn saknas)' if ru else 'Church (no name given)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|outlook|telia\.com|facebook\.com/profile|youtube|linktr|resrobot|wikipedia|biblioteket',w): w=''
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
exec(open(W+'build/st_site_text.py').read());exec(open(W+'build/st_facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','sv')};REFLINE={l:_rl(l) for l in ('en','sv')};OPENNTA={l:_on(l) for l in ('en','sv')};FINDINGS={l:_fi(l) for l in ('en','sv')};ABOUT={l:_ab(l) for l in ('en','sv')}
def build(lang):
    ru=lang=='sv';t=lambda en,r: r if ru else en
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
    me='/stockholm/sv/' if ru else '/stockholm/'
    TITLE=t('Stockholm church map: %s churches by area'%fN(N),'Karta över Stockholms kyrkor: %s kyrkor per område'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Stockholm, for churches, mission groups and researchers planning where to serve. All 11 district areas and {NA} neighbourhoods with 2025 residents, growth since 2015, economic standard, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Fri karta över {fN(N)} kristna kyrkor i Stockholm för kyrkor, missionsorganisationer och forskare som planerar var de ska verka. Alla 11 stadsdelsområden och {NA} områden med folkmängd 2025, tillväxt sedan 2015, ekonomisk standard, gångavstånd till kyrkor och ett Church Presence Gap Index. En förteckning med källor och redovisade luckor.')
    DS=t('Stockholm Churches and City Data','Stockholms kyrkor och stadsdata')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Stockholm"},"temporalCoverage":"2015/2025",
         "distribution":[{"@type":"DataDownload","name":"stockholm_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/stockholm/data/stockholm_areas.csv"},{"@type":"DataDownload","name":"stockholm_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/stockholm/data/stockholm_churches.csv"},{"@type":"DataDownload","name":"stockholm_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/stockholm/data/stockholm_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","kyrkor i Stockholm","församlingar","frikyrkor","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="sv" href="https://churchmaps.org/stockholm/sv/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/stockholm/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/stockholm/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/stockholm.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="sv">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="sv_SE">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    P2=f'{POP/1e6:.2f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Stockholm, Sweden: all 11 district areas and {NA} neighbourhoods (RegSO areas of Statistics Sweden) of Stockholm Municipality, {P2} million residents at the end of 2025. Area colours show residents, density, growth since 2015, low economic standard, foreign background, children and older people, walking access to churches and a three-part Church Presence Gap Index.',
        f'En fri, öppen karta över {fN(N)} kristna kyrkor i Stockholm: alla 11 stadsdelsområden och {NA} områden (SCB:s RegSO) i Stockholms kommun, {P2.replace(".",",")} miljoner invånare vid slutet av 2025. Områdenas färger visar folkmängd, täthet, tillväxt sedan 2015, låg ekonomisk standard, utländsk bakgrund, barn och äldre, gångavstånd till kyrkor och ett Church Presence Gap Index i tre delar.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Det är en förteckning med källor och redovisade luckor, inte en fullständig räkning. Den interaktiva kartan kräver JavaScript.')+
      '</p><p>'+t('Also: <a href="/stockholm/sv/">På svenska</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Se även: <a href="/stockholm/">English version</a> · <a href="/london/">Londons kyrkokarta</a> · <a href="/">ChurchMaps</a>. Gjord av Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Stockholm Churches and <em>City Data</em>','Stockholms kyrkor och <em>stadsdata</em>')+' <span class="pv">'+t('Version','Version')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/stockholm/sv/" hreflang="sv" lang="sv">Svenska</a>',
        'Gjord av <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · en förteckning med källor och redovisade luckor · '+DATE_RU+' · <a href="/stockholm/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Vy')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Karta</button><button data-v="find" aria-pressed="false">Iakttagelser</button>\n      <button data-v="table" aria-pressed="false">Tabell</button><button data-v="about" aria-pressed="false">Metod<span class="lg"> och källor</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/stockholm/sv/" hreflang="sv" lang="sv" title="Kartan på svenska">Svenska</a>','<a class="uxcopy uxlang" id="uxlang" href="/stockholm/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','En förteckning med källor, inte en fullständig räkning.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> named by two or more sources (OpenStreetMap, Wikidata, Overture Maps place listings) and <span id="ns"></span> by one only. Only places of worship with a public address are shown, and congregations sharing another church’s building are shown once. Free and migrant churches that rent halls are the most often missing. Few dots in an area means “not collected”, not “no church”. Sweden keeps no religion statistics by area.',
        'Antal kyrkor som visas: <span id="ntot"></span>. Av dem finns <span id="nd"></span> i två eller fler källor (OpenStreetMap, Wikidata, platslistor från Overture Maps) och <span id="ns"></span> bara i en. Bara gudstjänstlokaler med offentlig adress visas, och församlingar som delar en annan kyrkas byggnad visas en gång. Oftast saknas frikyrkor och invandrarförsamlingar som hyr lokaler. Få punkter i ett område betyder ”inte insamlat”, inte ”ingen kyrka”. Sverige för ingen religionsstatistik per område.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (RegSO)</option><option value="bor">11 district areas (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, and growth). Sweden keeps no religion statistics, so London’s part “not Christian” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Peka på ett område för att se namnet. Tryck för att se siffrorna. Church Presence Gap Index följer London-kartan med tre lika viktade delar (behov, invånare per kyrka inom 15 minuters promenad och tillväxt). Sverige för ingen religionsstatistik, så Londons del ”inte kristna” kan inte användas; andra religioner räknas aldrig som behov. <a href="#" data-go="about">Hur uppgifterna tagits fram</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Tunnelbana, Pendeltåg and Tvärbanan lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Tunnelbana and Pendeltåg stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the SL line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District area</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Stockholm areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Stockholm"')
    if ru: s=s.replace('data-map="Stockholm"','data-map="Stockholm SV"')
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
    RS=t('Statistics Sweden (SCB), RegSO 2025 areas, 31 December 2025','SCB, RegSO 2025, 31 december 2025')
    CA=t('Churches and access','Kyrkor och tillgänglighet');PE=t('People','Befolkning');GR=t('Growth','Tillväxt');ND=t('Need','Behov')
    M=[('none',t('No colour (plain map)','Ingen färg (enkel karta)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Church Presence Gap Index (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: need (low economic standard), residents per church within a 15-minute walk, and growth 2015–2025. Higher = a larger gap. Tap an area for its rank range",f"Tre delar, var och en rangordnad 0–100 bland de {NR} områden som har minst 1 000 invånare, sedan medelvärdesbildade: behov (låg ekonomisk standard), invånare per kyrka inom 15 minuters promenad och tillväxt 2015–2025. Högre = större glapp. Tryck på ett område för platsintervallet"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Invånare per kyrka inom 15 minuters promenad'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Tvåstegsmetod med flytande upptagningsområde på OpenStreetMaps gångnät, 1 200 m, från invånare placerade på sina byggnader. Över 50 000 betyder att få invånare når någon kyrka'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Invånare utan en kyrka från den här kartan inom 15 minuters promenad, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1 200 m på OpenStreetMaps gångnät från bostäder till kyrkorna på kartan'),CA),
     ('walk',t('Average walk to the nearest church, metres','Genomsnittlig gångväg till närmaste kyrka, meter'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Befolkningsvägt medelvärde av gångavståndet från bostäderna, högst 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kyrkor på kartan per 10 000 invånare'),'',t('Churches placed in the area, residents on 31 December 2025','Kyrkor i området, folkmängd 31 december 2025'),CA),
     ('low',t('Residents with low economic standard, %','Invånare med låg ekonomisk standard, %'),'%',t('SCB 2024: household disposable income per consumption unit below 60% of the national median. Students living alone raise it','SCB 2024: hushållets disponibla inkomst per konsumtionsenhet under 60 % av medianen i riket. Ensamboende studenter höjer andelen'),ND),
     ('fb',t('Residents with foreign background, %','Invånare med utländsk bakgrund, %'),'%',t('SCB 2025: born abroad, or born in Sweden with both parents born abroad','SCB 2025: födda utomlands, eller födda i Sverige med båda föräldrarna födda utomlands'),PE),
     ('pop',t('Residents (31 December 2025)','Folkmängd (31 december 2025)'),'',RS,PE),
     ('dens',t('Residents per km²','Invånare per km²'),'',RS+t('; area from the SCB boundary','; yta enligt SCB:s gräns'),PE),
     ('kid',t('Children aged 0–14, %','Barn 0–14 år, %'),'%',RS,PE),
     ('old',t('Residents aged 65 and over, %','Invånare 65 år och äldre, %'),'%',RS,PE),
     ('chg',t('Residents, change 2015–2025','Förändring av folkmängden 2015–2025'),'%',t('SCB, 31 December 2015 and 2025, same RegSO code. Blank where the boundary changed','SCB, 31 december 2015 och 2025, samma RegSO-kod. Tomt där gränsen ändrats'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','low','fb','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+(LOC=='sv-SE'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[59.22,17.75],[59.45,18.22]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[58.9,17.2],[59.8,18.8]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: SCB, Wikidata, Overture Maps Foundation','Data: SCB, Wikidata, Overture Maps Foundation')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','vid kyrkobyggnaden, enligt OpenStreetMap.'),'address':t('at the point given by Wikidata or the Overture Maps listing; not on OpenStreetMap yet.','vid den punkt som Wikidata eller Overture Maps anger; finns ännu inte i OpenStreetMap.'),'none':t('not placed on the map.','inte placerad på kartan.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Järnvägsstation')+"':s[3].replace(/\\bT(\\d+)/g,'"+t('Tunnelbana ','Tunnelbana ')+"$1').replace(/\\bJ(\\d+X?)/g,'"+t('Pendeltåg ','Pendeltåg ')+"$1').replace(/\\bL(\\d+)/g,'"+t('Tvärbanan ','Tvärbanan ')+"$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/stockholm"+('/sv' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='stockholm_"+t('church_map','kyrkokarta')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','två källor')+"':'"+t('one source','en källa')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','station')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its three parts','av dess tre delar'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Stockholm')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','två källor')+"':'"+t('one source','en källa')+"'):k=='p'?(c.p=='building'?'"+t('building','byggnad')+"':'"+t('listed point','angiven punkt')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','två källor')+"':'"+t('one source','en källa')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*56900)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','low','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='sv-SE'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='sv-SE'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Tunnelbana and Pendeltåg stations only (','Bara tunnelbane- och pendeltågsstationer (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stationer')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='stockholm_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE=R
exec(open(W+'build/sv_dict.py').read())
def sv_atoms(s,nres):
    SV['Colour the %d areas by'%nres]='Färglägg de %d områdena efter'%nres
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: SV.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in PL_FIX:
        if a not in s: print('SV_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'stockholm/data/';os.makedirs(P,exist_ok=True)
    with open(P+'stockholm_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','denomination','sources','address','district_area','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'stockholm_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'stockholm_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['regso_code','area','district_area']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','sv'):
        s,D,N,POP,RATE=build(lang)
        if lang=='sv': s=sv_atoms(s,sum(1 for f in D['nta']['features'] if f['properties']['res']))
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('stockholm/sv/' if lang=='sv' else 'stockholm/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
