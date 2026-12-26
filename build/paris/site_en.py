# turn the Singapore app (live page) into the Paris app, English
import re,sys,json
src=open('/tmp/pa/site/app.js').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    if n!=count: sys.exit('match %d (want %d): %s'%(n,count,old[:100]))
    src=src.replace(old,new)
rep("const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));","const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));")
i=src.index('const MEAS={');j=src.index('const PCT=')
src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' neighbourhoods with 1,000 or more residents, then averaged: poverty rate, residents per church within a 15-minute walk, and population growth 2016–2022. Higher = a larger gap. France counts no religion in its census, so there is no “not Christian” part. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment: about 1,200 m on foot, taken as 975 m in a straight line in Paris and 895 m in the inner ring (street-network detour measured on OpenStreetMap). Above 50,000 means few residents can reach any church','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','About 1,200 m on foot (975 m in a straight line in Paris, 895 m in the inner ring), from residents spread evenly over each neighbourhood, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, 2022 census residents. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (2022 census)','','INSEE, population census 2022, IRIS table','People'],
 u15:['Aged under 15','%','INSEE, census 2022','People'],o65:['Aged 65 or over','%','INSEE, census 2022','People'],
 imm:['Immigrants (born abroad, not French at birth)','%','INSEE, census 2022. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 etr:['Foreign nationals','%','INSEE, census 2022','People'],
 pov:['Poverty rate (60% of median income)','%','INSEE Filosofi 2021, disposable income. Where INSEE withholds the figure for a small neighbourhood, the commune average is used and marked','Need'],
 med:['Median disposable income per consumption unit, per year','€','INSEE Filosofi 2021','Need'],
 hlm:['Households in social housing (HLM)','%','INSEE, census 2022, main homes rented from an HLM landlord','Need'],
 own:['Households owning their home','%','INSEE, census 2022','Housing and growth'],
 chg:['Residents, change 2016–2022','%','INSEE, census 2016 and 2022 IRIS tables. Blank where fewer than 500 lived there in 2016. A few neighbourhoods were redrawn between the two dates','Housing and growth']};
"""+src[j:]
rep("const PCT=new Set(['beyond','chr','cath','norel','chrpa','bud','isl','hin','u15','o65','chi','mal','ind','oth','hdb12','noemp','uni','en','zh','dia','ms','ta','hdb','condo','landed','chg']),SURVEY=new Set();",
    "const PCT=new Set(['beyond','u15','o65','imm','etr','pov','hlm','own','chg']),SURVEY=new Set();const N1=new Intl.NumberFormat(LOC,{minimumFractionDigits:1,maximumFractionDigits:1}),N0=new Intl.NumberFormat(LOC,{maximumFractionDigits:0});")
rep("const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='inc'?'S$'+Math.round(v).toLocaleString():k=='pop'?Math.round(v).toLocaleString():k=='ppc'?(v>=50000?'50,000 or more':Math.round(v).toLocaleString()):k=='chg'?(v>0?'+':'')+v.toFixed(1)+'%':PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);",
    "const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='med'?'€'+N0.format(Math.round(v/10)*10):k=='pop'?N0.format(Math.round(v)):k=='ppc'?(v>=50000?'50,000 or more':N0.format(Math.round(v))):k=='chg'?(v>0?'+':'')+N1.format(v)+'%':PCT.has(k)?N1.format(v)+'%':N1.format(v);")
rep("const SGB=[[1.235,103.61],[1.475,104.04]];","const SGB=[[48.70,2.17],[49.01,2.60]];")
rep("minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[1.0,103.3],[1.7,104.35]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.45,1.8],[49.25,2.95]]")
rep("'Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)'","'Data: INSEE (census 2022, Filosofi 2021, Sirene), IGN, Île-de-France Mobilités, Région Île-de-France (Licence Ouverte), © OpenStreetMap contributors (ODbL)'")
rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its street address (house number on OpenStreetMap).',postcode:'at its postcode (OpenStreetMap address with that postcode).',street:'approximate: on its street, at the house nearest its postcode area or the middle of a short street. In a test on 193 churches with a known building the first method was a median 220 m off.','postcode area':'approximate: at the middle of nearby postcodes.',area:'at the centre of its subzone, because the registered address is a home and is not shown.',none:'not placed on the map.'};",
    "const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address of its registered site in Sirene, as geocoded by INSEE. It may be an office rather than the hall where the church meets.',area:'at the centre of its neighbourhood, because the registered address is a private home or flat and is not shown.',none:'not placed on the map.'};")
# new stations layer
rep("""    .bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""",
    """    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3])+' · new station, works under way<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}""")
