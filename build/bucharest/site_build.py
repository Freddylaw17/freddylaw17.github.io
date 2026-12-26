# Build churchmaps.org/bucharest (English) and /bucharest/ro/ (Romanian) from the live Frankfurt English page (same layout and app).
# Romanian: the five card/findings/method functions are written in Romanian in site_text.py, the remaining interface
# atoms are translated by ro_dict.py in ro_atoms().
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/bu/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='23 decembrie 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('O','Romanian Orthodox','Ortodocși români','#b23a3a'),('E','Other Orthodox and Oriental','Alți ortodocși și orientali','#8a6d1f'),('C','Roman Catholic','Romano-catolici','#7d3c98'),
 ('G','Greek-Catholic','Greco-catolici','#a05195'),('L','Lutheran and Reformed','Luterani și reformați','#2f6fb0'),('P','Baptist','Baptiști','#d2691e'),('T','Pentecostal and charismatic','Penticostali și harismatici','#c2185b'),
 ('V','Other evangelical','Alți evanghelici','#6b8e23'),('A','Anglican','Anglicani','#5c6bc0'),('D','Seventh-day Adventist','Adventiști de ziua a șaptea','#2e8b57'),('X','Denomination not stated','Confesiune nedeclarată','#9aa0a6')]
LANG_RU={'English':'engleză','Hungarian':'maghiară','German':'germană','Greek':'greacă','Armenian':'armeană','Russian (Old Rite)':'rusă (rit vechi)','Arabic / Coptic':'arabă / coptă','Italian':'italiană','Korean':'coreeană','Deaf (sign language)':'surzi (limbaj mimico-gestual)'}
SRC_EN={'arb':'Archdiocese of Bucharest parish list','arcb':'Roman Catholic Archdiocese of Bucharest parish list','cimec':'national register of places of worship (CIMEC)','osm':'OpenStreetMap','ov':'Overture Maps places','wd':'Wikidata'}
SRC_RU={'arb':'Lista parohiilor Arhiepiscopiei Bucureștilor','arcb':'Lista parohiilor Arhiepiscopiei Romano-Catolice de București','cimec':'Repertoriul lăcașurilor de cult (CIMEC)','osm':'OpenStreetMap','ov':'Locuri Overture Maps','wd':'Wikidata'}
EV_RO={'church body list':'lista cultului','OpenStreetMap denomination tag':'eticheta de confesiune din OpenStreetMap','name':'numele','name or listing category':'numele sau categoria din listare',
 'national register of places of worship':'repertoriul național al lăcașurilor de cult','parish list':'lista parohiilor','':''}
EV_EN={'church body list':'church body’s list'}
FLAT=re.compile(r'\b(ap|apt|bl|sc|et|etaj|cam)\.?\s*\d',re.I)
def clean_addr(a):
    a=re.sub(r',?\s*(jud\.?|județul)\s*Ilfov.*$','',a or '',flags=re.I).strip(' ,');a=re.sub(r',?\s*(București|Bucuresti)\s*$','',a).strip(' ,')
    if FLAT.search(a): a=re.split(FLAT,a)[0].strip(' ,')
    if re.search(r'tel|e-?mail|@|\d{4}[ .]\d{3}',a,re.I): return ''
    return a
