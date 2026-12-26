# Build kampala/index.html (English only) from the live Nairobi English page. Every change is an exact match, so a template change stops the script.
import json,sys,re
SITE='/home/user/freddylaw17.github.io'
D=json.load(open('/tmp/kp/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NB=len(D['boro'])
src=open(SITE+'/nairobi/index.html').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
def cutx(a,b):
    global src
    i=src.index(a);j=src.index(b,i)+len(b);src=src[:i]+src[j:]
U='https://churchmaps.org/kampala/'
DESC=f"Free map of {N:,} churches in Kampala, Uganda, by parish, with 2024 census residents, sanitation, young adults out of work and walking access to churches."
DESCL=f"Free map of {N:,} mainstream Christian churches in Kampala Capital City, Uganda ({NB} divisions, {NU} parishes) for churches, denominations, mission groups and researchers planning where to serve. Anglican, Catholic, Pentecostal, Adventist, Orthodox and other churches from OpenStreetMap and Overture Maps, with 2024 census residents, sanitation, young adults not in work or study, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N:,} churches in Kampala, by parish'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"Kampala Churches and Data","url":U,"description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"Kampala Capital City, Uganda"},"temporalCoverage":"2024/2026"}]}
i=src.index('<head>');j=src.index('<style>')
src=src[:i]+f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Kampala church map: {N:,} churches by parish | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/kampala.png"><meta property="og:locale" content="en_UG">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''+src[j:]
# remove language-switch keep-view scripts (English only)
if '<script id="mvkeep">' in src: cutx('<script id="mvkeep">','</script>')
if '<script id="mvkeep-js">' in src: cutx('<script id="mvkeep-js">','</script>\n')
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Kampala Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in Kampala Capital City, Uganda. {ND} are mapped as church buildings on OpenStreetMap and {NS:,} come from online map listings (Overture Maps): Anglican (Church of Uganda), Catholic, Pentecostal and born-again, Adventist, Baptist, Orthodox and other churches, across {NU} parishes in {NB} divisions. Area colours show 2024 census residents, households without improved sanitation, young adults not in work or study, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/nairobi/">Nairobi church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Nairobi Churches <em>and Data</em>','Kampala Churches <em>and Data</em>')
rep(' · Nairobi City County · a sourced directory with stated gaps · 23 December 2026',' · Kampala Capital City · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/nairobi/sw/" hreflang="sw" lang="sw" title="Toleo la Kiswahili (same view)">Kiswahili</a>','')
rep('<span id="nd"></span> in the Archdiocese of Nairobi list and <span id="ns"></span> from open maps only. Thousands of Nairobi congregations meet in rented halls, schools and iron-sheet buildings that no open list names. Few dots in an area means "not collected", not "no church".',
    '<span id="nd"></span> mapped as church buildings and <span id="ns"></span> from online listings only. Thousands of Kampala congregations meet in rented halls, schools, tents and shop units that no open list names. Few dots in an area means "not collected", not "no church".')
rep('<option value="d">In the Archdiocese list (GCatholic)</option>','<option value="d">Church building on OpenStreetMap</option>')
rep('<option value="s">Open maps only</option>','<option value="s">Online listing only</option>')
rep('<option value="area">Ward centre (address withheld)</option>','<option value="area">Parish centre (address withheld)</option>')
rep('<option value="b">Sort: constituency</option><option value="nt">Sort: ward</option>','<option value="b">Sort: division</option><option value="nt">Sort: parish</option>')
rep('On each row: the church, its family and ward, and the evidence for it (the Archdiocese list, or open maps only).','On each row: the church, its family and parish, and the evidence for it (a church building on OpenStreetMap, or an online listing only).')
rep('<label class="lbl" for="fb">Constituency (sub-county)</label>','<label class="lbl" for="fb">Division</label>')
rep('<h2>Nairobi data: colour the wards</h2>','<h2>Kampala data: colour the parishes</h2>')
rep(f'Colour the 85 wards by',f'Colour the {NU} parishes by')
rep('<option value="nta">85 wards</option><option value="bor">17 constituencies, residents-weighted</option>',f'<option value="nta">{NU} parishes</option><option value="bor">{NB} divisions, residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); Kenya’s census publishes religion only for whole counties, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, young adults not in work or study); Uganda’s 2024 census tables by parish do not include religion, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> Constituency outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Division outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> Constituency names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Division names (when zoomed in)</label>')
rep('Railway lines (commuter rail and SGR)','Railway lines')
rep('aria-label="Map of Nairobi wards and churches"','aria-label="Map of Kampala parishes and churches"')
rep("const OTHER='/nairobi/sw/',OTHERL='Toleo la Kiswahili',DL='data/';","const OTHER='',OTHERL='',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' parishes with 1,000 or more residents, then averaged: need (households without improved sanitation), residents per church within a 15-minute walk, and young adults aged 18–30 not in work, education or training. Higher = a larger gap. The 2024 census tables by parish do not include religion, so there is no “not Christian” part. Tap a parish for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on the WorldPop 100 m grid, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the parish, residents at the 2024 census (parish estimate). The list is far from complete: read it with the walk measures','Churches and access'],
 pop:['Residents (Census 2024, parish estimate)','','Uganda Bureau of Statistics, National Population and Housing Census 2024 division totals, shared among parishes by the WorldPop 2024 100 m grid','People'],
 etr:['Residents per km²','','Residents (2024 parish estimate) divided by the land area of the parish. Shown to describe the parishes; not part of the index','People'],
 sa:['Households without improved sanitation, %','%','UBOS Census 2024, parish table: households using unimproved toilets or none. The need part of the index','Need'],
 neet:['Young adults (18–30) not in work, education or training, %','%','UBOS Census 2024, parish table. A part of the index','Need'],
 u18:['Children under 18, % of residents','%','UBOS Census 2024, parish table. Shown to describe the parishes; not part of the index','People']};
