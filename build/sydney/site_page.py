# Build sydney/index.html from the Singapore page (same layout and app), with Sydney text, data and layers.
import json,sys,re,os,csv
R='/home/user/freddylaw17.github.io/'
sg=open(R+'singapore/index.html').read()
D=json.load(open('/tmp/syd/work/D.json'))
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Sydney Churches and Sydney Data</h1><p>A free, open map of {N:,} churches with a public source across Greater Sydney's {NB} councils and {NA} local areas: {ND:,} on the ACNC Charity Register and {NS} from OpenStreetMap only. Area colours show residents and their religion in the 2021 Census, languages at home, disadvantage, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/singapore/">Singapore church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=re.sub(r'<h1 class="title">Singapore Churches and <em>Singapore Data</em>\s*<span class="pv">Version [0-9.]+</span>',f'<h1 class="title">Sydney Churches and <em>Sydney Data</em> <span class="pv">Version {VER}</span>',body)
assert 'Sydney Churches and <em>' in body
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> on the ACNC Charity Register and <span id="ns"></span> from OpenStreetMap only. About one church in four is probably still missing. Many churches meet in schools, halls and offices under another name. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Charity register</option><option value="s">OpenStreetMap only</option>','<option value="d">ACNC Charity Register</option><option value="s">OpenStreetMap only</option>')
body=rep(body,'<label class="lbl" for="fb">Planning area</label>','<label class="lbl" for="fb">Council</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the registered address</option><option value="area">Suburb centre (address not shown)</option></select>')
body=rep(body,'<option value="b">Sort: planning area</option><option value="nt">Sort: subzone</option>','<option value="b">Sort: council</option><option value="nt">Sort: local area</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and local area, and the evidence for it (the ACNC Charity Register, or OpenStreetMap only). There is no ranking: attendance is not published, and most churches report no finances.</span>')
body=rep(body,'<h2>Singapore data: colour the subzones</h2>','<h2>Sydney data: colour the local areas</h2>')
body=re.sub(r'<label class="lbl" for="wm">Colour the \d+ residential subzones by</label>',f'<label class="lbl" for="wm">Colour the {NA} local areas by</label>',body)
body=rep(body,'<div class="hint">Outlines the subzones in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">Outlines the local areas in the highest quarter on both measures, and shows how closely the two go together.</div>')
body=cut(body,'<option value="nta">','</option><option value="bor">',f'<option value="nta">{NALL} local areas (ABS SA2)</option><option value="bor">',inc_b=True)
body=re.sub(r'<option value="bor">55 planning areas \(residents-weighted\)</option>',f'<option value="bor">{NB} councils (residents-weighted)</option>',body)
assert f'{NB} councils (residents-weighted)' in body
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> local areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map: four parts with equal weight (not Christian, disadvantage, residents per church within a 15-minute walk, growth). Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Council outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Council names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Train, Metro and light rail lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Metro stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools and theological colleges</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic schools</option><option value="e">Anglican schools</option><option value="o">Other Christian schools</option><option value="y">Theological and Bible colleges</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when OpenStreetMap tags it so or its name says so, so some are missing); ACNC Charity Register for theological and Bible colleges.</div>
    </div></div>
  '''+body[j:]
body=rep(body,'aria-label="Map of Singapore subzones and churches"','aria-label="Map of Greater Sydney local areas and churches"')
body=rep(body,'aria-label="Details of the selected church or subzone"','aria-label="Details of the selected church or local area"')
bad=[m.start() for m in re.finditer('Singapore|ubzone|lanning area|HDB',body.replace('<a href="/singapore/">Singapore church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Four parts, each ranked 0–100 across the NGAP local areas with 1,000 or more residents, then averaged: share not Christian (2021 Census), disadvantage (ABS SEIFA), residents per church within a 15-minute walk, and population growth 2021–2025. Higher = a larger gap. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from 2021 mesh blocks. Churches placed at a suburb centre are included. Above 50,000 means few residents can reach any church on this map','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from where people live (2021 Census mesh blocks), to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, June 2025 residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chr:['Christian, %','%','2021 Census, religious affiliation (all residents, including those who did not answer)','Religion (2021 Census)'],
 cath:['Catholic, %','%','2021 Census','Religion (2021 Census)'],ang:['Anglican, %','%','2021 Census','Religion (2021 Census)'],
 orth:['Orthodox (Eastern, Oriental and Assyrian), %','%','2021 Census','Religion (2021 Census)'],
 prot:['Protestant and other Christian, %','%','2021 Census: all Christian except Catholic, Anglican, Orthodox, Jehovah\'s Witnesses and Latter-day Saints','Religion (2021 Census)'],
 pent:['Pentecostal, %','%','2021 Census. Many people in Pentecostal and independent churches answer "Christian" or another heading, so this undercounts','Religion (2021 Census)'],
 norel:['No religion or secular beliefs, %','%','2021 Census','Religion (2021 Census)'],nst:['Religion not stated, %','%','2021 Census. The question is optional','Religion (2021 Census)'],
 isl:['Muslim, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 hin:['Hindu, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 bud:['Buddhist, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 sik:['Sikh, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 jud:['Jewish, %','%','2021 Census. Shown for friendship and dialogue, not as a measure of need','Interfaith context: friendship and dialogue'],
 pop:['Residents (June 2025)','','ABS estimated resident population, 30 June 2025 (Regional population 2024–25)','People'],
 u15:['Aged under 15','%','2021 Census','People'],o65:['Aged 65 or over','%','2021 Census','People'],
 os:['Born overseas','%','2021 Census, country of birth','People'],indg:['Aboriginal and Torres Strait Islander people','%','2021 Census','People'],
 olang:['Language other than English at home','%','2021 Census','Languages at home'],
 man:['Mandarin at home','%','2021 Census','Languages at home'],can:['Cantonese at home','%','2021 Census','Languages at home'],ara:['Arabic at home','%','2021 Census','Languages at home'],
 vie:['Vietnamese at home','%','2021 Census','Languages at home'],kor:['Korean at home','%','2021 Census','Languages at home'],gre:['Greek at home','%','2021 Census','Languages at home'],
 hnd:['Hindi at home','%','2021 Census','Languages at home'],nep:['Nepali at home','%','2021 Census','Languages at home'],pun:['Punjabi at home','%','2021 Census','Languages at home'],
 fil:['Filipino or Tagalog at home','%','2021 Census','Languages at home'],spa:['Spanish at home','%','2021 Census','Languages at home'],per:['Persian at home','%','2021 Census','Languages at home'],
 tam:['Tamil at home','%','2021 Census','Languages at home'],ita:['Italian at home','%','2021 Census','Languages at home'],sam:['Samoan at home','%','2021 Census','Languages at home'],
 disd:['Disadvantage decile (10 = most disadvantaged tenth of Australia)','','ABS SEIFA 2021, Index of Relative Socio-economic Disadvantage, deciles turned round so that darker means more disadvantaged','Need'],
 soc:['Social housing (public and community), % of homes','%','2021 Census, tenure: rented from the state housing authority or a community housing provider','Need'],
 inc:['Median household income, per week','$','2021 Census','Need'],
 flat:['Flats and apartments, % of homes','%','2021 Census, dwelling structure','Housing and growth'],rent:['Renting, % of homes','%','2021 Census, tenure','Housing and growth'],
 chg:['Residents, change 2021–2025','%','ABS estimated resident population, June 2021 and June 2025. Blank where fewer than 1,000 lived there in 2021','Housing and growth']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','cath','ang','orth','prot','pent','norel','nst','isl','hin','bud','sik','jud','u15','o65','os','indg','olang','man','can','ara','vie','kor','gre','hnd','nep','pun','fil','spa','per','tam','ita','sam','soc','flat','rent','chg'])")
a=rep(a,"k=='inc'?'S$'+Math.round(v).toLocaleString()","k=='inc'?'A$'+Math.round(v).toLocaleString():k=='disd'?String(Math.round(v))")
a=rep(a,"/* ---------- planning-area figures (residents-weighted mean of subzone values) */","/* ---------- council figures (residents-weighted mean of local-area values) */")
a=rep(a,"const SGB=[[1.235,103.61],[1.475,104.04]];","const SGB=[[-34.15,150.45],[-33.25,151.36]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[1.0,103.3],[1.7,104.35]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-34.9,149.4],[-32.4,152.2]]")
a=rep(a,"'Data: Singapore Department of Statistics, URA, HDB, LTA, MOE (data.gov.sg, Singapore Open Data Licence), Commissioner of Charities, © OpenStreetMap contributors (ODbL)'","'Data: Australian Bureau of Statistics (CC BY 4.0), ACNC Charity Register (CC BY 3.0 AU), G-NAF © Geoscape Australia, © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its registered street address (G-NAF, the national address file). In a test on 547 churches with a mapped building, the registered address was a median 25 m from the building and 82% were within 100 m.',area:'at the middle of its suburb, because the registered address may be a home and is not shown.',none:'not placed on the map.'};")
a=rep(a,"const SCG=['Catholic','Methodist','Anglican','Presbyterian','Seminary'],SCC=['#b23a3a','#2e8b57','#7d3c98','#0f7c86','#17192a'],SCK=['k','m','e','p','y'];","const SCG=['Catholic','Anglican','Other Christian','Theological college'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];")
a=rep(a,"const sem=s[3]==4;","const sem=s[3]==3;")
a=rep(a,"(sem?'Theological college, seminary or Bible school; a registered charity':esc(s[4])+' school · '+esc(s[5])+'<br>'+esc(SCG[s[3]])+' by its name and history')+'<br>Postcode '+esc(s[6])","(sem?'Theological or Bible college; a registered charity':esc(SCG[s[3]])+' school, from OpenStreetMap and its name')")
a=rep(a,"if(s[3]==4)g.rotate(Math.PI/4)","if(s[3]==3)g.rotate(Math.PI/4)")
a=rep(a,"g.fillText('Singapore Churches and Singapore Data',x0+10,y0+20)","g.fillText('Sydney Churches and Sydney Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Planning areas: ':'Subzones: ')","(S.unit=='bor'?'Councils: ':'Local areas: ')")
a=rep(a,"'churchmaps.org/singapore · data '","'churchmaps.org/sydney · data '")
a=rep(a,"a.download='singapore_church_map.png'","a.download='sydney_church_map.png'")
a=rep(a,"['#fb','Planning area']","['#fb','Council']")
a=rep(a,"'<span><i style=\"background:#fff;border-color:#17192a\"></i>MRT or LRT station</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>station or stop</span>'")
a=rep(a,"(i==4?';transform:rotate(45deg)':'')+'\"></i>'+(i==4?'seminary or Bible college':n+' school')","(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'theological or Bible college':n+' school')")
a=rep(a,"(S.unit!='nta'?' (subzones only)':'')","(S.unit!='nta'?' (local areas only)':'')")
a=rep(a,"+' subzones</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' planning areas</button>","+' local areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' councils</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of subzones.':'Planning-area figures are residents-weighted means of their subzones.')","(S.unit=='nta'?'Eight equal groups of local areas.':'Council figures are residents-weighted means of their local areas.')")
a=rep(a,"'. Dark outline: the '+Q2.hi.size+' subzones in the highest quarter on both. Across '+Q2.P.length+' subzones the two '","'. Dark outline: the '+Q2.hi.size+' local areas in the highest quarter on both. Across '+Q2.P.length+' local areas the two '")
a=rep(a,"aria-label=\"Each dot is a subzone: first measure","aria-label=\"Each dot is a local area: first measure")
a=rep(a,"'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> subzones in the top fifth","'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> local areas in the top fifth")
a=rep(a,"(ks||['chr','hdb12','inc','beyond','ppc'])","(ks||['chr','disd','soc','beyond','ppc'])")
# church card
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Register</dt><dd>'+esc(c.dn||'not found on the ACNC Charity Register under this name')+'</dd>'+(c.est?'<dt>Established</dt><dd>'+c.est+' (charity register)</dd>':'')+(c.sz?'<dt>Charity size</dt><dd>'+esc(c.sz)+'</dd>':'')+(c.rev?'<dt>Revenue, 2024</dt><dd>A$'+c.rev.toLocaleString()+' <small>(Annual Information Statement to the ACNC)</small></dd>':'')+(c.vol?'<dt>Volunteers, 2024</dt><dd>'+c.vol.toLocaleString()+'</dd>':'')+(c.ina?'<dt>Note</dt><dd>The charity told the ACNC it ran no activities in its 2024 year. It may have merged, moved or closed.</dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+' (from the name and register)</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the registered address may be a home'+(c.sub?' (suburb: '+c.sub+')':''):'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b)+' council':'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a registered charity on the ACNC Charity Register (advancing religion)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found on the ACNC Charity Register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. Many Catholic and Anglican churches are held by a diocese or parish trust rather than registered one by one; it may also have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Singapore 新加坡')","encodeURIComponent('Sydney')")
a=rep(a,"'<h3>Its subzone: '","'<h3>Its local area: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not shown.","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. Revenue and volunteers come from the charity\\u2019s 2024 Annual Information Statement; basic religious charities need not report finances, so a blank means not reported, not zero.</div>';")
a=rep(a,"' in the middle Singapore subzone'","' in the middle Sydney local area'")
a=rep(a,"<div class=\"tag\">Subzone · '+esc(n.b)+' planning area</div>","<div class=\"tag\">Local area (ABS SA2) · '+esc(n.b)+' council · '+esc(n.r)+'</div>")
a=rep(a,"ntaRows(n,['chg','chr','cath','norel','chi','mal','ind','u15','o65','hdb','hdb12','condo','landed','inc','uc'])","ntaRows(n,['chg','chr','cath','ang','orth','prot','norel','isl','hin','bud','u15','o65','os','olang','disd','soc','inc','flat','rent'])")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this subzone</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this area</button></div>'")
a=rep(a,"+' on the charity register, '+","+' on the ACNC register, '+")
a=rep(a,"'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, schools and offices.</p>')+","'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in schools, halls and offices.</p>')+")
a=cut(a,"'<div class=\"ednote\">Religion figures for a subzone are estimates","</div>'","'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census; residents and growth are ABS estimates for June 2025.</div>'")
a=rep(a,"'<p>Few or no residents (fewer than 100 in June 2025): industrial, business, nature or military land.</p>'","'<p>Fewer than 1,000 residents in June 2025: national park, industrial, airport, business or institutional land. Not ranked.</p>'")
a=rep(a,"'<p class=\"hint\">Not ranked: fewer than 1,000 residents.</p>'","'<p class=\"hint\">Not ranked: no disadvantage score published for this area.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Planning area'],['nt','Subzone'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Council'],['nt','Local area'],['a','Address'],['est','Established'],['ti','Evidence'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'charity register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'ACNC register':'OpenStreetMap only'):c[k]||''")
a=rep(a,"const h=['name','family','register','tradition','address','postcode','planning_area','subzone','languages','placed','evidence','website','latitude','longitude'];","const h=['name','family','register','tradition','address','postcode','council','local_area','languages','established','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'charity register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.est||'',c.p,c.ti=='d'?'ACNC register':'OpenStreetMap only',c.w,c.la,c.lo]")
a=rep(a,"a.download='singapore_churches.csv'","a.download='sydney_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='MRT stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Metro stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"$('#xnh').options[1].textContent='HDB blocks under construction ('+LY.hs.length.toLocaleString()+')';","")
a=cut(a,"{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;","}$('#ncc')","{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic schools ('+c(0)+')';o[3].textContent='Anglican schools ('+c(1)+')';o[4].textContent='Other Christian schools ('+c(2)+')';o[5].textContent='Theological and Bible colleges ('+c(3)+')'}$('#ncc')")
a=rep(a,"const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));","const k=['c','k','e','o','y'].find(x=>ly.includes(x));")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Singapore churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Sydney churches with a source'")
a=rep(a,".bindTooltip('<b>HDB '+esc(s[2])+'</b><br>Under construction<br>'",".bindTooltip('<b>'+esc(s[2])+'</b><br>'")
a=rep(a,"($('#xnh').value?'<span><i style=\"background:#e8890c\"></i>HDB block under construction</span>':'')","''")
# findings + about
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/syd/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer('Singapore|ubzone|lanning area|HDB|MRT|S\\$',a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/sydney/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Sydney church map: {N:,} churches by council and local area | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="Map of {N:,} Sydney churches, by council and local area">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/sydney/"><meta property="og:image" content="https://churchmaps.org/previews/sydney.png"><meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N:,} churches in Greater Sydney, for churches, denominations, mission groups and researchers planning where to serve. Churches from the ACNC Charity Register and OpenStreetMap across {NB} councils and {NA} local areas, with 2021 Census religion and languages, disadvantage, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/sydney/","url":"https://churchmaps.org/sydney/","name":f"Map of {N:,} Sydney churches, by council and local area","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/sydney/#dataset","name":"Sydney Churches and Sydney Data","url":"https://churchmaps.org/sydney/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Greater Sydney, New South Wales, Australia"},"temporalCoverage":"2021/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Sydney"></script>\n</body>\n</html>\n'
os.makedirs(R+'sydney/data',exist_ok=True)
open(R+'sydney/index.html','w').write(page)
print('written',len(page))
# downloads
PL={'building':'church building (OpenStreetMap)','address':'registered street address (G-NAF)','area':'suburb centre (address withheld)','none':'not placed'}
with open(R+'sydney/data/sydney_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','register','address','postcode','council','local_area','languages_in_name','established','charity_size','revenue_2024_aud','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c['dn'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),c.get('est',''),c.get('sz',''),c.get('rev',''),PL[c['p']],'ACNC register' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'council':c['b'],'local_area':c['nt'],'placed':PL[c['p']],'evidence':'ACNC register' if c['ti']=='d' else 'OpenStreetMap only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'sydney/data/sydney_churches.geojson','w'),ensure_ascii=False)
K=['pop','chg','chr','cath','ang','orth','prot','pent','norel','nst','isl','hin','bud','sik','jud','u15','o65','os','indg','olang','man','can','ara','vie','kor','gre','hnd','nep','pun','fil','spa','per','tam','ita','sam','irsd','irsdd','soc','inc','flat','rent','ch','ppc','beyond','gap']
with open(R+'sydney/data/sydney_local_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['sa2_code','local_area','council','region']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_disadvantage','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
