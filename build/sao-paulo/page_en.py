# Build sao-paulo/index.html (English) and sao-paulo/d.js from the Amsterdam English page.
# Every change is an exact-match replacement, so a template change makes the script stop rather than drift.
import json,sys,re,os
SITE=sys.argv[1] if len(sys.argv)>1 else '/home/user/freddylaw17.github.io'
REF=SITE+'/amsterdam/index.html'
D=json.load(open('/tmp/sp/work/D.json'))
cc=D['cc'];N=len(cc);NC=sum(r[11]=='c' for r in cc);NO=sum(r[11]=='o' for r in cc);NV=sum(r[11]=='v' for r in cc)
NU=len(D['nta']['features']);NB=len(D['boro']);POP=D['meta']['pop']
fmtn=lambda x:f'{x:,}'
src=open(REF).read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit(f'match {n} (want {count}): {old[:160]}')
    src=src.replace(old,new)
def cut(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i)
    src=src[:i]+new+src[j:]
DESC=f"Free map of {fmtn(N)} churches in São Paulo, Brazil, by district, from the 2022 census address list and open maps, with income, growth and walking access."
H=f'Map of {fmtn(N)} churches in São Paulo, by district'
LDDESC=f"Free map of {fmtn(N)} mainstream Christian churches in the city of São Paulo, Brazil, for churches, parishes, mission groups and researchers planning where to serve. {fmtn(NC)} are recorded as religious establishments in the IBGE Census 2022 address list (CNEFE), {NO} come from OpenStreetMap and {fmtn(NV)} from Overture Maps, across all {NU} districts, with residents, income, favela residents, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
U='https://churchmaps.org/sao-paulo/'
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":U,"url":U,"name":H,"inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":U+"#dataset","name":"São Paulo Churches and Data","url":U,"description":LDDESC,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,
  "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},
  "spatialCoverage":{"@type":"Place","name":"City (município) of São Paulo, Brazil"},"temporalCoverage":"2010/2026",
  "distribution":[{"@type":"DataDownload","name":"sao_paulo_churches.csv","encodingFormat":"text/csv","contentUrl":U+"data/sao_paulo_churches.csv"},
   {"@type":"DataDownload","name":"sao_paulo_churches.geojson","encodingFormat":"application/geo+json","contentUrl":U+"data/sao_paulo_churches.geojson"},
   {"@type":"DataDownload","name":"sao_paulo_districts.csv","encodingFormat":"text/csv","contentUrl":U+"data/sao_paulo_districts.csv"}],
  "keywords":["churches","church map","church planting","mission","census","open data","São Paulo","igrejas"]}]}
