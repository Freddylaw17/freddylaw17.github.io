# Build churchmaps.org/budapest (English) and /budapest/hu/ (Hungarian) from the live Frankfurt English page (same layout and app).
# Hungarian: the five card/findings/method functions are written in Hungarian in site_text_bp.py, the remaining interface
# atoms are translated by hu_dict.py in hu_atoms().
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/bp/'
VERSION='1.0';DATE='23 December 2026';DATE_RU='2026. december 23.';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('C','Roman Catholic','Római katolikus','#7d3c98'),('G','Greek Catholic and other Eastern Catholic','Görögkatolikus és más keleti katolikus','#a05195'),('R','Reformed','Református','#2f6fb0'),
 ('L','Lutheran','Evangélikus (lutheránus)','#1b9e9e'),('O','Orthodox','Ortodox','#b23a3a'),('P','Baptist','Baptista','#d2691e'),('M','Methodist and Wesleyan','Metodista és wesleyánus','#8c564b'),
 ('T','Pentecostal and charismatic','Pünkösdi és karizmatikus','#c2185b'),('V','Other evangelical and free churches','Más evangéliumi és szabadegyházi','#6b8e23'),('A','Anglican','Anglikán','#5c6bc0'),
 ('D','Seventh-day Adventist','Hetednapi adventista','#2e8b57'),('X','Denomination not stated','Felekezet nincs megadva','#9aa0a6')]
LANG_RU={'English':'angol','German':'német','Slovak':'szlovák','Serbian':'szerb','Russian':'orosz','Ukrainian':'ukrán','Romanian':'román','Bulgarian':'bolgár','Korean':'koreai','Chinese':'kínai','Italian':'olasz','Polish':'lengyel','Armenian':'örmény','Ghanaian (English)':'ghánai (angol)'}
SRC_EN={'mis':'miserend.hu Catholic Mass-times directory','evl':'Lutheran Church in Hungary church list','sda':'Seventh-day Adventist congregation finder','osm':'OpenStreetMap','ov':'Overture Maps places','wd':'Wikidata'}
SRC_RU={'mis':'miserend.hu katolikus miserend-adatbázis','evl':'a Magyarországi Evangélikus Egyház templomlistája','sda':'a Hetednapi Adventista Egyház gyülekezetkeresője','osm':'OpenStreetMap','ov':'Overture Maps helyek','wd':'Wikidata'}
EV_RO={'church body list':'az egyház saját jegyzéke','OpenStreetMap denomination tag':'OpenStreetMap felekezeti címke','name':'a név','name or listing category':'a név vagy a bejegyzés kategóriája','':''}
EV_EN={'church body list':'church body’s list'}
FLAT=re.compile(r'\b(fszt|em|emelet|ajt[oó]|lph|lépcsőház)\.?\s*\d|\d+\s*/\s*\d+\s*(em|ajt)',re.I)
def clean_addr(a):
    a=re.sub(r',?\s*\d{4}\s*Budapest\s*$','',a or '',flags=re.I).strip(' ,');a=re.sub(r',?\s*Budapest\.?\s*$','',a).strip(' ,')
    a=re.sub(r'\b(\d+)\.?\s*(em|emelet|fszt)\b.*$',r'\1',a,flags=re.I)
    if FLAT.search(a): a=re.split(FLAT,a)[0].strip(' ,')
    if re.search(r'tel|e-?mail|@|\+36|\d{2}[ /-]\d{3}[ -]\d{4}',a,re.I): return ''
    return a
LANGS=[('English',r'international|english|anglican|st\\.? columba|scottish|sk[oó]t|ibc'),('German',r'n[eé]met|deutsch|german'),('Slovak',r'szlov[aá]k'),('Serbian',r'szerb|serbian'),('Russian',r'orosz|russian|московск'),('Ukrainian',r'ukr[aá]n|україн'),('Romanian',r'rom[aá]n ortodox|romanian|ortodox[aă] rom'),('Bulgarian',r'bolg[aá]r|bulgarian'),('Korean',r'woori|korean|koreai'),('Chinese',r'chinese|k[ií]nai'),('Italian',r'italian|parrocchia|chiesa'),('Polish',r'lengyel|polish|polsk'),('Armenian',r'[oö]rm[eé]ny|armenian'),('Ghanaian (English)',r'church of pentecost')]
def langs(c): return [l for l,rx in LANGS if re.search(rx,(c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or ''),re.I)]
def make_D(lang):
    ru=lang=='hu'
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
        if not nm: nm='Templom (név nélkül az OpenStreetMapen)' if ru else 'Church (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_RU[l] for l in lt] if ru else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|freemail|citromail|outlook\.|facebook\.com/profile|t\.me/|goo\.gl|wordpress\.com/?$',w): w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=en,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else {'listing':'listing','street':'street'}.get(c.get('prec'),'address'),w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_RO.get(c.get('ev') or '',c.get('ev') or '') if ru else EV_EN.get(c.get('ev') or '',c.get('ev') or '')),lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if ru: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'build/site_text_bp.py').read());exec(open(W+'build/facts_bp.py').read())
