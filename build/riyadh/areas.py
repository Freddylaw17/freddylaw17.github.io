import json,pickle,sqlite3,struct,collections
from shapely.geometry import Polygon,Point,shape
from shapely.ops import unary_union,transform
from shapely import wkt,STRtree
import shapely,pyproj,h3
O=pickle.load(open('/tmp/rx/osm.pkl','rb'))
d=[x for x in json.load(open('/tmp/rx/districts.json')) if x['city_id']==3]
pr=pyproj.Transformer.from_crs(4326,32638,always_xy=True).transform
geoms=[]
for x in d:
    b=x['boundaries'];b=json.loads(b) if isinstance(b,str) else b
    g=unary_union([Polygon([(p[1],p[0]) for p in r]).buffer(0) for r in b])
    geoms.append(g)
print('districts',len(geoms))
# overlap check
u=unary_union(geoms);tot=sum(g.area for g in geoms);print('overlap ratio',tot/u.area)
# kontur cells -> centroid
c=sqlite3.connect('/tmp/rx/kontur_SA.gpkg')
minx,miny,maxx,maxy=u.bounds
tree=STRtree(geoms)
pop=[0.0]*len(geoms);outside=0;cells=[[] for _ in geoms]
for hx,p in c.execute('select h3,population from population'):
    la,lo=h3.cell_to_latlng(hx)
    if not(miny-0.05<=la<=maxy+0.05 and minx-0.05<=lo<=maxx+0.05):continue
    pt=Point(lo,la);hit=tree.query(pt,predicate='within')
    if len(hit):pop[hit[0]]+=p;cells[hit[0]].append((la,lo,p))
    else: outside+=p
print('kontur in districts',round(sum(pop)),'in box outside districts',round(outside))
# municipalities
mun=[(t,wkt.loads(g)) for t,g in O['mun']]
for t,g in mun: print('mun',t.get('name'),t.get('name:en'),round(transform(pr,g).area/1e6))
cnt=collections.Counter()
asg=[]
for g in geoms:
    rp=g.representative_point();m=[t.get('name:en') or t.get('name') for t,mg in mun if mg.contains(rp)]
    asg.append(m[0] if m else None);cnt[m[0] if m else None]+=1
print(cnt)
pickle.dump(dict(d=d,geoms=[g.wkt for g in geoms],pop=pop,cells=cells,mun=asg),open('/tmp/rx/areas.pkl','wb'))
A=[transform(pr,g).area/1e6 for g in geoms];print('km2',round(sum(A)))
