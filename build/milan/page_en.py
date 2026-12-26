import json,sys,re
REF='/home/user/site/madrid/index.html'
D=json.load(open('/tmp/mil/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features'])
NA=sum('Archdiocese' in c['dn'] for c in D['cong']);NR=ND-NA
src=open(REF).read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i)
    src=src[:i]+new+src[j:]
DESC=f"Free map of {N} churches in the City of Milan for churches, parishes, mission groups and researchers planning where to serve."
DESCL=f"Free map of {N} churches in the City of Milan for churches, parishes, mission groups and researchers planning where to serve. Catholic churches from the Archdiocese of Milan, Protestant, Orthodox and Anglican churches from the City register of religious organisations, church bodies and OpenStreetMap, across all {NU} neighbourhoods (NIL), with residents, income, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Milan, by neighbourhood'
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/milan/","url":"https://churchmaps.org/milan/","name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/milan/#dataset","name":"Milan Churches and Data","url":"https://churchmaps.org/milan/","description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Comune di Milano, Italy"},"temporalCoverage":"2020/2026"}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/milan/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/milan/"><link rel="alternate" hreflang="it" href="https://churchmaps.org/milan/it/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/milan/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Milan church map: {N} churches by neighbourhood | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="https://churchmaps.org/milan/"><meta property="og:image" content="https://churchmaps.org/previews/milan.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''
src=src[:i]+HEAD+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Milan Churches and Data</h1><p>A free, open map of {N} churches with a public source in the City of Milan. {NA} are Catholic churches in the list of the Archdiocese of Milan, {NR} are Protestant, Orthodox and Anglican churches listed by the City of Milan register of religious organisations or by church bodies, and {NS} come from OpenStreetMap only, across {NU} neighbourhoods (NIL) in 9 Municipi. Area colours show residents, income, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/milan/it/" hreflang="it" lang="it">Versione italiana</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Madrid Churches <em>and Data</em>','Milan Churches <em>and Data</em>')
rep(' · City of Madrid · a sourced directory with stated gaps · 23 December 2026',' · City of Milan · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/milan/it/" hreflang="it" lang="it" title="Versione italiana (same view)">Italiano</a>')
rep('<span id="nd"></span> listed by the Archdiocese of Madrid or the government register of religious entities and <span id="ns"></span> from OpenStreetMap only. Many evangelical churches, above all Latin American, African and Romanian congregations, meet in rented shop and industrial units under another name. Few dots in an area means "not collected", not "no church". Spain’s census asks no question on religion, so no religion figures are shown.',
    '<span id="nd"></span> listed by the Archdiocese of Milan, the City register of religious organisations or a church body, and <span id="ns"></span> from OpenStreetMap only. Many migrant churches, above all Latin American, African, Chinese and Filipino evangelical congregations, meet in rented halls under another name. Few dots in an area means "not collected", not "no church". Italy’s census asks no question on religion, so no religion figures are shown.')