OPENCONG={l:_oc(l) for l in ('en','hu')};REFLINE={l:_rl(l) for l in ('en','hu')};OPENNTA={l:_on(l) for l in ('en','hu')};FINDINGS={l:_fi(l) for l in ('en','hu')};ABOUT={l:_ab(l) for l in ('en','hu')}
def build(lang):
    ru=lang=='hu';t=lambda en,r: r if ru else en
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
    me='/budapest/hu/' if ru else '/budapest/'
    TITLE=t('Budapest church map: %s churches by area'%fN(N),'Budapesti templomtérkép: %s templom területenként'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Budapest, for churches, mission groups and researchers planning where to serve. All 23 districts and 203 neighbourhoods with 2026 residents, growth since 2011, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Ingyenes térkép Budapest {fN(N)} keresztény templomáról egyházaknak, missziós csoportoknak és kutatóknak, akik azt tervezik, hol szolgáljanak. Mind a 23 kerület és 203 városrész a 2026-os lakosszámmal, a 2011 óta tartó növekedéssel, a templomok gyalogos elérhetőségével és egyházi jelenléti hiányindexszel. Forrásokkal alátámasztott jegyzék, megnevezett hiányokkal.')
    DS=t('Budapest Churches and City Data','Budapesti templomok és városi adatok')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Budapest, Hungary"},"temporalCoverage":"2011/2026",
         "distribution":[{"@type":"DataDownload","name":"budapest_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/budapest/data/budapest_areas.csv"},{"@type":"DataDownload","name":"budapest_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/budapest/data/budapest_churches.csv"},{"@type":"DataDownload","name":"budapest_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/budapest/data/budapest_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","Budapest","templomok","egyházak","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="hu" href="https://churchmaps.org/budapest/hu/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/budapest/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/budapest/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/budapest.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if ru:
        src=src.replace('<html lang="en">','<html lang="hu">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="hu_HU">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    PM=f'{POP/1e6:.2f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Budapest, Hungary: the 23 districts of the city and their 203 official neighbourhoods (városrészek), {PM} million residents in 2026. Area colours show residents, density, population change 2011–2022, recent movers, children and older people, walking access to churches and a two-part Church Presence Gap Index. Churches come from miserend.hu, the Lutheran and Adventist church lists, OpenStreetMap, Overture Maps and Wikidata.',
        f'Ingyenes, nyílt térkép Budapest {fN(N)} keresztény templomáról: a főváros 23 kerülete és 203 hivatalos városrésze, {PM.replace(".",",")} millió lakos 2026-ban. A területek színei a lakosságot, a népsűrűséget, a 2011–2022-es népességváltozást, a nemrég költözőket, a gyermekeket és az időseket, a templomok gyalogos elérhetőségét és a kétrészes egyházi jelenléti hiányindexet mutatják. A templomok forrásai: miserend.hu, az evangélikus és az adventista templomlista, OpenStreetMap, Overture Maps és Wikidata.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Forrásokkal alátámasztott jegyzék megnevezett hiányokkal, nem népszámlálás. Az interaktív térképhez JavaScript szükséges.')+
      '</p><p>'+t('Also: <a href="/budapest/hu/">Magyar nyelvű változat</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Továbbá: <a href="/budapest/">English version</a> · <a href="/london/">londoni templomtérkép</a> · <a href="/">ChurchMaps</a>. Készítette: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Budapest Churches and <em>City Data</em>','Budapesti templomok és <em>városi adatok</em>')+' <span class="pv">'+t('Version','Változat')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/budapest/hu/" hreflang="hu" lang="hu">Magyar</a>',
        'Készítette: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · forrásolt jegyzék megnevezett hiányokkal · '+DATE_RU+' · <a href="/budapest/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Nézet')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Térkép</button><button data-v="find" aria-pressed="false">Megállapítások</button>\n      <button data-v="table" aria-pressed="false">Táblázat</button><button data-v="about" aria-pressed="false">Módszer<span class="lg"> és források</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/budapest/hu/" hreflang="hu" lang="hu" title="Ez a térkép magyarul">Magyar</a>','<a class="uxcopy uxlang" id="uxlang" href="/budapest/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Forrásolt jegyzék, nem népszámlálás.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (miserend.hu, the Lutheran or Adventist church list, OpenStreetMap, Overture Maps or Wikidata) and <span id="ns"></span> from one source only. Only places of worship with a public address are shown. Catholic churches are close to complete; Baptist, Pentecostal and other free churches, many of which meet in rented halls, are the most often missing. Few dots in an area means “not collected”, not “no church”. Religion by district from the 2022 census could not be used.',
        'A térképen <span id="ntot"></span> templom látható: <span id="nd"></span> két forrással megerősítve (miserend.hu, az evangélikus vagy az adventista templomlista, OpenStreetMap, Overture Maps vagy Wikidata) és <span id="ns"></span> csak egy forrásból. Csak nyilvános címmel rendelkező istentiszteleti helyek szerepelnek. A katolikus templomok szinte teljesek; leggyakrabban a baptista, pünkösdi és más szabadegyházi gyülekezetek hiányoznak, amelyek közül sok bérelt teremben gyűlik össze. Ha egy területen kevés a pont, az azt jelenti, hogy „nincs összegyűjtve”, nem azt, hogy „nincs templom”. A 2022-es népszámlálás kerületi vallási adatait nem lehetett felhasználni.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option><option value="street">At the street of the listed address</option><option value="listing">At the map listing (Overture Maps)</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (official neighbourhoods)</option><option value="bor">23 districts (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with two parts of equal weight (residents per church within a 15-minute walk, and growth). Religion by district from Hungary’s 2022 census could not be reached and no deprivation index is published for neighbourhoods, so London’s parts “not Christian” and “deprivation” are not used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Mutasson egy területre a nevéért. Koppintson rá a számaiért. Az egyházi jelenléti hiányindex a londoni térképet követi két egyenlő súlyú résszel (lakos templomonként 15 perces sétán belül, és növekedés). A 2022-es népszámlálás kerületi vallási adatai nem voltak elérhetők, és a városrészekre nincs hátrányossági index, ezért a londoni „nem keresztény” és „hátrányos helyzet” rész nem szerepel; más vallást soha nem számítunk szükségletnek. <a href="#" data-go="about">Hogyan készülnek az adatok</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail and Metro stations</option><option value="ada">Metro stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official BKV line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">District</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Budapest areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Budapest"')
    if ru: s=s.replace('data-map="Budapest"','data-map="Budapest HU"')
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
    RS=t('KSH (Hungarian Central Statistical Office): 2022 census 1 km grid placed on residential buildings, scaled to district census totals and to the KSH estimate for 1 January 2026','KSH: a 2022-es népszámlálás 1 km-es rácsa lakóépületekre szétosztva, a kerületi népszámlálási összegekhez és a KSH 2026. január 1-jei becsléséhez igazítva')
    CA=t('Churches and access','Templomok és elérhetőség');PE=t('People','Népesség');GR=t('Growth','Növekedés')
    M=[('none',t('No colour (plain map)','Nincs színezés (egyszerű térkép)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Egyházi jelenlét hiányindexe (0–100)'),'',t(f"Two parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Két rész, mindkettő 0–100 között rangsorolva a {NR} legalább 1000 lakosú terület között, majd átlagolva: lakos templomonként 15 perces sétán belül, és növekedés. Magasabb = nagyobb hiány. Koppintson egy területre a helyezési sávjáért"),CA),
     ('ppc',t('Residents per church within a 15-minute walk','Lakos templomonként 15 perces sétán belül'),'',t('Two-step floating catchment on the Overture Maps street and path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Kétlépcsős mozgó vonzáskörzet (2SFCA) az Overture Maps utca- és gyalogúthálózatán, 1200 m, az épületeikre helyezett lakosoktól. 50 000 felett azt jelenti, hogy kevesen érnek el bármilyen templomot'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Lakosok, akiknek nincs a térképen szereplő temploma 15 perces sétán belül, %'),'%',t('1,200 m on the street and path network from homes to churches on this map','1200 m az utca- és gyalogúthálózaton a lakásoktól a térkép templomaiig'),CA),
     ('walk',t('Average walk to the nearest church, metres','Átlagos gyaloglás a legközelebbi templomig, méter'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','A lakásoktól mért hálózati távolság lakossággal súlyozott átlaga, legfeljebb 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Templomok a térképen tízezer lakosra'),'',t('Churches placed in the area, residents on 1 January 2026','A területen elhelyezett templomok, lakosok 2026. január 1-jén'),CA),
     ('pop',t('Residents (1 January 2026, estimate)','Lakosok (2026. január 1., becslés)'),'',RS,PE),
     ('dens',t('Residents per km²','Lakos km²-enként'),'',RS+t('; area from the boundary','; terület a határ alapján'),PE),
     ('kid',t('Children aged 0–14, %','0–14 éves gyermekek, %'),'%',t('2022 census 1 km grid (Eurostat), placed on residential buildings','A 2022-es népszámlálás 1 km-es rácsa (Eurostat), lakóépületekre szétosztva'),PE),
     ('old',t('Residents aged 65 and over, %','65 éves és idősebb lakosok, %'),'%',t('2022 census 1 km grid (Eurostat), placed on residential buildings','A 2022-es népszámlálás 1 km-es rácsa (Eurostat), lakóépületekre szétosztva'),PE),
     ('chg',t('Residents, change 2011–2022','A lakosság változása, 2011–2022'),'%',t('2011 and 2022 census 1 km grids placed on buildings and scaled to census totals. Blank where fewer than 1,000 lived there in 2011','A 2011-es és 2022-es népszámlálás 1 km-es rácsa épületekre szétosztva és a népszámlálási összegekhez igazítva. Üres, ahol 2011-ben 1000-nél kevesebben éltek'),GR),
     ('chg21',t('Moved in during the year before the 2022 census, %','A 2022-es népszámlálás előtti évben odaköltözők, %'),'%',t('Share of residents whose usual residence one year before the census (1 October 2021) was elsewhere in Hungary or abroad. 2022 census 1 km grid (Eurostat)','Azon lakosok aránya, akiknek szokásos lakóhelye egy évvel a népszámlálás előtt (2021. október 1.) máshol volt Magyarországon vagy külföldön. A 2022-es népszámlálás 1 km-es rácsa (Eurostat)'),GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+('%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[47.35,18.93],[47.61,19.33]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[47.1,18.6],[47.8,19.7]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: KSH and Eurostat census grid, miserend.hu, Lutheran Church in Hungary, Seventh-day Adventist Church in Hungary, Overture Maps, Wikidata','Adatok: KSH és Eurostat népszámlálási rács, miserend.hu, Magyarországi Evangélikus Egyház, Hetednapi Adventista Egyház, Overture Maps, Wikidata')+"')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','a templomépületnél, az OpenStreetMap szerint.'),
        'address':t('at the address in the church body’s list; not on OpenStreetMap yet.','az egyház jegyzékében szereplő címen; még nincs az OpenStreetMapen.'),
        'street':t('on the street of the address in the church body’s list (the house number could not be placed); not on OpenStreetMap yet, so the dot may be a few hundred metres off.','az egyház jegyzékében szereplő cím utcáján (a házszámot nem lehetett elhelyezni); még nincs az OpenStreetMapen, ezért a pont néhány száz méterrel eltérhet.'),
        'listing':t('at the place listed on Overture Maps (from Meta and Microsoft listings); no address is shown because the listing gives none that was checked.','az Overture Mapsben szereplő helyen (a Meta és a Microsoft bejegyzéseiből); cím nem jelenik meg, mert a bejegyzés nem ad ellenőrzött címet.'),
        'none':t('not placed on the map.','nincs elhelyezve a térképen.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Vasútállomás')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Metró ')+"M$1'))"
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/budapest"+('/hu' if ru else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='budapest_"+t('church_map','templomterkep')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','két forrás')+"':'"+t('one source','egy forrás')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','állomás')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its two parts','két részének'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Budapest')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','két forrás')+"':'"+t('one source','egy forrás')+"'):k=='p'?(c.p=='building'?'"+t('building','épület')+"':'"+t('listed address or place','jegyzékben szereplő cím vagy hely')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','két forrás')+"':'"+t('one source','egy forrás')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*75200)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+('%')")
    if ru: app=app.replace("const LOC='en-GB'","const LOC='hu-HU'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro stations only (','Csak metróállomások (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','állomás')+"';")
    if not ru: app=app.replace("BORO.length+' districts</button>","BORO.length+' districts</button>")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='budapest_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
SITE='/home/user/site/'
exec(open(W+'build/hu_dict.py').read())
def hu_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: HU.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in HU_FIX:
        if a not in s: print('HU_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'budapest/data/';os.makedirs(P,exist_ok=True)
    with open(P+'budapest_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','district','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'budapest_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'budapest_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','hu'):
        s,D,N,POP,RATE=build(lang)
        if lang=='hu': s=hu_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('budapest/hu/' if lang=='hu' else 'budapest/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
