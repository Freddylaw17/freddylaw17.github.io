# Build yangon/index.html from the Karachi page (same London-style template), with Yangon text, data and layers.
# English only. No Church Presence Gap Index. Run from the repo root: python3 /tmp/ygn/build/yg_page.py
import json,sys,re,os,csv
src=open('karachi/index.html').read()
D=json.load(open('/tmp/ygn/work/D.json'))
N=len(D['cong']);NO=sum(1 for c in D['cong'] if c['ti']=='o');NS=N-NO
NA=len(D['nta']['features']);NB=len(D['boro']);POP=sum(f['properties']['m']['pop'][0] for f in D['nta']['features'])
VER='1.0';ISO='2026-12-23'
i=src.index('\nconst D=');j=src.index(';\n',i);k=src.index('</script>',j)
app=src[j+2:k]
li=src.index('<script>/* @preserve');lj=src.index('</script>',li)+9
leaflet=src[li:lj]
b0=src.index('<body');style=src[src.index('<style'):b0];body=src[b0:li]
def rep(s,old,new,cnt=1):
    n=s.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:140]))
    return s.replace(old,new)
def cut(s,a,b,new):
    x=s.index(a);y=s.index(b,x)+len(b)
    return s[:x]+new+s[y:]
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Yangon Churches and Yangon Data</h1><p>A free, open map of {N} churches of established denominations in Yangon with a public source, each checked by hand: Baptist, Catholic, Anglican, Methodist, Pentecostal, Presbyterian, Lutheran and Seventh-day Adventist churches from OpenStreetMap ({NS}) and Overture Maps open places ({NO}). It covers the 33 townships of Yangon City in {NA} wards and township remainders. Area colours show estimated residents in 2023, density, growth and walking access to churches.</p><p>It is a sourced directory with large stated gaps, not a census: many of the city\u2019s churches are not listed yet. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/bangkok/">Bangkok church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'Karachi Churches and <em>Karachi Data</em>','Yangon Churches and <em>Yangon Data</em>')
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches of established denominations are shown: <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>, each checked by hand. Many churches are not listed yet. Only churches that already appear publicly on open maps are shown; homes, house churches and independent gatherings are never shown. Few dots in a ward means "not collected", not "no church".</div>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, ward and township. The source is on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<option value="nta">184 union councils</option><option value="bor">19 towns and cantonments (residents-weighted)</option>',f'<option value="nta">{NA} wards</option><option value="bor">{NB} townships (residents-weighted)</option>')
body=rep(body,'aria-label="Map of Karachi union councils and churches"','aria-label="Map of Yangon wards and churches"')
body=body.replace('Karachi\u2019s list','Yangon\u2019s list').replace('Karachi','Yangon')
for o_,n_ in [('Union councils','Wards'),('union councils','wards'),('Union council','Ward'),('union council','ward'),('Towns','Townships'),('towns','townships'),('Town','Township'),(' town',' township')]:
    body=body.replace(o_,n_)
body=re.sub(r'([Tt])own(ship)+',r'\1ownship',body)
bad=[(m.group(0),body[max(0,m.start()-60):m.start()+40]) for m in re.finditer(r'Karachi|[Uu]nion|cantonment|Urdu|Pakistan|wealth|[Tt]ownshipship',body)]
assert not bad,bad
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, from WorldPop 100 m cells. The list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the ward, 2023 residents. Mostly shows how well an area is listed','Churches and access'],
 pop:['Residents, 2023 (projection)','','Department of Population 2023 township projection from the 2014 census (OCHA COD-PS), shared out by WorldPop 2025 100 m estimates','People'],
 dens:['Residents per square kilometre (2023 projection)','','Residents divided by the area of the ward','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025 (a model, not a count)','People']};
