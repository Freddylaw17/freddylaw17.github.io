import json,os,csv,sys,re
R='/home/user/site/'
D=json.load(open('/tmp/rx/D.json'))
head0=open('/tmp/rxb/dubai_head.html').read();body0=open('/tmp/rxb/dubai_body.html').read()
style=head0[head0.index('<style'):]  # style + gtag
j=body0.index('<script');ui=body0[:j];leaflet=body0[j:]
app=open('/tmp/rx/app.js').read()
NT=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res'])
NC=len(D['cong'])
desc=f"Free map of Riyadh's {NT} districts with residents, density, Metro access and road distance to the nearest public church. Saudi Arabia has no public church building; the nearest are in Bahrain, Qatar and Kuwait. Census-based, sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/riyadh/","url":"https://churchmaps.org/riyadh/","name":"Map of Riyadh districts and the nearest public churches","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/riyadh/#dataset","name":"Riyadh Data and the Nearest Churches","url":"https://churchmaps.org/riyadh/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Riyadh, Saudi Arabia"},"temporalCoverage":"2022/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/riyadh/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Riyadh and the nearest churches abroad: districts, residents and distance | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Riyadh districts and the nearest public churches">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/riyadh/"><meta property="og:image" content="https://churchmaps.org/previews/riyadh.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:90]);return s.replace(a,b)
u=ui
u=re.sub(r'<noscript>.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Riyadh Data and the Nearest Churches</h1><p>A free, open map of Riyadh, the capital of Saudi Arabia, where there is no public church building. It shows the city's {NT} districts by estimated residents (2022 census total of 6,924,566, shared out by a population grid), density, Riyadh Metro access and road distance to the nearest public church, Sacred Heart Church in Manama, Bahrain, about 400 to 515 km away by road over the King Fahd Causeway. It lists {NC} public churches in Bahrain, Qatar and Kuwait and never shows private gatherings.</p><p>The interactive map needs JavaScript.</p><p>Also: <a href="/dubai/">Dubai church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''',u,flags=re.S)
u=rep(u,'Dubai Churches and <em>Dubai Data</em>','Riyadh Data and <em>the Nearest Churches</em>')
u=rep(u,'a sourced directory with stated gaps · 22 December 2026','census-based, with stated gaps · 23 December 2026')
u=re.sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>No public church in Riyadh.</b> Saudi Arabia has no church building, so this map counts none in the city. It shows where Riyadh\'s people live and how far they are from the <span id="ntot"></span> nearest public churches, in Bahrain, Qatar and Kuwait. Private gatherings are never shown.</div>',u,count=1,flags=re.S)
u=rep(u,'<button class="uxtab" data-p="c" aria-pressed="true">Churches</button>','<button class="uxtab" data-p="c" aria-pressed="true">Churches abroad</button>')
# filters: family + country only
u=re.sub(r'<div class="fgrid" style="grid-template-columns:1fr 1fr">.*?</div>\s*</div>\s*</div>\s*<div class="findbox">',
 '<div class="fgrid" style="grid-template-columns:1fr 1fr"><div><label class="lbl" for="fd">Family</label><select id="fd"></select></div><div><label class="lbl" for="fb">Country</label><select id="fb"></select></div></div><select id="ft" hidden aria-hidden="true"><option value=""></option></select><select id="fl" hidden aria-hidden="true"></select><select id="fp" hidden aria-hidden="true"><option value=""></option></select>\n        <p class="hint">Saudi Arabia has no public church building. These are the nearest public churches outside the country, about 400 to 550 km from Riyadh. <button type="button" class="xbtn" id="babroad2">Show them on the map</button></p>\n      </div>\n      <div class="findbox">',u,count=1,flags=re.S)
u=rep(u,'placeholder="Church, tradition or place"','placeholder="Church, tradition or country"')
u=re.sub(r'<select id="sort".*?</select>','<select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="km">Sort: distance</option><option value="b">Sort: country</option><option value="g">Sort: family</option></select>',u,count=1,flags=re.S)
u=re.sub(r'<span class="listkey">.*?</span>','<span class="listkey">On each row: the church, its family and town, and its straight-line distance from the middle of Riyadh\'s residents.</span>',u,count=1,flags=re.S)
u=rep(u,'<h2>Dubai data: colour the communities</h2>','<h2>Riyadh data: colour the districts</h2>')
u=rep(u,'Colour the 191 residential communities by',f'Colour the {NRES} districts with residents by')
u=rep(u,'Outlines the communities in the highest quarter','Outlines the districts in the highest quarter')
u=rep(u,'<option value="nta">222 communities</option><option value="bor">9 sectors (residents-weighted)</option>',f'<option value="nta">{NT} districts</option><option value="bor">5 sectors (residents-weighted)</option>')
u=re.sub(r'<div class="fld"><label class="lbl" for="wpts">.*?</div>\s*<div class="fld"><label class="lbl" for="wdot">.*?</div>','<select id="wpts" hidden aria-hidden="true"><option value="auto"></option><option value="all"></option><option value="none"></option></select><select id="wdot" hidden aria-hidden="true"><option value="auto"></option><option value="colour"></option><option value="dark"></option></select>',u,count=1,flags=re.S)
u=re.sub(r'<label class="chk"><input type="checkbox" id="wcc">.*?<a href="#" data-go="about">How the data is built</a></div>',
 '<input type="checkbox" id="wcc" hidden><div class="hint">Point at a district to see its name. Tap it for its numbers. Riyadh has no church and no district figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here. <a href="#" data-go="about">How the data is built</a></div>',u,count=1,flags=re.S)
u=rep(u,'<label class="chk"><input type="checkbox" id="xlab" checked> Sector names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> Sector names (when zoomed in)</label>')
u=rep(u,'Fade communities with few or no residents','Fade districts with few or no residents')
u=rep(u,'<label class="chk"><input type="checkbox" id="xsub"> Metro and tram lines</label>','<label class="chk"><input type="checkbox" id="xsub"> Riyadh Metro lines</label>')
u=re.sub(r'(<option value="ada">Open Metro stations only</option></select></div>\s*)<div class="hint">.*?</div>',r'\1<div class="hint">Point at a station for its name. Lines and stations: OpenStreetMap. All six Riyadh Metro lines have been open since January 2025.</div>',u,count=1,flags=re.S)
u=rep(u,'aria-label="Map of Dubai communities and churches"','aria-label="Map of Riyadh districts"')
u=rep(u,'<div class="zoomhint" id="zoomhint" hidden>Zoom in to see church points <button id="shownow">Show them now</button></div>','<div class="zoomhint" id="zoomhint" hidden><button id="shownow">Show churches</button></div>')
u=rep(u,'<button class="pill" id="bpts"></button>','<button class="pill" id="babroad">Churches abroad</button><button class="pill" id="bpts" hidden></button>')
u=rep(u,'aria-label="Details of the selected church or community"','aria-label="Details of the selected church or district"')
u=rep(u,'Search and filters from the map apply here too. Tap a column heading to sort, or a row to open the church.','There is no public church in Riyadh. This table lists the nearest public churches outside Saudi Arabia. Tap a column heading to sort, or a row to open the church.')
app2=app.replace("$('#babroad').onclick=abroad;","$('#babroad').onclick=abroad;$('#babroad2').onclick=()=>{if(SMALL)$('#app').classList.add('noside');abroad()};")
app2=app2.replace("function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm)","function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='km'?a.km-b.km:k=='g'?a.fm.localeCompare(b.fm)")
app2=app2.replace("$('#fb').innerHTML='<option value=\"\">Any</option>'+BORO.map(b=>'<option>'+b+'</option>').join('');","const CTRY=[...new Set(D.cong.map(c=>c.b))];$('#fb').innerHTML='<option value=\"\">Any</option>'+CTRY.map(b=>'<option>'+b+'</option>').join('');",1)
app2=app2.replace("if(BORO.includes(p.get('b')))S.bor=p.get('b');","if(CTRY.includes(p.get('b')))S.bor=p.get('b');",1)
assert 'CTRY.includes' in app2 and 'CTRY.map' in app2
assert app2.count('babroad2')==1 and 'k==\'km\'' in app2
D2=dict(D);D2.pop('kontur_raw',None)
page=head+style+u+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D2,separators=(',',':'),ensure_ascii=False)+';\n'+app2.lstrip(';\n')+'\n</script>\n<script src="../vendor/track.js" data-map="Riyadh"></script>\n</body>\n</html>\n'
os.makedirs(R+'riyadh/data',exist_ok=True)
open(R+'riyadh/index.html','w').write(page)
with open(R+'riyadh/data/riyadh_nearest_churches_abroad.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','country','where','straight_km_from_riyadh','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['a'],c['km'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:c[k] for k in ('id','n','fm','t','b','a','km','w')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'riyadh/data/riyadh_nearest_churches_abroad.geojson','w'),ensure_ascii=False)
with open(R+'riyadh/data/riyadh_districts.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['district_id','district','district_ar','sector','residents_estimate','area_km2','residents_per_km2','road_km_nearest_public_church','nearest_public_church_by_road','straight_km_nearest_public_church','km_nearest_metro_station','pct_residents_within_1km_metro','origin_lat','origin_lon'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m']
        w.writerow([p['code'],p['n'],p['ar'],p['b'],m['pop'][0],p['km2'],m['dens'][0],m['road'][0],p['site'],m['line'][0],m['metro'][0],m['met1'][0],p['pc'][0],p['pc'][1]])
print('page bytes',len(page))