rep("[['#fd','Family'],['#ft','Evidence'],['#fb','Planning area'],['#fl','Language'],['#fp','Placed']]","[['#fd','Family'],['#ft','Evidence'],['#fb','Commune'],['#fl','Language'],['#fp','Placed']]")
rep("(S.unit=='bor'?'Planning areas: ':'Subzones: ')","(S.unit=='bor'?'Communes: ':'Neighbourhoods: ')")
rep("g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)","g.fillText(TITLE,x0+10,y0+20)")
rep("'churchmaps.org/singapore · data '","'churchmaps.org/paris · data '")
rep("a.download='singapore_church_map.png'","a.download='paris_church_map.png'")
rep("(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?'Sirene':'OpenStreetMap')")
rep("'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>station</span>'")
rep("'<span><i style=\"background:#e8890c\"></i>HDB block under construction</span>'","'<span><i style=\"background:#e8890c\"></i>new station, works under way</span>'")
rep("(S.unit!='nta'?' (subzones only)':'')","(S.unit!='nta'?' (neighbourhoods only)':'')")
rep("""'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length+' subzones</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' planning areas</button></div>'""",
    """'<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length.toLocaleString(LOC)+' neighbourhoods</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' communes</button></div>'""")
rep("(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')","(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Commune figures are residents-weighted means of their neighbourhoods.')")
rep("Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two","Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length.toLocaleString(LOC)+' neighbourhoods the two")
rep("aria-label=\"Each dot is a subzone:","aria-label=\"Each dot is a neighbourhood:")
rep("""'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> subzones in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its four parts. A place to look, not proof of a gap.</div>'""",
    """'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> neighbourhoods in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its three parts. A place to look, not proof of a gap.</div>'""")
rep("(ks||['chr','hdb12','inc','beyond','ppc'])","(ks||['pov','hlm','beyond','ppc'])")
rep("(a[2]?'':' (too few residents)')","(a[3]=='c'?' (commune average: withheld for this neighbourhood)':'')")
rep("const n=ntaByName[c.nt];","const n=NT.find(x=>x.id==c.ni);")
rep("""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found on the charity register under this name')+'</dd>""","""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found in the Sirene register of religious organisations under this name')+'</dd>""")
rep("""'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address is a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' subzone, '+esc(c.b):'not placed')+'</dd>'""",
    """'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address is a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' neighbourhood, '+esc(c.b):'not placed')+'</dd>'""")
rep("""(c.ti=='d'?'a registered charity on the Commissioner of Charities register (religious sector, Christianity); not checked on the street':'not found on the charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may belong to a registered church under another name, or have moved or closed')""",
    """(c.ti=='d'?'a religious association in the INSEE Sirene register (activity 94.91Z, religious organisations), active in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found in the Sirene register under this name. Shown because OpenStreetMap maps it as a Christian place of worship.'+(c.g=='C'?' Catholic parishes outside Paris belong to their diocese\\'s association and are not registered one by one.':' It may belong to a registered church under another name, or have moved or closed'))""")
rep("encodeURIComponent('Singapore 新加坡')","encodeURIComponent('Paris')")
rep("(n&&n.res?'<h3>Its subzone: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')","(n&&n.res?'<h3>Its neighbourhood: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')")
rep("""'<div class="ednote">Attendance and finances are not shown. Charity accounts sit behind a Singpass login on the Charity Portal, no attendance figures are published, and this map does not estimate them.</div>'""",
    """'<div class="ednote">Attendance and finances are not shown. French religious associations do not publish them in an open register, and this map does not estimate them.</div>'""")
