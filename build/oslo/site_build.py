# Build churchmaps.org/oslo (English) and /oslo/no/ (Norwegian Bokmål) from the live Frankfurt English page (same layout and app).
# Norwegian: the five card/findings/method functions are written in Norwegian in site_text.py, the remaining interface
# atoms are translated by nb_dict.py in nb_atoms().
import json,re,sys,os,csv,math
W='/tmp/os/'
VERSION='1.0';DATE='23 December 2026';DATE_NB='23. desember 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('N','Church of Norway','Den norske kirke','#2f6fb0'),('T','Pentecostal and charismatic','Pinsemenigheter og karismatiske','#c2185b'),
 ('V','Other Protestant and evangelical','Andre protestantiske og evangelikale','#6b8e23'),('L','Other Lutheran','Andre lutherske','#4aa3c8'),
 ('O','Orthodox','Ortodokse','#b23a3a'),('P','Baptist','Baptister','#d2691e'),('C','Catholic','Katolske','#7d3c98'),('M','Methodist','Metodister','#8a6d1f'),
 ('D','Seventh-day Adventist','Syvendedags adventister','#2e8b57'),('A','Anglican','Anglikanske','#5c6bc0'),('X','Denomination not stated','Kirkesamfunn ikke oppgitt','#9aa0a6')]
SRC_EN={'ks':'Church of Norway building register (Kirkesøk)','osm':'OpenStreetMap','ov':'Overture Maps','wd':'Wikidata','br':'Brønnøysund Register of Legal Entities'}
SRC_NB={'ks':'Den norske kirkes kirkebyggregister (Kirkesøk)','osm':'OpenStreetMap','ov':'Overture Maps','wd':'Wikidata','br':'Enhetsregisteret (Brønnøysund)'}
exec(open(W+'build/nb_terms.py').read())
LANGS=[('English',r'international|english|\bchurch\b|fellowship|rccg|redeemed|catch the fire|c3 |anglican|church of england|in america|jesus is lord|gospel church'),('Eritrean',r'eritre'),('Ethiopian',r'ethiop|mekane'),('Tigrayan',r'tigray'),
 ('Korean',r'korea'),('Chinese',r'chinese|kines'),('Persian',r'persian|farsi|iran'),('Spanish',r'spanish|latin|hispan|iglesia'),('Portuguese (Brazil)',r'brazil|brasil'),('Vietnamese',r'vietnam'),('Nepali',r'nepal'),
 ('Russian',r'russian'),('Greek',r'greek orthodox'),('Serbian',r'serbian'),('Arabic (Coptic)',r'coptic'),('Ukrainian',r'ukrain'),('Romanian',r'roman'),('German',r'german|deutsch|ekd'),('Swedish',r'sweden|svensk'),
 ('Latvian',r'latvia'),('Icelandic',r'iceland'),('Ghanaian',r'ghana'),('Nigerian',r'nigeria'),('Filipino',r'philippin|filip'),('Tamil',r'tamil'),('Oromo',r'oromo'),('Deaf (sign language)',r'døv|deaf')]
def langs(c):
    txt=(c['n'] or '')+' '+re.sub(r'Church of Norway.*','',c.get('den') or '')
    out=[l for l,rx in LANGS[1:] if re.search(rx,txt,re.I)]
    if re.search(r'international|english',c['n'] or '',re.I) or re.search(r'English-speaking|Church of England|in America',c.get('den') or ''): out=['English']+out
    return out