LANGS=[('English',r'international|english|anglican|\bchurch\b|rccg'),('Hungarian',r'reformat|maghiar|calvineum'),('German',r'luteran|lutheran|evanghelic[aă] c\.?\s*a|german'),('Greek',r'greac|greek'),('Armenian',r'armean|armenian'),('Russian (Old Rite)',r'rit vechi|lipoven'),('Arabic / Coptic',r'copt'),('Italian',r'italian'),('Korean',r'corean|korean'),('Deaf (sign language)',r'surz|surdo')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or ''),re.I)]
def make_D(lang):
    ru=lang=='ro'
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
        den=(c.get('den_ro') if ru else c.get('den')) or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=clean_addr(c.get('adr') or c.get('a') or '') if c.get('prec')!='listing' else ''
        nm=c['n'] or c.get('n_dir')
        if not nm: nm='Biserică (fără nume în OpenStreetMap)' if ru else 'Church (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|outlook\.|facebook\.com/profile|wordpress\.com/?$|paginauniversala|pivpiv',w): w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=en,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else {'listing':'listing','locality':'village','street':'street'}.get(c.get('prec'),'address'),w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_RO.get(c.get('ev') or '',c.get('ev') or '') if ru else EV_EN.get(c.get('ev') or '',c.get('ev') or '')),lt=lt,ch='',sv=''))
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
OPENCONG={l:_oc(l) for l in ('en','ro')};REFLINE={l:_rl(l) for l in ('en','ro')};OPENNTA={l:_on(l) for l in ('en','ro')};FINDINGS={l:_fi(l) for l in ('en','ro')};ABOUT={l:_ab(l) for l in ('en','ro')}
def build(lang):
    ru=lang=='ro';t=lambda en,r: r if ru else en
    src=open(W+'fr_en_nodata.html').read()
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d')
    NA=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NR=D['gap']['n']
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    RATE=N/POP*1e4
    fN=lambda x:(f'{x:,}'.replace(',','.') if ru else f'{x:,}')
    def sub(s,old,new,cnt=1):
        n=s.count(old)
        if n!=cnt: sys.exit(f'{lang}: {n}x {old[:100]!r}')
        return s.replace(old,new)
    def cutf(s,a,b,new):
        i=s.index(a);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
    me='/bucharest/ro/' if ru else '/bucharest/'
    TITLE=t('Bucharest church map: %s churches by area'%fN(N),'Harta bisericilor din București: %s biserici pe zone'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Bucharest and Ilfov County, for churches, mission groups and researchers planning where to serve. All 6 sectors (93 neighbourhoods) and 40 Ilfov towns and communes with 2025 residents, growth since 2011, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Hartă gratuită a {fN(N)} de biserici creștine din București și județul Ilfov, pentru biserici, misiuni și cercetători care plănuiesc unde să slujească. Toate cele 6 sectoare (93 de cartiere) și cele 40 de orașe și comune din Ilfov, cu locuitorii din 2025, creșterea din 2011, accesul pe jos la biserici și un indice al golurilor de prezență a Bisericii (Church Presence Gap Index). Un repertoriu cu surse și lacune declarate.')
    DS=t('Bucharest Churches and City Data','Bisericile și datele orașului București')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"București și județul Ilfov / Bucharest and Ilfov County, Romania"},"temporalCoverage":"2011/2025",
         "distribution":[{"@type":"DataDownload","name":"bucharest_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/bucharest/data/bucharest_areas.csv"},{"@type":"DataDownload","name":"bucharest_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/bucharest/data/bucharest_churches.csv"},{"@type":"DataDownload","name":"bucharest_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/bucharest/data/bucharest_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","biserici București","parohii","Ilfov","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="ro" href="https://churchmaps.org/bucharest/ro/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/bucharest/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/bucharest/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/bucharest.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="ro">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="ro_RO">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    PM=f'{POP/1e6:.2f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Bucharest and Ilfov County, Romania: the 6 sectors of Bucharest split into 93 neighbourhoods and the 40 towns and communes of Ilfov, {PM} million residents in 2025. Area colours show residents, density, population change 2011–2021, recent movers, children and older people, walking access to churches and a two-part Church Presence Gap Index.',
        f'O hartă gratuită și deschisă a {fN(N)} de biserici creștine din București și județul Ilfov: cele 6 sectoare ale Bucureștiului împărțite în 93 de cartiere și cele 40 de orașe și comune din Ilfov, {PM.replace(".",",")} milioane de locuitori în 2025. Culorile zonelor arată locuitorii, densitatea, schimbarea populației 2011–2021, persoanele mutate recent, copiii și vârstnicii, accesul pe jos la biserici și un indice în două părți al golurilor de prezență a Bisericii.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Este un repertoriu cu surse și lacune declarate, nu un recensământ. Harta interactivă necesită JavaScript.')+
      '</p><p>'+t('Also: <a href="/bucharest/ro/">Versiunea în limba română</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','De asemenea: <a href="/bucharest/">English version</a> · <a href="/london/">harta bisericilor din Londra</a> · <a href="/">ChurchMaps</a>. Autor: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Bucharest Churches and <em>City Data</em>','Bisericile și <em>datele orașului</em> București')+' <span class="pv">'+t('Version','Versiunea')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/bucharest/ro/" hreflang="ro" lang="ro">Română</a>',
        'Autor: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · repertoriu cu surse și lacune declarate · '+DATE_RU+' · <a href="/bucharest/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Vizualizare')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Hartă</button><button data-v="find" aria-pressed="false">Constatări</button>\n      <button data-v="table" aria-pressed="false">Tabel</button><button data-v="about" aria-pressed="false">Metodă<span class="lg"> și surse</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/bucharest/ro/" hreflang="ro" lang="ro" title="Această hartă în limba română">Română</a>','<a class="uxcopy uxlang" id="uxlang" href="/bucharest/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Un repertoriu cu surse, nu un recensământ.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (the Archdiocese of Bucharest parish list, the national register of places of worship, OpenStreetMap, Overture Maps or Wikidata) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. Orthodox parishes are close to complete; Baptist, Pentecostal and other evangelical churches, many of which meet in rented halls, are the most often missing. Few dots in an area means “not collected”, not “no church”. Romania publishes religion figures only by county.',
        'Sunt afișate <span id="ntot"></span> biserici: <span id="nd"></span> confirmate de două surse (lista parohiilor Arhiepiscopiei Bucureștilor, repertoriul național al lăcașurilor de cult, OpenStreetMap, Overture Maps sau Wikidata) și <span id="ns"></span> dintr-o singură sursă. Sunt afișate doar lăcașurile de cult cu adresă publică. Parohiile ortodoxe sunt aproape complete; bisericile baptiste, penticostale și alte biserici evanghelice, multe în săli închiriate, lipsesc cel mai des. Puține puncte într-o zonă înseamnă „neadunate”, nu „nicio biserică”. Datele despre religie sunt publicate doar pe județe.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option><option value="street">At the street of the listed address</option><option value="listing">At the map listing (Overture Maps)</option><option value="village">At the village centre</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (93 neighbourhoods, 40 Ilfov towns and communes)</option><option value="bor">6 sectors and Ilfov County (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with two parts of equal weight (residents per church within a 15-minute walk, and growth). Romania publishes religion figures only by county and no deprivation figures for neighbourhoods, so London’s parts “not Christian” and “deprivation” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Indicați o zonă pentru a-i vedea numele. Atingeți-o pentru cifre. Indicele golurilor de prezență a Bisericii urmează harta Londrei, cu două părți de pondere egală (locuitori pe biserică la 15 minute de mers pe jos și creșterea). România publică date despre religie doar pe județe și nu are date despre sărăcie pe cartiere, așa că părțile londoneze „necreștini” și „sărăcie” nu pot fi folosite; alte religii nu sunt niciodată socotite drept nevoie. <a href="#" data-go="about">Cum sunt construite datele</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official Metrorex line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Bucharest areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Bucharest"')
    if ru: s=s.replace('data-map="Bucharest"','data-map="Bucharest RO"')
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
    RS=t('INS (National Institute of Statistics): 2021 census 1 km grid placed on residential buildings, scaled to sector and commune census totals and to the INS estimate for 1 January 2025','INS: grila de 1 km a recensământului din 2021, repartizată pe clădirile de locuit, ajustată la totalurile recensământului pe sectoare și comune și la estimarea INS pentru 1 ianuarie 2025')
    CA=t('Churches and access','Biserici și acces');PE=t('People','Populație');GR=t('Growth','Creștere')
    M=[('none',t('No colour (plain map)','Fără culoare (hartă simplă)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Indicele golurilor de prezență a Bisericii (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Două părți, fiecare clasată 0–100 între cele {NR} zone cu cel puțin 1.000 de locuitori, apoi mediate: locuitori pe biserică la 15 minute de mers pe jos și creșterea. Mai mare = gol mai mare. Atingeți o zonă pentru intervalul locului"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Locuitori pe biserică la 15 minute de mers pe jos'),'',t('Two-step floating catchment on the Overture Maps street and path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Metoda bazinului mobil în doi pași (2SFCA) pe rețeaua de străzi și alei Overture Maps, 1.200 m, de la locuitorii repartizați pe clădiri. Peste 50.000 înseamnă că puțini locuitori pot ajunge la vreo biserică'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Locuitori fără nicio biserică de pe această hartă la 15 minute de mers pe jos, %'),'%',t('1,200 m on the street and path network from homes to churches on this map','1.200 m pe rețeaua de străzi și alei de la locuințe la bisericile de pe hartă'),CA),
     ('walk',t('Average walk to the nearest church, metres','Distanța medie până la cea mai apropiată biserică, metri'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Media distanței pe rețea de la locuințe, ponderată cu locuitorii, maximum 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Biserici de pe hartă la 10.000 de locuitori'),'',t('Churches placed in the area, residents on 1 January 2025','Bisericile din zonă, locuitori la 1 ianuarie 2025'),CA),
     ('pop',t('Residents (1 January 2025, estimate)','Locuitori (1 ianuarie 2025, estimare)'),'',RS,PE),
     ('dens',t('Residents per km²','Locuitori pe km²'),'',RS+t('; area from the boundary','; suprafața după limită'),PE),
     ('kid',t('Children aged 0–14, %','Copii de 0–14 ani, %'),'%',t('2021 census 1 km grid (Eurostat), placed on residential buildings','Grila de 1 km a recensământului din 2021 (Eurostat), repartizată pe clădirile de locuit'),PE),
     ('old',t('Residents aged 65 and over, %','Locuitori de 65 de ani și peste, %'),'%',t('2021 census 1 km grid (Eurostat), placed on residential buildings','Grila de 1 km a recensământului din 2021 (Eurostat), repartizată pe clădirile de locuit'),PE),
     ('chg',t('Residents, change 2011–2021','Schimbarea numărului de locuitori, 2011–2021'),'%',t('2011 and 2021 census 1 km grids placed on buildings and scaled to sector and commune census totals. Blank where fewer than 1,000 lived there in 2011','Grilele de 1 km ale recensămintelor din 2011 și 2021, repartizate pe clădiri și ajustate la totalurile pe sectoare și comune. Gol unde în 2011 locuiau mai puțin de 1.000 de persoane'),GR),
     ('chg21',t('Moved in during the year before the 2021 census, %','Mutați în anul dinaintea recensământului din 2021, %'),'%',t('Share of residents whose usual residence one year before the census (1 December 2021) was elsewhere in Romania or abroad. 2021 census 1 km grid (Eurostat)','Ponderea locuitorilor a căror reședință obișnuită cu un an înainte de recensământ (1 decembrie 2021) era în altă parte în România sau în străinătate. Grila de 1 km a recensământului din 2021 (Eurostat)'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+(LOC=='ro-RO'?'\u00a0%':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[44.28,25.88],[44.66,26.38]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[44.0,25.5],[45.0,26.8]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: INS and Eurostat census grid, Archdiocese of Bucharest, Roman Catholic Archdiocese of Bucharest, CIMEC register, Overture Maps, Wikidata','Date: INS și grila Eurostat a recensământului, Arhiepiscopia Bucureștilor, Arhiepiscopia Romano-Catolică de București, repertoriul CIMEC, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','la clădirea bisericii, ca în OpenStreetMap.'),
        'address':t('at the address in the church body’s list; not on OpenStreetMap yet.','la adresa din lista cultului; încă nu apare în OpenStreetMap.'),
        'street':t('on the street of the address in the church body’s list (the house number could not be placed); not on OpenStreetMap yet, so the dot may be a few hundred metres off.','pe strada adresei din lista cultului (numărul nu a putut fi localizat); încă nu apare în OpenStreetMap, deci punctul poate fi deplasat cu câteva sute de metri.'),
        'listing':t('at the place listed on Overture Maps (from Meta and Microsoft listings); no address is shown because the listing gives none that was checked.','la locul din Overture Maps (din listările Meta și Microsoft); adresa nu este afișată pentru că nu a fost verificată.'),
        'village':t('at the centre of the village named in the list; the church is somewhere in that village.','în centrul satului din listă; biserica se află undeva în acel sat.'),
        'none':t('not placed on the map.','neplasată pe hartă.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Gară sau haltă')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Metrou ')+"M$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/bucharest"+('/ro' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='bucharest_"+t('church_map','harta_bisericilor')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','stație')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its two parts','celor două părți ale sale'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Bucharest')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"'):k=='p'?(c.p=='building'?'"+t('building','clădire')+"':'"+t('listed address or place','adresă sau loc din listă')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','două surse')+"':'"+t('one source','o sursă')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*79500)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+(LOC=='ro-RO'?'\u00a0%':'%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='ro-RO'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro stations only (','Doar stațiile de metrou (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','stații')+"';")
    if not ru: app=app.replace("BORO.length+' districts</button>","BORO.length+' sectors and county</button>")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='bucharest_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open(W+'build/ro_dict.py').read())
def ro_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: RO.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in RO_FIX:
        if a not in s: print('RO_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'bucharest/data/';os.makedirs(P,exist_ok=True)
    with open(P+'bucharest_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','district','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'bucharest_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'bucharest_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','ro'):
        s,D,N,POP,RATE=build(lang)
        if lang=='ro': s=ro_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('bucharest/ro/' if lang=='ro' else 'bucharest/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
