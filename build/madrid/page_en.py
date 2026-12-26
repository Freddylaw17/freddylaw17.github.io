import json,sys,re
REF='/home/user/freddylaw17.github.io/amsterdam/index.html'
D=json.load(open('/tmp/mad/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features'])
NA=sum('Archdiocese' in c['dn'] for c in D['cong']);NR=ND-NA
src=open(REF).read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:140]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i)
    src=src[:i]+new+src[j:]
DESC=f"Free map of {N} churches in the city of Madrid for churches, parishes, mission groups and researchers planning where to serve."
DESCL=f"Free map of {N} churches in the city of Madrid for churches, parishes, mission groups and researchers planning where to serve. Catholic parishes from the Archdiocese of Madrid, Protestant and Orthodox churches from the Spanish Register of Religious Entities, and OpenStreetMap, across all {NU} neighbourhoods (barrios), with residents, income poverty, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Madrid, by neighbourhood'
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/madrid/","url":"https://churchmaps.org/madrid/","name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/madrid/#dataset","name":"Madrid Churches and Data","url":"https://churchmaps.org/madrid/","description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Municipality of Madrid, Spain"},"temporalCoverage":"2020/2026"}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/madrid/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/madrid/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/madrid/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/madrid/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Madrid church map: {N} churches by neighbourhood | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="https://churchmaps.org/madrid/"><meta property="og:image" content="https://churchmaps.org/previews/madrid.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''
src=src[:i]+HEAD+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Madrid Churches and Data</h1><p>A free, open map of {N} churches with a public source in the city of Madrid. {NA} are Catholic parishes listed by the Archdiocese of Madrid, {NR} are Protestant, Anglican and Orthodox churches in the Spanish Ministry of Justice Register of Religious Entities, and {NS} come from OpenStreetMap only, across {NU} neighbourhoods (barrios) in 21 districts. Area colours show residents, income poverty, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/madrid/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Amsterdam Churches <em>and Data</em>','Madrid Churches <em>and Data</em>')
rep(' · Amsterdam and Weesp · a sourced directory with stated gaps · 22 December 2026',' · City of Madrid · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/amsterdam/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">Nederlands</a>','<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>')
rep('<span id="nd"></span> listed by a church body or church list and <span id="ns"></span> from OpenStreetMap only. Many churches, above all migrant churches in Zuidoost, Nieuw-West and Noord, meet in rented halls, schools and offices under another name. Few dots in an area means "not collected", not "no church". Statistics Netherlands (CBS) publishes no religion figures by district, so none are shown.',
    '<span id="nd"></span> listed by the Archdiocese of Madrid or the government register of religious entities and <span id="ns"></span> from OpenStreetMap only. Many evangelical churches, above all Latin American, African and Romanian congregations, meet in rented shop and industrial units under another name. Few dots in an area means "not collected", not "no church". Spain\u2019s census asks no question on religion, so no religion figures are shown.')
