# Build churchmaps.org/copenhagen (English) and /copenhagen/da/ (Danish) from the live Frankfurt English page (same layout and app).
# Danish: card/findings/method functions are written in Danish in site_text.py; remaining interface atoms via da_dict.py.
import json,re,sys,os,csv,math
W='/tmp/cp/';SITE='/home/user/freddylaw17.github.io/'
VERSION='1.0';DATE='23 December 2026';DATE_DA='23. december 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('F','Church of Denmark (Folkekirken)','Folkekirken','#7d3c98'),('L','Other Lutheran','Andre lutherske kirker','#2f6fb0'),('R','Reformed and Presbyterian','Reformerte og presbyterianske','#0e7c86'),
 ('A','Anglican','Anglikanske','#5c6bc0'),('C','Catholic','Katolske','#b8860b'),('O','Orthodox and Oriental Orthodox','Ortodokse og orientalsk-ortodokse','#b23a3a'),
 ('P','Baptist','Baptister','#d2691e'),('M','Methodist','Metodister','#8a6d1f'),('T','Pentecostal and charismatic','Pinse- og karismatiske kirker','#c2185b'),
 ('V','Other evangelical and free churches','Andre evangeliske kirker og frikirker','#6b8e23'),('D','Seventh-day Adventist','Syvende Dags Adventister','#2e8b57'),('X','Denomination not stated','Kirkesamfund ikke oplyst','#9aa0a6')]
LANG_DA={'English':'engelsk','French':'fransk','Spanish':'spansk','Portuguese':'portugisisk','Polish':'polsk','Tigrinya':'tigrinya','German':'tysk','Russian':'russisk','Vietnamese':'vietnamesisk',
 'Romanian':'rumænsk','Ukrainian':'ukrainsk','Amharic':'amharisk','Mandarin':'mandarin','Arabic':'arabisk','Faroese':'færøsk','Twi':'twi','Kinyarwanda':'kinyarwanda','Persian (Farsi)':'persisk (farsi)',
 'Nepali':'nepalesisk','Greek':'græsk','Norwegian':'norsk','Croatian':'kroatisk','Italian':'italiensk','Lithuanian':'litauisk','Serbian':'serbisk','Swedish':'svensk','Chaldean (Neo-Aramaic)':'kaldæisk (nyaramæisk)',
 'Korean':'koreansk','Swahili':'swahili','Armenian':'armensk','Tagalog':'tagalog','Thai':'thai','Finnish':'finsk','Greenlandic':'grønlandsk','Icelandic':'islandsk','Macedonian':'makedonsk','Urdu':'urdu',
 'Turkish':'tyrkisk','Chinese':'kinesisk','Hungarian':'ungarsk','Dutch':'nederlandsk','Tamil':'tamilsk','Coptic':'koptisk','Latvian':'lettisk','Estonian':'estisk','Sign language':'tegnsprog'}
