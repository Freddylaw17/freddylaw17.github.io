# Build churchmaps.org/vienna (English) and /vienna/de/ (German) from the live Frankfurt pages (same layout and app)
import json,re,sys,os,csv,math
R='/home/user/site/';W='/tmp/vi/'
VERSION='1.0';DATE='23 December 2026';DATE_DE='23. Dezember 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('C','Catholic','Katholisch','#b23a3a'),('E','Protestant (Lutheran and Reformed)','Evangelisch (A.B. und H.B.)','#2f6fb0'),('O','Orthodox and Oriental','Orthodox und orientalisch','#8a6d1f'),
 ('A','Old Catholic and Anglican','Altkatholisch und anglikanisch','#7d3c98'),('M','Methodist','Methodistisch','#2e8b57'),('B','Baptist','Baptistisch','#d2691e'),
 ('V','Evangelical free church','Evangelikale Freikirche','#6b8e23'),('T','Pentecostal and charismatic','Pfingstlich und charismatisch','#c2185b'),('R','Mennonite','Mennonitisch','#8d6e63'),
 ('D','Adventist','Adventistisch','#5d7a1f'),('I','Independent and international','Unabhängig und international','#455a64'),('X','Denomination not stated','Nicht angegeben','#9aa0a6')]
LANG_DE={'English':'Englisch','Korean':'Koreanisch','Chinese':'Chinesisch','Arabic':'Arabisch','Persian':'Persisch','Spanish and Latin American':'Spanisch und lateinamerikanisch','Portuguese':'Portugiesisch','Polish':'Polnisch','Croatian':'Kroatisch','Serbian':'Serbisch','Romanian':'Rumänisch','Russian':'Russisch','Bulgarian':'Bulgarisch','Greek':'Griechisch','Ukrainian':'Ukrainisch','Coptic':'Koptisch','Armenian':'Armenisch','Syriac':'Syrisch','Georgian':'Georgisch','African':'Afrikanisch','Macedonian':'Mazedonisch','Hungarian':'Ungarisch','Filipino':'Philippinisch','Finnish and Swedish':'Finnisch und Schwedisch'}
SRC_EN={'sw':'City of Vienna places of worship','osm':'OpenStreetMap','wd':'Wikidata','fk':'Free Churches in Austria directory','dir':'Evangelical Church A.B. in Vienna list'}
SRC_DE={'sw':'Religionsstätten der Stadt Wien','osm':'OpenStreetMap','wd':'Wikidata','fk':'Verzeichnis der Freikirchen in Österreich','dir':'Liste der Evangelischen Kirche A.B. in Wien'}
TRAD_DE={'Katholische Kirche':'Katholische Kirche'}
def make_D(lang):
    de=lang=='de'
    fam=[[k,(d if de else e),c] for k,e,d,c in FAM];FN={f[0]:f[1] for f in fam}
    feats=B['feats'];names={f['properties']['id']:f['properties']['n'] for f in feats};bez={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[]
    for c in B['cong']:
        if c['uid'] is None: continue
        u=str(c['uid']);S=SRC_DE if de else SRC_EN
        srcs=c['srcs'];two=len(srcs)>=2
        dn='; '.join(S[s]+(' '+c['wd'] if s=='wd' and c.get('wd') else '') for s in srcs)
        den=c.get('den_sw') or c.get('den') or ''
        if re.fullmatch(r'[a-z_;-]+',den or ''): den=''
        t=den or FN[c['g']]
        a=c.get('a') or '';z=c.get('z') or ''
        if '/' in a or 'Top' in a: a=''          # flat numbers: may be a home, so the street address is not shown
        nm=c.get('n_dir') or c['n']
        lt=B['langs'].get(c['ids'][0],[]);lt=[LANG_DE[l] for l in lt] if de else lt
        w=c.get('w') or ''
        if w.startswith('mailto') : w=''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,g=c['g'],fm=FN[c['g']],dn=dn,a=(a+(', '+z if z else '')).strip(', '),z=z,b=bez[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else 'address',w=w,t=t,tb='tag',ti='d' if two else 's',ev='',lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=B['boro'],fam=fam,cong=cong,lay=dict(lines=B['lines'],st=B['st'],hs=B['hs'],sch=[]),gap=B['gap'])

def build(lang):
    de=lang=='de';t=lambda en,d: d if de else en
    src=open(W+('fr_de_nodata.html' if de else 'fr_en_nodata.html')).read()
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d')
    NA=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NR=D['gap']['n']
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    RATE=N/POP*1e4
    fN=lambda x:(f'{x:,}'.replace(',','.') if de else f'{x:,}')
    def sub(s,old,new,cnt=1):
        n=s.count(old)
        if n!=cnt: sys.exit(f'{lang}: {n}x {old[:100]!r}')
        return s.replace(old,new)
    def cutf(s,a,b,new):
        i=s.index(a);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
    me='/vienna/de/' if de else '/vienna/';other='/vienna/' if de else '/vienna/de/'
    TITLE=t('Vienna church map: %s churches by Zählbezirk'%fN(N),'Kirchenkarte Wien: %s Kirchen nach Zählbezirk'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Vienna, for churches, mission groups and researchers planning where to serve. All 23 districts and 250 Zählbezirke with 2026 residents, age, origin, housing, unemployment, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Freie Karte mit {fN(N)} christlichen Kirchen in Wien, für Kirchen, Missionswerke und Forschende, die planen, wo sie dienen. Alle 23 Bezirke und 250 Zählbezirke mit Einwohnern 2026, Alter, Herkunft, Wohnen, Arbeitslosigkeit, Wachstum, Erreichbarkeit zu Fuß und einem Church Presence Gap Index. Ein belegtes Verzeichnis mit benannten Lücken.')
    DS=t('Vienna Churches and City Data','Kirchen und Stadtdaten Wien')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Wien / Vienna"},"temporalCoverage":"2016/2036",
         "distribution":[{"@type":"DataDownload","name":"vienna_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/vienna/data/vienna_areas.csv"},{"@type":"DataDownload","name":"vienna_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/vienna/data/vienna_churches.csv"},{"@type":"DataDownload","name":"vienna_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/vienna/data/vienna_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","Kirchen Wien","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="de" href="https://churchmaps.org/vienna/de/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/vienna/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/vienna/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/vienna.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    # ---------------- body
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Vienna, Austria: all 23 districts (Bezirke) and 250 Zählbezirke, {POP/1e6:.2f} million residents on 1 January 2026. Area colours show residents, age, country of birth and nationality, housing, unemployment, education, growth to 2036, walking access to churches and a Church Presence Gap Index.',
        f'Eine freie, offene Karte mit {fN(N)} christlichen Kirchen in Wien: alle 23 Bezirke und 250 Zählbezirke, {POP/1e6:.2f} Millionen Einwohner am 1. Jänner 2026. Die Flächenfarben zeigen Einwohner, Alter, Geburtsland und Staatsangehörigkeit, Wohnen, Arbeitslosigkeit, Bildung, Wachstum bis 2036, die Erreichbarkeit von Kirchen zu Fuß und einen Church Presence Gap Index.'.replace('2.04','2,04'))+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Es ist ein belegtes Verzeichnis mit benannten Lücken, keine Vollerhebung. Die interaktive Karte braucht JavaScript.')+
      '</p><p>'+t('Also: <a href="/vienna/de/">Deutsche Fassung</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Auch: <a href="/vienna/">English version</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps</a>. Erstellt von Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Vienna Churches and <em>City Data</em>','Kirchen und <em>Stadtdaten</em> Wien')+' <span class="pv">Version '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/vienna/de/" hreflang="de" lang="de">Deutsch</a>',
        'Erstellt von <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · ein belegtes Verzeichnis mit benannten Lücken · '+DATE_DE+' · <a href="/vienna/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Ansicht')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        re.search(r'<nav class="views"[^>]*>\s*(.*?)\s*</nav>',src,re.S).group(1))+'\n    </nav>\n'
      '    '+(t('<a class="uxcopy uxlang" id="uxlang" href="/vienna/de/" hreflang="de" lang="de" title="Diese Karte auf Deutsch">Deutsch</a>','<a class="uxcopy uxlang" id="uxlang" href="/vienna/" hreflang="en" lang="en" title="This map in English">English</a>'))+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Ein belegtes Verzeichnis, keine Vollerhebung.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (City of Vienna, OpenStreetMap, Wikidata or a church directory) and <span id="ns"></span> from one source only. Free churches and migrant congregations that rent rooms are the most often missing. Few dots in an area means "not collected", not "no church". Austria publishes no religion figures for small areas.',
        '<span id="ntot"></span> Kirchen werden gezeigt: <span id="nd"></span> durch zwei Quellen bestätigt (Stadt Wien, OpenStreetMap, Wikidata oder ein Gemeindeverzeichnis) und <span id="ns"></span> aus nur einer Quelle. Am häufigsten fehlen Freikirchen und Migrationsgemeinden, die Räume mieten. Wenige Punkte heißen „nicht erfasst“, nicht „keine Kirche“. Für kleine Gebiete gibt es in Österreich keine Religionsdaten.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    rep=lambda old,new,cnt=1: None
    s=src
    s=sub(s,t('<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Zwei Quellen</option><option value="s">Nur OpenStreetMap</option>'),t('<option value="d">Two sources</option><option value="s">One source</option>','<option value="d">Zwei Quellen</option><option value="s">Eine Quelle</option>'))
    s=sub(s,t('<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Kreis oder Stadt</label>'),t('<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">Bezirk</label>'))
    s=cutf(s,'<select id="fp">','</select>',t('<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="address">At the listed address</option></select>','<select id="fp"><option value="">Alle</option><option value="building">Am Kirchengebäude (OpenStreetMap)</option><option value="address">An der angegebenen Adresse</option></select>'))
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">'+t('On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.','In jeder Zeile: die Kirche, ihre Konfessionsfamilie und ihr Gebiet sowie der Beleg (zwei Quellen oder eine). Es gibt keine Rangfolge: Besucherzahlen und Finanzen sind nicht veröffentlicht.')+'</span>')
    s=sub(s,t('<h2>Regional data: colour the areas</h2>','<h2>Regionaldaten: Gebiete einfärben</h2>'),'<h2>'+t('City data: colour the Zählbezirke','Stadtdaten: Zählbezirke einfärben')+'</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">'+t(f'Colour the {NRES} Zählbezirke by',f'Die {NRES} Zählbezirke einfärben nach')+'</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',t(f'<select id="wunit"><option value="nta">{NA} Zählbezirke</option><option value="bor">23 districts (residents-weighted)</option></select>',f'<select id="wunit"><option value="nta">{NA} Zählbezirke</option><option value="bor">23 Bezirke (nach Einwohnern gewichtet)</option></select>'))
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>'+t('Outline the <span id="ncc"></span> Zählbezirke that stay in the top fifth of the Gap Index under almost every weighting','Die <span id="ncc"></span> Zählbezirke umranden, die bei fast jeder Gewichtung im obersten Fünftel des Gap Index bleiben')+'</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (crowded homes, residents per church within a 15-minute walk, growth). Austria publishes no religion figures for small areas, so the London part “not Christian” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Zeigen Sie auf ein Gebiet, um seinen Namen zu sehen; tippen Sie es an für die Zahlen. Der Church Presence Gap Index folgt der Londoner Karte mit drei gleich gewichteten Teilen (beengtes Wohnen, Einwohner je Kirche in 15 Gehminuten, Wachstum). Österreich veröffentlicht keine Religionsdaten für kleine Gebiete, daher fehlt der Londoner Teil „nicht christlich“; andere Religionen werden nie als Bedarf gezählt. <a href="#" data-go="about">Wie die Daten entstehen</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>'+t('Map layers','Kartenebenen')+'</h2>\n      <div class="fld"><label class="lbl" for="xbase">'+t('Base map','Grundkarte')+'</label><select id="xbase"><option value="plain">'+t('Plain','Schlicht')+'</option><option value="sat">'+t('Satellite photo','Luftbild')+'</option></select><div class="hint">'+t('Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.','Luftbild: Esri World Imagery (Maxar, Earthstar Geographics). Die Flächenfarben werden halb durchsichtig.')+'</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> '+t('District outlines','Bezirksgrenzen')+'</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> '+t('District names (when zoomed in)','Bezirksnamen (beim Hineinzoomen)')+'</label>\n      <label class="chk"><input type="checkbox" id="xnp"> '+t('Fade areas with few or no residents','Gebiete mit wenigen oder keinen Einwohnern abblenden')+'</label>\n'+\
      '      <h2 style="margin-top:16px">'+t('Transport','Verkehr')+'</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> '+t('U-Bahn and S-Bahn lines','U-Bahn- und S-Bahn-Linien')+'</label>\n      <div class="fld"><label class="lbl" for="xst">'+t('Stations','Stationen')+'</label><select id="xst"><option value="none">'+t('Hide stations','Stationen ausblenden')+'</option><option value="all">'+t('All rail and U-Bahn stations','Alle Bahnhöfe und U-Bahn-Stationen')+'</option><option value="ada">'+t('Stations on U-Bahn and S-Bahn lines only','Nur Stationen an U-Bahn- und S-Bahn-Linien')+'</option></select></div>\n'+\
      '      <h2 style="margin-top:16px">'+t('Housing','Wohnen')+'</h2>\n      <div class="fld"><label class="lbl" for="xnh">'+t('Council housing (Gemeindebau)','Gemeindebauten')+'</label><select id="xnh"><option value="">'+t('Hide council housing','Gemeindebauten ausblenden')+'</option><option value="b">'+t('Wiener Wohnen estates','Wohnhausanlagen von Wiener Wohnen')+'</option></select></div>\n      <select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">'+t('Point at a station or estate for its name and figures. Council housing: the 1,776 municipal housing estates of Wiener Wohnen (City of Vienna open data), about 300,000 flats; point at one for its flats, year built and the number of churches on this map within 500 m. Lines and stations: OpenStreetMap.',
          'Zeigen Sie auf eine Station oder Anlage für Name und Zahlen. Gemeindebauten: die 1.776 Wohnhausanlagen von Wiener Wohnen (offene Daten der Stadt Wien), rund 300.000 Wohnungen; beim Zeigen erscheinen Wohnungen, Baujahr und die Zahl der Kirchen dieser Karte im Umkreis von 500 m. Linien und Stationen: OpenStreetMap.')+'</div>\n    </div></div>\n  '+s[j:]
    s=re.sub(r'aria-label="(Map of FrankfurtRheinMain areas and churches|Karte der Gebiete und Kirchen in FrankfurtRheinMain)"','aria-label="'+t('Map of Vienna Zählbezirke and churches','Karte der Wiener Zählbezirke und Kirchen')+'"',s,1)
    s=s.replace('data-map="Frankfurt DE"','data-map="Vienna DE"').replace('data-map="Frankfurt"','data-map="Vienna"')
    s=s.replace('<option value="b">Sortieren: Kreis</option><option value="nt">Sortieren: Gebiet</option>','<option value="b">Sortieren: Bezirk</option><option value="nt">Sortieren: Zählbezirk</option>').replace('<option value="nt">Sort: area</option>','<option value="nt">Sort: Zählbezirk</option>')
    # ---------------- app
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
    SW=t('Stadt Wien, population register, 1 January 2026','Stadt Wien, Bevölkerungsregister, 1. Jänner 2026')
    RZ=t('Register-based census 2023 (Registerzählung, 31 October 2023), Stadt Wien open data','Registerzählung 2023 (Stichtag 31. Oktober 2023), offene Daten der Stadt Wien')
    M=[('none',t('No colour (plain map)','Keine Farbe (schlichte Karte)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Church Presence Gap Index (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} Zählbezirke with 1,000 or more residents, then averaged: crowded homes, residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Drei Teile, jeweils von 0 bis 100 über die {NR} Zählbezirke mit mindestens 1.000 Einwohnern gereiht und dann gemittelt: beengtes Wohnen, Einwohner je Kirche in 15 Gehminuten und Wachstum. Höher = größere Lücke. Tippen Sie ein Gebiet an für seine Rangspanne"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Einwohner je Kirche in 15 Gehminuten'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Zweistufiges Einzugsgebiet (2SFCA) auf dem Wegenetz von OpenStreetMap, 1.200 m, von den Einwohnern auf ihren Wohngebäuden aus. Über 50.000 heißt: kaum jemand erreicht eine Kirche'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Einwohner ohne Kirche dieser Karte in 15 Gehminuten, %'),'%',t('1,200 m on the OpenStreetMap path network from homes to churches on this map','1.200 m auf dem Wegenetz von OpenStreetMap von den Wohnungen zu den Kirchen dieser Karte'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('walk',t('Average walk to the nearest church, metres','Durchschnittlicher Fußweg zur nächsten Kirche, Meter'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Nach Einwohnern gewichtetes Mittel der Netzdistanz von den Wohnungen, höchstens 5 km'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('ch',t('Churches on this map per 10,000 residents','Kirchen dieser Karte je 10.000 Einwohner'),'',t('Churches placed in the area, residents on 1 January 2026','Kirchen im Gebiet, Einwohner am 1. Jänner 2026'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('pop',t('Residents (1 January 2026)','Einwohner (1. Jänner 2026)'),'',SW,t('People','Menschen')),
     ('u15',t('Aged under 15','Unter 15 Jahre'),'%',SW,t('People','Menschen')),('o65',t('Aged 65 or over','65 Jahre und älter'),'%',SW,t('People','Menschen')),
     ('for',t('Foreign nationals','Ausländische Staatsangehörige'),'%',SW,t('People','Menschen')),
     ('abroad',t('Born outside Austria','Im Ausland geboren'),'%',SW,t('People','Menschen')),
     ('noneu',t('Born outside the EU (incl. former Yugoslavia and Turkey)','Außerhalb der EU geboren (inkl. ehem. Jugoslawien und Türkei)'),'%',RZ,t('People','Menschen')),
     ('crowd',t('Residents with under 20 m² of living space each','Einwohner mit weniger als 20 m² Wohnfläche pro Kopf'),'%',RZ+t('. Used as the need part of the Gap Index','. Dient als Bedarfsteil des Gap Index'),t('Need and households','Bedarf und Haushalte')),
     ('space',t('Living space per resident, m² (estimate)','Wohnfläche je Bewohner, m² (Schätzung)'),'',RZ+t('; mean of the class mid-points','; Mittel der Klassenmitten'),t('Need and households','Bedarf und Haushalte')),
     ('unemp',t('Unemployed, % of the labour force','Arbeitslos, % der Erwerbspersonen'),'%',RZ,t('Need and households','Bedarf und Haushalte')),
     ('loweduc',t('Compulsory schooling only (aged 15+)','Nur Pflichtschulabschluss (ab 15 Jahren)'),'%',RZ,t('Need and households','Bedarf und Haushalte')),
     ('uni',t('University or college degree (aged 15+)','Hochschul- oder Akademieabschluss (ab 15 Jahren)'),'%',RZ,t('Need and households','Bedarf und Haushalte')),
     ('single',t('Residents living alone','Allein lebende Einwohner'),'%',RZ,t('Need and households','Bedarf und Haushalte')),
     ('inc',t('Average net pay per employee, € a year (district figure)','Durchschnittlicher Nettobezug je Arbeitnehmer, € pro Jahr (Bezirkswert)'),'',t('Stadt Wien from the wage tax statistics, 2021. Only published for the 23 districts, so every Zählbezirk shows its district','Stadt Wien aus der Lohnsteuerstatistik, 2021. Nur für die 23 Bezirke veröffentlicht, daher zeigt jeder Zählbezirk seinen Bezirkswert'),t('Need and households','Bedarf und Haushalte')),
     ('own',t('Homes lived in by their owner','Von Eigentümern bewohnte Wohnungen'),'%',RZ,t('Housing and growth','Wohnen und Wachstum')),
     ('rent',t('Homes rented on a main tenancy (incl. council and cooperative flats)','Wohnungen in Hauptmiete (inkl. Gemeinde- und Genossenschaftswohnungen)'),'%',RZ,t('Housing and growth','Wohnen und Wachstum')),
     ('newb',t('Residents in buildings built 2012 or later','Einwohner in Gebäuden ab Baujahr 2012'),'%',RZ,t('Housing and growth','Wohnen und Wachstum')),
     ('chg',t('Residents, change 2016–2026','Einwohner, Veränderung 2016–2026'),'%',t('Stadt Wien population register, 1 January 2016 and 2026. Blank where fewer than 1,000 lived there in 2016','Bevölkerungsregister der Stadt Wien, 1. Jänner 2016 und 2026. Leer, wo 2016 weniger als 1.000 Menschen lebten'),t('Housing and growth','Wohnen und Wachstum')),
     ('proj',t('Projected change 2026–2036','Prognostizierte Veränderung 2026–2036'),'%',t('Stadt Wien small-area population projection 2026 (MA 23), by forecast region; every Zählbezirk shows its region','Kleinräumige Bevölkerungsprognose Wien 2026 (MA 23) nach Prognoseregion; jeder Zählbezirk zeigt seine Region'),t('Housing and growth','Wohnen und Wachstum'))]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','u15','o65','for','abroad','noneu','crowd','unemp','loweduc','uni','single','own','rent','newb','chg','proj'])",app,1)
    app=re.sub(r"k=='rent'\?nf\(v,2\)\+' €':","k=='inc'?Math.round(v).toLocaleString(LOC)+' €':",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","(k=='chg'||k=='proj')?(v>0?'+':'')+nf(v,1)+(LOC=='de-DE'?' %':'%')")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[48.118,16.182],[48.323,16.578]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[47.95,15.9],[48.5,16.9]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data','Daten')+": Stadt Wien – data.wien.gv.at (CC BY 4.0), Freikirchen in Österreich, Evangelische Kirche A.B. Wien, Wikidata, © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','am Kirchengebäude, wie auf OpenStreetMap eingetragen.'),'address':t('at the point given by the City of Vienna or at the address in the church directory; not on OpenStreetMap yet.','am Punkt der Stadt Wien oder an der Adresse im Gemeindeverzeichnis; noch nicht auf OpenStreetMap.'),'none':t('not placed on the map.','nicht auf der Karte.')},ensure_ascii=False)+';'+app[j:]
    app=re.sub(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)","esc(s[3]=='Regionalbahnhof'?'"+t('Rail station','Bahnhof')+"':s[3])",app,1)
    i=app.index(".bindTooltip('<b>'+s[3]+' ");j=app.index(",{direction:'top'}).addTo(nhLayer)",i)
    app=app[:i]+".bindTooltip('<b>'+esc(s[2])+'</b><br>'+s[3].toLocaleString(LOC)+' "+t("council flats","Gemeindewohnungen")+"'+(s[5]?' · "+t("built","Baujahr")+" '+esc(s[5]):'')+'<br>'+(s[7]?s[7]+' "+t("'+(s[7]>1?'churches':'church')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)')","'+(s[7]>1?'Kirchen':'Kirche')+' dieser Karte im Umkreis von 500 m':'Keine Kirche dieser Karte im Umkreis von 500 m (die Liste ist unvollständig)')")+app[j:]
    ra("function nhR(s){return map.getZoom()>=14?6:map.getZoom()>=12?3.5:1.8}","function nhR(s){const k=Math.sqrt(Math.max(s[3],20)/200);return Math.max(2,Math.min(9,(map.getZoom()>=14?5:map.getZoom()>=12?3.2:2)*k))}")
    app=re.sub(r"\[\['#fd','[^']*'\],\['#ft','[^']*'\],\['#fb','[^']*'\]",t("[['#fd','Family'],['#ft','Evidence'],['#fb','District']","[['#fd','Familie'],['#ft','Beleg'],['#fb','Bezirk']"),app,1)
    app=re.sub(r"\(S\.unit=='bor'\?'[^']*':'[^']*'\)",t("(S.unit=='bor'?'Districts: ':'Zählbezirke: ')","(S.unit=='bor'?'Bezirke: ':'Zählbezirke: ')"),app,1)
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt(/de)? · ","'churchmaps.org/vienna"+('/de' if de else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='vienna_"+t('church_map','kirchenkarte')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'(two sources|zwei Quellen)':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','zwei Quellen')+"':'"+t('one source','eine Quelle')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','Station')+"</span>'",app,1)
    app=re.sub(r"'<span><i style=\"background:#e8890c\"></i>[^<]*</span>'","'<span><i style=\"background:#e8890c\"></i>"+t('council housing estate','Gemeindebau')+"</span>'",app,1)
    app=re.sub(r"BORO\.length\+' (planning areas|districts|Kreise)</button>'","BORO.length+' "+t('districts','Bezirke')+"</button>'",app)
    app=re.sub(r"NT\.filter\(n=>n\.res\)\.length\+' (subzones|areas|Gebiete)</button>'","NT.filter(n=>n.res).length+' Zählbezirke</button>'",app)
    app=app.replace("length+' areas</button>","length+' Zählbezirke</button>").replace("length+' Gebiete</button>","length+' Zählbezirke</button>").replace("length+' Kreise</button>","length+' Bezirke</button>")
    app=app.replace(t("District figures are residents-weighted means of their areas.","Kreiswerte sind nach Einwohnern gewichtete Mittel ihrer Gebiete."),t("District figures are residents-weighted means of their Zählbezirke.","Bezirkswerte sind nach Einwohnern gewichtete Mittel ihrer Zählbezirke."))
    app=app.replace(t('of its four parts','ihrer vier Teile'),t('of its three parts','ihrer drei Teile'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Vienna')")
    # table + csv evidence labels
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','zwei Quellen')+"':'"+t('one source','eine Quelle')+"'):k=='p'?(c.p=='building'?'"+t('building','Gebäude')+"':'"+t('listed address','angegebene Adresse')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'(two sources|zwei Quellen)':'(OpenStreetMap only|nur OpenStreetMap)'","c.ti=='d'?'"+t('two sources','zwei Quellen')+"':'"+t('one source','eine Quelle')+"'",app)
    app=re.sub(r"\['b','(District|Kreis)'\]","['b','"+t('District','Bezirk')+"']",app)
    app=re.sub(r"\['nt','(Area|Gebiet)'\]","['nt','Zählbezirk']",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*74200)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['crowd','beyond','ppc'])")
    # ---- cards
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    # downloads path in about uses (LOC=='de-DE'?'../':'')
    return s,D,N,POP,RATE
exec(open('/tmp/vi/build/site_text.py').read())
out={}
for lang in ('en','de'):
    s,D,N,POP,RATE=build(lang)
    path=R+('vienna/de/' if lang=='de' else 'vienna/');os.makedirs(path,exist_ok=True)
    open(path+'index.html','w').write(s);out[lang]=D
    print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
# downloads (English columns)
D=out['en'];os.makedirs(R+'vienna/data',exist_ok=True)
with open(R+'vienna/data/vienna_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','sources','address','district','zaehlbezirk','languages','placed','evidence','website','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],'; '.join(c['lt']),c['p'],'two sources' if c['ti']=='d' else 'one source',c['w'],c['la'],c['lo']])
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(R+'vienna/data/vienna_churches.geojson','w'),ensure_ascii=False)
KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
with open(R+'vienna/data/vienna_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['zaehlbezirk_code','zaehlbezirk','district']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
    for ft in D['nta']['features']:
        p=ft['properties'];g=p.get('gr') or ['','','']
        w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+g[:3])
