# Build addis-ababa/index.html from the Mumbai page (same layout and app), with Addis Ababa text, data and layers.
import json,sys,re,os,csv
R='/home/user/site/'
mu=open(R+'mumbai/index.html').read()
D=json.load(open('/tmp/aa/work/D.json'))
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Addis Ababa Churches and Addis Ababa Data</h1><p>A free, open map of {N:,} churches with a public source across Addis Ababa's {NB} sub-cities and {NA} woredas: {NS} from OpenStreetMap and {NO:,} from Overture Maps open places, sorted into Ethiopian Orthodox Tewahedo, Catholic, Mekane Yesus (Lutheran), Kale Heywet, Meserete Kristos (Mennonite), Pentecostal and other families, with names in English and Amharic. Woreda colours show estimated residents in 2025, growth since 2020, household wealth, walking access to churches and a three-part Church Presence Gap Index.</p><p>It is a sourced directory with large stated gaps, not a census: many congregations are not listed. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/lagos/">Lagos church map</a> · <a href="/addis-ababa/am/" lang="am">አማርኛ</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Mumbai Churches and <em>Mumbai Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Addis Ababa Churches and <em>Addis Ababa Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>. Many congregations, Orthodox and Protestant, are not listed yet, and house fellowships are left out on purpose. Few dots in a woreda means "not collected", not "no church".</div>')
body=rep(body,'<option value="d">Archdiocese of Bombay directory</option><option value="s">OpenStreetMap only</option>','<option value="s">OpenStreetMap</option><option value="o">Overture Maps places</option>')
body=rep(body,'<label class="lbl" for="fb">Administrative ward</label>','<label class="lbl" for="fb">Sub-city</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="listed">At the point in the open places data</option></select>')
body=rep(body,'<label class="lbl" for="fl">Language of worship</label>','<label class="lbl" for="fl">Network</label>')
body=rep(body,'<option value="b">Sort: administrative ward</option><option value="nt">Sort: electoral ward</option>','<option value="b">Sort: sub-city</option><option value="nt">Sort: woreda</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, woreda and sub-city. The source is on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Mumbai data: colour the electoral wards</h2>','<h2>Addis Ababa data: colour the woredas</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 227 electoral wards by</label>',f'<label class="lbl" for="wm">Colour the {NA} woredas by</label>')
body=rep(body,'Outlines the electoral wards in the highest quarter on both measures','Outlines the woredas in the highest quarter on both measures')
body=rep(body,'<option value="nta">227 electoral wards (prabhags)</option><option value="bor">24 administrative wards (residents-weighted)</option>',f'<option value="nta">{NA} woredas</option><option value="bor">{NB} sub-cities (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> woredas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a woreda to see its name. Tap it for its numbers. The Church Presence Gap Index here has three parts with equal weight (residents per church within a 15-minute walk, lower household wealth, and growth since 2020), because religion has not been published by woreda since the 2007 census. Other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
body=rep(body,'<label class="chk"><input type="checkbox" id="xbor" checked> Administrative ward outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> Sub-city outlines</label>')
body=rep(body,'<label class="chk"><input type="checkbox" id="xlab" checked> Administrative ward names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Sub-city names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Suburban railway and Metro lines</label>','<input type="checkbox" id="xsub"> Light rail and Addis Ababa–Djibouti railway</label>')
body=rep(body,'<option value="ada">Metro stations only</option>','<option value="ada">Light rail stations only</option>')
body=rep(body,'Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a Catholic or Protestant foundation, so many are missing).','Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools (a school counts as Christian when its name shows a church foundation, so most are missing).')
body=rep(body,'aria-label="Map of Greater Mumbai wards and churches"','aria-label="Map of Addis Ababa woredas and churches"')
bad=[m.start() for m in re.finditer(r'Mumbai|Bombay|electoral|[Aa]dministrative ward|slum|Census|prabhag|BMC|DataMeet|Suburban|Metro',body.replace('<a href="/mumbai/">Mumbai church map</a>',''))]
assert not bad,[body[x-60:x+40] for x in bad]
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), three parts','','Three parts, each ranked 0–100 across the NGAP woredas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, lower household wealth (Relative Wealth Index) and growth 2020–2025. Higher = a larger gap. Tap a ward for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets) from WorldPop 100 m cells. The church list is incomplete','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the woreda, WorldPop 2025 residents. Mostly shows how well an area is listed online','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by woreda (SSGI 2024 boundaries). Ethiopia\u2019s last census was in 2007','People'],
 dens:['Residents per square kilometre (2025 estimate)','','WorldPop 2025 residents divided by woreda area','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 rwi:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the woreda\u2019s residents. Relative to the rest of Ethiopia','Housing and need']};