SRC_EN={'osm':'OpenStreetMap','wd':'Wikidata','reg':'Ministry of Church Affairs register of faith communities','mm':'migrantmenigheder.dk (migrant church map)','fk':'FrikirkeNet member list','vy':'Vineyard Denmark church finder','web':'Hvidovre Municipality church list'}
SRC_DA={'osm':'OpenStreetMap','wd':'Wikidata','reg':'Kirkeministeriets trossamfundsregister','mm':'migrantmenigheder.dk (kort over migrantmenigheder)','fk':'FrikirkeNets medlemsliste','vy':'Vineyard Danmarks kirkeoversigt','web':'Hvidovre Kommunes liste over kirker'}
EV_DA={'Wikidata':'Wikidata','migrant church map (church tradition)':'kortet over migrantmenigheder (kirketradition)','OpenStreetMap, Wikidata and the register':'OpenStreetMap, Wikidata og trossamfundsregistret',
 'migrant church map':'kortet over migrantmenigheder','the Ministry of Church Affairs register':'Kirkeministeriets trossamfundsregister','the register':'trossamfundsregistret','OpenStreetMap denomination tag':'kirkesamfundsmærket i OpenStreetMap',
 'the register and FrikirkeNet':'trossamfundsregistret og FrikirkeNet','the register and migrant church map':'trossamfundsregistret og kortet over migrantmenigheder','FrikirkeNet, OpenStreetMap and church websites':'FrikirkeNet, OpenStreetMap og kirkernes hjemmesider',
 'the register and Wikidata':'trossamfundsregistret og Wikidata','OpenStreetMap, the register and migrant church map':'OpenStreetMap, trossamfundsregistret og kortet over migrantmenigheder','FrikirkeNet and the register':'FrikirkeNet og trossamfundsregistret',
 'migrant church map (Folkekirken/Lutheran)':'kortet over migrantmenigheder (folkekirken/luthersk)','':'','migrant church map and Wikidata':'kortet over migrantmenigheder og Wikidata','OpenStreetMap operator tag and Wikidata':'operatørmærket i OpenStreetMap og Wikidata',
 'OpenStreetMap and Wikidata':'OpenStreetMap og Wikidata','Vineyard Denmark church finder':'Vineyard Danmarks kirkeoversigt','OpenStreetMap operator tag':'operatørmærket i OpenStreetMap','Hvidovre Municipality church list':'Hvidovre Kommunes liste over kirker',
 'sogn.dk parish page':'sognets side på sogn.dk','OpenStreetMap and the register':'OpenStreetMap og trossamfundsregistret','OpenStreetMap, Wikidata and the register':'OpenStreetMap, Wikidata og trossamfundsregistret',
 'the register and Evangelisk Frikirke church list':'trossamfundsregistret og Evangelisk Frikirkes kirkeliste','OpenStreetMap, Wikidata and the register':'OpenStreetMap, Wikidata og trossamfundsregistret'}
FLAT=re.compile(r'\b\d+\.?\s*(tv|th|mf)\b|\bc/o\b|\blejl',re.I)
def clean_addr(a):
    a=re.sub(r'^st,\s*','',(a or '').strip()).strip(' ,')
    if FLAT.search(a): return ''
    return a
