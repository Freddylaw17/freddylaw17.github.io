# Build kuala-lumpur/index.html from the Mumbai page (same layout and app), with Kuala Lumpur text, data and layers.
import json,sys,re,os,csv
R='/home/user/site/'
mu=open(R+'mumbai/index.html').read()
D=json.load(open('/tmp/kl/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NA=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
VER='1.0';DATE='23 December 2026';ISO='2026-12-23'
b0=mu.index('<body');b1=mu.index('<script>/* @preserve')
body=mu[b0:b1]
i=mu.index('\nconst D=');j=mu.index(';\n',i);k=mu.index('</script>',j)
app=mu[j+2:k]
li=mu.index('<script>/* @preserve');lj=mu.index('</script>',li)+9
leaflet=mu[li:lj]
style=mu[mu.index('<style'):b0]
def rep(src,old,new,cnt=1):
    n=src.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:140]))
    return src.replace(old,new)
def cut(src,a,b,new):
    x=src.index(a);y=src.index(b,x)+len(b)
    return src[:x]+new+src[y:]
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Kuala Lumpur Churches and Klang Valley Data</h1><p>A free, open map of {N} churches with a public source across Greater Kuala Lumpur (Kuala Lumpur, Putrajaya and the Selangor districts of Petaling, Klang, Gombak, Hulu Langat and Sepang), in {NA} constituencies: {ND} from the published directories of the Catholic, Methodist, Anglican, Presbyterian, Evangelical Lutheran and Seventh-day Adventist churches and Brethren assemblies, and {NS} other churches from OpenStreetMap. Constituency colours show 2020 Census residents, estimated Christians, household income, walking access to churches and a two-part Church Presence Gap Index.</p><p>It is a sourced directory with large stated gaps, not a census: many independent, charismatic and shop-office churches are not yet listed. The interactive map needs JavaScript.</p><p>Also: <a href="/singapore/">Singapore church map</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Mumbai Churches and <em>Mumbai Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Kuala Lumpur Churches and <em>Klang Valley Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from church directories and <span id="ns"></span> other churches from OpenStreetMap. Many independent, charismatic and shop-office churches are not listed yet, and house churches are left out on purpose. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Archdiocese of Bombay directory</option>','<option value="d">Church directory</option>')
body=rep(body,'<label class="lbl" for="fb">Administrative ward</label>','<label class="lbl" for="fb">District</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="street">On its street</option><option value="area">Neighbourhood or postcode centre (approximate)</option></select>')
body=rep(body,'<option value="b">Sort: administrative ward</option><option value="nt">Sort: electoral ward</option>','<option value="b">Sort: district</option><option value="nt">Sort: constituency</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and constituency, and the source for it (a church directory, or OpenStreetMap only). There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Mumbai data: colour the electoral wards</h2>','<h2>Klang Valley data: colour the constituencies</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 227 electoral wards by</label>',f'<label class="lbl" for="wm">Colour the {NA} constituencies by</label>')
body=rep(body,'Outlines the electoral wards in the highest quarter on both measures','Outlines the constituencies in the highest quarter on both measures')
body=rep(body,'<option value="nta">227 electoral wards (prabhags)</option><option value="bor">24 administrative wards (residents-weighted)</option>',f'<option value="nta">{NA} constituencies</option><option value="bor">{NB} districts and federal territories (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> constituencies that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a constituency to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight: estimated Christians per church within a 15-minute walk, and lower household income. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
body=rep(body,'Ward colours turn half see-through.','Area colours turn half see-through.')
body=rep(body,'Administrative ward outlines</label>','District outlines</label>')
body=rep(body,'Administrative ward names (when zoomed in)</label>','District names (when zoomed in)</label>')
body=rep(body,'Fade wards with few or no residents</label>','Fade areas with few or no residents</label>')
body=rep(body,'Suburban railway and Metro lines</label>','LRT, MRT, Monorail, KTM Komuter and KLIA lines</label>')
body=rep(body,'<option value="ada">Metro stations only</option>','<option value="ada">LRT, MRT and Monorail stations only</option>')
body=rep(body,'aria-label="Map of Greater Mumbai wards and churches"','aria-label="Map of Greater Kuala Lumpur constituencies and churches"')
body=rep(body,'aria-label="Details of the selected church or ward"','aria-label="Details of the selected church or constituency"')
bad=[m.start() for m in re.finditer(r'Mumbai|Bombay|[Ww]ard\b|[Ww]ards\b|slum|2011|prabhag|Metro station|Suburban',body)]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), two parts','','Two parts, each ranked 0–100 across the NGAP constituencies, then averaged: estimated Christians per church within a 15-minute walk, and lower mean household income. Higher = a larger gap. Tap a constituency for its rank range','Church Presence Gap Index'],
 cppc:['Estimated Christians per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m. Christians: district Census 2020 figure shared among constituencies (estimate). The church list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m, from the WorldPop 2020 grid scaled to the Census. The church list is incomplete','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','1,200 m on the OpenStreetMap street and path network, to churches on this map. The list misses many independent and shop-office churches','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the constituency, 2020 Census residents. The list is incomplete: read it with the walk measures','Churches and access'],
 chc:['Churches on this map per 10,000 Christians (estimate)','','Churches placed in the constituency, estimated Christians','Churches and access'],
 pop:['Residents (Census 2020)','','DOSM Kawasanku, 2020 Census, by constituency','People'],
 dens:['Residents per square kilometre','','2020 Census residents divided by constituency area','People'],
 chr:['Christians, % of residents (estimate)','%','District 2020 Census figure shared among its constituencies by non-Bumiputera and non-citizen residents. An estimate, not a count','People'],
 bumi:['Bumiputera, % of citizens','%','DOSM Kawasanku, 2020 Census. Context only, not a measure of need','People'],
 chi:['Chinese, % of citizens','%','DOSM Kawasanku, 2020 Census','People'],
 ind:['Indian, % of citizens','%','DOSM Kawasanku, 2020 Census','People'],
 frn:['Non-citizens, % of residents','%','DOSM Kawasanku, 2020 Census','People'],
 u15:['Children (under 15), %','%','DOSM Kawasanku, 2020 Census','People'],
 o65:['Older people (65 and over), %','%','DOSM Kawasanku, 2020 Census','People'],
 inc:['Mean monthly household income (RM)','','DOSM Household Income Survey, by constituency (Kawasanku)','Income and housing'],
 pov:['Households below the poverty line, %','%','DOSM Household Income Survey, by constituency (Kawasanku)','Income and housing'],
 rent:['Households renting, %','%','DOSM Kawasanku, 2020 Census','Income and housing']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','bumi','chi','ind','frn','u15','o65','pov','rent'])")
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='inc'?'RM '+Math.round(v).toLocaleString():k=='cppc'?(v>=100000?'100,000 or more':(Math.round(v/100)*100).toLocaleString()):k=='dens'?Math.round(v).toLocaleString()")
a=rep(a,"k=='ppc'?'no listed church within a 15-minute walk'","(k=='ppc'||k=='cppc')?'no listed church within a 15-minute walk'")
a=rep(a,"/* ---------- administrative-ward figures (residents-weighted mean of electoral-ward values) */","/* ---------- district figures (residents-weighted mean of constituency values) */")
a=rep(a,"const SGB=[[18.89,72.77],[19.28,72.99]];","const SGB=[[2.85,101.40],[3.32,101.82]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[18.6,72.4],[19.6,73.3]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[2.4,101.0],[3.7,102.2]]")
a=rep(a,"'Data: Census of India 2011 and BMC ward and SRA slum maps via DataMeet (CC BY-SA 2.5 IN), Archdiocese of Bombay parish directory, © OpenStreetMap contributors (ODbL)'","'Data: DOSM OpenDOSM (CC BY 4.0), WorldPop (CC BY 4.0), church directories, © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap or by the church\u2019s own map point.',street:'on its street, matched from its published address to the OpenStreetMap street near its postcode. Usually within a few hundred metres.',area:'approximately, at the centre of its neighbourhood (taman) or postcode area. It may be a kilometre or more out.',none:'not placed on the map.'};")
a=rep(a,"g.fillText('Mumbai Churches and Mumbai Data',x0+10,y0+20)","g.fillText('Kuala Lumpur Churches and Klang Valley Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Administrative wards: ':'Electoral wards: ')","(S.unit=='bor'?'Districts: ':'Constituencies: ')")
a=rep(a,"'churchmaps.org/mumbai · data '","'churchmaps.org/kuala-lumpur · data '")
a=rep(a,"a.download='mumbai_church_map.png'","a.download='kuala_lumpur_church_map.png'")
a=rep(a,"['#fb','Administrative ward']","['#fb','District']")
a=rep(a,"(S.unit!='nta'?' (electoral wards only)':'')","(S.unit!='nta'?' (constituencies only)':'')")
a=rep(a,"+' electoral wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' administrative wards</button>","+' constituencies</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of electoral wards.':'Administrative-ward figures are residents-weighted means of their electoral wards.')","(S.unit=='nta'?'Eight equal groups of constituencies.':'District figures are residents-weighted means of their constituencies.')")
for old,new in [("' electoral wards in the highest quarter on both","' constituencies in the highest quarter on both"),("' electoral wards the two '","' constituencies the two '"),("Each dot is an electoral ward: first measure","Each dot is a constituency: first measure"),("<b>Dark outline:</b> electoral wards in the top fifth","<b>Dark outline:</b> constituencies in the top fifth")]:
    a=rep(a,old,new)
