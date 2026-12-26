# Build nairobi/index.html (English) from the live Lisbon English page. Every change is an exact match, so a template change stops the script.
import json,sys,re
SITE='/home/user/site'
D=json.load(open('/tmp/nb/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NB=len(D['boro'])
src=open(SITE+'/lisbon/index.html').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
U='https://churchmaps.org/nairobi/'
DESC=f"Free map of {N:,} churches in Nairobi, Kenya, by ward, with census residents, relative wealth, growth and walking access to churches."
DESCL=f"Free map of {N:,} mainstream Christian churches in Nairobi City County, Kenya ({NB} constituencies, {NU} wards) for churches, denominations, mission groups and researchers planning where to serve. Catholic churches from GCatholic.org; Protestant, Pentecostal, African Instituted, Orthodox and other churches from OpenStreetMap and Overture Maps, with 2019 census residents, relative wealth, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N:,} churches in Nairobi, by ward'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"Nairobi Churches and Data","url":U,"description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"Nairobi City County, Kenya"},"temporalCoverage":"2019/2026"}]}
i=src.index('<head>');j=src.index('<style>')
src=src[:i]+f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="alternate" hreflang="en" href="{U}"><link rel="alternate" hreflang="sw" href="{U}sw/"><link rel="alternate" hreflang="x-default" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Nairobi church map: {N:,} churches by ward | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/nairobi.png"><meta property="og:locale" content="en_KE">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Nairobi Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in Nairobi City County, Kenya. {ND} are Catholic churches listed for the Archdiocese of Nairobi on GCatholic.org, and {NS:,} are Anglican, Presbyterian, Pentecostal, African Instituted, Adventist, Orthodox and other churches from OpenStreetMap and Overture Maps, across {NU} wards in {NB} constituencies. Area colours show residents, relative wealth, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/nairobi/sw/" hreflang="sw" lang="sw">Toleo la Kiswahili</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Lisbon Churches <em>and Data</em>','Nairobi Churches <em>and Data</em>')
rep(' · Lisbon Metropolitan Area · a sourced directory with stated gaps · 23 December 2026',' · Nairobi City County · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/lisbon/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>','<a class="uxcopy langsw" id="langsw" href="/nairobi/sw/" hreflang="sw" lang="sw" title="Toleo la Kiswahili (same view)">Kiswahili</a>')
rep('<span id="nd"></span> in the Catholic parish list and <span id="ns"></span> from open maps only. Many evangelical churches, above all Brazilian, African and Roma (Cigano) congregations, meet in rented shop units and halls under another name, and Catholic chapels are not counted. Few dots in an area means "not collected", not "no church".',
    '<span id="nd"></span> in the Archdiocese of Nairobi list and <span id="ns"></span> from open maps only. Thousands of Nairobi congregations meet in rented halls, schools and iron-sheet buildings that no open list names. Few dots in an area means "not collected", not "no church".')
rep('<option value="d">In the Catholic parish list</option>','<option value="d">In the Archdiocese list (GCatholic)</option>')
rep('<option value="area">Parish centre (address withheld)</option>','<option value="area">Ward centre (address withheld)</option>')
rep('<option value="b">Sort: municipality</option><option value="nt">Sort: parish</option>','<option value="b">Sort: constituency</option><option value="nt">Sort: ward</option>')
rep('On each row: the church, its family and parish, and the evidence for it (the Catholic parish list, or open maps only).','On each row: the church, its family and ward, and the evidence for it (the Archdiocese list, or open maps only).')
rep('<label class="lbl" for="fb">Municipality (concelho)</label>','<label class="lbl" for="fb">Constituency (sub-county)</label>')
rep('<h2>Lisbon data: colour the parishes</h2>','<h2>Nairobi data: colour the wards</h2>')
rep('Colour the 118 parishes (freguesias) by',f'Colour the {NU} wards by')
rep('<option value="nta">118 parishes (freguesias)</option><option value="bor">18 municipalities (concelhos), residents-weighted</option>',f'<option value="nta">{NU} wards</option><option value="bor">{NB} constituencies, residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, new building); the census religion tables by parish could not be read for this version, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Kenya’s census publishes religion only for whole counties, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> Municipality outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Constituency outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Constituency names (when zoomed in)</label>')
rep('Metro, tram and suburban train lines','Railway lines (commuter rail and SGR)')
rep('<option value="ada">Train and metro stations only</option>','<option value="ada">Railway stations only</option>')
rep('aria-label="Map of Lisbon area parishes and churches"','aria-label="Map of Nairobi wards and churches"')
rep("const OTHER='/lisbon/pt/',OTHERL='Versão em português',DL='data/';","const OTHER='/nairobi/sw/',OTHERL='Toleo la Kiswahili',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' wards with 1,000 or more residents, then averaged: need (lower relative wealth), residents per church within a 15-minute walk, and growth (population growth 2009–2019). Higher = a larger gap. Kenya’s census publishes religion only for whole counties, so there is no “not Christian” part. Tap a ward for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on the WorldPop 100 m grid, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the ward, residents at the 2019 census (ward estimate). The list is far from complete: read it with the walk measures','Churches and access'],
 pop:['Residents (Census 2019, ward estimate)','','Kenya National Bureau of Statistics, 2019 census by census sub-county, shared among wards by their 2009 census counts','People'],
 etr:['Residents per km²','','Residents (2019 ward estimate) divided by the land area of the ward. Shown to describe the wards; not part of the index','People'],
 sa:['Relative Wealth Index (lower = poorer)','','Meta Relative Wealth Index (2021, 2.4 km tiles), averaged over the residents of the ward. Relative within Kenya: 0 is the Kenyan middle, and almost all of Nairobi is above it. Lower values are the need part of the index','Need'],
 chg:['Population growth 2009–2019','%','KNBS censuses 2009 and 2019: growth of the census sub-county the ward lies in (wards of one census sub-county share one figure)','Growth']};
