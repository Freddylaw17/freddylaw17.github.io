import json,sys,re
REF='/tmp/ams/ref/gva_en.html'
D=json.load(open('/tmp/ams/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features'])
NI=sum(c['g']=='I' for c in D['cong'])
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
DESC=f"Free map of {N} churches in Amsterdam, including Weesp, for churches, parishes, mission groups and researchers planning where to serve. Churches with a public source (the Protestant Church Amsterdam, the Council of Churches, church unions, the SKIN migrant-church list, kerktijden.nl, the Dutch Wikipedia church list and OpenStreetMap) across all {NU} city districts (wijken), with residents, need, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
H=f'Map of {N} churches in Amsterdam, by district'
# ---- head
i=src.index('<head>');j=src.index('<style>')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/amsterdam/","url":"https://churchmaps.org/amsterdam/","name":H,"inLanguage":"en","dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/amsterdam/#dataset","name":"Amsterdam Churches and Data","url":"https://churchmaps.org/amsterdam/","description":DESC,"version":"1.0","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Municipality of Amsterdam (including Weesp), the Netherlands"},"temporalCoverage":"2019/2026"}]}
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://churchmaps.org/amsterdam/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/amsterdam/"><link rel="alternate" hreflang="nl" href="https://churchmaps.org/amsterdam/nl/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/amsterdam/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Amsterdam church map: {N} churches by district | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="https://churchmaps.org/amsterdam/"><meta property="og:image" content="https://churchmaps.org/previews/amsterdam.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
src=src[:i]+HEAD+src[j:]
# ---- body
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Amsterdam Churches and Data</h1><p>A free, open map of {N} churches with a public source in the municipality of Amsterdam, including Weesp. {ND} are listed by a church body or church list (the Protestant Church Amsterdam, the Council of Churches Amsterdam, the Baptist and CAMA union, the SKIN migrant-church list, kerktijden.nl or the Dutch Wikipedia list of churches in Amsterdam) and {NS} come from OpenStreetMap only, across {NU} city districts (wijken). Area colours show residents, need, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/amsterdam/nl/" hreflang="nl" lang="nl">Nederlandse versie</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Grand Genève Churches <em>and Data</em>','Amsterdam Churches <em>and Data</em>')
rep(' · Geneva, Nyon and the French Genevois · a sourced directory',' · Amsterdam and Weesp · a sourced directory')
rep('<a class="uxcopy langsw" id="langsw" href="/geneva/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>','<a class="uxcopy langsw" id="langsw" href="/amsterdam/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">Nederlands</a>')
rep('<span id="nd"></span> listed in a church directory or register and <span id="ns"></span> from OpenStreetMap only. Many churches meet in rented halls, shops and offices under another name. Few dots in an area means "not collected", not "no church". Neither Switzerland nor France publishes religion by commune, so no religion figures are shown.',
    '<span id="nd"></span> listed by a church body or church list and <span id="ns"></span> from OpenStreetMap only. Many churches, above all migrant churches in Zuidoost, Nieuw-West and Noord, meet in rented halls, schools and offices under another name. Few dots in an area means "not collected", not "no church". Statistics Netherlands (CBS) publishes no religion figures by district, so none are shown.')
