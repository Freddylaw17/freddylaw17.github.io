# Build baghdad/index.html from the Cairo page (same layout and app as the London-style template), with Karachi text, data and layers.
# English only. No Church Presence Gap Index (see Findings). Run from the repo root: python3 /tmp/bg/build/bg_page.py
import json,sys,re,os,csv
R='./'
src=open(R+'cairo/index.html').read()
D=json.load(open('/tmp/bg/work/D.json'))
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
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Baghdad Churches and Baghdad Data</h1><p>A free, open map of {N} public church buildings of recognised churches in Baghdad, each checked by hand: Chaldean Catholic, Syriac Catholic and Orthodox, Assyrian Church of the East, Ancient Church of the East, Armenian, Latin, Melkite, Greek Orthodox, Coptic, Anglican, Evangelical and Adventist churches from OpenStreetMap ({NS}) and Overture Maps open places ({NO}). It covers the City of Baghdad in {NA} areas, mostly its numbered mahallas. Area colours show estimated residents in 2025, growth since 2020 and walking access to churches.</p><p>It is a sourced directory with stated gaps, not a census: some churches are not listed yet, and some buildings shown may no longer hold regular services. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Cairo Churches and <em>Cairo Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Baghdad Churches and <em>Baghdad Data</em> <span class="pv">Version {VER}</span>')
body=cut(body,'<a class="uxcopy langsw" id="langsw"','</a> ','')
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> public church buildings are shown: <span id="ns"></span> from OpenStreetMap and <span id="no"></span> from Overture Maps open places<span id="nd" hidden></span>, each checked by hand. Some churches are not listed yet, and some buildings may no longer hold regular services. Only church buildings of recognised churches that already appear publicly on open maps are shown; homes and private gatherings are never shown. Few dots in a mahalla means "not collected", not "no church".</div>')
body=rep(body,'<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">District</label>')
body=rep(body,'<option value="b">Sort: district</option><option value="nt">Sort: shiakha</option>','<option value="b">Sort: district</option><option value="nt">Sort: area</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, area and district. The source is on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Cairo data: colour the shiakhas</h2>','<h2>Baghdad data: colour the areas</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 445 shiakhas by</label>',f'<label class="lbl" for="wm">Colour the {NA} areas by</label>')
body=rep(body,'Outlines the shiakhas in the highest quarter on both measures','Outlines the areas in the highest quarter on both measures')
body=rep(body,'<option value="nta">445 shiakhas</option><option value="bor">64 districts (residents-weighted)</option>',f'<option value="nta">{NA} areas (mahallas)</option><option value="bor">{NB} districts (residents-weighted)</option>')
x=body.index('<label class="chk"><input type="checkbox" id="wcc">');y=body.index('</div>',body.index('<div class="hint">',x))+6
body=body[:x]+'<label class="chk" hidden style="display:none"><input type="checkbox" id="wcc"> <span id="ncc"></span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. There is no Church Presence Gap Index on this map: Baghdad\u2019s Christians are a small minority and there are no small-area religion or wealth figures. <a href="#" data-go="about">How the data is built</a></div>'+body[y:]
body=rep(body,'> District outlines</label>','> District outlines</label>')
body=rep(body,'> District names (when zoomed in)</label>','> District names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Metro, monorail, LRT and railway lines</label>','<input type="checkbox" id="xsub"> Railway lines</label>')
body=rep(body,'<option value="ada">Metro, monorail and LRT stations only</option>','<option value="ada">Main stations only</option>')
body=rep(body,'aria-label="Map of Cairo shiakhas and churches"','aria-label="Map of Baghdad mahallas and churches"')
for o_,n_ in [("Fade shiakhas with few or no residents","Fade areas with few or no residents"),("Details of the selected church or shiakha","Details of the selected church or area")]:
    body=rep(body,o_,n_)