def make_D(lang):
    da=lang=='da'
    fam=[[k,(d if da else e),c] for k,e,d,c in FAM];FN={f[0]:f[1] for f in fam}
    feats=json.loads(json.dumps(B['feats']));boro=json.loads(json.dumps(B['boro']))
    for f in feats:
        p=f['properties']
        if da: p['n'],p['b']=p['nr'],p['br']
        del p['nr'],p['br']
        p['n']=p['n']+(' Sogn' if da else ' parish') if not re.search(r'(sogn|parish)$',p['n'],re.I) else p['n']
    for f in boro:
        if da: f['properties']['n']=f['properties']['nr']
        del f['properties']['nr']
    names={f['properties']['id']:f['properties']['n'] for f in feats};okr={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[]
    for c in B['cong']:
        if c['uid'] is None: continue
        u=str(c['uid']);S=SRC_DA if da else SRC_EN
        srcs=c['srcs'];two=len(srcs)>=2
        dn='; '.join(S[s] for s in srcs)
        den=(c.get('den_da') if da else c.get('den')) or ''
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=re.sub(r'\s+',' ',c['n']).strip()
        lt=c.get('lt') or [];lt=[LANG_DA.get(l,l) for l in lt] if da else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|hotmail|yahoo|outlook\.|facebook\.com/profile',w): w=''
        ev=c.get('ev') or ''
        if da and ev not in EV_DA: print('EV missing',ev)
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=c.get('en') or '',g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else 'address',w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_DA.get(ev,ev) if da else ev),lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if da: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'build/site_text.py').read());exec(open(W+'build/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','da')};REFLINE={l:_rl(l) for l in ('en','da')};OPENNTA={l:_on(l) for l in ('en','da')};FINDINGS={l:_fi(l) for l in ('en','da')};ABOUT={l:_ab(l) for l in ('en','da')}
def build(lang):
    da=lang=='da';t=lambda en,d: d if da else en
    src=open(W+'fr_en_nodata.html').read()
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d')
    NA=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NR=D['gap']['n']
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    RATE=N/POP*1e4
    fN=lambda x:(f'{x:,}'.replace(',','.') if da else f'{x:,}')
    def sub(s,old,new,cnt=1):
        n=s.count(old)
        if n!=cnt: sys.exit(f'{lang}: {n}x {old[:100]!r}')
        return s.replace(old,new)
    def cutf(s,a,b,new):
        i=s.index(a);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
    me='/copenhagen/da/' if da else '/copenhagen/'
    MIL=f'{POP/1e6:.2f}';MIL=MIL.replace('.',',') if da else MIL
    TITLE=t('Copenhagen church map: %s churches by parish'%fN(N),'Kirkekort over København: %s kirker fordelt på sogne'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Copenhagen, Frederiksberg and the 15 suburban municipalities, for churches, mission groups and researchers planning where to serve. All {NA} Church of Denmark parishes with 2026 residents, church membership, unemployment, growth since 2016, walking access and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Gratis kort over {fN(N)} kristne kirker i København, Frederiksberg og de 15 omegnskommuner for kirker, missionsorganisationer og forskere, der planlægger, hvor de skal tjene. Alle {NA} sogne i folkekirken med indbyggere i 2026, medlemsandel, ledighed, vækst siden 2016, gangafstand til kirker og et indeks for huller i kirkens tilstedeværelse (Church Presence Gap Index). En kildebelagt oversigt med beskrevne huller.')
    DS=t('Copenhagen Churches and City Data','Kirker og bydata i København')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"København / Copenhagen"},"temporalCoverage":"2016/2026",
         "distribution":[{"@type":"DataDownload","name":"copenhagen_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/copenhagen/data/copenhagen_areas.csv"},{"@type":"DataDownload","name":"copenhagen_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/copenhagen/data/copenhagen_churches.csv"},{"@type":"DataDownload","name":"copenhagen_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/copenhagen/data/copenhagen_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","kirker i København","sogne","folkekirken","frikirker","migrantmenigheder","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="da" href="https://churchmaps.org/copenhagen/da/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/copenhagen/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/copenhagen/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/copenhagen.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if da:
        src=src.replace('<html lang="en">','<html lang="da">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="da_DK">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Copenhagen, Denmark: the City of Copenhagen, Frederiksberg and the 15 municipalities of the Copenhagen suburbs, {NA} Church of Denmark parishes and {MIL} million residents on 1 October 2026. Parish colours show residents, density, the share not in the Church of Denmark, people of non-Western origin, unemployment, children and older people, population change since 2016 and 2021, walking access to churches and a four-part Church Presence Gap Index.',
        f'Et gratis, åbent kort over {fN(N)} kristne kirker i København: Københavns Kommune, Frederiksberg og de 15 kommuner i Københavns omegn, {NA} sogne i folkekirken og {MIL} mio. indbyggere 1. oktober 2026. Sognenes farve viser indbyggere, befolkningstæthed, andelen uden for folkekirken, personer med ikke-vestlig oprindelse, ledighed, børn og ældre, befolkningsudvikling siden 2016 og 2021, gangafstand til kirker og et indeks i fire dele for huller i kirkens tilstedeværelse.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Det er en kildebelagt oversigt med beskrevne huller, ikke en optælling. Det interaktive kort kræver JavaScript.')+
      '</p><p>'+t('Also: <a href="/copenhagen/da/">Dansk version</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Se også: <a href="/copenhagen/">English version</a> · <a href="/london/">kirkekort over London</a> · <a href="/">ChurchMaps</a>. Lavet af Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Copenhagen Churches and <em>City Data</em>','Kirker og <em>bydata</em> i København')+' <span class="pv">'+t('Version','Version')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/copenhagen/da/" hreflang="da" lang="da">Dansk</a>',
        'Lavet af <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · kildebelagt oversigt med beskrevne huller · '+DATE_DA+' · <a href="/copenhagen/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Visning')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Kort</button><button data-v="find" aria-pressed="false">Resultater</button>\n      <button data-v="table" aria-pressed="false">Tabel</button><button data-v="about" aria-pressed="false">Metode<span class="lg"> og kilder</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/copenhagen/da/" hreflang="da" lang="da" title="Dette kort på dansk">Dansk</a>','<a class="uxcopy uxlang" id="uxlang" href="/copenhagen/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','En kildebelagt oversigt, ikke en optælling.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (OpenStreetMap, Wikidata, the Ministry of Church Affairs register, the migrant church map or a church network’s list) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. Migrant and free churches that rent rooms are the most often missing. Few dots in a parish means “not collected”, not “no church”.',
        'Der vises <span id="ntot"></span> kirker: <span id="nd"></span> er bekræftet af to kilder (OpenStreetMap, Wikidata, Kirkeministeriets trossamfundsregister, kortet over migrantmenigheder eller et kirkenetværks liste), og <span id="ns"></span> kommer kun fra én kilde. Kun gudstjenestesteder med en offentlig adresse vises. Migrant- og frikirker, der lejer lokaler, mangler oftest. Få prikker i et sogn betyder “ikke indsamlet”, ikke “ingen kirke”.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and parish, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the parishes</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' parishes by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} parishes</option><option value="bor">17 municipalities (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> parishes that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      'Point at a parish to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with four parts of equal weight: the share not in the Church of Denmark, unemployment, residents per church within a 15-minute walk, and growth. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Parish colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> Municipality outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade parishes with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro, S-train and light rail lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail, Metro and light rail stations</option><option value="ada">Metro and S-train stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official line colours.</div>\n    </div></div>\n  '+s[j:]
    s=s.replace('>Areas</button>','>Parishes</button>',1)
    s=s.replace(' churches and chapels with a source',' churches with a source').replace('>Language or community<','>Language of worship<')
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Municipality</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Copenhagen parishes and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Copenhagen"')
    if da: s=s.replace('data-map="Copenhagen"','data-map="Copenhagen DA"')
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
    RS=t('Statistics Denmark, table KM1: residents by parish on 1 October 2026 (quarterly register count)','Danmarks Statistik, tabel KM1: indbyggere pr. sogn 1. oktober 2026 (kvartalsvis registeropgørelse)')
    CA=t('Churches and access','Kirker og adgang');PE=t('People','Befolkning');NE=t('Need','Behov');GR=t('Growth','Vækst')
    M=[('none',t('No colour (plain map)','Ingen farve (almindeligt kort)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Indeks for huller i kirkens tilstedeværelse (0–100)'),'',t(f"Four parts, each ranked 0–100 across the {NR} parishes with 1,000 or more residents, then averaged: share not in the Church of Denmark, unemployment, residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap a parish for its rank range",f"Fire dele, hver rangeret 0–100 blandt de {NR} sogne med mindst 1.000 indbyggere og derefter gennemsnitlige: andel uden for folkekirken, ledighed, indbyggere pr. kirke inden for 15 minutters gang og vækst. Højere = større hul. Tryk på et sogn for at se dets placeringsinterval"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Indbyggere pr. kirke inden for 15 minutters gang'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Totrins-oplandsmetode (2SFCA) på stinettet i OpenStreetMap, 1.200 m, fra indbyggere fordelt på deres bygninger. Over 50.000 betyder, at få indbyggere kan nå en kirke'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Indbyggere uden en kirke fra dette kort inden for 15 minutters gang, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1.200 m ad stinettet i OpenStreetMap fra boliger til kirker på dette kort'),CA),
     ('walk',t('Average walk to the nearest church, metres','Gennemsnitlig gangafstand til nærmeste kirke, meter'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Gennemsnit af afstanden ad stinettet fra boligerne, vægtet med indbyggere, højst 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kirker på dette kort pr. 10.000 indbyggere'),'',t('Churches placed in the parish, residents on 1 October 2026','Kirker placeret i sognet, indbyggere 1. oktober 2026'),CA),
     ('nonmem',t('Not members of the Church of Denmark, %','Ikke medlem af folkekirken, %'),'%',t('Statistics Denmark, table KM1: residents minus members of the Church of Denmark, 1 October 2026. It includes Christians of other churches, people of other faiths and people of no faith','Danmarks Statistik, tabel KM1: indbyggere minus medlemmer af folkekirken, 1. oktober 2026. Tallet omfatter kristne i andre kirker, personer med anden tro og personer uden tro'),NE),
     ('unemp',t('Unemployed, % of the labour force aged 15 and over','Ledige, % af arbejdsstyrken på 15 år og derover'),'%',t('Statistics Denmark, table KMSTA005 (socio-economic status by parish, 2025): unemployed divided by employed plus unemployed','Danmarks Statistik, tabel KMSTA005 (socioøkonomisk status pr. sogn, 2025): ledige divideret med beskæftigede plus ledige'),NE),
     ('nonwest',t('Immigrants and descendants of non-Western origin, %','Indvandrere og efterkommere med ikke-vestlig oprindelse, %'),'%',t('Statistics Denmark, table KMSTA001 (parish, 2026). Shown for context and used only in one sensitivity test, never as need on its own','Danmarks Statistik, tabel KMSTA001 (sogn, 2026). Vises som baggrund og bruges kun i én følsomhedstest, aldrig alene som behov'),PE),
     ('pop',t('Residents (1 October 2026)','Indbyggere (1. oktober 2026)'),'',RS,PE),
     ('dens',t('Residents per km²','Indbyggere pr. km²'),'',RS+t('; area from the DAGI parish boundary','; areal efter DAGI-sognegrænsen'),PE),
     ('kid',t('Children aged 0–14, %','Børn på 0–14 år, %'),'%',t('Statistics Denmark, table SOGN1 (residents by parish and age, 1 January 2026)','Danmarks Statistik, tabel SOGN1 (indbyggere efter sogn og alder, 1. januar 2026)'),PE),
     ('old',t('Residents aged 65 and over, %','Indbyggere på 65 år og derover, %'),'%',t('Statistics Denmark, table SOGN1 (residents by parish and age, 1 January 2026)','Danmarks Statistik, tabel SOGN1 (indbyggere efter sogn og alder, 1. januar 2026)'),PE),
     ('chg',t('Residents, change 2016–2026','Indbyggere, ændring 2016–2026'),'%',t('Statistics Denmark, table KM1, 1 October 2016 and 2026. Islands Brygge and Ørestad parishes were one parish until 2024 and show their joint change','Danmarks Statistik, tabel KM1, 1. oktober 2016 og 2026. Islands Brygge og Ørestad Sogne var ét sogn indtil 2024 og viser deres fælles ændring'),GR),
     ('chg21',t('Residents, change 2021–2026','Indbyggere, ændring 2021–2026'),'%',t('Statistics Denmark, table KM1, 1 October 2021 and 2026','Danmarks Statistik, tabel KM1, 1. oktober 2021 og 2026'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old','nonmem','unemp','nonwest'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='chg21')?(v>0?'+':'')+nf(v,1)+(LOC=='da-DK'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[55.57,12.14],[55.82,12.70]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[55.3,11.6],[56.1,13.2]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: Statistics Denmark, Ministry of Church Affairs, migrantmenigheder.dk, FrikirkeNet, SDFI (DAGI), Wikidata','Data: Danmarks Statistik, Kirkeministeriet, migrantmenigheder.dk, FrikirkeNet, SDFI (DAGI), Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','ved kirkebygningen, som den er kortlagt i OpenStreetMap.'),'address':t('at the address in the register, the migrant church map, a church network’s list or Wikidata; not on OpenStreetMap yet.','på adressen i trossamfundsregistret, kortet over migrantmenigheder, et kirkenetværks liste eller Wikidata; endnu ikke i OpenStreetMap.'),'none':t('not placed on the map.','ikke placeret på kortet.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Regional rail station','Regionaltogstation')+"':s[3])"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/copenhagen"+('/da' if da else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='copenhagen_"+t('church_map','kirkekort')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','station')+"</span>'",app,1)
    if da: app=app.replace('of its four parts','af dets fire dele')
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Copenhagen')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"'):k=='p'?(c.p=='building'?'"+t('building','bygning')+"':'"+t('listed address','oplyst adresse')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*62700)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['nonmem','unemp','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='da-DK'?'\u00a0%':'%')")
    if da: app=app.replace("const LOC='en-GB'","const LOC='da-DK'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro and S-train stations only (','Kun metro- og S-togsstationer (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stationer')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='copenhagen_churches.csv'")
    ra("BORO.length+' districts</button>","BORO.length+' municipalities</button>")
    ra("length+' areas</button>","length+' parishes</button>")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
exec(open(W+'build/da_dict.py').read())
def da_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: DA.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in DA_FIX:
        if a not in s: print('DA_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'copenhagen/data/';os.makedirs(P,exist_ok=True)
    with open(P+'copenhagen_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','family','tradition','languages','sources','address','municipality','parish','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],'; '.join(c['lt']),c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','fm','t','lt','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'copenhagen_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'copenhagen_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['parish_id','parish_code','parish','municipality']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p.get('code',''),p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','da'):
        s,D,N,POP,RATE=build(lang)
        if lang=='da': s=da_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('copenhagen/da/' if lang=='da' else 'copenhagen/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