a=rep(a,"(ks||['slum','dens','beyond','ppc'])","(ks||['chr','inc','beyond','cppc'])")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+esc(c.src)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.ti=='d'?'not shown: the published address is a flat or condominium unit':'not given in the records'))+'</dd><dt>Constituency</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language of worship</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'listed in the '+esc(c.src)+(c.ev?', building matched on OpenStreetMap':'')+'; not checked on the street':'a named Christian place of worship on OpenStreetMap, not in a church directory used here. Its denomination was checked by name where possible; it may have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?'directory':'OpenStreetMap')")
a=rep(a,"encodeURIComponent('Mumbai')","encodeURIComponent('Kuala Lumpur')")
a=rep(a,"'<h3>Its electoral ward: '","'<h3>Its constituency: '")
a=rep(a,"Attendance and finances are not published for Mumbai churches","Attendance and finances are not published for Klang Valley churches")
a=rep(a,"' in the middle Mumbai electoral ward'","' in the middle Greater Kuala Lumpur constituency'")
a=rep(a,"<div class=\"tag\">Electoral ward (prabhag) · '+esc(n.b)+' administrative ward · '+esc(n.r)+'</div>","<div class=\"tag\">'+(n.id[0]=='N'?'Selangor state constituency':'Federal Territory parliamentary constituency')+' · '+esc(n.b)+'</div>")
a=rep(a,"'<dl><dt>Residents, Census 2011</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Land area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','slum','slumland','sc','st'])+'</dl>'","'<dl><dt>Residents, Census 2020</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(1)+' km²</dd>'+ntaRows(n,['dens','chr','bumi','chi','ind','frn','inc','pov','rent'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · slum share '+gr[3][1]+'</dd>","<dt>Parts (0–100)</dt><dd>Christians per church '+gr[3][0]+' · lower income '+gr[3][1]+'</dd>")
a=rep(a,"<button id=\"zoomnta\">Zoom to this ward</button>","<button id=\"zoomnta\">Zoom to this constituency</button>")
a=rep(a,"+' Archdiocese parishes, '+","+' from church directories, '+")
a=rep(a,"and most Protestant churches are not listed yet.</p>')+","and many independent and shop-office churches are not listed yet.</p>')+")
a=cut(a,"'<div class=\"ednote\">Residents and Scheduled Caste and Tribe figures","</div>'","'<div class=\"ednote\">Residents, ethnic group, citizenship and housing: 2020 Census (DOSM Kawasanku). Income and poverty: DOSM Household Income Survey. Christians: an estimate from district Census figures.</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in 2011. Not ranked.</p>'","'<p>Not ranked.</p>'")
a=rep(a,"['b','Administrative ward'],['nt','Electoral ward']","['b','District'],['nt','Constituency']")
a=rep(a,"k=='ti'?(c.ti=='d'?'Archdiocese directory':'OpenStreetMap only')","k=='ti'?c.src")
a=rep(a,"'administrative_ward','electoral_ward'","'district','constituency'")
a=rep(a,"c.ti=='d'?'Archdiocese directory':'OpenStreetMap only',c.w","c.src,c.w")
a=rep(a,"a.download='mumbai_churches.csv'","a.download='kuala_lumpur_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro stations only ('","$('#xst').options[2].textContent='LRT, MRT and Monorail stations only ('")
a=rep(a,"' Mumbai churches with a source'","' Greater Kuala Lumpur churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/kl/site/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Mumbai|Bombay|BMC|DataMeet|prabhag|[Ss]lum|2011|[Ee]lectoral ward|[Aa]dministrative ward|Archdiocese directory|Scheduled",a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N} churches in Greater Kuala Lumpur and the Klang Valley with a public source, for churches, denominations, mission groups and researchers planning where to serve: {ND} from the Catholic, Methodist, Anglican, Presbyterian, Lutheran and Adventist directories and Brethren assemblies, and {NS} more from OpenStreetMap, across {NA} constituencies, with 2020 Census residents, estimated Christians, household income, walking access and a Church Presence Gap Index."
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/kuala-lumpur/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Kuala Lumpur church map: {N} churches in the Klang Valley | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="Map of {N} churches in Greater Kuala Lumpur, by constituency">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/kuala-lumpur/"><meta property="og:image" content="https://churchmaps.org/previews/kuala-lumpur.png"><meta property="og:locale" content="en_MY">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/kuala-lumpur/","url":"https://churchmaps.org/kuala-lumpur/","name":f"Map of {N} churches in Greater Kuala Lumpur, by constituency","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/kuala-lumpur/#dataset","name":"Kuala Lumpur Churches and Klang Valley Data","url":"https://churchmaps.org/kuala-lumpur/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Greater Kuala Lumpur (Kuala Lumpur, Putrajaya, and Petaling, Klang, Gombak, Hulu Langat and Sepang districts of Selangor), Malaysia"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Kuala Lumpur"></script>\n</body>\n</html>\n'
os.makedirs(R+'kuala-lumpur/data',exist_ok=True)
open(R+'kuala-lumpur/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building','street':'its street (approximate)','area':'neighbourhood or postcode centre (approximate)','none':'not placed'}
with open(R+'kuala-lumpur/data/kuala_lumpur_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','tradition','source','address','postcode','district','constituency','languages_of_worship','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c['dn'],c['t'],c['src'],c['a'],c['z'],c['b'],c['nt'],'; '.join(c['lt']),PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'denomination_or_network':c['dn'],'district':c['b'],'constituency':c['nt'],'placed':PL[c['p']],'source':c['src'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'kuala-lumpur/data/kuala_lumpur_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','chr','bumi','chi','ind','frn','u15','o65','inc','pov','rent','ch','chc','ppc','cppc','beyond','gap']
with open(R+'kuala-lumpur/data/kuala_lumpur_constituencies.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['code','constituency','district','state_or_territory','area_km2','residents_2020','residents_per_km2','christians_pct_est','bumiputera_pct','chinese_pct','indian_pct','non_citizens_pct','under15_pct','over65_pct','mean_household_income_rm','poverty_pct','renting_pct','churches_per_10000','churches_per_10000_christians','residents_per_church_15min','christians_per_church_15min','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_christians_per_church','part_lower_income','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*5)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
