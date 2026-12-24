# Tunis page from the live Algiers page (Doha/Algiers template with phone and parity fixes). Every replacement must match exactly.
import json,re,os,csv
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/tun/work/D.json'))
t=open(R+'algiers/index.html').read()
N=len(D['cong']);NZ=len(D['nta']['features']);NM=len(D['boro'])
TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
def rep(a,b,n=1):
    global t
    c=t.count(a);assert c==n,(c,a[:120]);t=t.replace(a,b)
def sub(p,b,flags=re.S,n=1):
    global t
    t2,c=re.subn(p,b.replace('\\','\\\\'),t,flags=flags);assert c==n,(c,p[:80]);t=t2
desc=f"Free map of the {N} officially open church buildings in Grand Tunis (Catholic, Anglican, Reformed, Orthodox) with {NZ} areas coloured by residents, growth, wealth and road distance to the nearest church."
# head: swap the JSON-LD and metas
i=t.index('<script type="application/ld+json">');j=t.index('</script>',i)
ld=json.loads(t[i+len('<script type="application/ld+json">'):j])
s=json.dumps(ld,ensure_ascii=False)
s=s.replace('algiers_communes.csv','tunis_areas.csv').replace('algiers','tunis').replace('Algiers Churches and Algiers Data','Tunis Churches and Tunis Data').replace('Map of Algiers churches and communes','Map of Tunis churches and areas').replace('Wilaya of Algiers, Algeria','Grand Tunis (governorates of Tunis, Ariana, Ben Arous and La Manouba), Tunisia')
ld=json.loads(s)
for g in ld['@graph']:
    if g.get('@type')=='Dataset': g['description']=desc
    if 'keywords' in g: g['keywords']=[k.replace('Algiers','Tunis').replace('Algeria','Tunisia') for k in g['keywords']]