"""+src[j:]
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg','med'])","const PCT=new Set(['beyond','chg'])")
rep(":PCT.has(k)?N1.format(v)+'%':N1.format(v);",":k=='etr'?N0.format(Math.round(v/10)*10):k=='sa'?(v>0?'+':'')+v.toFixed(2):k=='chg'?(v>0?'+':'')+N1.format(v)+'%':PCT.has(k)?N1.format(v)+'%':N1.format(v);")
rep("const SGB=[[38.42,-9.50],[39.07,-8.50]];","const SGB=[[-1.445,36.66],[-1.16,37.11]];")
rep("maxBounds:[[38.15,-9.95],[39.35,-8.10]],minZoom:9","maxBounds:[[-1.75,36.35],[-0.85,37.45]],minZoom:10")
rep("map.attributionControl.addAttribution('Data: INE (Census 2021), GCatholic.org, Overture Maps, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: KNBS (Census 2019), WorldPop, Meta RWI, GCatholic.org, Overture Maps, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.',address:'at the point of its online map listing (Overture Maps). It may be an office or a rented hall rather than a church building.',area:'at the middle of its parish, because its listed address looks like a flat in a residential building and is not shown.',none:'not placed on the map.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.',address:'at the point of its online map listing (Overture Maps). It may be an office or a rented hall rather than a church building.',area:'at the middle of its ward, because its listed address looks like a home and is not shown.',none:'not placed on the map: its online listing sits on a town or district centre point shared with many other listings, so its real place is not known. It counts in the total but not in ward figures or walking access.'};")
rep("const PLN={building:'church building',address:'online map listing',area:'parish centre (address withheld)',none:'not placed'},TITLE='Lisbon Churches and Data';","const PLN={building:'church building',address:'online map listing',area:'ward centre (address withheld)',none:'not placed'},TITLE='Nairobi Churches and Data';")
rep("'churchmaps.org/lisbon · data '","'churchmaps.org/nairobi · data '")
rep("a.download='lisbon_church_map.png'","a.download='nairobi_church_map.png'")
rep("+' parishes</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' municipalities</button>","+' wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' constituencies</button>")
rep("""'not in the Catholic parish list. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship'+(c.g=='C'?'; most are Catholic churches that are not parish seats (religious orders, chaplaincies, Misericórdia churches)':'. It may have moved or closed')""","""'not in the GCatholic list for the Archdiocese of Nairobi. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship'+(c.g=='C'?'; many are Catholic parishes or chapels that GCatholic has not placed':'. It may have moved or closed')""")
rep("encodeURIComponent('Lisbon')","encodeURIComponent('Nairobi')")
rep("(c.fed?'<div class=\"ednote\">Parish and diocese: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Portuguese churches do not publish them in an open register, and this map does not estimate them.</div>'","(c.fed?'<div class=\"ednote\">Diocese: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Kenyan churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("Parish (freguesia) · '+esc(n.b)+' municipality · Lisbon Metropolitan Area</div>","Ward · '+esc(n.b)+' constituency · Nairobi City County</div>")
rep("'<dl><dt>Residents, Census 2021</dt>","'<dl><dt>Residents, Census 2019 (ward estimate)</dt>")
rep("ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])","ntaRows(n,['chg','etr','sa'])")
rep("""'<div class="ednote">The 2021 census religion figures by parish are not on this version of the map.</div>'""","""'<div class="ednote">Kenya’s 2019 census publishes religion only for whole counties, so this map shows no share of Christians by ward.</div>'""")
rep("['b','Municipality'],['nt','Parish']","['b','Constituency'],['nt','Ward']")
rep("c.ti=='d'?'Catholic parish list':'Open maps only'","c.ti=='d'?'Archdiocese list (GCatholic)':'Open maps only'",2)
rep("['#fb','Municipality']","['#fb','Constituency']")
rep("(S.unit=='bor'?'Municipalities: ':'Parishes: ')","(S.unit=='bor'?'Constituencies: ':'Wards: ')")
rep("'Municipality figures are residents-weighted means of thei","'Constituency figures are residents-weighted means of thei")
rep("'Eight equal groups of parishes.'","'Eight equal groups of wards.'")
rep("a.download='lisbon_churches.csv'","a.download='nairobi_churches.csv'")
rep("const h=['name','family','sources','tradition','address','postcode','municipality','parish','parish_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','sources','tradition','address','postcode','constituency','ward','ward_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/nb/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Lisbon"></script>','<script src="/vendor/track.js" data-map="Nairobi"></script>')
for w in ['Lisbon','lisbon','Lisboa','parish','Parish','freguesia','municipalit','Municipalit','concelho','Portug','INE ','Census 2021','BGRI','Patriarch','Setúbal','Cigano','Brazil','Tagus','Metro']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-120):m.start()+80]))
open('/tmp/nb/site/en.html','w').write(src)
print('ok',len(src))