"""
a=a[:x]+MEAS+a[y:]
a=rep(a,"[[24.80,66.92],[25.06,67.25]]","[[16.76,96.08],[16.95,96.22]]")
a=rep(a,"[[24.45,66.4],[25.5,67.9]]","[[16.55,95.85],[17.25,96.5]]")
x=a.index("map.attributionControl.addAttribution(");y=a.index(");",x)+2
a=a[:x]+"map.attributionControl.addAttribution('WorldPop · DoP/OCHA COD-PS · MIMU/OCHA townships (CC BY-IGO) · Overture Maps · © OpenStreetMap contributors');"+a[y:]
a=a.replace("(ks||['rwi','grow','beyond','dist'])","(ks||['dens','grow','beyond','dist'])").replace("ntaRows(n,['dens','grow','rwi','dist'])","ntaRows(n,['dens','grow','dist'])")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/ygn/build/site_text.js').read()+a[z:]
a=rep(a,'<span lang="ur" dir="rtl" style="font-weight:600">','<span lang="my" style="font-weight:600">')
a=rep(a,"<div class=\"tag\">Union council · '+esc(n.b)+'</div>","<div class=\"tag\">Ward · '+esc(n.b)+' township'+(n.na?' · <span lang=\"my\">'+esc(n.na)+'</span>':'')+'</div>")
x=a.index("'<div class=\"ednote\">Residents and growth are WorldPop estimates");y=a.index("</div>'",x)+7
a=a[:x]+"'<div class=\"ednote\">Residents are the Department of Population\u2019s 2023 township projection (from the 2014 census) shared out by WorldPop; growth is a WorldPop model. Ward boundaries are those mapped on OpenStreetMap, not official ones. Religion is not published below the township.</div>'"+a[y:]
a=a.replace("'name_urdu'","'name_burmese'").replace("'union_council'","'ward'").replace("'town'","'township'")
a=a.replace("karachi_church","yangon_church").replace("churchmaps.org/karachi","churchmaps.org/yangon")
a=a.replace("Karachi Churches and Karachi Data","Yangon Churches and Yangon Data").replace("encodeURIComponent('Karachi')","encodeURIComponent('Yangon')")
a=a.replace('Karachi\u2019s','Yangon\u2019s').replace('Karachi','Yangon')
for o_,n_ in [('Union councils','Wards'),('union councils','wards'),('Union council','Ward'),('union council','ward'),("'Towns: '","'Townships: '"),("'Town'","'Township'"),(" towns</button>"," townships</button>"),('Town figures','Township figures'),('their union','their ward')]:
    a=a.replace(o_,n_)
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Karachi|[Uu]nion|cantonment|Urdu|Pakistan|rwi|Wealth|Alhasan|Church of Pakistan",a)]
for l in left: print('LEFT',l)
desc=f"Free map of {N} churches of established denominations in Yangon, each checked by hand: Baptist, Catholic, Anglican, Methodist, Pentecostal, Presbyterian, Lutheran and Adventist churches from OpenStreetMap and Overture Maps, across {NA} wards of the 33 townships of Yangon City, with 2023 population projections, density, growth and walking access. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/yangon/","url":"https://churchmaps.org/yangon/","name":f"Map of {N} Yangon churches, by ward","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/yangon/#dataset","name":"Yangon Churches and Yangon Data","url":"https://churchmaps.org/yangon/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Yangon City (33 townships), Myanmar"},"temporalCoverage":"2014/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/yangon/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Yangon church map: {N} churches by ward | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Yangon churches, by ward">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/yangon/"><meta property="og:image" content="https://churchmaps.org/previews/yangon.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld)}</script>
'''
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Yangon"></script>\n</body>\n</html>\n'
os.makedirs('yangon/data',exist_ok=True)
open('yangon/index.html','w').write(page);print('written',len(page),N,NA,NB,POP)
PL={'building':'church building or point (OpenStreetMap)','listed':'point in Overture Maps places','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap'}
with open('yangon/data/yangon_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_burmese','family','denomination','source','township','ward','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c['fm'],c['dn'],SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_my':c.get('nl',''),'family':c['fm'],'denomination':c['dn'],'township':c['b'],'ward':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open('yangon/data/yangon_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','ch','ppc','beyond','dist']
with open('yangon/data/yangon_wards.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','ward','ward_burmese','township','district','area_km2','residents_2023_proj','residents_per_km2','growth_2020_2025_pct_worldpop','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p['na'],p['b'],p['r'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
