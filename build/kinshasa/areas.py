# Kinshasa: 406 health areas (aires de santé) in 35 health zones, GRID3 COD v9.0 boundaries.
# Residents = WorldPop R2025A constrained 100 m grid, 2025 (growth vs 2020); need = Meta Relative Wealth Index, residents-weighted.
import json,re,numpy as np,rasterio,geopandas as gpd
from shapely import contains_xy
from shapely.geometry import Point
from scipy.spatial import cKDTree
R='/tmp/ks/raw/'
W=gpd.read_file(R+'GRID3_COD_Kinshasa_health_areas_v9_0.gpkg').to_crs(4326)
W['geometry']=W.geometry.buffer(0)
# two areas come in two pieces under one health-area code: join the pieces
W['key']=W.as_uid.fillna(W.grid3id);W=W.dissolve(by='key',aggfunc='first').reset_index()
PROV=W.geometry.union_all()
def grid(f):
    r=rasterio.open(f);a=r.read(1);T=r.transform;a[~np.isfinite(a)]=0;a[a<0]=0
    ys,xs=np.nonzero(a>0);v=a[ys,xs].astype(float);lon=T.c+(xs+0.5)*T.a;lat=T.f+(ys+0.5)*T.e
    m=contains_xy(PROV,lon,lat);return lon[m],lat[m],v[m]
lon,lat,p25=grid(R+'wp2025.tif');lo0,la0,p20=grid(R+'wp2020.tif')
print('2025',round(p25.sum()),'2020',round(p20.sum()),'pixels',len(p25))
def assign(lon,lat):
    wid=np.array([None]*len(lon),dtype=object)
    for i,g in enumerate(W.geometry): wid[contains_xy(g,lon,lat)]=W.grid3id.iloc[i]
    miss=np.where(wid==None)[0]
    for q in miss: wid[q]=W.grid3id.iloc[int(W.geometry.distance(Point(lon[q],lat[q])).values.argmin())]
    return wid
wid=assign(lon,lat);wid20=assign(lo0,la0)
rw=np.array([[float(x) for x in l.split(',')[:3]] for l in open(R+'cod_relative_wealth_index.csv').read().split('\n')[1:] if l])
rw=rw[(rw[:,0]>-5.3)&(rw[:,0]<-3.7)&(rw[:,1]>14.9)&(rw[:,1]<16.8)];kt=cKDTree(rw[:,:2]);print('rwi pts',len(rw))
d,ri=kt.query(np.c_[lat,lon]);RW=rw[ri,2]
A=[];pts=[]
def nm(s): return re.sub(r'\s+',' ',s.strip())
for _,w in W.iterrows():
    u=w.grid3id;m=wid==u;pop=p25[m].sum();p0=p20[wid20==u].sum()
    A.append(dict(id=u,name=nm(w.airesante),b=nm(w.zonesante),ant=w.antenne,pop=float(pop),p20=float(p0),chg=(100*(pop/p0-1) if p0>50 else None),
      rwi=float((p25[m]*RW[m]).sum()/pop) if pop>0 else None,km2=w.geometry.area*111.32*110.6,geom=w.geometry.wkt))
for q in range(len(p25)): pts.append([round(float(lat[q]),6),round(float(lon[q]),6),float(p25[q]),wid[q]])
A.sort(key=lambda a:(a['b'],a['name']))
json.dump(A,open('/tmp/ks/areas.json','w'),ensure_ascii=False);json.dump(pts,open('/tmp/ks/respts.json','w'))
print(len(A),round(sum(a['pop'] for a in A)),'zones',len({a['b'] for a in A}))
for a in sorted(A,key=lambda a:a['pop'])[:4]+sorted(A,key=lambda a:-a['pop'])[:4]: print(a['name'],a['b'],round(a['pop']),a['chg'] and round(a['chg']),a['rwi'] and round(a['rwi'],2),round(a['km2'],1))
import collections;print([k for k,v in collections.Counter(a['name'] for a in A).items() if v>1])
