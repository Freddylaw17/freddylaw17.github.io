import json,sys,os,csv
sys.path.insert(0,'/tmp/dx/b')
from body import body
R='/home/user/freddylaw17.github.io/'
D=json.load(open('/tmp/dx/D.json'));D['lay']['hs']=[];D['lay']['sch']=[]
N=len(D['cong']);NB=sum(1 for c in D['cong'] if c['ti']=='d');NH=N-NB
NCOMM=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NSEC=len(D['boro'])
style=open('/tmp/dx/site/style.html').read();leaflet=open('/tmp/dx/site/leaflet.html').read();app=open('/tmp/dx/site/app.js').read()
desc=f"Free map of the {N} churches and congregations in Dubai with a public source, on the two licensed church sites at Oud Metha and Jebel Ali, with Dubai's {NRES} residential communities coloured by residents, growth, men per 100 women and road distance to the nearest church. A sourced directory with stated gaps."
ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},
 {"@type":"WebPage","@id":"https://churchmaps.org/dubai/","url":"https://churchmaps.org/dubai/","name":"Map of Dubai churches and Dubai communities","inLanguage":"en","dateModified":"2026-12-22","isPartOf":{"@id":"https://churchmaps.org/#site"}},
 {"@type":"Dataset","@id":"https://churchmaps.org/dubai/#dataset","name":"Dubai Churches and Dubai Data","url":"https://churchmaps.org/dubai/","description":desc,"version":"1.0","dateModified":"2026-12-22","datePublished":"2026-12-22","inLanguage":"en","isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Dubai, United Arab Emirates"},"temporalCoverage":"2010/2026"}]}
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="https://churchmaps.org/dubai/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>Dubai church map: churches at Oud Metha and Jebel Ali, by community | Church Maps</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="Map of Dubai churches and Dubai communities">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://churchmaps.org/dubai/"><meta property="og:image" content="https://churchmaps.org/previews/dubai.png"><meta property="og:locale" content="en_AE">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
page=head+style+body(N,NB,NH,NCOMM,NRES,NSEC)+'\n'+leaflet+'\n<script>\nconst D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n'+app.lstrip(';\n')+'\n</script>\n<script src="../vendor/track.js" data-map="Dubai"></script>\n</body>\n</html>\n'
os.makedirs(R+'dubai/data',exist_ok=True)
open(R+'dubai/index.html','w').write(page)
# downloads
with open(R+'dubai/data/dubai_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','family','tradition','kind','meets_in','compound','where','sector','community','languages','placed','website','sources','latitude','longitude'])
    for c in D['cong']: w.writerow([c['id'],c['n'],c['fm'],c['t'],'church building' if c['ti']=='d' else 'congregation',c['host'],c['site'],c['a'],c['b'],c['nt'],'; '.join(c['lt']),c['p'],c['w'],' '.join(c['src']),c['la'],c['lo']])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{k:c[k] for k in ('id','n','fm','t','site','host','p','w')},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'dubai/data/dubai_churches.geojson','w'),ensure_ascii=False)
with open(R+'dubai/data/dubai_communities.csv','w',newline='') as f:
    w=csv.writer(f);    w.writerow(['community_number','community','community_ar','sector','residents_2010','residents_2015','residents_2020','residents_2023','men_2022','women_2022','area_km2','residents_per_km2','men_per_100_women','change_2015_2023_pct','change_2020_2023_pct','road_km_nearest_church_site','straight_km_nearest_church_site','km_nearest_open_metro','nearest_church_site','distance_gap','gap_rank','gap_rank_best','gap_rank_worst'])
    for x in D['nta']['features']:
        p=x['properties'];m=p['m'];g=p['gr'] or [None,None,None]
        w.writerow([p['code'],p['n'],p['ar'],p['b'],p['p10'],p['p15'],p['p20'],m['pop'][0],p['mn'],p['wn'],p['km2'],m['dens'][0],m['men'][0],m['chg15'][0],m['chg20'][0],m['road'][0],m['line'][0],m['metro'][0],p['site'],m['gap'][0],g[0],g[1],g[2]])
print('page bytes',len(page),'N',N,NB,NH,'communities',NCOMM,NRES)
