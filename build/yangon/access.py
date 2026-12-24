# Yangon. Residents = WorldPop 2025 constrained 100 m cells; walking reach = straight line x detour 1.39 (as Mexico City), 800/1,200/1,600 m; two-step floating catchment.
import json,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from scipy.spatial import cKDTree
W='/tmp/ygn/work/';R='/tmp/ygn/raw/'
A=json.load(open(W+'areas.json'))['features'];CH=json.load(open(W+'churches_in.json'))
pts=[];ids=[]
with rasterio.open(R+'wp25.tif') as src:
    for f in A:
        g=shape(f['geometry']).buffer(0)
        win=rasterio.windows.from_bounds(*g.bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(g)],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0));xs,ys=rasterio.transform.xy(tr,ii,jj)
        k=f['properties']['p23']/max(f['properties']['wp25'],1)
        for x,y,v in zip(xs,ys,a[ii,jj]): pts.append((y,x,v*k));ids.append(f['properties']['id'])
P=np.array(pts);PS=np.array(ids);print('cells',len(P),'pop',P[:,2].sum())
SC=np.array([111320.,106500.]);DET=1.39
cp=np.array([(c['la'],c['lo']) for c in CH])
kp=cKDTree(P[:,:2]*SC);kc=cKDTree(cp*SC)
res={}
for LIM in (800,1200,1600):
    r=LIM/DET
    reach=kc.query_ball_tree(kp,r)
    Rj=np.array([1/max(P[m,2].sum(),1) for m in reach]);Ai=np.zeros(len(P))
    for j,m in enumerate(reach): Ai[m]+=Rj[j]
    d,_=kc.query(P[:,:2]*SC) if False else (None,None)
    dn,_=kc.query(P[:,:2]*SC)
    out={}
    for s in [f['properties']['id'] for f in A]:
        if not (PS==s).any(): continue
        mk=PS==s;w=P[mk,2];tot=w.sum();acc=(Ai[mk]*w).sum()/tot
        out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[dn[mk]>r].sum()/tot,dist=float((dn[mk]*w).sum()/tot*DET))
    b=100*P[dn>r,2].sum()/P[:,2].sum();out['_all']=dict(beyond=b,res=float(P[dn>r,2].sum()),dist=float((dn*P[:,2]).sum()/P[:,2].sum()*DET))
    res[str(LIM)]=out;print(LIM,'beyond %',round(b,1))
json.dump(res,open(W+'access.json','w'))
