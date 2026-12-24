# Candidate churches inside Phnom Penh (COD-AB 105 sangkats): OpenStreetMap places of worship + Overture Maps places.
import json,duckdb,re
from shapely.geometry import shape,Point
from shapely.ops import unary_union
A=[f for f in json.load(open('/tmp/pp/raw/ab/khm_admin3.geojson'))['features'] if f['properties']['adm1_name']=='Phnom Penh']
CITY=unary_union([shape(f['geometry']) for f in A]).buffer(0.0005)
out=[]
for e in json.load(open('/tmp/pp/raw/osm_pow.json'))['elements']:
    t=e['tags'];rel=t.get('religion')
    if rel and rel!='christian': continue
    la,lo=(e['lat'],e['lon']) if e['type']=='node' else (e['center']['lat'],e['center']['lon'])
    if not CITY.contains(Point(lo,la)): continue
    out.append(dict(src='osm',id='%s%d'%(e['type'][0],e['id']),n=t.get('name',''),en=t.get('name:en',''),km=t.get('name:km',''),rel=rel or '',den=t.get('denomination',''),w=t.get('website') or t.get('contact:website') or '',a=' '.join(x for x in [t.get('addr:housenumber'),t.get('addr:street')] if x),la=la,lo=lo,bld=e['type']!='node',am=t.get('amenity',''),b=t.get('building','')))
ov=duckdb.sql("select id,name,cat,confidence,websites,socials,addresses[1].freeform a,la,lo,operating_status st from '/tmp/pp/raw/ov.parquet'").df()
def fst(x):
    try: return list(x)[0] if len(x) else ''
    except Exception: return ''
for _,r in ov.iterrows():
    if not isinstance(r['name'],str) or not CITY.contains(Point(r.lo,r.la)): continue
    out.append(dict(src='ov',id=r.id,n=r['name'],cat=r['cat'],conf=round(float(r.confidence),2),w=fst(r.websites),soc=fst(r.socials),a=r.a if isinstance(r.a,str) else '',la=r.la,lo=r.lo,st=r.st if isinstance(r.st,str) else ''))
json.dump(out,open('/tmp/pp/work/cands.json','w'),ensure_ascii=False,indent=0)
print(len(out),sum(c['src']=='osm' for c in out))
