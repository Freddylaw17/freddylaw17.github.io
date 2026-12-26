# Build buenos-aires/index.html (English) from the live Madrid English page. Every change is an exact match, so a template change stops the script.
import json,sys,re
SITE='/home/user/site'
D=json.load(open('/tmp/ba/out/D.json'))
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
U='https://churchmaps.org/buenos-aires/'
DESC=f"Free map of {N:,} churches in Greater Buenos Aires by census tract, with Census 2022 residents, household deprivation, growth and walking access."
DESCL=f"Free map of {N:,} mainstream Christian churches in Greater Buenos Aires (the City of Buenos Aires and 24 partidos, {NU:,} census tracts) for churches, parishes, mission groups and researchers planning where to serve. Catholic parish churches from GCatholic.org and the national register, evangelical, Protestant and Orthodox churches from OpenStreetMap and Overture Maps, with Census 2022 residents, household deprivation, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N:,} churches in Greater Buenos Aires, by census tract'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"Buenos Aires Churches and Data","url":U,"description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"Greater Buenos Aires (Ciudad Autónoma de Buenos Aires and 24 partidos), Argentina"},"temporalCoverage":"2010/2026"}]}
i=src.index('<head>');j=src.index('<style>')
src=src[:i]+f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="alternate" hreflang="en" href="{U}"><link rel="alternate" hreflang="es" href="{U}es/"><link rel="alternate" hreflang="x-default" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Buenos Aires church map: {N:,} churches by census tract | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/buenos-aires.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Buenos Aires Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in Greater Buenos Aires, Argentina: the City of Buenos Aires and the 24 partidos around it. {ND:,} are Catholic parish churches, cathedrals and shrines in the GCatholic.org lists or the national register of Catholic parishes, and {NS:,} are evangelical, Protestant, Orthodox and other churches from OpenStreetMap and Overture Maps, across {NU:,} census tracts in {NB} partidos and comunas. Area colours show residents (Census 2022), household deprivation, growth since 2010, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/buenos-aires/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Madrid Churches <em>and Data</em>','Buenos Aires Churches <em>and Data</em>')
rep(' · City of Madrid · a sourced directory with stated gaps · 23 December 2026',' · Greater Buenos Aires · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/buenos-aires/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>')
rep('<span id="nd"></span> listed by the Archdiocese of Madrid or the government register of religious entities and <span id="ns"></span> from OpenStreetMap only. Many evangelical churches, above all Latin American, African and Romanian congregations, meet in rented shop and industrial units under another name. Few dots in an area means "not collected", not "no church". Spain\u2019s census asks no question on religion, so no religion figures are shown.',
    '<span id="nd"></span> in a Catholic parish list and <span id="ns"></span> from open maps only. Many evangelical churches meet in shop fronts, garages and rented halls that no open list places, and Catholic chapels are not counted. Few dots in an area means "not collected", not "no church". Argentina\u2019s census asks no question on religion, so no religion figures are shown.')
rep('<option value="d">Listed by the Archdiocese or the register</option>','<option value="d">In a Catholic parish list</option>')
rep('<option value="area">Neighbourhood centre (address withheld)</option>','<option value="area">Census tract centre (address withheld)</option>')
rep('<option value="address">At its parish or registered address</option>','<option value="address">At its online map listing</option>')
rep('<option value="b">Sort: district</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: partido or comuna</option><option value="nt">Sort: census tract</option>')
rep('On each row: the church, its family and neighbourhood, and the evidence for it (the Archdiocese, the register, or OpenStreetMap only).','On each row: the church, its family and census tract, and the evidence for it (a Catholic parish list, or open maps only).')
rep('<label class="lbl" for="fb">District (distrito)</label>','<label class="lbl" for="fb">Partido or comuna</label>')
rep('<h2>Madrid data: colour the neighbourhoods</h2>','<h2>Buenos Aires data: colour the census tracts</h2>')
rep(f'Colour the 131 neighbourhoods (barrios) by',f'Colour the {NU:,} census tracts (fracciones) by')
rep('<option value="nta">131 neighbourhoods (barrios)</option><option value="bor">21 districts (distritos), residents-weighted</option>',f'<option value="nta">{NU:,} census tracts (fracciones)</option><option value="bor">{NB} partidos and comunas, residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Spain\u2019s census publishes no religion figures, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Argentina\u2019s census asks no question on religion, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Partido and comuna outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Partido and comuna names (when zoomed in)</label>')
rep('Metro, Metro Ligero and Cercanías lines','Subte, Premetro and suburban train lines')
rep('aria-label="Map of Madrid neighbourhoods and churches"','aria-label="Map of Greater Buenos Aires census tracts and churches"')
rep("const OTHER='/madrid/es/',OTHERL='Versión en español',DL='data/';","const OTHER='/buenos-aires/es/',OTHERL='Versión en español',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' census tracts with 1,000 or more residents, then averaged: need (households with material deprivation, IPMH), residents per church within a 15-minute walk, and growth (population change 2010–2022 of the partido or comuna). Higher = a larger gap. Argentina’s census asks no question on religion, so there is no “not Christian” part. Tap a tract for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed at the middle of their census radio, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the census tract, residents at the 2022 census. The list is incomplete (Catholic chapels are not counted): read it with the walk measures','Churches and access'],
 pop:['Residents (Census 2022)','','INDEC, Census 2022: people in private homes by census radio, added up to census tracts and scaled to the total population of each partido and comuna','People'],
 u15:['Aged under 15','%','INDEC, Census 2022, people in private homes by census radio','People'],o65:['Aged 65 or over','%','INDEC, Census 2022, people in private homes by census radio','People'],
 etr:['Aged 80 or over','%','INDEC, Census 2022, people in private homes by census radio. Shown to help churches see where very old people live; not part of the index','People'],
 sa:['Households with material deprivation (IPMH)','%','INDEC index of material deprivation of households (IPMH), Census 2022: households lacking basic goods or a sound home, by census radio weighted by residents','Need'],
 pov:['Households with convergent deprivation (IPMH)','%','Households with both current and patrimonial deprivation (the deepest group of the IPMH), INDEC Census 2022. Shown to describe the tracts; not part of the index','Need'],
 chg:['Population change 2010–2022 (partido or comuna)','%','INDEC, Census 2010 and 2022, total population of the partido or comuna. The census tracts were redrawn in 2022, so every tract shows the change of its whole partido or comuna','Growth']};
