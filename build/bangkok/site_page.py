# Build bangkok/index.html from the Sydney page (same layout and app), with Bangkok text, data and layers.
import json,sys,re,os,csv
R='/home/user/site/'
sy=open(R+'sydney/index.html').read()
D=json.load(open('/tmp/bkk/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND;NC=sum(1 for c in D['cong'] if c['g']=='C');NP=N-NC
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Bangkok Churches and Bangkok Data</h1><p>A free, open map of {N} churches with a public source across Bangkok\u2019s {NB} districts (khet) and {NA} subdistricts (khwaeng): {NC} Catholic churches and {NP} Protestant, Adventist and Orthodox churches, from Overture Maps place listings and OpenStreetMap, each checked by name. Subdistrict colours show residents (2025 census), population change, walking access to churches and a two-part Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census: churches that meet in homes, offices and hotels are often missing. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/singapore/">Singapore church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Sydney Churches and <em>Sydney Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Bangkok Churches and <em>Bangkok Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from Overture Maps place listings (some also on OpenStreetMap) and <span id="ns"></span> from OpenStreetMap only. Churches that meet in homes, offices, hotels and shops are often missing, and churches outside mainstream Christianity are left out on purpose. Few dots in a subdistrict means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">ACNC Charity Register</option><option value="s">OpenStreetMap only</option>','<option value="d">Overture Maps place listing</option><option value="s">OpenStreetMap only</option>')
body=rep(body,'<label class="lbl" for="fb">Council</label>','<label class="lbl" for="fb">District (khet)</label>')
body=rep(body,'<label class="lbl" for="fl">Language or community</label>','<label class="lbl" for="fl">Network or church body</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="listing">At its place-listing point</option><option value="area">Subdistrict centre (address withheld)</option></select>')
body=rep(body,'<option value="b">Sort: council</option><option value="nt">Sort: local area</option>','<option value="b">Sort: district</option><option value="nt">Sort: subdistrict</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and subdistrict, and the source for it (an Overture Maps place listing, or OpenStreetMap only). There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Sydney data: colour the local areas</h2>','<h2>Bangkok data: colour the subdistricts</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 359 local areas by</label>',f'<label class="lbl" for="wm">Colour the {NA} subdistricts by</label>')
body=rep(body,'Outlines the local areas in the highest quarter on both measures','Outlines the subdistricts in the highest quarter on both measures')
body=rep(body,'<option value="nta">373 local areas (ABS SA2)</option><option value="bor">34 councils (residents-weighted)</option>',f'<option value="nta">{NA} subdistricts (khwaeng)</option><option value="bor">{NB} districts (khet, residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> subdistricts that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a subdistrict to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight (residents per church within a 15-minute walk, and population growth 2015\u20132025), because Thailand publishes no religion or income figures by subdistrict. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>Map layers</h2>
      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Ward colours turn half see-through.</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>
      <label class="chk"><input type="checkbox" id="xnp"> Fade subdistricts with few or no residents</label>
      <h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> BTS, MRT, Airport Rail Link and SRT Red lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">Rail transit stations only</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">Christian schools</h2>
      <div class="fld"><label class="lbl" for="xsc">Schools</label><select id="xsc"><option value="">Hide schools</option><option value="c">All</option><option value="k">Catholic schools</option><option value="e">Protestant-founded schools</option><option value="o" hidden>Other</option><option value="y" hidden>Seminaries</option></select></div>
      <div class="hint">Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a Catholic or Protestant foundation, so many are missing).</div>
    </div></div>
  '''+body[j:]
body=rep(body,'aria-label="Map of Greater Sydney local areas and churches"','aria-label="Map of Bangkok subdistricts and churches"')
body=rep(body,'aria-label="Details of the selected church or local area"','aria-label="Details of the selected church or subdistrict"')
bad=[m.start() for m in re.finditer(r'Sydney|ACNC|SA2|[Cc]ouncil|\b[Ss]uburb\b|local area',body.replace('<a href="/singapore/">Singapore church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), two parts','','Two parts, each ranked 0–100 across the NGAP subdistricts, then averaged: residents per church within a 15-minute walk, and population growth 2015–2025. Higher = a larger gap. Tap a subdistrict for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m, from residents placed on the WorldPop 100 m grid. Churches that meet in homes, offices and hotels are often missing','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','1,200 m on the OpenStreetMap street and path network, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the subdistrict, residents in 2025. Read it with the walk measures: many people cross a subdistrict line to church','Churches and access'],
 pop:['Residents, 2025','','The 2025 census total for Bangkok (8,890,112, NSO preliminary), shared out by WorldPop 2025 100 m estimates. Includes people who live in Bangkok but are registered elsewhere','People'],
 dens:['Residents per square kilometre, 2025','','Residents divided by subdistrict area','People'],
 chg:['Population change 2015–2025, %','%','WorldPop R2025A 100 m estimates, constrained to built-up land. A model, not a count: read small changes with care','Growth'],
 chg30:['Projected population change 2025–2030, %','%','WorldPop R2025A projection, 100 m. A model, not a forecast by the Bangkok Metropolitan Administration','Growth']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chg','chg30'])")
a=rep(a,"k=='inc'?'A$'+Math.round(v).toLocaleString():k=='disd'?String(Math.round(v))","k=='dens'?Math.round(v).toLocaleString()")
a=rep(a,"k=='ppc'?(v>=50000?'50,000 or more':Math.round(v).toLocaleString())","k=='ppc'?(v>=500000?'500,000 or more':(Math.round(v/1000)*1000).toLocaleString())")
a=rep(a,"/* ---------- council figures (residents-weighted mean of local-area values) */","/* ---------- district figures (residents-weighted mean of subdistrict values) */")
a=rep(a,"const SGB=[[-34.15,150.45],[-33.25,151.36]];","const SGB=[[13.49,100.33],[13.96,100.94]];")
a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-34.9,149.4],[-32.4,152.2]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[13.1,99.9],[14.4,101.4]]")
a=rep(a,"'Data: Australian Bureau of Statistics (CC BY 4.0), ACNC Charity Register (CC BY 3.0 AU), G-NAF © Geoscape Australia, © OpenStreetMap contributors (ODbL)'","'Data: NSO 2025 census (preliminary), WorldPop R2025A (CC BY 4.0), OCHA/RTSD boundaries via HDX, Overture Maps places (CDLA-Permissive-2.0), © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',listing:'at the point given in its Overture Maps place listing: usually the building, sometimes a street or two out.',area:'at the centre of its subdistrict, on purpose: its published address is in a housing estate or residential block, so the street is not shown.',none:'not placed on the map.'};")
a=rep(a,"const SCG=['Catholic','Anglican','Other Christian','Theological college'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];","const SCG=['Catholic','Protestant-founded','Other Christian','Seminary'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];")
a=rep(a,"(sem?'Theological or Bible college; a registered charity':esc(SCG[s[3]])+' school, from OpenStreetMap and its name')","(sem?'Seminary':esc(SCG[s[3]])+' '+esc(s[4]).toLowerCase()+', from OpenStreetMap and its name')")
a=rep(a,"g.fillText('Sydney Churches and Sydney Data',x0+10,y0+20)","g.fillText('Bangkok Churches and Bangkok Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Councils: ':'Local areas: ')","(S.unit=='bor'?'Districts: ':'Subdistricts: ')")
a=rep(a,"'churchmaps.org/sydney · data '","'churchmaps.org/bangkok · data '")
a=rep(a,"a.download='sydney_church_map.png'","a.download='bangkok_church_map.png'")
a=rep(a,"['#fb','Council']","['#fb','District']")
a=rep(a,"'<span><i style=\"background:#fff;border-color:#17192a\"></i>station or stop</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>station</span>'")
a=rep(a,"(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'theological or Bible college':n+' school')","(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'seminary':n+' school')")
a=rep(a,"(S.unit!='nta'?' (local areas only)':'')","(S.unit!='nta'?' (subdistricts only)':'')")
a=rep(a,"+' local areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' councils</button>","+' subdistricts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of local areas.':'Council figures are residents-weighted means of their local areas.')","(S.unit=='nta'?'Eight equal groups of subdistricts.':'District figures are residents-weighted means of their subdistricts.')")
for old,new in [("' local areas in the highest quarter on both","' subdistricts in the highest quarter on both"),("' local areas the two '","' subdistricts the two '"),("Each dot is a local area: first measure","Each dot is a subdistrict: first measure"),("<b>Dark outline:</b> local areas in the top fifth","<b>Dark outline:</b> subdistricts in the top fifth")]:
    if a.count(old)!=1: print('WARN',a.count(old),old)
    a=a.replace(old,new)
a=rep(a,"(ks||['chr','disd','soc','beyond','ppc'])","(ks||['chg','dens','beyond','ppc'])")
x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+(c.ti=='d'?'Overture Maps place listing'+(c.ev?' and OpenStreetMap':''):'OpenStreetMap only')+'</dd>'+(c.ne?'<dt>Other name</dt><dd>'+esc(c.ne)+'</dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+'</dd>'+(c.dn?'<dt>Network or church body</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the published address is in a housing estate or residential block':'not given in the records'))+'</dd><dt>Subdistrict</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' district':'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'a Christian place of worship in the Overture Maps places data (from business and map listings)'+(c.ev?', matched to a church building on OpenStreetMap':'')+'. Kept after a check of its name; it may have moved or closed':'a named Christian place of worship on OpenStreetMap, not in the place listings. It may have moved or closed')+'. Family: '+(c.tb=='name'?'read from its name':c.tb=='website'?'from its own website':c.tb=='listing'?'from its own listing category':'Protestant by name; its network is not yet identified')+'.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?'listing':'OpenStreetMap')")
a=rep(a,"encodeURIComponent('Sydney')","encodeURIComponent('Bangkok')")
a=rep(a,"'<h3>Its local area: '","'<h3>Its subdistrict: '")
a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">Attendance and finances are not published for Bangkok churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Sydney local area'","' in the middle Bangkok subdistrict'")
a=rep(a,"<div class=\"tag\">Local area (ABS SA2) · '+esc(n.b)+' council · '+esc(n.r)+'</div>","<div class=\"tag\">Subdistrict (khwaeng) '+esc(n.nth)+' · '+esc(n.b)+' district ('+esc(n.r)+')</div>")
a=rep(a,"'<dl><dt>Residents, June 2025</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','chr','cath','ang','orth','prot','norel','isl','hin','bud','u15','o65','os','olang','disd','soc','inc','flat','rent'])+'</dl>'","'<dl><dt>Residents, 2025</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','chg','chg30'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>not Christian '+gr[3][0]+' · need '+gr[3][1]+' · residents per church '+gr[3][2]+' · growth '+gr[3][3]+'</dd>","<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · growth '+gr[3][1]+'</dd>")
a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this area</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this subdistrict</button></div>'")
a=rep(a,"+' on the ACNC register, '+","+' in the place listings, '+")
a=rep(a,"'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in schools, halls and offices.</p>')+","'<p class=\"hint\">Nothing collected here yet. That does not mean there is no church: many churches meet in halls, schools, offices and homes, and many small churches are not listed yet.</p>')+")
a=cut(a,"'<div class=\"ednote\">Religion, language, housing and income figures are from the 2021 Census","</div>'","'<div class=\"ednote\">Residents: the 2025 census total for Bangkok shared out by WorldPop 100 m estimates; change and projection from WorldPop. Religion is not published by subdistrict.</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in June 2025: national park, industrial, airport, business or institutional land. Not ranked.</p>'","'<p>Fewer than 1,000 residents in 2025. Not ranked.</p>'")
a=rep(a,"'<p class=\"hint\">Not ranked: no disadvantage score published for this area.</p>'","'<p class=\"hint\">Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Council'],['nt','Local area'],['a','Address'],['est','Established'],['ti','Evidence'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','District'],['nt','Subdistrict'],['a','Address'],['ti','Source'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'ACNC register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?'Place listing':'OpenStreetMap only'):c[k]||''")
a=rep(a,"const h=['name','family','register','tradition','address','postcode','council','local_area','languages','established','placed','evidence','website','latitude','longitude'];","const h=['name','family','source','tradition','address','other_name','district','subdistrict','network','placed','evidence','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.est||'',c.p,c.ti=='d'?'ACNC register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.fm,c.ti=='d'?'Overture Maps places':'OpenStreetMap',c.t,c.a,c.ne,c.b,c.nt,c.L.join('; '),c.p,c.tb||'',c.w,c.la,c.lo]")
a=rep(a,"a.download='sydney_churches.csv'","a.download='bangkok_churches.csv'")
a=rep(a,"o[3].textContent='Anglican schools ('+c(1)+')';o[4].textContent='Other Christian schools ('+c(2)+')';o[5].textContent='Theological and Bible colleges ('+c(3)+')'","o[3].textContent='Protestant-founded schools ('+c(1)+')'")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Sydney churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Bangkok churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/bkk/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Sydney|ACNC|SA2|[Cc]ouncil|SEIFA|A\$|\b[Ss]uburb\b|G-NAF|local area|June 2025|2021 Census",a)]
for l in left: print('LEFT',l)
assert not left
head=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/bangkok/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Bangkok church map: {N} churches by subdistrict | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Bangkok churches, by subdistrict">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/bangkok/"><meta property="og:image" content="https://churchmaps.org/previews/bangkok.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
"""
desc=f"Free map of {N} churches in Bangkok with a public source, for churches, church bodies, mission groups and researchers planning where to serve: {NC} Catholic and {NP} Protestant, Adventist and Orthodox churches across {NB} districts and {NA} subdistricts, with 2025 residents, population growth, walking access and a two-part Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/bangkok/","url":"https://churchmaps.org/bangkok/","name":f"Map of {N} Bangkok churches, by subdistrict","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/bangkok/#dataset","name":"Bangkok Churches and Bangkok Data","url":"https://churchmaps.org/bangkok/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Bangkok (Bangkok Metropolitan Administration), Thailand"},"temporalCoverage":"2015/2030"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Bangkok"></script>\n</body>\n</html>\n'
OUT=os.environ.get('OUT',R+'bangkok/index.html')
os.makedirs(os.path.dirname(OUT)+'/data',exist_ok=True)
open(OUT,'w').write(page)
print('written',OUT,len(page))
if os.environ.get('OUT'): sys.exit()
PL={'building':'church building (OpenStreetMap)','listing':'place-listing point','area':'subdistrict centre (address withheld)'}
SRC=lambda c:'Overture Maps places'+(' + OpenStreetMap' if c['ev'] else '') if c['ti']=='d' else 'OpenStreetMap only'
with open(R+'bangkok/data/bangkok_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','other_name','family','network_or_body','family_basis','tradition','source','address','district','subdistrict','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['dn'],c['tb'],c['t'],SRC(c),c['a'],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'network_or_body':c['dn'],'district':c['b'],'subdistrict':c['nt'],'placed':PL[c['p']],'source':SRC(c),'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'bangkok/data/bangkok_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','chg','chg30','ch','ppc','beyond','gap']
with open(R+'bangkok/data/bangkok_subdistricts.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['code','subdistrict','subdistrict_th','district','district_th','area_km2','residents_2025','residents_per_km2','pop_change_2015_2025_pct','pop_change_2025_2030_projected_pct','churches_per_10000','residents_per_church_15min','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['nth'],p['b'],p['r'],p['km2']]+[(m[k][0] if m.get(k) and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*5)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
