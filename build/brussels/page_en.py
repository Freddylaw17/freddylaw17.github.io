import json,sys,re
REF='/home/user/freddylaw17.github.io/amsterdam/index.html'
D=json.load(open('/tmp/bx/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features'])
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
DESC=f"Free map of {N} churches in the Brussels-Capital Region, for churches, parishes, mission groups and researchers planning where to serve. Churches with a public source (the official register of Protestant and Evangelical places of worship, the Catholic Church in Brussels and OpenStreetMap) across the {NU} neighbourhoods of the Monitoring des Quartiers in 19 communes, with residents, need, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Brussels, by neighbourhood'
TT=f'Brussels church map: {N} churches by neighbourhood | ChurchMaps'
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/brussels/","url":"https://churchmaps.org/brussels/","name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"},"primaryImageOfPage":"https://churchmaps.org/previews/brussels.png"},{"@type":"Dataset","@id":"https://churchmaps.org/brussels/#dataset","name":"Brussels Churches and Data","alternateName":["Églises et données de Bruxelles","Kerken en data Brussel"],"url":"https://churchmaps.org/brussels/","description":DESC,"keywords":["churches in Brussels","Brussels church map","églises Bruxelles","kerken Brussel","Protestant","Evangelical","Catholic","Church Presence Gap Index"],"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Brussels-Capital Region, Belgium","geo":{"@type":"GeoShape","box":"50.76 4.24 50.92 4.48"}},"temporalCoverage":"2011/2026","variableMeasured":["churches per 10,000 residents","residents per church within a 15-minute walk","residents with no listed church within a 15-minute walk","Church Presence Gap Index"],"distribution":[{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/brussels/data/brussels_churches.csv"},{"@type":"DataDownload","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/brussels/data/brussels_churches.geojson"},{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/brussels/data/brussels_neighbourhoods.csv"}]}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/brussels/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/brussels/"><link rel="alternate" hreflang="fr" href="https://churchmaps.org/brussels/fr/"><link rel="alternate" hreflang="nl" href="https://churchmaps.org/brussels/nl/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/brussels/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{TT}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="https://churchmaps.org/brussels/"><meta property="og:image" content="https://churchmaps.org/previews/brussels.png"><meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="fr_BE"><meta property="og:locale:alternate" content="nl_BE">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
src=src[:i]+HEAD+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Brussels Churches and Data</h1><p>A free, open map of {N} churches with a public source in the Brussels-Capital Region. {ND} are listed by a church body (the official register of Protestant and Evangelical places of worship kept by the CACPE, or the Catholic Church in Brussels) and {NS} come from OpenStreetMap only, across the {NU} neighbourhoods of the Monitoring des Quartiers in the 19 communes. Area colours show residents, need, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/brussels/fr/" hreflang="fr" lang="fr">Version française</a> · <a href="/brussels/nl/" hreflang="nl" lang="nl">Nederlandse versie</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Amsterdam Churches <em>and Data</em>','Brussels Churches <em>and Data</em>')
rep(' · Amsterdam and Weesp · a sourced directory with stated gaps · 22 December 2026',' · Brussels-Capital Region · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/amsterdam/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">Nederlands</a>','<a class="uxcopy langsw" id="langsw" href="/brussels/fr/" hreflang="fr" lang="fr" title="Version française (same view)">FR</a><a class="uxcopy langsw" id="langsw2" href="/brussels/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">NL</a>')
rep('from OpenStreetMap only. Many churches, above all migrant churches in Zuidoost, Nieuw-West and Noord, meet in rented halls, schools and offices under another name. Few dots in an area means "not collected", not "no church". Statistics Netherlands (CBS) publishes no religion figures by district, so none are shown.',
    'from OpenStreetMap only. Many churches, above all African, Latin American and other migrant churches, meet in rented halls, shops and office floors under another name. Few dots in an area means "not collected", not "no church". Belgium has collected no religion figures in its census since 1846, so none are shown.')
