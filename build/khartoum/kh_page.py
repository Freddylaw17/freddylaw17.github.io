# Build khartoum/index.html from the Cairo page (same layout and app as the London-style template), with Khartoum text, data and layers.
# English only, with Arabic names on church cards where a source gives them. No Church Presence Gap Index (see Findings).
# Run from the repo root: python3 /tmp/khr/build/kh_page.py
import json,sys,re,os,csv
R='./'
src=open(R+'cairo/index.html').read()
D=json.load(open('/tmp/khr/work/D.json'))
N=len(D['cong']);NO=sum(1 for c in D['cong'] if c['ti']=='o');NG=sum(1 for c in D['cong'] if c['ti']=='g');NS=N-NO-NG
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
Q=lambda t:t.replace('"','\\"') if False else t
# ---------------- body
body=cut(body,'<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Khartoum Churches and Khartoum Data</h1><p>A free, open map of {N} public church buildings in Khartoum State, Sudan (Khartoum, Omdurman and Bahri), each checked by hand: Catholic, Coptic Orthodox, Greek and Ethiopian Orthodox, Episcopal, Presbyterian Evangelical, Baptist, Africa Inland and Church of Christ churches from OpenStreetMap ({NS}), Overture Maps open places ({NO}) and GCatholic ({NG}), with Arabic names where a source gives them. It covers the seven localities of Khartoum State in {NA} areas. Area colours show modelled residents and walking access to churches.</p><p>Since April 2023 the war has damaged, looted, closed or destroyed many church buildings and displaced millions of residents. This map shows where public church buildings were recorded, not which are open today; their present state was not checked, and the residents figures are a pre-war model. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
body=rep(body,'<h1 class="title">Cairo Churches and <em>Cairo Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Khartoum Churches and <em>Khartoum Data</em> <span class="pv">Version {VER}</span>')
body=cut(body,'<a class="uxcopy langsw" id="langsw"','</a> ','')
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A record of church buildings, not a picture of open churches.</b> <span id="ntot"></span> public church buildings are shown: <span id="ns"></span> from OpenStreetMap, <span id="no"></span> from Overture Maps open places and <span id="ng"></span> from GCatholic<span id="nd" hidden></span>, each checked by hand. Since April 2023 the war has damaged, looted, closed or destroyed many churches in Khartoum; whether each one shown is standing or open today was not checked. Residents are a pre-war model (WorldPop 2025) and do not show displacement. Only public church buildings of established churches are shown; homes and gatherings are never shown.</div>')
body=rep(body,'<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">Locality</label>')
body=rep(body,'<option value="b">Sort: district</option><option value="nt">Sort: shiakha</option>','<option value="b">Sort: locality</option><option value="nt">Sort: area</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family, area and locality. The source, and what is known of its state, are on its card. There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Cairo data: colour the shiakhas</h2>','<h2>Khartoum data: colour the areas</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 445 shiakhas by</label>',f'<label class="lbl" for="wm">Colour the {NA} areas by</label>')
body=rep(body,'Outlines the shiakhas in the highest quarter on both measures','Outlines the areas in the highest quarter on both measures')
body=rep(body,'<option value="nta">445 shiakhas</option><option value="bor">64 districts (residents-weighted)</option>',f'<option value="nta">{NA} areas (hexagons)</option><option value="bor">{NB} localities (residents-weighted)</option>')
x=body.index('<label class="chk"><input type="checkbox" id="wcc">');y=body.index('</div>',body.index('<div class="hint">',x))+6
body=body[:x]+'<label class="chk" hidden style="display:none"><input type="checkbox" id="wcc"> <span id="ncc"></span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. Areas are equal hexagons made for this map, because no open neighbourhood boundaries exist for Khartoum State. There is no Church Presence Gap Index on this map: with so few churches listed, no wealth data and a pre-war population model, it would mislead. <a href="#" data-go="about">How the data is built</a></div>'+body[y:]
body=rep(body,'> District outlines</label>','> Locality outlines</label>')
body=rep(body,'> District names (when zoomed in)</label>','> Locality names (when zoomed in)</label>')
body=rep(body,'<input type="checkbox" id="xsub"> Metro, monorail, LRT and railway lines</label>','<input type="checkbox" id="xsub"> Railway lines</label>')
body=rep(body,'<option value="ada">Metro, monorail and LRT stations only</option>','<option value="ada">Main stations only</option>')
body=rep(body,'aria-label="Map of Cairo shiakhas and churches"','aria-label="Map of Khartoum State areas and churches"')
for o_,n_ in [("Fade shiakhas with few or no residents","Fade areas with few or no residents"),("Details of the selected church or shiakha","Details of the selected church or area")]:
    body=rep(body,o_,n_)
bad=[(m.group(0),body[max(0,m.start()-60):m.start()+40]) for m in re.finditer(r'Cairo|[Ss]hiakha|qism|العربية|/ar/|Egypt|CAPMAS|Giza|Metro|monorail|LRT',body.replace('<a href="/cairo/">Cairo church map</a>',''))]
assert not bad,bad
# ---------------- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','863 m straight line (about 1,200 m on streets) to churches on this map, from WorldPop 100 m cells. Pre-war residents model; the list is incomplete','Churches and access'],
 dist:['Average walk to the nearest church on this map, metres','','Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete','Churches and access'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment, 863 m straight line (about 1,200 m on streets). Every church counts the same. The list is incomplete','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, WorldPop 2025 residents. Mostly shows where the listed churches are','Churches and access'],
 pop:['Residents, 2025 (pre-war model)','','WorldPop 2025 constrained 100 m estimates (R2025A), summed by area. A model projected from before the war: it does not show the displacement since April 2023','People'],
 dens:['Residents per square kilometre (2025, pre-war model)','','WorldPop 2025 residents divided by area','People']};
"""
a=a[:x]+MEAS+a[y:]
a=rep(a,"k=='dens'?Math.round(v).toLocaleString()","k=='dens'?Math.round(v).toLocaleString():k=='dist'?Math.round(v).toLocaleString()+' m'")
a=rep(a,"/* ---------- District figures (residents-weighted mean of shiakha values) */","/* ---------- Locality figures (residents-weighted mean of area values) */")
a=rep(a,"[[29.86,31.05],[30.20,31.55]]","[[15.42,32.40],[15.76,32.70]]")
a=rep(a,"[[29.55,30.55],[30.55,32.15]]","[[14.9,31.4],[16.9,34.7]]")
a=rep(a,"map.attributionControl.addAttribution('WorldPop · CAPMAS/OCHA shiakhas (CC BY-IGO) · Meta RWI (CC BY-NC) · Overture Maps · © OpenStreetMap contributors');","map.attributionControl.addAttribution('WorldPop · OCHA localities (CC BY-IGO) · H3 hexagons · GCatholic · Overture Maps · © OpenStreetMap contributors');")
a=rep(a,"const SCG=['Catholic','Protestant or Anglican','Coptic Orthodox','Seminary']","const SCG=['Catholic','Protestant','Other Christian','Seminary']")
a=rep(a,"g.fillText('Cairo Churches and Cairo Data',x0+10,y0+20)","g.fillText('Khartoum Churches and Khartoum Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Districts: ':'Shiakhas: ')","(S.unit=='bor'?'Localities: ':'Areas: ')")
a=rep(a,"'churchmaps.org/cairo · data '","'churchmaps.org/khartoum · data '")
a=rep(a,"a.download='cairo_church_map.png'","a.download='khartoum_church_map.png'")
a=rep(a,"['#fb','District']","['#fb','Locality']")
a=rep(a,"(S.unit!='nta'?' (shiakhas only)':'')","(S.unit!='nta'?' (areas only)':'')")
a=rep(a,"+' shiakhas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' localities</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of shiakhas.':'District figures are residents-weighted means of their shiakhas.')","(S.unit=='nta'?'Eight equal groups of areas.':'Locality figures are residents-weighted means of their areas.')")
a=rep(a,"(ks||['rwi','grow','beyond','ppc'])","(ks||['dens','ch','beyond','dist'])")
a=cut(a,"const PLACED={","};","const PLACED={gcatholic:'at the location code GCatholic gives for the church.',building:'at the church building, as mapped on OpenStreetMap.',listed:'at the point given in the source. Usually close, but some are off by a street or more.',none:'not placed on the map.'};")
a=rep(a,"const SRCN={o:'Overture Maps places',s:'OpenStreetMap'};","const SRCN={o:'Overture Maps places',s:'OpenStreetMap',g:'GCatholic'};")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+SRCN[c.ti]+'</dd>'+(c.nl?'<dt>Arabic name</dt><dd lang="ar" dir="rtl">'+esc(c.nl)+'</dd>':'')+'<dt>Family</dt><dd>'+esc(c.fm)+'</dd>'+(c.dn?'<dt>Denomination</dt><dd>'+esc(c.dn)+'</dd>':'<dt>Denomination</dt><dd>not found yet</dd>')+'<dt>Area</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b)+' locality':'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+esc(c.ev)+'. Checked against its source, not on the street.</dd><dt>State today</dt><dd>Not checked. Since April 2023 many church buildings in Khartoum have been damaged, looted, occupied, closed or destroyed; this one may be among them.</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"encodeURIComponent('Cairo')","encodeURIComponent('Khartoum')")
a=rep(a,"'<h3>Its shiakha: '","'<h3>Its area: '")
a=rep(a,"'<div class=\"ednote\">Attendance and finances are not published for Cairo churches, and this map does not estimate them.</div>';","'<div class=\"ednote\">Attendance and finances are not published for Khartoum churches, and this map does not estimate them.</div>';")
a=rep(a,"' in the middle Cairo shiakha'","' in the middle Khartoum area'")
a=rep(a,"<div class=\"tag\">Shiakha · '+esc(n.b)+' district · '+esc(n.r)+'</div>","<div class=\"tag\">'+(n.kind=='rest'?'Rest of the locality (few residents, not ranked)':'Hexagon area, about 5 km²')+' · '+esc(n.b)+' locality</div>")
a=rep(a,"ntaRows(n,['dens','grow','rwi'])","ntaRows(n,['dens','dist'])")
x=a.index("(gr?'<h3>Church Presence Gap Index</h3>");K_='Not ranked.</p>\')+';y=a.index(K_,x)+len(K_);a=a[:x]+a[y:]
a=rep(a,"const gr=n.gr,NG=D.gap.n;","")
a=cut(a,"'<div class=\"ednote\">Residents and growth are WorldPop estimates","</div>'","'<div class=\"ednote\">Residents are WorldPop 2025 estimates, a model projected from before the war that does not show displacement. Areas are H3 hexagons clipped to the OCHA locality boundaries and named after the nearest OpenStreetMap place. Religion is not published for Khartoum.</div>'")
a=rep(a,"['b','district'],['nt','Shiakha'],['a','Address'],","['b','Locality'],['nt','Area'],")
a=rep(a,"const h=['name','name_arabic','family','network','source','address','district','shiakha','placed','website','latitude','longitude'];","const h=['name','name_arabic','family','denomination','source','locality','area','placed','latitude','longitude'];")
a=rep(a,"[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.a,c.b,c.nt,c.p,c.w,c.la,c.lo]","[c.n,c.nl||'',c.fm,c.dn,SRCN[c.ti],c.b,c.nt,c.p,c.la,c.lo]")
a=rep(a,"a.download='cairo_churches.csv'","a.download='khartoum_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='Metro, monorail and LRT stations only ('","$('#xst').options[2].textContent='Main stations only ('")
a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Cairo churches with a source'","'About this list: '+D.cong.length.toLocaleString()+' Khartoum churches with a source'")
a=rep(a,"$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length","$('#ng').textContent=D.cong.filter(c=>c.ti=='g').length;$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/khr/build/site_text.js').read()+a[z:]
a=rep(a,"pts:'auto',dot:'auto',force:false","pts:'auto',dot:'auto',force:true")
a=a.replace("m:'gap'","m:'dist'",1).replace("if(S.m!='gap')p.set('m',S.m)","if(S.m!='dist')p.set('m',S.m)",1)
for o_,n_ in [("Tap a shiakha for its rank range","Tap an area"),("Each dot is a shiakha: first measure","Each dot is an area: first measure"),("' shiakhas in the highest quarter on both","' areas in the highest quarter on both"),("' shiakhas the two '","' areas the two '"),("<b>Dark outline:</b> shiakhas in the top fifth","<b>Dark outline:</b> areas in the top fifth"),("Zoom to this shiakha","Zoom to this area")]:
    if o_ in a: a=a.replace(o_,n_)
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Cairo|[Ss]hiakha|qism|Egypt|CAPMAS|Giza|Metro|monorail|LRT|\bGreater\b",a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N} public church buildings in Khartoum State, Sudan (Khartoum, Omdurman, Bahri), each checked by hand: Catholic, Coptic, Orthodox, Episcopal and Protestant churches, in {NA} areas, with walking access. Many were damaged in the war since 2023; their state today was not checked."
ogdesc=f"Free map of {N} public church buildings in Khartoum State, Sudan (Khartoum, Omdurman and Bahri), each checked by hand: Catholic, Coptic Orthodox, Greek and Ethiopian Orthodox, Episcopal, Presbyterian Evangelical and other Protestant churches from OpenStreetMap, Overture Maps and GCatholic, across {NA} areas in 7 localities, with modelled residents and walking access. Many buildings have been damaged or closed in the war since April 2023; their state today was not checked."
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/khartoum/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Khartoum church map: {N} public churches, Khartoum State | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Khartoum churches, Khartoum State">
<meta property="og:description" content="OGDESC">
<meta property="og:url" content="https://churchmaps.org/khartoum/"><meta property="og:image" content="https://churchmaps.org/previews/khartoum.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/khartoum/","url":"https://churchmaps.org/khartoum/","name":f"Map of {N} Khartoum churches, Khartoum State","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/khartoum/#dataset","name":"Khartoum Churches and Khartoum Data","url":"https://churchmaps.org/khartoum/","description":ogdesc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Khartoum State, Sudan"},"temporalCoverage":"2020/2026"}]}
head=head.replace('OGDESC',ogdesc).replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Khartoum"></script>\n</body>\n</html>\n'
os.makedirs(R+'khartoum/data',exist_ok=True)
open(R+'khartoum/index.html','w').write(page)
print('written',len(page))
PL={'gcatholic':'GCatholic location code','building':'church building (OpenStreetMap)','listed':'point in the source','none':'not placed'}
SRC={'o':'Overture Maps places','s':'OpenStreetMap','g':'GCatholic'}
with open(R+'khartoum/data/khartoum_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_arabic','family','denomination','source','locality','area','placed','evidence','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c.get('nl',''),c['fm'],c['dn'],SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['ev'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_ar':c.get('nl',''),'family':c['fm'],'denomination':c['dn'],'locality':c['b'],'area':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']]},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'khartoum/data/khartoum_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','ch','ppc','beyond','dist']
with open(R+'khartoum/data/khartoum_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','area','area_arabic','locality','area_km2','residents_2025_prewar_model','residents_per_km2','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p.get('na',''),p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
