# Build jerusalem/index.html from the Mumbai page (same layout and app), with Jerusalem text, data and layers.
import json,sys,re,os,csv
R='/home/user/freddylaw17.github.io/'
mu=open(R+'mumbai/index.html').read()
D=json.load(open('/tmp/jlm/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NO=sum(1 for c in D['cong'] if c['ti']=='o');NS=N-ND-NO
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Jerusalem Churches and Jerusalem Data</h1><p>A free, open map of {N:,} churches with a public source in Jerusalem, each checked by hand: Greek Orthodox, Catholic, Armenian, Syriac, Coptic, Ethiopian, Russian, Melkite, Anglican, Lutheran, evangelical and Messianic churches, each marked as a local congregation, a holy site or pilgrimage church, or a monastery or convent chapel, with names in English, Arabic and Hebrew where known. It covers the Jerusalem municipal area as used by Israel's Central Bureau of Statistics for the 2022 census ({NA} census areas in {NB} quarters, including East Jerusalem, whose status is disputed). Area colours show 2022 census residents, wages, households without a car, growth and walking access to churches.</p><p>It is a sourced directory with stated gaps, not a census: many small congregations are not listed. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/jerusalem/ar/" lang="ar">العربية</a> · <a href="/jerusalem/he/" lang="he">עברית</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Mumbai Churches and <em>Mumbai Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Jerusalem Churches and <em>Jerusalem Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown, each checked by hand: <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>. Many small congregations that meet in halls are not listed yet. Only public church buildings and publicly listed meeting places are shown; gatherings in homes are never shown. The area is the Jerusalem municipal boundary used for Israel\u2019s 2022 census, which includes East Jerusalem, whose status is disputed.</div>')
body=rep(body,'<option value="d">Archdiocese of Bombay directory</option><option value="s">OpenStreetMap only</option>','<option value="s">OpenStreetMap</option><option value="o">Overture Maps places</option>')
body=rep(body,'<label class="lbl" for="fb">Administrative ward</label>','<label class="lbl" for="fb">Quarter</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="listed">At the point in the open places data</option><option value="approx">At an approximate point in its compound</option></select>')
body=rep(body,'<label class="lbl" for="fl">Language of worship</label>','<label class="lbl" for="fl">Network</label>')
body=rep(body,'<option value="b">Sort: administrative ward</option><option value="nt">Sort: electoral ward</option>','<option value="b">Sort: quarter</option><option value="nt">Sort: census area</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, census area and quarter. Its type and source are on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Mumbai data: colour the electoral wards</h2>','<h2>Jerusalem data: colour the census areas</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 227 electoral wards by</label>',f'<label class="lbl" for="wm">Colour the {NA} census areas by</label>')
body=rep(body,'Outlines the electoral wards in the highest quarter on both measures','Outlines the census areas in the highest quarter on both measures')
body=rep(body,'<option value="nta">227 electoral wards (prabhags)</option><option value="bor">24 administrative wards (residents-weighted)</option>',f'<option value="nta">{NA} census areas</option><option value="bor">{NB} quarters (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk" hidden style="display:none"><input type="checkbox" id="wcc"> <span id="ncc"></span></label><div class="hint">Point at a census area to see its name. Tap it for its numbers, including its majority religion. There is no Church Presence Gap Index on this map: in Jerusalem it would in effect rank Jewish and Muslim neighbourhoods. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
body=rep(body,'<label class="chk"><input type="checkbox" id="xbor" checked> Administrative ward outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Quarter outlines</label>')
body=rep(body,'<label class="chk"><input type="checkbox" id="xlab" checked> Administrative ward names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Quarter names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Suburban railway and Metro lines</label>','<input type="checkbox" id="xsub"> Light rail and railway lines</label>')
body=rep(body,'<option value="ada">Metro stations only</option>','<option value="ada">Railway stations only</option>')
body=rep(body,'Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a Catholic or Protestant foundation, so many are missing).','Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a church foundation, so many are missing).')
body=rep(body,'aria-label="Map of Greater Mumbai wards and churches"','aria-label="Map of Jerusalem census areas and churches"')
bad=[m.start() for m in re.finditer(r'Mumbai|Bombay|electoral|[Aa]dministrative ward|slum|Census|prabhag|BMC|DataMeet|Suburban',body.replace('<a href="/mumbai/">Mumbai church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, residents from the 2022 census spread over WorldPop 100 m cells. The list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. Hills, walls and the separation barrier make many walks longer','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same, whatever its type','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the census area, residents from the 2022 census','Churches and access'],
 pop:['Residents, Census 2022','','Israel Central Bureau of Statistics, Census 2022, by statistical area (small areas joined as published)','People'],
 dens:['Residents per square kilometre (2022)','','Census 2022 residents divided by census-area land and built area','People'],
 grow:['Population growth 2020–2025, % (WorldPop estimate)','%','Change in WorldPop R2025A 100 m estimates, 2020 to 2025; a rough guide only','People'],
 young:['Residents under 20, %','%','Census 2022','People'],
 wage:['Median annual wage of employees, shekels','','Census 2022, employees resident in the area','Income and housing'],
 nocar:['Households with no car, %','%','Census 2022','Income and housing'],
 deg:['Residents with an academic degree, %','%','Census 2022, residents aged 15 and over','Income and housing']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,"const PCT=new Set([","])","const PCT=new Set(['beyond','grow','young','nocar','deg'])")
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='wage'?'\u20aa'+Math.round(v).toLocaleString():k=='dist'?Math.round(v).toLocaleString()+' m'")
a=rep(a,"/* ---------- administrative-ward figures (residents-weighted mean of electoral-ward values) */","/* ---------- Quarter figures (residents-weighted mean of census-area values) */")
a=rep(a,"const SGB=[[18.89,72.77],[19.28,72.99]];","const SGB=[[31.72,35.10],[31.88,35.27]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[18.6,72.4],[19.6,73.3]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[31.55,34.9],[32.05,35.5]]")
x=a.index("map.attributionControl.addAttribution('Data: Census of India 2011");y=a.index("');",x)+3
a=a[:x]+"map.attributionControl.addAttribution('Israel CBS Census 2022 · WorldPop · Overture Maps · © OpenStreetMap contributors');"+a[y:]
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',listed:'at the point given in the Overture Maps open places data, checked by hand to lie in the right part of the city; it may be off by a street.',approx:'at an approximate point inside the compound named in its sources.',none:'not placed on the map.'};const SRCN={o:'Overture Maps places',s:'OpenStreetMap'};")
a=rep(a,"const SCG=['Catholic','Protestant-founded','Other Christian','Seminary']","const SCG=['Catholic','Protestant or Anglican','Orthodox','Seminary or Bible school']")
a=rep(a,"g.fillText('Mumbai Churches and Mumbai Data',x0+10,y0+20)","g.fillText('Jerusalem Churches and Jerusalem Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Administrative wards: ':'Electoral wards: ')","(S.unit=='bor'?'Quarters: ':'Census areas: ')")
a=rep(a,"'churchmaps.org/mumbai · data '","'churchmaps.org/jerusalem · data '")
a=rep(a,"a.download='mumbai_church_map.png'","a.download='jerusalem_church_map.png'")
a=rep(a,"['#fb','Administrative ward']","['#fb','Quarter']")
a=rep(a,"['#fl','Language']","['#fl','Network']")
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","({o:'Overture',s:'OpenStreetMap'}[c.ti])")
a=rep(a,"(S.unit!='nta'?' (electoral wards only)':'')","(S.unit!='nta'?' (census areas only)':'')")
a=rep(a,"+' electoral wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' administrative wards</button>","+' census areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' quarters</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of electoral wards.':'Administrative-ward figures are residents-weighted means of their electoral wards.')","(S.unit=='nta'?'Eight equal groups of census areas.':'Quarter figures are residents-weighted means of their census areas.')")
for old,new in [("' electoral wards in the highest quarter on both","' wards in the highest quarter on both"),("' electoral wards the two '","' wards the two '"),("Each dot is an electoral ward: first measure","Each dot is a ward: first measure"),("<b>Dark outline:</b> electoral wards in the top fifth","<b>Dark outline:</b> wards in the top fifth")]:
    a=rep(a,old,new)
a=rep(a,"(ks||['slum','dens','beyond','ppc'])","(ks||['wage','nocar','beyond','dist'])")
a=rep(a,"$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length","$('#no').textContent=D.cong.filter(c=>c.ti=='o').length.toLocaleString();$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Type</dt><dd>'+esc(c.kn)+'</dd>'+(c.nl?'<dt>Arabic name</dt><dd lang="ar" dir="rtl">'+esc(c.nl)+'</dd>':'')+(c.nh?'<dt>Hebrew name</dt><dd lang="he" dir="rtl">'+esc(c.nh)+'</dd>':'')+'<dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Census area</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Source</dt><dd>'+(c.src=='os'?'OpenStreetMap and Overture Maps places':SRCN[c.ti])+'; family, denomination and type set by hand. It may have moved or closed; not checked on the street.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Mumbai')","encodeURIComponent('Jerusalem')")
a=rep(a,"'<h3>Its electoral ward: '","'<h3>Its census area: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not published","</div>';","'<div class=\"ednote\">Attendance and finances are not published for Jerusalem churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Mumbai electoral ward'","' in the middle Jerusalem census area'")
a=rep(a,"<div class=\"tag\">Electoral ward (prabhag) · '+esc(n.b)+' administrative ward · '+esc(n.r)+'</div>","<div class=\"tag\">Census area · '+esc(n.b)+' · Jerusalem</div>")
a=rep(a,"'<dl><dt>Residents, Census 2011</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Land area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','slum','slumland','sc','st'])+'</dl>'","'<dl><dt>Residents, Census 2022</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(2)+' km²</dd><dt>Majority religion of residents</dt><dd>'+esc(n.rel||'not published')+'</dd><dt>CBS statistical areas</dt><dd>'+n.sa.join(', ')+'</dd>'+ntaRows(n,['dens','young','wage','nocar','deg','grow'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · slum share '+gr[3][1]+'</dd>","<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · lower wealth '+gr[3][1]+' · growth '+gr[3][2]+'</dd>")
a=rep(a,"+' Archdiocese parishes, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)","+' '+here.filter(o=>o.ti=='o').length+' Overture, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap)")
a=rep(a,"most Protestant churches are not listed yet.</p>')","many churches are not listed yet.</p>')")
a=cut(a,"'<div class=\"ednote\">Residents and Scheduled Caste and Tribe figures","</div>'","'<div class=\"ednote\">Residents, wage, cars, degrees, age and majority religion: Israel Central Bureau of Statistics, Census 2022, by statistical area. Growth: WorldPop estimates (a rough guide). The area lies inside the Jerusalem municipal boundary used by the census.</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in 2011. Not ranked.</p>'","'<p>Fewer than 1,000 residents in the 2022 census, so no area figures are shown.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Administrative ward'],['nt','Electoral ward'],['a','Address'],['ti','Source'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['dn','Network'],['kn','Type'],['b','Quarter'],['nt','Census area'],['ti','Source'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'Archdiocese directory':'OpenStreetMap only'):c[k]||''","k=='ti'?SRCN[c.ti]:c[k]||''")
a=rep(a,"const h=['name','family','source','tradition','address','postcode','administrative_ward','electoral_ward','languages','placed','evidence','website','latitude','longitude'];","const h=['name','name_arabic','name_hebrew','type','family','network','source','quarter','census_area','placed','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'Archdiocese directory':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.nl||'',c.nh||'',c.kn,c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.w,c.la,c.lo]")
a=rep(a,"a.download='mumbai_churches.csv'","a.download='jerusalem_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro stations only ('","$('#xst').options[2].textContent='Railway stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Mumbai churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Jerusalem churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/jlm/build/site_text.js').read()+a[z:]
a=rep(a,'<span lang="zh-Hant" style="font-weight:600">','<span lang="ar" style="font-weight:600">')
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Mumbai|Bombay|[Ee]lectoral|[Aa]dministrative ward|slum|Census of India|Census 2011|Scheduled|prabhag|BMC|DataMeet",a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/jerusalem/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/jerusalem/"><link rel="alternate" hreflang="ar" href="https://churchmaps.org/jerusalem/ar/"><link rel="alternate" hreflang="he" href="https://churchmaps.org/jerusalem/he/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/jerusalem/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Jerusalem church map: {N:,} churches by census area | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N:,} Jerusalem churches, by census area">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/jerusalem/"><meta property="og:image" content="https://churchmaps.org/previews/jerusalem.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N:,} churches in Jerusalem with a public source, each checked by hand, for churches, church bodies, pilgrims and researchers: Greek Orthodox, Latin and Eastern Catholic, Armenian, Syriac, Coptic, Ethiopian, Russian, Anglican, Lutheran, evangelical and Messianic churches, marked as local congregations, holy sites or monastery chapels, with Arabic and Hebrew names, across {NA} census areas in {NB} quarters of the municipal area used by Israel's 2022 census, with census residents, wages, cars, walking access and growth. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/jerusalem/","url":"https://churchmaps.org/jerusalem/","name":f"Map of {N:,} Jerusalem churches, by census area","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/jerusalem/#dataset","name":"Jerusalem Churches and Jerusalem Data","url":"https://churchmaps.org/jerusalem/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Jerusalem (municipal area used by Israel's 2022 census)"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))

for o_,n_ in [("Fade wards with few or no residents","Fade census areas with few or no residents"),("Details of the selected church or ward","Details of the selected church or census area")]:
    body=body.replace(o_,n_)
for o_,n_ in [("Each dot is a ward: first measure","Each dot is a census area: first measure"),("' wards in the highest quarter on both","' census areas in the highest quarter on both"),("' wards the two '","' census areas the two '"),("Zoom to this ward","Zoom to this census area")]:
    assert o_ in a,o_; a=a.replace(o_,n_)
a=a.replace("m:'gap'","m:'beyond'",1).replace("if(S.m!='gap')p.set('m',S.m)","if(S.m!='beyond')p.set('m',S.m)",1)
x=a.index("(gr?'<h3>Church Presence Gap Index</h3>");K_='Not ranked.</p>\')+';y=a.index(K_,x)+len(K_);a=a[:x]+a[y:]
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Jerusalem"></script>\n</body>\n</html>\n'
os.makedirs(R+'jerusalem/data',exist_ok=True)
open(R+'jerusalem/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','listed':'point in Overture Maps places','approx':'approximate point in its compound','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap'}
with open(R+'jerusalem/data/jerusalem_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_arabic','name_hebrew','type','family','denomination_or_network','source','quarter','census_area','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c.get('nh',''),c['kn'],c['fm'],c['dn'],SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_ar':c.get('nl',''),'name_he':c.get('nh',''),'type':c['kn'],'family':c['fm'],'network':c['dn'],'quarter':c['b'],'census_area':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'jerusalem/data/jerusalem_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','young','wage','nocar','deg','grow','ch','ppc','beyond','dist']
with open(R+'jerusalem/data/jerusalem_census_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','cbs_statistical_areas','census_area','quarter','area_km2','majority_religion','residents_2022','residents_per_km2','under_20_pct','median_employee_wage_ils','no_car_households_pct','academic_degree_pct','growth_2020_2025_pct_worldpop','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],'+'.join(map(str,p['sa'])),p['n'],p['b'],p['km2'],p['rel']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