def make_D(lang):
    nb=lang=='nb'
    fam=[[k,(r if nb else e),c] for k,e,r,c in FAM if any(x['g']==k for x in B['cong'])];FN={f[0]:f[1] for f in fam}
    feats=json.loads(json.dumps(B['feats']));boro=json.loads(json.dumps(B['boro']))
    names={f['properties']['id']:f['properties']['n'] for f in feats};okr={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[];S=SRC_NB if nb else SRC_EN
    for c in B['cong']:
        u=str(c['uid']);srcs=c['srcs']
        dn='; '.join(S[s]+(' '+c['wd'] if s=='wd' and c.get('wd') else '')+(' '+c['br'] if s=='br' and c.get('br') else '') for s in srcs)
        den=c.get('den') or ''
        if nb: den=DEN_NB.get(den,den)
        ev=c.get('ev') or ''
        ev=EV_NB.get(ev,ev) if nb else EV_EN.get(ev,ev)
        lt=langs(c);lt=[LANG_NB.get(l,l) for l in lt] if nb else lt
        cid=('k'+str(c['ks'])) if c.get('ks') else ('b'+c['br'] if c.get('br') else (c.get('osm') or 'x'+u))
        d=dict(id=re.sub(r'[^A-Za-z0-9]','',cid)[:24],n=re.sub(r'\s+',' ',c['n']).strip(),ne='',g=c['g'],fm=FN[c['g']],dn=dn,a=c.get('a') or '',z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p=c.get('p') or 'address',w='',t=den or FN[c['g']],tb='tag',ti='d' if len(srcs)>=2 else 's',ev=ev,lt=lt,ch='',sv='')
        if c.get('ks'):
            d['sk']=(c.get('sokn') or '').replace(' Sokn',' sokn');d['yr']=c.get('yr') or '';d['cap']=str(c.get('cap') or '')
        if c.get('hosted'): d['ho']=1
        cong.append(d)
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if nb: L['n']=L['nn']
        del L['nn']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'build/site_text.py').read());exec(open(W+'build/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','nb')};REFLINE={l:_rl(l) for l in ('en','nb')};OPENNTA={l:_on(l) for l in ('en','nb')};FINDINGS={l:_fi(l) for l in ('en','nb')};ABOUT={l:_ab(l) for l in ('en','nb')}
