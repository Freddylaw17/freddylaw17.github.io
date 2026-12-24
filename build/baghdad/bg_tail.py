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
