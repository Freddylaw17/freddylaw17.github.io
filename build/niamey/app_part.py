# ---- app
between('const MEAS={','const PCT=',r"""const MEAS={none:['No colour (plain map)'],
 gap:['Distance gap (0–100): residents far from a church','','Two parts, each ranked 0–100 across the areas with residents, then averaged: residents, and road distance to the nearest church shown. Higher = more people living further away. Tap an area for its rank range','Churches and access'],
 road:['Road distance to the nearest church shown, km','km','From every 100 m population cell to the nearest of the churches on this map, along the OpenStreetMap road and track network (one-way streets respected), averaged over the area\'s residents','Churches and access'],
 chg20:['Residents more than 3 km by road from a church shown, %','%','Share of the area\'s residents (WorldPop 100 m cells) whose road distance to the nearest church on this map is more than 3 km','Churches and access'],
 line:['Straight-line distance to the nearest church shown, km','km','As the crow flies, from every 100 m population cell, averaged over the area\'s residents','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by area. Niger\'s last published census was in 2012','People'],
 dens:['Residents per km²','','WorldPop 2025 residents divided by the area, including fields, river and the airport','People'],
 chg15:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 men:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the area\'s residents. Relative to the rest of Niger','Housing and need']};
""")

rep("const PCT=new Set(['chg15','chg20'])","const PCT=new Set(['chg15'])")
rep("k=='men'?Math.round(v).toLocaleString():","k=='men'?v.toFixed(2):k=='chg20'?Math.round(v)+'%':")
rep("SGB=[[25.13,51.33],[25.45,51.63]];","SGB=[[13.42,1.98],[13.62,2.26]];")
sub(r"minZoom:8,maxZoom:18,zoomSnap:\.25,attributionControl:true,maxBounds:\[\[24\.2,50\.3\],\[26\.5,52\.1\]\]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[13.1,1.6],[13.9,2.6]]")
sub(r"map\.attributionControl\.addAttribution\('Data: Qatar Planning[^']*'\)","map.attributionControl.addAttribution('Data: WorldPop · Meta RWI (CC BY-NC) · Archdiocese of Niamey, GCatholic · © OpenStreetMap contributors (ODbL)')")
rep("fitBounds(SMALL?[[25.17,51.43],[25.34,51.60]]:SGB,","fitBounds(SMALL?[[13.46,2.05],[13.58,2.20]]:SGB,")
sub(r"const PLACED=\{building:.*?\};","const PLACED={building:'at the church building (OpenStreetMap or the GCatholic map).',area:'approximately, in the middle of its quartier: the building is not on open maps.',none:'not placed.'};")
rep("const SITES=[['Religious Complex, Mesaimeer',25.2128,51.5222,'Religious Complex, Mesaimeer','top']];","const SITES=[];")
rep("g.fillText('Doha Churches and Qatar Data',","g.fillText('Niamey Churches and Niamey Data',")
rep("encodeURIComponent('Doha')","encodeURIComponent('Niamey')")
rep("' in the middle Qatar zone'","' in the middle Niamey area'")
rep("<div class=\"tag\">Zone '+n.code+' · '+esc(n.b)+' municipality</div>","<div class=\"tag\">'+(n.kind=='osm'?'Quartier':'Area')+' '+n.code+' · arrondissement '+esc(n.b)+'</div>")
rep("(n.res?'<dl><dt>Residents, 2020 census</dt>","(n.res?'<dl><dt>Residents, 2025 (estimate)</dt>")
sub(r"<dt>Earlier censuses</dt><dd>'\+\[\['2010',n\.p10\],\['2015',n\.p15\]\]\.map\(\(\[y,v\]\)=>y\+': '\+\(v==null\?'–':Math\.round\(v\)\.toLocaleString\(\)\)\)\.join\(' · '\)\+'</dd>","<dt>Residents, 2020 (estimate)</dt><dd>'+Math.round(n.p20).toLocaleString()+'</dd>")
rep("ntaRows(n,['chg15','chg20','dens','men'])","ntaRows(n,['chg15','dens','men'])")
rep("'<h3>Getting to church</h3><dl><dt>Nearest church site</dt>","'<h3>Getting to church</h3><dl><dt>Nearest church shown</dt>")
rep("ntaRows(n,['road','line','metro'])","ntaRows(n,['road','chg20','line'])")
sub(r"<p class=\"hint\">Church buildings in Qatar stand only on the Religious Complex in Doha\..*?</p>","<p class=\"hint\">No church is shown in this area. The nearest one and the distance to it are above.</p>")
sub(r"'<div class=\"ednote\">No figures on religion, nationality or income are published for Qatar\\u2019s census zones.*?</div>'","'<div class=\"ednote\">No figures on religion are published for Niamey\\u2019s quartiers, so none are shown or estimated. Residents are WorldPop model estimates; wealth is Meta\\u2019s Relative Wealth Index.</div>'")
rep("(fewer than 100 in the 2020 census): port, industrial, airport, desert or reserve land.","(fewer than 200 in 2025).")
rep("ntaRows(n,['pop','men','chg15'])","ntaRows(n,['pop','men','chg15','road'])")
rep("'<dl><dt>Kind</dt><dd>'+(c.ti=='d'?'a church building on a licensed church site':'a congregation that meets in '+esc(c.host||c.site))+'</dd>","'<dl><dt>Kind</dt><dd>'+(c.ti=='d'?'a church building with a public listing':'a congregation that meets in '+esc(c.host||c.site))+'</dd>")
rep("<dt>Where</dt><dd>'+esc(c.a)+'</dd>","")
rep("' Qatar churches with a source'","' Niamey churches with a source'")
rep('the church, its family and site,','the church, its family and area,') if 'the church, its family and site,' in t else None
rep("esc(c.site||'not placed')","esc(c.nt||'not placed')")
rep("['ti','Kind'],['site','Site'],","")
rep("['p','Placed']];","['p','Placed'],['note','Notes']];")
rep("a.download='dubai_churches.csv'","a.download='niamey_churches.csv'")
sub(r"\$\('#xst'\)\.options\[1\]\.textContent='All '\+LY\.st\.length\+' stations[^;]*;\$\('#xst'\)\.options\[2\]\.textContent='[^']*'\+LY\.st\.filter\(s=>s\[4\]\)\.length\+'\)';","$('#xst').options[1].textContent='No stations';$('#xst').options[2].textContent='No stations';")