rep("' in the middle Singapore subzone'","' in the middle neighbourhood'")
rep("""const here=D.cong.filter(c=>c.nt==n.n&&c.b==n.b);""","""const here=D.cong.filter(c=>c.ni==n.id);""")
i=src.index("  $('#card').innerHTML='<button class=\"x\" aria-label=\"Close\">×</button><div class=\"tag\">Subzone");j=src.index("  $('#card').hidden=false;const z=$('#zoomnta')",i)
src=src[:i]+r"""  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">Neighbourhood (IRIS '+esc(n.id)+') · '+esc(n.b)+'</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents, 2022 census</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','imm','etr','pov','med','hlm','own'])+'</dl>'+
   '<h3>Churches and access</h3><dl><dt>Churches on this map</dt><dd>'+here.length+' ('+fmt('ch',n.m.ch[0])+' per 10,000 residents)</dd><dt>Residents per church within a 15-minute walk</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd><dt>No listed church within a 15-minute walk</dt><dd>'+fmt('beyond',n.m.beyond[0])+' of residents</dd></dl>'+
   (gr?'<h3>Church Presence Gap Index</h3><dl><dt>Score</dt><dd>'+N1.format(n.m.gap[0])+' of 100</dd><dt>Rank</dt><dd>'+gr[0].toLocaleString(LOC)+' of '+NG.toLocaleString(LOC)+' (1 = largest gap)</dd><dt>Rank range</dt><dd>'+gr[1].toLocaleString(LOC)+'–'+gr[2].toLocaleString(LOC)+' under 90% of 1,000 random weightings</dd><dt>Parts (0–100)</dt><dd>poverty '+gr[3][0]+' · residents per church '+gr[3][1]+' · growth '+gr[3][2]+'</dd>'+(n.cc=='l'?'<dt>Reading</dt><dd>In the top fifth under at least 95% of weightings</dd>':'')+'</dl>':'<p class="hint">Not ranked: fewer than 1,000 residents.</p>')+
   '<div class="acts"><button id="zoomnta">Zoom to this neighbourhood</button></div>'+
   '<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in the Sirene register, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, shops and offices.</p>')+
   '<div class="ednote">France\u2019s census asks no question on religion, so this map shows no share of Christians. The neighbourhood is an IRIS, INSEE\u2019s unit of about 2,000 residents.</div>':'<p>Few or no residents (fewer than 100 at the 2022 census): parks, woods, business or industrial land.</p>');
"""+src[j:]
rep("const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Commune'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];")
rep("k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'Sirene register':'OpenStreetMap only'):k=='p'?PLN[c.p]:c[k]||''")
rep("const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];","const h=['name','family','register','tradition','address','postcode','commune','neighbourhood','iris','languages','placed','evidence','website','latitude','longitude'];")
rep("[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],c.ti=='d'?'Sirene register':'OpenStreetMap only',c.w,c.la,c.lo]")
rep("a.download='singapore_churches.csv'","a.download='paris_churches.csv'")
rep("$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Métro and RER only ('+LY.st.filter(s=>s[4]).length+')';")
rep("$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString()+')';","$('#xnh').options[1].textContent='New stations, works under way ('+LY.hs.length+')';")
rep("$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString()+' Singapore churches with a source';","$('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString(LOC)+' churches with a source';")
rep("const ptLayer=L.layerGroup();","const PLN={building:'church building',address:'register address',area:'neighbourhood centre (home address withheld)',none:'not placed'},TITLE='Paris Churches and Paris Data';\nconst ptLayer=L.layerGroup();")
# number locale
src=src.replace(".toLocaleString()",".toLocaleString(LOC)")
# findings + about are written per language
i=src.index('function findings(');k=src.index('\n\n/* ---------- views',i)
src=src[:i]+'/*FINDINGS_ABOUT*/'+src[k:]
for bad in ['Singapore','HDB','subzone','Subzone','planning area','Planning area','charity','Charity']:
    for m in re.finditer(bad,src): print('still has',bad,src[max(0,m.start()-70):m.start()+50].replace('\n',' '))
open('/tmp/pa/site/app_en.js','w').write(src)
print('ok',len(src))