rep('<option value="d">Listed by the Archdiocese or the register</option>','<option value="d">Listed by a church body or the City register</option>')
rep('<option value="area">Neighbourhood centre (address withheld)</option>','')
rep('<option value="address">At its parish or registered address</option>','<option value="address">At the address in its source</option>')
rep('On each row: the church, its family and neighbourhood, and the evidence for it (the Archdiocese, the register, or OpenStreetMap only).','On each row: the church, its family and neighbourhood, and the evidence for it (a church list, the City register, or OpenStreetMap only).')
rep('<label class="lbl" for="fb">District (distrito)</label>','<label class="lbl" for="fb">Municipio</label>')
rep('<option value="b">Sort: district</option>','<option value="b">Sort: Municipio</option>')
rep('<h2>Madrid data: colour the neighbourhoods</h2>','<h2>Milan data: colour the neighbourhoods</h2>')
rep('Colour the 131 neighbourhoods (barrios) by',f'Colour the {NU} neighbourhoods (NIL) by')
rep('<option value="nta">131 neighbourhoods (barrios)</option><option value="bor">21 districts (distritos), residents-weighted</option>',f'<option value="nta">{NU} neighbourhoods (NIL)</option><option value="bor">{len(D["boro"])} Municipi, residents-weighted</option>')
rep('(need, residents per church within a 15-minute walk, growth); Spain’s census publishes no religion figures, so the London “not Christian” part is left out.','(need, residents per church within a 15-minute walk, growth); Italy’s census asks no question on religion, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Municipio outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Municipio names (when zoomed in)</label>')
rep('Metro, Metro Ligero and Cercanías lines','Metro, tram and suburban rail lines',src.count('Metro, Metro Ligero and Cercanías lines'))
rep('aria-label="Map of Madrid neighbourhoods and churches"','aria-label="Map of Milan neighbourhoods and churches"')
rep("const OTHER='/madrid/es/',OTHERL='Versión en español',DL='data/';","const OTHER='/milan/it/',OTHERL='Versione italiana',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' neighbourhoods with 1,000 or more residents, then averaged: need (lower average income declared by taxpayers), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Italy’s census asks no question on religion, so there is no “not Christian” part. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents spread over the residential address points of their neighbourhood, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, residents in 2025. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (2025)','','City of Milan open data: residents by citizenship and NIL, municipal register 2025','People'],
 u15:['Aged under 15','%','City of Milan open data, municipal register 2025','People'],o65:['Aged 65 or over','%','City of Milan open data, municipal register 2025','People'],
 etr:['Foreign citizenship','%','City of Milan open data, municipal register 2025. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 pov:['One-person households','%','City of Milan open data: households registered with one member, 2024. Shown as a sign of people who may live alone','People'],
 med:['Average total income declared per taxpayer','€','Ministry of Economy and Finance, IRPEF by postcode, tax year 2024 (City of Milan open data); postcodes joined to neighbourhoods through residential address points. Lower = more need in the Gap Index','Need'],
 sa:['Taxpayers declaring under €10,000 a year','%','Ministry of Economy and Finance, IRPEF by postcode, tax year 2024. Includes students, part-time workers and people with other income, so read it with the average income','Need'],
 chg:['Residents, average change per year','%','2020 to 2025, City of Milan municipal register. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("function ntaRows(n,ks){return (ks||['sa','pov','beyond','ppc'])","function ntaRows(n,ks){return (ks||['med','pov','beyond','ppc'])")
rep("const SGB=[[40.33,-3.84],[40.53,-3.56]];","const SGB=[[45.39,9.05],[45.53,9.27]];")
rep("maxBounds:[[40.15,-4.15],[40.80,-3.25]],minZoom:10","maxBounds:[[45.20,8.75],[45.72,9.60]],minZoom:10")
rep("map.attributionControl.addAttribution('Data: Ayuntamiento de Madrid, INE, IGN CartoCiudad, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Comune di Milano (open data), MEF, Archdiocese of Milan, © OpenStreetMap contributors (ODbL)');")
i=src.index('const PLACED={');j=src.index(';',src.index("none:",i))+1
src=src[:i]+"const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address and coordinates given by its source (the Archdiocese list, the City register or the church body). A registered address may be a hall or an office rather than a church building.',area:'at the centre of its neighbourhood.',none:'not placed on the map.'};"+src[j:]
rep("const PLN={building:'church building',address:'parish or registered address',area:'neighbourhood centre (address withheld)',none:'not placed'},TITLE='Madrid Churches and Data';","const PLN={building:'church building',address:'address in its source',area:'neighbourhood centre',none:'not placed'},TITLE='Milan Churches and Data';")
rep("'churchmaps.org/madrid · data '","'churchmaps.org/milan · data '")
rep("a.download='madrid_church_map.png'","a.download='milan_church_map.png'")
rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' Municipi</button>")
rep("(a[3]=='c'?' (district average: not published for this neighbourhood)':'')","(a[3]=='c'?' (Municipio average: no postcode figure for this new district yet)':'')")
rep("esc(c.dn||'not found under this name in the Archdiocese directory or the register')","esc(c.dn||'not found under this name in the church lists or the City register read for this map')")
rep("'</dd><dt>Tradition</dt><dd>'+esc(c.t)+(c.tb=='directory'?'':' (from the '+(c.tb=='name'?'name only':esc(c.tb))+')')+'</dd>","'</dd><dt>Tradition</dt><dd>'+esc(c.t)+(c.tb=='directory'?'':' (from the '+(c.tb=='name'?'name only':esc(c.tb))+')')+'</dd>'+(c.k?'<dt>Type</dt><dd>'+esc(c.k)+'</dd>':'')+'")
rep("(c.p=='area'?'not shown: the registered address looks like a home':'not given in the records')","'not given in the records'")
rep("""'not found under this name in the Archdiocese directory or the register. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders, convents or chapels rather than parishes':'. It may belong to a listed church under another name, or have moved or closed')""","""'not found under this name in the church lists or the City register read for this map. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders and historic churches that the Archdiocese list does not carry':'. It may belong to a listed church under another name, or have moved or closed')""")
rep("encodeURIComponent('Madrid')","encodeURIComponent('Milan')")
rep("(c.fed?'<div class=\"ednote\">Federation: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Spanish churches do not publish them in an open register, and this map does not estimate them.</div>'","(c.fed?'<div class=\"ednote\">Network: '+esc(c.fed)+'</div>':'')+(c.ev?'<div class=\"ednote\">Denomination from: '+esc(c.ev)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Italian churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("Neighbourhood (barrio) · '+esc(n.b)+' · Madrid</div>","Neighbourhood (NIL) · '+esc(n.b)+' · Milan</div>")
rep("'<dl><dt>Residents, 1 January 2026</dt>","'<dl><dt>Residents, 2025</dt>")
rep("'<div class=\"ednote\">Spain’s census asks no question on religion, so this map shows no share of Christians.</div>'","'<div class=\"ednote\">Italy’s census asks no question on religion, so this map shows no share of Christians.</div>'")
rep("['b','District'],['nt','Neighbourhood']","['b','Municipio'],['nt','Neighbourhood']")
rep("c.ti=='d'?'Archdiocese or register':'OpenStreetMap only'","c.ti=='d'?'Church list or City register':'OpenStreetMap only'",2)
rep("['#fb','District']","['#fb','Municipio']")
rep("(S.unit=='bor'?'Districts: ':'Neighbourhoods: ')","(S.unit=='bor'?'Municipi: ':'Neighbourhoods: ')")
rep("'District figures are residents-weighted means of thei","'Municipio figures are residents-weighted means of thei")
rep("a.download='madrid_churches.csv'","a.download='milan_churches.csv'")
rep("const h=['name','family','listed_by','tradition','address','postcode','district','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','listed_by','tradition','address','postcode','municipio','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/mil/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Madrid"></script>','<script src="/vendor/track.js" data-map="Milan"></script>')
for w in ['Madrid','madrid','barrio','Spain','Spanish','INE','CartoCiudad','Cercan','FEREDE','distrito','Español','40.4','2026 (']:
    for m in re.finditer(re.escape(w),src):
        print('LEFT',w,repr(src[max(0,m.start()-90):m.start()+60]));break
open('/tmp/mil/site/en.html','w').write(src)
print('ok',len(src))
