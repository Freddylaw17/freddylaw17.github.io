s=open('/tmp/ks/build/page_en.py').read()
def R(a,b):
    global s
    assert a in s,a[:120];s=s.replace(a,b)
R("Free map of {N:,} churches in Nairobi, Kenya, by ward, with census residents, relative wealth, growth and walking access to churches.","Free map of {N:,} churches in Kinshasa, DR Congo, by health area, with estimated residents, relative wealth, growth and walking access to churches.")
i=s.index('DESCL=f"');j=s.index('\n',i)
s=s[:i]+'DESCL=f"Free map of {N:,} mainstream Christian churches in Kinshasa, DR Congo ({NB} health zones, {NU} health areas) for churches, denominations, mission groups and researchers planning where to serve. Churches from the GRID3 field survey of religious centres (2022), OpenStreetMap and Overture Maps: Catholic, Protestant communities of the Church of Christ in Congo, Pentecostal and revival churches, New Apostolic and others, with estimated residents, relative wealth, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."'+s[j:]
R("H=f'Map of {N:,} churches in Nairobi, by ward'","H=f'Map of {N:,} churches in Kinshasa, by health area'")
R('"name":"Nairobi City County, Kenya"},"temporalCoverage":"2019/2026"','"name":"Kinshasa, Democratic Republic of the Congo"},"temporalCoverage":"2020/2026"')
R('hreflang="sw" href="{U}sw/"','hreflang="fr" href="{U}fr/"')
R('<title>Nairobi church map: {N:,} churches by ward | ChurchMaps</title>','<title>Kinshasa church map: {N:,} churches by health area | ChurchMaps</title>')
R('content="en_KE"','content="en_GB"')
i=s.index("cut('<noscript>'");j=s.index('\n',i)
s=s[:i]+"""cut('<noscript>','</noscript>',f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Kinshasa Churches and Data</h1><p>A free, open map of {N:,} churches with a public source in Kinshasa, the capital of the Democratic Republic of the Congo. {ND:,} were recorded by the GRID3 field survey of religious centres in 2022, and {NS:,} come from OpenStreetMap and Overture Maps only. They are Catholic churches, Protestant communities of the Church of Christ in Congo, Pentecostal and revival churches, New Apostolic, Adventist, Orthodox and others, across {NU} health areas in {NB} health zones. Area colours show estimated residents, relative wealth, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/kinshasa/fr/" hreflang="fr" lang="fr">Version française</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div>')"""+s[j:]
R("' · Nairobi City County · a sourced directory","' · Ville-Province de Kinshasa · a sourced directory")
R('href="/nairobi/sw/" hreflang="sw" lang="sw" title="Toleo la Kiswahili (same view)">Kiswahili</a>','href="/kinshasa/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>')
R('in the Archdiocese of Nairobi list and <span id="ns"></span> from open maps only. Thousands of Nairobi congregations meet in rented halls, schools and iron-sheet buildings that no open list names.','in the GRID3 field survey and <span id="ns"></span> from open maps only. Thousands of Kinshasa congregations meet in plots, rented halls and unfinished buildings that no list names, and the survey did not visit every street.')
R('In the Archdiocese list (GCatholic)','In the GRID3 field survey (2022)')
R("(the Archdiocese list, or open maps only)","(the GRID3 field survey, or open maps only)")
R("Archdiocese list (GCatholic)","GRID3 field survey")
R('Constituency (sub-county)','Health zone (zone de santé)')
R("Kenya’s census publishes religion only for whole counties, so the London “not Christian” part is left out.","DR Congo has had no census since 1984 and publishes no religion figures by area, so the London “not Christian” part is left out.")
R('Railway lines (commuter rail and SGR)','Railway lines (urban train and Matadi line)')
i=s.index("'not in the GCatholic list for the Archdiocese of Nairobi.");j=s.index('""")',i)
s=s[:i]+"'not in the GRID3 field survey of 2022. Shown because OpenStreetMap or Overture Maps lists it as a Christian place of worship. It may have moved or closed'"+s[j:]
R("Kenyan churches do not publish them","Congolese churches do not publish them")
R("Ward · '+esc(n.b)+' constituency · Nairobi City County</div>","Health area · '+esc(n.b)+' health zone · Kinshasa</div>")
R("'<dl><dt>Residents, Census 2019 (ward estimate)</dt>","'<dl><dt>Residents, 2025 (WorldPop estimate)</dt>")
R("Kenya’s 2019 census publishes religion only for whole counties, so this map shows no share of Christians by ward.","DR Congo publishes no religion figures by area, so this map shows no share of Christians by health area.")
R("maxBounds:[[-1.75,36.35],[-0.85,37.45]],minZoom:10","maxBounds:[[-5.3,14.9],[-3.7,16.75]],minZoom:9")
R("const SGB=[[-1.445,36.66],[-1.16,37.11]];","const SGB=[[-4.53,15.17],[-4.30,15.52]];")
R("Data: KNBS (Census 2019), WorldPop, Meta RWI, GCatholic.org, Overture Maps","Data: GRID3 (CC BY 4.0), WorldPop, Meta RWI, Overture Maps")
k=s.rindex("building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.'");s=s[:k]+"building:'at the church, as recorded on site by the GRID3 survey or mapped on OpenStreetMap.'"+s[k+len("building:'at the church building, as mapped on OpenStreetMap or listed by GCatholic.org.'"):]
R("area:'at the middle of its ward, because its listed address looks like a home and is not shown.'","area:'at the middle of its health area.'")
R("(c.fed?'<div class=\\\"ednote\\\">Diocese: '+esc(c.fed)+'</div>':'')+","")
# MEAS
i=s.index('r"""const MEAS={')+4;j=s.index('"""+src[j:]',i)
s=s[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' health areas with 1,000 or more residents, then averaged: need (lower relative wealth), residents per church within a 15-minute walk, and growth (estimated population growth 2020–2025). Higher = a larger gap. DR Congo publishes no religion figures by area, so there is no “not Christian” part. Tap a health area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on the WorldPop 100 m grid, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the health area, residents as estimated by WorldPop for 2025. The list is far from complete: read it with the walk measures','Churches and access'],
 pop:['Residents (2025 estimate)','','WorldPop 2025 (R2025A, 100 m, constrained to built-up areas), added up by health area. DR Congo has had no census since 1984, so every figure is a model estimate','People'],
 etr:['Residents per km²','','Residents (2025 estimate) divided by the land area of the health area. Shown to describe the areas; not part of the index','People'],
 sa:['Relative Wealth Index (lower = poorer)','','Meta Relative Wealth Index (2021, 2.4 km tiles), averaged over the residents of the health area. Relative within DR Congo: 0 is the Congolese middle, and almost all of urban Kinshasa is above it. Lower values are the need part of the index','Need'],
 chg:['Population growth 2020–2025','%','WorldPop estimates for 2020 and 2025 (same method). A model figure, not a count','Growth']};
