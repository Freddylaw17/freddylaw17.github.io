# Build sanaa/index.html from the live riyadh/index.html (same template: no public church, churches abroad, distance).
# Every replacement must match the expected number of times. Run from the repository root.
import json,re,csv,os,sys,math
D=json.load(open('/tmp/sa/work/D.json'))
s=open('riyadh/index.html').read()
i=s.index('const D=');j=s.index(';\n',i)
head,app=s[:i],s[j+2:]
NT=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NC=len(D['cong'])
POP=D['census'];C=sorted(D['cong'],key=lambda c:c['km'])
# district land area for the findings table
from shapely.geometry import shape
D['km2']={b['properties']['n']:round(shape(b['geometry']).area*(111.32**2)*math.cos(math.radians(15.37)),1) for b in D['boro']}
def rep(t,a,b,n=1):
    c=t.count(a)
    if c!=n: sys.exit('match %d (want %d): %s'%(c,n,a[:120]))
    return t.replace(a,b)
def sub(t,pat,b,n=1):
    t2,c=re.subn(pat,lambda m:b,t,flags=re.S)
    if c!=n: sys.exit('re match %d (want %d): %s'%(c,n,pat[:120]))
    return t2
desc=f"Free map of Sana'a's {NT} areas in 10 districts with 2025 residents, density, displaced people and distance to the nearest public church. Sana'a has no public church; the nearest are in Eritrea, Djibouti and Oman."
# ---- head
h=head
h=sub(h,r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">')
h=rep(h,'<link rel="canonical" href="https://churchmaps.org/riyadh/">','<link rel="canonical" href="https://churchmaps.org/sanaa/">')
h=sub(h,r'<title>.*?</title>',"<title>Sana'a and the nearest churches abroad: areas, residents and distance | Church Maps</title>")
h=sub(h,r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="Sana\'a areas and the nearest public churches">')
h=sub(h,r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{desc}">')
h=rep(h,'<meta property="og:url" content="https://churchmaps.org/riyadh/"><meta property="og:image" content="https://churchmaps.org/previews/riyadh.png">','<meta property="og:url" content="https://churchmaps.org/sanaa/"><meta property="og:image" content="https://churchmaps.org/previews/sanaa.png">')
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/sanaa/","url":"https://churchmaps.org/sanaa/","name":"Map of Sana'a areas and the nearest public churches","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/sanaa/#dataset","name":"Sana'a Data and the Nearest Churches","url":"https://churchmaps.org/sanaa/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Sana'a, Yemen"},"temporalCoverage":"2025/2026"}]}
h=sub(h,r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>')
bi=h.index('<body')
hh,u=h[:bi],h[bi:]
u=sub(u,r'<noscript>.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Sana'a Data and the Nearest Churches</h1><p>A free, open map of Sana'a, the capital of Yemen, where no church building is open for public worship. It shows the city's {NT} areas in 10 districts by estimated residents (2025 estimate of {POP:,} including displaced people, Yemen Population Taskforce, shared out by the WorldPop grid), density and straight-line distance to the nearest public church, in Assab, Eritrea, about {C[0]['km']} km across the Red Sea. It lists {NC} public churches in Eritrea, Djibouti and Oman and never shows private gatherings.</p><p>The interactive map needs JavaScript.</p><p>Also: <a href="/riyadh/">Riyadh map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
u=rep(u,'Riyadh Data and <em>the Nearest Churches</em>',"Sana\u2019a Data and <em>the Nearest Churches</em>")
u=rep(u,'census-based, with stated gaps · 23 December 2026','estimate-based, with stated gaps · 23 December 2026')
u=sub(u,r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>No public church in Sana\u2019a.</b> No church building in the city is open for public worship, so this map counts none. It shows where Sana\u2019a\u2019s people live and how far they are from the <span id="ntot"></span> nearest public churches, in Eritrea, Djibouti and Oman. Private gatherings are never shown.</div>')
u=rep(u,'<p class="hint">Saudi Arabia has no public church building. These are the nearest public churches outside the country, about 400 to 550 km from Riyadh.',f'<p class="hint">Sana\u2019a has no church open for public worship. These are the nearest public churches outside Yemen, about {C[0]["km"]} to {C[-1]["km"]:,} km from the city in a straight line.')
u=rep(u,"its straight-line distance from the middle of Riyadh's residents.","its straight-line distance from the middle of Sana\u2019a\u2019s residents.")
u=rep(u,'<h2>Riyadh data: colour the districts</h2>','<h2>Sana\u2019a data: colour the areas</h2>')
u=rep(u,'Colour the 172 districts with residents by',f'Colour the {NRES} areas with residents by')
u=rep(u,'Outlines the districts in the highest quarter','Outlines the areas in the highest quarter')
u=rep(u,'<option value="nta">189 districts</option><option value="bor">5 sectors (residents-weighted)</option>',f'<option value="nta">{NT} areas</option><option value="bor">10 districts (residents-weighted)</option>')
u=rep(u,'Point at a district to see its name. Tap it for its numbers. Riyadh has no church and no district figures on religion, income or nationality, so the London Church Presence Gap Index cannot be built here.','Point at an area to see its name. Tap it for its numbers. Sana\u2019a has no public church and no area figures on religion or income, so the London Church Presence Gap Index cannot be built here.')
u=rep(u,'Community colours turn half see-through.','Area colours turn half see-through.')
u=rep(u,'<label class="chk"><input type="checkbox" id="xbor" checked> Sector outlines</label>','<label class="chk"><input type="checkbox" id="xbor" checked> District outlines</label>')
u=rep(u,'<label class="chk"><input type="checkbox" id="xlab" checked> Sector names (when zoomed in)</label>','<label class="chk"><input type="checkbox" id="xlab" checked> District names (when zoomed in)</label>')
u=rep(u,'Fade districts with few or no residents','Fade areas with few or no residents')
u=sub(u,r'<h2 style="margin-top:16px">Transport</h2>.*?(<select id="xnh")','<input type="checkbox" id="xsub" hidden><select id="xst" hidden aria-hidden="true"><option value="none"></option><option value="all"></option><option value="ada"></option></select>\n      \\1')
u=u.replace('<input type="checkbox" id="xsub" hidden><select id="xst" hidden aria-hidden="true"><option value="none"></option><option value="all"></option><option value="ada"></option></select>\n      \\1','<input type="checkbox" id="xsub" hidden><select id="xst" hidden aria-hidden="true"><option value="none"></option><option value="all"></option><option value="ada"></option></select>\n      <select id="xnh"')
u=rep(u,'aria-label="Map of Riyadh districts"','aria-label="Map of Sana\u2019a areas"')
u=rep(u,'aria-label="Details of the selected church or district"','aria-label="Details of the selected church or area"')
u=rep(u,'There is no public church in Riyadh. This table lists the nearest public churches outside Saudi Arabia.','There is no public church in Sana\u2019a. This table lists the nearest public churches outside Yemen.')
h=hh+u
# ---- app
a=app
NOTE_POP=f"Yemen Population Taskforce (CSO, UNFPA, IOM, OCHA) 2025 \\u201ccurrent estimated population\\u201d for each of the 10 districts, including displaced people ({POP:,} in all), shared out over the areas by the WorldPop 2025 population grid (100 m cells). A modelled estimate, not a count"
i0=a.index('const MEAS={');i1=a.index('const PCT=')
a=a[:i0]+r"""const MEAS={none:['No colour (plain map)'],
 line:['Straight-line distance to the nearest public church, km','km','As the crow flies, from the middle of the area\'s residents to the nearest public church outside Yemen. For every area this is in Assab, Eritrea, across the Red Sea. There is no road route','Distance to church'],
 pop:['Residents (2025 estimate)','','"""+NOTE_POP+r"""','People'],
 dens:['Residents per km²','','Estimated residents divided by the land area of the area, including farmland, hills and the airport','People'],
 idp:['Displaced people per 100 residents (district figure)','','Displaced people (IDPs) living in the district per 100 residents, Yemen Population Taskforce 2025. One figure for the whole district, shown on each of its areas','People']};
"""+a[i1:]
a=rep(a,"const PCT=new Set(['met1']),SURVEY=new Set();","const PCT=new Set(),SURVEY=new Set();")
a=rep(a,"sort:'n',m:'road',","sort:'n',m:'dens',")
a=rep(a,"if(S.m!='road')p.set('m',S.m);","if(S.m!='dens')p.set('m',S.m);")
a=rep(a,"'Data: GASTAT 2022 census (via citypopulation.de), Kontur population, Saudi National Address districts, Wikipedia, © OpenStreetMap contributors (ODbL)'","'Data: Yemen Population Taskforce 2025, OCHA COD-AB, WorldPop, Wikipedia, GCatholic, © OpenStreetMap contributors (ODbL)'")
a=rep(a,"const SGB=[[24.42,46.45],[25.05,47.0]],ABROAD=[[24.4,46.4],[29.5,51.7]];","const SGB=[[15.27,44.12],[15.62,44.42]],ABROAD=[[11.2,38.6],[17.6,54.6]];")
a=sub(a,r"maxBounds:\[\[20\.5,42\.5\],\[32\.5,55\.5\]\]","maxBounds:[[7.5,34.5],[22.5,58.5]]")
i0=a.index('const SITES=[');i1=a.index('const siteLayer=')
a=a[:i0]+"const SITES=[['Assab, Eritrea · 2 churches',13.012,42.74,'Eritrea','left'],['Asmara, Eritrea · 5 churches',15.338,38.94,'Eritrea','top'],['Djibouti · 2 churches',11.6,43.15,'Djibouti','bottom'],['Salalah, Oman · 2 churches',17.031,54.157,'Oman','top']];\n"+a[i1:]
a=rep(a,"const km=Math.min(...D.cong.filter(c=>c.b==t[3]).map(c=>c.km));m.bindTooltip(esc(t[0])+' · '+km+' km',{permanent:true,direction:t[4],offset:t[4]=='top'?[0,-8]:t[4]=='bottom'?[0,8]:[10,0],",
 "const km=Math.min(...D.cong.filter(c=>Math.abs(c.la-t[1])<.3&&Math.abs(c.lo-t[2])<.3).map(c=>c.km));m.bindTooltip(esc(t[0])+' · '+km+' km',{permanent:true,direction:t[4],offset:t[4]=='top'?[0,-8]:t[4]=='bottom'?[0,8]:t[4]=='left'?[-10,0]:[10,0],")
a=rep(a,"(S.unit=='bor'?'Sectors: ':'Districts: ')","(S.unit=='bor'?'Districts: ':'Areas: ')")
a=rep(a,"g.fillText('Riyadh Data and the Nearest Churches',x0+10,y0+20);","g.fillText('Sana\\u2019a Data and the Nearest Churches',x0+10,y0+20);")
a=rep(a,"'churchmaps.org/riyadh · data '","'churchmaps.org/sanaa · data '")
a=rep(a,"a.download='riyadh_church_map.png'","a.download='sanaa_church_map.png'")
a=rep(a,"function fit(){map.fitBounds(SMALL?[[24.45,46.5],[25.0,46.98]]:ntaLayer.getBounds(),","function fit(){map.fitBounds(SMALL?[[15.28,44.13],[15.48,44.30]]:ntaLayer.getBounds(),")
a=rep(a,"'Eight equal groups of districts.':'Sector figures are residents-weighted means of their districts.'","'Eight equal groups of areas.':'District figures are residents-weighted means of their areas.'")
a=rep(a,"' districts in the highest quarter on both. Across '+Q2.P.length+' districts the two '","' areas in the highest quarter on both. Across '+Q2.P.length+' areas the two '")
a=rep(a,"+NT.filter(n=>n.res).length+' districts</button>","+NT.filter(n=>n.res).length+' areas</button>")
a=rep(a,"aria-label=\"Each dot is a district:","aria-label=\"Each dot is an area:")
a=rep(a,"<dt>From Riyadh</dt><dd>'+c.km+' km in a straight line from the middle of Riyadh’s residents'+(c.id=='BH2'?'; about '+Math.round(medOf('road'))+' km by road from the middle Riyadh district':'')+'</dd>","<dt>From Sana’a</dt><dd>'+c.km+' km in a straight line from the middle of Sana’a’s residents</dd>")
a=rep(a,"encodeURIComponent('Riyadh')","encodeURIComponent('Sanaa')")
a=rep(a,"Only public church buildings outside Saudi Arabia are listed. This map never shows private or unofficial Christian gatherings in Saudi Arabia, and asks readers not to send any.","Only public church buildings outside Yemen are listed. This map never shows private or unofficial Christian gatherings in Yemen, and asks readers not to send any.")
a=rep(a,"' in the middle Riyadh district')","' in the middle Sana’a area')")
i0=a.index('function openNta(n,l){');i1=a.index("$('#card').addEventListener('click'")
a=a[:i0]+r"""function openNta(n,l){S.sel=null;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">Area · '+esc(n.b)+' district</div><h2>'+esc(n.n)+' <span dir="rtl" lang="ar" style="font-weight:500">'+esc(n.ar)+'</span></h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents (estimate)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens'])+'<dt>Area</dt><dd>'+n.km2.toLocaleString()+' km²</dd>'+ntaRows(n,['idp'])+'</dl>'+
   '<h3>Distance to a public church</h3><dl><dt>Nearest</dt><dd>'+esc(n.site)+'</dd>'+ntaRows(n,['line'])+'</dl>'+
   '<div class="acts"><button id="zoomnta">Zoom to this area</button></div>'+
   '<h3>Churches here: none</h3><p class="hint">No church building in Sana’a is open for public worship. The nearest public churches are in Eritrea, Djibouti and Oman. This map does not show, and does not try to find, private Christian gatherings.</p>'+
   '<div class="ednote">The area is drawn for this map around a named place in OpenStreetMap; the English spelling is a rough transliteration. Resident numbers are a modelled estimate (Method).</div>':'<p>Few or no residents (fewer than 100 estimated): farmland, hills, airport or open land.</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
"""+a[i1:]
a=rep(a,"['km','Straight-line km from Riyadh']","['km','Straight-line km from Sana’a']")
a=rep(a,"$('#tcount').textContent=rows.length.toLocaleString()+' public churches outside Saudi Arabia (none in Riyadh)';","$('#tcount').textContent=rows.length.toLocaleString()+' public churches outside Yemen (none in Sana’a)';")
a=rep(a,"'straight_km_from_riyadh'","'straight_km_from_sanaa'")
a=rep(a,"a.download='riyadh_nearest_churches_abroad.csv'","a.download='sanaa_nearest_churches_abroad.csv'")
i0=a.index('function findings(){');i1=a.index('/* ---------- views, panels')
a=a[:i0]+open('/tmp/sa/build/find_about.js').read()+"\n"+a[i1:]
a=rep(a,"$('#abouthead').textContent='No public church in Riyadh: the '+D.cong.length+' nearest public churches abroad';","$('#abouthead').textContent='No public church in Sana’a: '+D.cong.length+' of the nearest public churches abroad';")
a=rep(a,'data-map="Riyadh"','data-map="Sanaa"')
D2=dict(D)
page=h+'const D='+json.dumps(D2,separators=(',',':'),ensure_ascii=False)+';\n'+a
for w in ['Riyadh','Saudi','Bahrain','Kuwait','Metro','metro','road','sector','Sector']:
    print(w,page[len(h)-len(u):].count(w) if False else len(re.findall(w,page[head.index('<body'):])))
os.makedirs('sanaa/data',exist_ok=True)
open('sanaa/index.html','w').write(page)
with open('sanaa/data/sanaa_nearest_churches_abroad.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','country','where','straight_km_from_sanaa','website','sources','latitude','longitude'])
    for c in C: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['a'],c['km'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:c[k] for k in ('id','n','fm','t','b','a','km','w')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in C]}
json.dump(gj,open('sanaa/data/sanaa_nearest_churches_abroad.geojson','w'),ensure_ascii=False)
with open('sanaa/data/sanaa_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','area','area_ar','district','district_pcode','residents_estimate_2025','area_km2','residents_per_km2','district_idp_per_100','straight_km_nearest_public_church','nearest_public_church','origin_lat','origin_lon'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p['ar'],p['b'],p['code'],m['pop'][0],p['km2'],m['dens'][0],m['idp'][0],m['line'][0],p['site'],p['pc'][0],p['pc'][1]])
print('page bytes',len(page))
# --- second pass on visible leftovers
p=open('sanaa/index.html').read()
for x,y in [("<dd>a public church building outside Saudi Arabia</dd>","<dd>a public church building outside Yemen</dd>"),
            ("+BORO.length+' sectors</button>","+BORO.length+' districts</button>"),
            ("['#fb','Sector']","['#fb','Country']"),
            ("' (communities only)'","' (areas only)'")]:
    p=rep(p,x,y)
open('sanaa/index.html','w').write(p)
print('pass2 ok')
# --- country outlines (Natural Earth 1:50m, public domain) for the view abroad; layout of the abroad view
p=open('sanaa/index.html').read()
CT=json.load(open('/tmp/sa/work/ctry.json'))
p=rep(p,"const D={","const D={\"ctry\":"+json.dumps(CT,separators=(',',':'))+",")
p=rep(p,"const LY=D.lay;","map.createPane('pctry').style.zIndex=150;L.geoJSON({type:'FeatureCollection',features:D.ctry},{pane:'pctry',interactive:false,style:f=>({color:'#a9a495',weight:1,fillColor:f.properties.n=='Yemen'?'#f4f2ec':'#e7e4da',fillOpacity:1})}).addTo(map);\nconst LY=D.lay;")
p=rep(p,"function abroad(){map.fitBounds(ABROAD,{paddingTopLeft:[SMALL?20:330,50],paddingBottomRight:[SMALL?110:150,SMALL?110:40]})}","function abroad(){map.fitBounds(ABROAD,{paddingTopLeft:[SMALL?20:360,50],paddingBottomRight:[SMALL?60:60,SMALL?150:60]})}")
p=rep(p,"['Assab, Eritrea · 2 churches',13.012,42.74,'Eritrea','left']","['Assab, Eritrea · 2 churches',13.012,42.74,'Eritrea','top']")
p=rep(p,"['Djibouti · 2 churches',11.6,43.15,'Djibouti','bottom']","['Djibouti · 2 churches',11.6,43.15,'Djibouti','right']")
p=rep(p,"WorldPop (University of Southampton), Global 2015\\u20132030 population, R2025A, CC BY 4.0.","WorldPop (University of Southampton), Global 2015\\u20132030 population, R2025A, CC BY 4.0. Country outlines: Natural Earth (public domain).")
open('sanaa/index.html','w').write(p)
print('pass3 ok')
