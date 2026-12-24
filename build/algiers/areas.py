# Algiers wilaya (16): 57 communes (OSM admin_level 8; Birtouta filled from the wilaya outline if missing), grouped in 13 daïras (admin_level 6).
# Residents = WorldPop R2025A constrained 100 m 2025 and 2020; wealth = Meta RWI (2.4 km tiles) weighted by residents.
import pickle,json,csv,numpy as np,rasterio,rasterio.features
from shapely.geometry import mapping
from shapely.ops import unary_union
from scipy.spatial import cKDTree
d=pickle.load(open('/tmp/alg/work/osmgeo.pkl','rb'))
WIL=[a for a in d['adm'] if a['lv']=='4' and a['ref']=='16'][0]['g'].buffer(0)
C=[a for a in d['adm'] if a['lv']=='8' and WIL.contains(a['g'].representative_point())]
print('refs missing',sorted(set('16%02d'%i for i in range(1,58))-set(a['ref'] for a in C)))
if not any(a['ref']=='1634' for a in C):
    rest=WIL.difference(unary_union([a['g'].buffer(0) for a in C]))
    parts=sorted(getattr(rest,'geoms',[rest]),key=lambda g:-g.area)
    print('fill parts km2',[round(g.area*111*99,2) for g in parts[:5]])
    C.append(dict(id=0,lv='8',n='Birtouta',fr='Birtouta',ar='بئر توتة',ref='1634',g=parts[0]))
DA=[a for a in d['adm'] if a['lv']=='6' and WIL.contains(a['g'].representative_point())]
F=[]
for a in C:
    g=a['g'].buffer(0).intersection(WIL)
    pt=g.representative_point()
    da=next((x for x in DA if x['g'].buffer(0).contains(pt)),None)
    nm=a['fr'] or a['n']
    nm={'Djasr Kasentina':'Gué de Constantine','Oued Koriche':'Oued Koriche'}.get(nm,nm)
    F.append(dict(id='c'+a['ref'],code=a['ref'],n=nm,ar=a['ar'] or '',da=(da['fr'] or da['n']).replace('Daïra de ','').replace('Daïra ','') if da else '?',g=g,km2=g.area*111320*99600/1e6))
F.sort(key=lambda f:f['code'])
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True)
            out.append(float(a[m].sum()))
    return out
p25=zon('/tmp/alg/raw/wp2025.tif');p20=zon('/tmp/alg/raw/wp2020.tif')
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open('/tmp/alg/raw/rwi.csv')) if 36.3<float(x['latitude'])<37 and 2.6<float(x['longitude'])<3.7]
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw])
with rasterio.open('/tmp/alg/raw/wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0));xs,ys=rasterio.transform.xy(tr,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj]
        f['rwi']=float((RV[k]*w).sum()/w.sum());f['p25']=a25;f['p20']=a20
pickle.dump(F,open('/tmp/alg/work/areas.pkl','wb'))
print(len(F),'pop25',round(sum(p25)),'pop20',round(sum(p20)),'km2',round(sum(f['km2'] for f in F)))
import collections;print(collections.Counter(f['da'] for f in F))
for f in sorted(F,key=lambda f:-f['p25'])[:8]: print(f['n'],f['da'],round(f['p25']),round(f['rwi'],2))
