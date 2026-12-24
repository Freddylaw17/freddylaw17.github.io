# Residents per 100 m cell = WorldPop R2025A 2025 constrained cells (ISR + PSE rasters) rescaled so each census unit sums to its CBS 2022 census count.
# Walking reach = straight line x detour 1.39 (as Cairo/Mexico City), 800/1,200/1,600 m; two-step floating catchment.
import json,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from scipy.spatial import cKDTree
W='/tmp/jlm/work/';R='/tmp/jlm/raw/'
A=json.load(open(W+'areas.json'))['features'];CH=json.load(open(W+'churches.json'))
S=[rasterio.open(R+'wp2025.tif'),rasterio.open(R+'pse2025.tif')]
pts=[];ids=[]
for f in A:
    g=shape(f['geometry']).buffer(0);P=f['properties']
    cells=[]
    for src in S:
        win=rasterio.windows.from_bounds(*g.bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(g)],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0));xs,ys=rasterio.transform.xy(tr,ii,jj)
        cells+=list(zip(ys,xs,a[ii,jj]))
    if P['p22']<=0: continue
    if not cells:
        c=g.representative_point();cells=[(c.y,c.x,1.0)]
    tot=sum(v for *_,v in cells)
    for y,x,v in cells: pts.append((y,x,v*P['p22']/tot));ids.append(P['id'])
P=np.array(pts);PS=np.array(ids);print('cells',len(P),'pop',round(P[:,2].sum()))
SC=np.array([111320.,94800.]);DET=1.39
cp=np.array([(c['la'],c['lo']) for c in CH if c['k']!='h' or True])
kp=cKDTree(P[:,:2]*SC);kc=cKDTree(cp*SC)
res={}
for LIM in (800,1200,1600):
    r=LIM/DET
    reach=kc.query_ball_tree(kp,r)
    Rj=np.array([1/max(P[m,2].sum(),1) for m in reach]);Ai=np.zeros(len(P))
    for j,m in enumerate(reach): Ai[m]+=Rj[j]
    dn,_=kc.query(P[:,:2]*SC)
    out={}
    for s in set(PS):
        mk=PS==s;w=P[mk,2];tot=w.sum();acc=(Ai[mk]*w).sum()/tot
        out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[dn[mk]>r].sum()/tot,dist=float((dn[mk]*DET*w).sum()/tot))
    b=100*P[dn>r,2].sum()/P[:,2].sum();out['_all']=dict(beyond=b,res=float(P[dn>r,2].sum()))
    res[str(LIM)]=out;print(LIM,'beyond %',round(b,1))
json.dump(res,open(W+'access.json','w'))
