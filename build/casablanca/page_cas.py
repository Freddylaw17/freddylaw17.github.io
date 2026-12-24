# Casablanca page from the live Algiers page (Doha/Dubai template with phone + parity fixes). Each replacement must match the stated count.
import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/cas/work/D.json'))
t=open(R+'algiers/index.html').read()
N=len(D['cong']);NZ=len(D['nta']['features']);NM=len(D['boro'])
TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
def rep(a,b,n=1):
    global t
    c=t.count(a);assert c==n,(c,a[:120]);t=t.replace(a,b)
def sub(p,b,flags=re.S):
    global t
    t2,c=re.subn(p,b.replace('\\','\\\\'),t,count=1,flags=flags);assert c==1,p[:80];t=t2
desc=f"Free map of the {N} officially recognised church buildings in Greater Casablanca: Catholic, Anglican, Protestant and Orthodox, with {NZ} areas coloured by residents, growth, wealth and road distance."
desc_og=f"Free map of the {N} officially recognised church buildings in Greater Casablanca, Catholic, Anglican, Protestant (EEAM) and Orthodox, with the {NZ} arrondissements and communes coloured by 2024 census residents, growth, wealth and road distance to the nearest church. Sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/casablanca/","url":"https://churchmaps.org/casablanca/","name":"Map of Casablanca churches and areas","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/casablanca/#dataset","name":"Casablanca Churches and Casablanca Data","url":"https://churchmaps.org/casablanca/","description":desc_og,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Greater Casablanca (Casablanca, Mohammédia, Nouaceur, Médiouna), Morocco"},"temporalCoverage":"2014/2026",
  "distribution":[{"@type":"DataDownload","name":"casablanca_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/casablanca/data/casablanca_churches.csv"},{"@type":"DataDownload","name":"casablanca_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/casablanca/data/casablanca_churches.geojson"},{"@type":"DataDownload","name":"casablanca_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/casablanca/data/casablanca_areas.csv"}]}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/casablanca/">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/casablanca/"><link rel="alternate" hreflang="fr" href="https://churchmaps.org/casablanca/fr/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/casablanca/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Casablanca church map: recognised churches and 33 areas | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of Casablanca churches and areas">
