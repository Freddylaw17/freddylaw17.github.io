# One-off: turn the Karachi page builder (kar_page.py) into bg_page.py for Baghdad.
s=open('kar_page.py').read()
def r(a,b,n=None):
    global s
    c=s.count(a)
    assert c>0,a
    if n is not None: assert c==n,(c,a)
    s=s.replace(a,b)
r("/tmp/kar/work/D.json","/tmp/bg/work/D.json")
r("/tmp/kar/build/site_text.js","/tmp/bg/build/site_text.js")
r("# Build karachi/index.html","# Build baghdad/index.html")
r("Run from the repo root: python3 /tmp/kar/build/kar_page.py","Run from the repo root: python3 /tmp/bg/build/bg_page.py")
i=s.index("body=cut(body,'<noscript>'");j=s.index("\n",i)
s=s[:i]+"""body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Baghdad Churches and Baghdad Data</h1><p>A free, open map of {N} public church buildings of recognised churches in Baghdad, each checked by hand: Chaldean Catholic, Syriac Catholic and Orthodox, Assyrian Church of the East, Ancient Church of the East, Armenian, Latin, Melkite, Greek Orthodox, Coptic, Anglican, Evangelical and Adventist churches from OpenStreetMap ({NS}) and Overture Maps open places ({NO}). It covers the City of Baghdad in {NA} areas, mostly its numbered mahallas. Area colours show estimated residents in 2025, growth since 2020 and walking access to churches.</p><p>It is a sourced directory with stated gaps, not a census: some churches are not listed yet, and some buildings shown may no longer hold regular services. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')"""+s[j:]
r("f'<h1 class=\"title\">Karachi Churches and <em>Karachi Data</em>","f'<h1 class=\"title\">Baghdad Churches and <em>Baghdad Data</em>")
r("each checked by hand. Many churches are not listed yet. Only church buildings that already appear publicly on open maps are shown; homes and small independent gatherings are never shown. Few dots in a union council means \"not collected\", not \"no church\".","each checked by hand. Some churches are not listed yet, and some buildings may no longer hold regular services. Only church buildings of recognised churches that already appear publicly on open maps are shown; homes and private gatherings are never shown. Few dots in a mahalla means \"not collected\", not \"no church\".")
r("'<label class=\"lbl\" for=\"fb\">Town</label>'","'<label class=\"lbl\" for=\"fb\">District</label>'")
r("'<option value=\"b\">Sort: town</option><option value=\"nt\">Sort: union council</option>'","'<option value=\"b\">Sort: district</option><option value=\"nt\">Sort: area</option>'")
r("On each row: the church, its family, union council and town.","On each row: the church, its family, area and district.")
r("'<h2>Karachi data: colour the union councils</h2>'","'<h2>Baghdad data: colour the areas</h2>'")
r("f'<label class=\"lbl\" for=\"wm\">Colour the {NA} union councils by</label>'","f'<label class=\"lbl\" for=\"wm\">Colour the {NA} areas by</label>'")
r("'Outlines the union councils in the highest quarter on both measures'","'Outlines the areas in the highest quarter on both measures'")
r("f'<option value=\"nta\">{NA} union councils</option><option value=\"bor\">{NB} towns and cantonments (residents-weighted)</option>'","f'<option value=\"nta\">{NA} areas (mahallas)</option><option value=\"bor\">{NB} districts (residents-weighted)</option>'")
r("Point at a union council to see its name. Tap it for its numbers. There is no Church Presence Gap Index on this map: with only part of Karachi\\u2019s churches listed it would mostly show where the list is thin.","Point at an area to see its name. Tap it for its numbers. There is no Church Presence Gap Index on this map: Baghdad\\u2019s Christians are a small minority and there are no small-area religion or wealth figures.")
r("'> Town outlines</label>'","'> District outlines</label>'")
r("'> Town names (when zoomed in)</label>'","'> District names (when zoomed in)</label>'")
r("'aria-label=\"Map of Karachi union councils and churches\"'","'aria-label=\"Map of Baghdad mahallas and churches\"'")
r('"Fade union councils with few or no residents"','"Fade areas with few or no residents"')
r('"Details of the selected church or union council"','"Details of the selected church or area"')
r("bad=[(m.group(0)","body=rep(body,'<h2 style=\"margin-top:16px\">Christian schools</h2>\\n      <div class=\"fld\">','<div class=\"fld\" hidden style=\"display:none\">')\nbody=re.sub(r'<div class=\"hint\">Point at a station or school for its name\\.[^<]*</div>','<div class=\"hint\">Point at a station for its name. Source: OpenStreetMap rail lines and stations.</div>',body)\nbad=[(m.group(0)",1)
i=s.index('MEAS=r"""');j=s.index('"""',i+9)+3
s=s[:i]+'''MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, from WorldPop 100 m cells. The list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, WorldPop 2025 residents. Mostly shows where the old Christian quarters are','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by area (OpenStreetMap mahallas)','People'],
 dens:['Residents per square kilometre (2025 estimate)','','WorldPop 2025 residents divided by area','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People']};
"""'''+s[j:]
r('"/* ---------- Town figures (residents-weighted mean of union council values) */"','"/* ---------- District figures (residents-weighted mean of area values) */"')
r('"[[24.80,66.92],[25.06,67.25]]"','"[[33.22,44.28],[33.42,44.52]]"')
r('"[[24.45,66.4],[25.5,67.9]]"','"[[32.95,43.95],[33.7,44.85]]"')
r("WorldPop · Alhasan Systems union councils (CC0) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors","WorldPop · Overture Maps · © OpenStreetMap contributors (mahallas, churches)")
r("'Karachi Churches and Karachi Data'","'Baghdad Churches and Baghdad Data'")
r("(S.unit=='bor'?'Towns: ':'Union councils: ')\"","(S.unit=='bor'?'Districts: ':'Areas: ')\"")
r("'churchmaps.org/karachi · data '\"","'churchmaps.org/baghdad · data '\"")
r("a.download='karachi_church_map.png'\"","a.download='baghdad_church_map.png'\"")
r("\"['#fb','Town']\"","\"['#fb','District']\"")
r("(S.unit!='nta'?' (union councils only)':'')\"","(S.unit!='nta'?' (areas only)':'')\"")
r("+' union councils</button>","+' areas</button>")
r("+BORO.length+' towns</button>\"","+BORO.length+' districts</button>\"")
r("(S.unit=='nta'?'Eight equal groups of union councils.':'Town figures are residents-weighted means of their union councils.')\"","(S.unit=='nta'?'Eight equal groups of areas.':'District figures are residents-weighted means of their areas.')\"")
r("\"(ks||['rwi','grow','beyond','dist'])\"","\"(ks||['dens','grow','beyond','dist'])\"")
r("'<dt>Union council</dt><dd>'","'<dt>Area</dt><dd>'")
r("\"encodeURIComponent('Karachi')\"","\"encodeURIComponent('Baghdad')\"")
r("\"'<h3>Its union council: '\"","\"'<h3>Its area: '\"")
r("Attendance and finances are not published for Karachi churches","Attendance and finances are not published for Baghdad churches")
r("\"' in the middle Karachi union council'\"","\"' in the middle Baghdad area'\"")
r("\"<div class=\\\"tag\\\">Union council · '+esc(n.b)+'</div>\"","\"<div class=\\\"tag\\\">'+(n.na?'<span lang=\\\"ar\\\" dir=\\\"rtl\\\">'+esc(n.na)+'</span> · ':'')+esc(n.b)+' district</div>\"")
r("\"ntaRows(n,['dens','grow','rwi','dist'])\"","\"ntaRows(n,['dens','grow','dist'])\"")
i=s.index("a=cut(a,\"'<div class=\\\"ednote\\\">Residents and growth are WorldPop estimates\"");j=s.index("\n",i)
s=s[:i]+"a=cut(a,\"'<div class=\\\"ednote\\\">Residents and growth are WorldPop estimates\",\"</div>'\",\"'<div class=\\\"ednote\\\">Residents and growth are WorldPop estimates. Area boundaries are the mahallas drawn on OpenStreetMap, not official census units. Religion and wealth are not published by area.</div>'\")"+s[j:]
r("\"['b','Town'],['nt','Union council'],\"","\"['b','District'],['nt','Area'],\"")
r("const h=['name','name_urdu','family','denomination','source','town','union_council','placed','website','latitude','longitude'];","const h=['name','name_arabic','family','denomination','source','district','area','placed','website','latitude','longitude'];")
r("a.download='karachi_churches.csv'\"","a.download='baghdad_churches.csv'\"")
r("Karachi churches with a source'","Baghdad churches with a source'")
r("'<span lang=\"ur\" dir=\"rtl\" style=\"font-weight:600\">'","'<span lang=\"ar\" dir=\"rtl\" style=\"font-weight:600\">'")
for a_,b_ in [('"Tap a union council"','"Tap an area"'),('"Each dot is a union council: first measure"','"Each dot is an area: first measure"'),('"\' union councils in the highest quarter on both"','"\' areas in the highest quarter on both"'),('"\' union councils the two \'"','"\' areas the two \'"'),('"<b>Dark outline:</b> union councils in the top fifth"','"<b>Dark outline:</b> areas in the top fifth"'),('"Zoom to this union council"','"Zoom to this area"')]: r(a_,b_)
i=s.index("left=[(m.group(0),a");j=s.index("\n",i);s=s[:i]+'left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Karachi|[Uu]nion council|Urdu|Pakistan|Cairo|[Ss]hiakha|qism|Egypt|CAPMAS|Giza|Metro|monorail|LRT|Nile|[Tt]owns?\\b",a)]'+s[j:]
i=s.index("bad=[(m.group(0),body");j=s.index("\n",i);s=s[:i]+"bad=[(m.group(0),body[max(0,m.start()-60):m.start()+40]) for m in re.finditer(r'Karachi|[Uu]nion council|Urdu|[Tt]own\\b|Pakistan|Cairo Churches|[Ss]hiakha|qism|CAPMAS|Giza|Metro|monorail|LRT|Egypt',body)]"+s[j:]
i=s.index('desc=f"Free map of')
s=s[:i]+open('bg_tail.py').read()
open('bg_page.py','w').write(s)
print('ok')