""".replace('NGAP',str(NG))
a=a[:x]+MEAS+a[y:]
a=cut(a,"const PCT=new Set([","])","const PCT=new Set(['beyond','grow'])")
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='rwi'?v.toFixed(2)")
a=rep(a,"/* ---------- administrative-ward figures (residents-weighted mean of electoral-ward values) */","/* ---------- Sub-city figures (residents-weighted mean of woreda values) */")
a=rep(a,"const SGB=[[18.89,72.77],[19.28,72.99]];","const SGB=[[8.83,38.64],[9.10,38.91]];")
a=rep(a,"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[18.6,72.4],[19.6,73.3]]","minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[8.6,38.4],[9.35,39.15]]")
x=a.index("map.attributionControl.addAttribution('Data: Census of India 2011");y=a.index("');",x)+3
a=a[:x]+"map.attributionControl.addAttribution('WorldPop · SSGI woredas (CC0) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors');"+a[y:]
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',listed:'at the point given in the Overture Maps open places data, usually set by whoever made the church\u2019s page. Usually close, but some are off by a street or more.',none:'not placed on the map.'};const SRCN={o:'Overture Maps places',s:'OpenStreetMap'};")
a=rep(a,"const SCG=['Catholic','Protestant-founded','Other Christian','Seminary']","const SCG=['Catholic','Anglican, Methodist or Baptist','Other Christian','Seminary']")
a=rep(a,"g.fillText('Mumbai Churches and Mumbai Data',x0+10,y0+20)","g.fillText('Addis Ababa Churches and Addis Ababa Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Administrative wards: ':'Electoral wards: ')","(S.unit=='bor'?'Sub-cities: ':'Woredas: ')")
a=rep(a,"'churchmaps.org/mumbai · data '","'churchmaps.org/addis-ababa · data '")
a=rep(a,"a.download='mumbai_church_map.png'","a.download='addis_ababa_church_map.png'")
a=rep(a,"['#fb','Administrative ward']","['#fb','Sub-city']")
a=rep(a,"['#fl','Language']","['#fl','Network']")
a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","({o:'Overture',s:'OpenStreetMap'}[c.ti])")
a=rep(a,"(S.unit!='nta'?' (electoral wards only)':'')","(S.unit!='nta'?' (woredas only)':'')")
a=rep(a,"+' electoral wards</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' administrative wards</button>","+' woredas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' sub-cities</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of electoral wards.':'Administrative-ward figures are residents-weighted means of their electoral wards.')","(S.unit=='nta'?'Eight equal groups of woredas.':'Sub-city figures are residents-weighted means of their woredas.')")
for old,new in [("' electoral wards in the highest quarter on both","' wards in the highest quarter on both"),("' electoral wards the two '","' wards the two '"),("Each dot is an electoral ward: first measure","Each dot is a ward: first measure"),("<b>Dark outline:</b> electoral wards in the top fifth","<b>Dark outline:</b> wards in the top fifth")]:
    a=rep(a,old,new)
a=rep(a,"(ks||['slum','dens','beyond','ppc'])","(ks||['rwi','grow','beyond','ppc'])")
a=rep(a,"$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length","$('#no').textContent=D.cong.filter(c=>c.ti=='o').length.toLocaleString();$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+SRCN[c.ti]+'</dd>'+(c.tl?'<dt>English name</dt><dd>spelled by machine from the Amharic name</dd>':'')+'<dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+'<dt>Address</dt><dd>'+esc(c.a||'not given in the source')+'</dd><dt>Ward</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' LGA':'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='o'?'a place listed as a church in the Overture Maps open places data (mostly public business pages); it may have moved or closed':'a named Christian place of worship on OpenStreetMap; it may have moved or closed')+'. Not checked on the street.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Mumbai')","encodeURIComponent('Addis Ababa')")
a=rep(a,"'<h3>Its electoral ward: '","'<h3>Its woreda: '")
a=cut(a,"'<div class=\"ednote\">Attendance and finances are not published","</div>';","'<div class=\"ednote\">Attendance and finances are not published for Addis Ababa churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Mumbai electoral ward'","' in the middle Addis Ababa woreda'")
a=rep(a,"<div class=\"tag\">Electoral ward (prabhag) · '+esc(n.b)+' administrative ward · '+esc(n.r)+'</div>","<div class=\"tag\">Woreda · '+esc(n.b)+' sub-city · '+esc(n.r)+'</div>")
a=rep(a,"'<dl><dt>Residents, Census 2011</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Land area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','slum','slumland','sc','st'])+'</dl>'","'<dl><dt>Residents, 2025 (estimate)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(2)+' km²</dd>'+ntaRows(n,['dens','grow','rwi'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · slum share '+gr[3][1]+'</dd>","<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · lower wealth '+gr[3][1]+' · growth '+gr[3][2]+'</dd>")
a=rep(a,"+' Archdiocese parishes, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)","+' '+here.filter(o=>o.ti=='o').length+' Overture, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap)")
a=rep(a,"most Protestant churches are not listed yet.</p>')","many churches are not listed yet.</p>')")
a=cut(a,"'<div class=\"ednote\">Residents and Scheduled Caste and Tribe figures","</div>'","'<div class=\"ednote\">Residents and growth are WorldPop estimates (Ethiopia\u2019s last census was in 2007); wealth is Meta\u2019s Relative Wealth Index. Woreda boundaries and numbers are those published by SSGI (2024), from before Lemi Kura sub-city was created in 2020. Religion is not published by woreda.</div>'")
a=rep(a,"'<p>Fewer than 1,000 residents in 2011. Not ranked.</p>'","'<p>Fewer than 1,000 residents (2025 estimate). Not ranked.</p>'")
a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Administrative ward'],['nt','Electoral ward'],['a','Address'],['ti','Source'],['p','Placed']];","const cols=[['n','Church'],['g','Family'],['dn','Network'],['b','sub-city'],['nt','Woreda'],['a','Address'],['ti','Source'],['p','Placed']];")
a=rep(a,"k=='ti'?(c.ti=='d'?'Archdiocese directory':'OpenStreetMap only'):c[k]||''","k=='ti'?SRCN[c.ti]:c[k]||''")
a=rep(a,"const h=['name','family','source','tradition','address','postcode','administrative_ward','electoral_ward','languages','placed','evidence','website','latitude','longitude'];","const h=['name','name_amharic','family','network','source','address','sub_city','woreda','placed','website','latitude','longitude'];")
a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'Archdiocese directory':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.a,c.b,c.nt,c.p,c.w,c.la,c.lo]")
a=rep(a,"a.download='mumbai_churches.csv'","a.download='addis_ababa_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro stations only ('","$('#xst').options[2].textContent='Light rail stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Mumbai churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Addis Ababa churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/aa/build/site_text.js').read()+a[z:]
a=rep(a,'<span lang="zh-Hant" style="font-weight:600">','<span lang="am" style="font-weight:600">')
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Mumbai|Bombay|[Ee]lectoral|[Aa]dministrative ward|slum|Census of India|Census 2011|Scheduled|prabhag|BMC|DataMeet|Metro",a)]
for l in left: print('LEFT',l)
assert not left
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/addis-ababa/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/addis-ababa/"><link rel="alternate" hreflang="am" href="https://churchmaps.org/addis-ababa/am/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/addis-ababa/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Addis Ababa church map: {N:,} churches by woreda | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N:,} Addis Ababa churches, by woreda">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/addis-ababa/"><meta property="og:image" content="https://churchmaps.org/previews/addis-ababa.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
desc=f"Free map of {N:,} churches in Addis Ababa with a public source, for churches, denominations, mission groups and researchers planning where to serve: Ethiopian Orthodox Tewahedo, Catholic, Mekane Yesus, Kale Heywet, Meserete Kristos, Pentecostal and other churches from OpenStreetMap ({NS}) and Overture Maps open places ({NO}), with names in English and Amharic, across {NB} sub-cities and {NA} woredas, with 2025 population estimates, growth, household wealth, walking access and a three-part Church Presence Gap Index. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/addis-ababa/","url":"https://churchmaps.org/addis-ababa/","name":f"Map of {N:,} Addis Ababa churches, by woreda","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/addis-ababa/#dataset","name":"Addis Ababa Churches and Addis Ababa Data","url":"https://churchmaps.org/addis-ababa/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Addis Ababa, Ethiopia"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))

for o_,n_ in [("Fade wards with few or no residents","Fade woredas with few or no residents"),("Details of the selected church or ward","Details of the selected church or woreda")]:
    body=body.replace(o_,n_)
for o_,n_ in [("Tap a ward for its rank range","Tap a woreda for its rank range"),("Each dot is a ward: first measure","Each dot is a woreda: first measure"),("' wards in the highest quarter on both","' woredas in the highest quarter on both"),("' wards the two '","' woredas the two '"),("<b>Dark outline:</b> wards in the top fifth","<b>Dark outline:</b> woredas in the top fifth"),
 ("'</dd><dt>Ward</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' LGA'","'</dd><dt>Woreda</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' sub-city'"),("Zoom to this ward","Zoom to this woreda")]:
    assert o_ in a,o_; a=a.replace(o_,n_)
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Addis Ababa"></script>\n</body>\n</html>\n'
os.makedirs(R+'addis-ababa/data',exist_ok=True)
open(R+'addis-ababa/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','listed':'point in Overture Maps places','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap'}
with open(R+'addis-ababa/data/addis_ababa_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_amharic','english_name_by_machine','family','denomination_or_network','source','address','sub_city','woreda','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),'yes' if c.get('tl') else '',c['fm'],c['dn'],SRC[c['ti']],c['a'],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_am':c.get('nl',''),'family':c['fm'],'network':c['dn'],'sub_city':c['b'],'woreda':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'addis-ababa/data/addis_ababa_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','rwi','ch','ppc','beyond','gap']
with open(R+'addis-ababa/data/addis_ababa_woredas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['woreda_id','woreda','sub_city','area_km2','residents_2025_est','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','churches_per_10000','residents_per_church_15min','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_residents_per_church','part_lower_wealth','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*6)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
