# Build lisbon/index.html (English) from the live Madrid English page. Every change is an exact match, so a template change stops the script.
import json,sys,re
SITE='/home/user/freddylaw17.github.io'
D=json.load(open('/tmp/lx/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NB=len(D['boro'])
src=open(SITE+'/madrid/index.html').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
U='https://churchmaps.org/lisbon/'
DESC=f"Free map of {N} churches in the Lisbon Metropolitan Area, Portugal, by parish, with census 2021 schooling, new building and walking access."
DESCL=f"Free map of {N} mainstream Christian churches in the Lisbon Metropolitan Area (18 municipalities, {NU} parishes) for churches, parishes, mission groups and researchers planning where to serve. Catholic parish churches from GCatholic.org, Protestant, Orthodox and other churches from OpenStreetMap and Overture Maps, with Census 2021 residents, schooling, new building, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Lisbon and its metropolitan area, by parish'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"Lisbon Churches and Data","url":U,"description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"Lisbon Metropolitan Area (Área Metropolitana de Lisboa), Portugal"},"temporalCoverage":"2021/2026"}]}
i=src.index('<head>');j=src.index('<style>')
src=src[:i]+f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="alternate" hreflang="en" href="{U}"><link rel="alternate" hreflang="pt" href="{U}pt/"><link rel="alternate" hreflang="x-default" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Lisbon church map: {N} churches by parish | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/lisbon.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Lisbon Churches and Data</h1><p>A free, open map of {N} churches with a public source in the Lisbon Metropolitan Area, Portugal. {ND} are Catholic parish churches, cathedrals and shrines listed for the Patriarchate of Lisbon and the Diocese of Setúbal, and {NS} are Protestant, Orthodox and other Catholic churches from OpenStreetMap and Overture Maps, across {NU} parishes (freguesias) in {NB} municipalities. Area colours show residents, schooling, new building, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/lisbon/pt/" hreflang="pt" lang="pt">Versão em português</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Madrid Churches <em>and Data</em>','Lisbon Churches <em>and Data</em>')
rep(' · City of Madrid · a sourced directory with stated gaps · 23 December 2026',' · Lisbon Metropolitan Area · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/lisbon/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>')
rep('<span id="nd"></span> listed by the Archdiocese of Madrid or the government register of religious entities and <span id="ns"></span> from OpenStreetMap only. Many evangelical churches, above all Latin American, African and Romanian congregations, meet in rented shop and industrial units under another name. Few dots in an area means "not collected", not "no church". Spain\u2019s census asks no question on religion, so no religion figures are shown.',
    '<span id="nd"></span> in the Catholic parish list and <span id="ns"></span> from open maps only. Many evangelical churches, above all Brazilian, African and Roma (Cigano) congregations, meet in rented shop units and halls under another name, and Catholic chapels are not counted. Few dots in an area means "not collected", not "no church".')
rep('<option value="d">Listed by the Archdiocese or the register</option>','<option value="d">In the Catholic parish list</option>')
rep('<option value="area">Neighbourhood centre (address withheld)</option>','<option value="area">Parish centre (address withheld)</option>')
rep('<option value="address">At its parish or registered address</option>','<option value="address">At its online map listing</option>')
rep('<option value="b">Sort: district</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: municipality</option><option value="nt">Sort: parish</option>')
rep('On each row: the church, its family and neighbourhood, and the evidence for it (the Archdiocese, the register, or OpenStreetMap only).','On each row: the church, its family and parish, and the evidence for it (the Catholic parish list, or open maps only).')
rep('<label class="lbl" for="fb">District (distrito)</label>','<label class="lbl" for="fb">Municipality (concelho)</label>')
rep('<h2>Madrid data: colour the neighbourhoods</h2>','<h2>Lisbon data: colour the parishes</h2>')
rep(f'Colour the 131 neighbourhoods (barrios) by',f'Colour the {NU} parishes (freguesias) by')
rep('<option value="nta">131 neighbourhoods (barrios)</option><option value="bor">21 districts (distritos), residents-weighted</option>',f'<option value="nta">{NU} parishes (freguesias)</option><option value="bor">{NB} municipalities (concelhos), residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Spain\u2019s census publishes no religion figures, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, new building); the census religion tables by parish could not be read for this version, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Municipality outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)</label>')
rep('Metro, Metro Ligero and Cercanías lines','Metro, tram and suburban train lines')
rep('aria-label="Map of Madrid neighbourhoods and churches"','aria-label="Map of Lisbon area parishes and churches"')
rep("const OTHER='/madrid/es/',OTHERL='Versión en español',DL='data/';","const OTHER='/lisbon/pt/',OTHERL='Versão em português',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' parishes with 1,000 or more residents, then averaged: need (residents aged 15 or over without completed secondary education), residents per church within a 15-minute walk, and new building (2011–2021). Higher = a larger gap. The census religion tables by parish could not be read for this version, so there is no “not Christian” part. Tap a parish for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed at the middle of their census block, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the parish, residents at the 2021 census. The list is incomplete (Catholic chapels are not counted): read it with the walk measures','Churches and access'],
 pop:['Residents (Census 2021)','','Statistics Portugal (INE), Census 2021, small statistical areas (BGRI 2021) added up to parishes','People'],
 u15:['Aged under 15','%','INE, Census 2021 (BGRI 2021)','People'],o65:['Aged 65 or over','%','INE, Census 2021 (BGRI 2021)','People'],
 etr:['Homes rented','%','Homes lived in as the main residence that are rented, INE Census 2021 (BGRI 2021). Shown to help churches see where people move often; not a measure of religion','People'],
 sa:['Residents aged 15 or over without completed secondary education','%','INE, Census 2021 (BGRI 2021): residents aged 15 or over minus those with completed secondary, post-secondary or higher education','Need'],
 pov:['Buildings needing repair','%','Buildings with some need of repair, of all buildings, INE Census 2021 (BGRI 2021)','Need'],
 med:['Residents aged 15 or over with higher education','%','INE, Census 2021 (BGRI 2021)','Need'],
 chg:['Buildings built 2011–2021','%','Share of buildings built 2011–2021, INE Census 2021 (BGRI 2021). The best small-area sign of new suburbs in the census','Growth']};
