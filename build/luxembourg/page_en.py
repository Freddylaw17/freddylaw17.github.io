# English page for /luxembourg/: transforms the live Brussels page (same template as London) into Luxembourg.
import json,sys,re
REF='/home/user/root/brussels/index.html'
D=json.load(open('/tmp/lx/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features']);NC=sum(c['g']=='C' for c in D['cong'])
src=open(REF).read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:140]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
DESC=f"Free map of {N} churches in Luxembourg, for churches, parishes, mission groups and researchers planning where to serve. Churches with a public source (the Council of Christian Churches, church directories, Wikidata and OpenStreetMap) across the 100 communes and the 24 quartiers of the capital, with residents, need, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Luxembourg, by commune and quartier'
TT=f'Luxembourg church map: {N} churches by commune | ChurchMaps'
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/luxembourg/","url":"https://churchmaps.org/luxembourg/","name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"},"primaryImageOfPage":"https://churchmaps.org/previews/luxembourg.png"},{"@type":"Dataset","@id":"https://churchmaps.org/luxembourg/#dataset","name":"Luxembourg Churches and Data","alternateName":["Églises et données du Luxembourg"],"url":"https://churchmaps.org/luxembourg/","description":DESC,"keywords":["churches in Luxembourg","Luxembourg church map","églises Luxembourg","Kierchen Lëtzebuerg","Catholic parishes Luxembourg","Protestant","Evangelical","Church Presence Gap Index"],"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Grand Duchy of Luxembourg","geo":{"@type":"GeoShape","box":"49.44 5.73 50.19 6.54"}},"temporalCoverage":"2016/2026","variableMeasured":["churches per 10,000 residents","residents per church within a 15-minute walk","residents with no listed church within a 15-minute walk","Church Presence Gap Index"],"distribution":[{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/luxembourg/data/luxembourg_churches.csv"},{"@type":"DataDownload","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/luxembourg/data/luxembourg_churches.geojson"},{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/luxembourg/data/luxembourg_areas.csv"}]}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/luxembourg/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/luxembourg/"><link rel="alternate" hreflang="fr" href="https://churchmaps.org/luxembourg/fr/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/luxembourg/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{TT}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="https://churchmaps.org/luxembourg/"><meta property="og:image" content="https://churchmaps.org/previews/luxembourg.png"><meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="fr_LU">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
src=src[:i]+HEAD+src[j:]
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Luxembourg Churches and Data</h1><p>A free, open map of {N} churches with a public source in the Grand Duchy of Luxembourg: {NC} Catholic churches, each with its parish, and {N-NC} Protestant, Anglican, Orthodox, Evangelical, Pentecostal, Adventist and New Apostolic churches, across the 100 communes and the 24 quartiers of the City of Luxembourg. Area colours show residents, need, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/luxembourg/fr/" hreflang="fr" lang="fr">Version française</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Brussels Churches <em>and Data</em>','Luxembourg Churches <em>and Data</em>')
rep(' · Brussels-Capital Region · a sourced directory with stated gaps · 23 December 2026',' · Grand Duchy of Luxembourg · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/brussels/fr/" hreflang="fr" lang="fr" title="Version française (same view)">FR</a><a class="uxcopy langsw" id="langsw2" href="/brussels/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">NL</a>','<a class="uxcopy langsw" id="langsw" href="/luxembourg/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>')
cut('<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> in a church list, a directory or Wikidata and <span id="ns"></span> from OpenStreetMap only. Chapels and wayside chapels are left out, and many Evangelical and migrant churches meet in rented halls under another name. Few dots in an area means "not collected", not "no church". Luxembourg collects no religion figures, so none are shown.')
rep('<option value="d">Listed by a church body or church list</option><option value="s">OpenStreetMap only</option>','<option value="d">In a church list, a directory or Wikidata</option><option value="s">OpenStreetMap only</option>')
rep('<label class="lbl" for="fb">Commune</label>','<label class="lbl" for="fb">Canton</label>')
rep('<option value="area">Neighbourhood centre (no public address)</option>','<option value="area">Locality centre (no street address)</option>')
rep('<option value="b">Sort: commune</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: canton</option><option value="nt">Sort: commune or quartier</option>')
rep('On each row: the church, its family and neighbourhood, and the evidence for it (a church list, or OpenStreetMap only).','On each row: the church, its family and its commune or quartier, and the evidence for it (a church list, a directory or Wikidata, or OpenStreetMap only).')
rep('<h2>Brussels data: colour the neighbourhoods</h2>','<h2>Luxembourg data: colour the communes</h2>')
rep('Colour the 145 neighbourhoods by',f'Colour the {NU} communes and quartiers by')
rep('<option value="nta">145 neighbourhoods (Monitoring des Quartiers)</option><option value="bor">19 communes, residents-weighted</option>',f'<option value="nta">{NU} communes and quartiers</option><option value="bor">12 cantons, residents-weighted</option>')
rep('growth); Belgium publishes no religion figures, so the London “not Christian” part is left out.','growth); Luxembourg collects no religion figures, so the London “not Christian” part is left out.')
rep('<input type="checkbox" id="xbor" checked> Commune outlines','<input type="checkbox" id="xbor" checked> Canton outlines')
rep('<input type="checkbox" id="xlab" checked> Commune names (when zoomed in)','<input type="checkbox" id="xlab" checked> Canton names (when zoomed in)')
rep('aria-label="Map of Brussels neighbourhoods and churches"','aria-label="Map of Luxembourg communes and churches"')
rep("const OTHER='/brussels/fr/',OTHERL='Version française',OTHER2='/brussels/nl/',OTHERL2='Nederlandse versie',DL='data/';","const OTHER='/luxembourg/fr/',OTHERL='Version française',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' communes and quartiers with 1,000 or more residents, then averaged: need (unemployment rate), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Luxembourg collects no religion figures, so there is no “not Christian” part. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on their address points, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, residents on 1 January 2026. Chapels are left out and the list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (1 January 2026)','','STATEC, 1 January 2026 (690,959). Quartiers of the City of Luxembourg share the city total in proportion to the city’s population register (31 December 2025)','People'],
 u15:['Aged under 15','%','National register (RNPP), 1 October 2026; quartiers: city population register, 31 December 2025','People'],o65:['Aged 65 or over','%','National register (RNPP), 1 October 2026; quartiers: city population register, 31 December 2025','People'],
 etr:['Foreign nationals','%','Census 2021 (STATEC); quartiers: city population register, 31 December 2021. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 pov:['Nationals of countries outside the EU','%','Census 2021 (STATEC); quartiers: city population register, 31 December 2021. Not a measure of religion or of need','People'],
 arr:['Born outside Luxembourg','%','Census 2021 (STATEC). Quartiers take the City of Luxembourg figure','People'],
 sa:['Unemployment rate','%','STATEC from ADEM and IGSS, end of March 2025. Quartiers take the City of Luxembourg figure','Need'],
 inc:['Median monthly salary of employees living here, €','','STATEC, 2025, gross salary of employees by commune of residence. Quartiers take the City of Luxembourg figure. Not used in the index','Need'],
 chg:['Residents, average change per year','%','2016–2026, STATEC 1 January figures (city population register for quartiers). Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const SGB=[[50.765,4.25],[50.915,4.48]];","const SGB=[[49.45,5.74],[50.18,6.53]];")
rep("maxBounds:[[50.62,4.0],[51.06,4.75]],minZoom:10","maxBounds:[[49.2,5.3],[50.45,7.0]],minZoom:8")
rep("map.attributionControl.addAttribution('Data: Statbel, IBSA/perspective.brussels (neighbourhoods), Eurostat (census grids), WorldPop, CACPE, Catholic Church in Brussels, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: STATEC, CTIE (RNPP), Ville de Luxembourg, ACT (limits, BD-Adresses), Archdiocese of Luxembourg, Wikidata, © OpenStreetMap contributors (ODbL)');")
rep("address:'at the point given by its church list (the CACPE register or the Catholic Church in Brussels). It may be an office floor or a shared hall rather than a church building.',area:'at the centre of its neighbourhood, because the register gives only a postal address, which is not shown.'",
    "address:'at its worship address from its church list or website, found in the national address register (BD-Adresses). It may be a rented hall or a shared church rather than a church building of its own.',area:'at the centre of its locality, because no street address was found.'")
rep("area:'neighbourhood centre (no public address)',none:'not placed'},TITLE='Brussels Churches and Data';","area:'locality centre (no street address)',none:'not placed'},TITLE='Luxembourg Churches and Data';")
rep("'churchmaps.org/brussels · data '","'churchmaps.org/luxembourg · data '")
rep("a.download='brussels_church_map.png'","a.download='luxembourg_church_map.png'")
rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' communes</button>","+' communes and quartiers</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' cantons</button>")
rep("encodeURIComponent('Brussels')","encodeURIComponent('Luxembourg')")
rep("'<div class=\"ednote\">Attendance and finances are not shown. Belgian church bodies do not publish them for each place of worship, and this map does not estimate them.</div>'","'<div class=\"ednote\">Attendance and finances are not shown. Church bodies in Luxembourg do not publish them for each place of worship, and this map does not estimate them.</div>'")
rep("<div class=\"tag\">Neighbourhood · '+esc(n.b)+' · Brussels</div>","<div class=\"tag\">'+(n.q?'Quartier · City of Luxembourg · canton '+esc(n.b):'Commune · canton '+esc(n.b))+'</div>")
rep("'<dl><dt>Residents, 1 January 2026 (estimate)</dt>","'<dl><dt>Residents, 1 January 2026</dt>")
rep("ntaRows(n,['chg','u15','o65','etr','pov','arr','sa'","ntaRows(n,['chg','u15','o65','etr','pov','arr','sa','inc'")
rep("""'<div class="ednote">Belgium publishes no religion figures, so this map shows no share of Christians.</div>'""","""'<div class="ednote">Luxembourg collects no religion figures, so this map shows no share of Christians.</div>'""")
rep("['b','Commune'],['nt','Neighbourhood']","['b','Canton'],['nt','Commune or quartier']")
rep("'postcode','commune','neighbourhood','neighbourhood_code'","'postcode','canton','commune_or_quartier','area_code'")
rep("a.download='brussels_churches.csv'","a.download='luxembourg_churches.csv'")
rep("['#fb','Commune']","['#fb','Canton']")
rep("(S.unit=='bor'?'Communes: ':'Neighbourhoods: ')","(S.unit=='bor'?'Cantons: ':'Communes and quartiers: ')")
rep("'Commune figures are residents-weighted means of thei","'Canton figures are residents-weighted means of thei")
rep("'Eight equal groups of neighbourhoods.'","'Eight equal groups of communes and quartiers.'")
rep("[['langsw',OTHER],['langsw2',OTHER2]].forEach(","[['langsw',OTHER]].forEach(")
rep("Not ranked: fewer than 2,000 residents.","Not ranked: fewer than 1,000 residents.")
FA=open('/tmp/lx/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
rep('<script src="/vendor/track.js" data-map="Brussels"></script>','<script src="/vendor/track.js" data-map="Luxembourg"></script>')
for w in ['Brussels','brussels','Bruxelles','CACPE','Statbel','Belgi','Monitoring','neighbourhood','Neighbourhood','WorldPop','Eurostat','langsw2','OTHER2','/nl/']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-90):m.start()+60]))
import os;os.makedirs('/tmp/lx/site',exist_ok=True)
open('/tmp/lx/site/en.html','w').write(src)
print('ok',len(src))
