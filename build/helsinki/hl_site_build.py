# Build churchmaps.org/helsinki (English) and /helsinki/fi/ (Finnish) from the live Frankfurt English page (same layout and app).
# Finnish: the five card/findings/method functions are written in Finnish in hl_site_text.py, the remaining interface
# atoms are translated by fi_dict.py in fi_atoms().
import json,re,sys,os,csv,math
R='/home/user/freddylaw17.github.io/';W='/tmp/hl/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23.12.2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('E','Evangelical Lutheran Church of Finland','Suomen evankelis-luterilainen kirkko','#2f6fb0'),('O','Orthodox','Ortodoksiset','#b23a3a'),('C','Catholic','Katolinen','#7d3c98'),
 ('L','Other Lutheran','Muut luterilaiset','#5fa8d3'),('F','Free Church','Vapaakirkko','#e08a1e'),('T','Pentecostal and charismatic','Helluntai- ja karismaattiset','#c2185b'),('P','Baptist','Baptistit','#8a5a2b'),
 ('M','Methodist','Metodistit','#5c6bc0'),('V','Other Protestant and evangelical','Muut protestanttiset ja evankeliset','#6b8e23'),('D','Seventh-day Adventist','Adventistit','#2e8b57')]
LANG_RU={'English':'englanti','Swedish':'ruotsi','Russian':'venäjä','German':'saksa'}
SRC_EN={'osm':'OpenStreetMap','wd':'Wikidata','ov':'Overture Maps place listing'}
SRC_RU={'osm':'OpenStreetMap','wd':'Wikidata','ov':'Overture Mapsin paikkaluettelo'}
EV_PL={'OpenStreetMap denomination tag':'OpenStreetMapin kirkkokuntatunniste','church body or website':'kirkkokunta tai seurakunnan verkkosivut','Wikidata and church body':'Wikidata ja kirkkokunta','name and listing':'nimi ja paikkaluettelo','':''}
EV_EN={}
# denominations confirmed from church websites on 23 Dec 2026 (siion.net, arken.fi, henotes.com, lcclight.com)
DENFIX={'Helsingin Siion-seurakunta':('Finnish Pentecostal congregation (helluntaiseurakunta)','helluntaiseurakunta'),
 'Arken (Suomen Arken seurakunta)':('Independent evangelical-charismatic congregation','itsenäinen evankeliskarismaattinen seurakunta'),
 'Henotes-Seurakunta':('Henótês congregations (independent charismatic, no national body)','Henótês-seurakunnat (itsenäinen karismaattinen, ei valtakunnallista järjestöä)'),
 'Lighthouse Christian Center':('Independent international church','itsenäinen kansainvälinen seurakunta')}
def clean_addr(a):
    a=re.sub(r',?\s*\d{5}\s*(Helsinki|Helsingfors)?','',a or '').strip(' ,')
    if re.search(r'\b(c/o|PL|PB|as\.)\b',a,re.I) or re.search(r'\b\d+\s?[A-Z]\s\d+\s*$',a): return ''
    return a
LK={'E_sv':'Swedish','M_sv':'Swedish','F_sv':'Swedish','E_slef':'Swedish','O_mp':'Russian','E_de':'German','V_iec':'English','V_icoc':'English','T_rccg':'English','T_dl':'English','T_mfm':'English','T_cac':'English','T_ph':'English'}
LANGS=[('English',r'lighthouse christian|ifchrist|temple of praise|graceland|watchman|international'),('Swedish',r'\bkyrka\b|helsingfors|luthersalen'),('Russian',r'venäläinen|russk'),('German',r'deutsch')]
def langs(c):
    L=[l for l,rx in LANGS if re.search(rx,c['n'] or '',re.I)]
    if c.get('k') in LK and LK[c['k']] not in L: L.append(LK[c['k']])
    return L
