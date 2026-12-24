# Candidate churches: OSM (HOT raw-data export) + Overture places; prints a merged list for hand review.
import json,re,duckdb,math
from shapely.geometry import shape
R='/tmp/bg/raw/';W='/tmp/bg/work/'
def dist(a,b,c,d): return math.hypot((a-c)*111320,(b-d)*93200)
C=[]
for f in json.load(open(R+'bgchr/bgchr.geojson'))['features']:
    p=f['properties'];t=p['tags'];nm=t.get('name') or '';ne=t.get('name:en') or ''
    pt=shape(f['geometry']).representative_point()
    C.append(dict(src='s',id=p['osm_type'][0]+str(p['osm_id']),n=nm,ne=ne,den=t.get('denomination') or '',am=t.get('amenity') or t.get('building') or '',la=pt.y,lo=pt.x,w=t.get('website') or '',conf=1.0))
ov=duckdb.connect().execute("select id,name,cat,confidence,websites,addresses,la,lo,operating_status from '"+R+"ov.parquet'").fetchall()
for i,n,cat,conf,web,adr,la,lo,st in ov:
    if not n or (st and st!='open'): continue
    if not (re.search(r'church|cathedral|chapel|parish|كنيس|كاتدرائ|دير |مطران|بطريرك|adventist|evangelical|chaldean|assyrian|syriac|armenian',n,re.I) or cat in('christian_place_of_worship','roman_catholic_place_of_worship','church_cathedral','catholic_church','orthodox_church','evangelical_church')): continue
    if re.search(r'جامع|مسجد|حسينية|mosque|masjid|husseiniya|مرقد|shrine',n,re.I): continue
    C.append(dict(src='o',id='ov:'+i,n=n,ne='',den=cat or '',am='',la=la,lo=lo,w=(web[0] if web else ''),conf=conf))
json.dump(C,open(W+'cands.json','w'),ensure_ascii=False,indent=0)
C.sort(key=lambda c:(round(c['la'],2),round(c['lo'],2)))
for k,c in enumerate(C):
    near=[C[j]['id'][-8:] for j,d in enumerate(C) if j!=k and dist(c['la'],c['lo'],d['la'],d['lo'])<150]
    print(c['src'],c['id'][-12:],'|',c['n'][:55],'|',c['ne'][:40],'|',c['den'][:20],c['am'][:12],'|',round(c['la'],5),round(c['lo'],5),round(c['conf'],2),'near',near)
