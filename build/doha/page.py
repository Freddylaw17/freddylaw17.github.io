# Doha page from the live Dubai page (same template, phone and parity fixes included). Every replacement must match exactly once.
import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/dq/D.json'));D['lay']['hs']=[];D['lay']['sch']=[]
t=open('/tmp/dq/dubai_tpl.html').read()
N=len(D['cong']);NB=sum(1 for c in D['cong'] if c['ti']=='d');NH=N-NB
NZ=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NM=len(D['boro'])
TOT=sum(f['properties']['m']['pop'][0] for f in D['nta']['features'])
def rep(a,b,n=1):
    global t
    c=t.count(a);assert c==n,(c,a[:100]);t=t.replace(a,b)
def sub(p,b,flags=re.S):
    global t
    t2,c=re.subn(p,b.replace('\\','\\\\'),t,count=1,flags=flags);assert c==1,p[:80];t=t2
def between(a,b,new):
    global t
    i=t.index(a);j=t.index(b,i);t=t[:i]+new+t[j:]
desc=f"Free map of Qatar's {NB} church buildings and {NH} named congregations, all on the government-allotted Religious Complex in Doha, with the country's {NRES} census zones coloured by residents, men per 100 women and road distance to the complex. Sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/doha/","url":"https://churchmaps.org/doha/","name":"Map of Doha churches and Qatar census zones","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/doha/#dataset","name":"Doha Churches and Qatar Data","url":"https://churchmaps.org/doha/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Doha and the State of Qatar"},"temporalCoverage":"2010/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/doha/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Doha church map: the Religious Complex and Qatar's census zones | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of Doha churches and Qatar census zones">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/doha/"><meta property="og:image" content="https://churchmaps.org/previews/doha.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
t=head+t[t.index('<style'):]
sub(r'<noscript><div style.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Doha Churches and Qatar Data</h1><p>A free, open map of the {N} churches and congregations in Qatar that have a public source: {NB} church buildings on the Religious Complex at Mesaimeer (Abu Hamour) in Doha, the only site where the State of Qatar allows church buildings, and {NH} congregations that a published source says meet in them. Colours show Qatar's {NRES} census zones with residents (2020 census, {TOT:,} people) by residents, growth, men per 100 women and road distance to the complex. Private gatherings are never shown.</p><p>The interactive map needs JavaScript. Data: <a href="/doha/data/doha_churches.csv">doha_churches.csv</a> · <a href="/doha/data/doha_churches.geojson">doha_churches.geojson</a> · <a href="/doha/data/qatar_zones.csv">qatar_zones.csv</a></p><p>Also: <a href="/dubai/">Dubai church map</a> · <a href="/riyadh/">Riyadh map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
rep('Dubai Churches and <em>Dubai Data</em>','Doha Churches and <em>Qatar Data</em>')
sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>One church site for the whole country.</b> In Qatar, church buildings stand only on the Religious Complex in Doha, on land the government allotted in 2005, so all <span id="ntot"></span> churches here are on one site: <span id="nd"></span> church buildings and <span id="ns"></span> named congregations. More than a hundred other congregations share these buildings and are not listed one by one. There are no religion figures for Qatar\'s zones, and private gatherings are never shown.</div>')
rep('<label class="lbl" for="fb">Sector</label>','<label class="lbl" for="fb">Municipality</label>')
rep('<option value="b">Sort: sector</option><option value="nt">Sort: community</option>','<option value="b">Sort: municipality</option><option value="nt">Sort: zone</option>')
rep('<h2>Dubai data: colour the communities</h2>','<h2>Qatar data: colour the zones</h2>')
rep('Colour the 191 residential communities by',f'Colour the {NRES} census zones with residents by')
rep('Outlines the communities in the highest quarter','Outlines the zones in the highest quarter')
rep('<option value="nta">222 communities</option><option value="bor">9 sectors (residents-weighted)</option>',f'<option value="nta">{NZ} census zones</option><option value="bor">{NM} municipalities (residents-weighted)</option>')
rep('communities that stay in the top fifth of the distance gap','zones that stay in the top fifth of the distance gap')
sub(r'<div class="hint">Point at a community to see its name\. Tap it for its numbers\. Dubai has no small-area figures.*?</div>','<div class="hint">Point at a zone to see its name. Tap it for its numbers. Qatar publishes no zone figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place. <a href="#" data-go="about">How the data is built</a></div>')
rep('<input type="checkbox" id="xbor" checked> Sector outlines','<input type="checkbox" id="xbor" checked> Municipality outlines')
rep('<input type="checkbox" id="xlab" checked> Sector names (when zoomed in)','<input type="checkbox" id="xlab" checked> Municipality names (when zoomed in)')
rep('Fade communities with few or no residents','Fade zones with few or no residents')
rep('<input type="checkbox" id="xsub"> Metro and tram lines','<input type="checkbox" id="xsub"> Doha Metro and tram lines')
rep('<option value="ada">Open Metro stations only</option>','<option value="ada">Metro stations only</option>')
sub(r'<div class="hint">Point at a station for its name\. Metro stations: OpenStreetMap;.*?</div>','<div class="hint">Point at a station for its name. Lines and the 37 Doha Metro stations: OpenStreetMap. No Metro station serves the Religious Complex; the nearest are Al Wakra and Ras Bu Fontas on the Red Line and Oqba Ibn Nafie and Free Zone, 5 to 7 km away.</div>')
rep('aria-label="Map of Dubai communities and churches"','aria-label="Map of Qatar census zones and churches"')
rep('aria-label="Details of the selected church or community"','aria-label="Details of the selected church or zone"')
# ---- app
NOTE_POP='Planning and Statistics Authority, 2020 census (31 December 2020), by census zone, as republished by citypopulation.de'
between('const MEAS={','const PCT=',r"""const MEAS={none:['No colour (plain map)'],
 road:['Road distance to the Religious Complex, km','km','From the middle of the zone\'s buildings to the Religious Complex at Mesaimeer, along the OpenStreetMap road network (one-way streets respected). It is the only site in Qatar where church buildings stand, so this is the trip every churchgoer makes','Churches and access'],
 gap:['Distance gap (0–100): residents far from the church site','','Two parts, each ranked 0–100 across the zones with 1,000 or more residents, then averaged: residents, and road distance to the Religious Complex. Higher = more people living further away. Tap a zone for its rank range','Churches and access'],
 line:['Straight-line distance to the Religious Complex, km','km','As the crow flies, from the middle of the zone\'s buildings','Churches and access'],
 metro:['Distance to the nearest Doha Metro station, km','km','Straight line from the middle of the zone\'s buildings to the nearest of the 37 Doha Metro stations (OpenStreetMap). No station serves the Religious Complex','Churches and access'],
 pop:['Residents (2020 census)','','"""+NOTE_POP+r"""','People'],
 dens:['Residents per km²','','2020 census residents divided by the land area of the zone, including industrial, desert and airport land','People'],
 men:['Men per 100 women','','2020 census (citypopulation.de). Very high values mark labour accommodation, where workers live without their families','People'],
 chg15:['Residents, change 2015–2020','%','2015 and 2020 censuses. Zone boundaries were redrawn in 2020 in a few places. Blank where fewer than 1,000 lived there in 2015','Growth'],
 chg20:['Residents, change 2010–2020','%','2010 and 2020 censuses. Blank where fewer than 1,000 lived there in 2010','Growth']};
""")
rep("SGB=[[24.93,54.98],[25.36,55.62]];","SGB=[[25.13,51.33],[25.45,51.63]];")
rep("minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[24.3,54.5],[25.8,56.6]]","minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[24.2,50.3],[26.5,52.1]]")
sub(r"map\.attributionControl\.addAttribution\('Data: Dubai Statistics Center[^']*'\)","map.attributionControl.addAttribution('Data: Qatar Planning and Statistics Authority (2020 census zones; figures via citypopulation.de), church websites, Wikipedia, © OpenStreetMap contributors (ODbL)')")
rep("fitBounds(SMALL?[[24.99,55.06],[25.31,55.45]]:SGB,","fitBounds(SMALL?[[25.17,51.43],[25.34,51.60]]:SGB,")
rep("PLACED={building:'at the church building, as mapped on OpenStreetMap.',compound:'approximate: inside its church compound, not at its own hall. Dots in a compound are spread a few metres apart so each can be tapped.'","PLACED={building:'at the church building, as mapped on OpenStreetMap.',compound:'approximate: inside the Religious Complex, not at its own building, because no open source maps which building it is. Dots in the complex are spread a few metres apart so each can be tapped.'")
rep("const SITES=[['Oud Metha compound',25.2398,55.3164,'Oud Metha church compound','left'],['Jebel Ali Churches Complex',25.02625,55.114,'Jebel Ali Churches Complex','right']];","const SITES=[['Religious Complex, Mesaimeer',25.2128,51.5222,'Religious Complex, Mesaimeer','top']];")
rep("'<b>'+esc(n.n)+'</b>'+(S.m!='none'&&n.res","'<b>'+esc(n.n)+'</b> <span dir=\"rtl\" lang=\"ar\">'+esc(n.ar)+'</span>'+(S.m!='none'&&n.res")
rep("g.fillText('Dubai Churches and Dubai Data',","g.fillText('Doha Churches and Qatar Data',")
rep("encodeURIComponent('Dubai')","encodeURIComponent('Doha')")
rep("' in the middle Dubai community'","' in the middle Qatar zone'")
rep("<div class=\"tag\">Community '+n.code+' · '+esc(n.b)+' sector</div>","<div class=\"tag\">Zone '+n.code+' · '+esc(n.b)+' municipality</div>")
rep("(n.res?'<dl><dt>Residents, end of 2023</dt>","(n.res?'<dl><dt>Residents, 2020 census</dt>")
sub(r"<p class=\"hint\">Churches in Dubai meet only on licensed sites, all of them in two compounds on this map\..*?</p>","<p class=\"hint\">Church buildings in Qatar stand only on the Religious Complex in Doha. Christians in this zone travel there; the distance above is that trip.</p>")
sub(r"'<div class=\"ednote\">No figures on religion, nationality or income are published for Dubai\\u2019s communities.*?</div>'","'<div class=\"ednote\">No figures on religion, nationality or income are published for Qatar\\u2019s census zones, so none are shown or estimated. Population figures are the 2020 census.</div>'")
rep("(fewer than 100 at the end of 2023): port, industrial, airport, desert or reserve land.","(fewer than 100 in the 2020 census): port, industrial, airport, desert or reserve land.")
rep("['site','Compound']","['site','Site']")
# card: earlier estimates years
rep("<dt>Earlier estimates</dt><dd>'+[['2010',n.p10],['2015',n.p15],['2020',n.p20]]","<dt>Earlier censuses</dt><dd>'+[['2010',n.p10],['2015',n.p15]]")
rep("' Dubai churches with a source'","' Qatar churches with a source'")
rep("<dt>Men and women, 2022</dt>","<dt>Men and women, 2020</dt>")
rep('In its compound (approximate)','In the complex (approximate)')
rep('the church, its family and compound,','the church, its family and site,')
rep('a sourced directory with stated gaps · 22 December 2026','a sourced directory with stated gaps · 23 December 2026')
rep("offset:[t[4]=='left'?-10:10,0]","offset:t[4]=='top'?[0,-8]:[t[4]=='left'?-10:10,0]")
# findings + about
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
t=t[:a]+open('/tmp/dq/b/fa.js').read().strip()+'\n\n'+t[b:]
# generic words, app + ui only (not Leaflet)
pre,post=t[:t.index('<style')],t[t.index('<style'):]
for p,r_ in [(r'\bcommunities\b','zones'),(r'\bCommunities\b','Zones'),(r'\bcommunity\b','zone'),(r'\bCommunity\b','Zone'),(r'\bsectors\b','municipalities'),(r'\bSectors\b','Municipalities'),(r'\bsector\b','municipality'),(r'\bSector\b','Municipality')]:
    post=re.sub(p,r_,post)
