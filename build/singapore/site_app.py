# turn the New York app script into the Singapore one; every replacement must match once
import re,sys
src=open('/tmp/sg/nyc_app.js').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit('match %d (want %d): %s'%(n,count,old[:90]))
    src=src.replace(old,new)
def sub_fn(name,new):
    global src
    i=src.index('function '+name+'(')
    j=src.index('\nfunction ',i+5) if name!='about' else src.index('\n\n/* ---------- views',i)
    src=src[:i]+new+src[j:]
rep("const BORO=['Manhattan','Bronx','Brooklyn','Queens','Staten Island'];","const BORO=[...new Set(D.nta.features.filter(f=>f.properties.res).map(f=>f.properties.b))].sort();")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Four parts, each ranked 0–100 across the 212 subzones with 1,000 or more residents, then averaged: share not Christian (estimate), share in 1- and 2-room HDB flats, residents per church within a 15-minute walk, and growth. Higher = a larger gap. Tap a subzone for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m. Churches placed only at their subzone centre (home addresses) are included. Above 50,000 means few residents can reach any church','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from homes (HDB blocks and other residential buildings), to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the subzone, June 2025 residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chr:['Christian, % (estimate)','%','Estimated by Claude from the Census of Population 2020 and the General Household Survey 2025: national religion by ethnic group, fitted to each planning area\'s religion and ethnic totals, then applied to the subzone\'s ethnic mix. Not an official figure','Religion (estimates)'],
 cath:['Catholic, % (estimate)','%','Same method as the Christian estimate','Religion (estimates)'],
 norel:['No religion, % (estimate)','%','Same method as the Christian estimate','Religion (estimates)'],
 chrpa:['Christian, % of residents 15 and over (planning area, official)','%','General Household Survey 2025, planning-area table. The same figure for every subzone in a planning area','Religion (estimates)'],
 bud:['Buddhist or Taoist, % (estimate)','%','Same method as the Christian estimate. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 isl:['Muslim, % (estimate)','%','Same method as the Christian estimate. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 hin:['Hindu, % (estimate)','%','Same method as the Christian estimate. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 pop:['Residents (June 2025)','','Singapore Department of Statistics, residents by subzone, June 2025','People'],
 u15:['Aged under 15','%','Department of Statistics, June 2025','People'],o65:['Aged 65 or over','%','Department of Statistics, June 2025','People'],
 chi:['Chinese','%','Department of Statistics, June 2025','People'],mal:['Malay','%','Department of Statistics, June 2025','People'],ind:['Indian','%','Department of Statistics, June 2025','People'],oth:['Other ethnic groups','%','Department of Statistics, June 2025','People'],
 hdb12:['Living in 1- and 2-room HDB flats','%','Department of Statistics, June 2025, residents by type of dwelling','Need'],
 inc:['Median monthly household income from work (planning area)','$','General Household Survey 2025, read from income bands. The same figure for every subzone in a planning area','Need'],
 noemp:['Households with no one working (planning area)','%','General Household Survey 2025','Need'],
 uni:['University degree, residents 25 and over (planning area)','%','General Household Survey 2025','Need'],
 en:['English most spoken at home (planning area)','%','General Household Survey 2025, residents 5 and over','Languages at home'],zh:['Mandarin most spoken at home (planning area)','%','General Household Survey 2025','Languages at home'],
 dia:['Chinese dialects most spoken at home (planning area)','%','General Household Survey 2025','Languages at home'],ms:['Malay most spoken at home (planning area)','%','General Household Survey 2025','Languages at home'],ta:['Tamil most spoken at home (planning area)','%','General Household Survey 2025','Languages at home'],
 hdb:['Living in HDB flats','%','Department of Statistics, June 2025','Housing and growth'],condo:['Living in condominiums and other apartments','%','Department of Statistics, June 2025','Housing and growth'],landed:['Living in landed houses','%','Department of Statistics, June 2025','Housing and growth'],
 chg:['Residents, change 2020–2025','%','Department of Statistics, June 2020 and June 2025. Blank where fewer than 1,000 lived there in 2020','Housing and growth'],
 uc:['HDB blocks under construction per 1,000 residents','','Housing & Development Board building outlines (data.gov.sg), blocks under construction, counted in each subzone','Housing and growth']};
"""+src[j:]
rep("const nhLayer=L.layerGroup(),NHC='#1b7a3d';","const nhLayer=L.layerGroup(),NHC='#e8890c';")
rep("g.fillStyle='rgba(27,122,61,.75)'","g.fillStyle='rgba(232,137,12,.85)'")
rep("const PCT=new Set(['fb','pov','lep','sp','zh','ru','ko','ht','ar','hisp','blk','asn','wht','u18','o65','rent']),SURVEY=new Set(['fb','pov','lep','sp','zh','ru','ko','ht','ar','inc','u18','o65','rent']);",
    "const PCT=new Set(['beyond','chr','cath','norel','chrpa','bud','isl','hin','u15','o65','chi','mal','ind','oth','hdb12','noemp','uni','en','zh','dia','ms','ta','hdb','condo','landed','chg']),SURVEY=new Set();")
rep("m:'fb',m2:''","m:'gap',m2:''")
rep("const fmt=(k,v)=>v==null?'no figure':k=='svi'?v.toFixed(2):k=='inc'?'$'+Math.round(v).toLocaleString():k=='pop'?Math.round(v).toLocaleString():PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);",
    "const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='inc'?'S$'+Math.round(v).toLocaleString():k=='pop'?Math.round(v).toLocaleString():k=='ppc'?(v>=50000?'50,000 or more':Math.round(v).toLocaleString()):k=='chg'?(v>0?'+':'')+v.toFixed(1)+'%':PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);")
rep("const NYC=[[40.49,-74.27],[40.92,-73.69]];","const SGB=[[1.235,103.61],[1.475,104.04]];")
rep("minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[40.2,-74.7],[41.2,-73.3]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[1.0,103.3],[1.7,104.35]]")
rep("'Data: U.S. Census Bureau, CDC/ATSDR, NYC agencies, MTA, IRS, church directories, © OpenStreetMap contributors (ODbL)'","'Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)'")
rep("""borLayer.eachLayer(l=>{const n=l.feature.properties.n,c={Manhattan:[40.783,-73.966],Bronx:[40.85,-73.866],Brooklyn:[40.645,-73.95],Queens:[40.71,-73.80],'Staten Island':[40.58,-74.15]}[n]||l.getBounds().getCenter();""",
    """borLayer.eachLayer(l=>{const n=l.feature.properties.n,c=l.feature.properties.c||l.getBounds().getCenter();""")
rep("bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3])+(s[4]?' · step-free':''),{direction:'top'})","bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3]),{direction:'top'})")
rep("const SCG=['Catholic','Orthodox','Protestant and other','Seminary'],SCC=['#c0392b','#7d3c98','#1f6fb2','#17192a'],SCK=['k','o','p','m'];",
    "const SCG=['Catholic','Methodist','Anglican','Presbyterian','Seminary'],SCC=['#b23a3a','#2e8b57','#7d3c98','#0f7c86','#17192a'],SCK=['k','m','e','p','y'];")
rep("""LY.sch.forEach(s=>{if(!scShown(s))return;const sem=s[3]==3;""","""LY.sch.forEach(s=>{if(!scShown(s))return;const sem=s[3]==4;""")
rep("""    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[4])+(sem?'<br>Seminary, accredited by the Association of Theological Schools':'<br>Grades '+esc(s[5])+' · '+Number(s[6]).toLocaleString()+' pupils on 1 Oct 2025'+(s[8]?'<br>The state lists it as Independent; Christian by its own answer to the federal survey':''))+'<br>'+esc(s[7]),{direction:'top'}).addTo(scLayer)});scLayer.addTo(map)}""",
    """    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+(sem?'Theological college, seminary or Bible school; a registered charity':esc(s[4])+' school · '+esc(s[5])+'<br>'+esc(SCG[s[3]])+' by its name and history')+'<br>Postcode '+esc(s[6]),{direction:'top'}).addTo(scLayer)});scLayer.addTo(map)}""")
rep("function nhShown(s){const v=$('#xnh').value;return v=='b'||(v=='n'&&!s[4])||(v=='g'&&s[4])}","function nhShown(s){return $('#xnh').value=='b'}")
rep("function nhR(s){return Math.max(3,Math.min(16,Math.sqrt(s[3])*(map.getZoom()>=13?.62:.42)))}","function nhR(s){return map.getZoom()>=14?6:map.getZoom()>=12?4:2.5}")
rep("""    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+s[3].toLocaleString()+' homes added'+(s[6]?' by altering a building':' in a new building')+'<br>'+(s[4]?'Permit issued '+s[5]+', not complete':'Completed '+s[5])+'<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' shown within 500 m':'No church shown within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""",
    """    .bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""")
i=src.index("const nyLayer=");j=src.index("\n",i);src=src[:i]+src[j+1:]
rep("[['#fd','Family'],['#ft','Evidence'],['#fb','Borough'],['#fl','Language'],['#fp','Placed']]","[['#fd','Family'],['#ft','Evidence'],['#fb','Planning area'],['#fl','Language'],['#fp','Placed']]")
i=src.index("  if($('#xny').checked){g.fillStyle");j=src.index("\n",i);src=src[:i]+src[j+1:]
rep("if(s[3]==3)g.rotate(Math.PI/4)","if(s[3]==4)g.rotate(Math.PI/4)")
rep("""Object.entries({Manhattan:[-73.966,40.783],Bronx:[-73.866,40.85],Brooklyn:[-73.95,40.645],Queens:[-73.80,40.71],'Staten Island':[-74.15,40.58]}).forEach(([n,c])=>{const p=P(c);""","""D.boro.forEach(f=>{const n=f.properties.n,c=[f.properties.c[1],f.properties.c[0]],p=P(c);""")
rep("(S.unit=='bor'?'Boroughs: ':'Neighbourhoods: ')","(S.unit=='bor'?'Planning areas: ':'Subzones: ')")
rep("g.fillText('New York Churches and New York Data',x0+10,y0+20)","g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)")
rep("'churchmaps.org/nyc · data '","'churchmaps.org/singapore · data '")
rep("a.download='nyc_church_map.png'","a.download='singapore_church_map.png'")
rep("function fit(){map.fitBounds(NYC,","function fit(){map.fitBounds(SGB,")
rep("esc(c.nt||('ZIP '+c.z))+', '+esc(c.b)","esc(c.nt||'not placed')+(c.b?', '+esc(c.b):'')")
rep("(c.ti=='d'?'directory':'two records')","(c.ti=='d'?'register':'OpenStreetMap')")
rep("'<span><i class=\"sq\" style=\"background:#d4d7de\"></i>park, airport, cemetery</span>'","'<span><i class=\"sq\" style=\"background:#d4d7de\"></i>few or no residents</span>'")
rep("'<span><i style=\"background:#fff;border-color:#17192a\"></i>subway station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'")
rep("""($('#xny').checked?'<span><i class="sq" style="background:#0f7c86"></i>public housing</span>':'')+($('#xnh').value&&$('#xnh').value!='g'?'<span><i style="background:#1b7a3d"></i>homes completed 2021–2025</span>':'')+($('#xnh').value&&$('#xnh').value!='n'?'<span><i style="background:#fff;border:2px solid #1b7a3d"></i>homes with a permit</span>':'')""",
    """($('#xnh').value?'<span><i style="background:#e8890c"></i>HDB block under construction</span>':'')""")
rep("""'<span><i class="sq" style="background:'+SCC[i]+(i==3?';transform:rotate(45deg)':'')+'"></i>'+(i==3?'seminary':(i==2?'Protestant, other Christian':n)+' school')+'</span>'""",
    """'<span><i class="sq" style="background:'+SCC[i]+(i==4?';transform:rotate(45deg)':'')+'"></i>'+(i==4?'seminary or Bible college':n+' school')+'</span>'""")
rep("""'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">197 neighbourhoods</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">5 boroughs</button></div>'""",
    """'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length+' subzones</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' planning areas</button></div>'""")
rep("(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Borough figures are residents-weighted means.')","(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')")
rep("(S.unit!='nta'?' (neighbourhoods only)':'')","(S.unit!='nta'?' (subzones only)':'')")
rep("Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length+' neighbourhoods the two","Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two")
rep("aria-label=\"Each dot is a neighbourhood:","aria-label=\"Each dot is a subzone:")
rep("""'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> few churches on both counts. A fact about the records and the neighbourhood together, not proof of a gap.</div>'""",
    """'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> subzones in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its four parts. A place to look, not proof of a gap.</div>'""")
rep("[Math.hypot((o.la-c.la)*111320,(o.lo-c.lo)*84400),o]","[Math.hypot((o.la-c.la)*110574,(o.lo-c.lo)*111300),o]")
rep("(ks||['fb','pov','lep','svi','inc'])","(ks||['chr','hdb12','inc','beyond','ppc'])")
rep("(a[1]!=null?' ± '+(k=='inc'?'$'+Math.round(a[1]).toLocaleString():a[1].toFixed(1)):'')+(a[2]?'':' (too uncertain)')","(a[2]?'':' (too few residents)')")
rep("""'<dl><dt>Body</dt><dd>'+esc(c.dn||'not on any directory collected so far')+(c.al?'; also listed by '+esc(c.al):'')+'</dd>""","""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found on the charity register under this name')+'</dd>""")
rep("""'</dd><dt>Address</dt><dd>'+esc(c.a||'not given in the records')+'</dd><dt>Area</dt><dd>'+esc(c.nt||'not placed')+', '+esc(c.b)+'</dd>'""",
    """'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address is a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' subzone, '+esc(c.b):'not placed')+'</dd>'""")
rep("""'<dt>Placed</dt><dd>'+({building:'on the church\\'s own tax lot',address:'at the directory address or a neighbouring religious lot',zip:'by ZIP code only; no map point yet'}[c.p])+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'on the body\\'s own public list; not checked on the street':'no directory collected so far lists it. Shown because independent records agree: '+esc(c.ev)+'. Name as written in '+esc(c.ns)+'. It may be a second building, or a congregation that has moved or closed')+'</dd></dl>'""",
    """'<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+(c.p=='none'&&c.off?' The registered address is a denominational office, not a place of worship.':'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a registered charity on the Commissioner of Charities register (religious sector, Christianity); not checked on the street':'not found on the charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may belong to a registered church under another name, or have moved or closed')+'</dd></dl>'""")
rep("encodeURIComponent('New York 紐約')","encodeURIComponent('Singapore 新加坡')")
rep("(n?'<h3>Its neighbourhood: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')","(n&&n.res?'<h3>Its subzone: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')")
rep("""'<div class="ednote">Attendance, founding year and finances are not shown: no public source gives them for New York churches, and this map does not estimate them.</div>'""",
    """'<div class="ednote">Attendance and finances are not shown. Charity accounts sit behind a Singpass login on the Charity Portal, no attendance figures are published, and this map does not estimate them.</div>'""")
rep("' in the middle New York neighbourhood'","' in the middle Singapore subzone'")
rep("""function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.nt==n.n);""","""function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.nt==n.n&&c.b==n.b);""")
i=src.index("  $('#card').innerHTML='<button class=\"x\" aria-label=\"Close\">×</button><div class=\"tag\">Neighbourhood");j=src.index("  $('#card').hidden=false;const z=$('#zoomnta')",i)
src=src[:i]+r"""  const gr=n.gr,NG=D.gap.n;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">Subzone · '+esc(n.b)+' planning area</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents, June 2025</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','chr','cath','norel','chi','mal','ind','u15','o65','hdb','hdb12','condo','landed','inc','uc'])+'</dl>'+
   '<h3>Churches and access</h3><dl><dt>Churches on this map</dt><dd>'+here.length+' ('+fmt('ch',n.m.ch[0])+' per 10,000 residents)</dd><dt>Residents per church within a 15-minute walk</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd><dt>No listed church within a 15-minute walk</dt><dd>'+fmt('beyond',n.m.beyond[0])+' of residents</dd></dl>'+
   (gr?'<h3>Church Presence Gap Index</h3><dl><dt>Score</dt><dd>'+n.m.gap[0].toFixed(1)+' of 100</dd><dt>Rank</dt><dd>'+gr[0]+' of '+NG+' (1 = largest gap)</dd><dt>Rank range</dt><dd>'+gr[1]+'–'+gr[2]+' under 90% of 1,000 random weightings</dd><dt>Parts (0–100)</dt><dd>not Christian '+gr[3][0]+' · need '+gr[3][1]+' · residents per church '+gr[3][2]+' · growth '+gr[3][3]+'</dd>'+(n.cc=='l'?'<dt>Reading</dt><dd>In the top fifth under at least 95% of weightings</dd>':'')+'</dl>':'<p class="hint">Not ranked: fewer than 1,000 residents.</p>')+
   '<div class="acts"><button id="zoomnta">Zoom to this subzone</button></div>'+
   '<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' on the charity register, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, schools and offices.</p>')+
   '<div class="ednote">Religion figures for a subzone are estimates built from official planning-area and national tables, not counts. Planning-area figures are the same for every subzone in the area.</div>':'<p>Few or no residents (fewer than 100 in June 2025): industrial, business, nature or military land.</p>');
"""+src[j:]
rep("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Borough'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];")
rep("k=='ti'?(c.ti=='d'?'official directory':'two records: '+c.ev):c[k]||''","k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''")
rep("const h=['name','family','body','tradition','tradition_basis','address','zip','borough','neighbourhood','languages','placed','evidence','website','source'];","const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];")
rep("[c.n,c.fm,c.dn,c.t,c.tb,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'official directory':c.ev,c.w,c.u]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]")
rep("a.download='nyc_churches.csv'","a.download='singapore_churches.csv'")
rep("$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};$('#xny').onchange=e=>{e.target.checked?nyLayer.addTo(map):map.removeLayer(nyLayer);legend();hash()};",
    "$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};")
rep("$('#xst').options[2].textContent='Step-free stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';")
rep("{const o=$('#xnh').options,c=i=>LY.hs.filter(s=>s[4]==i).length;o[1].textContent='Completed 2021–2025 ('+c(0).toLocaleString()+' buildings)';o[2].textContent='With a permit, not complete ('+c(1)+')'}",
    "$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString()+')';")
rep("{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and seminaries';o[2].textContent='Catholic schools ('+c(0)+')';o[3].textContent='Orthodox schools ('+c(1)+')';o[4].textContent='Protestant and other Christian schools ('+c(2)+')';o[5].textContent='Seminaries ('+c(3)+')'}",
    "{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic schools ('+c(0)+')';o[3].textContent='Methodist schools ('+c(1)+')';o[4].textContent='Anglican schools ('+c(2)+')';o[5].textContent='Presbyterian schools ('+c(3)+')';o[6].textContent='Seminaries and Bible colleges ('+c(4)+')'}")
rep("map.on('zoomend',()=>{drawPts();","map.on('zoomend',()=>{drawPts();labZ();")
rep("if(S.m!='fb')p.set('m',S.m)","if(S.m!='gap')p.set('m',S.m)")
rep("({all:'t',ada:'a'}[$('#xst').value]||'')+($('#xny').checked?'h':'')+$('#xsc').value+$('#xnh').value","({all:'t',ada:'a'}[$('#xst').value]||'')+$('#xsc').value+$('#xnh').value")
rep("if(ly.includes('h')){$('#xny').checked=true;nyLayer.addTo(map)}{const k=['b','n','g'].find(x=>ly.includes(x));if(k){$('#xnh').value=k;drawNh()}}{const k=['c','k','o','p','m'].find(x=>ly.includes(x));",
    "if(ly.includes('b')){$('#xnh').value='b';drawNh()}{const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));")
rep("$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString()+' New York churches with a source';","$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString()+' Singapore churches with a source';")
# label layer by zoom, placed lookups
rep("const ptLayer=L.layerGroup();","""function labZ(){if(!$('#xlab').checked)return;const z=map.getZoom()>=12;if(z&&!map.hasLayer(labLayer))labLayer.addTo(map);if(!z&&map.hasLayer(labLayer))map.removeLayer(labLayer)}labZ();
const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its street address (house number on OpenStreetMap).',postcode:'at its postcode (OpenStreetMap address with that postcode).',street:'approximate: on its street, at the house nearest its postcode area or the middle of a short street. In a test on 193 churches with a known building the first method was a median 220 m off.','postcode area':'approximate: at the middle of nearby postcodes.',area:'at the centre of its subzone, because the registered address is a home and is not shown.',none:'not placed on the map.'};
const ptLayer=L.layerGroup();""")
rep("$('#xbor').onchange=e=>e.target.checked?borLayer.addTo(map):map.removeLayer(borLayer);$('#xlab').onchange=e=>e.target.checked?labLayer.addTo(map):map.removeLayer(labLayer);",
    "$('#xbor').onchange=e=>e.target.checked?borLayer.addTo(map):map.removeLayer(borLayer);$('#xlab').onchange=e=>{if(e.target.checked)labZ();else map.removeLayer(labLayer)};")
rep("const labLayer=L.layerGroup().addTo(map);","const labLayer=L.layerGroup();")
# NCCS directory evidence type ti='n' (22 Dec 2026)
rep("<dt>Evidence</dt><dd>'+(c.ti=='d'?","<dt>Evidence</dt><dd>'+(c.ti=='n'?'listed by the National Council of Churches of Singapore (member list and its online church directory); not on the charity register under this name, and not checked on the street':c.ti=='d'?")
n=src.count("c.ti=='d'?'charity register':'OpenStreetMap only'")
src=src.replace("c.ti=='d'?'charity register':'OpenStreetMap only'","(c.ti=='d'?'charity register':c.ti=='n'?'NCCS directory':'OpenStreetMap only')")
print('evidence label replaced',n)
rep("here.filter(o=>o.ti=='s').length+' OpenStreetMap only)</h3>'","here.filter(o=>o.ti=='s').length+' OpenStreetMap only'+(here.some(o=>o.ti=='n')?', '+here.filter(o=>o.ti=='n').length+' NCCS directory':'')+')</h3>'")
rep("$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString();","$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString();if($('#nn'))$('#nn').textContent=D.cong.filter(c=>c.ti=='n').length.toLocaleString();")

# denomination / network row (22 Dec 2026)
rep("<dt>Tradition</dt>","<dt>Denomination or network</dt><dd>'+esc(c.dm||'none found: independent, or not yet known')+(c.ds?' <small>(source: '+esc(c.ds)+')</small>':'')+'</dd><dt>Tradition</dt>")
rep("+' '+c.dn+' '+c.fm+' '","+' '+c.dn+' '+c.fm+' '+(c.dm||'')+' '")
open('/tmp/sg/site/app_base.js','w').write(src)
print('ok',len(src))
