import json,re
from shapely.geometry import LineString,Polygon,MultiPolygon,mapping,shape
from shapely.ops import linemerge,polygonize,unary_union
d=json.load(open('/tmp/seoul/raw/osm_adm.json'))['elements']
GU=['종로구','중구','용산구','성동구','광진구','동대문구','중랑구','성북구','강북구','도봉구','노원구','은평구','서대문구','마포구','양천구','강서구','구로구','금천구','영등포구','동작구','관악구','서초구','강남구','송파구','강동구']
def geom(r):
    outer=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in r['members'] if m['type']=='way' and m.get('role') in ('outer','') and 'geometry' in m]
    inner=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in r['members'] if m['type']=='way' and m.get('role')=='inner' and 'geometry' in m]
    po=list(polygonize(linemerge(outer)));pi=list(polygonize(linemerge(inner))) if inner else []
    g=unary_union(po)
    if pi: g=g.difference(unary_union(pi))
    return g
gus={}
for r in d:
    t=r['tags']
    if t.get('admin_level')=='6' and t.get('name') in GU:
        g=geom(r)
        # Seoul's 중구 vs other cities' 중구: keep the one inside Seoul bbox centre
        c=g.centroid
        if t['name']=='중구' and not (126.95<c.x<127.03 and 37.54<c.y<37.58): continue
        if t['name']=='강서구' and c.x>127.0: continue
        if t['name']=='동구' : continue
        gus[t['name']]=g
print(len(gus),sorted(set(GU)-set(gus)))
seoul=unary_union(list(gus.values()))
dongs=[]
for r in d:
    t=r['tags']
    if t.get('admin_level')!='8': continue
    g=geom(r)
    if g.is_empty: continue
    pt=g.representative_point()
    gu=[k for k,v in gus.items() if v.contains(pt)]
    if not gu: continue
    dongs.append({'name':t.get('name'),'gu':gu[0],'ref':t.get('ref') or t.get('ref:MOIS') or '', 'osm':r['id'],'g':g})
print(len(dongs))
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','properties':{'n':x['name'],'gu':x['gu'],'osm':x['osm'],'ref':x['ref']},'geometry':mapping(x['g'])} for x in dongs]},open('/tmp/seoul/raw/dongs_osm.geojson','w'),ensure_ascii=False)
json.dump({'type':'FeatureCollection','features':[{'type':'Feature','properties':{'n':k},'geometry':mapping(v)} for k,v in gus.items()]},open('/tmp/seoul/raw/gu_osm.geojson','w'),ensure_ascii=False)