"""+s[j:]
# generic words in the new strings
for a,b in [("constituencies, residents-weighted","health zones, residents-weighted"),("' wards</button>","' health areas</button>"),("' constituencies</button>","' health zones</button>"),("{NU} wards","{NU} health areas"),("{NB} constituenci","{NB} health zon"),
            ("Constituency outlines","Health zone outlines"),("Constituency names","Health zone names"),("Map of Nairobi wards and churches","Map of Kinshasa health areas and churches"),
            ("'Sort: constituency'","'Sort: health zone'"),("Sort: constituency","Sort: health zone"),("Sort: ward","Sort: health area"),("its family and ward,","its family and health area,"),
            ("Nairobi data: colour the wards","Kinshasa data: colour the health areas"),("Ward centre (address withheld)","Health-area centre"),("ward centre (address withheld)","health-area centre"),
            ("not in ward figures","not in health-area figures"),("Nairobi Churches","Kinshasa Churches"),("const OTHER='/nairobi/sw/',OTHERL='Toleo la Kiswahili'","const OTHER='/kinshasa/fr/',OTHERL='Version française'"),
            ("groups of wards.","groups of health areas."),("['b','Constituency'],['nt','Ward']","['b','Health zone'],['nt','Health area']"),("['#fb','Constituency']","['#fb','Health zone']"),
            ("'Constituencies: ':'Wards: '","'Health zones: ':'Health areas: '"),("'Constituency figures","'Health-zone figures"),("'constituency','ward','ward_code'","'health_zone','health_area','health_area_code'"),
            ("nairobi","kinshasa"),("Nairobi","Kinshasa"),("/tmp/ks/build/fa_en.js","/tmp/ks/build/fa_en.js")]:
    s=s.replace(a,b)
open('/tmp/ks/build/page_en.py','w').write(s)