def make_D(lang):
    ru=lang=='fi'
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
        if c['n'] in DENFIX: c=dict(c,den=DENFIX[c['n']][0],den_fi=DENFIX[c['n']][1],ev='church body or website')
        den=(c.get('den_fi') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('a') or '')
        nm=c['n'] or c.get('n_dir')
        if not nm: nm='Kirkko (nimi puuttuu)' if ru else 'Church (no name given)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|outlook|saunalahti\.fi|suomi24|luukku|facebook\.com/profile|youtube|linktr|resrobot|wikipedia|biblioteket',w): w=''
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
exec(open(W+'build/hl_site_text.py').read());exec(open(W+'build/hl_facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','fi')};REFLINE={l:_rl(l) for l in ('en','fi')};OPENNTA={l:_on(l) for l in ('en','fi')};FINDINGS={l:_fi(l) for l in ('en','fi')};ABOUT={l:_ab(l) for l in ('en','fi')}
def build(lang):
    ru=lang=='fi';t=lambda en,r: r if ru else en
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
    me='/helsinki/fi/' if ru else '/helsinki/'
    TITLE=t('Helsinki church map: %s churches by area'%fN(N),'Helsingin kirkkokartta: %s kirkkoa alueittain'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Helsinki, for churches, mission groups and researchers planning where to serve. All 8 major districts and {NA} sub-districts with 2025 residents, growth since 2015, the 2035 projection, low income, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Avoin kartta {fN(N)} kristillisestä kirkosta Helsingissä kirkoille, lähetysjärjestöille ja tutkijoille, jotka suunnittelevat, missä toimia. Kaikki 8 suurpiiriä ja {NA} osa-aluetta: asukkaat 2025, kasvu vuodesta 2015, ennuste 2035, pienituloisuus, kävelymatka kirkkoon ja Church Presence Gap Index. Lähteistetty luettelo, jonka puutteet kerrotaan.')
    DS=t('Helsinki Churches and City Data','Helsingin kirkot ja kaupunkitiedot')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Helsinki"},"temporalCoverage":"2015/2035",
         "distribution":[{"@type":"DataDownload","name":"helsinki_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/helsinki/data/helsinki_areas.csv"},{"@type":"DataDownload","name":"helsinki_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/helsinki/data/helsinki_churches.csv"},{"@type":"DataDownload","name":"helsinki_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/helsinki/data/helsinki_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","Helsingin kirkot","seurakunnat","vapaat suunnat","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="fi" href="https://churchmaps.org/helsinki/fi/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/helsinki/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/helsinki/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/helsinki.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="fi">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="fi_FI">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Helsinki, Finland: all 8 major districts and {NA} sub-districts of the City of Helsinki, {POP:,.0f} residents with a known sub-district at the end of 2025. Area colours show residents, density, growth since 2015, the projection to 2035, low income, unemployment, mother tongue, children and older people, walking access to churches and a three-part Church Presence Gap Index.',
        f'Avoin kartta {fN(N)} kristillisestä kirkosta Helsingissä: Helsingin kaupungin kaikki 8 suurpiiriä ja {NA} osa-aluetta, {fN(round(POP))} asukasta, joiden osa-alue tunnetaan, vuoden 2025 lopussa. Aluevärit näyttävät asukkaat, tiheyden, kasvun vuodesta 2015, ennusteen vuoteen 2035, pienituloisuuden, työttömyyden, äidinkielen, lapset ja ikääntyneet, kävelymatkan kirkkoon sekä kolmiosaisen Church Presence Gap Indexin.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Se on lähteistetty luettelo, jonka puutteet kerrotaan, ei täydellinen laskenta. Interaktiivinen kartta vaatii JavaScriptin.')+
      '</p><p>'+t('Also: <a href="/helsinki/fi/">Suomeksi</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Katso myös: <a href="/helsinki/">English version</a> · <a href="/london/">Lontoon kirkkokartta</a> · <a href="/">ChurchMaps</a>. Tekijä Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Helsinki Churches and <em>City Data</em>','Helsingin kirkot ja <em>kaupunkitiedot</em>')+' <span class="pv">'+t('Version','Versio')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/helsinki/fi/" hreflang="fi" lang="fi">Suomeksi</a>',
        'Tekijä <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · lähteistetty luettelo, jonka puutteet kerrotaan · '+DATE_RU+' · <a href="/helsinki/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Näkymä')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Kartta</button><button data-v="find" aria-pressed="false">Havainnot</button>\n      <button data-v="table" aria-pressed="false">Taulukko</button><button data-v="about" aria-pressed="false">Menetelmä<span class="lg"> ja lähteet</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/helsinki/fi/" hreflang="fi" lang="fi" title="Kartta suomeksi">Suomeksi</a>','<a class="uxcopy uxlang" id="uxlang" href="/helsinki/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Lähteistetty luettelo, ei täydellinen laskenta.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> named by two or more sources (OpenStreetMap, Wikidata, Overture Maps place listings) and <span id="ns"></span> by one only. Only places of worship with a public address are shown, and congregations sharing another church’s building are shown once. Free and migrant churches that rent halls are the most often missing. Few dots in an area means “not collected”, not “no church”. Finland publishes no religion figures for small areas.',
        'Kartalla näkyy <span id="ntot"></span> kirkkoa: <span id="nd"></span> kahdessa tai useammassa lähteessä (OpenStreetMap, Wikidata, Overture Mapsin paikkaluettelot) ja <span id="ns"></span> vain yhdessä. Mukana ovat vain jumalanpalveluspaikat, joilla on julkinen osoite, ja toisen kirkon tiloissa kokoontuvat seurakunnat näytetään kerran. Useimmin puuttuvat vuokratiloissa kokoontuvat vapaat suunnat ja maahanmuuttajaseurakunnat. Harvat pisteet alueella tarkoittavat ”ei kerätty”, eivät ”ei kirkkoa”. Suomessa uskontotietoja ei julkaista pienalueittain.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (osa-alueet)</option><option value="bor">8 major districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, and growth). Finland publishes no religion figures for small areas, so London’s part “not Christian” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Osoita aluetta nähdäksesi sen nimen. Napauta nähdäksesi luvut. Church Presence Gap Index noudattaa Lontoon karttaa kolmella yhtä painavalla osalla (tarve, asukkaat kirkkoa kohden 15 minuutin kävelymatkalla ja kasvu). Suomessa uskontotietoja ei julkaista pienalueittain, joten Lontoon osaa ”ei kristitty” ei voi käyttää; muita uskontoja ei koskaan lasketa tarpeeksi. <a href="#" data-go="about">Miten tiedot on koottu</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro, commuter train and Jokeri light rail lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro and commuter train stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the HSL line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Major district</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Helsinki areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Helsinki"')
    if ru: s=s.replace('data-map="Helsinki"','data-map="Helsinki FI"')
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
    RS=t('City of Helsinki, Helsinki Region Statistics (Aluesarjat 004r), 31 December 2025','Helsingin kaupunki, Helsingin seudun aluesarjat (004r), 31.12.2025')
    CA=t('Churches and access','Kirkot ja saavutettavuus');PE=t('People','Väestö');GR=t('Growth','Kasvu');NDg=t('Need','Tarve')
    M=[('none',t('No colour (plain map)','Ei väriä (pelkistetty kartta)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Church Presence Gap Index (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} sub-districts with 1,000 or more residents, then averaged: need (low income), residents per church within a 15-minute walk, and growth (2015–2025 and the projection to 2035). Higher = a larger gap. Tap an area for its rank range",f"Kolme osaa, kukin pisteytetty 0–100 niiden {NR} osa-alueen kesken, joilla on vähintään 1 000 asukasta, ja niiden keskiarvo: tarve (pienituloisuus), asukkaat kirkkoa kohden 15 minuutin kävelymatkalla ja kasvu (2015–2025 ja ennuste vuoteen 2035). Korkeampi = suurempi vaje. Napauta aluetta nähdäksesi sijavälin"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Asukkaita kirkkoa kohden 15 minuutin kävelymatkalla'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Kaksivaiheinen liukuvan vaikutusalueen menetelmä OpenStreetMapin kulkuverkolla, 1 200 m, asukkaat sijoitettuina rakennuksiinsa. Yli 50 000 tarkoittaa, että harva asukas ylettyy mihinkään kirkkoon'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Asukkaat, joilla ei ole tämän kartan kirkkoa 15 minuutin kävelymatkalla, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1 200 m OpenStreetMapin kulkuverkolla kodeista kartan kirkkoihin'),CA),
     ('walk',t('Average walk to the nearest church, metres','Keskimääräinen kävelymatka lähimpään kirkkoon, metriä'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Asukasmäärällä painotettu keskiarvo verkkoetäisyydestä kodeista, enintään 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kartan kirkkoja 10 000 asukasta kohden'),'',t('Churches placed in the area, residents on 31 December 2025','Alueelle sijoitetut kirkot, asukkaat 31.12.2025'),CA),
     ('low',t('Residents in the lowest national income fifth, %','Kansallisesti alimpaan tuloviidennekseen kuuluvat asukkaat, %'),'%',t('Aluesarjat 011y, 2024: household disposable money income per consumption unit in the lowest fifth for all of Finland. Students living alone raise it','Aluesarjat 011y, 2024: asuntokunnan käytettävissä olevat rahatulot kulutusyksikköä kohden koko maan alimmassa viidenneksessä. Yksin asuvat opiskelijat nostavat osuutta'),NDg),
     ('un',t('Unemployment rate, %','Työttömyysaste, %'),'%',t('Aluesarjat 003t, end of 2024','Aluesarjat 003t, vuoden 2024 lopussa'),NDg),
     ('fl',t('Residents with a foreign mother tongue, %','Vieraskieliset asukkaat, %'),'%',t('Aluesarjat 004p, 2025: mother tongue other than Finnish, Sami or Swedish','Aluesarjat 004p, 2025: äidinkieli muu kuin suomi, saame tai ruotsi'),PE),
     ('sv',t('Residents with Swedish as mother tongue, %','Ruotsinkieliset asukkaat, %'),'%',t('Aluesarjat 004p, 2025','Aluesarjat 004p, 2025'),PE),
     ('pop',t('Residents (31 December 2025)','Asukkaat (31.12.2025)'),'',RS,PE),
     ('dens',t('Residents per km²','Asukkaita / km²'),'',RS+t('; land area from the city boundary','; maapinta-ala kaupungin rajoista'),PE),
     ('kid',t('Children aged 0–15, %','0–15-vuotiaat, %'),'%',RS,PE),
     ('old',t('Residents aged 65 and over, %','65 vuotta täyttäneet, %'),'%',RS,PE),
     ('chg',t('Residents, change 2015–2025','Asukasmäärän muutos 2015–2025'),'%',t('Aluesarjat 004r, 31 December 2015 and 2025. Blank where the area had fewer than 500 residents in 2015','Aluesarjat 004r, 31.12.2015 ja 2025. Tyhjä, jos alueella oli alle 500 asukasta vuonna 2015'),GR),
     ('prj',t('Projected change 2025–2035','Ennustettu muutos 2025–2035'),'%',t('City of Helsinki population projection 2025, base option (Aluesarjat 006c)','Helsingin kaupungin väestöennuste 2025, perusvaihtoehto (Aluesarjat 006c)'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','prj','low','un','fl','sv','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='prj')?(v>0?'+':'')+nf(v,1)+(LOC=='fi-FI'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[60.13,24.78],[60.30,25.25]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[59.9,24.3],[60.55,25.7]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: City of Helsinki, Wikidata, Overture Maps Foundation','Tiedot: Helsingin kaupunki, Wikidata, Overture Maps Foundation')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','kirkkorakennuksessa OpenStreetMapin mukaan.'),'address':t('at the point given by Wikidata or the Overture Maps listing; not on OpenStreetMap yet.','Wikidatan tai Overture Mapsin ilmoittamassa pisteessä; ei vielä OpenStreetMapissa.'),'none':t('not placed on the map.','ei sijoitettu kartalle.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Rautatieasema')+"':s[3].replace(/\\bJ\\b/g,'"+t('commuter trains','lähijunat')+"').replace(/\\bM(\\d)/g,'Metro M$1').replace(/\\bL15\\b/g,'"+t('Jokeri light rail 15','Jokerin pikaraitiotie 15')+"'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/helsinki"+('/fi' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='helsinki_"+t('church_map','kirkkokartta')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','kaksi lähdettä')+"':'"+t('one source','yksi lähde')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','asema')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its three parts','sen kolmesta osasta'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Helsinki')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','kaksi lähdettä')+"':'"+t('one source','yksi lähde')+"'):k=='p'?(c.p=='building'?'"+t('building','rakennus')+"':'"+t('listed point','ilmoitettu piste')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','kaksi lähdettä')+"':'"+t('one source','yksi lähde')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*55400)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','prj','low','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='fi-FI'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='fi-FI'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro and commuter train stations only (','Vain metro- ja lähijuna-asemat (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','asemaa')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='helsinki_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE=R
exec(open(W+'build/fi_dict.py').read())
def fi_atoms(s,nres):
    FI['Colour the %d areas by'%nres]='Väritä %d aluetta mittarilla'%nres
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: FI.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in PL_FIX:
        if a not in s: print('FI_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'helsinki/data/';os.makedirs(P,exist_ok=True)
    with open(P+'helsinki_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','denomination','sources','address','major_district','sub_district','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'helsinki_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'helsinki_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['sub_district_code','sub_district','name_sv','major_district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p.get('ns',''),p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','fi'):
        s,D,N,POP,RATE=build(lang)
        if lang=='fi': s=fi_atoms(s,sum(1 for f in D['nta']['features'] if f['properties']['res']))
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('helsinki/fi/' if lang=='fi' else 'helsinki/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
