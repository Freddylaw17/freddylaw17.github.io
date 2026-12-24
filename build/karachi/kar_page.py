# Build karachi/index.html from the Cairo page (same layout and app as the London-style template), with Karachi text, data and layers.
# English only. No Church Presence Gap Index (see Findings). Run from the repo root: python3 /tmp/kar/build/kar_page.py
import json,sys,re,os,csv
R='./'
src=open(R+'cairo/index.html').read()
D=json.load(open('/tmp/kar/work/D.json'))
for f in D['nta']['features']:
    p=f['properties'];p.pop('gr',None);p.pop('cc',None);p['m'].pop('gap',None)
D.pop('gap',None)
N=len(D['cong']);NO=sum(1 for c in D['cong'] if c['ti']=='o');NS=N-NO
NA=len(D['nta']['features']);NB=len(D['boro'])
VER='1.0';DATE='23 December 2026';ISO='2026-12-23'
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
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Karachi Churches and Karachi Data</h1><p>A free, open map of {N} public church buildings in Karachi with a public source, each checked by hand: Catholic, Church of Pakistan, Presbyterian, Methodist, Salvation Army, Seventh-day Adventist, Pentecostal, Brethren and Baptist churches from OpenStreetMap ({NS}) and Overture Maps open places ({NO}). It covers Karachi Division in {NA} union councils. Area colours show estimated residents in 2025, growth since 2020, household wealth and walking access to churches.</p><p>It is a sourced directory with large stated gaps, not a census: the 2023 census counted about 416,000 Christians in urban Karachi, and many of their churches are not listed yet. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/mumbai/">Mumbai church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Cairo Churches and <em>Cairo Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Karachi Churches and <em>Karachi Data</em> <span class="pv">Version {VER}</span>')
body=cut(body,'<a class="uxcopy langsw" id="langsw"','</a> ','')
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> public church buildings are shown: <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>, each checked by hand. Many churches are not listed yet. Only church buildings that already appear publicly on open maps are shown; homes and small independent gatherings are never shown. Few dots in a union council means "not collected", not "no church".</div>')
body=rep(body,'<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">Town</label>')
body=rep(body,'<option value="b">Sort: district</option><option value="nt">Sort: shiakha</option>','<option value="b">Sort: town</option><option value="nt">Sort: union council</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, union council and town. The source is on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Cairo data: colour the shiakhas</h2>','<h2>Karachi data: colour the union councils</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 445 shiakhas by</label>',f'<label class="lbl" for="wm">Colour the {NA} union councils by</label>')
body=rep(body,'Outlines the shiakhas in the highest quarter on both measures','Outlines the union councils in the highest quarter on both measures')
body=rep(body,'<option value="nta">445 shiakhas</option><option value="bor">64 districts (residents-weighted)</option>',f'<option value="nta">{NA} union councils</option><option value="bor">{NB} towns and cantonments (residents-weighted)</option>')
x=body.index('<label class="chk"><input type="checkbox" id="wcc">');y=body.index('</div>',body.index('<div class="hint">',x))+6
body=body[:x]+'<label class="chk" hidden style="display:none"><input type="checkbox" id="wcc"> <span id="ncc"></span></label><div class="hint">Point at a union council to see its name. Tap it for its numbers. There is no Church Presence Gap Index on this map: with only part of Karachi\u2019s churches listed it would mostly show where the list is thin. <a href="#" data-go="about">How the data is built</a></div>'+body[y:]
body=rep(body,'> District outlines</label>','> Town outlines</label>')
body=rep(body,'> District names (when zoomed in)</label>','> Town names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Metro, monorail, LRT and railway lines</label>','<input type="checkbox" id="xsub"> Railway lines</label>')
body=rep(body,'<option value="ada">Metro, monorail and LRT stations only</option>','<option value="ada">Main stations only</option>')
body=rep(body,'aria-label="Map of Cairo shiakhas and churches"','aria-label="Map of Karachi union councils and churches"')
for o_,n_ in [("Fade shiakhas with few or no residents","Fade union councils with few or no residents"),("Details of the selected church or shiakha","Details of the selected church or union council")]:
    body=rep(body,o_,n_)