"""+src[j:]
rep("k=='med'?'€'+N0.format(Math.round(v/10)*10):","")
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg','med'])")
rep("const SGB=[[40.33,-3.84],[40.53,-3.56]];","const SGB=[[-34.95,-58.80],[-34.40,-58.20]];")
rep("maxBounds:[[40.15,-4.15],[40.80,-3.25]],minZoom:10","maxBounds:[[-35.40,-59.30],[-34.00,-57.80]],minZoom:9")
rep("map.attributionControl.addAttribution('Data: Ayuntamiento de Madrid, INE, IGN CartoCiudad, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: INDEC (Census 2022), GCatholic.org, Secretaría de Culto, Overture Maps, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its parish or registered address, geocoded with CartoCiudad (IGN). A registered address may be an office or a rented unit rather than a church building.',area:'at the centre of its neighbourhood, because its registered address looks like a flat in a residential building and is not shown.',none:'not placed on the map: its registered address could not be found.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.',address:'at the point of its online map listing (Overture Maps) or at its registered parish address. It may be an office or a rented hall rather than a church building.',area:'at the middle of its census tract, because its listed address looks like a flat in a residential building and is not shown.',none:'not placed on the map.'};")
rep("const PLN={building:'church building',address:'parish or registered address',area:'neighbourhood centre (address withheld)',none:'not placed'},TITLE='Madrid Churches and Data';","const PLN={building:'church building',address:'online map listing',area:'census tract centre (address withheld)',none:'not placed'},TITLE='Buenos Aires Churches and Data';")
rep("'churchmaps.org/madrid · data '","'churchmaps.org/buenos-aires · data '")
rep("a.download='madrid_church_map.png'","a.download='buenos_aires_church_map.png'")
rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' tracts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' partidos and comunas</button>")
rep("(a[3]=='c'?' (district average: not published for this neighbourhood)':'')","(a[3]=='c'?' (whole partido or comuna)':'')")
rep("esc(c.dn||'not found under this name in the Archdiocese directory or the register')","esc(c.dn||'open maps only')")
rep("(c.p=='area'?'not shown: the registered address looks like a home':'not given in the records')","(c.p=='area'?'not shown: the listed address looks like a home':'not shown on this map; see the church\u2019s own website')")
rep("""'not found under this name in the Archdiocese directory or the register. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders, convents or chapels rather than parishes':'. It may belong to a listed church under another name, or have moved or closed')""","""'not in a Catholic parish list. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship'+(c.g=='C'?'; most are Catholic churches that are not parish seats (religious orders, colleges, chaplaincies)':'. It may have moved or closed')""")
rep("encodeURIComponent('Madrid')","encodeURIComponent('Buenos Aires')")
rep("(c.fed?'<div class=\"ednote\">Federation: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Spanish churches do not publish them in an open register, and this map does not estimate them.</div>'","(c.fed?'<div class=\"ednote\">Diocese: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Argentine churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("Neighbourhood (barrio) · '+esc(n.b)+' · Madrid</div>","Census tract (fracción) · '+esc(n.b)+' · Greater Buenos Aires</div>")
rep("'<dl><dt>Residents, 1 January 2026</dt>","'<dl><dt>Residents, Census 2022</dt>")
rep("""'<div class="ednote">Spain\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""","""'<div class="ednote">Argentina\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""")
rep("['b','District'],['nt','Neighbourhood']","['b','Partido or comuna'],['nt','Census tract']")
rep("c.ti=='d'?'Archdiocese or register':'OpenStreetMap only'","c.ti=='d'?'Catholic parish list':'Open maps only'",2)
rep("['#fb','District']","['#fb','Partido or comuna']")
rep("(S.unit=='bor'?'Districts: ':'Neighbourhoods: ')","(S.unit=='bor'?'Partidos and comunas: ':'Census tracts: ')")
rep("'District figures are residents-weighted means of thei","'Partido and comuna figures are residents-weighted means of thei")
rep("'Eight equal groups of neighbourhoods.'","'Eight equal groups of census tracts.'")
rep("(c.ti=='d'?'Listed':'OpenStreetMap')","(c.ti=='d'?'Listed':'Open maps')")
rep("a.download='madrid_churches.csv'","a.download='buenos_aires_churches.csv'")
rep("const h=['name','family','listed_by','tradition','address','postcode','district','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','sources','tradition','address','postcode','partido_or_comuna','census_tract','census_tract_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/ba/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Madrid"></script>','<script src="/vendor/track.js" data-map="Buenos Aires"></script>')
# generated SEO block from madrid: drop (seo_pages regenerates for lisbon)
for w in ['Madrid','madrid','Archdiocese','CartoCiudad','Spain','FEREDE','Vallecas','distrito','neighbourhood','Lisbon','Portug']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-100):m.start()+60]));break
open('/tmp/ba/site/en.html','w').write(src)
print('ok',len(src))
