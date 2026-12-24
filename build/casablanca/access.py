# Road distance from every WorldPop 2025 100 m cell to the nearest of the churches, on the OpenStreetMap drivable
# network (one-way streets respected; shortest path on the reversed graph from the churches), plus straight line and
# distance to the nearest Metro station / tram stop. Summed per commune, residents-weighted.
import pickle,json,numpy as np,rasterio,rasterio.features
from shapely.geometry import mapping
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
d=pickle.load(open('/tmp/cas/work/osmgeo.pkl','rb'));F=pickle.load(open('/tmp/cas/work/areas.pkl','rb'))
CH=json.load(open('/tmp/cas/work/churches.json'))['cong']
ids=list(d['nodes']);ix={k:i for i,k in enumerate(ids)};XY=np.array([d['nodes'][k] for k in ids])
SC=np.array([92700.,111320.])
a=[];b=[];w=[]
for u,v,ow in d['edges']:
    i,j=ix[u],ix[v];L=float(np.hypot(*((XY[i]-XY[j])*SC)))
    a.append(i);b.append(j);w.append(L)
    if not ow: a.append(j);b.append(i);w.append(L)
n=len(ids);G=coo_matrix((w,(a,b)),shape=(n,n)).tocsr()
nc,lab=connected_components(G,directed=True,connection='weak');big=np.bincount(lab).argmax();ok=lab==big
kt=cKDTree(XY[ok]*SC);okid=np.where(ok)[0]
src=[okid[kt.query(np.array([c['lo'],c['la']])*SC)[1]] for c in CH]
dist=dijkstra(G.T.tocsr(),indices=src,min_only=True)   # reversed graph: from node to nearest church
print('nodes',n,'reachable',np.isfinite(dist).sum())
st=[s for s in d['st'] if s['t'].get('station')=='subway' or s['t'].get('subway')=='yes' or s['t'].get('railway')=='tram_stop' or s['t'].get('tram')=='yes']
SP=np.array([(s['lo'],s['la']) for s in st])*SC;ks=cKDTree(SP)
CP=np.array([(c['lo'],c['la']) for c in CH])*SC;kc=cKDTree(CP)
fin=okid[np.isfinite(dist[okid])];kf=cKDTree(XY[fin]*SC)
out={};allw=[];allr=[]
with rasterio.open('/tmp/cas/raw/wp2025.tif') as srcr:
    for f in F:
        g=f['g'];win=rasterio.windows.from_bounds(*g.bounds,transform=srcr.transform).round_offsets().round_lengths()
        A=srcr.read(1,window=win,boundless=True,fill_value=0).astype(float);A[A<0]=0;tr=srcr.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(g)],A.shape,tr,invert=True);ii,jj=np.nonzero(m&(A>0))
        if not len(ii): out[f['id']]=None;continue
        xs,ys=rasterio.transform.xy(tr,ii,jj);P=np.c_[xs,ys]*SC;W=A[ii,jj]*(f['c24']/A[ii,jj].sum())  # WorldPop cells rescaled to the 2024 census total
        sn,k=kf.query(P);road=(dist[fin[k]]+sn*1.3)/1000
        line=kc.query(P)[0]/1000;met=ks.query(P)[0]/1000
        out[f['id']]=dict(road=float((road*W).sum()/W.sum()),line=float((line*W).sum()/W.sum()),metro=float((met*W).sum()/W.sum()),
            far3=float(100*W[road>3].sum()/W.sum()),walk=float(100*W[line<=0.863].sum()/W.sum()),
            pc=[float(np.average(ys,weights=W)),float(np.average(xs,weights=W))])
        allw.append(W);allr.append(road)
W=np.concatenate(allw);Rd=np.concatenate(allr)
summ=dict(median=float(np.median(np.repeat(Rd,1))), wmean=float((Rd*W).sum()/W.sum()),far3=float(100*W[Rd>3].sum()/W.sum()),far5=float(100*W[Rd>5].sum()/W.sum()),far10=float(100*W[Rd>10].sum()/W.sum()),
          walk=float(100*sum((x['walk']/100)*f['c24'] for f in F for x in [out[f['id']]] if x)/sum(f['c24'] for f in F)),nst=len(st))
o=np.argsort(Rd);cw=np.cumsum(W[o]);summ['wmedian']=float(Rd[o][np.searchsorted(cw,cw[-1]/2)])
json.dump(dict(area=out,summ=summ),open('/tmp/cas/work/access.json','w'));print(summ)
