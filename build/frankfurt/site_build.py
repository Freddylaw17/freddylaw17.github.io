# Build churchmaps.org/frankfurt (English) and /frankfurt/de/ (German) from the Singapore page (same layout and app)
# Usage: python3 site_build.py   (reads /tmp/fr/D_base.json and the live singapore/index.html in the repo)
import json,re,sys,os,csv,math,io
R='/home/user/freddylaw17.github.io/'
SG=open(R+'singapore/index.html').read()
VERSION='1.0';DATE='22 December 2026';DATE_DE='22. Dezember 2026';ISO='2026-12-22'
B=json.load(open('/tmp/fr/D_base.json'))
CHK=json.load(open('/tmp/fr/checks.json'))
CITY_SHORT={'Frankfurt am Main':'Frankfurt','Offenbach am Main':'Offenbach','Wiesbaden':'Wiesbaden','Mainz':'Mainz','Darmstadt':'Darmstadt','Hanau':'Hanau'}

def parts_of(page):
    i=page.index('<body');j=page.index('<script>/* @preserve');k=page.index('const D=',j);l=page.index(';\n',k)
    return page[page.index('<style'):i],page[i:j],page[j:page.index('</script>',j)+9],page[l+2:page.index('</script>',l)]
STYLE,BODY0,LEAFLET,APP0=parts_of(SG)
STYLE=STYLE.replace('</style>','.uxlang{text-decoration:none;margin-right:8px;display:inline-block}\n</style>',1)

def make_D(lang):
    de=lang=='de'
    fam=[[k,(d if de else e),c] for k,d,e,c in B['fam']]
    FN={f[0]:f[1] for f in fam}
    TRAD={'C':('Katholisch','Catholic'),'E':('Evangelisch','Protestant'),'O':('Orthodox','Orthodox'),'A':('Altkatholisch oder anglikanisch','Old Catholic or Anglican'),'X':('Nicht angegeben','Not stated')}
    feats=[]
    for f in B['feats']:
        p=dict(f['properties']);
        if p['c']: p['n']=p['n']+' ('+CITY_SHORT.get(p['c'],p['c'])+')'
        feats.append(dict(f,properties=p))
    names={f['properties']['id']:f['properties']['n'] for f in feats};kreis={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[]
    for c in B['cong']:
        if not c.get('uid'): continue
        g=c['g'];t=TRAD.get(g,('Freikirchlich','Free church'))[0 if de else 1]
        two='BEFG' in c.get('dirs',[]) or bool(c.get('wd'))
        dn=[]
        if c.get('wd'): dn.append('Wikidata '+c['wd'])
        if 'BEFG' in c.get('dirs',[]): dn.append(('Gemeindesuche des BEFG (Baptisten)' if de else 'Baptist Union (BEFG) church finder'))
        n=c['n'] or (('Kirche ohne Namen auf OpenStreetMap' if de else 'Church with no name on OpenStreetMap'))
        a=(c.get('a') or '')+((', '+c['z']) if c.get('z') else '')
        cong.append(dict(id=c['oid'],n=n,g=g,fm=FN[g],dn='; '.join(dn),a=a.strip(', '),z=c.get('z',''),b=kreis[c['uid']],nt=names[c['uid']],ui=c['uid'],la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if c['src']=='osm' else 'address',w=c.get('w',''),t=t,tb='tag',ti='d' if two else 's',ev='',lt=c.get('lt',[]),ch=c.get('ch',''),sv=c.get('sv','')))
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=B['boro'],fam=fam,cong=cong,lay=dict(lines=B['lines'],st=B['st'],hs=B['hs'],sch=[]),gap=B['gap'])

# ---------------------------------------------------------------- language helpers
def T(lang,en,de): return de if lang=='de' else en

