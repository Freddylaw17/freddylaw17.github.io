s=open('/tmp/hcm/build/hcm_page.py').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
R(r'''<h1 class="title">Manila Churches and <em>Metro Manila Data</em>''',r'''<h1 class="title">Ho Chi Minh City Churches and <em>City Data</em>''')
R(r'''Catholic parishes from the GCatholic diocesan lists and <span id="ns"></span> other churches from OpenStreetMap and Overture Maps. Catholic barangay chapels are not counted, small churches without an online listing are missing, and house churches are left out on purpose. Few dots''',r'''Catholic parishes from the GCatholic diocesan lists and <span id="ns"></span> other churches from OpenStreetMap and Overture Maps. Only public church buildings and churches of state-recognised bodies are shown; home gatherings are never shown. Many Catholic chapels and Protestant congregations are not listed yet, so few dots''')
R(r'''<option value="b">Sort: city</option><option value="nt">Sort: barangay</option>''',r'''<option value="b">Sort: former province</option><option value="nt">Sort: ward or commune</option>''')
R(r'''<label class="lbl" for="fb">City</label>''',r'''<label class="lbl" for="fb">Former province</label>''')
R(r'''its family and barangay, and the source''',r'''its family and ward or commune, and the source''')
R(r'''<h2>Metro Manila data: colour the barangays</h2>''',r'''<h2>City data: colour the wards and communes</h2>''')
R(r'''Colour the {NA:,} barangays by''',r'''Colour the {NA:,} wards and communes by''')
R(r''''Outlines the barangays in the highest quarter''',r''''Outlines the wards and communes in the highest quarter''')
R(r'''<option value="nta">{NA:,} barangays</option><option value="bor">{NB} cities and municipality (residents-weighted)</option>''',r'''<option value="nta">{NA:,} wards and communes</option><option value="bor">{NB} former provinces (residents-weighted)</option>''')
R(r'''barangays that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a barangay to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight: residents per church within a 15-minute walk, and population growth 2015–2020. Religion and poverty are not published by barangay.''',r'''wards and communes that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a ward or commune to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight: residents per church within a 15-minute walk, and population growth 2020–2025. Religion and poverty are not published by ward.''')
R(r''''City outlines</label>')''',r''''Former province outlines</label>')''')
R(r''''City names (when zoomed in)</label>')''',r''''Former province names (when zoomed in)</label>')''')
R(r''''LRT-1, LRT-2 and MRT-3 lines</label>')''',r''''Metro Line 1</label>')''')
R(r''''<option value="ada">LRT and MRT stations only</option>')''',r''''<option value="ada">Metro Line 1 stations only</option>')''')
R(r'''aria-label="Map of Metro Manila barangays and churches"''',r'''aria-label="Map of Ho Chi Minh City wards, communes and churches"''')
R(r'''aria-label="Details of the selected church or barangay"''',r'''aria-label="Details of the selected church or ward"''')
i=s.index('MEAS=r"""');j=s.index('""".replace',i)
s=s[:i]+r'''MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), two parts','','Two parts, each ranked 0–100 across the NGAP wards and communes with 1,000 or more residents (Côn Đảo left out), then averaged: residents per church within a 15-minute walk, and population growth 2020–2025. Higher = a larger gap. Tap a ward for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m, from the WorldPop 2025 grid. Every church counts the same','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','1,200 m on the OpenStreetMap street and path network, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the ward or commune, estimated 2025 residents. Read it with the walk measures','Churches and access'],
 pop:['Residents (estimate, 2025)','','WorldPop 2025 grid summed by ward and scaled to the official city total of 14,002,598 (31 December 2024)','People'],
 dens:['Residents per square kilometre','','Estimated residents divided by ward or commune area','People'],
 gro:['Population growth 2020–2025, %','%','WorldPop 2020 and 2025 grids (R2025A), by ward or commune','People'],
 u15:['Children (under 15), %','%','WorldPop 2025 age groups, by ward or commune','People'],
 o65:['Older people (65 and over), %','%','WorldPop 2025 age groups, by ward or commune','People']};
'''+s[j:]
R(r'''"/* ---------- city figures (residents-weighted mean of barangay values) */"''',r'''"/* ---------- former province figures (residents-weighted mean of ward values) */"''')
R(r'''"const SGB=[[14.35,120.90],[14.78,121.13]];"''',r'''"const SGB=[[10.38,106.40],[11.30,107.35]];"''')
R(r'''"minZoom:10,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[14.1,120.6],[15.0,121.4]]"''',r'''"minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[8.2,105.6],[11.9,108.0]]"''')
R(r'''"'Data: PSA Census via UN OCHA HDX, WorldPop (CC BY 4.0), GCatholic, Overture Maps (ODbL), © OpenStreetMap contributors (ODbL)'"''',r'''"'Data: WorldPop (CC BY 4.0), GCatholic, Overture Maps (ODbL), © OpenStreetMap contributors (ODbL)'"''')
R(r'''"g.fillText('Manila Churches and Metro Manila Data',x0+10,y0+20)"''',r'''"g.fillText('Ho Chi Minh City Churches and City Data',x0+10,y0+20)"''')
R(r'''"(S.unit=='bor'?'Cities: ':'Barangays: ')"''',r'''"(S.unit=='bor'?'Former provinces: ':'Wards and communes: ')"''')
R(r'''"'churchmaps.org/manila · data '"''',r'''"'churchmaps.org/ho-chi-minh-city · data '"''')
R(r'''"a.download='manila_church_map.png'"''',r'''"a.download='ho_chi_minh_city_church_map.png'"''')
R(r'''"['#fb','City']"''',r'''"['#fb','Former province']"''')
R(r'''"(S.unit!='nta'?' (barangays only)':'')"''',r'''"(S.unit!='nta'?' (wards only)':'')"''')
R(r'''"+' barangays</button>''',r'''"+' wards and communes</button>''')
R(r'''+BORO.length+' cities</button>"''',r'''+BORO.length+' former provinces</button>"''')
R(r'''"(S.unit=='nta'?'Eight equal groups of barangays.':'City figures are residents-weighted means of their barangays.')"''',r'''"(S.unit=='nta'?'Eight equal groups of wards and communes.':'Former province figures are residents-weighted means of their wards and communes.')"''')
R(r'''"' barangays in the highest quarter on both"''',r'''"' wards and communes in the highest quarter on both"''')
R(r'''"' barangays the two '"''',r'''"' wards and communes the two '"''')
R(r'''"Each dot is a barangay: first measure"''',r'''"Each dot is a ward or commune: first measure"''')
R(r'''"<b>Dark outline:</b> barangays in the top fifth"''',r'''"<b>Dark outline:</b> wards and communes in the top fifth"''')
open('/tmp/hcm/build/hcm_page.py','w').write(s)
print('ok')
