# Hand-added repo entries for Niamey: home card (ranked by churches per 10,000), notes line, preview config, README, llms.txt map line, test + workflow.
import re,json
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/nia/work/D.json'));N=len(D['cong']);TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
rate=N/TOT*1e4;NC=sum(1 for c in D['cong'] if c['g']=='C')
t=open(R+'index.html').read()
if '/niamey/' not in t:
    card=f'''    <a class="card" href="/niamey/">
      <img src="previews/niamey.png" width="1200" height="630" alt="Map of Niamey: 160 quartiers and villages shaded by road distance to the nearest of {N} publicly listed churches">
      <div class="copy">
        <div class="city"><h2>Niamey</h2><span class="count">{N} churches</span></div>
        <p class="pop">{TOT:,} residents · WorldPop 2025 estimate</p>
        <div class="rate"><strong>{rate:.2f}</strong><span class="unit">churches per 10,000 residents<small lang="en">Based on {N} publicly listed churches, each checked by hand; many more meet in the city</small></span></div>
        <p class="desc">Explore 160 quartiers and villages of Niamey with Catholic parishes and Protestant churches, population, growth, household wealth and road distance to church.</p>
        <div class="action"><span class="go">Open Niamey map</span></div>
      </div>
    </a>
'''
    cards=list(re.finditer(r'    <a class="card" href="/[^"]+/">.*?</a>\n',t,re.S))
    for m in cards:
        v=float(re.search(r'<div class="rate"><strong>([^<]+)',m.group(0)).group(1))
        if v<rate: t=t[:m.start()]+card+t[m.start():];break
    li=f'      <li><a href="/niamey/">Niamey</a> counts {N} publicly listed church buildings in the Niamey Capital District, each checked by hand ({NC} Catholic parishes named by the Archdiocese of Niamey and {N-NC} Protestant and evangelical churches named on OpenStreetMap), against {TOT:,} residents, the WorldPop 2025 estimate; Niger\u2019s last census was in 2012. Most of the city\u2019s evangelical and Pentecostal churches are not on open maps, so the figure is far below the real number; private gatherings are never shown.</li>\n'
    i=t.index('      <li><a href="/algiers/">');j=t.index('\n',i)+1;t=t[:j]+li+t[j:]
    open(R+'index.html','w').write(t)
p=R+'tools/make_home_previews.js';t=open(p).read()
if 'niamey:' not in t:
    i=t.index(" algiers:{page:'algiers/'");t=t[:i]+" niamey:{page:'niamey/',name:'Niamey',areas:'160 quartiers and villages',legend:'Road distance to a church',dot:n=>n+' churches shown',dotR:5,attr:'WorldPop · Meta RWI · Archdiocese of Niamey · GCatholic · © OpenStreetMap contributors',resOnly:true},\n"+t[i:];open(p,'w').write(t)
p=R+'README.md';t=open(p).read()
if '`niamey/`' not in t:
    i=t.index('- Algiers: `algiers/`');j=t.index('\n',i)+1
    t=t[:j]+f'- Niamey: `niamey/` in this repository → https://churchmaps.org/niamey/ (English; French is the planned next step). Niamey Capital District, 5 arrondissements, 160 areas (35 OpenStreetMap quartier outlines + 125 Voronoi cells around OpenStreetMap place points, approximate), {TOT:,} residents (WorldPop 2025). {N} publicly listed churches, each checked by hand: {NC} Catholic parishes named on the Archdiocese of Niamey\'s website (placed from OpenStreetMap or decoded GCatholic map points; St Michael, St Joseph and St Monica approximate at their quartier) and {N-NC} Protestant/evangelical churches named on OpenStreetMap. Two-part distance gap (residents + road km), as Algiers/Dubai/Doha. Never shows private gatherings, clergy names or contacts. `tests/niamey_check.js` checks the list of churches (a new church needs a source check and an update there). Build scripts: project files niamey-church-map/.\n'+t[j:]
    open(p,'w').write(t)
p=R+'llms.txt';t=open(p).read()
if '- Niamey (Niger)' not in t:
    import collections
    fc=collections.Counter(c['fm'] for c in D['cong'])
    i=t.index('- Algiers (Algeria):');j=t.index('\n',i)+1
    t=t[:j]+'- Niamey (Niger): '+str(N)+' publicly listed church buildings, each checked by hand, as of 2026-12-23: '+', '.join(f'{k} {v}' for k,v in fc.most_common())+f'. The Catholic parishes are those named by the Archdiocese of Niamey; Protestant and evangelical churches are those named on OpenStreetMap, so most of the city\'s evangelical and Pentecostal churches are missing. {TOT:,} residents (WorldPop 2025), {rate:.2f} churches per 10,000 residents. Private gatherings are never shown. Map: https://churchmaps.org/niamey/\n'+t[j:]
    open(p,'w').write(t)
print(round(rate,3))
