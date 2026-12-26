# Build johannesburg/index.html from the Toronto page (same layout and app), with Johannesburg text, data and layers. English only.
import json,sys,re,os,csv
R='/home/user/freddylaw17.github.io/'
src=open(R+'toronto/index.html').read()
D=json.load(open('/tmp/jhb/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=sum(1 for c in D['cong'] if c['ti']=='s');NV=N-ND-NS
NA=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
POP=sum(f['properties']['m']['pop'][0] for f in D['nta']['features'])
VER='1.0';DATE='23 December 2026';ISO='2026-12-23'
b0=src.index('<body');b1=src.index('<script>/* @preserve')
body=src[b0:b1]
i=src.index('\nconst D=');j=src.index(';\n',i);k=src.index('</script>',j)
app=src[j+2:k]
li=src.index('<script>/* @preserve');lj=src.index('</script>',li)+9
leaflet=src[li:lj]
style=src[src.index('<style'):b0]
def rep(s,old,new,cnt=1):
    n=s.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:120]))
    return s.replace(old,new)
def cut(s,a,b,new,inc_b=True):
    x=s.index(a);y=s.index(b,x)+(len(b) if inc_b else 0)
    return s[:x]+new+s[y:]
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Johannesburg Churches and Johannesburg Data</h1><p>A free, open map of {N:,} churches with a public source across the City of Johannesburg's {NALL} wards, grouped into {NB} parts of the city such as Soweto, Sandton, Alexandra, Roodepoort, Randburg, Midrand and the Deep South: {ND} from the church lists of the Catholic Archdiocese of Johannesburg and the Reformed Churches in South Africa, {NS} from OpenStreetMap only and {NV:,} from public business listings only (Overture Maps). Area colours show residents in 2022 (estimate), population group, home language, unemployment, informal dwellings, education, household income, growth since 2011, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/nyc/">New York church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Toronto Churches and <em>Toronto Data</em> <span class="pv">Version 1.0</span></h1>',f'<h1 class="title">Johannesburg Churches and <em>Johannesburg Data</em> <span class="pv">Version {VER}</span></h1>')
body=re.sub(r'a sourced directory with stated gaps · \d+ December 2026','a sourced directory with stated gaps · '+DATE,body)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches: <span id="nd"></span> from church lists, <span id="ns"></span> from OpenStreetMap and <span id="nv"></span> from business listings only, not checked on the street. Many churches are missing, above all Zionist, Apostolic and small Pentecostal churches. Few dots means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">CRA charity register</option><option value="s">OpenStreetMap only</option>','<option value="d">Denomination\u2019s church list</option><option value="s">OpenStreetMap only</option><option value="v">Business listing only (Overture Maps)</option>')
body=rep(body,'<label class="lbl" for="fb">Former city</label>','<label class="lbl" for="fb">Part of the city</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the listed address</option><option value="loc">Middle of the suburb named (approximate)</option><option value="listing">At the point in a business listing</option></select>')
body=rep(body,'<option value="b">Sort: former city</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: part of the city</option><option value="nt">Sort: ward</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and ward, and the evidence for it (a denomination\u2019s church list, OpenStreetMap, or a business listing only). There is no ranking: attendance is not published.</span>')
body=rep(body,'<h2>Toronto data: colour the neighbourhoods</h2>','<h2>Johannesburg data: colour the wards</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 158 neighbourhoods by</label>',f'<label class="lbl" for="wm">Colour the {NALL} wards by</label>')
body=rep(body,'Outlines the neighbourhoods in the highest quarter on both measures','Outlines the wards in the highest quarter on both measures')
body=rep(body,'<option value="nta">158 neighbourhoods (City of Toronto)</option><option value="bor">6 former cities (residents-weighted)</option>',f'<option value="nta">{NALL} wards (2016 ward boundaries)</option><option value="bor">{NB} parts of the city (residents-weighted)</option>')
x=body.index('<label class="chk"><input type="checkbox" id="wcc">');y=body.index('</div>',body.index('<div class="hint">',x))+6
body=body[:x]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> wards that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a ward to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map, with three parts of equal weight (need, residents per church within a 15-minute walk, growth): ward figures on religion are not published, so the London \u201cnot Christian\u201d part is left out. <a href="#" data-go="about">How the data is built</a></div>'+body[y:]
x=body.index('<div class="pane" id="pane-x" hidden>');y=body.index('</aside>',x)
body=body[:x]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Outlines of the parts of the city</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Names of the parts of the city (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Gautrain and Metrorail lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Gautrain stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic</option><option value="e">Anglican</option><option value="o">Other Christian</option><option value="y">Theological colleges</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap lines, stations and schools. A school is shown only when OpenStreetMap tags its religion or its name says it is church-founded, so many are missing. Minibus taxis, which carry most commuters, and Rea Vaya buses are not shown.</div>
    </div></div>
  '''+body[y:]
body=rep(body,'aria-label="Map of Toronto neighbourhoods and churches"','aria-label="Map of Johannesburg wards and churches"')
body=rep(body,'aria-label="Details of the selected church or neighbourhood"','aria-label="Details of the selected church or ward"')
bad=[m.start() for m in re.finditer('Toronto|eighbourhood|ormer cit|CRA|Canada',body.replace('<a href="/toronto/">',''))]
assert not bad,[body[x-80:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
C11='Census 2011 (Stats SA), on 2016 ward boundaries'
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the NGAP wards, then averaged: need (unemployment and informal dwellings, Census 2011), residents per church within a 15-minute walk, and population growth 2011–2022 (estimate). Higher = a larger gap. Tap a ward for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from where people live. Above 20,000 means few residents can reach any church on this map','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from where people live (Kontur population grid), to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the ward, 2022 residents (estimate). The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents, 2022 (estimate)','','Kontur population grid (400 m hexagons) added up to wards and scaled to the Census 2022 City of Johannesburg total of 4,803,262','People'],
 grow:['Population change 2011–2022 (estimate)','%','2022 estimate against Census 2011. The 2022 ward figures are a grid estimate, so read small changes with care','People'],
 u16:['Aged under 15','%','C11','People'],y1732:['Aged 15–34','%','C11','People'],o65:['Aged 65 or over','%','C11','People'],
 blk:['Black African','%','C11, population group','Population group'],col:['Coloured','%','C11, population group','Population group'],ind:['Indian or Asian','%','C11, population group','Population group'],wht:['White','%','C11, population group','Population group'],
 zul:['Home language isiZulu','%','C11, language spoken most often at home','Home language'],eng:['Home language English','%','C11','Home language'],sot:['Home language Sesotho','%','C11','Home language'],tsw:['Home language Setswana','%','C11','Home language'],
 xho:['Home language isiXhosa','%','C11','Home language'],afr:['Home language Afrikaans','%','C11','Home language'],nso:['Home language Sepedi','%','C11','Home language'],tso:['Home language Xitsonga','%','C11','Home language'],
 ven:['Home language Tshivenda','%','C11','Home language'],nbl:['Home language isiNdebele','%','C11','Home language'],ssw:['Home language siSwati','%','C11','Home language'],lot:['Other home language (including languages from outside South Africa)','%','C11','Home language'],
 unemp:['Unemployed (expanded definition), % of the labour force','%','C11, aged 15–64, including discouraged work-seekers','Need'],
 inf:['Informal dwellings (shacks), % of households','%','C11, main dwelling type: informal dwelling in a settlement or in a backyard','Need'],
 bky:['Backyard shacks, % of households','%','C11, informal dwelling in a backyard','Need'],
 noinc:['Households with no income, %','%','C11, annual household income','Need'],
 nomat:['Adults without matric (Grade 12), % aged 20+','%','C11, highest level of education','Need'],
 noschool:['No schooling, % aged 20+','%','C11','Need'],higher:['Higher education, % aged 20+','%','C11','Need'],
 flat:['Flats and apartments, % of households','%','C11, main dwelling type','Housing'],hostel:['Hostels, % of households','%','C11, main dwelling type','Housing']};
""".replace('NGAP',str(NG)).replace("'C11'","'"+C11+"'").replace("'C11,","'"+C11+",")
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','u16','y1732','o65','blk','col','ind','wht','zul','eng','sot','tsw','xho','afr','nso','tso','ven','nbl','ssw','lot','unemp','inf','bky','noinc','nomat','noschool','higher','flat','hostel'])")
a=rep(a,"k=='inc'?'C$'+Math.round(v).toLocaleString():(k=='pipe'||k=='built')?v.toFixed(1):","k=='grow'?(v>0?'+':'')+v.toFixed(1)+'%':")
a=rep(a,"/* ---------- former-city figures (residents-weighted mean of neighbourhood values) */","/* ---------- city-part figures (residents-weighted mean of ward values) */")
a=rep(a,"const SGB=[[43.58,-79.64],[43.86,-79.11]];","const SGB=[[-26.53,27.72],[-25.91,28.22]];")
a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[43.2,-80.3],[44.2,-78.5]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-27.0,27.2],[-25.4,28.8]]")
a=rep(a,"'Data: City of Toronto (Open Government Licence – Toronto), Statistics Canada 2021 Census, Canada Revenue Agency (Open Government Licence – Canada), © OpenStreetMap contributors (ODbL)'","'Data: Stats SA Census 2011 and 2022, Municipal Demarcation Board wards, Kontur population (CC BY 4.0), Overture Maps (CDLA-Permissive 2.0), church lists named on each card, © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the street address in the denomination\u2019s list or OpenStreetMap.',loc:'at the middle of the suburb named in the church list, because no street address is published: the point is approximate.',listing:'at the point given in a public business listing (Overture Maps). Not checked on the street.',none:'not placed on the map.'};")
a=rep(a,"const SCG=['Catholic board','Catholic independent','Other Christian independent','Theological college']","const SCG=['Catholic','Anglican','Other Christian','Theological college']")
a=rep(a,"(sem?'Theological college or seminary':esc(SCG[s[3]])+' school · '+esc(s[5]||'')+'<br>City of Toronto school locations')","(sem?'Theological college or institute':'School · '+esc(s[5]||'')+'<br>From OpenStreetMap: religion tag or name')")
a=rep(a,"g.fillText('Toronto Churches and Toronto Data',x0+10,y0+20)","g.fillText('Johannesburg Churches and Johannesburg Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Former cities: ':'Neighbourhoods: ')","(S.unit=='bor'?'Parts of the city: ':'Wards: ')")
a=rep(a,"'churchmaps.org/toronto · data '","'churchmaps.org/johannesburg · data '")
a=rep(a,"a.download='toronto_church_map.png'","a.download='johannesburg_church_map.png'")
a=rep(a,"['#fb','Former city']","['#fb','Part of the city']")
a=rep(a,"(S.unit!='nta'?' (neighbourhoods only)':'')","(S.unit!='nta'?' (wards only)':'')")
a=rep(a,"+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' former cities</button>","+' wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' parts of the city</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Former-city figures are residents-weighted means of their neighbourhoods.')","(S.unit=='nta'?'Eight equal groups of wards.':'City-part figures are residents-weighted means of their wards.')")
a=rep(a,"'. Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length+' neighbourhoods the two '","'. Dark outline: the '+Q2.hi.size+' wards in the highest quarter on both. Across '+Q2.P.length+' wards the two '")
a=rep(a,"aria-label=\"Each dot is a neighbourhood: first measure","aria-label=\"Each dot is a ward: first measure")
a=rep(a,"'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> neighbourhoods in the top fifth","'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> wards in the top fifth")
a=rep(a,"(ks||['chr','lim','soc','beyond','ppc'])","(ks||['unemp','inf','grow','beyond','ppc'])")
a=rep(a,"<dt>Parts (0–100)</dt><dd>not Christian '+gr[3][0]+' · need '+gr[3][1]+' · residents per church '+gr[3][2]+' · growth '+gr[3][3]+'</dd>","<dt>Parts (0–100)</dt><dd>need '+gr[3][0]+' · residents per church '+gr[3][1]+' · growth '+gr[3][2]+'</dd>")
# evidence labels
a=rep(a,"$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString();","$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString();$('#nv').textContent=D.cong.filter(c=>c.ti=='v').length.toLocaleString();")
a=rep(a,"const PLACED={","const EVL={d:'church list',s:'OpenStreetMap only',v:'business listing only'},EVS={d:'church list',s:'OpenStreetMap',v:'listing'};\nconst PLACED={")
# church card
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<dt>Placed</dt>",x)
CARD=r"""'<dl><dt>Listed in</dt><dd>'+esc(c.dn||'not found in the church lists used here')+'</dd>'+(c.nw?'<dt>Denomination or network</dt><dd>'+esc(c.nw)+' <small>('+({name:'from its name',osm:'from the denomination tag on OpenStreetMap',website:'from its own website',directory:'listed in that body\u2019s own church list'}[c.nws]||'')+')</small></dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||'not given in the records')+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"(c.ti=='d'?'a registered charity on the Canada Revenue Agency list of charities (Christianity)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found on the CRA charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may be registered under another name, or it may have moved or closed')","(c.ti=='d'?'listed by its denomination (see above)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':c.ti=='s'?'not found in the church lists used here. Shown because OpenStreetMap maps it as a Christian place of worship. It may be listed under another name, or it may have moved or closed':'found only in a public business listing (Overture Maps, mostly drawn from Facebook and Microsoft place data) that names it as a church. Not in the church lists used here and not on OpenStreetMap. Not checked on the street: it may have moved or closed')")
a=rep(a,"encodeURIComponent('Toronto')","encodeURIComponent('Johannesburg')")
a=rep(a,"'<h3>Its neighbourhood: '","'<h3>Its ward: '")
a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. South African churches publish no common financial return, so size is not shown.</div>';")
a=rep(a,"' in the middle Toronto neighbourhood'","' in the middle Johannesburg ward'")
a=rep(a,"<div class=\"tag\">Neighbourhood · '+esc(n.b)+(n.r?' · '+esc(n.r):'')+'</div>","<div class=\"tag\">Ward · '+esc(n.b)+'</div>")
a=rep(a,"<dt>Residents, 2021 Census</dt>","<dt>Residents, 2022 (estimate)</dt>")
a=rep(a,"ntaRows(n,['chr','cath','ang','unit','orth','prot','cnos','norel','isl','hin','u15','o65','imm','vm','olang','lim','soc','inc','hi','rent','pipe'])","ntaRows(n,['grow','u16','o65','blk','col','ind','wht','zul','eng','sot','tsw','xho','afr','nso','tso','lot','unemp','inf','bky','noinc','nomat','higher','flat'])")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this neighbourhood</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this ward</button></div>'")
a=rep(a,"+' on the CRA register, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)","+' from church lists, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap, '+here.filter(o=>o.ti=='v').length+' business listings only)")
a=cut(a,"'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census","</div>'","'<div class=\"ednote\">Ward figures are from Census 2011 (Stats SA) on the 2016 ward boundaries: Stats SA has not published Census 2022 by ward. Residents in 2022 are an estimate (see Method).</div>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Former city'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Part of the city'],['nt','Ward'],['a','Address'],['ti','Evidence'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'CRA register':'OpenStreetMap only'):c[k]||''","k=='ti'?EVL[c.ti]:c[k]||''")
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","EVS[c.ti]")
a=rep(a,"const h=['name','family','register','tradition','address','postal_code','former_city','neighbourhood','languages','revenue_cad','placed','evidence','website','latitude','longitude'];","const h=['name','family','listed_in','tradition','address','city_part','ward','languages','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.rev||'',c.p,c.ti=='d'?'CRA register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.b,c.nt,c.L.join('; '),c.p,EVL[c.ti],c.w,c.la,c.lo]")
a=rep(a,"a.download='toronto_churches.csv'","a.download='johannesburg_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Subway stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Gautrain stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic board schools ('+c(0)+')';o[3].textContent='Catholic independent schools ('+c(1)+')';o[4].textContent='Other Christian independent schools ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'","o[1].textContent='All '+LY.sch.length+' schools';o[2].textContent='Catholic ('+c(0)+')';o[3].textContent='Anglican ('+c(1)+')';o[4].textContent='Other Christian ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Toronto churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Johannesburg churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/mnt/project-files/johannesburg-church-map/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r'Toronto|eighbourhood|ormer cit|CRA|T3010|Canada|C\$|Subway|LIM-AT|not Christian \'\+',a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N:,} churches in the City of Johannesburg, for churches, denominations, mission groups and researchers planning where to serve. Churches from church lists, OpenStreetMap and public business listings across {NALL} wards, with population group, home language, unemployment, informal dwellings, growth since 2011, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
short=f"Free map of {N:,} churches in the City of Johannesburg by ward, for churches, mission groups and researchers planning where to serve."
title=f"Johannesburg church map: {N:,} churches by ward | ChurchMaps"
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/johannesburg/","url":"https://churchmaps.org/johannesburg/","name":f"Map of {N:,} Johannesburg churches, by ward","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/johannesburg/#dataset","name":"Johannesburg Churches and Johannesburg Data","url":"https://churchmaps.org/johannesburg/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"City of Johannesburg, Gauteng, South Africa"},"temporalCoverage":"2011/2026","distribution":[{"@type":"DataDownload","name":"johannesburg_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/johannesburg/data/johannesburg_churches.csv"},{"@type":"DataDownload","name":"johannesburg_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/johannesburg/data/johannesburg_churches.geojson"},{"@type":"DataDownload","name":"johannesburg_wards.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/johannesburg/data/johannesburg_wards.csv"}],"subjectOf":{"@type":"WebPage","url":"https://churchmaps.org/johannesburg/facts/"},"keywords":["churches","church map","church planting","mission","census","open data","Johannesburg","Soweto","South Africa"]}]}
head=src[:src.index('<style')]
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+short+'">',head)
head=head.replace('https://churchmaps.org/toronto/','https://churchmaps.org/johannesburg/').replace('https://churchmaps.org/previews/toronto.png','https://churchmaps.org/previews/johannesburg.png').replace('content="en_CA"','content="en_ZA"')
head=re.sub(r'<title>[^<]*</title>','<title>'+title+'</title>',head)
head=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="Map of {N:,} Johannesburg churches, by ward">',head)
head=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+desc+'">',head)
head=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',head,flags=re.S)
assert 'oronto' not in head,head
tail=src[k:].replace('data-map="Toronto"','data-map="Johannesburg"')
assert 'oronto' not in tail.replace('/toronto/',''),tail[:500]
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n'+tail
os.makedirs(R+'johannesburg/data',exist_ok=True)
open(R+'johannesburg/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','address':'listed street address','loc':'middle of the suburb named (approximate)','listing':'point in a business listing (Overture Maps)','none':'not placed'}
EV={'d':'church list','s':'OpenStreetMap only','v':'business listing only'}
with open(R+'johannesburg/data/johannesburg_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','network_source','listed_in','address','city_part','ward','languages_in_name','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c.get('nw',''),c.get('nws',''),c['dn'],c['a'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],EV[c['ti']],c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'city_part':c['b'],'ward':c['nt'],'placed':PL[c['p']],'evidence':EV[c['ti']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'johannesburg/data/johannesburg_churches.geojson','w'),ensure_ascii=False)
K=['pop','p11','grow','u16','y1732','o65','blk','col','ind','wht','zul','eng','afr','sot','tsw','nso','xho','tso','ven','nbl','ssw','lot','unemp','inf','bky','noinc','nomat','noschool','higher','flat','hostel','ch','ppc','beyond','gap']
with open(R+'johannesburg/data/johannesburg_wards.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['ward_id','ward','city_part','places']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_need','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*6)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