rep('<option value="d">Listed by a church body or church list</option>','<option value="d">Listed by the Archdiocese or the register</option>')
rep('<option value="area">District centre (no public address)</option>','<option value="area">Neighbourhood centre (address withheld)</option>')
rep('<option value="address">At the address in its church list</option>','<option value="address">At its parish or registered address</option>')
rep('<option value="b">Sort: city part</option><option value="nt">Sort: district</option>','<option value="b">Sort: district</option><option value="nt">Sort: neighbourhood</option>')
rep('On each row: the church, its family and district, and the evidence for it (a church list, or OpenStreetMap only).','On each row: the church, its family and neighbourhood, and the evidence for it (the Archdiocese, the register, or OpenStreetMap only).')
rep('<label class="lbl" for="fb">City part (stadsdeel)</label>','<label class="lbl" for="fb">District (distrito)</label>')
rep('<h2>Amsterdam data: colour the districts</h2>','<h2>Madrid data: colour the neighbourhoods</h2>')
rep(f'Colour the 110 districts (wijken) by',f'Colour the {NU} neighbourhoods (barrios) by')
rep('<option value="nta">110 districts (wijken)</option><option value="bor">9 city parts (stadsdelen), residents-weighted</option>',f'<option value="nta">{NU} neighbourhoods (barrios)</option><option value="bor">{len(D["boro"])} districts (distritos), residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); CBS publishes no religion figures by district, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Spain\u2019s census publishes no religion figures, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> City part outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> City part names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>')
rep('Train, metro and tram lines','Metro, Metro Ligero and Cercanías lines',2)
rep('aria-label="Map of Amsterdam districts and churches"','aria-label="Map of Madrid neighbourhoods and churches"')
rep("const OTHER='/amsterdam/nl/',OTHERL='Nederlandse versie',DL='data/';","const OTHER='/madrid/es/',OTHERL='Versión en español',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' neighbourhoods with 1,000 or more residents, then averaged: need (residents below 60% of the national median income), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Spain’s census publishes no religion figures, so there is no “not Christian” part. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed at the address points of their census section, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, residents on 1 January 2026. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (1 January 2026)','','City of Madrid, Panel of indicators of districts and neighbourhoods 2026 (municipal register)','People'],
 u15:['Aged under 15','%','City of Madrid indicators panel 2026 (1 January 2026)','People'],o65:['Aged 65 or over','%','City of Madrid indicators panel 2026 (1 January 2026)','People'],
 etr:['Foreign nationality','%','City of Madrid indicators panel 2026 (municipal register, 1 January 2025). Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 sa:['Residents below 60% of the national median income (at risk of poverty)','%','INE Atlas of household income distribution 2024, income per consumption unit; census sections added up to neighbourhoods, weighted by residents','Need'],
 pov:['Registered unemployment rate (February 2026)','%','City of Madrid indicators panel 2026: people registered as unemployed (SEPE) per 100 residents aged 16–64','Need'],
 med:['Disposable income per person, per year','€','City of Madrid indicators panel 2026 (income year 2023)','Need'],
 chg:['Residents, average change per year','%','1 January 2020 to 1 January 2026, City of Madrid municipal register. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const SGB=[[52.285,4.75],[52.43,5.07]];","const SGB=[[40.33,-3.84],[40.53,-3.56]];")
rep("maxBounds:[[52.15,4.45],[52.56,5.35]],minZoom:10","maxBounds:[[40.15,-4.15],[40.80,-3.25]],minZoom:10")
rep("map.attributionControl.addAttribution('Data: CBS (Statistics Netherlands), Kadaster/PDOK, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Ayuntamiento de Madrid, INE, IGN CartoCiudad, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its church list or website, geocoded with the Dutch address register (BAG, PDOK Locatieserver). It may be an office or a shared hall rather than a church building.',area:'at the centre of its district, because no public meeting address was found.',none:'not placed on the map.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its parish or registered address, geocoded with CartoCiudad (IGN). A registered address may be an office or a rented unit rather than a church building.',area:'at the centre of its neighbourhood, because its registered address looks like a flat in a residential building and is not shown.',none:'not placed on the map: its registered address could not be found.'};")
rep("const PLN={building:'church building',address:'church list address',area:'district centre (no public address)',none:'not placed'},TITLE='Amsterdam Churches and Data';","const PLN={building:'church building',address:'parish or registered address',area:'neighbourhood centre (address withheld)',none:'not placed'},TITLE='Madrid Churches and Data';")
rep("'churchmaps.org/amsterdam · data '","'churchmaps.org/madrid · data '")
rep("a.download='amsterdam_church_map.png'","a.download='madrid_church_map.png'")
rep("+' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' city parts</button>","+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
rep("(a[3]=='c'?' (city part average: not published for this district)':a[3]=='g'?' (Amsterdam figure: not published for this district)':a[3]=='n'?' (new district: almost no residents in 2019)':'')","(a[3]=='c'?' (district average: not published for this neighbourhood)':'')")
rep("esc(c.dn||'not found under this name in the church lists read for this map')","esc(c.dn||'not found under this name in the Archdiocese directory or the register')")
rep("<dt>Church list</dt>","<dt>Listed by</dt>")
rep("(c.p=='area'?'not shown: no public meeting address':'not given in the records')","(c.p=='area'?'not shown: the registered address looks like a home':'not given in the records')")
rep("""'not found under this name in the church lists read for this map. Shown because OpenStreetMap maps it as a Christian place of worship. It may belong to a listed church under another name, or have moved or closed'""","""'not found under this name in the Archdiocese directory or the register. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders, convents or chapels rather than parishes':'. It may belong to a listed church under another name, or have moved or closed')""")
rep("encodeURIComponent('Amsterdam')","encodeURIComponent('Madrid')")
rep("'<div class=\"ednote\">Attendance and finances are not shown. Dutch churches publish them only in their own yearly charity (ANBI) reports, and this map does not estimate them.</div>'","(c.fed?'<div class=\"ednote\">Federation: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Spanish churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("District (wijk) · '+esc(n.b)+(n.b=='Weesp'?'':' · Amsterdam')+'</div>","Neighbourhood (barrio) · '+esc(n.b)+' · Madrid</div>")
rep("'<dl><dt>Residents, 1 January 2024</dt>","'<dl><dt>Residents, 1 January 2026</dt>")
rep("""'<div class="ednote">CBS publishes no religion figures by district, so this map shows no share of Christians.</div>'""","""'<div class="ednote">Spain\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""")
rep("<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in a church list, '","<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' listed, '")
rep("['b','City part'],['nt','District']","['b','District'],['nt','Neighbourhood']")
rep("c.ti=='d'?'Church list':'OpenStreetMap only'","c.ti=='d'?'Archdiocese or register':'OpenStreetMap only'",2)
rep("['#fb','City part']","['#fb','District']")
rep("(S.unit=='bor'?'City parts: ':'Districts: ')","(S.unit=='bor'?'Districts: ':'Neighbourhoods: ')")
rep("'City part figures are residents-weighted means of thei","'District figures are residents-weighted means of thei")
rep("'Eight equal groups of districts.'","'Eight equal groups of neighbourhoods.'")
rep("(c.ti=='d'?'Listed':'OpenStreetMap')","(c.ti=='d'?'Listed':'OpenStreetMap')")
rep("a.download='amsterdam_churches.csv'","a.download='madrid_churches.csv'")
rep("const h=['name','family','church_list','tradition','address','postcode','city_part','district','district_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','listed_by','tradition','address','postcode','district','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/mad/build2/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Amsterdam"></script>','<script src="/vendor/track.js" data-map="Madrid"></script>')
for w in ['Amsterdam','amsterdam','Weesp','CBS','wijk','stadsde','Dutch','Netherlands','SKIN','kerktijden','PDOK','ANBI','city part','City part','Zuidoost','Nederlands','2024']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-90):m.start()+60]));break
open('/tmp/mad/site/en.html','w').write(src)
print('ok',len(src))