"""+src[j:]
rep("const PCT=new Set(['beyond','chg'])","const PCT=new Set(['beyond','sa','neet','u18'])")
rep(":k=='etr'?N0.format(Math.round(v/10)*10):k=='sa'?(v>0?'+':'')+v.toFixed(2):k=='chg'?(v>0?'+':'')+N1.format(v)+'%':PCT.has(k)?N1.format(v)+'%':N1.format(v);",":k=='etr'?N0.format(Math.round(v/10)*10):PCT.has(k)?N1.format(v)+'%':N1.format(v);")
rep("const SGB=[[-1.445,36.66],[-1.16,37.11]];","const SGB=[[0.235,32.52],[0.405,32.67]];")
rep("maxBounds:[[-1.75,36.35],[-0.85,37.45]],minZoom:10","maxBounds:[[0.0,32.3],[0.65,32.9]],minZoom:11")
rep("map.attributionControl.addAttribution('Data: KNBS (Census 2019), WorldPop, Meta RWI, GCatholic.org, Overture Maps, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: UBOS (Census 2024), WorldPop, Overture Maps, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.',address:'at the point of its online map listing (Overture Maps). It may be an office or a rented hall rather than a church building.',area:'at the middle of its ward, because its listed address looks like a home and is not shown.',none:'not placed on the map: its online listing sits on a town or district centre point shared with many other listings, so its real place is not known. It counts in the total but not in ward figures or walking access.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the point of its online map listing (Overture Maps). It may be an office or a rented hall rather than a church building.',area:'at the middle of its parish, because its listed address looks like a home and is not shown.',none:'not placed on the map: its online listing sits on a city or division centre point shared with many other listings, so its real place is not known. It counts in the total but not in parish figures or walking access.'};")
rep("const PLN={building:'church building',address:'online map listing',area:'ward centre (address withheld)',none:'not placed'},TITLE='Nairobi Churches and Data';","const PLN={building:'church building',address:'online map listing',area:'parish centre (address withheld)',none:'not placed'},TITLE='Kampala Churches and Data';")
rep("'churchmaps.org/nairobi · data '","'churchmaps.org/kampala · data '")
rep("a.download='nairobi_church_map.png'","a.download='kampala_church_map.png'")
rep("+' wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' constituencies</button>","+' parishes</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' divisions</button>")
rep("""'not in the GCatholic list for the Archdiocese of Nairobi. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship'+(c.g=='C'?'; many are Catholic parishes or chapels that GCatholic has not placed':'. It may have moved or closed')""","""'an online map listing only, not a mapped church building. Shown because Overture Maps lists it as a church or religious organisation with a church-like name. It may be an office or rented hall, and it may have moved or closed'""")
rep("encodeURIComponent('Nairobi')","encodeURIComponent('Kampala')")
rep("<div class=\"ednote\">Attendance and finances are not shown. Kenyan churches do not publish them in an open register, and this map does not estimate them.</div>","<div class=\"ednote\">Attendance and finances are not shown. Ugandan churches do not publish them in an open register, and this map does not estimate them.</div>")
rep("Ward · '+esc(n.b)+' constituency · Nairobi City County</div>","Parish · '+esc(n.b)+' Division · Kampala Capital City</div>")
rep("'<dl><dt>Residents, Census 2019 (ward estimate)</dt>","'<dl><dt>Residents, Census 2024 (parish estimate)</dt>")
rep("ntaRows(n,['chg','etr','sa'])","ntaRows(n,['etr','sa','neet','u18'])")
rep("""'<div class="ednote">Kenya’s 2019 census publishes religion only for whole counties, so this map shows no share of Christians by ward.</div>'""","""'<div class="ednote">'+(n.est?'No 2024 census parish of this name: the rates shown are those of the whole division. ':(n.cen&&n.cen.length>1?'Rates from the 2024 census parishes '+esc(n.cen.join(', '))+'. ':''))+'The 2024 census tables by parish do not include religion, so this map shows no share of Christians by parish.</div>'""")
rep("['b','Constituency'],['nt','Ward']","['b','Division'],['nt','Parish']")
rep("c.ti=='d'?'Archdiocese list (GCatholic)':'Open maps only'","c.ti=='d'?'Church building on OpenStreetMap':'Online listing only'",2)
rep("['#fb','Constituency']","['#fb','Division']")
rep("(S.unit=='bor'?'Constituencies: ':'Wards: ')","(S.unit=='bor'?'Divisions: ':'Parishes: ')")
rep("'Constituency figures are residents-weighted means of thei","'Division figures are residents-weighted means of thei")
rep("'Eight equal groups of wards.'","'Eight equal groups of parishes.'")
rep("a.download='nairobi_churches.csv'","a.download='kampala_churches.csv'")
rep("const h=['name','family','sources','tradition','address','postcode','constituency','ward','ward_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','sources','tradition','address','postcode','division','parish','parish_code','languages','placed','evidence','website','latitude','longitude']")
rep("(c.ti=='d'?'Listed':'Open maps')","(c.ti=='d'?'Building':'Listing')")
FA=open('/tmp/kp/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Nairobi"></script>','<script src="/vendor/track.js" data-map="Kampala"></script>')
for w in ['Nairobi','nairobi','Kenya','Kiswahili','/sw/','ward','Ward','constituenc','Constituenc','KNBS','Census 2019','GCatholic','Archdiocese','Meta RWI','Relative Wealth']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-100):m.start()+80]))
open('/tmp/kp/site/en.html','w').write(src)
print('ok',len(src))
