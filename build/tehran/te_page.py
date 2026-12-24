# Build tehran/index.html from the live baghdad/index.html (same template: areas, districts, access measures, no Gap Index).
# Run from repo root: python3 /tmp/te/build/te_page.py
import json,re,os,csv,datetime
R='./';W='/tmp/te/work/'
s=open('baghdad/index.html').read()
D=json.load(open(W+'D.json'))
N=len(D['cong']);NA=len(D['nta']['features']);NB=len(D['boro'])
ISO='2026-12-23'
i=s.index('const D=');j=s.index('\n',i)
s=s[:i]+'const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';'+s[j:]
def r(a,b,n=None):
    global s
    c=s.count(a)
    assert c>0,a[:120]
    if n is not None: assert c==n,(c,a[:120])
    s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i)+len(b);s=s[:i]+new+s[j:]
# ---- head
desc=f"Free map of {N} church buildings of Tehran's recognised Armenian, Assyrian and Chaldean communities and other historic churches, checked by hand, across {NA} neighbourhoods of the City of Tehran, with 2025 population estimates and walking access."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":"https://churchmaps.org/tehran/","url":"https://churchmaps.org/tehran/","name":f"Map of {N} Tehran churches, by neighbourhood","inLanguage":"en","dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/tehran/#dataset","name":"Tehran Churches and Tehran Data","url":"https://churchmaps.org/tehran/","description":desc,"version":"1.0","dateModified":ISO,"datePublished":ISO,"inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"City of Tehran, Iran"},"temporalCoverage":"2020/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/tehran/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Tehran church map: {N} historic churches by neighbourhood | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of {N} Tehran churches, by neighbourhood">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/tehran/"><meta property="og:image" content="https://churchmaps.org/previews/tehran.png"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
k=s.index('<style>');s=head+s[k:]
# ---- noscript
cut('<noscript>','</noscript>',f'''<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Tehran Churches and Tehran Data</h1><p>A free, open map of {N} church buildings in the City of Tehran, each checked by hand: the Armenian Apostolic churches of the Armenian Diocese of Tehran, the Assyrian Church of the East, the Chaldean, Armenian and Latin Catholic churches, and the historic Russian and Greek Orthodox churches. Every church shown is already publicly documented in Wikidata, Wikipedia, GCatholic or OpenStreetMap. It covers the city in {NA} areas, its neighbourhoods (mahalleh) in 22 municipal districts. Area colours show estimated residents in 2025, growth since 2020 and walking distance to the churches shown.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.</p><p>Also: <a href="/london/">London church map</a> · <a href="/baghdad/">Baghdad church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>''')
r('Baghdad Churches and <em>Baghdad Data</em>','Tehran Churches and <em>Tehran Data</em>',1)
# ---- notice
cut('<div class="notice" role="note">','</div>',f'<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> church buildings are shown: <span id="ns"></span> placed from OpenStreetMap and <span id="no"></span> from Wikidata<span id="nd" hidden></span>, each checked by hand. Only church buildings of Iran\u2019s recognised Armenian and Assyrian communities and other historic churches that are already publicly documented are shown. Nothing else is shown or counted. Please do not send details of any other gathering.</div>')
r('<option value="o">Overture Maps places</option>','<option value="w">Wikidata</option>',1)
r('<option value="listed">At the point in the open places data</option>','<option value="listed">At the point given in Wikidata</option>',1)
r('Colour the 517 areas by','Colour the 374 areas by')
r('<option value="nta">517 areas (mahallas)</option><option value="bor">7 districts (residents-weighted)</option>',f'<option value="nta">{NA} areas (neighbourhoods)</option><option value="bor">{NB} municipal districts (residents-weighted)</option>')
r("There is no Church Presence Gap Index on this map: Baghdad\u2019s Christians are a small minority and there are no small-area religion or wealth figures.","There is no Church Presence Gap Index on this map: Tehran\u2019s Christians are a small minority and there are no small-area religion or wealth figures. Distance to the nearest church shown is the measure to use.")
r('Baghdad data: colour the areas','Tehran data: colour the areas')
r('aria-label="Map of Baghdad mahallas and churches"','aria-label="Map of Tehran neighbourhoods and churches"')
r('> Railway lines</label>','> Metro and railway lines</label>')
r("sort:'n',m:'beyond'","sort:'n',m:'dist'",1)
# ---- script strings
r("(OpenStreetMap mahallas)","(OpenStreetMap neighbourhoods)")
r("from WorldPop 100 m cells. The list is incomplete","from WorldPop 100 m cells. Only the churches described in Method are shown")
r("Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets. The list is incomplete","Residents-weighted straight-line distance to the nearest church on this map, times 1.39 for streets")
r("Every church counts the same. The list is incomplete","Every church counts the same")
r("Mostly shows where the old Christian quarters are","Mostly shows where the old Armenian and Assyrian quarters are")
r("map.attributionControl.addAttribution('WorldPop · Overture Maps · © OpenStreetMap contributors (mahallas, churches)')","map.attributionControl.addAttribution('WorldPop · Wikidata · © OpenStreetMap contributors (neighbourhoods, churches, metro)')")
r('[[33.22,44.28],[33.42,44.52]]','[[35.58,51.12],[35.82,51.58]]')
r('[[32.95,43.95],[33.7,44.85]]','[[35.50,51.00],[35.90,51.70]]')
r("'Baghdad Churches and Baghdad Data'","'Tehran Churches and Tehran Data'")
r("'churchmaps.org/baghdad · data '","'churchmaps.org/tehran · data '")
r("a.download='baghdad_church_map.png'","a.download='tehran_church_map.png'")
r("encodeURIComponent('Baghdad')","encodeURIComponent('Tehran')")
r("Attendance and finances are not published for Baghdad churches","Attendance and finances are not published for Tehran churches")
r("' in the middle Baghdad area'","' in the middle Tehran area'")
r('<span lang="ar" dir="rtl">\'+esc(n.na)','<span lang="fa" dir="rtl">\'+esc(n.na)')
r("Area boundaries are the mahallas drawn on OpenStreetMap, not official census units. Religion and wealth are not published by area.","Area boundaries are the neighbourhoods drawn on OpenStreetMap, close to the municipality\u2019s own neighbourhood map but not official census units. Religion and wealth are not published by area.")
r("const h=['name','name_arabic',","const h=['name','name_persian',")
r("a.download='baghdad_churches.csv'","a.download='tehran_churches.csv'")
r("Baghdad churches with a source'","Tehran churches with a source'")
r("listed:'at the point given in the Overture Maps open places data, usually set by whoever made the church’s page. Usually close, but some are off by a street or more.'","listed:'at the point given in Wikidata for the church. Usually close, but it may be off by a street.'")
r("const SRCN={o:'Overture Maps places',s:'OpenStreetMap'}","const SRCN={w:'Wikidata',s:'OpenStreetMap'}")
r("({o:'Overture',s:'OpenStreetMap'}[c.ti])","({w:'Wikidata',s:'OpenStreetMap'}[c.ti])")
r("$('#no').textContent=D.cong.filter(c=>c.ti=='o')","$('#no').textContent=D.cong.filter(c=>c.ti=='w')")
r("+here.filter(o=>o.ti=='o').length+' Overture, '","+here.filter(o=>o.ti=='w').length+' Wikidata, '")
r("(c.ti=='o'?'a place listed as a church in the Overture Maps open places data, checked by hand against its name; it may have moved or closed'","(c.ti=='w'?'a church entry in Wikidata with a map point, checked by hand against Wikipedia'")
# card: Persian + Armenian names, year, Wikidata link
r('(c.nl?\'<br><span lang="ar" dir="rtl" style="font-weight:600">\'+esc(c.nl)+\'</span>\':\'\')','(c.nl?\'<br><span lang="fa" dir="rtl" style="font-weight:600">\'+esc(c.nl)+\'</span>\':\'\')+(c.nh?\'<br><span lang="hy" style="font-weight:600">\'+esc(c.nh)+\'</span>\':\'\')')
r("(c.u?'<a href=\"'+esc(c.u)+'\" target=\"_blank\" rel=\"noopener\">Directory page</a>':'')","(c.q?'<a href=\"https://www.wikidata.org/wiki/'+esc(c.q)+'\" target=\"_blank\" rel=\"noopener\">Wikidata</a>':'')")
r("(c.how=='judged'?' (judged from its dedication)':'')+'</dd>'","'</dd>'+(c.y?'<dt>Built</dt><dd>'+esc(c.y)+' (Wikipedia)</dd>':'')")
r("if(!(c.n+' '+(c.nl||'')+' '","if(!(c.n+' '+(c.nl||'')+' '+(c.nh||'')+' '")
r("(c.la!=null?'<a href=\"https://www.google.com/maps/dir/?api=1&destination='+c.la+','+c.lo+'\" target=\"_blank\" rel=\"noopener\">Directions</a>':'')","''",1)
# findings + about
i=s.index("function findings(){");j=s.index("/* ---------- views",i)
s=s[:i]+open('/tmp/te/build/fa_te.js').read()+'\n\n'+s[j:]
r('<script src="../vendor/track.js" data-map="Baghdad"></script>','<script src="../vendor/track.js" data-map="Tehran"></script>')
left=[(m.group(0),s[max(0,m.start()-80):m.start()+40]) for m in re.finditer(r"Baghdad|Iraq|[Mm]ahalla|Arabic|Overture|qadha|lang=\"ar\"",s)]
for x in left: print('LEFT',x)
os.makedirs('tehran/data',exist_ok=True)
open('tehran/index.html','w').write(s)
print('written',len(s))
PL={'building':'church building (OpenStreetMap)','listed':'point in Wikidata'}
SRC={'w':'Wikidata','s':'OpenStreetMap'}
with open('tehran/data/tehran_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','name_persian','name_armenian','family','denomination','built','wikidata','source','district','area','placed','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n'].lower()):
        w.writerow([c['id'],c['n'],c['nl'],c['nh'],c['fm'],c['dn'],c['y'],c['q'],SRC[c['ti']],c['b'],c['nt'],PL[c['p']],c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'name_fa':c['nl'],'name_hy':c['nh'],'family':c['fm'],'denomination':c['dn'],'built':c['y'],'wikidata':c['q'],'district':c['b'],'area':c['nt'],'placed':PL[c['p']],'source':SRC[c['ti']]},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong']]}
json.dump(gj,open('tehran/data/tehran_churches.geojson','w'),ensure_ascii=False)
K=['pop','dens','grow','ch','ppc','beyond','dist']
with open('tehran/data/tehran_areas.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_id','area','area_persian','district','area_km2','residents_2025_est','residents_per_km2','growth_2020_2025_pct','churches_per_10000','residents_per_church_15min','no_church_15min_pct','avg_walk_to_nearest_church_m'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m']
        w.writerow([p['id'],p['n'],p.get('na',''),p['b'],p['km2']]+[(m[k][0] if m[k][0] is not None else '') for k in K])
print('downloads written')
