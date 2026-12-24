# Kabul page = live riyadh/index.html transformed; every replacement must match exactly once (or the stated count)
import json,re,os,csv,sys
R=sys.argv[1] if len(sys.argv)>1 else '/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/kb/D.json'))
def r4(o):
    if isinstance(o,float):return round(o,4)
    if isinstance(o,list):return [r4(v) for v in o]
    return o
for f in D['nta']['features']+D['boro']:f['geometry']['coordinates']=r4(f['geometry']['coordinates'])
s=open(R+'riyadh/index.html').read()
i=s.index('const D=');j=s.index('\n',i)
head,app=s[:i],s[j:]
def rep(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:100]);return t.replace(a,b)
NT=len(D['nta']['features']);NRES=sum(f['properties']['res'] for f in D['nta']['features']);NC=len(D['cong'])
road=sorted((f['properties']['m']['road'][0],f['properties']['m']['pop'][0]) for f in D['nta']['features'] if f['properties']['res'])
tot=sum(p for _,p in road);c=0
for r,p in road:
    c+=p
    if c>=tot/2:MR=round(r);break
desc=f"Free map of Kabul's 22 districts and {NT:,} small cells with residents, density, growth since 2020 and road distance to the nearest public church, in Peshawar, Pakistan. Kabul has no public church. Sourced, with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/kabul/","url":"https://churchmaps.org/kabul/","name":"Map of Kabul districts and the nearest public churches","inLanguage":"en","dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/kabul/#dataset","name":"Kabul Data and the Nearest Churches","url":"https://churchmaps.org/kabul/","description":desc,"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Kabul, Afghanistan"},"temporalCoverage":"2020/2026"}]}
newhead=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/kabul/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Kabul and the nearest churches abroad: districts, residents and distance | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Kabul districts and the nearest public churches">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/kabul/"><meta property="og:image" content="https://churchmaps.org/previews/kabul.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
k=head.index('application/ld+json');k=head.index('</script>',k)+len('</script>\n')
head=newhead+head[k:]
b=head.index('<body');style,u=head[:b],head[b:]
u=re.sub(r'<noscript>.*?</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Kabul Data and the Nearest Churches</h1><p>A free, open map of Kabul, the capital of Afghanistan, where there is no church building open to the public. It shows the city's 22 districts and {NT:,} small cells by estimated residents (WorldPop 2025, {D['wp']:,} people; the official NSIA estimate for Kabul city is {D['nsia']:,}), density, change since 2020 and road distance to the nearest public church, St John's Cathedral in Peshawar, Pakistan, about {MR} km away by road through the Torkham border crossing. It lists {NC} public churches in Pakistan, Uzbekistan and Tajikistan and never shows private gatherings.</p><p>The interactive map needs JavaScript.</p><p>Also: <a href="/tehran/">Tehran church map</a> · <a href="/karachi/">Karachi church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''',u,count=1,flags=re.S)
u=rep(u,'Riyadh Data and <em>the Nearest Churches</em>','Kabul Data and <em>the Nearest Churches</em>')
u=rep(u,'census-based, with stated gaps · 23 December 2026','grid-based, with stated gaps · 23 December 2026')
u=re.sub(r'<div class="notice" role="note">.*?</div>','<div class="notice" role="note"><b>No public church in Kabul.</b> Afghanistan has no church building open to the public, so this map counts none in the city. It shows where Kabul\'s people live and how far they are from the <span id="ntot"></span> nearest public churches, in Pakistan, Uzbekistan and Tajikistan. Private gatherings are never shown.</div>',u,count=1,flags=re.S)
u=rep(u,'Saudi Arabia has no public church building. These are the nearest public churches outside the country, about 400 to 550 km from Riyadh.','Afghanistan has no public church building. These are the nearest public churches outside the country, about 225 to 450 km from Kabul.')
u=rep(u,"straight-line distance from the middle of Riyadh's residents.","straight-line distance from the middle of Kabul's residents.")
u=rep(u,'<h2>Riyadh data: colour the districts</h2>','<h2>Kabul data: colour the cells</h2>')
u=re.sub(r'Colour the \d+ districts with residents by',f'Colour the {NRES:,} cells with residents by',u,count=1)
u=rep(u,'Outlines the districts in the highest quarter','Outlines the cells in the highest quarter')
u=re.sub(r'<option value="nta">\d+ districts</option><option value="bor">5 sectors \(residents-weighted\)</option>',f'<option value="nta">{NT:,} cells (about 0.74 km² each)</option><option value="bor">22 city districts (residents-weighted)</option>',u,count=1)
u=re.sub(r'<div class="hint">Point at a district to see its name\..*?</div>','<div class="hint">Point at a cell to see its district. Tap it for its numbers. Kabul has no church and no district figures on religion, ethnicity or income, so the London Church Presence Gap Index cannot be built here. <a href="#" data-go="about">How the data is built</a></div>',u,count=1,flags=re.S)
u=rep(u,'Community colours turn half see-through','Cell colours turn half see-through')
u=rep(u,'> Sector outlines</label>','> District outlines</label>')
u=rep(u,'> Sector names (when zoomed in)</label>','> District names (when zoomed in)</label>')
u=rep(u,'Fade districts with few or no residents','Fade cells with few or no residents')
u=re.sub(r'<h2 style="margin-top:16px">Transport</h2>.*?(<select id="xnh")','<input type="checkbox" id="xsub" hidden><select id="xst" hidden aria-hidden="true"><option value="none"></option><option value="all"></option><option value="ada"></option></select>\n      <div class="hint">Kabul has no metro or rail line. Roads: OpenStreetMap.</div>\n      \\1',u,count=1,flags=re.S)
u=rep(u,'aria-label="Map of Riyadh districts"','aria-label="Map of Kabul districts"')
u=rep(u,'aria-label="Details of the selected church or district"','aria-label="Details of the selected church or cell"')
u=rep(u,'There is no public church in Riyadh. This table lists the nearest public churches outside Saudi Arabia.','There is no public church in Kabul. This table lists the nearest public churches outside Afghanistan.')
assert 'Riyadh' not in u and 'Saudi' not in u and 'Metro' not in u,[m.start() for m in re.finditer('Riyadh|Saudi|Metro',u)]
# ---- app
a=app
x=a.index('const MEAS={');y=a.index('const PCT=')
a=a[:x]+r"""const MEAS={none:['No colour (plain map)'],
 road:['Road distance to the nearest public church, km','km','From the centre of the cell to the nearest public church outside Afghanistan, along the OpenStreetMap road network through the Torkham border crossing (one-way roads respected). For every cell this is St John\'s Cathedral in Peshawar, Pakistan. Torkham is an international border: a passport and a Pakistani visa are needed','Distance to church'],
 line:['Straight-line distance to the nearest public church, km','km','As the crow flies, from the centre of the cell to the nearer of the two public churches mapped in Peshawar, Pakistan','Distance to church'],
 pop:['Residents (2025 estimate)','','WorldPop R2025A constrained 100 m population grid for 2025, summed over each cell of about 0.74 km². A modelled estimate, not a count: Afghanistan has had no census since 1979','People'],
 dens:['Residents per km²','','Estimated residents divided by the area of the cell, including hills, farmland, airport and open land','People'],
 chg:['Change in residents, 2020 to 2025','%','WorldPop R2025A grids for 2020 and 2025 (same method), cell by cell. Blank where fewer than 200 people live','People']};
"""+a[y:]
a=rep(a,"const PCT=new Set(['met1'])","const PCT=new Set(['chg'])")
a=rep(a,"PCT.has(k)?v.toFixed(1)+'%'","PCT.has(k)?(v>0?'+':'')+v.toFixed(1)+'%'")
a=rep(a,"const SGB=[[24.42,46.45],[25.05,47.0]],ABROAD=[[24.4,46.4],[29.5,51.7]];","const SGB=[[34.38,68.95],[34.72,69.42]],ABROAD=[[33.6,66.9],[38.9,71.9]];")
a=rep(a,"maxBounds:[[20.5,42.5],[32.5,55.5]]","maxBounds:[[29.5,60.5],[42.5,77.5]]")
a=re.sub(r"map\.attributionControl\.addAttribution\('Data:[^']*'\);","map.attributionControl.addAttribution('Data: WorldPop R2025A (CC BY 4.0), NSIA, Wikipedia, © OpenStreetMap contributors (ODbL)');",a,count=1)
a=re.sub(r"const SITES=\[.*?\];","const SITES=[['Peshawar · 2 churches',34.0021,71.551,'Pakistan','right'],['Termez · 1 church',37.2259,67.2697,'Uzbekistan','left'],['Dushanbe · 2 churches',38.5593,68.8127,'Tajikistan','top']];",a,count=1,flags=re.S)
a=rep(a,"['#fb','Sector']","['#fb','Country']")
a=rep(a,"(S.unit=='bor'?'Sectors: ':'Districts: ')","(S.unit=='bor'?'Districts: ':'Cells: ')")
a=rep(a,"Riyadh Data and the Nearest Churches","Kabul Data and the Nearest Churches")
a=rep(a,"(communities only)","(cells only)")
a=rep(a,"' districts</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' sectors</button>","' cells</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>")
a=rep(a,"Eight equal groups of districts.","Eight equal groups of cells.")
a=rep(a,"Sector figures are residents-weighted means of their districts.","District figures are residents-weighted means of their cells.")
a=rep(a,"Dark outline: the '+Q2.hi.size+' districts in the highest","Dark outline: the '+Q2.hi.size+' cells in the highest")
a=rep(a,"Across '+Q2.P.length+' districts the two","Across '+Q2.P.length+' cells the two")
a=rep(a,"a public church building outside Saudi Arabia","a public church building outside Afghanistan")
a=rep(a,"<dt>From Riyadh</dt>","<dt>From Kabul</dt>")
a=rep(a,"from the middle of Riyadh’s residents","from the middle of Kabul’s residents")
a=rep(a,"c.id=='BH2'","c.id=='PK2'")
a=rep(a,"encodeURIComponent('Riyadh')","encodeURIComponent('Kabul')")
a=rep(a,"Only public church buildings outside Saudi Arabia are listed. This map never shows private or unofficial Christian gatherings in Saudi Arabia, and asks readers not to send any.","Only public church buildings outside Afghanistan are listed. This map never shows private or unofficial Christian gatherings in Afghanistan, and asks readers not to send any.")
a=rep(a,"in the middle Riyadh district","in the middle Kabul cell")
a=rep(a,"km by road from the middle Riyadh district","km by road from the middle Kabul cell")
a=rep(a,"District · '+esc(n.b)+' sector</div>","Cell · '+esc(n.b)+'</div>")
a=rep(a,'<span dir="rtl" lang="ar"','<span dir="rtl" lang="fa"',2)
a=rep(a,"'<h3>Transport</h3><dl>'+ntaRows(n,['metro','met1'])+'</dl>'","'<h3>Growth</h3><dl>'+ntaRows(n,['chg'])+'</dl>'")
a=rep(a,"Zoom to this district","Zoom to this cell")
a=re.sub(r"<h3>Churches here: none</h3><p class=\"hint\">Saudi Arabia.*?</p>","<h3>Churches here: none</h3><p class=\"hint\">Afghanistan has no public church building. The nearest are in Peshawar, Pakistan, about 225 km away in a straight line. This map does not show, and does not try to find, private Christian gatherings.</p>",a,count=1,flags=re.S)
a=rep(a,"No figures on religion, nationality or income are published for Riyadh’s districts","No figures on religion, ethnicity or income are published for Kabul’s districts")
a=rep(a,"desert, wadi, industrial, airport or reserve land.","hills, farmland, airport, military or open land.")
a=rep(a,"Straight-line km from Riyadh","Straight-line km from Kabul")
a=rep(a,"public churches outside Saudi Arabia (none in Riyadh)","public churches outside Afghanistan (none in Kabul)")
a=rep(a,"straight_km_from_riyadh","straight_km_from_kabul")
a=a.replace("riyadh_","kabul_").replace("churchmaps.org/riyadh","churchmaps.org/kabul")
a=rep(a,"No public church in Riyadh: the ","No public church in Kabul: the ")
a=rep(a,'data-map="Riyadh"','data-map="Kabul"')
a=rep(a,"[[24.45,46.5],[25.0,46.98]]","[[34.43,69.02],[34.64,69.32]]")
x=a.index('function findings(){');y=a.index('/* ---------- views')
a=a[:x]+open('/tmp/kb/build/fa_kb.js').read()+'\n'+a[y:]
left=[m.group(0) for m in re.finditer(r".{0,40}(Riyadh|Saudi|Bahrain|Qatar|Kuwait|GASTAT|Kontur|sector).{0,40}",a)]
print('left:',left)
page=style+u+'const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';'+a
# the leaflet+script start sits in u's tail? (head ended right before 'const D=') -> fine
os.makedirs(R+'kabul/data',exist_ok=True)
open(R+'kabul/index.html','w').write(page)
with open(R+'kabul/data/kabul_nearest_churches_abroad.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','country','where','straight_km_from_kabul','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],c['b'],c['a'],c['km'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:c[k] for k in ('id','n','fm','t','b','a','km','w')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open(R+'kabul/data/kabul_nearest_churches_abroad.geojson','w'),ensure_ascii=False)
with open(R+'kabul/data/kabul_cells.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['cell_id','h3_cell','name','district','district_fa','residents_2025_estimate','residents_per_km2','change_2020_2025_pct','area_km2','road_km_nearest_public_church','nearest_public_church_by_road','straight_km_nearest_public_church','centre_lat','centre_lon'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m']
        w.writerow([p['id'],p['code'],p['n'],p['b'],p['ar'],m['pop'][0],m['dens'][0],m['chg'][0],p['km2'],m['road'][0],p['site'],m['line'][0],p['pc'][0],p['pc'][1]])
with open(R+'kabul/data/kabul_districts.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['district','district_fa','cells','residents_2025_worldpop','residents_2020_worldpop','official_projection_2020_cso','area_km2','road_km_nearest_public_church_resident_weighted'])
    for r in D['dist']: w.writerow([r['n'],r['fa'],r['cells'],r['hexp'],r['wp20'],r['cso'] or '',r['km2'],r['road']])
print('ok',len(page))