"""+src[j:]
rep("k=='med'?'€'+N0.format(Math.round(v/10)*10):","")
rep("k=='chg'?(v>0?'+':'')+N1.format(v)+'%':","")
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg','med'])")
rep("const SGB=[[40.33,-3.84],[40.53,-3.56]];","const SGB=[[38.42,-9.50],[39.07,-8.50]];")
rep("maxBounds:[[40.15,-4.15],[40.80,-3.25]],minZoom:10","maxBounds:[[38.15,-9.95],[39.35,-8.10]],minZoom:9")
rep("map.attributionControl.addAttribution('Data: Ayuntamiento de Madrid, INE, IGN CartoCiudad, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: INE (Census 2021), GCatholic.org, Overture Maps, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its parish or registered address, geocoded with CartoCiudad (IGN). A registered address may be an office or a rented unit rather than a church building.',area:'at the centre of its neighbourhood, because its registered address looks like a flat in a residential building and is not shown.',none:'not placed on the map: its registered address could not be found.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.',address:'at the point of its online map listing (Overture Maps). It may be an office or a rented hall rather than a church building.',area:'at the middle of its parish, because its listed address looks like a flat in a residential building and is not shown.',none:'not placed on the map.'};")
rep("const PLN={building:'church building',address:'parish or registered address',area:'neighbourhood centre (address withheld)',none:'not placed'},TITLE='Madrid Churches and Data';","const PLN={building:'church building',address:'online map listing',area:'parish centre (address withheld)',none:'not placed'},TITLE='Lisbon Churches and Data';")
rep("'churchmaps.org/madrid · data '","'churchmaps.org/lisbon · data '")
rep("a.download='madrid_church_map.png'","a.download='lisbon_church_map.png'")
rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' parishes</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' municipalities</button>")
rep("(a[3]=='c'?' (district average: not published for this neighbourhood)':'')","''")
rep("esc(c.dn||'not found under this name in the Archdiocese directory or the register')","esc(c.dn||'open maps only')")
rep("(c.p=='area'?'not shown: the registered address looks like a home':'not given in the records')","(c.p=='area'?'not shown: the listed address looks like a home':'not shown on this map; see the church\u2019s own website')")
rep("""'not found under this name in the Archdiocese directory or the register. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders, convents or chapels rather than parishes':'. It may belong to a listed church under another name, or have moved or closed')""","""'not in the Catholic parish list. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship'+(c.g=='C'?'; most are Catholic churches that are not parish seats (religious orders, chaplaincies, Misericórdia churches)':'. It may have moved or closed')""")
rep("encodeURIComponent('Madrid')","encodeURIComponent('Lisbon')")
rep("(c.fed?'<div class=\"ednote\">Federation: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Spanish churches do not publish them in an open register, and this map does not estimate them.</div>'","(c.fed?'<div class=\"ednote\">Parish and diocese: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Portuguese churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("Neighbourhood (barrio) · '+esc(n.b)+' · Madrid</div>","Parish (freguesia) · '+esc(n.b)+' municipality · Lisbon Metropolitan Area</div>")
rep("'<dl><dt>Residents, 1 January 2026</dt>","'<dl><dt>Residents, Census 2021</dt>")
rep("""'<div class="ednote">Spain\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""","""'<div class="ednote">The 2021 census religion figures by parish are not on this version of the map.</div>'""")
rep("['b','District'],['nt','Neighbourhood']","['b','Municipality'],['nt','Parish']")
rep("c.ti=='d'?'Archdiocese or register':'OpenStreetMap only'","c.ti=='d'?'Catholic parish list':'Open maps only'",2)
rep("['#fb','District']","['#fb','Municipality']")
rep("(S.unit=='bor'?'Districts: ':'Neighbourhoods: ')","(S.unit=='bor'?'Municipalities: ':'Parishes: ')")
rep("'District figures are residents-weighted means of thei","'Municipality figures are residents-weighted means of thei")
rep("'Eight equal groups of neighbourhoods.'","'Eight equal groups of parishes.'")
rep("(c.ti=='d'?'Listed':'OpenStreetMap')","(c.ti=='d'?'Listed':'Open maps')")
rep("a.download='madrid_churches.csv'","a.download='lisbon_churches.csv'")
rep("const h=['name','family','listed_by','tradition','address','postcode','district','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','sources','tradition','address','postcode','municipality','parish','parish_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/lx/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Madrid"></script>','<script src="/vendor/track.js" data-map="Lisbon"></script>')
# generated SEO block from madrid: drop (seo_pages regenerates for lisbon)
for w in ['Madrid','madrid','barrio','Archdiocese','register','CartoCiudad','Spain','Spanish','FEREDE','Vallecas','distrito','Español','neighbourhood']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-100):m.start()+60]));break
open('/tmp/lx/site/en.html','w').write(src)
print('ok',len(src))
