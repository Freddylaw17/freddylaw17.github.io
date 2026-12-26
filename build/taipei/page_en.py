# Build taipei/index.html (English) by transforming the Madrid English page.
import json,sys,re
REF='/home/user/site/madrid/index.html'
D=json.load(open('/tmp/tp/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NB=len(D['boro'])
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
DESC=f"Free map of {N:,} churches in Taipei and New Taipei for churches, mission groups and researchers planning where to serve."
DESCL=f"Free map of {N:,} churches in Taipei City and New Taipei City for churches, mission groups and researchers planning where to serve. Churches from the Chinese Church Directory, Catholic parishes, the city church registers and OpenStreetMap, across all {NU:,} villages (li), with residents, income, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N:,} churches in Taipei and New Taipei, by village'
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/taipei/","url":"https://churchmaps.org/taipei/","name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/taipei/#dataset","name":"Taipei Churches and Data","url":"https://churchmaps.org/taipei/","description":DESCL,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Taipei City and New Taipei City, Taiwan"},"temporalCoverage":"2020/2026"}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/taipei/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/taipei/"><link rel="alternate" hreflang="zh-Hant" href="https://churchmaps.org/taipei/zh/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/taipei/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Taipei church map: {N:,} churches by village | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESCL}">
<meta property="og:url" content="https://churchmaps.org/taipei/"><meta property="og:image" content="https://churchmaps.org/previews/taipei.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>

'''
src=src[:i]+HEAD+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Taipei Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in Taipei City and New Taipei City. {ND:,} are listed in the Chinese Church Directory, the GCatholic list of the Archdiocese of Taipei or a city church register, and {NS} come from OpenStreetMap only, across {NU:,} villages (li) in {NB} districts. Area colours show residents, income, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/taipei/zh/" hreflang="zh-Hant" lang="zh-Hant">繁體中文版</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Madrid Churches <em>and Data</em>','Taipei Churches <em>and Data</em>')
rep(' · City of Madrid · a sourced directory with stated gaps · 23 December 2026',' · Taipei City and New Taipei City · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/taipei/zh/" hreflang="zh-Hant" lang="zh-Hant" title="繁體中文版 (same view)">中文</a>')
rep('<span id="nd"></span> listed by the Archdiocese of Madrid or the government register of religious entities and <span id="ns"></span> from OpenStreetMap only. Many evangelical churches, above all Latin American, African and Romanian congregations, meet in rented shop and industrial units under another name. Few dots in an area means "not collected", not "no church". Spain\u2019s census asks no question on religion, so no religion figures are shown.',
    '<span id="nd"></span> listed in the Chinese Church Directory, the Catholic list or a city register and <span id="ns"></span> from OpenStreetMap only. Most churches rent a floor in a shop or office building, and some are in no list. Few dots in an area means "not collected", not "no church". Taiwan\u2019s census asks no question on religion, so no religion figures are shown.')
rep('<option value="d">Listed by the Archdiocese or the register</option>','<option value="d">Listed in a directory or register</option>')
rep('<option value="area">Neighbourhood centre (address withheld)</option>','')
rep('<option value="address">At its parish or registered address</option>','<option value="address">At its listed address</option>')
rep('<option value="b">Sort: district</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: district</option><option value="nt">Sort: village</option>')
rep('On each row: the church, its family and neighbourhood, and the evidence for it (the Archdiocese, the register, or OpenStreetMap only).','On each row: the church, its family and village, and the evidence for it (a directory or register, or OpenStreetMap only).')
rep('<label class="lbl" for="fb">District (distrito)</label>','<label class="lbl" for="fb">District (區)</label>')
rep('<h2>Madrid data: colour the neighbourhoods</h2>','<h2>Taipei data: colour the villages</h2>')
rep('Colour the 131 neighbourhoods (barrios) by',f'Colour the {NU:,} villages (li) by')
rep('<option value="nta">131 neighbourhoods (barrios)</option><option value="bor">21 districts (distritos), residents-weighted</option>',f'<option value="nta">{NU:,} villages (li)</option><option value="bor">{NB} districts, residents-weighted</option>')
rep('Spain\u2019s census publishes no religion figures, so the London \u201cnot Christian\u201d part is left out.','Taiwan publishes no religion figures by area, so the London \u201cnot Christian\u201d part is left out.')
rep('Metro, Metro Ligero and Cercanías lines','Metro, light rail and railway lines')
rep('aria-label="Map of Madrid neighbourhoods and churches"','aria-label="Map of Taipei villages and churches"')
rep("const OTHER='/madrid/es/',OTHERL='Versión en español',DL='data/';","const OTHER='/taipei/zh/',OTHERL='繁體中文版',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' villages with 1,000 or more residents, then averaged: need (low median income), residents per church within about a 15-minute walk, and population growth. Higher = a larger gap. Taiwan publishes no religion figures by area, so there is no “not Christian” part. Tap a village for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within about a 15-minute walk','','Two-step floating catchment: 900 m in a straight line (about 1,200 m on foot) from homes to churches on this map. Blank where no resident is that close to any church','Churches and access'],
 beyond:['Residents with no listed church within about a 15-minute walk, %','%','900 m in a straight line (about 1,200 m on foot), from residents spread over the residential land of their village, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the village, residents in November 2026. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (November 2026)','','Ministry of the Interior, household registration by village, November 2026','People'],
 u15:['Aged under 15','%','Household registration by village and single year of age, November 2026','People'],o65:['Aged 65 or over','%','Household registration by village and single year of age, November 2026','People'],
 hhs:['People per household','','Household registration, November 2026: residents divided by registered households','People'],
 med:['Median income per tax unit, per year','NT$','Ministry of Finance, Fiscal Information Agency: median of total income of tax units in the village, income year 2023. Lower = more need','Need'],
 q1:['Income of the lowest quarter of tax units (first quartile)','NT$','Ministry of Finance, Fiscal Information Agency, income year 2023: a quarter of tax units in the village have less than this','Need'],
 chg:['Residents, average change per year','%','December 2020 to November 2026, household registration. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])","const PCT=new Set(['beyond','u15','o65','chg'])")
rep("N0=new Intl.NumberFormat(LOC,{maximumFractionDigits:0});","N0=new Intl.NumberFormat(LOC,{maximumFractionDigits:0}),N2=new Intl.NumberFormat(LOC,{minimumFractionDigits:2,maximumFractionDigits:2});")
rep("k=='med'?'€'+N0.format(Math.round(v/10)*10)","(k=='med'||k=='q1')?'NT$'+N0.format(Math.round(v/1000)*1000)")
src=re.sub(r"const SGB=\[\[[^\]]*\],\[[^\]]*\]\];","const SGB=[[24.93,121.40],[25.13,121.64]];",src,count=1)
src=re.sub(r"maxBounds:\[\[[^\]]*\],\[[^\]]*\]\],minZoom:\d+","maxBounds:[[24.45,121.0],[25.5,122.3]],minZoom:9",src,count=1)
rep("map.attributionControl.addAttribution('Data: Ayuntamiento de Madrid, INE, IGN CartoCiudad, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Ministry of the Interior, Ministry of Finance (Taiwan), CCNDA, GCatholic, © OpenStreetMap contributors (ODbL)');")
i=src.index("const PLACED={");j=src.index("const ptLayer=")
src=src[:i]+"const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the point given by its list (the directory’s geocoded address, the Catholic list or the city register). Many churches meet on an upper floor of a shop or office building.',area:'at the centre of its village.',none:'not placed on the map.'};\nconst PLN={building:'church building',address:'listed address',area:'village centre',none:'not placed'},TITLE='Taipei Churches and Data';\n"+src[j:]
rep("'churchmaps.org/madrid · data '","'churchmaps.org/taipei · data '")
rep("a.download='madrid_church_map.png'","a.download='taipei_church_map.png'")
rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' villages</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
rep("(a[3]=='c'?' (district average: not published for this neighbourhood)':'')","(a[3]=='c'?' (district average: not published for this village)':'')")
rep("esc(c.dn||'not found under this name in the Archdiocese directory or the register')","esc(c.dn||'not found under this name in the directory, the Catholic list or the registers')")
rep("(c.p=='area'?'not shown: the registered address looks like a home':'not given in the records')","'not given in the records'")
rep("""'not found under this name in the Archdiocese directory or the register. Shown because OpenStreetMap maps it as a Christian place of worship'+(c.g=='C'?'; most are churches of religious orders, convents or chapels rather than parishes':'. It may belong to a listed church under another name, or have moved or closed')""","""'not found under this name in the directory, the Catholic list or the registers. Shown because OpenStreetMap maps it as a Christian place of worship. It may belong to a listed church under another name, or have moved or closed'""")
rep("encodeURIComponent('Madrid')","encodeURIComponent('Taipei')")
rep("(c.fed?'<div class=\"ednote\">Federation: '+esc(c.fed)+'</div>':'')+'<div class=\"ednote\">Attendance and finances are not shown. Spanish churches do not publish them in an open register, and this map does not estimate them.</div>'",
    "'<div class=\"ednote\">Denomination or network: '+(c.fed?esc(c.fed)+' ('+(c.ev=='website'?'from the church’s website':c.ev=='list'?'from the Catholic list':'from the church’s name')+')':'independent, or not yet identified')+'</div>'+'<div class=\"ednote\">Attendance and finances are not shown. Taiwanese churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("Neighbourhood (barrio) · '+esc(n.b)+' · Madrid</div>","Village (li) · '+esc(n.b)+' District · '+esc(n.r)+'</div>")
rep("'<dl><dt>Residents, 1 January 2026</dt>","'<dl><dt>Residents, November 2026</dt>")
rep("ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])","ntaRows(n,['chg','u15','o65','hhs','med','q1'])")
rep("""'<div class="ednote">Spain\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""","""'<div class="ednote">Taiwan\u2019s census asks no question on religion, so this map shows no share of Christians.</div>'""")
rep("['b','District'],['nt','Neighbourhood']","['b','District'],['nt','Village']")
rep("c.ti=='d'?'Archdiocese or register':'OpenStreetMap only'","c.ti=='d'?'Directory or register':'OpenStreetMap only'",2)
rep("(S.unit=='bor'?'Districts: ':'Neighbourhoods: ')","(S.unit=='bor'?'Districts: ':'Villages: ')")
rep("'Eight equal groups of neighbourhoods.'","'Eight equal groups of villages.'")
rep("a.download='madrid_churches.csv'","a.download='taipei_churches.csv'")
rep("const h=['name','family','listed_by','tradition','address','postcode','district','neighbourhood','neighbourhood_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','listed_by','tradition','address','postcode','district','village','village_code','languages','placed','evidence','website','latitude','longitude']")
FA=open('/tmp/tp/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Madrid"></script>','<script src="/vendor/track.js" data-map="Taipei"></script>')
# remove generated seo block from the template (seo_pages.js adds it back for this page)
src=re.sub(r'<p class="seo-links">.*?</p>','',src,flags=re.S)
for w in ['Madrid','madrid','barrio','Barrio','Spain','Spanish','INE','CartoCiudad','FEREDE','distrito','neighbourhood','Neighbourhood','€','Archdiocese directory','Español','Cercan']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-90):m.start()+60]));break
# keep the map view in the link, so the language button opens the same view
rep("function fit(){map.fitBounds(SGB,{paddingTopLeft:[SMALL?8:230,8],paddingBottomRight:[8,SMALL?40:8]})}fit();",
 "function fit(){map.fitBounds(SGB,{paddingTopLeft:[SMALL?8:230,8],paddingBottomRight:[8,SMALL?40:8]})}{const z=(new URLSearchParams(location.hash.slice(1)).get('z')||'').split('/').map(Number);if(z.length==3&&z.every(isFinite)){map.setView([z[1],z[2]],z[0]);S.mv=1}else fit()}setTimeout(()=>map.on('moveend',()=>{S.mv=1;hash()}),800);")
rep("const h=p.toString();history.replaceState","if(S.mv){const c=map.getCenter();p.set('z',+map.getZoom().toFixed(2)+'/'+c.lat.toFixed(4)+'/'+c.lng.toFixed(4))}const h=p.toString();history.replaceState")
open('/tmp/tp/site/en.html','w').write(src)
print('ok',len(src))
