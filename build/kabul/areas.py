# Kabul: 22 municipal districts (OSM admin_level 7) -> H3 res-8 hexagons (~0.74 km2) with WorldPop R2025A residents 2020 and 2025
import pickle,json,re,collections
import numpy as np,rasterio,h3
from rasterio.windows import from_bounds
from shapely import wkt,STRtree
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
O=pickle.load(open('/tmp/kb/osm.pkl','rb'))
D=[(t,wkt.loads(g)) for t,g in O['adm'] if t.get('admin_level')=='7']
num=lambda t:int(re.match(r'(\d+)',t['name:en']).group(1))
D.sort(key=lambda x:num(x[0]));assert [num(t) for t,_ in D]==list(range(1,23))
G=[g.buffer(0) for _,g in D];U=unary_union(G)
print('sum/union area',sum(g.area for g in G)/U.area)
tree=STRtree(G)
def pix(fn):
    r=rasterio.open(fn);w=from_bounds(*U.bounds,r.transform);a=r.read(1,window=w);T=r.window_transform(w)
    a=np.where(a>0,a,0);ys,xs=np.nonzero(a);out=collections.defaultdict(float);cells=[]
    for y,x in zip(ys,xs):
        lo,la=T*(x+0.5,y+0.5);out[h3.latlng_to_cell(la,lo,8)]+=float(a[y,x]);cells.append((la,lo,float(a[y,x])))
    return out,cells
p25,c25=pix('/tmp/kb/raw/wp2025.tif');p20,_=pix('/tmp/kb/raw/wp2020.tif')
# all res-8 hexes whose centre is inside a district
hx=set(h3.geo_to_cells(U.__geo_interface__,8))|set(p25)
H=[]
for c in hx:
    la,lo=h3.cell_to_latlng(c);hit=tree.query(Point(lo,la),predicate='within')
    if not len(hit):continue
    H.append(dict(h=c,d=int(hit[0])+1,p25=p25.get(c,0.0),p20=p20.get(c,0.0),pc=[la,lo]))
# population falling in hexes whose centre is outside all districts -> report
inside=sum(x['p25'] for x in H);print('hexes',len(H),'wp2025 in hexes',round(inside))
dist_pop=collections.defaultdict(float);dist_pop20=collections.defaultdict(float)
for la,lo,p in c25:
    hit=tree.query(Point(lo,la),predicate='within')
    if len(hit):dist_pop[int(hit[0])+1]+=p
print('wp2025 by pixel in districts',round(sum(dist_pop.values())))
for i in range(1,23):print(i,round(dist_pop[i]),round(sum(x['p25'] for x in H if x['d']==i)))
pickle.dump(dict(names=[(t.get('name:en'),t.get('name:fa') or t.get('name'),t.get('name:ps')) for t,_ in D],geoms=[g.wkt for g in G],hex=H,cells=c25,dpix=dict(dist_pop)),open('/tmp/kb/areas.pkl','wb'))
