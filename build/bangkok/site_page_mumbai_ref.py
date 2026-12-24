# Build mumbai/index.html from the Sydney page (same layout and app), with Mumbai text, data and layers.
import json,sys,re,os,csv
R='/home/user/freddylaw17.github.io/'
sy=open(R+'sydney/index.html').read()
D=json.load(open('/tmp/mum/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NA=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
VER='1.0';DATE='22 December 2026';ISO='2026-12-22'
b0=sy.index('<body');b1=sy.index('<script>/* @preserve')
body=sy[b0:b1]
i=sy.index('\nconst D=');j=sy.index(';\n',i);k=sy.index('</script>',j)
app=sy[j+2:k]
li=sy.index('<script>/* @preserve');lj=sy.index('</script>',li)+9
leaflet=sy[li:lj]
style=sy[sy.index('<style'):b0]
def rep(src,old,new,cnt=1):
    n=src.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:120]))
    return src.replace(old,new)
def cut(src,a,b,new,inc_b=True):
    x=src.index(a);y=src.index(b,x)+(len(b) if inc_b else 0)
    return src[:x]+new+src[y:]
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Mumbai Churches and Mumbai Data</h1><p>A free, open map of {N} churches with a public source across Greater Mumbai's {NB} administrative wards and {NA} electoral wards: {ND} Catholic parishes from the Archdiocese of Bombay directory and {NS} other churches from OpenStreetMap. Ward colours show Census 2011 residents, slum clusters, walking access to churches and a two-part Church Presence Gap Index.</p><p>It is a sourced directory with large stated gaps, not a census: most Protestant, Pentecostal and Orthodox congregations are not yet listed. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/singapore/">Singapore church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Sydney Churches and <em>Sydney Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Mumbai Churches and <em>Mumbai Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> Catholic parishes from the Archdiocese of Bombay directory and <span id="ns"></span> other churches from OpenStreetMap. Most Protestant, Pentecostal and Orthodox congregations are not listed yet, and house churches are left out on purpose. Few dots in a ward means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">ACNC Charity Register</option><option value="s">OpenStreetMap only</option>','<option value="d">Archdiocese of Bombay directory</option><option value="s">OpenStreetMap only</option>')
body=rep(body,'<label class="lbl" for="fb">Council</label>','<label class="lbl" for="fb">Administrative ward</label>')
body=rep(body,'<label class="lbl" for="fl">Language or community</label>','<label class="lbl" for="fl">Language of worship</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="area">Locality or postcode centre (approximate)</option></select>')
body=rep(body,'<option value="b">Sort: council</option><option value="nt">Sort: local area</option>','<option value="b">Sort: administrative ward</option><option value="nt">Sort: electoral ward</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and electoral ward, and the source for it (the Archdiocese of Bombay directory, or OpenStreetMap only). There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Sydney data: colour the local areas</h2>','<h2>Mumbai data: colour the electoral wards</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 359 local areas by</label>',f'<label class="lbl" for="wm">Colour the {NA} electoral wards by</label>')
body=rep(body,'Outlines the local areas in the highest quarter on both measures','Outlines the electoral wards in the highest quarter on both measures')
body=rep(body,'<option value="nta">373 local areas (ABS SA2)</option><option value="bor">34 councils (residents-weighted)</option>',f'<option value="nta">{NA} electoral wards (prabhags)</option><option value="bor">{NB} administrative wards (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> electoral wards that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a ward to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight (residents per church within a 15-minute walk, and the estimated share of residents in slum clusters), because Mumbai has no ward figures for religion or recent growth. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Ward colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> Administrative ward outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> Administrative ward names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade wards with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Suburban railway and Metro lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Metro stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic schools</option><option value="e">Protestant-founded schools</option><option value="o" hidden>Other</option><option value="y" hidden>Seminaries</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a Catholic or Protestant foundation, so many are missing).</div>
    </div></div>
  '''+body[j:]
body=rep(body,'aria-label="Map of Greater Sydney local areas and churches"','aria-label="Map of Greater Mumbai wards and churches"')
body=rep(body,'aria-label="Details of the selected church or local area"','aria-label="Details of the selected church or ward"')
bad=[m.start() for m in re.finditer(r'Sydney|ACNC|SA2|[Cc]ouncil|\b[Ss]uburb\b|local area',body.replace('<a href="/singapore/">Singapore church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), two parts','','Two parts, each ranked 0–100 across the NGAP electoral wards, then averaged: residents per church within a 15-minute walk, and the estimated share of residents in slum clusters. Higher = a larger gap. Tap a ward for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m, from residents placed on a 160 m grid. The church list is very incomplete outside the Catholic parishes','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','1,200 m on the OpenStreetMap street and path network, to churches on this map. The list misses most Protestant and Pentecostal congregations','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the ward, Census 2011 residents. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (Census 2011)','','Census of India 2011, by BMC electoral ward (2017 delimitation)','People'],
 dens:['Residents per square kilometre (2011)','','Census 2011 residents divided by ward land area','People'],
 sc:['Scheduled Castes, % of residents','%','Census 2011, by electoral ward. Context only, not a measure of need','People'],
 st:['Scheduled Tribes, % of residents','%','Census 2011, by electoral ward. Context only, not a measure of need','People'],
 slum:['Residents living in slum clusters, % (estimate)','%','Estimate: residents spread by mapped housing and slum land, set to the Census 2011 total (41.8%). Slum clusters from the Slum Rehabilitation Authority map (DataMeet)','Housing and need'],
 slumland:['Land in slum clusters, %','%','Slum Rehabilitation Authority slum cluster map (DataMeet), share of ward land','Housing and need']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','sc','st','slum','slumland'])")
a=rep(a,"k=='inc'?'A$'+Math.round(v).toLocaleString():k=='disd'?String(Math.round(v))","k=='dens'?Math.round(v).toLocaleString()")
a=rep(a,"k=='ppc'?(v>=50000?'50,000 or more':Math.round(v).toLocaleString())","k=='ppc'?(v>=500000?'500,000 or more':(Math.round(v/1000)*1000).toLocaleString())")
a=rep(a,"/* ---------- council figures (residents-weighted mean of local-area values) */","/* ---------- administrative-ward figures (residents-weighted mean of electoral-ward values) */")
a=rep(a,"const SGB=[[-34.15,150.45],[-33.25,151.36]];","const SGB=[[18.89,72.77],[19.28,72.99]];")
a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-34.9,149.4],[-32.4,152.2]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[18.6,72.4],[19.6,73.3]]")
a=rep(a,"'Data: Australian Bureau of Statistics (CC BY 4.0), ACNC Charity Register (CC BY 3.0 AU), G-NAF © Geoscape Australia, © OpenStreetMap contributors (ODbL)'","'Data: Census of India 2011 and BMC ward and SRA slum maps via DataMeet (CC BY-SA 2.5 IN), Archdiocese of Bombay parish directory, © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',area:'approximately, at the centre of its locality or postcode area, read from its published address. It may be a kilometre or more out.',none:'not placed on the map.'};")
a=rep(a,"const SCG=['Catholic','Anglican','Other Christian','Theological college'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];","const SCG=['Catholic','Protestant-founded','Other Christian','Seminary'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];")
a=rep(a,"(sem?'Theological or Bible college; a registered charity':esc(SCG[s[3]])+' school, from OpenStreetMap and its name')","(sem?'Seminary':esc(SCG[s[3]])+' '+esc(s[4]).toLowerCase()+', from OpenStreetMap and its name')")
a=rep(a,"g.fillText('Sydney Churches and Sydney Data',x0+10,y0+20)","g.fillText('Mumbai Churches and Mumbai Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Councils: ':'Local areas: ')","(S.unit=='bor'?'Administrative wards: ':'Electoral wards: ')")
a=rep(a,"'churchmaps.org/sydney · data '","'churchmaps.org/mumbai · data '")
a=rep(a,"a.download='sydney_church_map.png'","a.download='mumbai_church_map.png'")
a=rep(a,"['#fb','Council']","['#fb','Administrative ward']")
a=rep(a,"'<span><i style=\"background:#fff;border-color:#17192a\"></i>station or stop</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>station</span>'")
a=rep(a,"(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'theological or Bible college':n+' school')","(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'seminary':n+' school')")
a=rep(a,"(S.unit!='nta'?' (local areas only)':'')","(S.unit!='nta'?' (electoral wards only)':'')")
a=rep(a,"+' local areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' councils</button>","+' electoral wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' administrative wards</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of local areas.':'Council figures are residents-weighted means of their local areas.')","(S.unit=='nta'?'Eight equal groups of electoral wards.':'Administrative-ward figures are residents-weighted means of their electoral wards.')")
for old,new in [("' local areas in the highest quarter on both","' electoral wards in the highest quarter on both"),("' local areas the two '","' electoral wards the two '"),("Each dot is a local area: first measure","Each dot is an electoral ward: first measure"),("<b>Dark outline:</b> local areas in the top fifth","<b>Dark outline:</b> electoral wards in the top fifth")]:
    if a.count(old)!=1: print('WARN',a.count(old),old)
    a=a.replace(old,new)
a=rep(a,"(ks||['chr','disd','soc','beyond','ppc'])","(ks||['slum','dens','beyond','ppc'])")
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+(c.ti=='d'?'Archdiocese of Bombay parish directory':'OpenStreetMap only')+'</dd><dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.ti=='d'?'not shown: the published address is a flat or room in a residential building':'not given in the records'))+'</dd><dt>Ward</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' administrative ward':'not placed')+'</dd>'+(c.L.length?'<dt>Language of worship</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a parish of the Archdiocese of Bombay'+(c.ev?', building matched on OpenStreetMap':', building not matched on OpenStreetMap')+'; not checked on the street':'a named Christian place of worship on OpenStreetMap, not in a church directory used here. Its denomination was checked by name against public sources where possible; it may have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Sydney')","encodeURIComponent('Mumbai')")
a=rep(a,"'<h3>Its local area: '","'<h3>Its electoral ward: '")
a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">Attendance and finances are not published for Mumbai churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Sydney local area'","' in the middle Mumbai electoral ward'")
a=rep(a,"<div class=\"tag\">Local area (ABS SA2) · '+esc(n.b)+' council · '+esc(n.r)+'</div>","<div class=\"tag\">Electoral ward (prabhag) · '+esc(n.b)+' administrative ward · '+esc(n.r)+'</div>")
a=rep(a,"'<dl><dt>Residents, June 2025</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','chr','cath','ang','orth','prot','norel','isl','hin','bud','u15','o65','os','olang','disd','soc','inc','flat','rent'])+'</dl>'","'<dl><dt>Residents, Census 2011</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Land area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','slum','slumland','sc','st'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>not Christian '+gr[3][0]+' · need '+gr[3][1]+' · residents per church '+gr[3][2]+' · growth '+gr[3][3]+'</dd>","<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · slum share '+gr[3][1]+'</dd>")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this area</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this ward</button></div>'")
a=rep(a,"+' on the ACNC register, '+","+' Archdiocese parishes, '+")
a=rep(a,"'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in schools, halls and offices.</p>')+","'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in halls, schools, offices and homes, and most Protestant churches are not listed yet.</p>')+")
a=cut(a,"'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census","</div>'","'<div class=\"ednote\">Residents and Scheduled Caste and Tribe figures are from the 2011 Census, the latest held; slum figures from the Slum Rehabilitation Authority map. Religion is not published by ward.</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in June 2025: national park, industrial, airport, business or institutional land. Not ranked.</p>'","'<p>Fewer than 1,000 residents in 2011. Not ranked.</p>'")
a=rep(a,"'<p class=\"hint\">Not ranked: no disadvantage score published for this area.</p>'","'<p class=\"hint\">Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Council'],['nt','Local area'],['a','Address'],['est','Established'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Administrative ward'],['nt','Electoral ward'],['a','Address'],['ti','Source'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'ACNC register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'Archdiocese directory':'OpenStreetMap only'):c[k]||''")
a=rep(a,"const h=['name','family','register','tradition','address','postcode','council','local_area','languages','established','placed','evidence','website','latitude','longitude'];","const h=['name','family','source','tradition','address','postcode','administrative_ward','electoral_ward','languages','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.est||'',c.p,c.ti=='d'?'ACNC register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'Archdiocese directory':'OpenStreetMap only',c.w,c.la,c.lo]")
a=rep(a,"a.download='sydney_churches.csv'","a.download='mumbai_churches.csv'")
a=rep(a,"o[3].textContent='Anglican schools ('+c(1)+')';o[4].textContent='Other Christian schools ('+c(2)+')';o[5].textContent='Theological and Bible colleges ('+c(3)+')'","o[3].textContent='Protestant-founded schools ('+c(1)+')'")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Sydney churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Mumbai churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/mum/site/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Sydney|ACNC|SA2|[Cc]ouncil|SEIFA|A\$|\b[Ss]uburb\b|G-NAF|local area|June 2025|2021 Census",a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/mumbai/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Mumbai church map: {N} churches by ward | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Mumbai churches, by ward">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/mumbai/"><meta property="og:image" content="https://churchmaps.org/previews/mumbai.png"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N} churches in Greater Mumbai with a public source, for churches, denominations, mission groups and researchers planning where to serve: {ND} Catholic parishes from the Archdiocese of Bombay directory and {NS} other churches from OpenStreetMap, across {NB} administrative and {NA} electoral wards, with Census 2011 residents, slum clusters, walking access and a two-part Church Presence Gap Index. A sourced directory with large stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/mumbai/","url":"https://churchmaps.org/mumbai/","name":f"Map of {N} Mumbai churches, by ward","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/mumbai/#dataset","name":"Mumbai Churches and Mumbai Data","url":"https://churchmaps.org/mumbai/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Greater Mumbai (Brihanmumbai Municipal Corporation), Maharashtra, India"},"temporalCoverage":"2011/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Mumbai"></script>\n</body>\n</html>\n'
os.makedirs(R+'mumbai/data',exist_ok=True)
open(R+'mumbai/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','area':'locality or postcode centre (approximate)','none':'not placed'}
with open(R+'mumbai/data/mumbai_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','source','address','postcode','administrative_ward','electoral_ward','languages_of_worship','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c['t'],'Archdiocese of Bombay directory' if c['ti']=='d' else 'OpenStreetMap only',c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'administrative_ward':c['b'],'electoral_ward':c['nt'],'placed':PL[c['p']],'source':'Archdiocese of Bombay directory' if c['ti']=='d' else 'OpenStreetMap only','website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'mumbai/data/mumbai_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','slum','slumland','sc','st','ch','ppc','beyond','gap']
with open(R+'mumbai/data/mumbai_wards.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['electoral_ward_no','electoral_ward','administrative_ward','district','land_km2','residents_2011','residents_per_km2','slum_residents_pct_est','slum_land_pct','scheduled_castes_pct','scheduled_tribes_pct','churches_per_10000','residents_per_church_15min','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_residents_per_church','part_slum_share','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*5)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