<meta property="og:description" content="{desc_og}">
<meta property="og:url" content="https://churchmaps.org/casablanca/"><meta property="og:image" content="https://churchmaps.org/previews/casablanca.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
t=head+t[t.index('<style'):]
sub(r'<noscript><div style.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Casablanca Churches and Casablanca Data</h1><p>A free, open map of the {N} church buildings in Greater Casablanca that are officially recognised, publicly listed and open: six Catholic churches of the Archdiocese of Rabat (Notre-Dame de Lourdes, Saint-François, Anfa Maârif, Carmel Saint-Joseph, Notre-Dame de Guadalupe and Saint-Jacques in Mohammédia), the Anglican church of St John the Evangelist, the temple of the Evangelical Church in Morocco (EEAM), and the Russian and Greek Orthodox churches. Colours show the {NZ} arrondissements and communes of Casablanca, Mohammédia, Nouaceur and Médiouna ({TOT:,} residents, 2024 census) by residents, growth, household wealth and road distance to the nearest church. Private gatherings are never shown.</p><p>The interactive map needs JavaScript. Data: <a href="/casablanca/data/casablanca_churches.csv">casablanca_churches.csv</a> · <a href="/casablanca/data/casablanca_churches.geojson">casablanca_churches.geojson</a> · <a href="/casablanca/data/casablanca_areas.csv">casablanca_areas.csv</a></p><p>Also: <a href="/casablanca/fr/">Carte en français</a> · <a href="/algiers/">Algiers church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
rep('Algiers Churches and <em>Algiers Data</em>','Casablanca Churches and <em>Casablanca Data</em>')
sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>Only officially recognised churches.</b> This map shows the <span id="ntot"></span> church buildings in Greater Casablanca that are officially recognised, publicly listed and open<span id="nd" hidden></span><span id="ns" hidden></span>: Catholic, Anglican, Protestant (EEAM) and Orthodox, serving mainly foreign residents. Nine are in central and western Casablanca and one in Mohammédia. Former churches now used for other purposes and private gatherings are never shown. There are no religion figures for the areas.</div>')
rep('<label class="lbl" for="fb">Daïra</label>','<label class="lbl" for="fb">District</label>')
rep('<option value="b">Sort: daïra</option><option value="nt">Sort: commune</option>','<option value="b">Sort: district</option><option value="nt">Sort: area</option>')
rep('the church, its family and commune.','the church, its family and area.')
rep('<h2>Algiers data: colour the communes</h2>','<h2>Casablanca data: colour the areas</h2>')
rep('Colour the 57 communes by',f'Colour the {NZ} areas by')
rep('<option value="nta">57 communes</option><option value="bor">13 daïras (residents-weighted)</option>',f'<option value="nta">{NZ} areas</option><option value="bor">{NM} districts (residents-weighted)</option>')
rep('Algeria publishes no figures on religion, so the London Church Presence Gap Index cannot be built here;','Morocco publishes no figures on religion, so the London Church Presence Gap Index cannot be built here;')
rep('<input type="checkbox" id="xsub"> Metro, tram and railway lines','<input type="checkbox" id="xsub"> Tram and railway lines')
rep('<option value="ada">Metro stations only</option>','<option value="ada">Tram stops only</option>')
rep('Algiers Metro, tramway and SNTF railway lines and stations: OpenStreetMap.','Casablanca tramway, ONCF and Al Bidaoui railway lines and stations: OpenStreetMap.')
rep('aria-label="Map of Algiers communes and churches"','aria-label="Map of Casablanca areas and churches"')
# MEAS
rep("Two parts, each ranked 0–100 across the 57 communes,",f"Two parts, each ranked 0–100 across the {NZ} areas,")
rep(" metro:['Distance to the nearest Metro station or tram stop, km','km','Straight line from every 100 m population cell to the nearest Algiers Metro station or tram stop (OpenStreetMap), averaged over the commune\\'s residents','Churches and access'],",
    " metro:['Distance to the nearest tram stop, km','km','Straight line from every 100 m population cell to the nearest Casablanca tram stop (OpenStreetMap), averaged over the area\\'s residents','Churches and access'],")
sub(r" pop:\['Residents, 2025 \(estimate\)'.*?'People'\],"," pop:['Residents, 2024 census','','Legal population of the 2024 census (RGPH 2024, Haut-Commissariat au Plan)','People'],")
sub(r" dens:\['Residents per km²'.*?'People'\],"," dens:['Residents per km²','','2024 census residents divided by the area, including farmland, forest, port and the airport','People'],")
sub(r" chg15:\['Population growth 2020–2025, %'.*?'People'\],"," chg15:['Population growth 2014–2024, %','%','Change in the census population, 2014 to 2024 (HCP)','People'],")
rep("Relative to the rest of Algeria","Relative to the rest of Morocco")
rep("residents (WorldPop 100 m cells) whose road distance","residents (100 m population cells, scaled to the 2024 census) whose road distance")
rep("SGB=[[36.60,2.82],[36.83,3.38]];","SGB=[[33.27,-7.88],[33.74,-7.28]];")
sub(r"maxBounds:\[\[36\.2,2\.4\],\[37\.2,3\.9\]\]","maxBounds:[[32.9,-8.4],[34.1,-6.8]]")
sub(r"map\.attributionControl\.addAttribution\('Data: [^']*'\)","map.attributionControl.addAttribution('Data: HCP RGPH 2024 · WorldPop · Meta RWI (CC BY-NC) · Archdiocese of Rabat, GCatholic, Wikipedia · © OpenStreetMap contributors (ODbL)')")
rep("fitBounds(SMALL?[[36.66,2.92],[36.82,3.30]]:SGB,","fitBounds(SMALL?[[33.53,-7.70],[33.62,-7.57]]:SGB,")
rep("g.fillText('Algiers Churches and Algiers Data',","g.fillText('Casablanca Churches and Casablanca Data',")
rep("encodeURIComponent('Algiers')","encodeURIComponent('Casablanca')")
rep("' in the middle Algiers commune'","' in the middle Casablanca area'")
rep("<div class=\"tag\">Commune '+n.code+' · daïra of '+esc(n.b)+'</div>","<div class=\"tag\">'+(n.pref=='Casablanca'?(n.n.startsWith('Méchouar')?'Municipality':'Arrondissement'):'Commune')+' · '+esc(n.b)+' district</div>")
rep("(n.res?'<dl><dt>Residents, 2025 (estimate)</dt>","(n.res?'<dl><dt>Residents, 2024 census</dt>")
rep("<dt>Residents, 2020 (estimate)</dt><dd>'+Math.round(n.p20).toLocaleString()+'</dd>","<dt>Residents, 2014 and 2004 censuses</dt><dd>'+Math.round(n.p20).toLocaleString()+' · '+Math.round(n.p04).toLocaleString()+'</dd>")
rep("'<div class=\"ednote\">No figures on religion are published for Algeria\\u2019s communes, so none are shown or estimated. Residents are WorldPop model estimates; wealth is Meta\\u2019s Relative Wealth Index.</div>'","'<div class=\"ednote\">Morocco\\u2019s census does not ask about religion, so no religion figures are shown or estimated. Residents are the 2024 census; wealth is Meta\\u2019s Relative Wealth Index.</div>'")
rep("(fewer than 1,000 in 2025).","(fewer than 1,000 in 2024).")
rep("<dt>Commune</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b)+' daïra':'not placed')","<dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b)+' district':'not placed')")
rep("' Algiers churches with a source'","' Casablanca churches with a source'")
rep("a.download='algiers_churches.csv'","a.download='casablanca_churches.csv'") if "a.download='algiers_churches.csv'" in t else None
rep("$('#xst').options[1].textContent='All '+LY.st.length+' stations (Metro, tram, railway)';$('#xst').options[2].textContent='Metro stations only ('+LY.st.filter(s=>s[4]).length+')';",
    "$('#xst').options[1].textContent='All '+LY.st.length+' stops and stations (tram, railway)';$('#xst').options[2].textContent='Tram stops only ('+LY.st.filter(s=>s[4]).length+')';")
rep("Metro or tram station</span>","Tram stop or station</span>")
sub(r"const PLACED=\{building:'[^']*',","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',ov:'at GCatholic\\u2019s location code (no building outline on OpenStreetMap), so it may be off by a few doors.',")
rep('data-map="Algiers"','data-map="Casablanca"')
# generic words after the head
pre,post=t[:t.index('<style')],t[t.index('<style'):]
for p,r_ in [(r'\bcommunes\b','areas'),(r'\bCommunes\b','Areas'),(r'\bcommune\b','area'),(r'\bCommune\b','Area'),(r'daïras','districts'),(r'Daïras','Districts'),(r'daïra','district'),(r'Daïra','District')]:
    post=re.sub(p,r_,post)
t=pre+post
t=t.replace('Each dot is a area','Each dot is an area').replace('Tap a area','Tap an area')
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
t=t[:a]+open('/tmp/cas/build/fa_cas.js').read().strip()+'\n\n'+t[b:]
i=t.index('\nconst D=')+len('\nconst D=');j=t.index(';\n',i)
for c in D['cong']:
    if c['id']=='CAS02': c['p']='ov'
t=t[:i]+json.dumps(D,separators=(',',':'),ensure_ascii=False)+t[j:]
t=t.replace('algiers_communes.csv','casablanca_areas.csv')
# language switch (keeps map view: hash carries state)
sub(r'<button type="button" class="uxcopy" id="uxcopy">Copy link</button>','<a class="uxcopy" id="langsw" href="fr/" hreflang="fr" lang="fr" title="Version française" onclick="this.href=\'fr/\'+location.hash">Français</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>')
for w_ in ['Algiers','Algeria','wilaya','SNTF','Metro','2025 (estimate)','WorldPop 2025 residents','Sacred Heart','Holy Trinity','El Biar','Bologhine']:
    for m in re.finditer(w_,t):
        k=m.start();ctx=t[max(0,k-90):k+60]
        if 'href="/algiers/"' in ctx or 'Algiers, Dubai and Doha' in ctx or 'former Sacred Heart' in ctx: continue
        print('LEFT',w_,repr(ctx))
os.makedirs(R+'casablanca/data',exist_ok=True)
open(R+'casablanca/index.html','w').write(t)
with open(R+'casablanca/data/casablanca_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','district','area','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['nt'],'church building (OpenStreetMap)' if c['id']!='CAS02' else 'GCatholic location code',c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'tradition':c['t'],'area':c['nt'],'district':c['b'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'casablanca/data/casablanca_churches.geojson','w'),ensure_ascii=False)
with open(R+'casablanca/data/casablanca_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area','area_ar','kind','district','prefecture_or_province','area_km2','residents_2004_census','residents_2014_census','residents_2024_census','residents_per_km2','growth_2014_2024_pct','relative_wealth_index','road_km_nearest_church','straight_km_nearest_church','pct_residents_over_3km_road','km_nearest_tram_stop','nearest_church','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        kind='arrondissement' if p['pref']=='Casablanca' and not p['n'].startswith('Méchouar') else 'commune'
        w.writerow([p['n'],p['ar'],kind,p['b'],p['pref'],p['km2'],p['p04'],p['p20'],p['p25'],m['dens'][0],m['chg15'][0],m['men'][0],m['road'][0],m['line'][0],m['chg20'][0],m['metro'][0],p['site'],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(t),N,NZ,NM,TOT)