body=rep(body,'<h2 style="margin-top:16px">Christian schools</h2>\n      <div class="fld">','<div class="fld" hidden style="display:none">')
body=re.sub(r'<div class="hint">Point at a station or school for its name\.[^<]*</div>','<div class="hint">Point at a station for its name. Source: OpenStreetMap rail lines and stations.</div>',body)
bad=[(m.group(0),body[max(0,m.start()-60):m.start()+40]) for m in re.finditer(r'Karachi|[Uu]nion council|Urdu|[Tt]own\b|Pakistan|Cairo Churches|[Ss]hiakha|qism|CAPMAS|Giza|Metro|monorail|LRT|Egypt',body)]
assert not bad,bad
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, from WorldPop 100 m cells. The list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, WorldPop 2025 residents. Mostly shows where the old Christian quarters are','Churches and access'],
 pop:['Residents, 2025 (estimate)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by area (OpenStreetMap mahallas)','People'],
 dens:['Residents per square kilometre (2025 estimate)','','WorldPop 2025 residents divided by area','People'],
 grow:['Population growth 2020–2025, %','%','Change in WorldPop estimates, 2020 to 2025','People']};
"""
a=a[:x]+MEAS+a[y:]
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='dist'?Math.round(v).toLocaleString()+' m'")
a=rep(a,"/* ---------- District figures (residents-weighted mean of shiakha values) */","/* ---------- District figures (residents-weighted mean of area values) */")
a=rep(a,"[[29.86,31.05],[30.20,31.55]]","[[33.22,44.28],[33.42,44.52]]")
a=rep(a,"[[29.55,30.55],[30.55,32.15]]","[[32.95,43.95],[33.7,44.85]]")
a=rep(a,"map.attributionControl.addAttribution('WorldPop · CAPMAS/OCHA shiakhas (CC BY-IGO) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors');","map.attributionControl.addAttribution('WorldPop · Overture Maps · © OpenStreetMap contributors (mahallas, churches)');")
a=rep(a,"const SCG=['Catholic','Protestant or Anglican','Coptic Orthodox','Seminary']","const SCG=['Catholic','Protestant or Anglican','Other Christian','Seminary']")
a=rep(a,"g.fillText('Cairo Churches and Cairo Data',x0+10,y0+20)","g.fillText('Baghdad Churches and Baghdad Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Districts: ':'Shiakhas: ')","(S.unit=='bor'?'Districts: ':'Areas: ')")
a=rep(a,"'churchmaps.org/cairo · data '","'churchmaps.org/baghdad · data '")
a=rep(a,"a.download='cairo_church_map.png'","a.download='baghdad_church_map.png'")
a=rep(a,"['#fb','District']","['#fb','District']")
a=rep(a,"(S.unit!='nta'?' (shiakhas only)':'')","(S.unit!='nta'?' (areas only)':'')")
a=rep(a,"+' shiakhas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of shiakhas.':'District figures are residents-weighted means of their shiakhas.')","(S.unit=='nta'?'Eight equal groups of areas.':'District figures are residents-weighted means of their areas.')")
a=rep(a,"(ks||['rwi','grow','beyond','ppc'])","(ks||['dens','grow','beyond','dist'])")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+SRCN[c.ti]+'</dd><dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination</dt><dd>'+esc(c.dn)+(c.how=='judged'?' (judged from its dedication)':'')+'</dd>':'<dt>Denomination</dt><dd>not found yet</dd>')+'<dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='o'?'a place listed as a church in the Overture Maps open places data, checked by hand against its name; it may have moved or closed':'a named church building on OpenStreetMap, checked by hand; it may have moved or closed')+'. Not checked on the street.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Cairo')","encodeURIComponent('Baghdad')")
a=rep(a,"'<h3>Its shiakha: '","'<h3>Its area: '")
a=rep(a,"'<div class=\"ednote\">Attendance and finances are not published for Cairo churches, and this map does not estimate them.</div>';","'<div class=\"ednote\">Attendance and finances are not published for Baghdad churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Cairo shiakha'","' in the middle Baghdad area'")
a=rep(a,"<div class=\"tag\">Shiakha · '+esc(n.b)+' district · '+esc(n.r)+'</div>","<div class=\"tag\">'+(n.na?'<span lang=\"ar\" dir=\"rtl\">'+esc(n.na)+'</span> · ':'')+esc(n.b)+' district</div>")
a=rep(a,"ntaRows(n,['dens','grow','rwi'])","ntaRows(n,['dens','grow','dist'])")
x=a.index("(gr?'<h3>Church Presence Gap Index</h3>");K_='Not ranked.</p>\')+';y=a.index(K_,x)+len(K_);a=a[:x]+a[y:]
a=rep(a,"const gr=n.gr,NG=D.gap.n;","")
a=cut(a,"'<div class=\"ednote\">Residents and growth are WorldPop estimates","</div>'","'<div class=\"ednote\">Residents and growth are WorldPop estimates. Area boundaries are the mahallas drawn on OpenStreetMap, not official census units. Religion and wealth are not published by area.</div>'")
a=rep(a,"['b','district'],['nt','Shiakha'],['a','Address'],","['b','District'],['nt','Area'],")
a=rep(a,"const h=['name','name_arabic','family','network','source','address','district','shiakha','placed','website','latitude','longitude'];","const h=['name','name_arabic','family','denomination','source','district','area','placed','website','latitude','longitude'];")
a=rep(a,"[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.a,c.b,c.nt,c.p,c.w,c.la,c.lo]","[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.w,c.la,c.lo]")
a=rep(a,"a.download='cairo_churches.csv'","a.download='baghdad_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro, monorail and LRT stations only ('","$('#xst').options[2].textContent='Main stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Cairo churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Baghdad churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/bg/build/site_text.js').read()+a[z:]
a=rep(a,'<span lang="ar" style="font-weight:600">','<span lang="ar" dir="rtl" style="font-weight:600">')
a=rep(a,"pts:'auto',dot:'auto',force:false","pts:'auto',dot:'auto',force:true")
a=a.replace("m:'gap'","m:'beyond'",1).replace("if(S.m!='gap')p.set('m',S.m)","if(S.m!='beyond')p.set('m',S.m)",1)
for o_,n_ in [("Tap a shiakha for its rank range","Tap an area"),("Each dot is a shiakha: first measure","Each dot is an area: first measure"),("' shiakhas in the highest quarter on both","' areas in the highest quarter on both"),("' shiakhas the two '","' areas the two '"),("<b>Dark outline:</b> shiakhas in the top fifth","<b>Dark outline:</b> areas in the top fifth"),("Zoom to this shiakha","Zoom to this area")]:
    if o_ in a: a=a.replace(o_,n_)
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Karachi|[Uu]nion council|Urdu|Pakistan|Cairo|[Ss]hiakha|qism|Egypt|CAPMAS|Giza|Metro|monorail|LRT|Nile|[Tt]owns?\b",a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N} public church buildings of recognised churches in Baghdad, each checked by hand: Chaldean, Syriac, Assyrian, Armenian, Latin, Orthodox and Protestant churches from OpenStreetMap and Overture Maps, across {NA} areas of the City of Baghdad, with 2025 population estimates, growth and walking access. A sourced directory with stated gaps."
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/baghdad/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Baghdad church map: {N} churches by mahalla | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Baghdad churches, by mahalla">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/baghdad/"><meta property="og:image" content="https://churchmaps.org/previews/baghdad.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/baghdad/","url":"https://churchmaps.org/baghdad/","name":f"Map of {N} Baghdad churches, by mahalla","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/baghdad/#dataset","name":"Baghdad Churches and Baghdad Data","url":"https://churchmaps.org/baghdad/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"City of Baghdad, Iraq"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Baghdad"></script>\n</body>\n</html>\n'
os.makedirs(R+'baghdad/data',exist_ok=True)
open(R+'baghdad/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building (OpenStreetMap)','listed':'point in Overture Maps places','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap'}
with open(R+'baghdad/data/baghdad_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_arabic','family','denomination','denomination_source','source','district','area','placed','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c['fm'],c['dn'],{'listed':'Arabic Wikipedia list','name':'church name','judged':'judged from name'}.get(c.get('how'),''),SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_ar':c.get('nl',''),'family':c['fm'],'denomination':c['dn'],'district':c['b'],'area':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']]},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'baghdad/data/baghdad_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','ch','ppc','beyond','dist']
with open(R+'baghdad/data/baghdad_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','area','area_arabic','district','area_km2','residents_2025_est','residents_per_km2','growth_2020_2025_pct','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p.get('na',''),p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
