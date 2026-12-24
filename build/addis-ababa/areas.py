# Addis Ababa woredas (SSGI 2024 woreda boundary, 116 woredas, via HDX, CC0) tagged with the current sub-city (OCHA COD-AB 11 sub-cities, incl. Lemi Kura);
# WorldPop R2025A 2020/2025 residents, Meta Relative Wealth Index per woreda.
import json,numpy as np,rasterio,rasterio.features,csv,shapefile,collections
from shapely.geometry import mapping,shape
from shapely.ops import unary_union
R='/tmp/aa/raw/';W='/tmp/aa/work/'
r=shapefile.Reader(R+'wo/aa_worda_boundary')
SC=[f for f in json.load(open(R+'cod/eth_admin3.geojson'))['features'] if f['properties']['adm1_name']=='Addis Ababa']
SCG=[(f['properties']['adm3_name'].replace(' Sub City',''),shape(f['geometry']).buffer(0)) for f in SC]
F=[]
for sr,rec in zip(r.shapes(),r.records()):
    g=shape(sr.__geo_interface__).buffer(0)
    ov=sorted(((g.intersection(s).area,n) for n,s in SCG),reverse=True)
    old=rec['Sub_City'].replace('Nefas - Silk Lafto','Nifas Silk Lafto').replace('Kolfe Keranyo','Kolfe Keraniyo')
    wn=rec['Woreda'].strip()
    sc=('Lemi Kura' if (ov[0][1]=='Lemi Kura' and old in ('Bole','Yeka')) else old)
    F.append(dict(id='w%d'%rec['OBJECTID'],old=old,wo=wn,sc=sc,scshare=ov[0][0]/g.area,km2=rec['Shape_Area']/1e6,g=g))
print(len(F),collections.Counter(f['sc'] for f in F))
print('moved',[(f['old'],f['wo'],f['sc'],round(f['scshare'],2)) for f in F if f['sc']!=f['old']])
def zon(path):
    with rasterio.open(path) as src:
        out=[]
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True)
            out.append(float(a[m].sum()))
        return out
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
print('pop 2025',sum(p25),'2020',sum(p20))
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open(R+'rwi.csv')) if 8.6<float(x['latitude'])<9.3 and 38.4<float(x['longitude'])<39.1]
from scipy.spatial import cKDTree
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw]);print('rwi tiles',len(rw))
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
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00005,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'))
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(n=n),geometry=mapping(s)) for n,s in SCG]),open(W+'subcities.json','w'))
L=collections.defaultdict(float)
for f in F: L[f['sc']]+=f['p25']
for k,v in sorted(L.items(),key=lambda x:-x[1]): print(k,round(v))
u1=unary_union([f['g'] for f in F]);u2=unary_union([s for _,s in SCG]);print('woreda union km2',u1.area*110600*109300/1e6,'subcity',u2.area*110600*109300/1e6,'sym diff',u1.symmetric_difference(u2).area*110600*109300/1e6)
