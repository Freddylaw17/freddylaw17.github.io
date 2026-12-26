# Build accra/index.html (English only) from the live Kampala English page. Every change is an exact match, so a template change stops the script.
import json,sys,re
SITE='/home/user/site'
D=json.load(open('/tmp/acc/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NB=len(D['boro'])
src=open(SITE+'/kampala/index.html').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
U='https://churchmaps.org/accra/'
DESC=f"Free map of {N:,} churches in Greater Accra, Ghana, with 2021 census religion and poverty by district and walking access to churches."
DESCL=f"Free map of {N:,} mainstream Christian churches in the Greater Accra Region, Ghana ({NB} districts, {NU} areas) for churches, denominations, mission groups and researchers planning where to serve. Church of Pentecost, Presbyterian, Methodist, Catholic, Anglican, charismatic, Adventist and other churches from OpenStreetMap and Overture Maps, with 2021 census religion and poverty, 2025 residents, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N:,} churches in Greater Accra'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"Accra Churches and Data","url":U,"description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"Greater Accra Region, Ghana"},"temporalCoverage":"2021/2026"}]}
i=src.index('<head>');j=src.index('<style>')
src=src[:i]+f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Accra church map: {N:,} churches in Greater Accra | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/accra.png"><meta property="og:locale" content="en_GH">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Accra Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in the Greater Accra Region, Ghana. {ND} are mapped as church buildings on OpenStreetMap and {NS:,} come from online map listings (Overture Maps): Church of Pentecost and other Pentecostal churches, Presbyterian, Methodist, Catholic, Anglican, charismatic, Adventist, Baptist, African independent and other churches, across {NU} areas in {NB} districts. Area colours show 2025 residents, the 2021 census share of residents who are not Christian, multidimensional poverty, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/lagos/">Lagos church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Kampala Churches <em>and Data</em>','Accra Churches <em>and Data</em>')
rep(' · Kampala Capital City · a sourced directory with stated gaps · 23 December 2026',' · Greater Accra Region · a sourced directory with stated gaps · 23 December 2026')
rep('Thousands of Kampala congregations meet in rented halls, schools, tents and shop units that no open list names.','Thousands of Accra congregations meet in classrooms, canopies, unfinished buildings and rented halls that no open list names.')
rep('<option value="area">Parish centre (address withheld)</option>','<option value="area">Area centre (address withheld)</option>')
rep('<option value="b">Sort: division</option><option value="nt">Sort: parish</option>','<option value="b">Sort: district</option><option value="nt">Sort: area</option>')
rep('On each row: the church, its family and parish,','On each row: the church, its family and area,')
rep('<label class="lbl" for="fb">Division</label>','<label class="lbl" for="fb">District</label>')
rep('<h2>Kampala data: colour the parishes</h2>','<h2>Accra data: colour the areas</h2>')
rep('Colour the 96 parishes by',f'Colour the {NU} areas by')
rep('<option value="nta">96 parishes</option><option value="bor">5 divisions, residents-weighted</option>',f'<option value="nta">{NU} areas</option><option value="bor">{NB} districts, residents-weighted</option>')
i=src.index('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, young adults not in work or study)');j=src.index('left out.',i)+len('left out.')
src=src[:i]+'The Church Presence Gap Index follows the London map with three parts of equal weight (need, not Christian, residents per church within a 15-minute walk); Ghana’s 2021 census publishes religion and poverty only by district, so those two parts are the same across a district.'+src[j:]
rep('<label class="chk"><input type="checkbox" id="xbor" checked> Division outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> Division names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>')
rep('aria-label="Map of Kampala parishes and churches"','aria-label="Map of Greater Accra areas and churches"')
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' built-up areas (1,000 or more residents and 1,000 or more per km²), then averaged: need (multidimensional poverty of the district), the share of the district’s residents who are not Christian (2021 census), and residents per church within a 15-minute walk. Higher = a larger gap. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on the WorldPop 100 m grid, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, residents in 2025 (estimate). The list is far from complete: read it with the walk measures','Churches and access'],
 nc:['Not Christian, % of residents (district)','%','Ghana Statistical Service, 2021 census: residents of the district who are Muslim, follow a traditional or other religion, or have none. The same for every area of a district. A part of the index','Religion'],
 pent:['Pentecostal or charismatic, % of residents (district)','%','Ghana Statistical Service, 2021 census, by district. Shown to describe the districts; not part of the index','Religion'],
 pop:['Residents (2025 estimate)','','Ghana Statistical Service 2021 census district totals, grown to 2025 with WorldPop and shared among areas by the WorldPop 2025 100 m grid','People'],
 etr:['Residents per km²','','Residents (2025 estimate) divided by the land area. Shown to describe the areas; not part of the index','People'],
 chg:['Population change 2015–2025, %','%','WorldPop 100 m grid, 2015 and 2025 (modelled). Shown to describe the areas; not part of the index','People'],
 mpi:['Multidimensionally poor, % of residents (district)','%','Ghana Statistical Service, 2021 census, multidimensional poverty incidence (H) of the district: people deprived in a third or more of the weighted indicators of health, education and living standards. The need part of the index','Need'],
 u15:['Children under 15, % of residents (district)','%','Ghana Statistical Service, 2021 census, by district. Shown to describe the districts; not part of the index','People']};
