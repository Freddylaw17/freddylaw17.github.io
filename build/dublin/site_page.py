# Build dublin/index.html from the Toronto page (same layout and app), with Dublin text, data and layers. English only.
import json,sys,re,os,csv
R='/home/user/freddylaw17.github.io/'
src=open(R+'toronto/index.html').read()
D=json.load(open('/tmp/dub/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Dublin Churches and Dublin Data</h1><p>A free, open map of {N:,} churches with a public source across County Dublin's {NALL} electoral divisions and {NB} local authority areas (Dublin City, Dún Laoghaire–Rathdown, Fingal and South Dublin): {ND:,} from the church lists of the Catholic Archdiocese of Dublin, the Church of Ireland Diocese of Dublin and Glendalough, the Methodist Church in Ireland, the Redeemed Christian Church of God and the Presbyterian Church in Ireland, and {NS} from OpenStreetMap only. Area colours show residents and religion in Census 2022, birthplace, languages, unemployment, social housing, growth since 2016, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/nyc/">New York church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Toronto Churches and <em>Toronto Data</em> <span class="pv">Version 1.0</span></h1>',f'<h1 class="title">Dublin Churches and <em>Dublin Data</em> <span class="pv">Version {VER}</span></h1>')
body=re.sub(r'a sourced directory with stated gaps · \d+ December 2026','a sourced directory with stated gaps · '+DATE,body)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from denominations\u2019 own church lists and <span id="ns"></span> from OpenStreetMap only. Some churches are still missing, above all new and migrant churches that meet in business parks, hotels, schools and community centres. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">CRA charity register</option><option value="s">OpenStreetMap only</option>','<option value="d">Denomination\u2019s church list</option><option value="s">OpenStreetMap only</option>')
body=rep(body,'<label class="lbl" for="fb">Former city</label>','<label class="lbl" for="fb">Local authority</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the listed address</option><option value="loc">Middle of the place named (approximate)</option><option value="area">Electoral division centre (address not shown)</option></select>')
body=rep(body,'<option value="b">Sort: former city</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: local authority</option><option value="nt">Sort: electoral division</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and local area, and the evidence for it (a denomination\u2019s church list, or OpenStreetMap only). There is no ranking: attendance is not published.</span>')
body=rep(body,'<h2>Toronto data: colour the neighbourhoods</h2>','<h2>Dublin data: colour the electoral divisions</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 158 neighbourhoods by</label>',f'<label class="lbl" for="wm">Colour the {NALL} electoral divisions by</label>')
body=rep(body,'Outlines the neighbourhoods in the highest quarter on both measures','Outlines the electoral divisions in the highest quarter on both measures')
body=rep(body,'<option value="nta">158 neighbourhoods (City of Toronto)</option><option value="bor">6 former cities (residents-weighted)</option>',f'<option value="nta">{NALL} electoral divisions (Census 2022)</option><option value="bor">{NB} local authority areas (residents-weighted)</option>')
x=body.index('<label class="chk"><input type="checkbox" id="wcc">');y=body.index('</div>',body.index('<div class="hint">',x))+6
body=body[:x]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> electoral divisions that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an electoral division to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map: four parts with equal weight (not Christian, need, residents per church within a 15-minute walk, growth). Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[y:]
x=body.index('<div class="pane" id="pane-x" hidden>');y=body.index('</aside>',x)
body=body[:x]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Local authority outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Local authority names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> DART, rail and Luas lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations and stops</option><option value="ada">Rail and DART stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools and theological colleges</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic ethos</option><option value="e">Church of Ireland ethos</option><option value="o">Other Christian ethos</option><option value="y">Theological colleges</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap lines, stations and schools. Only schools whose ethos is tagged on OpenStreetMap are shown, so many are missing: about nine in ten Irish primary schools have a Catholic patron.</div>
    </div></div>
  '''+body[y:]
body=rep(body,'aria-label="Map of Toronto neighbourhoods and churches"','aria-label="Map of Dublin electoral divisions and churches"')
body=rep(body,'aria-label="Details of the selected church or neighbourhood"','aria-label="Details of the selected church or electoral division"')
bad=[m.start() for m in re.finditer('Toronto|eighbourhood|ormer cit|CRA|Canada',body.replace('<a href="/toronto/">',''))]
assert not bad,[body[x-80:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
C22='Census 2022 (CSO small area statistics)'
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Four parts, each ranked 0–100 across the NGAP electoral divisions, then averaged: share not Christian (estimated from Census 2022), need (unemployment and social housing, Census 2022), residents per church within a 15-minute walk, and population growth 2016–2022. Higher = a larger gap. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from where people live. Above 20,000 means few residents can reach any church on this map','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on the OpenStreetMap path network from residential buildings, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the electoral division, Census 2022 residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chr:['Christian, % (estimate)','%','Census 2022: Catholic, plus the Christian share of \u201cother religion\u201d in the local authority (detailed table F5051). Small areas publish only Catholic, other, none and not stated','Religion (Census 2022)'],
 cath:['Catholic, %','%','C22','Religion (Census 2022)'],
 othr:['Other religion (including Church of Ireland, Orthodox, Presbyterian, Muslim and others), %','%','C22. About 60% of this group is Christian across Dublin','Religion (Census 2022)'],
 norel:['No religion, %','%','C22','Religion (Census 2022)'],nsrel:['Religion not stated, %','%','C22','Religion (Census 2022)'],
 pop:['Residents (Census 2022)','','C22, usually resident population','People'],
 u15:['Aged under 15','%','C22','People'],o65:['Aged 65 or over','%','C22','People'],opar:['One-parent families, % of households','%','C22','People'],
 bornab:['Born outside Ireland','%','C22, place of birth','Birthplace and background'],buk:['Born in the UK','%','C22','Birthplace and background'],bpl:['Born in Poland','%','C22','Birthplace and background'],
 beu:['Born elsewhere in the EU','%','C22: EU27 apart from Ireland and Poland','Birthplace and background'],bin_:['Born in India','%','C22','Birthplace and background'],brw:['Born outside the EU and UK (apart from India)','%','C22: rest of the world','Birthplace and background'],
 noncit:['Not Irish citizens','%','C22, citizenship stated','Birthplace and background'],
 ow:['Other White background','%','C22, ethnic or cultural background','Birthplace and background'],blk:['Black or Black Irish','%','C22','Birthplace and background'],asn:['Asian or Asian Irish','%','C22','Birthplace and background'],trav:['Irish Traveller','%','C22','Birthplace and background'],
 flang:['Speak a language other than English or Irish at home, per 100 residents','%','C22, speakers of foreign languages','Languages'],lpl:['Speak Polish at home, per 100 residents','%','C22','Languages'],lfr:['Speak French at home, per 100 residents','%','C22','Languages'],les:['Speak Spanish at home, per 100 residents','%','C22','Languages'],
 engpoor:['Speak English not well or not at all, per 100 residents','%','C22, ability to speak English (speakers of other languages)','Languages'],
 irdaily:['Speak Irish daily outside school','%','C22, residents aged 3 and over','Languages'],
 unemp:['Unemployed, % of the labour force','%','C22, principal economic status','Need'],
 soc:['Social housing (rented from the council or a housing body), % of households','%','C22, tenure','Need'],
 low:['Semi-skilled or unskilled work, % with a social class','%','C22, social class','Need'],
 noterl:['Education ended at lower secondary or below, % aged 15+','%','C22, highest level completed (stated)','Need'],
 prent:['Renting from a private landlord, % of households','%','C22, tenure','Housing and growth'],flat:['Flats and apartments, % of households','%','C22, type of accommodation','Housing and growth'],
 new16:['Homes built 2016 or later, % of households','%','C22, year built (stated)','Housing and growth'],
 grow:['Population change 2016–2022','%','Census 2016 and 2022 small areas, added up to 2022 electoral divisions','Housing and growth']};
""".replace('NGAP',str(NG)).replace("'C22'","'"+C22+"'").replace("'C22,","'"+C22+",").replace("'C22:","'"+C22+":").replace("'C22.","'"+C22+".")
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','cath','othr','norel','nsrel','u15','o65','opar','bornab','buk','bpl','beu','bin_','brw','noncit','ow','blk','asn','trav','flang','lpl','lfr','les','engpoor','irdaily','unemp','soc','low','noterl','prent','flat','new16'])")
a=rep(a,"k=='inc'?'C$'+Math.round(v).toLocaleString():(k=='pipe'||k=='built')?v.toFixed(1):","k=='grow'?(v>0?'+':'')+v.toFixed(1)+'%':")
a=rep(a,"/* ---------- former-city figures (residents-weighted mean of neighbourhood values) */","/* ---------- local authority figures (residents-weighted mean of electoral division values) */")
a=rep(a,"const SGB=[[43.58,-79.64],[43.86,-79.11]];","const SGB=[[53.25,-6.45],[53.47,-6.06]];")
a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[43.2,-80.3],[44.2,-78.5]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[52.9,-7.0],[53.9,-5.6]]")
a=rep(a,"'Data: City of Toronto (Open Government Licence – Toronto), Statistics Canada 2021 Census, Canada Revenue Agency (Open Government Licence – Canada), © OpenStreetMap contributors (ODbL)'","'Data: Central Statistics Office Census 2022 and boundaries (Tailte Éireann, CC BY 4.0), church lists of the denominations named on each card, © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the street address in the denomination\u2019s list, looked up on OpenStreetMap (Nominatim).',loc:'at the middle of the place named in its address, because the street could not be found: the point is approximate.',area:'at the middle of its electoral division, because the meeting address may be a home and is not shown.',none:'not placed on the map: the address could not be found.'};")
a=rep(a,"const SCG=['Catholic board','Catholic independent','Other Christian independent','Theological college']","const SCG=['Catholic ethos','Church of Ireland ethos','Other Christian ethos','Theological college']")
a=rep(a,"(sem?'Theological college or seminary':esc(SCG[s[3]])+' school · '+esc(s[5]||'')+'<br>City of Toronto school locations')","(sem?'Theological college or institute':'School · '+esc(s[5]||'')+'<br>Ethos as tagged on OpenStreetMap')")
a=rep(a,"g.fillText('Toronto Churches and Toronto Data',x0+10,y0+20)","g.fillText('Dublin Churches and Dublin Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Former cities: ':'Neighbourhoods: ')","(S.unit=='bor'?'Local authorities: ':'Electoral divisions: ')")
a=rep(a,"'churchmaps.org/toronto · data '","'churchmaps.org/dublin · data '")
a=rep(a,"a.download='toronto_church_map.png'","a.download='dublin_church_map.png'")
a=rep(a,"['#fb','Former city']","['#fb','Local authority']")
a=rep(a,"(S.unit!='nta'?' (neighbourhoods only)':'')","(S.unit!='nta'?' (electoral divisions only)':'')")
a=rep(a,"+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' former cities</button>","+' electoral divisions</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' local authorities</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Former-city figures are residents-weighted means of their neighbourhoods.')","(S.unit=='nta'?'Eight equal groups of electoral divisions.':'Local authority figures are residents-weighted means of their electoral divisions.')")
a=rep(a,"'. Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length+' neighbourhoods the two '","'. Dark outline: the '+Q2.hi.size+' electoral divisions in the highest quarter on both. Across '+Q2.P.length+' electoral divisions the two '")
a=rep(a,"aria-label=\"Each dot is a neighbourhood: first measure","aria-label=\"Each dot is an electoral division: first measure")
a=rep(a,"'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> neighbourhoods in the top fifth","'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> electoral divisions in the top fifth")
a=rep(a,"(ks||['chr','lim','soc','beyond','ppc'])","(ks||['chr','unemp','soc','beyond','ppc'])")
# church card
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<dt>Placed</dt>",x)
CARD=r"""'<dl><dt>Listed in</dt><dd>'+esc(c.dn||'not found in the denomination lists used here')+'</dd>'+(c.nw?'<dt>Denomination or network</dt><dd>'+esc(c.nw)+' <small>('+({name:'from its name',osm:'from the denomination tag on OpenStreetMap',website:'from its own website',directory:'listed in that body\u2019s own church list'}[c.nws]||'')+')</small></dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the meeting address may be a home':'not given in the records'))+(c.z?' '+esc(c.z):'')+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"(c.ti=='d'?'a registered charity on the Canada Revenue Agency list of charities (Christianity)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found on the CRA charity register under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may be registered under another name, or it may have moved or closed')","(c.ti=='d'?'listed by its denomination (see above)'+(c.ev?', also mapped on OpenStreetMap':', not mapped on OpenStreetMap')+'; not checked on the street':'not found in the denomination lists used here. Shown because OpenStreetMap maps it as a Christian place of worship. It may be listed under another name, or it may have moved or closed')")
a=rep(a,"encodeURIComponent('Toronto')","encodeURIComponent('Dublin')")
a=rep(a,"'<h3>Its neighbourhood: '","'<h3>Its electoral division: '")
a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">Attendance is not published and this map does not estimate it. Irish churches publish no common financial return, so size is not shown.</div>';")
a=rep(a,"' in the middle Toronto neighbourhood'","' in the middle Dublin electoral division'")
a=rep(a,"<div class=\"tag\">Neighbourhood · '+esc(n.b)+(n.r?' · '+esc(n.r):'')+'</div>","<div class=\"tag\">Electoral division · '+esc(n.b)+(n.r?' · '+esc(n.r)+' area':'')+'</div>")
a=rep(a,"<dt>Residents, 2021 Census</dt>","<dt>Residents, Census 2022</dt>")
a=rep(a,"ntaRows(n,['chr','cath','ang','unit','orth','prot','cnos','norel','isl','hin','u15','o65','imm','vm','olang','lim','soc','inc','hi','rent','pipe'])","ntaRows(n,['chr','cath','othr','norel','u15','o65','bornab','noncit','blk','asn','flang','unemp','soc','low','noterl','flat','prent','new16','grow'])")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this neighbourhood</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this electoral division</button></div>'")
a=rep(a,"+' on the CRA register, '+","+' from church lists, '+")
a=cut(a,"'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census","</div>'","'<div class=\"ednote\">All figures are from Census 2022 small area population statistics (Central Statistics Office) for this electoral division; the Christian share is an estimate (see Method).</div>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Former city'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Local authority'],['nt','Electoral division'],['a','Address'],['ti','Evidence'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'CRA register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'church list':'OpenStreetMap only'):c[k]||''")
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?'church list':'OpenStreetMap')")
a=rep(a,"const h=['name','family','register','tradition','address','postal_code','former_city','neighbourhood','languages','revenue_cad','placed','evidence','website','latitude','longitude'];","const h=['name','family','listed_in','tradition','address','eircode','local_authority','electoral_division','languages','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.rev||'',c.p,c.ti=='d'?'CRA register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'church list':'OpenStreetMap only',c.w,c.la,c.lo]")
a=rep(a,"a.download='toronto_churches.csv'","a.download='dublin_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Subway stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent='Rail and DART stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=rep(a,"o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic board schools ('+c(0)+')';o[3].textContent='Catholic independent schools ('+c(1)+')';o[4].textContent='Other Christian independent schools ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'","o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic ethos ('+c(0)+')';o[3].textContent='Church of Ireland ethos ('+c(1)+')';o[4].textContent='Other Christian ethos ('+c(2)+')';o[5].textContent='Theological colleges ('+c(3)+')'")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Toronto churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Dublin churches with a source'")
# findings + about
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/mnt/project-files/dublin-church-map/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r'Toronto|eighbourhood|ormer cit|CRA|T3010|Canada|C\$|Subway|LIM-AT',a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N:,} churches in County Dublin, for churches, denominations, mission groups and researchers planning where to serve. Churches from denominations\u2019 own lists and OpenStreetMap across {NALL} electoral divisions, with Census 2022 religion, birthplace, languages, unemployment, social housing, growth since 2016, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."
short=f"Free map of {N:,} churches in County Dublin, for churches, denominations, mission groups and researchers planning where to serve."
title=f"Dublin church map: {N:,} churches by electoral division | ChurchMaps"
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/dublin/","url":"https://churchmaps.org/dublin/","name":f"Map of {N:,} Dublin churches, by electoral division","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/dublin/#dataset","name":"Dublin Churches and Dublin Data","url":"https://churchmaps.org/dublin/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"County Dublin, Ireland"},"temporalCoverage":"2016/2026","distribution":[{"@type":"DataDownload","name":"dublin_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/dublin/data/dublin_churches.csv"},{"@type":"DataDownload","name":"dublin_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/dublin/data/dublin_churches.geojson"},{"@type":"DataDownload","name":"dublin_electoral_divisions.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/dublin/data/dublin_electoral_divisions.csv"}],"subjectOf":{"@type":"WebPage","url":"https://churchmaps.org/dublin/facts/"},"keywords":["churches","church map","church planting","mission","census","open data","Dublin","Ireland"]}]}
head=src[:src.index('<style')]
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+short+'">',head)
head=head.replace('https://churchmaps.org/toronto/','https://churchmaps.org/dublin/').replace('https://churchmaps.org/previews/toronto.png','https://churchmaps.org/previews/dublin.png').replace('content="en_CA"','content="en_IE"')
head=re.sub(r'<title>[^<]*</title>','<title>'+title+'</title>',head)
head=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="Map of {N:,} Dublin churches, by electoral division">',head)
head=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+desc+'">',head)
head=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',head,flags=re.S)
assert 'oronto' not in head,head
tail=src[k:].replace('data-map="Toronto"','data-map="Dublin"')
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n'+tail
os.makedirs(R+'dublin/data',exist_ok=True)
open(R+'dublin/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','address':'listed street address','loc':'middle of the place named (approximate)','area':'electoral division centre (address withheld)','none':'not placed'}
with open(R+'dublin/data/dublin_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','network_source','listed_in','address','eircode','local_authority','electoral_division','languages_in_name','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c.get('nw',''),c.get('nws',''),c['dn'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],'church list' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'local_authority':c['b'],'electoral_division':c['nt'],'placed':PL[c['p']],'evidence':'church list' if c['ti']=='d' else 'OpenStreetMap only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'dublin/data/dublin_churches.geojson','w'),ensure_ascii=False)
K=['pop','p16','grow','chr','cath','othr','norel','nsrel','u15','o65','opar','bornab','buk','bpl','beu','bin_','brw','noncit','ow','blk','asn','trav','flang','lpl','lfr','les','engpoor','irdaily','unemp','soc','low','noterl','prent','flat','new16','ch','ppc','beyond','gap']
with open(R+'dublin/data/dublin_electoral_divisions.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['ed_id','electoral_division','local_authority','local_electoral_area']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_not_christian','part_need','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