print('ld leftover',[k for k in json.dumps(ld) if False])
t=t[:i]+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+t[j:]
sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">')
sub(r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{desc}">')
rep('https://churchmaps.org/algiers/"','https://churchmaps.org/tunis/"',t.count('https://churchmaps.org/algiers/"'))
rep('previews/algiers.png','previews/tunis.png',t.count('previews/algiers.png'))
sub(r'<title>[^<]*</title>',f'<title>Tunis church map: open churches and {NZ} areas | Church Maps</title>')
rep('<meta property="og:title" content="Map of Algiers churches and communes">','<meta property="og:title" content="Map of Tunis churches and areas">')
sub(r'<noscript><div style.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Tunis Churches and Tunis Data</h1><p>A free, open map of the {N} church buildings in Grand Tunis that are officially recognised, publicly listed and open: the Catholic cathedral of St Vincent de Paul, St Joan of Arc, St Augustine and St Fidelis in La Goulette and the parish of St Cyprian in La Marsa, St George's Anglican Church, the Reformed Church of Tunisia, and the Greek Orthodox and Russian Orthodox churches, each checked by hand. Colours show {NZ} areas (imadas) of the governorates of Tunis, Ariana, Ben Arous and La Manouba ({TOT:,} residents, WorldPop 2025 estimate) by residents, growth, household wealth and road distance to the nearest church. Former churches now used for other purposes and private gatherings are never shown.</p><p>The interactive map needs JavaScript. Data: <a href="/tunis/data/tunis_churches.csv">tunis_churches.csv</a> · <a href="/tunis/data/tunis_churches.geojson">tunis_churches.geojson</a> · <a href="/tunis/data/tunis_areas.csv">tunis_areas.csv</a></p><p>Also: <a href="/algiers/">Algiers church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
rep('Algiers Churches and <em>Algiers Data</em>','Tunis Churches and <em>Tunis Data</em>')
sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>Only officially open churches.</b> This map shows the <span id="ntot"></span> church buildings in Grand Tunis that are officially recognised, publicly listed and open<span id="nd" hidden></span><span id="ns" hidden></span>: six in central Tunis, one in La Goulette and one in La Marsa. Former churches now used for other purposes and private gatherings are never shown. There are no religion figures for the areas.</div>')
rep('<h2>Algiers data: colour the communes</h2>','<h2>Tunis data: colour the areas</h2>')
rep('Colour the 57 communes by',f'Colour the {NZ} areas by')
rep('<option value="nta">57 communes</option><option value="bor">13 daïras (residents-weighted)</option>',f'<option value="nta">{NZ} areas (imadas)</option><option value="bor">{NM} delegations (residents-weighted)</option>')
rep('Algeria publishes no figures on religion, so the London','Tunisia publishes no figures on religion, so the London')
rep('<input type="checkbox" id="xsub"> Metro, tram and railway lines','<input type="checkbox" id="xsub"> Light rail and railway lines')
rep('<option value="ada">Metro stations only</option>','<option value="ada">Light rail stations only</option>')
sub(r'<div class="hint">Point at a station for its name\. Algiers Metro.*?</div>','<div class="hint">Point at a station for its name. Tunis light rail (Métro léger), SNCFT suburban lines and the TGM, and their stations: OpenStreetMap.</div>')
rep('aria-label="Map of Algiers communes and churches"','aria-label="Map of Tunis areas and churches"')
# ---- app
i=t.index('const MEAS={');j=t.index('const PCT=',i)
t=t[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Distance gap (0–100): residents far from a church','','Two parts, each ranked 0–100 across the areas with residents, then averaged: residents, and road distance to the nearest church shown. Higher = more people living further away. Tap an area for its rank range','Churches and access'],
 road:['Road distance to the nearest church shown, km','km','From every 100 m population cell to the nearest of the churches on this map, along the OpenStreetMap road network (one-way streets respected), averaged over the area\'s residents','Churches and access'],
 chg20:['Residents more than 3 km by road from a church shown, %','%','Share of the area\'s residents (WorldPop 100 m cells) whose road distance to the nearest church on this map is more than 3 km','Churches and access'],
 line:['Straight-line distance to the nearest church shown, km','km','As the crow flies, from every 100 m population cell, averaged over the area\'s residents','Churches and access'],
 metro:['Distance to the nearest light rail or train station, km','km','Straight line from every 100 m population cell to the nearest Tunis light rail (Métro léger), SNCFT or TGM station (OpenStreetMap), averaged over the area\'s residents','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by area. The 2024 census has not been published by imada','People'],
 dens:['Residents per km²','','WorldPop 2025 residents divided by the land area, including farmland, hills and the airport','People'],
 chg15:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 men:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the area\'s residents. Relative to the rest of Tunisia','Housing and need']};
"""+t[j:]
rep("const SGB=[[36.60,2.82],[36.83,3.38]];","const SGB=[[36.62,9.85],[36.95,10.42]];")
rep("maxBounds:[[36.2,2.4],[37.2,3.9]]","maxBounds:[[36.1,9.2],[37.4,10.9]]")
rep("map.attributionControl.addAttribution('Data: WorldPop · Meta RWI (CC BY-NC) · Wikipedia, GCatholic, ICS · © OpenStreetMap contributors (ODbL)')","map.attributionControl.addAttribution('Data: WorldPop · Meta RWI (CC BY-NC) · Archdiocese of Tunis, Wikipedia, Wikidata · © OpenStreetMap contributors (ODbL)')")
rep("fitBounds(SMALL?[[36.66,2.92],[36.82,3.30]]:SGB,","fitBounds(SMALL?[[36.72,10.05],[36.90,10.36]]:SGB,")
rep("g.fillText('Algiers Churches and Algiers Data',","g.fillText('Tunis Churches and Tunis Data',")
rep("encodeURIComponent('Algiers')","encodeURIComponent('Tunis')")
rep("' in the middle Algiers commune'","' in the middle Tunis area'")
rep("<div class=\"tag\">Commune '+n.code+' · daïra of '+esc(n.b)+'</div>","<div class=\"tag\">Area '+n.code+' · '+esc(n.b)+' delegation, '+esc(n.gv)+'</div>")
rep("No figures on religion are published for Algeria\\u2019s communes","No figures on religion are published for Tunisia\\u2019s imadas")
rep("' Algiers churches with a source'","' Tunis churches with a source'")
rep("a.download='algiers_churches.csv'","a.download='tunis_churches.csv'") if "a.download='algiers_churches.csv'" in t else None
rep("$('#xst').options[1].textContent='All '+LY.st.length+' stations (Metro, tram, railway)';$('#xst').options[2].textContent='Metro stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[1].textContent='All '+LY.st.length+' stations (light rail, railway)';$('#xst').options[2].textContent='Light rail stations only ('+LY.st.filter(s=>s[4]).length+')';")
if "Metro or tram station" in t: rep("Metro or tram station","Light rail or train station")
# words outside the head
pre,post=t[:t.index('<style')],t[t.index('<style'):]
for p,r_ in [(r'\bcommunes\b','areas'),(r'\bCommunes\b','Areas'),(r'\bcommune\b','area'),(r'\bCommune\b','Area'),(r'\bdaïras\b','delegations'),(r'\bDaïras\b','Delegations'),(r'\bdaïra\b','delegation'),(r'\bDaïra\b','Delegation')]:
    post=re.sub(p,r_,post)
t=pre+post
t=t.replace("'+esc(c.b)+' delegation'","'+esc(c.b)+' delegation'")
a=t.index('function findings(){');b=t.index("/* ---------- views, panels, controls */",a)
t=t[:a]+open('/tmp/tun/build/fa_tn.js').read().strip()+'\n\n'+t[b:]
i=t.index('\nconst D=')+len('\nconst D=');j=t.index(';\n',i)
t=t[:i]+json.dumps(D,separators=(',',':'),ensure_ascii=False)+t[j:]
t=t.replace('data-map="Algiers"','data-map="Tunis"')
for w_ in ['Algiers','Algeria','wilaya','Sacred','Bologhine','SNTF','GCatholic','ICS','Metro ','2008','57 ']:
    for m in re.finditer(w_,t):
        k=m.start();ctx=t[max(0,k-90):k+50]
        if 'href="/algiers/"' in ctx or 'Algiers, Dubai and Doha' in ctx or 'const D=' in t[max(0,k-2000000):k][-20:]: continue
        print('LEFT',w_,repr(ctx))
os.makedirs(R+'tunis/data',exist_ok=True)
open(R+'tunis/index.html','w').write(t)
with open(R+'tunis/data/tunis_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','delegation','area','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['nt'],'church building (OpenStreetMap)',c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'tradition':c['t'],'area':c['nt'],'delegation':c['b'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'tunis/data/tunis_churches.geojson','w'),ensure_ascii=False)
with open(R+'tunis/data/tunis_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_code','area','area_ar','delegation','governorate','area_km2','residents_2020_est','residents_2025_est','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','road_km_nearest_church','straight_km_nearest_church','pct_residents_over_3km_road','km_nearest_rail_station','nearest_church','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['code'],p['n'],p['ar'],p['b'],p['gv'],p['km2'],p['p20'],p['p25'],m['dens'][0],m['chg15'][0],m['men'][0],m['road'][0],m['line'][0],m['chg20'][0],m['metro'][0],p['site'],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(t),N,NZ,NM,TOT)
