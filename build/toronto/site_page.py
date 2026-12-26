# Build toronto/index.html from the Singapore page (same layout and app), with Toronto text, data and layers.
import json,sys,re,os,csv
R='/home/user/site/'
sg=open(R+'singapore/index.html').read()
D=json.load(open('/tmp/tor/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NA=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n'];TOPK=D['gap']['topk']
VER='1.0';DATE='22 December 2026';ISO='2026-12-22'
b0=sg.index('<body');b1=sg.index('<script>/* @preserve')
body=sg[b0:b1]
i=sg.index('\nconst D=');j=sg.index(';\n',i);k=sg.index('</script>',j)
app=sg[j+2:k]
li=sg.index('<script>/* @preserve');lj=sg.index('</script>',li)+9
leaflet=sg[li:lj]
style=sg[sg.index('<style'):b0]
def rep(src,old,new,cnt=1):
    n=src.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:100]))
    return src.replace(old,new)
def cut(src,a,b,new,inc_b=True):
    x=src.index(a);y=src.index(b,x)+(len(b) if inc_b else 0)
    return src[:x]+new+src[y:]
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Toronto Churches and Toronto Data</h1><p>A free, open map of {N:,} churches with a public source across the City of Toronto's {NA} neighbourhoods and {NB} former cities: {ND:,} registered with the Canada Revenue Agency as charities and {NS} from OpenStreetMap only. Neighbourhood colours show residents and their religion in the 2021 Census, languages at home, low income, planned homes, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/nyc/">New York church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=re.sub(r'<h1 class="title">Singapore Churches and <em>Singapore Data</em>\s*<span class="pv">Version [0-9.]+</span>',f'<h1 class="title">Toronto Churches and <em>Toronto Data</em> <span class="pv">Version {VER}</span>',body)
assert 'Toronto Churches and <em>' in body
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> registered charities (Canada Revenue Agency) and <span id="ns"></span> from OpenStreetMap only. Some churches are still missing, and some registered congregations may have stopped meeting. Many churches meet in schools, plazas and offices under another name. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Charity register</option><option value="s">OpenStreetMap only</option>','<option value="d">CRA charity register</option><option value="s">OpenStreetMap only</option>')
body=rep(body,'<label class="lbl" for="fb">Planning area</label>','<label class="lbl" for="fb">Former city</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the registered address</option><option value="area">Neighbourhood centre (address not shown)</option></select>')
body=rep(body,'<option value="b">Sort: planning area</option><option value="nt">Sort: subzone</option>','<option value="b">Sort: former city</option><option value="nt">Sort: neighbourhood</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and local area, and the evidence for it (the CRA charity register, or OpenStreetMap only). There is no ranking: attendance is not published.</span>')
body=rep(body,'<h2>Singapore data: colour the subzones</h2>','<h2>Toronto data: colour the neighbourhoods</h2>')
body=re.sub(r'<label class="lbl" for="wm">Colour the \d+ residential subzones by</label>',f'<label class="lbl" for="wm">Colour the {NA} neighbourhoods by</label>',body)
body=rep(body,'<div class="hint">Outlines the subzones in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">Outlines the neighbourhoods in the highest quarter on both measures, and shows how closely the two go together.</div>')
body=cut(body,'<option value="nta">','</option><option value="bor">',f'<option value="nta">{NALL} neighbourhoods (City of Toronto)</option><option value="bor">',inc_b=True)
body=re.sub(r'<option value="bor">55 planning areas \(residents-weighted\)</option>',f'<option value="bor">{NB} former cities (residents-weighted)</option>',body)
assert f'{NB} former cities (residents-weighted)' in body
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> neighbourhoods that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a neighbourhood to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map: four parts with equal weight (not Christian, low income, residents per church within a 15-minute walk, planned homes). Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Former city outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Former city names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Subway, LRT, GO and UP Express lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Subway stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools and theological colleges</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic schools</option><option value="e">Catholic independent schools</option><option value="o">Other Christian independent schools</option><option value="y">Theological colleges</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap lines and stations; City of Toronto school locations (Catholic means a Toronto Catholic District School Board or French Catholic board school; an independent school counts as Christian when its name says so, so some are missing).</div>
    </div></div>
  '''+body[j:]
body=rep(body,'aria-label="Map of Singapore subzones and churches"','aria-label="Map of Toronto neighbourhoods and churches"')
body=rep(body,'aria-label="Details of the selected church or subzone"','aria-label="Details of the selected church or neighbourhood"')
bad=[m.start() for m in re.finditer('Singapore|ubzone|lanning area|HDB',body.replace('<a href="/singapore/">Singapore church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Four parts, each ranked 0–100 across the NGAP neighbourhoods, then averaged: share not Christian (2021 Census), low income (LIM-AT, 2021 Census), residents per church within a 15-minute walk, and planned homes per 100 residents (City Planning development pipeline). Higher = a larger gap. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from where people live. Churches placed at a neighbourhood centre are included. Above 20,000 means few residents can reach any church on this map','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from residential buildings, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, 2021 Census residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chr:['Christian, %','%','2021 Census, religion (residents in private households)','Religion (2021 Census)'],
 cath:['Catholic, %','%','2021 Census','Religion (2021 Census)'],ang:['Anglican, %','%','2021 Census','Religion (2021 Census)'],
 orth:['Christian Orthodox, %','%','2021 Census','Religion (2021 Census)'],unit:['United Church, %','%','2021 Census','Religion (2021 Census)'],
 prot:['Other named Christian traditions, %','%','2021 Census: Christian with a named tradition other than Catholic, Anglican, Orthodox, Jehovah\'s Witness and Latter Day Saints','Religion (2021 Census)'],
 cnos:['"Christian" with no tradition named, %','%','2021 Census, Christian n.o.s. Many people in independent and evangelical churches answer this way','Religion (2021 Census)'],
 pent:['Pentecostal and other Charismatic, %','%','2021 Census. Undercounts: many answer "Christian" only','Religion (2021 Census)'],
 bap:['Baptist, %','%','2021 Census','Religion (2021 Census)'],pres:['Presbyterian, %','%','2021 Census','Religion (2021 Census)'],
 norel:['No religion and secular perspectives, %','%','2021 Census','Religion (2021 Census)'],
 isl:['Muslim, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 hin:['Hindu, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 bud:['Buddhist, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 sik:['Sikh, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 jud:['Jewish, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 pop:['Residents (2021 Census)','','2021 Census, residents in private households (25% sample), City of Toronto neighbourhood profiles','People'],
 u15:['Aged under 15','%','2021 Census','People'],o65:['Aged 65 or over','%','2021 Census','People'],
 imm:['Immigrants','%','2021 Census, immigrant status','People'],rec:['Arrived in Canada 2016–2021','%','2021 Census, share of immigrants who arrived in 2016–2021','People'],
 vm:['Visible minority','%','2021 Census (the census term)','People'],blk:['Black','%','2021 Census, visible minority groups','People'],indg:['Indigenous identity','%','2021 Census','People'],
 olang:['Language other than English or French most often at home','%','2021 Census, single answers','Languages at home'],
 man:['Mandarin at home','%','2021 Census, language spoken most often at home','Languages at home'],can:['Cantonese at home','%','2021 Census','Languages at home'],tag:['Tagalog (Filipino) at home','%','2021 Census','Languages at home'],
 tam:['Tamil at home','%','2021 Census','Languages at home'],pun:['Punjabi at home','%','2021 Census','Languages at home'],per:['Persian at home','%','2021 Census','Languages at home'],
 spa:['Spanish at home','%','2021 Census','Languages at home'],por:['Portuguese at home','%','2021 Census','Languages at home'],ita:['Italian at home','%','2021 Census','Languages at home'],
 kor:['Korean at home','%','2021 Census','Languages at home'],rus:['Russian at home','%','2021 Census','Languages at home'],urd:['Urdu at home','%','2021 Census','Languages at home'],
 ara:['Arabic at home','%','2021 Census','Languages at home'],ben:['Bengali at home','%','2021 Census','Languages at home'],guj:['Gujarati at home','%','2021 Census','Languages at home'],
 vie:['Vietnamese at home','%','2021 Census','Languages at home'],som:['Somali at home','%','2021 Census','Languages at home'],gre:['Greek at home','%','2021 Census','Languages at home'],
 pol:['Polish at home','%','2021 Census','Languages at home'],ukr:['Ukrainian at home','%','2021 Census','Languages at home'],
 lim:['Low income (LIM-AT), % of residents','%','2021 Census, low-income measure after tax, 2020 incomes. 2020 incomes include pandemic benefits','Need'],
 soc:['Subsidized rental housing, % of households','%','2021 Census: tenant households in subsidized housing, as a share of all households','Need'],
 inc:['Median household income, 2020','$','2021 Census','Need'],
 hi:['Apartments in buildings of 5+ storeys, % of homes','%','2021 Census, dwelling type','Housing and growth'],sdet:['Single-detached houses, % of homes','%','2021 Census, dwelling type','Housing and growth'],rent:['Renting, % of households','%','2021 Census, tenure','Housing and growth'],
 pipe:['Homes proposed or approved, per 100 residents','','City Planning Development Pipeline (applications active or under review, 2021–2025, homes not yet built), per 100 residents in 2021','Housing and growth'],
 built:['Homes built 2021–2025, per 100 residents','','City Planning Development Pipeline, applications marked built, per 100 residents in 2021','Housing and growth']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','cath','ang','orth','unit','prot','cnos','pent','bap','pres','norel','isl','hin','bud','sik','jud','u15','o65','imm','rec','vm','blk','indg','olang','man','can','tag','tam','pun','per','spa','por','ita','kor','rus','urd','ara','ben','guj','vie','som','gre','pol','ukr','lim','soc','hi','sdet','rent'])")
a=rep(a,"k=='inc'?'S$'+Math.round(v).toLocaleString()","k=='inc'?'C$'+Math.round(v).toLocaleString():(k=='pipe'||k=='built')?v.toFixed(1)")
a=rep(a,"/* ---------- planning-area figures (residents-weighted mean of subzone values) */","/* ---------- former-city figures (residents-weighted mean of neighbourhood values) */")
a=rep(a,"const SGB=[[1.235,103.61],[1.475,104.04]];","const SGB=[[43.58,-79.64],[43.86,-79.11]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[1.0,103.3],[1.7,104.35]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[43.2,-80.3],[44.2,-78.5]]")
a=rep(a,"'Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)'","'Data: City of Toronto (Open Government Licence – Toronto), Statistics Canada 2021 Census, Canada Revenue Agency (Open Government Licence – Canada), © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its registered street address, looked up in the City of Toronto address points.',area:'at the middle of its neighbourhood, because the registered address may be a home and is not shown.',none:'not placed on the map: the registered address is a post office box or could not be found.'};")
a=rep(a,"const SCG=['Catholic','Methodist','Anglican','Presbyterian','Seminary'],SCC=['#b23a3a','#2e8b57','#7d3c98','#0f7c86','#17192a'],SCK=['k','m','e','p','y'];","const SCG=['Catholic board','Catholic independent','Other Christian independent','Theological college'],SCC=['#b23a3a','#e57373','#2f6fb0','#17192a'],SCK=['k','e','o','y'];")
a=rep(a,"const sem=s[3]==4;","const sem=s[3]==3;")
a=rep(a,"(sem?'Theological college, seminary or Bible school; a registered charity':esc(s[4])+' school · '+esc(s[5])+'<br>'+esc(SCG[s[3]])+' by its name and history')+'<br>Postcode '+esc(s[6])","(sem?'Theological college or seminary':esc(SCG[s[3]])+' school · '+esc(s[5]||'')+'<br>City of Toronto school locations')")
a=rep(a,"if(s[3]==4)g.rotate(Math.PI/4)","if(s[3]==3)g.rotate(Math.PI/4)")
a=rep(a,"g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)","g.fillText('Toronto Churches and Toronto Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Planning areas: ':'Subzones: ')","(S.unit=='bor'?'Former cities: ':'Neighbourhoods: ')")
a=rep(a,"'churchmaps.org/singapore · data '","'churchmaps.org/toronto · data '")
a=rep(a,"a.download='singapore_church_map.png'","a.download='toronto_church_map.png'")
a=rep(a,"['#fb','Planning area']","['#fb','Former city']")
a=rep(a,"'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>station or stop</span>'")
a=rep(a,"(i==4?';transform:rotate(45deg)':'')+'\"></i>'+(i==4?'seminary or Bible college':n+' school')","(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'theological or Bible college':n+' school')")
a=rep(a,"(S.unit!='nta'?' (subzones only)':'')","(S.unit!='nta'?' (neighbourhoods only)':'')")
a=rep(a,"+' subzones</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' planning areas</button>","+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' former cities</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')","(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Former-city figures are residents-weighted means of their neighbourhoods.')")
a=rep(a,"'. Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two '","'. Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length+' neighbourhoods the two '")
a=rep(a,"aria-label=\"Each dot is a subzone: first measure","aria-label=\"Each dot is a neighbourhood: first measure")
a=rep(a,"'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> subzones in the top fifth","'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> neighbourhoods in the top fifth")
a=rep(a,"(ks||['chr','hdb12','inc','beyond','ppc'])","(ks||['chr','lim','soc','beyond','ppc'])")
# church card
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found on the CRA charity register under this name')+'</dd>'+(c.rev?'<dt>Revenue, '+c.ry+' return</dt><dd>C$'+c.rev.toLocaleString()+' <small>(total revenue on the charity\u2019s T3010 return to the Canada Revenue Agency)</small></dd>':'')+(c.nw?'<dt>Denomination or network</dt><dd>'+esc(c.nw)+' <small>('+({name:'from its name',gifts:'from its gifts to that body, in its T3010 return',website:'from its own website',directory:'listed in that body\u2019s own church finder'}[c.nws]||'')+')</small></dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+' (from the name and register)</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address may be a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a registered charity on the Canada Revenue Agency list of charities (Christianity)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found on the CRA charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may be registered under another name, or it may have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Singapore 新加坡')","encodeURIComponent('Toronto')")
a=rep(a,"'<h3>Its subzone: '","'<h3>Its neighbourhood: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not shown.","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. Revenue comes from the charity\\u2019s latest T3010 return in the CRA open data (2024 or 2025). One charity can run several congregations, so revenue is only a rough sign of size.</div>';")
a=rep(a,"' in the middle Singapore subzone'","' in the middle Toronto neighbourhood'")
a=rep(a,"<div class=\"tag\">Subzone · '+esc(n.b)+' planning area</div>","<div class=\"tag\">Neighbourhood · '+esc(n.b)+(n.r?' · '+esc(n.r):'')+'</div>")
a=rep(a,"ntaRows(n,['chg','chr','cath','norel','chi','mal','ind','u15','o65','hdb','hdb12','condo','landed','inc','uc'])","ntaRows(n,['chr','cath','ang','unit','orth','prot','cnos','norel','isl','hin','u15','o65','imm','vm','olang','lim','soc','inc','hi','rent','pipe'])")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this subzone</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this neighbourhood</button></div>'")
a=rep(a,"+' on the charity register, '+","+' on the CRA register, '+")
a=rep(a,"'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, schools and offices.</p>')+","'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in schools, plazas and offices.</p>')+")
a=cut(a,"'<div class=\"ednote\">Religion figures for a subzone are estimates","</div>'","'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census neighbourhood profiles (City of Toronto, 25% sample); planned homes are from the City Planning Development Pipeline.</div>'")
a=rep(a,"'<p>Few or no residents (fewer than 100 in June 2025): industrial, business, nature or military land.</p>'","'<p>Fewer than 1,000 residents. Not ranked.</p>'")
a=rep(a,"'<p class=\"hint\">Not ranked: fewer than 1,000 residents.</p>'","'<p class=\"hint\">Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Former city'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'CRA register':'OpenStreetMap only'):c[k]||''")
a=rep(a,"const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];","const h=['name','family','register','tradition','address','postal_code','former_city','neighbourhood','languages','revenue_cad','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.rev||'',c.p,c.ti=='d'?'CRA register':'OpenStreetMap only',c.w,c.la,c.lo]")
a=rep(a,"a.download='singapore_churches.csv'","a.download='toronto_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Subway stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString()+')';","")
a=cut(a,"{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;","}$('#ncc')","{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic board schools ('+c(0)+')';o[3].textContent='Catholic independent schools ('+c(1)+')';o[4].textContent='Other Christian independent schools ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'}$('#ncc')")
a=rep(a,"const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));","const k=['c','k','e','o','y'].find(x=>ly.includes(x));")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Singapore churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Toronto churches with a source'")
a=rep(a,".bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'",".bindTooltip('<b>'+esc(s[2])+'</b><br>'")
a=rep(a,"($('#xnh').value?'<span><i style=\"background:#e8890c\"></i>HDB block under construction</span>':'')","''")
a=rep(a,"<dt>Residents, June 2025</dt>","<dt>Residents, 2021 Census</dt>")
# findings + about
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/tor/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer('Singapore|ubzone|lanning area|HDB|MRT|S\\$|Sydney|ACNC|SEIFA|suburb',a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/toronto/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Toronto church map: {N:,} churches by neighbourhood | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="Map of {N:,} Toronto churches, by neighbourhood">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/toronto/"><meta property="og:image" content="https://churchmaps.org/previews/toronto.png"><meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N:,} churches in the City of Toronto, for churches, denominations, mission groups and researchers planning where to serve. Churches from the Canada Revenue Agency charity list and OpenStreetMap across {NA} neighbourhoods, with 2021 Census religion and languages, low income, planned homes, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/toronto/","url":"https://churchmaps.org/toronto/","name":f"Map of {N:,} Toronto churches, by neighbourhood","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/toronto/#dataset","name":"Toronto Churches and Toronto Data","url":"https://churchmaps.org/toronto/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"City of Toronto, Ontario, Canada"},"temporalCoverage":"2021/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Toronto"></script>\n</body>\n</html>\n'
os.makedirs(R+'toronto/data',exist_ok=True)
open(R+'toronto/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','address':'registered street address (City of Toronto address points)','area':'neighbourhood centre (address withheld)','none':'not placed'}
with open(R+'toronto/data/toronto_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','network_source','register','address','postal_code','former_city','neighbourhood','languages_in_name','revenue_cad','revenue_return_year','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c.get('nw',''),c.get('nws',''),c['dn'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),c.get('rev',''),c.get('ry',''),PL[c['p']],'CRA register' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'former_city':c['b'],'neighbourhood':c['nt'],'placed':PL[c['p']],'evidence':'CRA register' if c['ti']=='d' else 'OpenStreetMap only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'toronto/data/toronto_churches.geojson','w'),ensure_ascii=False)
K=['pop','chr','cath','ang','orth','unit','prot','cnos','pent','bap','pres','norel','isl','hin','bud','sik','jud','u15','o65','imm','rec','vm','blk','indg','olang','man','can','tag','tam','pun','per','spa','por','ita','kor','rus','urd','ara','ben','guj','vie','som','gre','pol','ukr','lim','soc','inc','hi','sdet','rent','pipe','built','ch','ppc','beyond','gap']
with open(R+'toronto/data/toronto_neighbourhoods.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['neighbourhood_number','neighbourhood','former_city','tsns_2020']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_low_income','part_residents_per_church','part_planned_homes','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