rep('<label class="lbl" for="fb">City part (stadsdeel)</label>','<label class="lbl" for="fb">Commune</label>')
rep('<option value="area">District centre (no public address)</option>','<option value="area">Neighbourhood centre (no public address)</option>')
rep('<option value="b">Sort: city part</option><option value="nt">Sort: district</option>','<option value="b">Sort: commune</option><option value="nt">Sort: neighbourhood</option>')
rep('On each row: the church, its family and district, and the evidence for it (a church list, or OpenStreetMap only).','On each row: the church, its family and neighbourhood, and the evidence for it (a church list, or OpenStreetMap only).')
rep('<h2>Amsterdam data: colour the districts</h2>','<h2>Brussels data: colour the neighbourhoods</h2>')
rep('Colour the 110 districts (wijken) by',f'Colour the {NU} neighbourhoods by')
rep('<option value="nta">110 districts (wijken)</option><option value="bor">9 city parts (stadsdelen), residents-weighted</option>',f'<option value="nta">{NU} neighbourhoods (Monitoring des Quartiers)</option><option value="bor">19 communes, residents-weighted</option>')
rep('growth); CBS publishes no religion figures by district, so the London “not Christian” part is left out.','growth); Belgium publishes no religion figures, so the London “not Christian” part is left out.')
rep('<input type="checkbox" id="xbor" checked> City part outlines','<input type="checkbox" id="xbor" checked> Commune outlines')
rep('<input type="checkbox" id="xlab" checked> City part names (when zoomed in)','<input type="checkbox" id="xlab" checked> Commune names (when zoomed in)')
rep('aria-label="Map of Amsterdam districts and churches"','aria-label="Map of Brussels neighbourhoods and churches"')
rep("const OTHER='/amsterdam/nl/',OTHERL='Nederlandse versie',DL='data/';","const OTHER='/brussels/fr/',OTHERL='Version française',OTHER2='/brussels/nl/',OTHERL2='Nederlandse versie',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' neighbourhoods with 2,000 or more residents, then averaged: need (residents aged 15–64 not in work), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Belgium publishes no religion figures, so there is no “not Christian” part. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed in 100 m squares, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, residents on 1 January 2026. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (1 January 2026, estimate)','','Statbel total for the region on 1 January 2026 (1,255,834), shared out to neighbourhoods with the WorldPop 2025 100 m population grid. An estimate: Statbel’s own neighbourhood figures could not be downloaded for this version','People'],
 u15:['Aged under 15','%','Census 2021, Eurostat 1 km grid, carried to neighbourhoods through the 100 m residents','People'],o65:['Aged 65 or over','%','Census 2021, Eurostat 1 km grid, carried to neighbourhoods through the 100 m residents','People'],
 etr:['Born outside Belgium','%','Census 2021, Eurostat 1 km grid. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 pov:['Born outside the European Union','%','Census 2021, Eurostat 1 km grid. Not a measure of religion or of need','People'],
 arr:['Moved to Belgium from abroad in the past year','%','Census 2021, Eurostat 1 km grid: residents whose usual home one year earlier was outside Belgium','People'],
 sa:['Residents aged 15–64 not in work','%','Census 2021, Eurostat 1 km grid: 100 minus people in work as a share of residents aged 15–64. It counts students, carers and the retired as well as the unemployed','Need'],
 chg:['Residents, average change per year','%','2011–2021, from the census 1 km grids (GEOSTAT 2011 and Census 2021), carried to neighbourhoods through the 100 m residents. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','pov','arr','chg'])")
rep("const SGB=[[52.285,4.75],[52.43,5.07]];","const SGB=[[50.765,4.25],[50.915,4.48]];")
rep("maxBounds:[[52.15,4.45],[52.56,5.35]],minZoom:10","maxBounds:[[50.62,4.0],[51.06,4.75]],minZoom:10")
rep("map.attributionControl.addAttribution('Data: CBS (Statistics Netherlands), Kadaster/PDOK, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Statbel, IBSA/perspective.brussels (neighbourhoods), Eurostat (census grids), WorldPop, CACPE, Catholic Church in Brussels, © OpenStreetMap contributors (ODbL)');")
rep("address:'at the address given by its church list or website, geocoded with the Dutch address register (BAG, PDOK Locatieserver). It may be an office or a shared hall rather than a church building.',area:'at the centre of its district, because no public meeting address was found.'",
    "address:'at the point given by its church list (the CACPE register or the Catholic Church in Brussels). It may be an office floor or a shared hall rather than a church building.',area:'at the centre of its neighbourhood, because the register gives only a postal address, which is not shown.'")
rep("area:'district centre (no public address)',none:'not placed'},TITLE='Amsterdam Churches and Data';","area:'neighbourhood centre (no public address)',none:'not placed'},TITLE='Brussels Churches and Data';")
rep("'churchmaps.org/amsterdam · data '","'churchmaps.org/brussels · data '")
rep("a.download='amsterdam_church_map.png'","a.download='brussels_church_map.png'")
rep("+' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' city parts</button>","+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' communes</button>")
rep("(a[3]=='c'?' (city part average: not published for this district)':a[3]=='g'?' (Amsterdam figure: not published for this district)':a[3]=='n'?' (new district: almost no residents in 2019)':'')","''")
rep("<dl><dt>Church list</dt><dd>'+esc(c.dn||'not found under this name in the church lists read for this map')+'</dd>","<dl><dt>Church list</dt><dd>'+esc(c.dn||'not found under this name in the church lists read for this map')+'</dd>'+(c.net?'<dt>Network or church body</dt><dd>'+esc(c.net)+'</dd>':'')+'")
rep("'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>'","'<br><small>'+esc(c.lb)+'.</small></dd>'")
rep("encodeURIComponent('Amsterdam')","encodeURIComponent('Brussels')")
rep("'<div class=\"ednote\">Attendance and finances are not shown. Dutch churches publish them only in their own yearly charity (ANBI) reports, and this map does not estimate them.</div>'","'<div class=\"ednote\">Attendance and finances are not shown. Belgian church bodies do not publish them for each place of worship, and this map does not estimate them.</div>'")
rep("<div class=\"tag\">District (wijk) · '+esc(n.b)+(n.b=='Weesp'?'':' · Amsterdam')+'</div>","<div class=\"tag\">Neighbourhood · '+esc(n.b)+' · Brussels</div>")
rep("'<dl><dt>Residents, 1 January 2024</dt>","'<dl><dt>Residents, 1 January 2026 (estimate)</dt>")
rep("ntaRows(n,['chg','u15','o65','etr','sa','pov'","ntaRows(n,['chg','u15','o65','etr','pov','arr','sa'")
rep("""'<div class="ednote">CBS publishes no religion figures by district, so this map shows no share of Christians.</div>'""","""'<div class="ednote">Belgium publishes no religion figures, so this map shows no share of Christians.</div>'""")
rep("['b','City part'],['nt','District']","['b','Commune'],['nt','Neighbourhood']")
rep("const h=['name','family','church_list','tradition','address','postcode','city_part','district','district_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','church_list','tradition','address','postcode','commune','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']")
rep("a.download='amsterdam_churches.csv'","a.download='brussels_churches.csv'")
rep("['#fb','City part']","['#fb','Commune']")
rep("(S.unit=='bor'?'City parts: ':'Districts: ')","(S.unit=='bor'?'Communes: ':'Neighbourhoods: ')")
rep("'City part figures are residents-weighted means of thei","'Commune figures are residents-weighted means of thei")
rep("'Eight equal groups of districts.'","'Eight equal groups of neighbourhoods.'")
rep("{const a=document.getElementById('langsw');if(a){const u=()=>{a.href=OTHER+location.hash};u();addEventListener('hashchange',u);a.addEventListener('click',u)}}","[['langsw',OTHER],['langsw2',OTHER2]].forEach(([id,o])=>{const a=document.getElementById(id);if(a){const u=()=>{a.href=o+location.hash};u();addEventListener('hashchange',u);a.addEventListener('click',u)}});")
rep("Not ranked: fewer than 1,000 residents.","Not ranked: fewer than 2,000 residents.")
FA=open('/tmp/bx/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
src=src.replace('<script src="/vendor/track.js" data-map="Amsterdam"></script>','<script src="/vendor/track.js" data-map="Brussels"></script>')
for w in ['Amsterdam','amsterdam','Weesp','CBS','PDOK','Netherlands','Dutch','stadsde','wijk','district','District','city part','City part','€']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-80):m.start()+60]));break
open('/tmp/bx/site/en.html','w').write(src)
print('ok',len(src))
