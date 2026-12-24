# Algiers page from the live Doha page (Dubai/Doha template, phone and parity fixes included). Every replacement must match exactly once.
import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/alg/work/D.json'))
t=open(R+'doha/index.html').read()
N=len(D['cong']);NZ=len(D['nta']['features']);NM=len(D['boro'])
TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
def rep(a,b,n=1):
    global t
    c=t.count(a);assert c==n,(c,a[:120]);t=t.replace(a,b)
def sub(p,b,flags=re.S):
    global t
    t2,c=re.subn(p,b.replace('\\','\\\\'),t,count=1,flags=flags);assert c==1,p[:80];t=t2
def between(a,b,new):
    global t
    i=t.index(a);j=t.index(b,i);t=t[:i]+new+t[j:]
desc=f"Free map of the {N} officially open church buildings in Algiers, Catholic and Anglican, with the 57 communes of the wilaya coloured by residents, growth, wealth and road distance to the nearest church. Sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/algiers/","url":"https://churchmaps.org/algiers/","name":"Map of Algiers churches and communes","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/algiers/#dataset","name":"Algiers Churches and Algiers Data","url":"https://churchmaps.org/algiers/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Wilaya of Algiers, Algeria"},"temporalCoverage":"2020/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/algiers/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Algiers church map: open churches and the 57 communes | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of Algiers churches and communes">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/algiers/"><meta property="og:image" content="https://churchmaps.org/previews/algiers.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
t=head+t[t.index('<style'):]
sub(r'<noscript><div style.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Algiers Churches and Algiers Data</h1><p>A free, open map of the {N} church buildings in Algiers that are officially recognised, publicly listed and open: the Catholic Sacred Heart Cathedral, the Basilica of Our Lady of Africa and the chapel of the diocesan house, and the Anglican Holy Trinity Church, each checked by hand. Colours show the 57 communes of the wilaya of Algiers ({TOT:,} residents, WorldPop 2025 estimate) by residents, growth, household wealth and road distance to the nearest church. Private gatherings are never shown.</p><p>The interactive map needs JavaScript. Data: <a href="/algiers/data/algiers_churches.csv">algiers_churches.csv</a> · <a href="/algiers/data/algiers_churches.geojson">algiers_churches.geojson</a> · <a href="/algiers/data/algiers_communes.csv">algiers_communes.csv</a></p><p>Also: <a href="/cairo/">Cairo church map</a> · <a href="/doha/">Doha church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
rep('Doha Churches and <em>Qatar Data</em>','Algiers Churches and <em>Algiers Data</em>')
sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>Only officially open churches.</b> Church buildings in Algeria need state approval. This map shows the <span id="ntot"></span> church buildings in Algiers that are officially recognised, publicly listed and open<span id="nd" hidden></span><span id="ns" hidden></span>, all in the centre and the hills above it. Old churches now used for other purposes, closed churches and private gatherings are never shown. There are no religion figures for the communes.</div>')
rep('<label class="lbl" for="fb">Municipality</label>','<label class="lbl" for="fb">Daïra</label>')
rep('<option value="b">Sort: municipality</option><option value="nt">Sort: zone</option>','<option value="b">Sort: daïra</option><option value="nt">Sort: commune</option>')
rep('<span class="listkey">On each row: the church, its family and site, and whether it is a church building or a congregation meeting in one. There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">On each row: the church, its family and commune. There is no ranking: attendance and accounts are not published.</span>')
rep('<h2>Qatar data: colour the zones</h2>','<h2>Algiers data: colour the communes</h2>')
rep('Colour the 83 census zones with residents by',f'Colour the {NZ} communes by')
rep('Outlines the zones in the highest quarter','Outlines the communes in the highest quarter')
rep('<option value="nta">91 census zones</option><option value="bor">8 municipalities (residents-weighted)</option>',f'<option value="nta">{NZ} communes</option><option value="bor">{NM} daïras (residents-weighted)</option>')
rep('zones that stay in the top fifth of the distance gap','communes that stay in the top fifth of the distance gap')
rep('Qatar publishes no zone figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place.','Algeria publishes no figures on religion, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place.')
rep('Point at a zone to see its name. Tap it for its numbers.','Point at a commune to see its name. Tap it for its numbers.')
rep('Zone colours turn half see-through.','Commune colours turn half see-through.')
rep('<input type="checkbox" id="xbor" checked> Municipality outlines','<input type="checkbox" id="xbor" checked> Daïra outlines')
rep('<input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)','<input type="checkbox" id="xlab" checked> Daïra names (when zoomed in)')
rep('Fade zones with few or no residents','Fade communes with few or no residents')
rep('<input type="checkbox" id="xsub"> Doha Metro and tram lines','<input type="checkbox" id="xsub"> Metro, tram and railway lines')
rep('<option value="ada">Metro stations only</option>','<option value="ada">Metro stations only</option>')
sub(r'<div class="hint">Point at a station for its name\. Lines and the 37 Doha Metro stations.*?</div>','<div class="hint">Point at a station for its name. Algiers Metro, tramway and SNTF railway lines and stations: OpenStreetMap.</div>')
rep('aria-label="Map of Qatar census zones and churches"','aria-label="Map of Algiers communes and churches"')
rep('aria-label="Details of the selected church or zone"','aria-label="Details of the selected church or commune"')
# Kind / placed filters: every church here is a building at its OpenStreetMap position
rep('<option value="d">Church building</option><option value="s">Congregation meeting in one</option>','<option value="d">Church building</option>')
rep('<option value="compound">In the complex (approximate)</option>','')
# ---- app
between('const MEAS={','const PCT=',r"""const MEAS={none:['No colour (plain map)'],
 gap:['Distance gap (0–100): residents far from a church','','Two parts, each ranked 0–100 across the 57 communes, then averaged: residents, and road distance to the nearest church shown. Higher = more people living further away. Tap a commune for its rank range','Churches and access'],
 road:['Road distance to the nearest church shown, km','km','From every 100 m population cell to the nearest of the churches on this map, along the OpenStreetMap road network (one-way streets respected), averaged over the commune\'s residents','Churches and access'],
 chg20:['Residents more than 3 km by road from a church shown, %','%','Share of the commune\'s residents (WorldPop 100 m cells) whose road distance to the nearest church on this map is more than 3 km','Churches and access'],
 line:['Straight-line distance to the nearest church shown, km','km','As the crow flies, from every 100 m population cell, averaged over the commune\'s residents','Churches and access'],
 metro:['Distance to the nearest Metro station or tram stop, km','km','Straight line from every 100 m population cell to the nearest Algiers Metro station or tram stop (OpenStreetMap), averaged over the commune\'s residents','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by commune. Algeria has published no census since 2008','People'],
 dens:['Residents per km²','','WorldPop 2025 residents divided by the area of the commune, including farmland, forest and the airport','People'],
 chg15:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 men:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the commune\'s residents. Relative to the rest of Algeria','Housing and need']};
""")
rep("const PCT=new Set(['chg15','chg20'])","const PCT=new Set(['chg15'])")
rep("k=='men'?Math.round(v).toLocaleString():","k=='men'?v.toFixed(2):k=='chg20'?Math.round(v)+'%':")
rep("SGB=[[25.13,51.33],[25.45,51.63]];","SGB=[[36.60,2.82],[36.83,3.38]];")
sub(r"minZoom:8,maxZoom:18,zoomSnap:\.25,attributionControl:true,maxBounds:\[\[24\.2,50\.3\],\[26\.5,52\.1\]\]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[36.2,2.4],[37.2,3.9]]")
sub(r"map\.attributionControl\.addAttribution\('Data: Qatar Planning[^']*'\)","map.attributionControl.addAttribution('Data: WorldPop · Meta RWI (CC BY-NC) · Wikipedia, GCatholic, ICS · © OpenStreetMap contributors (ODbL)')")
rep("fitBounds(SMALL?[[25.17,51.43],[25.34,51.60]]:SGB,","fitBounds(SMALL?[[36.66,2.92],[36.82,3.30]]:SGB,")
sub(r"const PLACED=\{building:.*?\};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',none:'not placed.'};")
rep("const SITES=[['Religious Complex, Mesaimeer',25.2128,51.5222,'Religious Complex, Mesaimeer','top']];","const SITES=[];")
rep("g.fillText('Doha Churches and Qatar Data',","g.fillText('Algiers Churches and Algiers Data',")
rep("encodeURIComponent('Doha')","encodeURIComponent('Algiers')")
rep("' in the middle Qatar zone'","' in the middle Algiers commune'")
rep("<div class=\"tag\">Zone '+n.code+' · '+esc(n.b)+' municipality</div>","<div class=\"tag\">Commune '+n.code+' · daïra of '+esc(n.b)+'</div>")
rep("(n.res?'<dl><dt>Residents, 2020 census</dt>","(n.res?'<dl><dt>Residents, 2025 (estimate)</dt>")
sub(r"<dt>Earlier censuses</dt><dd>'\+\[\['2010',n\.p10\],\['2015',n\.p15\]\]\.map\(\(\[y,v\]\)=>y\+': '\+\(v==null\?'–':Math\.round\(v\)\.toLocaleString\(\)\)\)\.join\(' · '\)\+'</dd>","<dt>Residents, 2020 (estimate)</dt><dd>'+Math.round(n.p20).toLocaleString()+'</dd>")
rep("ntaRows(n,['chg15','chg20','dens','men'])","ntaRows(n,['chg15','dens','men'])")
rep("'<h3>Getting to church</h3><dl><dt>Nearest church site</dt>","'<h3>Getting to church</h3><dl><dt>Nearest church shown</dt>")
rep("ntaRows(n,['road','line','metro'])","ntaRows(n,['road','chg20','line','metro'])")
sub(r"<p class=\"hint\">Church buildings in Qatar stand only on the Religious Complex in Doha\..*?</p>","<p class=\"hint\">No open church building is shown in this commune. The nearest one and the distance to it are above.</p>")
sub(r"'<div class=\"ednote\">No figures on religion, nationality or income are published for Qatar\\u2019s census zones.*?</div>'","'<div class=\"ednote\">No figures on religion are published for Algeria\\u2019s communes, so none are shown or estimated. Residents are WorldPop model estimates; wealth is Meta\\u2019s Relative Wealth Index.</div>'")
rep("(fewer than 100 in the 2020 census): port, industrial, airport, desert or reserve land.","(fewer than 1,000 in 2025).")
rep("ntaRows(n,['pop','men','chg15'])","ntaRows(n,['pop','men','chg15','road'])")
rep("'<dl><dt>Kind</dt><dd>'+(c.ti=='d'?'a church building on a licensed church site':'a congregation that meets in '+esc(c.host||c.site))+'</dd>","'<dl><dt>Kind</dt><dd>'+(c.ti=='d'?'an officially open church building':'a congregation that meets in '+esc(c.host||c.site))+'</dd>")
rep("<dt>Where</dt><dd>'+esc(c.a)+'</dd>","")
rep("' Qatar churches with a source'","' Algiers churches with a source'")
rep('the church, its family and site,','the church, its family and commune,') if 'the church, its family and site,' in t else None
rep("esc(c.site||'not placed')","esc(c.nt||'not placed')")
rep("['ti','Kind'],['site','Site'],","")
rep("['p','Placed']];","['p','Placed'],['note','Notes']];")
rep("a.download='dubai_churches.csv'","a.download='algiers_churches.csv'")
sub(r"\$\('#xst'\)\.options\[1\]\.textContent='All '\+LY\.st\.length\+' stations[^;]*;\$\('#xst'\)\.options\[2\]\.textContent='[^']*'\+LY\.st\.filter\(s=>s\[4\]\)\.length\+'\)';","$('#xst').options[1].textContent='All '+LY.st.length+' stations (Metro, tram, railway)';$('#xst').options[2].textContent='Metro stations only ('+LY.st.filter(s=>s[4]).length+')';")
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
pre,post=t[:t.index('<style')],t[t.index('<style'):]
for p,r_ in [(r'\bzones\b','communes'),(r'\bZones\b','Communes'),(r'\bzone\b','commune'),(r'\bZone\b','Commune'),(r'\bmunicipalities\b','daïras'),(r'\bMunicipalities\b','Daïras'),(r'\bmunicipality\b','daïra'),(r'\bMunicipality\b','Daïra')]:
    post=re.sub(p,r_,post)
t=pre+post
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
t=t[:a]+open('/tmp/alg/build/fa.js').read().strip()+'\n\n'+t[b:]
i=t.index('\nconst D=')+len('\nconst D=');j=t.index(';\n',i)
t=t[:i]+json.dumps(D,separators=(',',':'),ensure_ascii=False)+t[j:]
t=t.replace('data-map="Doha"','data-map="Algiers"')
for w_ in ['Doha','Qatar','Religious Complex','Mesaimeer','2020 census','Dubai']:
    for m in re.finditer(w_,t):
        k=m.start();ctx=t[max(0,k-90):k+50]
        if 'href="/doha/"' in ctx or 'Dubai and Doha' in ctx or 'Dubai and Doha maps' in ctx: continue
        print('LEFT',w_,repr(ctx))
os.makedirs(R+'algiers/data',exist_ok=True)
open(R+'algiers/index.html','w').write(t)
with open(R+'algiers/data/algiers_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','daira','commune','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['nt'],'church building (OpenStreetMap)',c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'tradition':c['t'],'commune':c['nt'],'daira':c['b'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'algiers/data/algiers_churches.geojson','w'),ensure_ascii=False)
with open(R+'algiers/data/algiers_communes.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['commune_code','commune','commune_ar','daira','area_km2','residents_2020_est','residents_2025_est','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','road_km_nearest_church','straight_km_nearest_church','pct_residents_over_3km_road','km_nearest_metro_or_tram','nearest_church','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['code'],p['n'],p['ar'],p['b'],p['km2'],p['p20'],p['p25'],m['dens'][0],m['chg15'][0],m['men'][0],m['road'][0],m['line'][0],m['chg20'][0],m['metro'][0],p['site'],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(t),N,NZ,NM,TOT)