"""+src[j:]
rep("const PCT=new Set(['beyond','sa','neet','u18'])","const PCT=new Set(['beyond','nc','pent','mpi','u15'])")
rep("const SGB=[[0.235,32.52],[0.405,32.67]];","const SGB=[[5.52,-0.36],[5.72,0.02]];")
rep("maxBounds:[[0.0,32.3],[0.65,32.9]],minZoom:11","maxBounds:[[5.25,-0.8],[6.35,0.95]],minZoom:9")
rep("map.attributionControl.addAttribution('Data: UBOS (Census 2024), WorldPop, Overture Maps, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Ghana Statistical Service (Census 2021), WorldPop, Overture Maps, © OpenStreetMap contributors (ODbL)');")
rep("area:'at the middle of its parish, because","area:'at the middle of its area, because")
rep("sits on a city or division centre point shared","sits on a city or town centre point shared")
rep("It counts in the total but not in parish figures or walking access.","It counts in the total but not in area figures or walking access.")
rep("area:'parish centre (address withheld)',none:'not placed'},TITLE='Kampala Churches and Data';","area:'area centre (address withheld)',none:'not placed'},TITLE='Accra Churches and Data';")
rep("['#fb','Division']","['#fb','District']")
rep("(S.unit=='bor'?'Divisions: ':'Parishes: ')","(S.unit=='bor'?'Districts: ':'Areas: ')")
rep("'churchmaps.org/kampala · data '","'churchmaps.org/accra · data '")
rep("a.download='kampala_church_map.png'","a.download='accra_church_map.png'")
rep("+' parishes</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' divisions</button>","+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
rep("'Eight equal groups of parishes.':'Division figures are residents-weighted mean","'Eight equal groups of areas.':'District figures are residents-weighted mean")
rep("function ntaRows(n,ks){return (ks||['sa','pov','beyond','ppc'])","function ntaRows(n,ks){return (ks||['mpi','nc','beyond','ppc'])")
rep("encodeURIComponent('Kampala')","encodeURIComponent('Accra')")
rep("Attendance and finances are not shown. Ugandan churches do not publish them in an open register","Attendance and finances are not shown. Ghanaian churches do not publish them in an open register")
rep("<div class=\"tag\">Parish · '+esc(n.b)+' Division · Kampala Capital City</div>","<div class=\"tag\">Area · '+esc(n.b)+' · Greater Accra Region</div>")
rep("'<dl><dt>Residents, Census 2024 (parish estimate)</dt>","'<dl><dt>Residents, 2025 (estimate)</dt>")
rep("ntaRows(n,['etr','sa','neet','u18'])","ntaRows(n,['etr','chg','mpi','nc','pent','u15'])")
i=src.index("'<div class=\"ednote\">'+(n.est?'No 2024 census parish");j=src.index("</div>'",i)+len("</div>'")
src=src[:i]+"""'<div class="ednote">'+(n.rest?'The pieces of the district’s hexagons where fewer than 1,000 people live, joined together. ':'An H3 hexagon of about 5 km² clipped to the district, named after the '+(n.near?'nearest OpenStreetMap place (none lies inside it)':'OpenStreetMap place nearest its middle')+(n.also?'; it also holds '+esc(n.also):'')+'. ')+'Religion, poverty and children are 2021 census figures for the whole of '+esc(n.b)+' district: Ghana does not publish them for smaller areas.</div>'"""+src[j:]
rep("['b','Division'],['nt','Parish']","['b','District'],['nt','Area']")
rep("a.download='kampala_churches.csv'","a.download='accra_churches.csv'")
rep("'tradition','address','postcode','division','parish','parish_code',","'tradition','address','postcode','district','area','area_code',")
FA=open('/tmp/acc/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Kampala"></script>','<script src="/vendor/track.js" data-map="Accra"></script>')
for w in ['Kampala','kampala','Uganda','Luganda','UBOS','2024','parish','Parish','division','Division','KCCA','neet',"'sa'",'u18','en_UG']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-100):m.start()+80]))
open('/tmp/acc/site/en.html','w').write(src)
print('ok',len(src))
