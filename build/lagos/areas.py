# Lagos State wards (GRID3 NGA Operational Wards v4.0, 376 wards in 20 LGAs) -> areas.json; WorldPop 2020/2025 residents, Meta RWI per ward.
import sqlite3,json,struct,numpy as np,rasterio,rasterio.features,csv
from shapely import wkb
from shapely.geometry import mapping,shape,Point
from shapely.prepared import prep
from shapely.ops import unary_union
R='/tmp/lag/raw/';W='/tmp/lag/work/'
c=sqlite3.connect(R+'State_GRID3_NGA_operational_wards_v4_0/GRID3_NGA_Lagos_operational_wards_v4_0.gpkg')
t=c.execute("select table_name from gpkg_contents where data_type='features'").fetchone()[0]
def geom(b):
    fl=b[3];env={0:0,1:32,2:48,3:48,4:64}[(fl>>1)&7];return wkb.loads(bytes(b[8+env:]))
F=[]
for oid,sh,lga,ward,alt,area in c.execute(f'select OBJECTID,Shape,lga,ward,ward_alt_names,area_sqkm from "{t}"'):
    g=geom(sh).buffer(0)
    F.append(dict(id='w%d'%oid,lga=lga,ward=ward,alt=alt or '',km2=area,g=g))
print(len(F),len(set(f['lga'] for f in F)))
def zon(path):
    with rasterio.open(path) as src:
        out=[]
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            tr=src.window_transform(win)
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True,all_touched=False)
            out.append(float(a[m].sum()))
        return out
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
print('pop 2025',sum(p25),'2020',sum(p20))
# RWI tiles (2.4 km, zoom 14) -> population-weighted mean per ward by nearest tile to each 100 m cell would be costly; use tile centres inside ward, else nearest tile
rw=[(float(r['latitude']),float(r['longitude']),float(r['rwi'])) for r in csv.DictReader(open(R+'rwi.csv')) if 6.2<float(r['latitude'])<6.9 and 2.6<float(r['longitude'])<4.5]
from scipy.spatial import cKDTree
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw])
with rasterio.open(R+'wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if len(ii):
            xs,ys=rasterio.transform.xy(tr,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj];f['rwi']=float((RV[k]*w).sum()/w.sum())
        else:
            p=f['g'].representative_point();_,k=RT.query([p.y,p.x]);f['rwi']=float(RV[k])
        f['p25']=a25;f['p20']=a20
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.0002,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'))
import collections
L=collections.defaultdict(float)
for f in F: L[f['lga']]+=f['p25']
for k,v in sorted(L.items(),key=lambda x:-x[1]): print(k,round(v))