def build(lang):
    de=lang=='de'
    t=lambda en,d: d if de else en
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
    NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NA=len(D['nta']['features']);NK=len(D['boro'])
    NDE=f'{N:,}'.replace(',','.')
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    PDE=f'{POP/1e6:.2f}'.replace('.',',')
    body=BODY0;app=APP0
    def rb(old,new,cnt=1):
        nonlocal body
        n=body.count(old)
        if n!=cnt: sys.exit('body %d: %s'%(n,old[:90]))
        body=body.replace(old,new)
    def ra(old,new,cnt=1):
        nonlocal app
        n=app.count(old)
        if n!=cnt: sys.exit('app %d: %s'%(n,old[:90]))
        app=app.replace(old,new)
    def cut(s,a,b,new,after=0):
        i=s.index(a);j=s.index(b,i)+len(b)+after
        return s[:i]+new+s[j:]
    other='/frankfurt/' if de else '/frankfurt/de/'
    # ---------------- body
    body=cut(body,'<noscript>','</noscript>','<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+t('Frankfurt Rhine-Main Churches and Regional Data','Kirchen und Daten in FrankfurtRheinMain')+'</h1><p>'+
        t(f'A free, open map of {N:,} Christian churches and chapels across the FrankfurtRheinMain metropolitan region: 8 cities and 18 districts in Hesse, Rhineland-Palatinate and Bavaria, {POP/1e6:.2f} million residents in {NA} municipalities and city districts. Area colours show residents, church membership from the 2022 census, age, households, housing, growth, walking access to churches and a Church Presence Gap Index.',
          f'Eine freie, offene Karte mit {NDE} christlichen Kirchen und Kapellen in der Metropolregion FrankfurtRheinMain: 8 kreisfreie Städte und 18 Landkreise in Hessen, Rheinland-Pfalz und Bayern, {PDE} Millionen Einwohner in {NA} Gemeinden und Stadtteilen. Die Flächenfarben zeigen Einwohner, Kirchenmitgliedschaft laut Zensus 2022, Alter, Haushalte, Wohnen, Wachstum, die Erreichbarkeit von Kirchen zu Fuß und einen Church Presence Gap Index.')+
        '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Es ist ein belegtes Verzeichnis mit benannten Lücken, keine Vollerhebung. Die interaktive Karte braucht JavaScript.')+
        '</p><p>'+t('Also: <a href="/frankfurt/de/">Deutsche Fassung</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Auch: <a href="/frankfurt/">English version</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps</a>. Erstellt von Freddy Law.')+'</p></div></noscript>')
    body=re.sub(r'<h1 class="title">Singapore Churches and <em>Singapore Data</em>\s*<span class="pv">Version 1.1</span>',
        '<h1 class="title">'+t('Frankfurt Rhine-Main Churches and <em>Regional Data</em>','Kirchen und <em>Daten</em> in FrankfurtRheinMain')+' <span class="pv">Version '+VERSION+'</span>',body)
    rb('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · 22 December 2026',
       t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/frankfurt/de/" hreflang="de" lang="de">Deutsch</a>',
         'Erstellt von <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · ein belegtes Verzeichnis mit benannten Lücken · '+DATE_DE+' · <a href="/frankfurt/" hreflang="en" lang="en">English</a>'))
    body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Ein belegtes Verzeichnis, keine Vollerhebung.')+'</b> '+
        t('<span id="ntot"></span> churches and chapels are shown: <span id="nd"></span> confirmed by a second source (Wikidata or a church directory) and <span id="ns"></span> from OpenStreetMap only. Free churches that rent halls are the most often missing. Few dots in an area means "not collected", not "no church". Church membership counts only the Catholic and Protestant (EKD) churches.',
          '<span id="ntot"></span> Kirchen und Kapellen werden gezeigt: <span id="nd"></span> durch eine zweite Quelle bestätigt (Wikidata oder ein Gemeindeverzeichnis) und <span id="ns"></span> nur aus OpenStreetMap. Am häufigsten fehlen Freikirchen, die Räume mieten. Wenige Punkte heißen „nicht erfasst“, nicht „keine Kirche“. Die Kirchenmitgliedschaft zählt nur die katholische und die evangelische Kirche (EKD).')+'</div>')
    rb('<option value="d">Charity register</option><option value="s">OpenStreetMap only</option>',t('<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Zwei Quellen</option><option value="s">Nur OpenStreetMap</option>'))
    rb('<label class="lbl" for="fb">Planning area</label>',t('<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Kreis oder Stadt</label>'))
    body=cut(body,'<select id="fp">','</select>',t('<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the directory address</option></select>',
        '<select id="fp"><option value="">Alle</option><option value="building">Am Kirchengebäude</option><option value="address">An der Adresse im Verzeichnis</option></select>'))
    rb('<option value="b">Sort: planning area</option><option value="nt">Sort: subzone</option>',t('<option value="b">Sort: district</option><option value="nt">Sort: area</option>','<option value="b">Sortieren: Kreis</option><option value="nt">Sortieren: Gebiet</option>'))
    body=cut(body,'<span class="listkey">','</span>','<span class="listkey">'+t('On each row: the church, its family and area, and the evidence for it (two sources, or OpenStreetMap only). There is no ranking: attendance and finances are not published.','In jeder Zeile: die Kirche, ihre Konfessionsfamilie und ihr Gebiet sowie der Beleg (zwei Quellen oder nur OpenStreetMap). Es gibt keine Rangfolge: Besucherzahlen und Finanzen sind nicht veröffentlicht.')+'</span>')
    rb('<h2>Singapore data: colour the subzones</h2>','<h2>'+t('Regional data: colour the areas','Regionaldaten: Gebiete einfärben')+'</h2>')
    rb('<label class="lbl" for="wm">Colour the 241 residential subzones by</label>',f'<label class="lbl" for="wm">'+t(f'Colour the {NRES} areas by',f'Die {NRES} Gebiete einfärben nach')+'</label>')
    rb('<div class="hint">Outlines the subzones in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">'+t('Outlines the areas in the highest quarter on both measures, and shows how closely the two go together.','Umrandet die Gebiete, die bei beiden Merkmalen im obersten Viertel liegen, und zeigt, wie eng beide zusammenhängen.')+'</div>')
    rb('<option value="nta">332 subzones</option><option value="bor">55 planning areas (residents-weighted)</option>',t(f'<option value="nta">{NA} municipalities and city districts</option><option value="bor">{NK} districts and cities (residents-weighted)</option>',f'<option value="nta">{NA} Gemeinden und Stadtteile</option><option value="bor">{NK} Kreise und Städte (nach Einwohnern gewichtet)</option>'))
    body=cut(body,'<label class="chk"><input type="checkbox" id="wcc">','</div>','<label class="chk"><input type="checkbox" id="wcc"> <span>'+t('Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting','Die <span id="ncc"></span> Gebiete umranden, die bei fast jeder Gewichtung im obersten Fünftel des Gap Index bleiben')+'</span></label><div class="hint">'+
        t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map: four parts with equal weight (not a member of the Catholic or Protestant church, crowding, residents per church within a 15-minute walk, growth). Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
          'Zeigen Sie auf ein Gebiet, um seinen Namen zu sehen; tippen Sie es an für die Zahlen. Der Church Presence Gap Index folgt der Londoner Karte: vier gleich gewichtete Teile (nicht Mitglied der katholischen oder evangelischen Kirche, beengtes Wohnen, Einwohner je Kirche in 15 Gehminuten, Wachstum). Andere Religionen werden nie als Bedarf gezählt. <a href="#" data-go="about">Wie die Daten entstehen</a>')+'</div>',after=0)
    # remove the original hint that followed the checkbox (cut ended at the first </div> after the label = end of that hint)
    i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
    body=body[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>'+t('Map layers','Kartenebenen')+'</h2>\n      <div class="fld"><label class="lbl" for="xbase">'+t('Base map','Grundkarte')+'</label><select id="xbase"><option value="plain">'+t('Plain','Schlicht')+'</option><option value="sat">'+t('Satellite photo','Luftbild')+'</option></select><div class="hint">'+t('Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.','Luftbild: Esri World Imagery (Maxar, Earthstar Geographics). Die Flächenfarben werden halb durchsichtig.')+'</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> '+t('District and city outlines','Grenzen der Kreise und Städte')+'</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> '+t('District and city names (when zoomed in)','Namen der Kreise und Städte (beim Hineinzoomen)')+'</label>\n      <label class="chk"><input type="checkbox" id="xnp"> '+t('Fade areas with few or no residents','Gebiete mit wenigen oder keinen Einwohnern abblenden')+'</label>\n'+\
      '      <h2 style="margin-top:16px">'+t('Transport','Verkehr')+'</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> '+t('S-Bahn and U-Bahn lines','S-Bahn- und U-Bahn-Linien')+'</label>\n      <div class="fld"><label class="lbl" for="xst">'+t('Stations','Bahnhöfe')+'</label><select id="xst"><option value="none">'+t('Hide stations','Bahnhöfe ausblenden')+'</option><option value="all">'+t('All stations','Alle Bahnhöfe')+'</option><option value="ada">'+t('S-Bahn and U-Bahn stations only','Nur S- und U-Bahn-Stationen')+'</option></select></div>\n'+\
      '      <h2 style="margin-top:16px">'+t('Housing','Wohnen')+'</h2>\n      <div class="fld"><label class="lbl" for="xnh">'+t('New buildings','Neubauten')+'</label><select id="xnh"><option value="">'+t('Hide new buildings','Neubauten ausblenden')+'</option><option value="b">'+t('Squares with buildings from 2020 or later','Quadrate mit Gebäuden ab Baujahr 2020')+'</option></select></div>\n      <select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">'+t('Point at a station or square for its name and figures. New buildings: 100 m census squares with at least one residential building completed in 2020 or later (2022 census); point at one for the number of churches on this map within 500 m. Sources: OpenStreetMap stations and RMV S-Bahn and U-Bahn route relations; Zensus 2022 building age.',
          'Zeigen Sie auf einen Bahnhof oder ein Quadrat für Name und Zahlen. Neubauten: 100-m-Quadrate des Zensus mit mindestens einem Wohngebäude ab Baujahr 2020 (Zensus 2022); beim Zeigen erscheint die Zahl der Kirchen dieser Karte im Umkreis von 500 m. Quellen: Bahnhöfe und RMV-S-Bahn- und U-Bahn-Linien aus OpenStreetMap; Gebäudealter aus dem Zensus 2022.')+'</div>\n    </div></div>\n  '+body[j:]
    rb('aria-label="Map of Singapore subzones and churches"',t('aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Karte der Gebiete und Kirchen in FrankfurtRheinMain"'))
    rb('aria-label="Details of the selected church or subzone"',t('aria-label="Details of the selected church or area"','aria-label="Angaben zur gewählten Kirche oder zum Gebiet"'))
    # ---------------- app
    LOC='de-DE' if de else 'en-GB'
    app=app.replace('.toLocaleString()','.toLocaleString(LOC)')
    app="const LOC='"+LOC+"';const nf=(v,d)=>Number(v).toLocaleString(LOC,{minimumFractionDigits:d,maximumFractionDigits:d});\n"+app
    i=app.index('const MEAS={');j=app.index('const PCT=')
    Z=t('Zensus 2022 (census, 15 May 2022), 100 m grid squares summed for the area','Zensus 2022 (Stichtag 15. Mai 2022), 100-m-Gitterzellen des Gebiets aufsummiert')
    M=[('none',t('No colour (plain map)','Keine Farbe (schlichte Karte)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Church Presence Gap Index (0–100)'),'',t(f"Four parts, each ranked 0–100 across the {D['gap']['n']} areas with 1,000 or more residents, then averaged: share not in the Catholic or Protestant church, crowding (less living space per person), residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap an area for its rank range",f"Vier Teile, jeweils von 0 bis 100 über die {D['gap']['n']} Gebiete mit mindestens 1.000 Einwohnern gereiht und dann gemittelt: Anteil ohne Mitgliedschaft in der katholischen oder evangelischen Kirche, beengtes Wohnen (weniger Wohnfläche je Person), Einwohner je Kirche in 15 Gehminuten und Wachstum. Höher = größere Lücke. Tippen Sie ein Gebiet an für seine Rangspanne"),t('Church Presence Gap Index','Church Presence Gap Index')),
     ('ppc',t('Residents per church within a 15-minute walk','Einwohner je Kirche in 15 Gehminuten'),'',t('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from every inhabited 100 m census square. Above 50,000 means few residents can reach any church','Zweistufiges Einzugsgebiet (2SFCA) auf dem Wegenetz von OpenStreetMap, 1.200 m, von jedem bewohnten 100-m-Zensusquadrat aus. Über 50.000 heißt: kaum jemand erreicht eine Kirche'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Einwohner ohne Kirche dieser Karte in 15 Gehminuten, %'),'%',t('1,200 m on the OpenStreetMap path network from inhabited 100 m census squares to churches on this map','1.200 m auf dem Wegenetz von OpenStreetMap von bewohnten 100-m-Zensusquadraten zu den Kirchen dieser Karte'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('walk',t('Average walk to the nearest church, metres','Durchschnittlicher Fußweg zur nächsten Kirche, Meter'),'',t('Residents-weighted mean of the network distance from each 100 m square, capped at 5 km','Nach Einwohnern gewichtetes Mittel der Netzdistanz je 100-m-Quadrat, höchstens 5 km'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('ch',t('Churches on this map per 10,000 residents','Kirchen dieser Karte je 10.000 Einwohner'),'',t('Churches and chapels placed in the area, 2022 census residents. Village chapels count as churches here','Kirchen und Kapellen im Gebiet, Einwohner laut Zensus 2022. Dorfkapellen zählen hier als Kirchen'),t('Churches and access','Kirchen und Erreichbarkeit')),
     ('chr',t('Catholic or Protestant church members, %','Mitglieder der katholischen oder evangelischen Kirche, %'),'%',t('Zensus 2022 from the population registers: members of the Roman Catholic Church and of the Protestant regional churches (EKD). Free churches, Orthodox and other Christians are in the remainder. Checked against the official municipality table',
        'Zensus 2022 aus den Melderegistern: Mitglieder der römisch-katholischen Kirche und der evangelischen Landeskirchen (EKD). Freikirchen, Orthodoxe und andere Christen stecken im Rest. Mit der amtlichen Gemeindetabelle abgeglichen'),t('Church membership (census)','Kirchenmitgliedschaft (Zensus)')),
     ('cath',t('Roman Catholic, %','Römisch-katholisch, %'),'%',Z,t('Church membership (census)','Kirchenmitgliedschaft (Zensus)')),
     ('prot',t('Protestant (EKD regional church), %','Evangelisch (Landeskirche), %'),'%',Z,t('Church membership (census)','Kirchenmitgliedschaft (Zensus)')),
     ('other',t('Other, no religion or not stated, %','Sonstige, keine oder ohne Angabe, %'),'%',t('Zensus 2022. Includes members of free churches, Orthodox churches and other faiths as well as people with no religion; the census cannot separate them','Zensus 2022. Enthält Mitglieder von Freikirchen, orthodoxen Kirchen und anderen Religionen sowie Menschen ohne Religion; der Zensus kann sie nicht trennen'),t('Church membership (census)','Kirchenmitgliedschaft (Zensus)')),
     ('pop',t('Residents (2022 census)','Einwohner (Zensus 2022)'),'',Z,t('People','Menschen')),
     ('u18',t('Aged under 18','Unter 18 Jahre'),'%',Z,t('People','Menschen')),('o65',t('Aged 65 or over','65 Jahre und älter'),'%',Z,t('People','Menschen')),
     ('for',t('Foreign nationals','Ausländische Staatsangehörige'),'%',Z,t('People','Menschen')),('noneu',t('Nationals of countries outside the EU','Staatsangehörige von Ländern außerhalb der EU'),'%',Z,t('People','Menschen')),
     ('space',t('Living space per resident, m²','Wohnfläche je Bewohner, m²'),'',t('Zensus 2022, residents-weighted mean of the 100 m squares. Less space = more crowded homes; used as the need part of the Gap Index','Zensus 2022, nach Einwohnern gewichtetes Mittel der 100-m-Quadrate. Weniger Fläche = beengteres Wohnen; dient als Bedarfsteil des Gap Index'),t('Need and households','Bedarf und Haushalte')),
     ('lone',t('Single-parent households','Haushalte von Alleinerziehenden'),'%',Z,t('Need and households','Bedarf und Haushalte')),
     ('single',t('One-person households','Einpersonenhaushalte'),'%',Z,t('Need and households','Bedarf und Haushalte')),
     ('senhh',t('Households of people aged 65 or over only','Haushalte nur mit Personen ab 65'),'%',Z,t('Need and households','Bedarf und Haushalte')),
     ('kids',t('Couples with children','Paare mit Kindern'),'%',Z,t('Need and households','Bedarf und Haushalte')),
     ('own',t('Homes lived in by their owner','Von Eigentümern bewohnte Wohnungen'),'%',Z,t('Housing and growth','Wohnen und Wachstum')),
     ('rent',t('Average rent, € per m² (cold)','Durchschnittliche Nettokaltmiete, € je m²'),'',Z,t('Housing and growth','Wohnen und Wachstum')),
     ('vac',t('Empty homes','Leerstehende Wohnungen'),'%',Z,t('Housing and growth','Wohnen und Wachstum')),
     ('newb',t('Residential buildings built 2011 or later','Wohngebäude mit Baujahr ab 2011'),'%',Z,t('Housing and growth','Wohnen und Wachstum')),
     ('nb20',t('Residential buildings built 2020–2022 per 1,000 residents','Wohngebäude mit Baujahr 2020–2022 je 1.000 Einwohner'),'',Z,t('Housing and growth','Wohnen und Wachstum')),
     ('chg',t('Residents, change 2011–2022','Einwohner, Veränderung 2011–2022'),'%',t('Zensus 2011 and Zensus 2022 100 m grids. Blank where fewer than 1,000 lived there in 2011','100-m-Gitter von Zensus 2011 und Zensus 2022. Leer, wo 2011 weniger als 1.000 Menschen lebten'),t('Housing and growth','Wohnen und Wachstum'))]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a,u,s,g] if k!='none' else [a],ensure_ascii=False) for k,a,u,s,g in M)+'};\n'+app[j:]
    ra("const PCT=new Set(['beyond','chr','cath','norel','chrpa','bud','isl','hin','u15','o65','chi','mal','ind','oth','hdb12','noemp','uni','en','zh','dia','ms','ta','hdb','condo','landed','chg']),SURVEY=new Set();",
       "const PCT=new Set(['beyond','chr','cath','prot','other','u18','o65','for','noneu','lone','single','senhh','kids','own','vac','newb','chg']),SURVEY=new Set();")
    ra("const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='inc'?'S$'+Math.round(v).toLocaleString(LOC):k=='pop'?Math.round(v).toLocaleString(LOC):k=='ppc'?(v>=50000?'50,000 or more':Math.round(v).toLocaleString(LOC)):k=='chg'?(v>0?'+':'')+v.toFixed(1)+'%':PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);",
       "const fmt=(k,v)=>v==null?(k=='ppc'?'"+t('no listed church within a 15-minute walk','keine Kirche in 15 Gehminuten')+"':'"+t('no figure','keine Angabe')+"'):k=='rent'?nf(v,2)+' €':k=='space'?nf(v,1)+' m²':k=='walk'?Math.round(v).toLocaleString(LOC)+' m':k=='pop'?Math.round(v).toLocaleString(LOC):k=='ppc'?(v>=50000?'"+t('50,000 or more','50.000 oder mehr')+"':Math.round(v).toLocaleString(LOC)):k=='chg'?(v>0?'+':'')+nf(v,1)+' %':PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%'):nf(v,1);")
    ra("const SGB=[[1.235,103.61],[1.475,104.04]];","const SGB=[[49.39,7.66],[50.84,10.08]];")
    ra("minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[1.0,103.3],[1.7,104.35]]","minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]")
    ra("'Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)'",
       "'"+t('Data','Daten')+": Zensus 2022 und 2011 © Statistische Ämter des Bundes und der Länder (dl-de/by-2-0), VG250 © BKG (dl-de/by-2-0), BEFG, Wikidata, © OpenStreetMap contributors (ODbL)'")
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church building, as mapped on OpenStreetMap.','am Kirchengebäude, wie auf OpenStreetMap eingetragen.'),'address':t('at the coordinates given by the church directory; not on OpenStreetMap yet.','an den Koordinaten aus dem Gemeindeverzeichnis; noch nicht auf OpenStreetMap.'),'none':t('not placed on the map.','nicht auf der Karte.')},ensure_ascii=False)+';'+app[j:]
    ra("bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3]),{direction:'top'})","bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3]=='Regionalbahnhof'?'"+t('Regional rail station','Regionalbahnhof')+"':s[3]),{direction:'top'})")
    ra("""    .bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""",
       """    .bindTooltip('<b>'+s[3]+' """+t("""'+(s[3]>1?'buildings':'building')+' from 2020 or later</b><br>in this 100 m square (2022 census)<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)')""","""'+(s[3]>1?'Gebäude':'Gebäude')+' ab Baujahr 2020</b><br>in diesem 100-m-Quadrat (Zensus 2022)<br>'+(s[7]?s[7]+(s[7]>1?' Kirchen':' Kirche')+' dieser Karte im Umkreis von 500 m':'Keine Kirche dieser Karte im Umkreis von 500 m (die Liste ist unvollständig)')""")+""",{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""")
    ra("function nhR(s){return map.getZoom()>=14?6:map.getZoom()>=12?4:2.5}","function nhR(s){return map.getZoom()>=14?6:map.getZoom()>=12?3.5:1.8}")
    ra("[['#fd','Family'],['#ft','Evidence'],['#fb','Planning area'],['#fl','Language'],['#fp','Placed']]",t("[['#fd','Family'],['#ft','Evidence'],['#fb','District'],['#fl','Language'],['#fp','Placed']]","[['#fd','Familie'],['#ft','Beleg'],['#fb','Kreis'],['#fl','Sprache'],['#fp','Lage']]"))
    ra("(S.unit=='bor'?'Planning areas: ':'Subzones: ')",t("(S.unit=='bor'?'Districts and cities: ':'Areas: ')","(S.unit=='bor'?'Kreise und Städte: ':'Gebiete: ')"))
    ra("g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)","g.fillText('"+t('Frankfurt Rhine-Main Churches and Regional Data','Kirchen und Daten in FrankfurtRheinMain')+"',x0+10,y0+20)")
    ra("'churchmaps.org/singapore · data '","'churchmaps.org/frankfurt"+('/de' if de else '')+" · "+t('data','Daten')+" '")
    ra("a.download='singapore_church_map.png'","a.download='frankfurt_rhein_main_"+t('church_map','kirchenkarte')+".png'")
    ra("esc(c.nt||'not placed')+(c.b?', '+esc(c.b):'')","esc(c.nt||'"+t('not placed','nicht verortet')+"')")
    ra("(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?'"+t('two sources','zwei Quellen')+"':'OpenStreetMap')")
    ra("'<span><i class=\"sq\" style=\"background:#d4d7de\"></i>few or no residents</span>'","'<span><i class=\"sq\" style=\"background:#d4d7de\"></i>"+t('few or no residents','wenige oder keine Einwohner')+"</span>'")
    ra("'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','Bahnhof')+"</span>'")
    ra("""($('#xnh').value?'<span><i style="background:#e8890c"></i>HDB block under construction</span>':'')""","""($('#xnh').value?'<span><i style="background:#e8890c"></i>"""+t('buildings from 2020 or later','Neubau ab 2020')+"""</span>':'')""")
    ra("""'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length+' subzones</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' planning areas</button></div>'""",
       """'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length+' """+t('areas','Gebiete')+"""</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' """+t('districts','Kreise')+"""</button></div>'""")
    ra("(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')",t("(S.unit=='nta'?'Eight equal groups of areas.':'District figures are residents-weighted means of their areas.')","(S.unit=='nta'?'Acht gleich große Gruppen von Gebieten.':'Kreiswerte sind nach Einwohnern gewichtete Mittel ihrer Gebiete.')"))
    ra("(S.unit!='nta'?' (subzones only)':'')",t("(S.unit!='nta'?' (areas only)':'')","(S.unit!='nta'?' (nur Gebiete)':'')"))
    ra("Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two",t("Dark outline: the '+Q2.hi.size+' areas in the highest quarter on both. Across '+Q2.P.length+' areas the two","Dunkle Umrandung: die '+Q2.hi.size+' Gebiete im obersten Viertel bei beiden. Über '+Q2.P.length+' Gebiete hinweg"))
    ra("aria-label=\"Each dot is a subzone:",t("aria-label=\"Each dot is an area:","aria-label=\"Jeder Punkt ist ein Gebiet:"))
    ra("""<b>Dark outline:</b> subzones in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its four parts. A place to look, not proof of a gap.""",t("""<b>Dark outline:</b> areas in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its four parts. A place to look, not proof of a gap.""","""<b>Dunkle Umrandung:</b> Gebiete, die bei mindestens 95 % von 1.000 zufälligen Gewichtungen der vier Teile im obersten Fünftel des Gap Index liegen. Ein Ort zum Hinsehen, kein Beweis für eine Lücke."""))
    ra("[Math.hypot((o.la-c.la)*110574,(o.lo-c.lo)*111300),o]","[Math.hypot((o.la-c.la)*111200,(o.lo-c.lo)*71500),o]")
    ra("(ks||['chr','hdb12','inc','beyond','ppc'])","(ks||['chr','space','beyond','ppc'])")
    ra("(a[2]?'':' (too few residents)')","(a[2]?'':' "+t('(too few residents)','(zu wenige Einwohner)')+"')")
    ra("function openCong(c,fly){S.sel=c.id;const n=ntaByName[c.nt];","function openCong(c,fly){S.sel=c.id;const n=NTI[c.ui];")
    ra("const NT=D.nta.features.map(f=>f.properties);","const NT=D.nta.features.map(f=>f.properties);const NTI=Object.fromEntries(NT.map(n=>[n.id,n]));")
    i=app.index("'<dl><dt>Register</dt>");j=app.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",i)
    app=app[:i]+"'<dl>"+"<dt>"+t('Second source','Zweite Quelle')+"</dt><dd>'+esc(c.dn||'"+t('none found yet','noch keine gefunden')+"')+'</dd><dt>"+t('Tradition','Tradition')+"</dt><dd>'+esc(c.t)+'</dd><dt>"+t('Address','Adresse')+"</dt><dd>'+esc(c.a||'"+t('not given on OpenStreetMap','auf OpenStreetMap nicht angegeben')+"')+'</dd><dt>"+t('Area','Gebiet')+"</dt><dd>'+esc(c.nt)+', '+esc(c.b)+'</dd>'+(c.L.length?'<dt>"+t('Language or community','Sprache oder Gemeinschaft')+"</dt><dd>'+esc(c.L.join(', '))+'<br><small>"+t('read from the name','aus dem Namen gelesen')+"</small></dd>':'')+(c.sv?'<dt>"+t('Service times (OpenStreetMap)','Gottesdienstzeiten (OpenStreetMap)')+"</dt><dd>'+esc(c.sv)+'</dd>':'')+"+\
      "'<dt>"+t('Placed','Lage')+"</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>"+t('Evidence','Beleg')+"</dt><dd>'+(c.ti=='d'?'"+t('on OpenStreetMap and confirmed by a second, independent source (see above); not checked on the street','auf OpenStreetMap und durch eine zweite, unabhängige Quelle bestätigt (siehe oben); nicht vor Ort geprüft')+"':'"+t('mapped on OpenStreetMap as a Christian place of worship; no second source found yet. It may have moved, closed or be used only now and then','auf OpenStreetMap als christlicher Gottesdienstort eingetragen; noch keine zweite Quelle gefunden. Sie kann umgezogen, geschlossen oder nur gelegentlich genutzt sein')+"')+'</dd></dl>'+\n  "+app[j:]
    ra("encodeURIComponent('Singapore 新加坡')","encodeURIComponent('Frankfurt Rhine-Main')")
    ra(">Report a correction</a>",">"+t('Report a correction','Korrektur melden')+"</a>")
    ra("(n&&n.res?'<h3>Its subzone: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')","(n&&n.res?'<h3>"+t('Its area','Sein Gebiet')+": '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')")
    ra("'<h3>Nearest churches shown</h3><ul>'","'<h3>"+t('Nearest churches shown','Nächste Kirchen auf der Karte')+"</h3><ul>'")
    ra("""'<div class="ednote">Attendance and finances are not shown. Charity accounts sit behind a Singpass login on the Charity Portal, no attendance figures are published, and this map does not estimate them.</div>'""",
       """'<div class="ednote">"""+t('Attendance and finances are not shown: no public source gives them for single congregations in this region, and this map does not estimate them.','Besucherzahlen und Finanzen werden nicht gezeigt: Keine öffentliche Quelle nennt sie für einzelne Gemeinden in der Region, und diese Karte schätzt sie nicht.')+"""</div>'""")
    ra("' in the middle Singapore subzone'","' "+t('in the middle area of the region','im mittleren Gebiet der Region')+"'")
    ra("""function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.nt==n.n&&c.b==n.b);""","""function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.ui==n.id);""")
    i=app.index("  $('#card').innerHTML='<button class=\"x\" aria-label=\"Close\">×</button><div class=\"tag\">Subzone");j=app.index("  $('#card').hidden=false;const z=$('#zoomnta')",i)
    app=app[:i]+"  $('#card').innerHTML='<button class=\"x\" aria-label=\"Close\">×</button><div class=\"tag\">'+(n.c?'"+t('City district','Stadtteil')+"':'"+t('Municipality','Gemeinde')+"')+' · '+esc(n.b)+'</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+\n"+\
      "  (n.res?'<dl><dt>"+t('Residents (2022 census)','Einwohner (Zensus 2022)')+"</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','chr','cath','prot','other','u18','o65','for','noneu','space','lone','single','own','rent','vac','newb','nb20'])+'</dl>'+\n"+\
      "   '<h3>"+t('Churches and access','Kirchen und Erreichbarkeit')+"</h3><dl><dt>"+t('Churches on this map','Kirchen auf dieser Karte')+"</dt><dd>'+here.length+' ('+fmt('ch',n.m.ch[0])+' "+t('per 10,000 residents','je 10.000 Einwohner')+")</dd><dt>"+t('Residents per church within a 15-minute walk','Einwohner je Kirche in 15 Gehminuten')+"</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd><dt>"+t('No listed church within a 15-minute walk','Keine Kirche in 15 Gehminuten')+"</dt><dd>'+fmt('beyond',n.m.beyond[0])+' "+t('of residents','der Einwohner')+"</dd><dt>"+t('Average walk to the nearest church','Durchschnittlicher Weg zur nächsten Kirche')+"</dt><dd>'+fmt('walk',n.m.walk[0])+'</dd></dl>'+\n"+\
      "   (gr?'<h3>Church Presence Gap Index</h3><dl><dt>"+t('Score','Wert')+"</dt><dd>'+nf(n.m.gap[0],1)+' "+t('of 100','von 100')+"</dd><dt>"+t('Rank','Rang')+"</dt><dd>'+gr[0]+' "+t('of','von')+" '+NG+' "+t('(1 = largest gap)','(1 = größte Lücke)')+"</dd><dt>"+t('Rank range','Rangspanne')+"</dt><dd>'+gr[1]+'–'+gr[2]+' "+t('under 90% of 1,000 random weightings','bei 90 % von 1.000 zufälligen Gewichtungen')+"</dd><dt>"+t('Parts (0–100)','Teile (0–100)')+"</dt><dd>"+t('not a church member','kein Kirchenmitglied')+" '+gr[3][0]+' · "+t('crowding','beengt')+" '+gr[3][1]+' · "+t('residents per church','Einwohner je Kirche')+" '+gr[3][2]+' · "+t('growth','Wachstum')+" '+gr[3][3]+'</dd>'+(n.cc=='l'?'<dt>"+t('Reading','Lesart')+"</dt><dd>"+t('In the top fifth under at least 95% of weightings','Bei mindestens 95 % der Gewichtungen im obersten Fünftel')+"</dd>':'')+'</dl>':'<p class=\"hint\">"+t('Not ranked: fewer than 1,000 residents.','Nicht gereiht: weniger als 1.000 Einwohner.')+"</p>')+\n"+\
      "   '<div class=\"acts\"><button id=\"zoomnta\">"+t('Zoom to this area','Auf dieses Gebiet zoomen')+"</button></div>'+\n"+\
      "   '<h3>"+t('On this map here','Hier auf der Karte')+": '+here.length+' ('+here.filter(o=>o.ti=='d').length+' "+t('with two sources','mit zwei Quellen')+", '+here.filter(o=>o.ti=='s').length+' "+t('OpenStreetMap only','nur OpenStreetMap')+")</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c=\"'+o.id+'\">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class=\"hint\">"+t('Nothing collected here yet. That does not mean there is no church: free churches often meet in rented rooms.','Hier ist noch nichts erfasst. Das heißt nicht, dass es keine Kirche gibt: Freikirchen treffen sich oft in gemieteten Räumen.')+"</p>')+\n"+\
      "   '<div class=\"ednote\">"+t('All area figures are 2022 census counts for the 100 m squares whose centre lies in the area; small counts are slightly altered by the statistical offices for privacy.','Alle Gebietszahlen sind Zensus-2022-Werte der 100-m-Quadrate, deren Mittelpunkt im Gebiet liegt; kleine Zahlen sind von den Statistikämtern zum Datenschutz leicht verändert.')+"</div>':'<p>"+t('Few or no residents (fewer than 100 in 2022): forest, farmland, industry or the airport.','Wenige oder keine Einwohner (unter 100 im Jahr 2022): Wald, Feld, Gewerbe oder Flughafen.')+"</p>');\n"+app[j:]
    ra("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];",t("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','District'],['nt','Area'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Kirche'],['g','Familie'],['t','Tradition'],['b','Kreis'],['nt','Gebiet'],['a','Adresse'],['ti','Beleg'],['p','Lage']];"))
    ra("k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''",t("k=='ti'?(c.ti=='d'?'two sources':'OpenStreetMap only'):k=='p'?(c.p=='building'?'building':'directory address'):c[k]||''","k=='ti'?(c.ti=='d'?'zwei Quellen':'nur OpenStreetMap'):k=='p'?(c.p=='building'?'Gebäude':'Adresse im Verzeichnis'):c[k]||''"))
    ra("const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];",t("const h=['name','family','second_source','tradition','address','postcode','district','area','languages','placed','evidence','website','latitude','longitude'];","const h=['name','familie','zweite_quelle','tradition','adresse','plz','kreis','gebiet','sprachen','lage','beleg','website','breite','laenge'];"))
    ra("c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]",t("c.ti=='d'?'two sources':'OpenStreetMap only',c.w,c.la,c.lo]","c.ti=='d'?'zwei Quellen':'nur OpenStreetMap',c.w,c.la,c.lo]"))
    ra("a.download='singapore_churches.csv'","a.download='frankfurt_rhein_main_"+t('churches','kirchen')+".csv'")
    ra("$('#xst').options[1].textContent='All '+LY.st.length+' stations';$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';",
       "$('#xst').options[1].textContent='"+t('All','Alle')+" '+LY.st.length+' "+t('stations','Bahnhöfe')+"';$('#xst').options[2].textContent='"+t('S-Bahn and U-Bahn stations only','Nur S- und U-Bahn-Stationen')+" ('+LY.st.filter(s=>s[4]).length+')';")
    ra("$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString(LOC)+')';","$('#xnh').options[1].textContent='"+t('Squares with buildings from 2020 or later','Quadrate mit Gebäuden ab Baujahr 2020')+" ('+LY.hs.length.toLocaleString(LOC)+')';")
    i=app.index("{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;");j=app.index("}",app.index("o[6].textContent",i))+1
    app=app[:i]+app[j:]
    ra("$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString(LOC)+' Singapore churches with a source';","$('#abouthead').textContent='"+t('About this list','Über diese Liste')+": '+D.cong.length.toLocaleString(LOC)+' "+t('churches and chapels with a source','Kirchen und Kapellen mit Beleg')+"';")
    # findings and about: replaced whole
    i=app.index('function findings(){');j=app.index('\n\n/* ---------- views',i)
    app=app[:i]+findings_js(lang,D)+'\n'+about_js(lang,D,N,ND,NS,NA,NRES,NK,POP)+app[j:]
    # language switch: separate address per language; keeps filters and map view
    rb('<button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
       '<a class="uxcopy uxlang" id="uxlang" href="'+other+'" hreflang="'+('en' if de else 'de')+'" lang="'+('en' if de else 'de')+'" title="'+t('Diese Karte auf Deutsch','Show this map in English')+'">'+t('Deutsch','English')+'</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>')
    app="const MV=new URLSearchParams(location.hash.slice(1)).get('mv');\n"+app+"\n(function(){const v=MV;if(!v)return;const a=v.split(',').map(Number);if(a.length==3&&a.every(isFinite))map.setView([a[0],a[1]],a[2],{animate:false})})();\n"+\
      "$('#uxlang').onclick=e=>{e.preventDefault();const p=new URLSearchParams(location.hash.slice(1));p.delete('l');const c=map.getCenter();p.set('mv',c.lat.toFixed(5)+','+c.lng.toFixed(5)+','+map.getZoom());location.href=$('#uxlang').getAttribute('href')+'#'+p};"
    # generic strings (German only)
    if de:
        for en,dd in GENERIC:
            n=app.count(en)+body.count(en)
            if n==0: print('generic not found:',en[:60])
            app=app.replace(en,dd);body=body.replace(en,dd)
    # head
    title=t(f'Frankfurt Rhine-Main church map: {N:,} churches by municipality and city district | ChurchMaps',f'Kirchenkarte FrankfurtRheinMain: {NDE} Kirchen nach Gemeinde und Stadtteil | ChurchMaps')
    desc=t(f'Free map of {N:,} Christian churches and chapels in the FrankfurtRheinMain metropolitan region, for churches, mission groups and researchers planning where to serve. {NA} municipalities and city districts with 2022 census residents, church membership, age, households, housing, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Freie Karte von {NDE} christlichen Kirchen und Kapellen in der Metropolregion FrankfurtRheinMain, für Gemeinden, Werke und Forschende, die planen, wo sie dienen. {NA} Gemeinden und Stadtteile mit Einwohnern, Kirchenmitgliedschaft, Alter, Haushalten, Wohnen, Wachstum und Erreichbarkeit zu Fuß aus dem Zensus 2022 sowie einem Church Presence Gap Index. Ein belegtes Verzeichnis mit benannten Lücken.')
    url='https://churchmaps.org/frankfurt/'+('de/' if de else '')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":url,"url":url,"name":title.split(' | ')[0],"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":url+"#dataset","name":t('Frankfurt Rhine-Main Churches and Regional Data','Kirchen und Daten in FrankfurtRheinMain'),"url":url,"description":desc,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Metropolregion FrankfurtRheinMain"},"temporalCoverage":"2011/2026"}]}
    head=f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="de" href="https://churchmaps.org/frankfurt/de/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/frankfurt/">
<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/frankfurt/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{title}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{title.split(' | ')[0]}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/frankfurt.png"><meta property="og:locale" content="{'de_DE' if de else 'en_GB'}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
    js=json.dumps(D,separators=(',',':'),ensure_ascii=False)
    page=head+STYLE+body+'\n'+LEAFLET+'\n<script>\nconst D='+js+';\n'+app+'\n</script>\n<script src="'+('../../' if de else '../')+'vendor/track.js" data-map="Frankfurt'+(' DE' if de else '')+'"></script>\n</body>\n</html>\n'
    for bad in ['Singapore','subzone','Subzone','HDB','planning area','Planning area','Charity Portal','Commissioner']:
        for m in re.finditer(bad,page): print(lang,'LEFT',bad,repr(page[max(0,m.start()-80):m.start()+40]))
    d=R+'frankfurt/'+('de/' if de else '');os.makedirs(d,exist_ok=True)
    open(d+'index.html','w').write(page);print(lang,'written',len(page))
    return D

GENERIC=[]  # filled from site_text_de.py
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'site_text.py')).read())
if __name__=='__main__':
    Dde=build('de');Den=build('en')
    write_downloads(Dde,Den)
