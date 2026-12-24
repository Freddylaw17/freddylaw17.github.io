import json,csv
from shapely.geometry import LineString,Polygon,MultiPolygon,mapping,Point
from shapely.ops import linemerge,polygonize,unary_union
D='../data/'
j=json.load(open(D+'osm/admin.json'))
y=list(csv.DictReader(open(D+'streets_census2020.csv',encoding='utf-8-sig')))
alias={'小漠镇':'小漠街道','赤石镇':'赤石街道','鹅埠镇':'鹅埠街道','深汕合作区':'深汕特别合作区'}
byname={e['tags'].get('name'):e for e in j['elements']}
def geom(rel):
    outer=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in rel['members'] if m['type']=='way' and m.get('geometry') and m['role']!='inner']
    inner=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in rel['members'] if m['type']=='way' and m.get('geometry') and m['role']=='inner']
    po=unary_union(list(polygonize(linemerge(outer))))
    if inner:
        pi=unary_union(list(polygonize(linemerge(inner)))); po=po.difference(pi)
    return po
G={}
for r in y:
    n=alias.get(r['name_zh'],r['name_zh'])
    if n in byname: G[r['name_zh']]=geom(byname[n])
# 鮜门镇 = 深汕 minus other three
if '鮜门镇' not in G:
    raw=G['深汕合作区'].difference(unary_union([G['小漠镇'],G['赤石镇'],G['鹅埠镇']])).buffer(0)
    hm=json.load(open(D+'osm/hm.json'))
    coast=[LineString([(p['lon'],p['lat']) for p in e['geometry']]) for e in hm['elements'] if e['type']=='way']
    from shapely.ops import split, nearest_points
    cl=linemerge(unary_union(coast))
    pieces=[raw]
    for ln in (cl.geoms if hasattr(cl,'geoms') else [cl]):
        nxt=[]
        for p in pieces:
            try: nxt+= list(split(p,ln).geoms)
            except Exception: nxt.append(p)
        pieces=nxt
    segs=[]
    for ln in coast:
        c=list(ln.coords); segs+= [(c[i],c[i+1]) for i in range(len(c)-1)]
    def is_land(poly):
        rp=poly.representative_point(); best=None
        for a,b in segs:
            d=LineString([a,b]).distance(rp)
            if best is None or d<best[0]: best=(d,a,b)
        _,a,b=best
        return (b[0]-a[0])*(rp.y-a[1])-(b[1]-a[1])*(rp.x-a[0])>0
    land=[p for p in pieces if p.area>1e-6 and is_land(p)]
    G['鮜门镇']=unary_union(land)
    # Shenshan district = union of the four towns (land only)
    G['深汕合作区']=unary_union([G['小漠镇'],G['赤石镇'],G['鹅埠镇'],G['鮜门镇']])
for r in y:
    if r['level']=='district':
        G[r['name_zh']]=unary_union([G[x['name_zh']] for x in y if x['level']=='street' and x['district_zh']==r['name_zh']]).buffer(0)
feats=[]
for r in y:
    g=G[r['name_zh']]
    gs=g.simplify(0.0004,preserve_topology=True)
    # area in km2 (approx equal-area at lat 22.6)
    import math
    k=111.32*111.32*math.cos(math.radians(22.6))
    feats.append({'type':'Feature','properties':{'name_zh':r['name_zh'],'district_zh':r['district_zh'],'level':r['level'],'area_km2':round(g.area*k,2)},
      'geometry':json.loads(json.dumps(mapping(gs),default=float))})
def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0],(list,tuple)) else [round(c[0],5),round(c[1],5)]
for f in feats: f['geometry']['coordinates']=rnd(f['geometry']['coordinates'])
json.dump({'type':'FeatureCollection','features':feats},open(D+'boundaries_osm_2026-11-26.geojson','w'),ensure_ascii=False)
# checks: street areas sum ~ district area
for d in [r for r in y if r['level']=='district']:
    sa=sum(f['properties']['area_km2'] for f in feats if f['properties']['district_zh']==d['name_zh'] and f['properties']['level']=='street')
    da=[f['properties']['area_km2'] for f in feats if f['properties']['name_zh']==d['name_zh']][0]
    print(f"{d['name_zh']:6s} district {da:8.1f} km2  streets {sa:8.1f}  diff {100*(sa-da)/da:5.1f}%")
import os; print(os.path.getsize(D+'boundaries_osm_2026-11-26.geojson'))