i=src.index('<head>');j=src.index('<style>')
HEAD=f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESC}">
<link rel="canonical" href="{U}">
<link rel="alternate" hreflang="en" href="{U}"><link rel="alternate" hreflang="pt" href="{U}pt/"><link rel="alternate" hreflang="x-default" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>São Paulo church map: {fmtn(N)} churches by district | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{H}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{U}"><meta property="og:image" content="https://churchmaps.org/previews/sao-paulo.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
src=src[:i]+HEAD+src[j:]
# ---- body
cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>São Paulo Churches and Data</h1><p>A free, open map of {fmtn(N)} mainstream Christian churches in the city (município) of São Paulo, Brazil. {fmtn(NC)} are recorded as religious establishments in the IBGE Census 2022 address list (CNEFE), {NO} come from OpenStreetMap and {fmtn(NV)} from Overture Maps, across all {NU} districts in {NB} subprefectures. Area colours show residents, income, residents in favelas, growth since 2010, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census of believers. The interactive map needs JavaScript. <a href="/sao-paulo/pt/" hreflang="pt" lang="pt">Versão em português</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')
rep('Amsterdam Churches <em>and Data</em>','São Paulo Churches <em>and Data</em>')
rep(' · Amsterdam and Weesp · a sourced directory with stated gaps · 22 December 2026',' · city of São Paulo · a sourced directory with stated gaps · 23 December 2026')
rep('<a class="uxcopy langsw" id="langsw" href="/amsterdam/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">Nederlands</a>','<a class="uxcopy langsw" id="langsw" href="/sao-paulo/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>')
cut('<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census of believers.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> recorded as religious establishments in the IBGE Census 2022 address list and <span id="ns"></span> from OpenStreetMap or Overture Maps only. The census list counts small rented halls and shopfront churches as well as parish churches, and some have closed or moved since 2022. IBGE publishes no religion figures by district, so none are shown.')
rep('<option value="d">Listed by a church body or church list</option><option value="s">OpenStreetMap only</option>','<option value="c">IBGE Census 2022 address list</option><option value="o">OpenStreetMap only</option><option value="v">Overture Maps only</option>')
rep('<label class="lbl" for="fb">City part (stadsdeel)</label>','<label class="lbl" for="fb">Subprefecture</label>')
rep('<option value="building">At the church building</option><option value="address">At the address in its church list</option><option value="area">District centre (no public address)</option>','<option value="census">At the census address</option><option value="censusa">Census address, block face only</option><option value="building">At the church building (OpenStreetMap)</option><option value="osm">At the OpenStreetMap point</option><option value="listing">At the Overture Maps listing</option>')
rep('placeholder="Church or place"','placeholder="Church, street or district"')
rep('<option value="b">Sort: city part</option><option value="nt">Sort: district</option>','<option value="b">Sort: subprefecture</option><option value="nt">Sort: district</option>')
rep('On each row: the church, its family and district, and the evidence for it (a church list, or OpenStreetMap only). There is no ranking: attendance and accounts are not published.','On each row: the church, its family and district, and the evidence for it (the census address list, OpenStreetMap or Overture Maps). There is no ranking: attendance is not published.')
rep('<h2>Amsterdam data: colour the districts</h2>','<h2>São Paulo data: colour the districts</h2>')
rep('Colour the 110 districts (wijken) by',f'Colour the {NU} districts by')
rep('<option value="nta">110 districts (wijken)</option><option value="bor">9 city parts (stadsdelen), residents-weighted</option>',f'<option value="nta">{NU} districts</option><option value="bor">{NB} subprefectures, residents-weighted</option>')
rep('<option value="auto">Automatic: shown when zoomed in</option>','<option value="auto">Automatic: shown when zoomed in (faster on phones)</option>')
rep('<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label>','<label class="chk" id="wccl"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label>')
rep('The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); CBS publishes no religion figures by district, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); IBGE publishes religion only for the whole city, so the London “not Christian” part is left out.')
rep('<label class="chk"><input type="checkbox" id="xbor" checked> City part outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Subprefecture outlines</label>')
rep('<label class="chk"><input type="checkbox" id="xlab" checked> City part names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Subprefecture names (when zoomed in)</label>')
rep('<label class="chk"><input type="checkbox" id="xsub"> Train, metro and tram lines</label>','<label class="chk"><input type="checkbox" id="xsub"> Metro and train lines</label>')
rep('<option value="ada">Train and metro stations only</option>','<option value="ada">Metro and train stations</option>')
rep('Point at a station for its name. Lines and stations: © OpenStreetMap contributors.','Point at a station for its name. Lines and stations: City of São Paulo, GeoSampa.')
rep('aria-label="Map of Amsterdam districts and churches"','aria-label="Map of São Paulo districts and churches"')
# ---- app
rep("const OTHER='/amsterdam/nl/',OTHERL='Nederlandse versie',DL='data/';","const OTHER='/sao-paulo/pt/',OTHERL='Versão em português',DL='data/';")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' districts, then averaged: need (lower average income of household heads), residents per church within a 15-minute walk, and population growth 2010–2022. Higher = a larger gap. IBGE publishes religion only for the whole city, so there is no “not Christian” part','Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from the homes in the IBGE census address list, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the district, residents at the 2022 census. The census list counts small halls and large churches alike','Churches and access'],
 pop:['Residents (Census 2022)','','IBGE, Census 2022, results by district','People'],
 u15:['Aged under 15','%','IBGE, Census 2022, results by district','People'],o65:['Aged 60 or over','%','IBGE, Census 2022, results by district','People'],
 etr:['Black or mixed-race (preta or parda)','%','IBGE, Census 2022, colour or race by district. Shown to help churches know their neighbourhood; not a measure of religion or of need','People'],
 sa:['Residents in favelas and urban communities','%','IBGE, Census 2022: residents of census tracts in favelas and urban communities','Need'],
 pov:['Average monthly income of household heads','R$','IBGE, Census 2022: nominal monthly income of the person responsible for the household, average','Need'],
 med:['Median monthly income of household heads','R$','IBGE, Census 2022: nominal monthly income of the person responsible for the household, median (rounded by IBGE)','Need'],
 chg:['Residents, average change per year','%','2010–2022, IBGE Census 2010 and Census 2022 by district. Average yearly change, compounded','Growth']};
