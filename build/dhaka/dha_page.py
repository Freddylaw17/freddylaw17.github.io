# Build cairo/index.html from the Mumbai page (same layout and app), with Cairo text, data and layers.
import json,sys,re,os,csv
R='/home/user/site/'
mu=open(R+'mumbai/index.html').read()
D=json.load(open('/tmp/dha/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NO=sum(1 for c in D['cong'] if c['ti']=='o');NG_=sum(1 for c in D['cong'] if c['ti']=='g');NS=N-ND-NO-NG_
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Dhaka Churches and Dhaka Data</h1><p>A free, open map of {N} public church buildings in Dhaka, each checked by hand: Catholic churches of the Archdiocese of Dhaka (GCatholic), the Church of Bangladesh, Baptist, Armenian, Assemblies of God, Methodist and Seventh-day Adventist churches from OpenStreetMap and Overture Maps open places, with names in English and Bengali. It covers Dhaka North and Dhaka South City Corporations: {NA} census areas in {NB} thanas, with Census 2022 residents, growth, household wealth, distance to a church and a three-part Church Presence Gap Index.</p><p>It is a sourced directory with large stated gaps, not a census: the 2022 census counted about 49,000 Christians in the city, who meet in many more places. Gatherings in homes are never shown. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/mumbai/">Mumbai church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Mumbai Churches and <em>Mumbai Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Dhaka Churches and <em>Dhaka Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> public church buildings are shown, each checked by hand: <span id="ng"></span> from GCatholic, <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>. Many congregations, most of them Protestant, are not listed. Only public church buildings are shown; gatherings in homes, flats or rented rooms are never shown. Few dots in an area means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Archdiocese of Bombay directory</option><option value="s">OpenStreetMap only</option>','<option value="g">GCatholic</option><option value="s">OpenStreetMap</option><option value="o">Overture Maps places</option>')
body=rep(body,'<label class="lbl" for="fb">Administrative ward</label>','<label class="lbl" for="fb">Thana</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="gcatholic">At the GCatholic location code</option><option value="building">At the church building (OpenStreetMap)</option><option value="listed">At the point in the open places data</option></select>')
body=rep(body,'<label class="lbl" for="fl">Language of worship</label>','<label class="lbl" for="fl">Network</label>')
body=rep(body,'<option value="b">Sort: administrative ward</option><option value="nt">Sort: electoral ward</option>','<option value="b">Sort: thana</option><option value="nt">Sort: area</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, area and thana. The source is on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Mumbai data: colour the electoral wards</h2>','<h2>Dhaka data: colour the areas</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 227 electoral wards by</label>',f'<label class="lbl" for="wm">Colour the {NA} areas by</label>')
body=rep(body,'Outlines the electoral wards in the highest quarter on both measures','Outlines the areas in the highest quarter on both measures')
body=rep(body,'<option value="nta">227 electoral wards (prabhags)</option><option value="bor">24 administrative wards (residents-weighted)</option>',f'<option value="nta">{NA} areas (2011 wards and unions)</option><option value="bor">{NB} thanas (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index here has three parts with equal weight (distance to the nearest church on the map, lower household wealth, and growth since 2020), because religion is published only for today’s wards, whose boundaries are not open. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
body=rep(body,'<label class="chk"><input type="checkbox" id="xbor" checked> Administrative ward outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Thana outlines</label>')
body=rep(body,'<label class="chk"><input type="checkbox" id="xlab" checked> Administrative ward names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Thana names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Suburban railway and Metro lines</label>','<input type="checkbox" id="xsub"> Metro Rail and railway lines</label>')
body=rep(body,'<option value="ada">Metro stations only</option>','<option value="ada">Metro Rail stations only</option>')
body=rep(body,'Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a Catholic or Protestant foundation, so many are missing).','Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a church foundation, so most are missing).')
body=rep(body,'aria-label="Map of Greater Mumbai wards and churches"','aria-label="Map of Dhaka areas and churches"')
bad=[m.start() for m in re.finditer(r'Bombay|electoral|[Aa]dministrative ward|slum|prabhag|BMC|DataMeet|Suburban|shiakha|Cairo',body.replace('<a href="/mumbai/">Mumbai church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), three parts','','Three parts, each ranked 0–100 across the NGAP areas, then averaged: distance to the nearest church on this map, lower household wealth (Relative Wealth Index) and growth 2020–2025. Higher = a larger gap. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Distance to the nearest church on this map, km','','Straight line × 1.39 (street detour) from WorldPop 100 m cells to the nearest church on this map, averaged over residents. The church list is incomplete','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, Census 2022 residents. Mostly shows where the listed churches are','Churches and access'],
 pop:['Residents, Census 2022 (shared out by WorldPop)','','Census 2022 totals of Dhaka North and Dhaka South City Corporations, shared out over the areas by WorldPop 2025 constrained 100 m estimates (R2025A)','People'],
 dens:['Residents per square kilometre (2022)','','Residents divided by area','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 rwi:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the area\u2019s residents. Relative to the rest of Bangladesh','Housing and need']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,"const PCT=new Set([","])","const PCT=new Set(['beyond','grow'])")
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='rwi'?v.toFixed(2):k=='ppc'?v.toFixed(1)+' km'")
a=rep(a,"/* ---------- administrative-ward figures (residents-weighted mean of electoral-ward values) */","/* ---------- Thana figures (residents-weighted mean of area values) */")
a=rep(a,"const SGB=[[18.89,72.77],[19.28,72.99]];","const SGB=[[23.67,90.33],[23.90,90.51]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[18.6,72.4],[19.6,73.3]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[23.45,90.1],[24.1,90.75]]")
x=a.index("map.attributionControl.addAttribution('Data: Census of India 2011");y=a.index("');",x)+3
a=a[:x]+"map.attributionControl.addAttribution('BBS Census 2022 · WorldPop · BBS/OCHA, geoBoundaries (CC BY-IGO) · Meta RWI (CC BY-NC) · GCatholic · Overture Maps · © OpenStreetMap contributors');"+a[y:]
a=cut(a,"const PLACED={","};","const PLACED={gcatholic:'at the location code GCatholic gives for the church.',building:'at the church building, as mapped on OpenStreetMap.',listed:'at the point given in the Overture Maps open places data, usually set by whoever made the church\u2019s page. Usually close, but some are off by a street or more.',none:'not placed on the map.'};const SRCN={o:'Overture Maps places',s:'OpenStreetMap',g:'GCatholic'};")
a=rep(a,"const SCG=['Catholic','Protestant-founded','Other Christian','Seminary']","const SCG=['Catholic','Protestant','Other Christian','Seminary']")
a=rep(a,"g.fillText('Mumbai Churches and Mumbai Data',x0+10,y0+20)","g.fillText('Dhaka Churches and Dhaka Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Administrative wards: ':'Electoral wards: ')","(S.unit=='bor'?'Thanas: ':'Areas: ')")
a=rep(a,"'churchmaps.org/mumbai · data '","'churchmaps.org/dhaka · data '")
a=rep(a,"a.download='mumbai_church_map.png'","a.download='dhaka_church_map.png'")
a=rep(a,"['#fb','Administrative ward']","['#fb','Thana']")
a=rep(a,"['#fl','Language']","['#fl','Network']")
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","({o:'Overture',s:'OpenStreetMap',g:'GCatholic'}[c.ti])")
a=rep(a,"(S.unit!='nta'?' (electoral wards only)':'')","(S.unit!='nta'?' (areas only)':'')")
a=rep(a,"+' electoral wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' administrative wards</button>","+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' thanas</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of electoral wards.':'Administrative-ward figures are residents-weighted means of their electoral wards.')","(S.unit=='nta'?'Eight equal groups of areas.':'Thana figures are residents-weighted means of their areas.')")
for old,new in [("' electoral wards in the highest quarter on both","' wards in the highest quarter on both"),("' electoral wards the two '","' wards the two '"),("Each dot is an electoral ward: first measure","Each dot is a ward: first measure"),("<b>Dark outline:</b> electoral wards in the top fifth","<b>Dark outline:</b> wards in the top fifth")]:
    a=rep(a,old,new)
a=rep(a,"(ks||['slum','dens','beyond','ppc'])","(ks||['rwi','grow','beyond','ppc'])")
a=rep(a,"$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length","$('#ng').textContent=D.cong.filter(c=>c.ti=='g').length;$('#no').textContent=D.cong.filter(c=>c.ti=='o').length.toLocaleString();$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+SRCN[c.ti]+'</dd>'+(c.nl?'<dt>Bengali name</dt><dd lang="bn">'+esc(c.nl)+' <span class="hint">(written for this map)</span></dd>':'')+'<dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' thana':'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+esc(c.ev)+'. Checked against its source; not checked on the street, and it may have moved or closed.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Mumbai')","encodeURIComponent('Dhaka')")
a=rep(a,"'<h3>Its electoral ward: '","'<h3>Its area: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not published","</div>';","'<div class=\"ednote\">Attendance and finances are not published for Dhaka churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Mumbai electoral ward'","' in the middle Dhaka area'")
a=rep(a,"<div class=\"tag\">Electoral ward (prabhag) · '+esc(n.b)+' administrative ward · '+esc(n.r)+'</div>","<div class=\"tag\">'+(n.kind=='union'?'Union added to the city in 2016':n.kind=='cantonment'?'Cantonment':'Census ward (2011 numbering)')+' · '+esc(n.b)+' thana · '+esc(n.r)+'</div>")
a=rep(a,"'<dl><dt>Residents, Census 2011</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Land area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','slum','slumland','sc','st'])+'</dl>'","'<dl><dt>Residents, 2022</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','grow','rwi'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · slum share '+gr[3][1]+'</dd>","<dt>Parts (0–100)</dt><dd>distance to a church '+gr[3][0]+' · lower wealth '+gr[3][1]+' · growth '+gr[3][2]+'</dd>")
a=rep(a,"+' Archdiocese parishes, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)","+' '+here.filter(o=>o.ti=='g').length+' GCatholic, '+here.filter(o=>o.ti=='o').length+' Overture, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap)")
a=rep(a,"most Protestant churches are not listed yet.</p>')","many churches are not listed yet.</p>')")
a=cut(a,"'<div class=\"ednote\">Residents and Scheduled Caste and Tribe figures","</div>'","'<div class=\"ednote\">Residents are 2022 census totals shared out by WorldPop; growth is WorldPop 2020\u20132025; wealth is Meta\u2019s Relative Wealth Index. Areas are the 2011 census wards and the unions added in 2016 (BBS via OCHA and geoBoundaries). The census counts Christians by today\u2019s wards, which are not mapped (see Findings).</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in 2011. Not ranked.</p>'","'<p>Fewer than 1,000 residents. Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Administrative ward'],['nt','Electoral ward'],['a','Address'],['ti','Source'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['dn','Network'],['b','Thana'],['nt','Area'],['ti','Source'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'Archdiocese directory':'OpenStreetMap only'):c[k]||''","k=='ti'?SRCN[c.ti]:c[k]||''")
a=rep(a,"const h=['name','family','source','tradition','address','postcode','administrative_ward','electoral_ward','languages','placed','evidence','website','latitude','longitude'];","const h=['name','name_bengali','family','network','source','thana','area','placed','evidence','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'Archdiocese directory':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.ev,c.la,c.lo]")
a=rep(a,"a.download='mumbai_churches.csv'","a.download='dhaka_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro stations only ('","$('#xst').options[2].textContent='Metro Rail stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Mumbai churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Dhaka churches with a checked source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/dha/b2/site_text.js').read()+a[z:]
a=rep(a,'<span lang="zh-Hant" style="font-weight:600">','<span lang="bn" style="font-weight:600">')
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Mumbai|Bombay|[Ee]lectoral|[Aa]dministrative ward|slum|Census of India|Census 2011|Scheduled|prabhag|BMC|DataMeet|[Ss]hiakha|Cairo|Coptic|qism|Egypt",a)]
for l in left: print('LEFT',l)
assert not left
head=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/dhaka/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/dhaka/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/dhaka/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Dhaka church map: {N} public churches by ward | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Dhaka churches, by ward">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/dhaka/"><meta property="og:image" content="https://churchmaps.org/previews/dhaka.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
"""
desc=f"Free map of {N} public church buildings in Dhaka, each checked by hand, for churches, denominations, mission groups and researchers planning where to serve: Catholic (Archdiocese of Dhaka), Church of Bangladesh, Baptist, Armenian, Assemblies of God, Methodist and Seventh-day Adventist churches from GCatholic, OpenStreetMap and Overture Maps, with names in English and Bengali, across {NB} thanas and {NA} census areas of Dhaka North and Dhaka South, with Census 2022 residents and Christians, growth, household wealth, distance to a church and a three-part Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/dhaka/","url":"https://churchmaps.org/dhaka/","name":f"Map of {N} Dhaka churches, by ward","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/dhaka/#dataset","name":"Dhaka Churches and Dhaka Data","url":"https://churchmaps.org/dhaka/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Dhaka, Bangladesh"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
for o_,n_ in [("Fade wards with few or no residents","Fade areas with few or no residents"),("Details of the selected church or ward","Details of the selected church or area")]:
    body=body.replace(o_,n_)
for o_,n_ in [("Tap a ward for its rank range","Tap an area for its rank range"),("Each dot is a ward: first measure","Each dot is an area: first measure"),("' wards in the highest quarter on both","' areas in the highest quarter on both"),("' wards the two '","' areas the two '"),("<b>Dark outline:</b> wards in the top fifth","<b>Dark outline:</b> areas in the top fifth"),("Zoom to this ward","Zoom to this area")]:
    if o_ in a: a=a.replace(o_,n_)
    else: print('note: not found',o_)
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Dhaka"></script>\n</body>\n</html>\n'
os.makedirs(R+'dhaka/data',exist_ok=True)
open(R+'dhaka/index.html','w').write(page)
print('written',len(page))
PL={'gcatholic':'GCatholic location code','building':'church building (OpenStreetMap)','listed':'point in Overture Maps places','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap','g':'GCatholic'}
with open(R+'dhaka/data/dhaka_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_bengali','family','denomination_or_network','source','thana','area','placed','evidence','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c['fm'],c['dn'],SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['ev'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_bn':c.get('nl',''),'family':c['fm'],'network':c['dn'],'thana':c['b'],'area':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']]},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'dhaka/data/dhaka_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','rwi','ch','ppc','beyond','gap']
with open(R+'dhaka/data/dhaka_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','area','thana','city_corporation','area_km2','residents_2022','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','churches_per_10000','km_to_nearest_church','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_distance','part_lower_wealth','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*6)+['yes' if p.get('cc')=='l' else ''])
with open(R+'dhaka/data/dhaka_census2022_christians_by_ward.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['ward_2022','residents_2022','christians_2022','christian_share_pct'])
    for r in sorted(D['cp'],key=lambda r:(r[0].split()[0],int(re.findall(r'\d+',r[0])[0]))): w.writerow([r[0],r[1],r[2],round(100*r[2]/r[1],2)])
print('downloads written')
