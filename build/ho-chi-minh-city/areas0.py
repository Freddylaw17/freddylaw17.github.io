import json,collections
from shapely.geometry import LineString,mapping
from shapely.ops import polygonize,unary_union
d=json.load(open('/tmp/hcm/raw/l6geom.json'))['elements']
F=[]
for e in d:
    ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('geometry') and m['role'] in('outer','')]
    inn=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('geometry') and m['role']=='inner']
    polys=list(polygonize(unary_union(ls)))
    g=unary_union(polys)
    if inn:
        h=unary_union(list(polygonize(unary_union(inn))))
        g=g.difference(h)
    t=e['tags']
    F.append(dict(id=e['id'],n=t['name'],pc=t.get('postal_code',''),pop=t.get('population'),wd=t.get('wikidata'),g=g))
print(len(F),sum(1 for f in F if f['g'].is_empty))
print(collections.Counter(f['pc'][:2] for f in F))
import pickle;pickle.dump(F,open('/tmp/hcm/work/l6.pkl','wb'))
tot=unary_union([f['g'] for f in F]);print('bounds',tot.bounds)
import pyproj
from shapely.ops import transform
pr=pyproj.Transformer.from_crs(4326,32648,always_xy=True).transform
print('area km2',transform(pr,tot).area/1e6)
print([f['n'] for f in F if not f['pc']])
