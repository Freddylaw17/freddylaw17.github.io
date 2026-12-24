# WorldPop 2025 100 m cells (scaled to Census 2022 totals by city corporation in build_d): share beyond a 15-minute walk
# (straight line x detour 1.39: 800/1,200/1,600 m) and residents-weighted distance to the nearest church on the map.
import json,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from scipy.spatial import cKDTree
W='/tmp/dha/work/';R='/tmp/dha/raw/'
A=json.load(open(W+'areas.json'))['features'];CH=json.load(open(W+'churches.json'))
pts=[];ids=[]
with rasterio.open(R+'wp2025.tif') as src:
    for f in A:
        g=shape(f['geometry']).buffer(0)
        win=rasterio.windows.from_bounds(*g.bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(g)],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0));xs,ys=rasterio.transform.xy(tr,ii,jj)
        for x,y,v in zip(xs,ys,a[ii,jj]): pts.append((y,x,v));ids.append(f['properties']['id'])
P=np.array(pts);PS=np.array(ids)
SC=np.array([111320.,101900.]);DET=1.39
kc=cKDTree(np.array([(c['la'],c['lo']) for c in CH])*SC)
dn,_=kc.query(P[:,:2]*SC)
res={'dist':{}}
for s in set(PS):
    mk=PS==s;w=P[mk,2];res['dist'][s]=float((dn[mk]*DET*w).sum()/w.sum()/1000)
for LIM in (800,1200,1600):
    r=LIM/DET;out={}
    for s in set(PS):
        mk=PS==s;w=P[mk,2];out[s]=dict(beyond=100*w[dn[mk]>r].sum()/w.sum())
    out['_all']=dict(beyond=100*P[dn>r,2].sum()/P[:,2].sum())
    res[str(LIM)]=out;print(LIM,round(out['_all']['beyond'],1))
for km in (2,3,5): print('beyond',km,'km by street',round(100*P[dn*DET>km*1000,2].sum()/P[:,2].sum(),1))
res['far']={str(km):100*P[dn*DET>km*1000,2].sum()/P[:,2].sum() for km in (1,2,3,5)}
res['meankm']=float((dn*DET*P[:,2]).sum()/P[:,2].sum()/1000)
print('mean km',round(res['meankm'],2))
json.dump(res,open(W+'access.json','w'))
