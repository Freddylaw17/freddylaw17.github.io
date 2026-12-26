# Build phnom-penh/index.html from the Kuala Lumpur page (same layout and app), with Phnom Penh text, data and layers.
import json,sys,re,os,csv
R=sys.argv[1] if len(sys.argv)>1 else '/home/user/freddylaw17.github.io/'
mu=open(R+'kuala-lumpur/index.html').read()
D=json.load(open('/tmp/pp/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NA=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
VER='1.0';DATE='23 December 2026';ISO='2026-12-23'
b0=mu.index('<body');b1=mu.index('<script>/* @preserve')
body=mu[b0:b1]
i=mu.index('\nconst D=');j=mu.index(';\n',i);k=mu.index('</script>',j)
app=mu[j+2:k]
li=mu.index('<script>/* @preserve');lj=mu.index('</script>',li)+9
leaflet=mu[li:lj]
style=mu[mu.index('<style'):b0]
def rep(src,old,new,cnt=1):
    n=src.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:160]))
    return src.replace(old,new)
def cut(src,a,b,new):
    x=src.index(a);y=src.index(b,x)+len(b)
    return src[:x]+new+src[y:]
NSC=f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Phnom Penh Churches and City Data</h1><p>A free, open map of {N:,} churches with a public source in Phnom Penh, Cambodia, across its {NA:,} sangkats in {NB} khans: Catholic parishes, Anglican, Orthodox and Protestant churches from OpenStreetMap and Overture Maps, each checked by hand and placed in its denomination or network where its name or website shows it. Sangkat colours show estimated residents in 2025, growth since 2020, age, walking access to churches and a two-part Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census: only churches with a public listing are shown, never home gatherings. The interactive map needs JavaScript.</p><p>Also: <a href="/bangkok/">Bangkok church map</a> · <a href="/ho-chi-minh-city/">Ho Chi Minh City church map</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p></div></noscript>'''
body=cut(body,'<noscript>','</noscript>',NSC)
body=rep(body,'<h1 class="title">Kuala Lumpur Churches and <em>Klang Valley Data</em> <span class="pv">Version 1.0</span>',f'<h1 class="title">Phnom Penh Churches and <em>City Data</em> <span class="pv">Version {VER}</span>')
body=rep(body,'a sourced directory with stated gaps · 23 December 2026','a sourced directory with stated gaps · '+DATE)
body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown, from OpenStreetMap and Overture Maps, each checked by hand. Only churches with a public listing are shown; home gatherings are never shown. Many Khmer congregations meet in rented rooms with no online listing, so few dots in an area means "not collected", not "no church".<span id="nd" hidden></span><span id="ns" hidden></span></div>')
body=cut(body,'<option value="d">','<option value="s">OpenStreetMap only</option>','<option value="s">OpenStreetMap or Overture Maps</option>')
body=rep(body,'<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">Khan (district)</label>')
body=rep(body,'<div><label class="lbl" for="fl">Language of worship</label>','<div hidden><label class="lbl" for="fl">Language of worship</label>')
body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="listing">At its online listing point</option></select>')
body=rep(body,'<option value="b">Sort: district</option><option value="nt">Sort: constituency</option>','<option value="b">Sort: khan</option><option value="nt">Sort: sangkat</option>')
body=cut(body,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and sangkat, and the source for it (OpenStreetMap or Overture Maps). There is no ranking: attendance and finances are not published.</span>')
body=rep(body,'<h2>Klang Valley data: colour the constituencies</h2>','<h2>City data: colour the sangkats</h2>')
body=rep(body,'<label class="lbl" for="wm">Colour the 52 constituencies by</label>',f'<label class="lbl" for="wm">Colour the {NA:,} sangkats by</label>')
body=rep(body,'Outlines the constituencies in the highest quarter on both measures','Outlines the sangkats in the highest quarter on both measures')
body=cut(body,'<option value="nta">52 constituencies</option>','(residents-weighted)</option>',f'<option value="nta">{NA:,} sangkats</option><option value="bor">{NB} khans (residents-weighted)</option>')
i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> sangkats that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a sangkat to see its name. Tap it for its numbers. The Church Presence Gap Index here has two parts with equal weight: residents per church within a 15-minute walk, and population growth 2020–2025. Religion and poverty are not published by sangkat. <a href="#" data-go="about">How the data is built</a></div>'+body[j:]
body=rep(body,'District outlines</label>','Khan outlines</label>')
body=rep(body,'District names (when zoomed in)</label>','Khan names (when zoomed in)</label>')
body=rep(body,'LRT, MRT, Monorail, KTM Komuter and KLIA lines</label>','Royal Railway lines</label>')
body=rep(body,'<option value="ada">LRT, MRT and Monorail stations only</option>','<option value="ada">Phnom Penh Railway Station only</option>')
body=rep(body,'aria-label="Map of Greater Kuala Lumpur constituencies and churches"','aria-label="Map of Phnom Penh sangkats and churches"')
body=rep(body,'aria-label="Details of the selected church or constituency"','aria-label="Details of the selected church or sangkat"')
bad=[m.start() for m in re.finditer(r'Kuala|Klang|[Cc]onstituenc|Selangor|DOSM|Malaysia|Putrajaya|Bumiputera|Monorail|KTM|taman|church directory|Church directory',body)]
assert not bad,[body[x-80:x+60] for x in bad]
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
MEAS=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100), two parts','','Two parts, each ranked 0–100 across the NGAP sangkats with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, and population growth 2020–2025. Higher = a larger gap. Tap a sangkat for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap street and path network, 1,200 m, from the WorldPop 2025 grid. Every church counts the same','Churches and access'],
 beyond:['Residents with no church on this map within a 15-minute walk, %','%','1,200 m on the OpenStreetMap street and path network, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the sangkat, estimated 2025 residents. Read it with the walk measures','Churches and access'],
 pop:['Residents (estimate, 2025)','','WorldPop 2025 grid summed by sangkat and scaled to the National Institute of Statistics 2024 projection for Phnom Penh, 2,543,729','People'],
 dens:['Residents per square kilometre','','Estimated residents divided by sangkat area','People'],
 gro:['Population growth 2020–2025, %','%','WorldPop 2020 and 2025 grids (R2025A), by sangkat','People'],
 u15:['Children (under 15), %','%','WorldPop 2025 age groups, by sangkat','People'],
 o65:['Older people (65 and over), %','%','WorldPop 2025 age groups, by sangkat','People']};
""".replace('NGAP',f'{NG:,}')
a=a[:x]+MEAS+a[y:]
a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','gro','u15','o65'])")
a=rep(a,"k=='inc'?'RM '+Math.round(v).toLocaleString():k=='cppc'?(v>=100000?'100,000 or more':(Math.round(v/100)*100).toLocaleString()):","k=='ppc'?(v>=100000?'100,000 or more':(Math.round(v/100)*100).toLocaleString()):")
a=rep(a,"(k=='ppc'||k=='cppc')?'no listed church within a 15-minute walk'","k=='ppc'?'no listed church within a 15-minute walk'")
a=rep(a,"/* ---------- district figures (residents-weighted mean of constituency values) */","/* ---------- khan figures (residents-weighted mean of sangkat values) */")
a=rep(a,"const SGB=[[2.85,101.40],[3.32,101.82]];","const SGB=[[11.40,104.72],[11.72,105.02]];")
a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[2.4,101.0],[3.7,102.2]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[11.0,104.3],[12.1,105.4]]")
a=rep(a,"'Data: DOSM OpenDOSM (CC BY 4.0), WorldPop (CC BY 4.0), church directories, © OpenStreetMap contributors (ODbL)'","'Data: WorldPop (CC BY 4.0), OCHA COD-AB, Overture Maps (ODbL), © OpenStreetMap contributors (ODbL)'")
a=cut(a,"const PLACED={","};","const PLACED={building:'at the church building, as mapped on OpenStreetMap.',listing:'at the point of its online listing (Overture Maps). Usually close; a few hundred metres out is common.',area:'approximately: GCatholic marks this point as approximate.',street:'on its street.',none:'not placed on the map.'};")
a=rep(a,"g.fillText('Kuala Lumpur Churches and Klang Valley Data',x0+10,y0+20)","g.fillText('Phnom Penh Churches and City Data',x0+10,y0+20)")
a=rep(a,"(S.unit=='bor'?'Districts: ':'Constituencies: ')","(S.unit=='bor'?'Khans: ':'Sangkats: ')")
a=rep(a,"'churchmaps.org/kuala-lumpur · data '","'churchmaps.org/phnom-penh · data '")
a=rep(a,"a.download='kuala_lumpur_church_map.png'","a.download='phnom_penh_church_map.png'")
a=rep(a,"['#fb','District']","['#fb','Khan']")
a=rep(a,"(S.unit!='nta'?' (constituencies only)':'')","(S.unit!='nta'?' (sangkats only)':'')")
a=rep(a,"+' constituencies</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' sangkats</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' khans</button>")
a=rep(a,"(S.unit=='nta'?'Eight equal groups of constituencies.':'District figures are residents-weighted means of their constituencies.')","(S.unit=='nta'?'Eight equal groups of sangkats.':'Khan figures are residents-weighted means of their sangkats.')")
for old,new in [("' constituencies in the highest quarter on both","' sangkats in the highest quarter on both"),("' constituencies the two '","' sangkats the two '"),("Each dot is a constituency: first measure","Each dot is a sangkat: first measure"),("<b>Dark outline:</b> constituencies in the top fifth","<b>Dark outline:</b> sangkats in the top fifth")]:
    a=rep(a,old,new)
a=rep(a,"(ks||['chr','inc','beyond','cppc'])","(ks||['gro','u15','beyond','ppc'])")
x=a.index("'<dl><dt>Source</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
CARD=r"""'<dl><dt>Source</dt><dd>'+esc(c.src)+'</dd>'+(c.dn?'<dt>Denomination or network</dt><dd>'+esc(c.dn)+'</dd>':'')+(c.sub?'<dt>Type</dt><dd>'+esc(c.sub)+'</dd>':'')+'<dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.sk=='ov'?'not shown: online listings can give a home address':'not given in the records'))+'</dd><dt>Sangkat</dt><dd>'+(c.nt?esc(c.nt)+' · '+esc(c.b):'not placed')+'</dd>'+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'listed in the '+esc(c.src)+'; not checked on the street':c.sk=='ov'?'an online place listing (Overture Maps) in a church category, not checked on the street. Its denomination was read from its name or website where possible; it may have moved or closed':'a named Christian place of worship on OpenStreetMap'+(c.sk=='m'?', also listed in Overture Maps':'')+'. Its denomination was read from its name, tag or website where possible; it may have moved or closed')+'</dd></dl>'+
  """
a=a[:x]+CARD+a[y:]
a=rep(a,"(c.ti=='d'?'directory':'OpenStreetMap')","(c.ti=='d'?'GCatholic':c.sk=='ov'?'Overture Maps':'OpenStreetMap')")
a=rep(a,"encodeURIComponent('Kuala Lumpur')","encodeURIComponent('Phnom Penh')")
a=rep(a,"'<h3>Its constituency: '","'<h3>Its sangkat: '")
a=rep(a,"Attendance and finances are not published for Klang Valley churches","Attendance and finances are not published for Phnom Penh churches")
a=rep(a,"' in the middle Greater Kuala Lumpur constituency'","' in the middle Phnom Penh sangkat'")
a=rep(a,"<div class=\"tag\">'+(n.id[0]=='N'?'Selangor state constituency':'Federal Territory parliamentary constituency')+' · '+esc(n.b)+'</div>","<div class=\"tag\">Sangkat · Khan '+esc(n.b)+'</div>")
a=rep(a,"'<dl><dt>Residents, Census 2020</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(1)+' km²</dd>'+ntaRows(n,['dens','chr','bumi','chi','ind','frn','inc','pov','rent'])+'</dl>'","'<dl><dt>Residents, estimate 2025</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>Area</dt><dd>'+n.km2.toFixed(1)+' km²</dd>'+ntaRows(n,['dens','gro','u15','o65'])+'</dl>'")
a=rep(a,"<dt>Parts (0–100)</dt><dd>Christians per church '+gr[3][0]+' · lower income '+gr[3][1]+'</dd>","<dt>Parts (0–100)</dt><dd>residents per church '+gr[3][0]+' · growth '+gr[3][1]+'</dd>")
a=rep(a,"<button id=\"zoomnta\">Zoom to this constituency</button>","<button id=\"zoomnta\">Zoom to this sangkat</button>")
a=rep(a,"('+here.filter(o=>o.ti=='d').length+' from church directories, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)","('+here.filter(o=>o.p=='building').length+' at a mapped building, '+here.filter(o=>o.p!='building').length+' at an online listing point)")
a=rep(a,"and many independent and shop-office churches are not listed yet.</p>')+","and many Khmer congregations that meet in rented rooms have no online listing yet.</p>')+")
a=cut(a,"'<div class=\"ednote\">Residents, ethnic group, citizenship and housing","</div>'","'<div class=\"ednote\">Residents, growth and age: WorldPop 2020 and 2025 grids (R2025A), summed by sangkat and scaled to the 2024 projection of the National Institute of Statistics. Religion and poverty are not published by sangkat.</div>'")
a=rep(a,"['b','District'],['nt','Constituency']","['b','Khan'],['nt','Sangkat']")
a=rep(a,"'district','constituency'","'khan','sangkat'")
a=rep(a,"a.download='kuala_lumpur_churches.csv'","a.download='phnom_penh_churches.csv'")
a=rep(a,"$('#xst').options[2].textContent='LRT, MRT and Monorail stations only ('","$('#xst').options[2].textContent='Phnom Penh Railway Station only ('")
a=rep(a,"' Greater Kuala Lumpur churches with a source'","' Phnom Penh churches with a source'")
x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
a=a[:x]+open('/tmp/pp/build/site_text.js').read()+a[z:]
left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Kuala|Klang|Selangor|DOSM|Kawasanku|Putrajaya|Bumiputera|[Cc]onstituenc|Monorail|KTM|'RM |'cppc'|'chr'|'inc'|kuala",a)]
for l in left: print('LEFT',l)
assert not left
desc=f"Free map of {N:,} churches in Phnom Penh, Cambodia, with a public source, for churches, denominations, mission groups and researchers: Catholic, Anglican, Orthodox and Protestant churches from OpenStreetMap and Overture Maps, checked by hand, across {NA:,} sangkats in {NB} khans, with estimated residents, growth, walking access and a Church Presence Gap Index. Home gatherings are never shown."
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="DESC">
<link rel="canonical" href="https://churchmaps.org/phnom-penh/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Phnom Penh church map: {N:,} churches, by sangkat | ChurchMaps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="Map of {N:,} churches in Phnom Penh, by sangkat">
<meta property="og:description" content="DESC">
<meta property="og:url" content="https://churchmaps.org/phnom-penh/"><meta property="og:image" content="https://churchmaps.org/previews/phnom-penh.png"><meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">LD</script>
'''
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/phnom-penh/","url":"https://churchmaps.org/phnom-penh/","name":f"Map of {N:,} churches in Phnom Penh, by sangkat","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/phnom-penh/#dataset","name":"Phnom Penh Churches and City Data","url":"https://churchmaps.org/phnom-penh/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Phnom Penh, Cambodia"},"temporalCoverage":"2020/2026"}]}
head=head.replace('DESC',desc).replace('LD',json.dumps(ld))
page=head+style+body+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+a+'\n</script>\n<script src="../vendor/track.js" data-map="Phnom Penh"></script>\n</body>\n</html>\n'
os.makedirs(R+'phnom-penh/data',exist_ok=True)
open(R+'phnom-penh/index.html','w').write(page)
print('written',len(page))
PL={'building':'church building','listing':'online listing point (approximate)','area':'approximate','none':'not placed'}
with open(R+'phnom-penh/data/phnom_penh_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','denomination_or_network','other_names','tradition','source','address','khan','sangkat','placed','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['fm'],c['dn'],c['sub'],c['t'],c['src'],c['a'],c['b'],c['nt'],PL[c['p']],c['w'],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'family':c['fm'],'denomination_or_network':c['dn'],'khan':c['b'],'sangkat':c['nt'],'placed':PL[c['p']],'source':c['src'],'website':c['w']},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'phnom-penh/data/phnom_penh_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','gro','u15','o65','ch','ppc','beyond','gap']
with open(R+'phnom-penh/data/phnom_penh_sangkats.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['sangkat_code','sangkat','khan','area_km2','residents_2025_est','residents_per_km2','growth_2020_2025_pct','under15_pct','over65_pct','churches_per_10000','residents_per_church_15min','no_church_15min_pct','gap_index','gap_rank','gap_rank_p5','gap_rank_p95','part_residents_per_church','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*5)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