rep('<option value="d">Directory or register</option>','<option value="d">Listed by a church body or church list</option>')
rep('<option value="area">Commune centre (no public address)</option>','<option value="area">District centre (no public address)</option>')
rep('<option value="address">At the directory or register address</option>','<option value="address">At the address in its church list</option>')
rep('<option value="b">Sort: area group</option><option value="nt">Sort: commune or sector</option>','<option value="b">Sort: city part</option><option value="nt">Sort: district</option>')
rep('On each row: the church, its family and commune, and the evidence for it (a directory or register, or OpenStreetMap only).','On each row: the church, its family and district, and the evidence for it (a church list, or OpenStreetMap only).')
rep('<label class="lbl" for="fb">Area group</label>','<label class="lbl" for="fb">City part (stadsdeel)</label>')
rep('<h2>Grand Genève data: colour the areas</h2>','<h2>Amsterdam data: colour the districts</h2>')
rep('Colour the 224 communes and city sectors by',f'Colour the {NU} districts (wijken) by')
rep('<option value="nta">224 communes and City of Geneva sectors</option><option value="bor">11 area groups: City of Geneva, other Geneva communes, Nyon district and 8 French intercommunalities (residents-weighted)</option>',f'<option value="nta">{NU} districts (wijken)</option><option value="bor">{len(D["boro"])} city parts (stadsdelen), residents-weighted</option>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); neither country publishes religion by commune, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); CBS publishes no religion figures by district, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> Area group outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> City part outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> Area group names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> City part names (when zoomed in)</label>')
rep('Train lines (Léman Express and others) and tram lines','Train, metro and tram lines')
rep('<option value="ada">Train stations only</option>','<option value="ada">Train and metro stations only</option>')
rep('aria-label="Map of Grand Genève areas and churches"','aria-label="Map of Amsterdam districts and churches"')
# ---- app
rep("const OTHER='/geneva/fr/',OTHERL='Version française',DL='data/';","const OTHER='/amsterdam/nl/',OTHERL='Nederlandse versie',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' districts with 1,000 or more residents, then averaged: need (households at or around the social minimum), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. CBS publishes no religion figures by district, so there is no “not Christian” part. Tap a district for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents in CBS 100 m squares, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the district, residents on 1 January 2024. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (1 January 2024)','','Statistics Netherlands (CBS), Key figures for districts and neighbourhoods 2024','People'],
 u15:['Aged under 15','%','CBS, Key figures for districts and neighbourhoods 2024','People'],o65:['Aged 65 or over','%','CBS, Key figures for districts and neighbourhoods 2024','People'],
 etr:['Born outside the Netherlands','%','CBS, Key figures for districts and neighbourhoods 2024. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 sa:['Households at or around the social minimum','%','CBS, Key figures for districts and neighbourhoods 2023 (latest published income figures). Where CBS withholds the figure for a small district, the residents-weighted average of its city part is used and marked','Need'],
 pov:['Homes owned by housing associations (social rent)','%','CBS, Key figures for districts and neighbourhoods 2024','Need'],
 med:['Average standardised household income, per year','€','CBS, Key figures for districts and neighbourhoods 2023','Need'],
 chg:['Residents, average change per year','%','2019–2024, from the CBS 100 m population squares added up inside each district. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const SGB=[[45.97,5.80],[46.50,6.55]];","const SGB=[[52.285,4.75],[52.43,5.07]];")
rep("maxBounds:[[45.70,5.30],[46.80,7.05]],minZoom:9","maxBounds:[[52.15,4.45],[52.56,5.35]],minZoom:10")
rep("map.attributionControl.addAttribution('Data: Swiss Federal Statistical Office, OCSTAT Geneva, swisstopo, INSEE (census 2022, Filosofi 2021, Sirene), IGN, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: CBS (Statistics Netherlands), Kadaster/PDOK, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its directory, register or website, geocoded with the Swiss (swisstopo) or French (Base Adresse Nationale) address service. It may be an office rather than the hall where the church meets.',area:'at the centre of its commune, because no public meeting address was found or the registered address is a private home, which is not shown.',none:'not placed on the map.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its church list or website, geocoded with the Dutch address register (BAG, PDOK Locatieserver). It may be an office or a shared hall rather than a church building.',area:'at the centre of its district, because no public meeting address was found.',none:'not placed on the map.'};")
rep("const PLN={building:'church building',address:'directory or register address',area:'commune centre (no public address)',none:'not placed'},TITLE='Grand Genève Churches and Data';","const PLN={building:'church building',address:'church list address',area:'district centre (no public address)',none:'not placed'},TITLE='Amsterdam Churches and Data';")
rep("'churchmaps.org/geneva · data '","'churchmaps.org/amsterdam · data '")
rep("a.download='grand_geneve_church_map.png'","a.download='amsterdam_church_map.png'")
rep("(c.ti=='d'?'Directory':'OpenStreetMap')","(c.ti=='d'?'Listed':'OpenStreetMap')")
rep("+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' groups</button>","+' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' city parts</button>")
rep("(a[3]=='c'?' (group average: not published for this commune)':a[3]=='v'?' (City of Geneva figure: not published by sector)':'')","(a[3]=='c'?' (city part average: not published for this district)':a[3]=='g'?' (Amsterdam figure: not published for this district)':a[3]=='n'?' (new district: almost no residents in 2019)':'')")
rep("esc(c.dn||'not found under this name in the church directories and registers read for this map')","esc(c.dn||'not found under this name in the church lists read for this map')")
rep("<dt>Directory or register</dt>","<dt>Church list</dt>")
rep("(c.p=='area'?'not shown: no public meeting address, or the registered address is a home':'not given in the records')","(c.p=='area'?'not shown: no public meeting address':'not given in the records')")
rep("""(c.ti=='d'?'listed by '+esc(c.dn.split(' · ')[0])+', read in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found under this name in the church directories and registers read for this map. Shown because OpenStreetMap maps it as a Christian place of worship.'+(c.g=='C'?' Catholic parishes in Vaud and France publish no open list that could be matched, so most of their churches are OpenStreetMap only.':' It may belong to a listed church under another name, or have moved or closed'))""",
    """(c.ti=='d'?'listed by '+esc(c.dn.split(' · ')[0])+', read in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found under this name in the church lists read for this map. Shown because OpenStreetMap maps it as a Christian place of worship. It may belong to a listed church under another name, or have moved or closed')+(c.bld&&c.bld!=c.n?'<br>Meets in: '+esc(c.bld):'')""")
rep("encodeURIComponent('Grand Genève')","encodeURIComponent('Amsterdam')")
rep("'<div class=\"ednote\">Attendance and finances are not shown. French religious associations do not publish them in an open register, and this map does not estimate them.</div>'","'<div class=\"ednote\">Attendance and finances are not shown. Dutch churches publish them only in their own yearly charity (ANBI) reports, and this map does not estimate them.</div>'")
rep("'+(n.id.startsWith('GVA')?'City of Geneva sector':'Commune')+' · '+esc(n.b)+' · '+esc(n.r)+'</div>","District (wijk) · '+esc(n.b)+(n.b=='Weesp'?'':' · Amsterdam')+'</div>")
rep("'<dl><dt>Residents, '+(n.cy=='CH'?'end of 2025':'2022 census')+'</dt>","'<dl><dt>Residents, 1 January 2024</dt>")
rep("""'<div class="ednote">No official table gives religion by commune on either side of the border, so this map shows no share of Christians.</div>'""","""'<div class="ednote">CBS publishes no religion figures by district, so this map shows no share of Christians.</div>'""")
rep("<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in a directory or register, '","<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in a church list, '")
rep("['b','Area group'],['nt','Commune or sector']","['b','City part'],['nt','District']")
rep("c.ti=='d'?'Directory or register':'OpenStreetMap only'","c.ti=='d'?'Church list':'OpenStreetMap only'",2)
rep("const h=['name','family','directory','tradition','address','postcode','area_group','commune_or_sector','unit_id','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','church_list','tradition','address','postcode','city_part','district','district_code','languages','placed','evidence','website','latitude','longitude']")
rep("a.download='grand_geneve_churches.csv'","a.download='amsterdam_churches.csv'")
rep("'Train stations only ('","'Train and metro stations only ('")
rep("['#fb','Commune']","['#fb','City part']")
rep("(S.unit=='bor'?'Groups: ':'Areas: ')","(S.unit=='bor'?'City parts: ':'Districts: ')")
rep("'Group figures are residents-weighted means of thei","'City part figures are residents-weighted means of thei")
rep("'Eight equal groups of areas.'","'Eight equal groups of districts.'")
rep("(c.nt?esc(c.nt)+(c.nt!=c.cm?', '+esc(c.cm):'')+' ('+esc(c.b)+')':'not placed')","(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')")
FA=open('/tmp/ams/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
src=src.replace('<script src="/vendor/track.js" data-map="Geneva"></script>','<script src="/vendor/track.js" data-map="Amsterdam"></script>')
src=src.replace('<script src="d.js"></script>','<script src="d.js"></script>')
for w in ['Genève','Geneva','Gen\u00e8ve','Nyon','Swiss','Switzerland','France','French','Sirene','INSEE','commune','Commune','swisstopo','OCSTAT','Vaud','Léman']:
    for m in re.finditer(w,src):
        print('LEFT',w,repr(src[max(0,m.start()-80):m.start()+60]));break
open('/tmp/ams/site/en.html','w').write(src)
print('ok',len(src))
