import json,csv,math,sys
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely.prepared import prep
D='../data/'
B=json.load(open(D+'boundaries_osm_2026-11-26.geojson'))
streets=[(f['properties'],shape(f['geometry'])) for f in B['features'] if f['properties']['level']=='street']
SZ=prep(unary_union([g for _,g in streets]).buffer(0.001))
def where(lng,lat):
    p=Point(lng,lat)
    for pp,g in streets:
        if g.contains(p): return pp['district_zh'],pp['name_zh']
    return None,None
E=json.load(open(D+'osm/poi.json'))['elements']
def ll(e): return (e.get('lon') or e['center']['lon'], e.get('lat') or e['center']['lat'])
schools=[];stations={};chr_osm=[]
for e in E:
    t=e['tags']; lng,lat=ll(e)
    if not SZ.contains(Point(lng,lat)): continue
    a=t.get('amenity')
    if a in ('school','university','college'):
        d,s=where(lng,lat)
        schools.append(dict(osm=f"{e['type']}/{e['id']}",name_zh=t.get('name',''),name_en=t.get('name:en',''),kind=a,isced=t.get('isced:level',''),district_zh=d,street_zh=s,lat=round(lat,6),lng=round(lng,6)))
    if t.get('station') in ('subway','light_rail') or (t.get('railway')=='station' and t.get('subway')=='yes'):
        n=t.get('name','')
        if n and n not in stations:
            d,s=where(lng,lat)
            stations[n]=dict(osm=f"{e['type']}/{e['id']}",name_zh=n,name_en=t.get('name:en',''),line=t.get('line',t.get('network','')),district_zh=d,street_zh=s,lat=round(lat,6),lng=round(lng,6))
    if a=='place_of_worship' and t.get('religion')=='christian':
        d,s=where(lng,lat)
        chr_osm.append(dict(osm=f"{e['type']}/{e['id']}",name_zh=t.get('name',''),denomination=t.get('denomination',''),district_zh=d,street_zh=s,lat=round(lat,6),lng=round(lng,6)))
def w(fn,rows):
    f=csv.DictWriter(open(D+fn,'w',newline='',encoding='utf-8-sig'),fieldnames=list(rows[0])); f.writeheader(); f.writerows(rows)
w('layer_schools_osm.csv',schools); w('layer_metro_osm.csv',list(stations.values())); w('osm_christian_in_shenzhen.csv',chr_osm)
print('schools',len(schools),'stations',len(stations),'osm christian',len(chr_osm))
import collections; print(collections.Counter(s['kind'] for s in schools))