bad=[(m.group(0),body[max(0,m.start()-60):m.start()+40]) for m in re.finditer(r'Cairo|[Ss]hiakha|qism|Arabic|العربية|/ar/|lang="ar"|Coptic|Egypt|CAPMAS|Giza|Metro|monorail|LRT',body)]
assert not bad,bad
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, from WorldPop 100 m cells. The list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the union council, WorldPop 2025 residents. Mostly shows how well an area is listed','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by union council (2017 boundaries, Alhasan Systems via HDX)','People'],
 dens:['Residents per square kilometre (2025 estimate)','','WorldPop 2025 residents divided by union council area','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People'],
 rwi:['Relative Wealth Index (higher = better off)','','Meta Relative Wealth Index (2.4 km tiles, CC BY-NC 4.0), averaged over the union council\u2019s residents. Relative to the rest of Pakistan','Housing and need']};
"""
a=a[:x]+MEAS+a[y:]
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='dist'?Math.round(v).toLocaleString()+' m'")
a=rep(a,"/* ---------- District figures (residents-weighted mean of shiakha values) */","/* ---------- Town figures (residents-weighted mean of union council values) */")
a=rep(a,"[[29.86,31.05],[30.20,31.55]]","[[24.80,66.92],[25.06,67.25]]")
a=rep(a,"[[29.55,30.55],[30.55,32.15]]","[[24.45,66.4],[25.5,67.9]]")
a=rep(a,"map.attributionControl.addAttribution('WorldPop · CAPMAS/OCHA shiakhas (CC BY-IGO) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors');","map.attributionControl.addAttribution('WorldPop · Alhasan Systems union councils (CC0) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors');")
a=rep(a,"const SCG=['Catholic','Protestant or Anglican','Coptic Orthodox','Seminary']","const SCG=['Catholic','Protestant or Anglican','Other Christian','Seminary']")
a=rep(a,"g.fillText('Cairo Churches and Cairo Data',x0+10,y0+20)","g.fillText('Karachi Churches and Karachi Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Districts: ':'Shiakhas: ')","(S.unit=='bor'?'Towns: ':'Union councils: ')")
a=rep(a,"'churchmaps.org/cairo · data '","'churchmaps.org/karachi · data '")
a=rep(a,"a.download='cairo_church_map.png'","a.download='karachi_church_map.png'")
a=rep(a,"['#fb','District']","['#fb','Town']")
a=rep(a,"(S.unit!='nta'?' (shiakhas only)':'')","(S.unit!='nta'?' (union councils only)':'')")
a=rep(a,"+' shiakhas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' union councils</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' towns</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of shiakhas.':'District figures are residents-weighted means of their shiakhas.')","(S.unit=='nta'?'Eight equal groups of union councils.':'Town figures are residents-weighted means of their union councils.')")
a=rep(a,"(ks||['rwi','grow','beyond','ppc'])","(ks||['rwi','grow','beyond','dist'])")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+SRCN[c.ti]+'</dd><dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination</dt><dd>'+esc(c.dn)+(c.how=='judged'?' (judged from its dedication)':'')+'</dd>':'<dt>Denomination</dt><dd>not found yet</dd>')+'<dt>Union council</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='o'?'a place listed as a church in the Overture Maps open places data, checked by hand against its name; it may have moved or closed':'a named church building on OpenStreetMap, checked by hand; it may have moved or closed')+'. Not checked on the street.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Cairo')","encodeURIComponent('Karachi')")
a=rep(a,"'<h3>Its shiakha: '","'<h3>Its union council: '")
a=rep(a,"'<div class=\"ednote\">Attendance and finances are not published for Cairo churches, and this map does not estimate them.</div>';","'<div class=\"ednote\">Attendance and finances are not published for Karachi churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Cairo shiakha'","' in the middle Karachi union council'")
a=rep(a,"<div class=\"tag\">Shiakha · '+esc(n.b)+' district · '+esc(n.r)+'</div>","<div class=\"tag\">Union council · '+esc(n.b)+'</div>")
a=rep(a,"ntaRows(n,['dens','grow','rwi'])","ntaRows(n,['dens','grow','rwi','dist'])")
x=a.index("(gr?'<h3>Church Presence Gap Index</h3>");K_='Not ranked.</p>\')+';y=a.index(K_,x)+len(K_);a=a[:x]+a[y:]
a=rep(a,"const gr=n.gr,NG=D.gap.n;","")
a=cut(a,"'<div class=\"ednote\">Residents and growth are WorldPop estimates","</div>'","'<div class=\"ednote\">Residents and growth are WorldPop estimates; wealth is Meta\u2019s Relative Wealth Index. Union council boundaries are the 2017 compilation by Alhasan Systems (2001\u20132011 towns). Religion is not published below the district.</div>'")
a=rep(a,"['b','district'],['nt','Shiakha'],['a','Address'],","['b','Town'],['nt','Union council'],")
a=rep(a,"const h=['name','name_arabic','family','network','source','address','district','shiakha','placed','website','latitude','longitude'];","const h=['name','name_urdu','family','denomination','source','town','union_council','placed','website','latitude','longitude'];")
a=rep(a,"[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.a,c.b,c.nt,c.p,c.w,c.la,c.lo]","[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.w,c.la,c.lo]")
a=rep(a,"a.download='cairo_churches.csv'","a.download='karachi_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro, monorail and LRT stations only ('","$('#xst').options[2].textContent='Main stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Cairo churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Karachi churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/kar/build/site_text.js').read()+a[z:]
a=rep(a,'<span lang="ar" style="font-weight:600">','<span lang="ur" dir="rtl" style="font-weight:600">')
a=rep(a,"pts:'auto',dot:'auto',force:false","pts:'auto',dot:'auto',force:true")
a=a.replace("m:'gap'","m:'beyond'",1).replace("if(S.m!='gap')p.set('m',S.m)","if(S.m!='beyond')p.set('m',S.m)",1)
for o_,n_ in [("Tap a shiakha for its rank range","Tap a union council"),("Each dot is a shiakha: first measure","Each dot is a union council: first measure"),("' shiakhas in the highest quarter on both","' union councils in the highest quarter on both"),("' shiakhas the two '","' union councils the two '"),("<b>Dark outline:</b> shiakhas in the top fifth","<b>Dark outline:</b> union councils in the top fifth"),("Zoom to this shiakha","Zoom to this union council")]:
    if o_ in a: a=a.replace(o_,n_)
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Cairo|[Ss]hiakha|qism|Arabic|Coptic|Egypt|CAPMAS|Giza|Metro|monorail|LRT|Nile",a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N} public church buildings in Karachi, each checked by hand, for churches, denominations and researchers: Catholic, Church of Pakistan, Presbyterian, Methodist, Salvation Army, Adventist and Pentecostal churches from OpenStreetMap and Overture Maps, across {NA} union councils of Karachi Division, with 2025 population estimates, growth, household wealth and walking access. A sourced directory with stated gaps."
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/karachi/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Karachi church map: {N} churches by union council | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Karachi churches, by union council">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/karachi/"><meta property="og:image" content="https://churchmaps.org/previews/karachi.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/karachi/","url":"https://churchmaps.org/karachi/","name":f"Map of {N} Karachi churches, by union council","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/karachi/#dataset","name":"Karachi Churches and Karachi Data","url":"https://churchmaps.org/karachi/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Karachi Division, Pakistan"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Karachi"></script>\n</body>\n</html>\n'
page=re.sub(r'</script>\n<script src="../vendor/track.js" data-map="Karachi"></script>\n</body>\n</html>\n$','</script>\n<script src="../vendor/track.js" data-map="Karachi"></script>\n</body>\n</html>\n',page)
os.makedirs(R+'karachi/data',exist_ok=True)
open(R+'karachi/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','listed':'point in Overture Maps places','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap'}
with open(R+'karachi/data/karachi_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_urdu','family','denomination','denomination_judged','source','town','union_council','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c['fm'],c['dn'],'yes' if c.get('how')=='judged' else '',SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_ur':c.get('nl',''),'family':c['fm'],'denomination':c['dn'],'town':c['b'],'union_council':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'karachi/data/karachi_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','rwi','ch','ppc','beyond','dist']
with open(R+'karachi/data/karachi_union_councils.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['uc_id','union_council','town','area_km2','residents_2025_est','residents_per_km2','growth_2020_2025_pct','relative_wealth_index','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
