# Phnom Penh: 105 sangkats in 14 khans (OCHA COD-AB Cambodia, Dec 2026 release, from the NCDD/General Department of Administration).
# Residents: WorldPop R2025A 100 m (2025 and 2020) summed per sangkat; 2025 scaled to the NIS 2024 projection for Phnom Penh
# (2,543,729, COD-PS 2024, from the 2019 General Population Census). Ages from WorldPop 2025 age groups.
import json,numpy as np,rasterio,shapely,pyproj
from rasterio.windows import from_bounds
from shapely.geometry import mapping,shape
from shapely.strtree import STRtree
from shapely.ops import unary_union
R='/tmp/pp/raw/';W='/tmp/pp/work/'
A=[f for f in json.load(open(R+'ab/khm_admin3.geojson'))['features'] if f['properties']['adm1_name']=='Phnom Penh']
KM={e['tags'].get('name:en','').replace('Khan ',''):e['tags'].get('name','') for e in json.load(open(R+'adm.json'))['elements'] if e['tags'].get('admin_level')=='6'}
TOT=2543729
polys=[shape(f['geometry']).buffer(0) for f in A];tree=STRtree(polys)
B=(104.6,11.3,105.1,11.8)
def zon(fn):
    with rasterio.open(fn) as r:
        win=from_bounds(*B,r.transform);a=r.read(1,window=win).astype(np.float64);T=r.window_transform(win)
    a[~np.isfinite(a)]=0;a[a<0]=0
    rows,cols=np.nonzero(a>0);v=a[rows,cols];xs=T.c+(cols+.5)*T.a;ys=T.f+(rows+.5)*T.e
    pi,gi=tree.query(shapely.points(xs,ys),predicate='within')
    s=np.zeros(len(A));np.add.at(s,gi,v[pi]);return s
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
u15=sum(zon(R+f't_{a}.tif') for a in ('00','01','05','10'));o65=sum(zon(R+f't_{a}.tif') for a in ('65','70','75','80','85','90'))
sc=TOT/p25.sum();print('WorldPop 2025 raw',round(p25.sum()),'scale',round(sc,3),'2020 raw',round(p20.sum()))
tr=pyproj.Transformer.from_crs(4326,32648,always_xy=True)
feats=[]
for i,f in enumerate(A):
    p=f['properties'];g=polys[i];km2=shapely.transform(g,lambda c:np.c_[tr.transform(c[:,0],c[:,1])]).area/1e6
    feats.append(dict(type='Feature',properties=dict(id=p['adm3_srcid'],n=p['adm3_name'],b=p['adm2_name'],bsid=p['adm2_srcid'],km2=km2,pop=round(p25[i]*sc),wp25=p25[i],wp20=p20[i],u15=100*u15[i]/max(p25[i],1),o65=100*o65[i]/max(p25[i],1)),geometry=mapping(g)))
s=sum(f['properties']['pop'] for f in feats);feats[max(range(len(feats)),key=lambda i:feats[i]['properties']['pop'])]['properties']['pop']+=TOT-s
print('units',len(feats),'km2',round(sum(f['properties']['km2'] for f in feats)),'growth %',round(100*(p25.sum()/p20.sum()-1),1))
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'),ensure_ascii=False)
BO=[]
for b in sorted(set(f['properties']['b'] for f in feats)):
    BO.append(dict(n=b,geometry=mapping(unary_union([polys[i] for i,f in enumerate(feats) if f['properties']['b']==b]))))
json.dump(BO,open(W+'boro.json','w'),ensure_ascii=False)
print(sorted(set(f['properties']['b'] for f in feats)));print(KM)