def build(lang):
    ru=lang=='nb';t=lambda en,r: r if ru else en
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
    me='/oslo/no/' if ru else '/oslo/'
    TITLE=t('Oslo church map: %s churches by area'%fN(N),'Kirkekart for Oslo: %s kirker etter område'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Oslo, for churches, mission groups and researchers planning where to serve. All 15 districts and {NA} sub-districts with 2026 residents, growth, low income, walking access to churches and a Church Presence Gap Index.',
           f'Gratis kart over {fN(N)} kristne kirker i Oslo for kirker, misjonsorganisasjoner og forskere som planlegger hvor de skal tjene. Alle 15 bydeler og {NA} delbydeler med innbyggere i 2026, vekst, lavinntekt, gangavstand til kirker og en indeks for manglende kirkenærvær.')
    DS=t('Oslo Churches and City Data','Kirker og bydata for Oslo')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":'nb' if ru else 'en',"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":'nb' if ru else 'en',"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Oslo, Norway"},"temporalCoverage":"2016/2036",
         "distribution":[{"@type":"DataDownload","name":"oslo_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/oslo/data/oslo_areas.csv"},{"@type":"DataDownload","name":"oslo_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/oslo/data/oslo_churches.csv"},{"@type":"DataDownload","name":"oslo_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/oslo/data/oslo_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","kirker i Oslo","menigheter","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="nb" href="https://churchmaps.org/oslo/no/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/oslo/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/oslo/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/oslo.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="nb">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="nb_NO">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    P2=f'{POP:,.0f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Oslo, Norway: all 15 districts (bydeler), Sentrum and Marka, and {NA} sub-districts (delbydeler), {P2} residents on 1 January 2026. Area colours show residents, density, change since 2016, the projection to 2036, low income, children and older people, walking access to churches and a three-part Church Presence Gap Index.',
        f'Et gratis, åpent kart over {fN(N)} kristne kirker i Oslo: alle 15 bydeler, Sentrum og Marka og {NA} delbydeler, {fN(int(POP))} innbyggere 1. januar 2026. Fargene viser innbyggere, tetthet, endring siden 2016, framskriving til 2036, lavinntekt, barn og eldre, gangavstand til kirker og en tredelt indeks for manglende kirkenærvær.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Det er en kildebasert oversikt med oppgitte hull, ikke en telling. Det interaktive kartet krever JavaScript.')+
      '</p><p>'+t('Also: <a href="/oslo/no/">Norsk versjon</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Se også: <a href="/oslo/">English version</a> · <a href="/london/">kirkekart for London</a> · <a href="/">ChurchMaps</a>. Laget av Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Oslo Churches and <em>City Data</em>','Kirker og <em>bydata</em> for Oslo')+' <span class="pv">'+t('Version','Versjon')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/oslo/no/" hreflang="nb" lang="nb">Norsk</a>',
        'Laget av <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · kildebasert oversikt med oppgitte hull · '+DATE_NB+' · <a href="/oslo/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Visning')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Kart</button><button data-v="find" aria-pressed="false">Funn</button>\n      <button data-v="table" aria-pressed="false">Tabell</button><button data-v="about" aria-pressed="false">Metode<span class="lg"> og kilder</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/oslo/no/" hreflang="nb" lang="nb" title="Dette kartet på norsk">Norsk</a>','<a class="uxcopy uxlang" id="uxlang" href="/oslo/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','En kildebasert oversikt, ikke en telling.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Church of Norway register, OpenStreetMap, Overture Maps, Wikidata or the Brønnøysund register) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. Catholic Mass centres and migrant churches that rent rooms are the most often missing. Few dots in an area means “not collected”, not “no church”. Norway publishes religion figures only for the whole municipality.',
        '<span id="ntot"></span> kirker vises: <span id="nd"></span> er bekreftet av to kilder (Den norske kirkes register, OpenStreetMap, Overture Maps, Wikidata eller Enhetsregisteret) og <span id="ns"></span> av bare én. Bare gudshus med offentlig adresse vises. Katolske messesteder og migrantmenigheter som leier lokaler, mangler oftest. Få punkter i et område betyr «ikke registrert», ikke «ingen kirke». Tall for tro publiseres bare for hele kommunen.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap or the Church of Norway register)</option><option value="address">At the listed address</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} sub-districts (delbydeler)</option><option value="bor">{len(D["boro"])} districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      'Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (low income, residents per church within a 15-minute walk, and growth). Norway publishes religion figures only for the whole municipality, so London’s part “not Christian” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> T-bane (Oslo Metro) lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and T-bane stations</option><option value="ada">T-bane stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with Ruter’s line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Oslo areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Oslo NO"' if ru else 'data-map="Oslo"')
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
    RS=t('Oslo kommune statistics bank (OK-BEF002), population by delbydel on 1 January 2026, from the National Population Register','Oslo kommunes statistikkbank (OK-BEF002), befolkning per delbydel 1. januar 2026, fra Folkeregisteret')
    CA=t('Churches and access','Kirker og tilgjengelighet');PE=t('People','Befolkning');GR=t('Growth','Vekst');NE=t('Need','Behov')
    M=[('none',t('No colour (plain map)','Ingen farge (enkelt kart)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Indeks for manglende kirkenærvær (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} sub-districts with 3,000 or more residents, then averaged: low income, residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Tre deler, hver rangert 0–100 blant de {NR} delbydelene med minst 3 000 innbyggere, deretter slått sammen: lavinntekt, innbyggere per kirke innen 15 minutters gange og vekst. Høyere = større gap. Trykk på et område for spennet i plasseringen"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Innbyggere per kirke innen 15 minutters gange'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Totrinns flytende nedslagsfelt (2SFCA) på stinettet i OpenStreetMap, 1 200 m, fra innbyggere plassert på boligbyggene. Over 50 000 betyr at få innbyggere kan gå til noen kirke'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Innbyggere uten en kirke fra dette kartet innen 15 minutters gange, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1 200 m på stinettet i OpenStreetMap fra boliger til kirker på kartet'),CA),
     ('walk',t('Average walk to the nearest church, metres','Gjennomsnittlig gangavstand til nærmeste kirke, meter'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Gjennomsnittlig avstand langs stinettet fra boligene, vektet etter innbyggere, høyst 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Kirker på kartet per 10 000 innbyggere'),'',t('Churches placed in the area, residents on 1 January 2026','Kirker i området, innbyggere 1. januar 2026'),CA),
     ('low',t('Households with persistent low income, %','Husholdninger med vedvarende lavinntekt, %'),'%',t('Oslo kommune (OK-INN007), 2024: EU scale, below 60% of the median, three-year average. High in student areas','Oslo kommune (OK-INN007), 2024: EU-skala, under 60 % av medianen, treårsgjennomsnitt. Høy i studentområder'),NE),
     ('pop',t('Residents (1 January 2026)','Innbyggere (1. januar 2026)'),'',RS,PE),
     ('dens',t('Residents per km²','Innbyggere per km²'),'',RS+t('; land area of the grunnkretser (Kartverket, SSB)','; areal av grunnkretsene (Kartverket, SSB)'),PE),
     ('kid',t('Children aged 0–15, %','Barn 0–15 år, %'),'%',t('Oslo kommune statistics bank (OK-BEF002), 1 January 2026','Oslo kommunes statistikkbank (OK-BEF002), 1. januar 2026'),PE),
     ('old',t('Residents aged 67 and over, %','Innbyggere 67 år og eldre, %'),'%',t('Oslo kommune statistics bank (OK-BEF002), 1 January 2026','Oslo kommunes statistikkbank (OK-BEF002), 1. januar 2026'),PE),
     ('chg',t('Residents, change 2016–2026','Endring i innbyggertall, 2016–2026'),'%',t('Oslo kommune statistics bank (OK-BEF002), 1 January 2016 and 2026','Oslo kommunes statistikkbank (OK-BEF002), 1. januar 2016 og 2026'),GR),
     ('proj',t('Residents, projected change 2026–2036','Framskrevet endring i innbyggertall, 2026–2036'),'%',t('Oslo kommune population projection by delbydel (OK-BEF038)','Oslo kommunes befolkningsframskriving per delbydel (OK-BEF038)'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','proj','kid','old','low'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='proj')?(v>0?'+':'')+nf(v,1)+(LOC=='nb-NO'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[59.81,10.56],[60.0,10.95]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[59.55,10.1],[60.4,11.4]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: Oslo kommune, SSB, Kartverket, Church of Norway, Brønnøysund Register Centre, Overture Maps, Wikidata','Data: Oslo kommune, SSB, Kartverket, Den norske kirke, Brønnøysundregistrene, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap or in the Church of Norway register.','ved kirkebygget, slik det er kartlagt i OpenStreetMap eller i Den norske kirkes register.'),'address':t('at the address in the register or the church body’s list (found with Kartverket’s address search), or at its Overture Maps or Wikidata point; not on OpenStreetMap yet.','på adressen i registeret eller kirkesamfunnets liste (funnet med Kartverkets adressesøk), eller på punktet i Overture Maps eller Wikidata; ikke i OpenStreetMap ennå.'),'none':t('not placed on the map.','ikke plassert på kartet.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Jernbanestasjon')+"':'"+t('T-bane ','T-bane ')+"'+s[3])"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/oslo"+('/no' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='oslo_"+t('church_map','kirkekart')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','stasjon')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its three parts','av de tre delene'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Oslo')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"'):k=='p'?(c.p=='building'?'"+t('building','bygg')+"':'"+t('listed address','oppgitt adresse')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','to kilder')+"':'"+t('one source','én kilde')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*55800)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['low','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='nb-NO'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='nb-NO'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('T-bane stations only (','Bare T-banestasjoner (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stasjoner')+"';")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='oslo_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/freddylaw17.github.io/'
exec(open(W+'build/nb_dict.py').read())
def nb_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: NB.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in NB_FIX:
        if a not in s: print('NB_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'oslo/data/';os.makedirs(P,exist_ok=True)
    with open(P+'oslo_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','family','denomination','sources','address','district','sub_district','placed','evidence','denomination_evidence','church_of_norway_parish','built','approved_seats','meets_in_another_church_building','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c.get('sk',''),c.get('yr',''),c.get('cap',''),'yes' if c.get('ho') else '',c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','fm','t','dn','a','b','nt')}} for c in D['cong']]},open(P+'oslo_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'oslo_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','delbydel_code','sub_district','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['c'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','nb'):
        s,D,N,POP,RATE=build(lang)
        if lang=='nb': s=nb_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('oslo/no/' if lang=='nb' else 'oslo/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    downloads(out['en'])
