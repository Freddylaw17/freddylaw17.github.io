# Ho Chi Minh City since 1 July 2025: 168 wards, communes and the special zone (OpenStreetMap admin_level 6, 167 relations;
# Xã Hưng Long, missing on OSM, = the land gap between the city boundary and the other 167). Residents: WorldPop R2025A
# 100 m (2025 and 2020) summed per unit, 2025 scaled to the official 14,002,598 (31 Dec 2024). Ages from WorldPop age groups.
import json,pickle,numpy as np,rasterio,shapely,collections
from rasterio.windows import from_bounds
from shapely.geometry import mapping,shape
from shapely.strtree import STRtree
from shapely.ops import unary_union
R='/tmp/hcm/raw/';W='/tmp/hcm/work/'
F=pickle.load(open(W+'l6.pkl','rb'));city,_=pickle.load(open(W+'hole.pkl','rb'))
u=unary_union([f['g'].buffer(0) for f in F]);h=city.difference(u.buffer(0.0002))
hl=[p for p in getattr(h,'geoms',[h]) if p.distance(shapely.Point(106.6455,10.659))<0.02 and p.area*12300>5][0]
F.append(dict(id=0,n='Xã Hưng Long',pc='',pop=None,wd='Q125854953',g=hl))
def part(f):
    p=f['pc'][:2]
    if f['n'] in('Xã Tân An Hội','Xã Hưng Long') or p in('70','71','72','73','74'): return 'Former Ho Chi Minh City'
    if p=='75': return 'Former Bình Dương'
    return 'Former Bà Rịa–Vũng Tàu'
TOT=14002598
polys=[f['g'].buffer(0) for f in F];tree=STRtree(polys)
B=(106.0,8.5,107.65,11.55)
def zon(fn):
    with rasterio.open(fn) as r:
        win=from_bounds(*B,r.transform);a=r.read(1,window=win).astype(np.float64);T=r.window_transform(win)
    a[~np.isfinite(a)]=0;a[a<0]=0
    rows,cols=np.nonzero(a>0);v=a[rows,cols];xs=T.c+(cols+.5)*T.a;ys=T.f+(rows+.5)*T.e
    pi,gi=tree.query(shapely.points(xs,ys),predicate='within')
    s=np.zeros(len(F));np.add.at(s,gi,v[pi]);return s
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
u15=sum(zon(R+f't_{a}.tif') for a in ('00','01','05','10'));o65=sum(zon(R+f't_{a}.tif') for a in ('65','70','75','80','85','90'))
sc=TOT/p25.sum();print('WorldPop 2025 raw',round(p25.sum()),'scale',round(sc,3),'2020 raw',round(p20.sum()))
import pyproj
tr=pyproj.Transformer.from_crs(4326,32648,always_xy=True)
feats=[];cmp=[]
for i,f in enumerate(F):
    g=polys[i];km2=shapely.transform(g,lambda c:np.c_[tr.transform(c[:,0],c[:,1])]).area/1e6
    pop=p25[i]*sc
    if f['pop']: cmp.append((int(f['pop']),pop))
    sid='r%d'%f['id'] if f['id'] else 'hung-long'
    feats.append(dict(type='Feature',properties=dict(id=sid,n=f['n'],b=part(f),km2=km2,pop=round(pop),wp25=p25[i],wp20=p20[i],u15=100*u15[i]/max(p25[i],1),o65=100*o65[i]/max(p25[i],1),osmpop=int(f['pop']) if f['pop'] else None,wd=f['wd']),geometry=mapping(g)))
c=np.array(cmp);print('gis.vn vs WorldPop units',len(c),'sum gis',c[:,0].sum(),'sum wp',round(c[:,1].sum()),'spearman',np.corrcoef(np.argsort(np.argsort(c[:,0])),np.argsort(np.argsort(c[:,1])))[0,1],'median ratio',np.median(c[:,1]/c[:,0]))
print(collections.Counter(f['properties']['b'] for f in feats),{b:round(sum(f['properties']['pop'] for f in feats if f['properties']['b']==b)) for b in set(f['properties']['b'] for f in feats)})
print('km2 total',round(sum(f['properties']['km2'] for f in feats)))
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'),ensure_ascii=False)
BO=[]
for b in sorted(set(f['properties']['b'] for f in feats)):
    BO.append(dict(n=b,geometry=mapping(unary_union([polys[i] for i,f in enumerate(feats) if f['properties']['b']==b]))))
json.dump(BO,open(W+'boro.json','w'),ensure_ascii=False)