"""+src[j:]
rep("const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','chg'])")
rep("k=='med'?'€'+N0.format(Math.round(v/10)*10)","(k=='med'||k=='pov')?'R$ '+N0.format(Math.round(v/10)*10)")
# compact church table -> objects
rep("D.cong.forEach(c=>{c.L=c.lt||[]});",r"""const fold=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const NETL=D.nets.map(x=>x[LANG=='pt'?1:0]),LNM=D.langs.map(l=>LANGN[l]||l),NONAME=LANG=='pt'?'Igreja (nome não registrado)':'Igreja (name not recorded)';
{const seen={};D.cong=D.cc.map(r=>{const n=NT[r[6]];let id=r[11]+Math.abs(r[7]).toString(36)+Math.abs(r[8]).toString(36);if(seen[id])id+='-'+(++seen[id]);else seen[id]=1;
  const c={id,n:r[0]=='Igreja'?NONAME:r[0],g:r[1],dn:r[2]?NETL[r[2]-1]:'',cen:r[3]?D.cens[r[3]-1]:'',a:r[4],z:r[5]&&r[5].length==8?r[5].slice(0,5)+'-'+r[5].slice(5):(r[5]||''),ni:n.id,nt:n.n,b:n.b,r:n.r,la:r[7]/1e5,lo:r[8]/1e5,p:r[9],w:r[10],ti:r[11],osm:r[12],kb:r[13],L:r[14].map(j=>LNM[j])};
  c.fm=DEN[c.g][0];c.s=fold([c.n,c.a,c.z,c.nt,c.b,c.dn,c.cen,c.fm,c.L.join(' ')].join(' '));return c})}""")
rep("$('#nd').textContent=D.cong.filter(c=>c.ti=='d').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString(LOC);","$('#nd').textContent=D.cong.filter(c=>c.ti=='c').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti!='c').length.toLocaleString(LOC);")
rep("const LOC='en-GB',LANG='en';","const LOC='en-GB',LANG='en',LANGN={};")
rep("const SGB=[[52.285,4.75],[52.43,5.07]];","const SGB=[[-24.01,-46.83],[-23.36,-46.36]];")
rep("maxBounds:[[52.15,4.45],[52.56,5.35]],minZoom:10","maxBounds:[[-24.4,-47.3],[-23.0,-45.9]],minZoom:9,preferCanvas:true")
rep("map.attributionControl.addAttribution('Data: CBS (Statistics Netherlands), Kadaster/PDOK, © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: IBGE (Censo 2022, CNEFE), Prefeitura de São Paulo (GeoSampa), Overture Maps Foundation, © OpenStreetMap contributors (ODbL)');")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its church list or website, geocoded with the Dutch address register (BAG, PDOK Locatieserver). It may be an office or a shared hall rather than a church building.',area:'at the centre of its district, because no public meeting address was found.',none:'not placed on the map.'};",
    "const PLACED={census:'at its address point in the IBGE Census 2022 address list.',censusa:'on the block face of its address in the IBGE Census 2022 address list (no exact point was recorded).',building:'at the church building, as mapped on OpenStreetMap.',osm:'at its point on OpenStreetMap.',listing:'at its Overture Maps listing point, which may be approximate.'};")
rep("const PLN={building:'church building',address:'church list address',area:'district centre (no public address)',none:'not placed'},TITLE='Amsterdam Churches and Data';",
    "const PLN={census:'census address',censusa:'census block face',building:'church building',osm:'OpenStreetMap point',listing:'Overture listing'},TITLE='São Paulo Churches and Data';")
# church points: one canvas, markers made only when first needed, only those near the view drawn
rep("const ptLayer=L.layerGroup();\nD.cong.forEach(c=>{if(c.la==null)return;c.mk=L.circleMarker([c.la,c.lo],{pane:'ppts'});c.mk.bindTooltip(esc(c.n),{direction:'top',offset:[0,-4]});c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);openCong(c)})});",
r"""const ptLayer=L.layerGroup(),PR=L.canvas({pane:'ppts',padding:.3,tolerance:SMALLP?6:3});
function mkOf(c){if(!c.mk){c.mk=L.circleMarker([c.la,c.lo],{pane:'ppts',renderer:PR});c.mk.on('mouseover',()=>{if(!c.mk.getTooltip())c.mk.bindTooltip(esc(c.n),{direction:'top',offset:[0,-4]}).openTooltip()});c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);openCong(c)})}return c.mk}""")
rep("const SGB=[[-24.01,-46.83],[-23.36,-46.36]];","const SGB=[[-24.01,-46.83],[-23.36,-46.36]],SMALLP=matchMedia('(max-width:860px)').matches;")
rep("'churchmaps.org/amsterdam · data '","'churchmaps.org/sao-paulo · data '")
rep("a.download='amsterdam_church_map.png'","a.download='sao_paulo_church_map.png'")
rep("r=dark?(z>=13?4.5:3):(z>=13?6:4.5);F.forEach(c=>{if(c.la==null)return;","r=ptR(dark,z),BB=map.getBounds().pad(.05);F.forEach(c=>{if(c.la==null||!BB.contains([c.la,c.lo]))return;")
rep("(S.unit=='bor'?'City parts: ':'Districts: ')","(S.unit=='bor'?'Subprefectures: ':'Districts: ')")
# filters, search, sorting
rep("if(S.q){const q=S.q.toLowerCase();if(!(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.z+' '+c.dn+' '+c.fm+' '+c.L.join(' ')).toLowerCase().includes(q))return false}return true}",
    "if(S.q){if(!c.s.includes(QF))return false}return true}")
rep("function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm):String(a[k]).localeCompare(String(b[k])))||a.n.localeCompare(b.n))}",
    "const COLL=new Intl.Collator(LOC);let QF='',FKEY=null,SKEY=null,SR=[];\nfunction sorted(){const k=S.sort;if(SKEY!==k+'|'+FKEY){SR=F.slice().sort((a,b)=>(k=='g'?COLL.compare(a.fm,b.fm):COLL.compare(String(a[k]),String(b[k])))||COLL.compare(a.n,b.n));SKEY=k+'|'+FKEY}return SR}")
rep("function drawPts(){ptLayer.clearLayers();const vis=ptsVisible();const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');const z=map.getZoom();\n  if(vis){F.forEach(c=>{if(!c.mk)return;const sel=S.sel==c.id;c.mk.setStyle({radius:sel?8:dark?(z>=13?4.5:3):(z>=13?6:4.5),fillColor:dark?'#17192a':DEN[c.g][1],fillOpacity:1,color:sel?'#17192a':'#fff',weight:sel?3:1});ptLayer.addLayer(c.mk)});if(!map.hasLayer(ptLayer))map.addLayer(ptLayer)}\n  else if(map.hasLayer(ptLayer))map.removeLayer(ptLayer);",
r"""function ptR(dark,z){return dark?(z>=14?4.5:z>=13?3.5:z>=12?2.6:z>=11?1.9:1.4):(z>=14?6:z>=13?4.5:z>=12?3.4:z>=11?2.4:1.8)}
const SHOWN=new Set();
function drawPts(){const vis=ptsVisible();const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');const z=map.getZoom(),r0=ptR(dark,z),want=new Set();
  if(vis){const B=z>=11?map.getBounds().pad(.3):null;for(const c of F){if(c.la==null)continue;if(B&&!B.contains([c.la,c.lo])&&S.sel!=c.id)continue;want.add(c)}}
  for(const c of SHOWN)if(!want.has(c)){ptLayer.removeLayer(c.mk);SHOWN.delete(c)}
  for(const c of want){const sel=S.sel==c.id,k=sel?'s':(dark?'d':c.g)+r0;const m=mkOf(c);if(m._k!==k){m.setStyle({radius:sel?8:r0,fillColor:sel||dark?'#17192a':DEN[c.g][1],fillOpacity:1,color:sel?'#17192a':'#fff',weight:sel?3:(r0<2.5?.5:1)});m._k=k}if(!SHOWN.has(c)){ptLayer.addLayer(m);SHOWN.add(c)}if(sel)m.bringToFront()}
  if(vis){if(!map.hasLayer(ptLayer))map.addLayer(ptLayer)}else if(map.hasLayer(ptLayer))map.removeLayer(ptLayer);""")
rep("function render(){F=D.cong.filter(pass);","function render(){const fk=[S.den,S.tier,S.bor,S.lang,S.prec,S.q].join('\\u0001');if(fk!==FKEY){QF=fold(S.q);F=D.cong.filter(pass);FKEY=fk}")
rep("(c.ti=='d'?'Listed':'OpenStreetMap')","(c.ti=='c'?'Census':c.ti=='o'?'OpenStreetMap':'Overture')")
rep("+' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' city parts</button>","+' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' subprefectures</button>")
rep("'City part figures are residents-weighted means of their areas.'","'Subprefecture figures are residents-weighted means of their districts.'")
# cards
rep("function near(c){if(c.la==null)return[];return D.cong.filter(o=>o!==c&&o.la!=null)","function near(c){if(c.la==null)return[];return D.cong.filter(o=>o!==c&&o.la!=null&&Math.abs(o.la-c.la)<.03&&Math.abs(o.lo-c.lo)<.03)")
rep("return (ks||['sa','pov','beyond','ppc']).map(","return (ks||['pov','sa','beyond','ppc']).map(")
rep("(a[3]=='c'?' (city part average: not published for this district)':a[3]=='g'?' (Amsterdam figure: not published for this district)':a[3]=='n'?' (new district: almost no residents in 2019)':'')","''")
cut("'<dl><dt>Church list</dt>","'<div class=\"acts\"><a href=\"https://docs.google.com/forms",
 r"""'<dl><dt>Denomination or network</dt><dd>'+esc(c.dn||'not recorded in its name or census description')+'</dd><dt>Family</dt><dd>'+esc(c.fm)+' <small>('+(c.ti=='c'&&!c.kb?'from the census description':'from its name on '+(c.ti=='v'?'Overture Maps':'OpenStreetMap or Overture Maps'))+')</small></dd>'+(c.cen&&fold(c.cen)!=fold(c.n)?'<dt>Census description</dt><dd>'+esc(c.cen)+'</dd>':'')+'<dt>Address</dt><dd>'+esc(c.a?c.a+(c.z?', CEP '+c.z:''):'not given in the records')+'</dd><dt>Area</dt><dd>'+esc(c.nt)+', '+esc(c.b)+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>From the name. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='c'?'recorded as a religious establishment in the IBGE Census 2022 address list (CNEFE)'+(c.osm?', and mapped on OpenStreetMap':'')+'. Not checked on the street: it may have closed or moved since 2022':c.ti=='o'?'mapped on OpenStreetMap as a Christian place of worship; not in the census address list at this place. It may be new, or a census record under another name':'listed as a church on Overture Maps (a dataset of places from Meta and Microsoft sources), not in the census address list within 60 m. It may have opened after 2022, or be an office')+'</dd></dl>'+
  """)
rep("encodeURIComponent('Amsterdam')","encodeURIComponent('São Paulo')")
rep("'<div class=\"ednote\">Attendance and finances are not shown. Dutch churches publish them only in their own yearly charity (ANBI) reports, and this map does not estimate them.</div>'","'<div class=\"ednote\">Attendance and finances are not shown. Brazilian churches do not publish them in an open register, and this map does not estimate them.</div>'")
rep("<div class=\"tag\">District (wijk) · '+esc(n.b)+(n.b=='Weesp'?'':' · Amsterdam')+'</div>","<div class=\"tag\">District · Subprefecture '+esc(n.b)+' · '+esc(n.r)+'</div>")
rep("'<dl><dt>Residents, 1 January 2024</dt>","'<dl><dt>Residents, Census 2022</dt>")
rep("ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])","ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])")
rep("'<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in a church list, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)</h3>'+(here.length?'<ul>'+here.map(",
    "'<h3>On this map here: '+here.length.toLocaleString(LOC)+' ('+here.filter(o=>o.ti=='c').length.toLocaleString(LOC)+' in the census list, '+here.filter(o=>o.ti!='c').length+' from OpenStreetMap or Overture only)</h3>'+(here.length>200?'<p class=\"hint\">The first 200 by name. Use the Churches tab with this subprefecture, or zoom in, for the rest.</p>':'')+(here.length?'<ul>'+here.slice(0,200).map(")
rep("""'<div class="ednote">CBS publishes no religion figures by district, so this map shows no share of Christians.</div>'""","""'<div class="ednote">IBGE publishes religion only for the whole city, not by district, so this map shows no share of Christians.</div>'""")
rep("const here=D.cong.filter(c=>c.ni==n.id);","const here=D.cong.filter(c=>c.ni==n.id).sort((a,b)=>COLL.compare(a.n,b.n));")
# table
rep("['b','City part'],['nt','District']","['b','Subprefecture'],['nt','District']")
rep("const cols=[['n','Church'],['g','Family'],['t','Tradition'],","const cols=[['n','Church'],['g','Family'],['dn','Network'],")
rep("k=='ti'?(c.ti=='d'?'Church list':'OpenStreetMap only')","k=='ti'?TIN[c.ti]")
rep("$('#tcount').textContent=rows.length.toLocaleString(LOC)+' churches';","$('#tcount').textContent=rows.length.toLocaleString(LOC)+' churches'+(rows.length>TCAP?' · the first 500 are shown: filter the list, or download the CSV for all':'');")
rep("'</tr></thead><tbody>'+rows.map(c=>","'</tr></thead><tbody>'+rows.slice(0,TCAP).map(c=>")
# phones get 500 table rows; the plain-text list made by tools/seo_pages.js (run in an automated browser) gets every church
rep("let tsort=['n',1];","let tsort=['n',1],TCAP=navigator.webdriver?1e9:500;")
rep("const h=['name','family','church_list','tradition','address','postcode','city_part','district','district_code','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','denomination_or_network','census_description','address','cep','subprefecture','district','district_code','languages','placed','evidence','website','latitude','longitude']")
rep("[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],c.ti=='d'?'Church list':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.cen,c.a,c.z,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],TIN[c.ti],c.w,c.la,c.lo]")
rep("a.download='amsterdam_churches.csv'","a.download='sao_paulo_churches.csv'")
rep("const PCT=","const TIN={c:'IBGE census address list',o:'OpenStreetMap only',v:'Overture Maps only'};\nconst PCT=")
rep("['#fb','City part']","['#fb','Subprefecture']")
# findings + method
FA=open('/tmp/sp/build/fa_en.js').read()
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+FA+'\n\n'+src[j:]
# controls
rep("$('#xst').options[2].textContent='Train and metro stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Metro and train stations ('+LY.st.filter(s=>s[4]).length+')';")
rep("$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;","$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;if(!NT.some(n=>n.cc=='l'))$('#wccl').hidden=true;")
rep("map.on('zoomend',()=>{drawPts();","map.on('moveend',()=>{if(ptsVisible()||SHOWN.size)drawPts()});map.on('zoomend',()=>{")
rep("if(['d','s'].includes(p.get('t')))S.tier=p.get('t');","if(['c','o','v'].includes(p.get('t')))S.tier=p.get('t');")
rep("$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString(LOC)+' churches with a source';","$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString(LOC)+' churches with a public source';")
rep('<script src="/vendor/track.js" data-map="Amsterdam"></script>','<script src="/vendor/track.js" data-map="São Paulo"></script>')

# map position in the address, so the language button and shared links keep the same view
rep("const SHOWN=new Set();","const SHOWN=new Set();let MV=0;")
rep("const h=p.toString();history.replaceState","if(MV){const c=map.getCenter();p.set('mv',c.lat.toFixed(4)+','+c.lng.toFixed(4)+','+map.getZoom())}\n  const h=p.toString();history.replaceState")
rep("$('#wm').value=S.m;$('#wunit').value=S.unit;","{const mv=(p.get('mv')||'').split(',').map(Number);if(mv.length==3&&mv.every(isFinite)){map.setView([mv[0],mv[1]],Math.min(18,Math.max(9,mv[2])));MV=1}}\n  $('#wm').value=S.m;$('#wunit').value=S.unit;")
rep("{const a=document.getElementById('langsw');","map.on('moveend',()=>{MV=1;hash()});\n{const a=document.getElementById('langsw');")
left=[]
for w in ['Amsterdam','Weesp','CBS','wijk','stadsde','Dutch','Netherlands','PDOK','SKIN','kerktijden','city part','City part','€','Zuidoost']:
    for m in re.finditer(w,src):
        left.append((w,src[max(0,m.start()-70):m.start()+50]));break
for l in left: print('LEFT',l)
os.makedirs(SITE+'/sao-paulo',exist_ok=True)
open(SITE+'/sao-paulo/index.html','w').write(src)
DD={k:v for k,v in D.items()}
open(SITE+'/sao-paulo/d.js','w').write('const D='+json.dumps(DD,ensure_ascii=False,separators=(',',':'))+';\n')
print('ok',len(src),N)