t=pre+post
t=t.replace('const D=@@D@@','const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False))
t=t.replace('data-map="Dubai"','data-map="Doha"')
left=[m.start() for m in re.finditer(r'Dubai|Jebel|Oud Metha|2023',t)]
for k in left[:40]: print('LEFT',repr(t[max(0,k-80):k+60]))
os.makedirs(R+'doha/data',exist_ok=True)
open(R+'doha/index.html','w').write(t)
with open(R+'doha/data/doha_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','kind','meets_in','site','where','municipality','zone','languages','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],'church building' if c['ti']=='d' else 'congregation',c['host'],c['site'],c['a'],c['b'],c['nt'],'; '.join(c['lt']),c['p'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:c[k] for k in ('id','n','fm','t','site','host','p','w')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'doha/data/doha_churches.geojson','w'),ensure_ascii=False)
with open(R+'doha/data/qatar_zones.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['zone_number','zone','zone_full_name','zone_ar','municipality','residents_2010','residents_2015','residents_2020','men_2020','women_2020','area_km2','residents_per_km2','men_per_100_women','change_2015_2020_pct','change_2010_2020_pct','road_km_religious_complex','straight_km_religious_complex','km_nearest_metro_station','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['code'],p['n'],p['full'],p['ar'],p['b'],p['p10'],p['p15'],p['p20'],p['mn'],p['wn'],p['km2'],m['dens'][0],m['men'][0],m['chg15'][0],m['chg20'][0],m['road'][0],m['line'][0],m['metro'][0],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(t),N,NB,NH,NZ,NRES,TOT)
